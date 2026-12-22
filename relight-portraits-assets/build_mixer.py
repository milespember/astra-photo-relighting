#!/usr/bin/env python3
"""Embed an original and two relight JPEGs in the reusable offline edit mixer."""
import argparse
import base64
import html
import json
import struct
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data):
    if not data.startswith(b'\xff\xd8'):
        raise ValueError('File is not a JPEG.')
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            break
        while i < len(data) and data[i] == 0xFF:
            i += 1
        if i >= len(data):
            break
        marker = data[i]
        i += 1
        if marker in (0xD9, 0xDA):
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            continue
        length = int.from_bytes(data[i:i+2], 'big')
        if length < 2 or i + length > len(data):
            break
        if marker in SOF_MARKERS and length >= 8:
            height = int.from_bytes(data[i+3:i+5], 'big')
            width = int.from_bytes(data[i+5:i+7], 'big')
            if width and height:
                return width, height
        i += length
    raise ValueError('Could not read JPEG dimensions.')


def encode(data):
    return base64.b64encode(data).decode('ascii')


def static_preview(path, full_data, temp_dir):
    """Prefer a small static JPEG; keep the real full image if no resizer is available."""
    sips = shutil.which('sips')
    if sips:
        output = temp_dir / (path.stem + '-preview.jpg')
        result = subprocess.run([sips, '-Z', '1000', '-s', 'format', 'jpeg', str(path), '--out', str(output)],
                                capture_output=True, check=False)
        if result.returncode == 0 and output.is_file():
            return output.read_bytes()
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return full_data
    from io import BytesIO
    with Image.open(path) as picture:
        picture = ImageOps.exif_transpose(picture).convert('RGB')
        picture.thumbnail((1000, 1000))
        buffer = BytesIO()
        picture.save(buffer, format='JPEG', quality=87, icc_profile=picture.info.get('icc_profile'))
        return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('original', 'matched', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    parser.add_argument('--relit', type=Path, help='First pass, required unless --dehazed is provided')
    parser.add_argument('--dehazed', type=Path,
                        help='Use the color match at 50% and this camera-derived JPEG at 100%')
    parser.add_argument('--detail-overlay', type=Path,
                        help='Optional native 8-bit grayscale PNG, 128 = no brightness change')
    parser.add_argument('--view', action='append', default=[],
                        help='Optional preview crop as Name,x,y,width,height in native pixels')
    args = parser.parse_args()
    if args.view and not args.detail_overlay:
        parser.error('--view requires --detail-overlay')
    if not args.dehazed and not args.relit:
        parser.error('Provide --relit for a standard mixer or --dehazed for a dehaze mixer')
    paths = ([args.original, args.matched, args.dehazed] if args.dehazed
             else [args.original, args.relit, args.matched])
    files = [path.read_bytes() for path in paths]
    dimensions = [jpeg_dimensions(data) for data in files]
    if len(set(dimensions)) != 1:
        parser.error('All three JPEGs must have the same native dimensions: ' + str(dimensions))
    width, height = dimensions[0]
    template_name = 'detail-template.html' if args.detail_overlay else 'mixer-template.html'
    template = Path(__file__).with_name(template_name).read_text(encoding='utf-8')
    replacements = {f'ASSET{i}': encode(data) for i, data in enumerate(files)}
    replacements.update(
        STAGE='Dehazed' if args.dehazed else 'Matched',
        STAGEALT='Dehazed portrait' if args.dehazed else 'Color-matched relight',
        STAGENAME='dehazed' if args.dehazed else 'color-matched',
        DETAILSTART='0' if args.dehazed else '100',
        EXPORT='dehazed' if args.dehazed else 'mix',
    )
    if args.detail_overlay:
        detail = args.detail_overlay.read_bytes()
        if (detail[:8] != bytes.fromhex('89504e470d0a1a0a') or len(detail) < 45
                or detail[12:16] != b'IHDR' or detail[24:26] != bytes([8, 0])
                or struct.unpack('>II', detail[16:24]) != (width, height)):
            parser.error('Detail overlay must be an 8-bit grayscale PNG at the original dimensions.')
        labels = ['Full photo']
        views = [[0, 0, width, height]]
        for spec in args.view:
            try:
                label, *parts = spec.split(',')
                x, y, w, h = map(int, parts)
            except ValueError:
                parser.error('Use --view "Name,x,y,width,height"')
            if not label.strip() or min(x,y)<0 or min(w,h)<1 or x+w>width or y+h>height:
                parser.error('Invalid preview crop')
            labels.append(label.strip())
            views.append([x, y, w, h])
        options = ''.join(f'<option value="{i}">{html.escape(label)}</option>'
                          for i, label in enumerate(labels))
        replacements.update(DETAIL=encode(detail), VIEWS=json.dumps(views),
                            OPTIONS=options, HIDDEN='' if len(views)>1 else 'hidden')
    with tempfile.TemporaryDirectory(prefix='relight-preview-') as folder:
        for i, (path, data) in enumerate(zip(paths, files)):
            replacements[f'PREVIEW{i}'] = encode(static_preview(path, data, Path(folder)))
    replacements.update(WIDTH=str(width), HEIGHT=str(height), TITLE=html.escape(args.original.stem),
                        FILENAME=re.sub(r'[^A-Za-z0-9._-]+', '-', args.original.stem).strip('-') or 'photo')
    result = re.sub(r'\{\{([A-Z0-9]+)\}\}', lambda match: replacements[match[1]], template)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(result, encoding='utf-8')
    print(f'{args.output} ({width} × {height}; {len(result):,} bytes)')


if __name__ == '__main__':
    main()
