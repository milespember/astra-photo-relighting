# Optional generative sharpening

Use only for an explicit request. The default build omits the overlay and its controls entirely.

## Prepare after stage 5

1. Keep the original, relit and matched JPEGs unchanged. Use the final camera-derived 100% lighting image as the alignment target. In dehaze mode, pass the dehazed JPEG as --matched to detail_overlay.py. For build_mixer.py keep the unsharpened color match in --matched and provide the dehazed JPEG through --dehazed. For each requested area, take a crop with context, record its native pixel coordinates and preserve the exact aspect ratio. A close crop gives more detail than enlarging a full-scene lighting reference.
2. Use ImageGen with the crop as the edit target. Ask for optical sharpness and fine natural texture with exact composition, facial proportions, eye direction, expression, teeth, pose, marks, hairline, lighting and colors. Exclude beautification, added marks and new objects. If the reference changes identity, pose, expression or anatomy, reject it. If no usable reference is available, deliver the standard mixer and disclose the limitation.
3. Make a native grayscale permission mask from the verified source surfaces. Use white for trusted target detail, gray for reduced strength and black everywhere else. Check especially eyes, lips, hairlines, lettering, hands, jewelry and occlusions. Exclude changed features, unsupported marks and unrelated objects.
4. Align only the generated crop. Match blur for registration, normalize local contrast, estimate coarse-to-fine motion in both directions, then refine against common edges. Compare forward and backward consistency, local correlation and gradient direction. Inspect before/after registration overlays. Reduce support near ambiguity and feather inside the permitted surfaces.
5. Extract fine luminance bands only. Suppress broad tone changes, unsupported contrast, repeated edges, halos and excessive skin texture. Use a signed brightness difference on the native camera grid. The helper below is a starting point. Review its outputs and adjust masks or parameters for the photograph. For overlapping crops, combine signed maps using confidence weights so the same edge is never sharpened twice.

Run from the assets directory with NumPy, OpenCV and Pillow available. All crop values are native pixels measured from the upper left. Pass the generated crop at its actual resolution. The mask covers the entire original frame.

```sh
python3 detail_overlay.py --matched matched.jpg --reference generated.png \
  --mask allowed.png --box X Y WIDTH HEIGHT --out work/detail
```

## Build in stage 6

The helper writes a full-frame, untagged 8-bit grayscale PNG. The neutral value is 128. Store each pixel as 128 plus the signed adjustment in sRGB brightness levels. Never pass a photograph or an alpha mask as the detail layer. Add these flags to the standard builder command. Repeat the optional view flag for useful close-ups.

```sh
--detail-overlay work/detail/detail.png --view "Close-up,X,Y,WIDTH,HEIGHT"
```

The builder selects the optional template. Lighting keeps the original two-stage linear RGB interpolation. AI sharpening independently adds the signed detail, attenuated in darker lighting mixes. Off restores the camera-derived lighting result. Show original bypasses both controls. A close-up changes only the preview. Export the entire frame. Identify the generated areas in the response.

For a dehazed portrait the builder starts at 100% lighting and 0% AI sharpening. Revalidate any reused detail mask and registration on this grade. If the user wants no synthetic layer, use the single-slider template.

## Verify in stage 7

- Inspect the registered comparison, signed map and trial composite at native scale. Measure apparent shifts of stable features between the base and the sharpened export at matched blur. Check local contrast and large-scale tone as well. Inspect critical boundaries and untouched control areas visually. A small median shift cannot prove fidelity. If an eyelid, tooth, silhouette or other feature moves or doubles, refine registration or exclude it from the mask and repeat.
- In the browser, compare sharpening off, half and full with lighting held constant. Change lighting while holding sharpening fixed. Confirm the original toggle retains both values, close-ups preserve alignment, and full-frame JPG export matches the chosen settings. Verify the three unsharpened lighting endpoints with sharpening off. Keep static previews camera-derived.
- Save a separate mixer for a follow-up edit so the prior output stays available. Describe synthesized texture as an estimate and report any verification limits.
