# Astra Photo Relighting

A skill for AI coding agents that fixes bad light in photos without repainting the people in them.

An AI image model makes a reference showing how the scene should be lit. The skill then works out the smooth changes in brightness and color, and applies them to your original photo with code. Faces, hair, hands and fine detail stay from the camera, not the AI.

You get one HTML file that works offline, with a slider from the original to the finished edit and a full-resolution JPG download.

## What it helps with

- Harsh sun, deep shade and backlit faces
- Lens flare and glare
- Washed-out skies
- Hazy or faded skin
- Flat color

AI sharpening is available too, but only if you ask for it. It has its own slider, so you can turn it off.

## Install

The skill is written for Codex and is called `relight-portraits`. Clone it into your Codex skills folder:

```sh
git clone https://github.com/milespember/astra-photo-relighting.git ~/.codex/skills/relight-portraits
```

You'll need:

- An agent that can generate images, or a lighting reference of your own
- Python 3
- NumPy, OpenCV and Pillow for the optional AI sharpening script
- Node.js for the optional skin dehazing helper

## Use

Attach a photo and ask for what you want:

> Use relight-portraits to fix the harsh sun in this photo.

> Relight this and clear the haze on our faces. No AI sharpening.

## How it works

1. Pick the best original file.
2. Generate a lighting reference.
3. Map each surface in the photo, then transfer light and color one surface at a time.
4. Match the reference's color, and clear any haze left on skin.
5. Refine edges, shadows and highlights.
6. Build the HTML mixer.
7. Check the result at full size before sharing it.

These steps are the default, not a limit. If the model knows a better method for your photo, the skill tells it to use that instead.

[SKILL.md](SKILL.md) has the full instructions.

## Build a mixer yourself

If you already have the three edits as JPEGs with the same dimensions, you can run the builder directly:

```sh
python3 relight-portraits-assets/build_mixer.py \
  --original original.jpg \
  --relit relit.jpg \
  --matched color-matched.jpg \
  --output mixer.html
```

For a dehazed portrait, replace `--relit relit.jpg` with `--dehazed dehazed.jpg`.

## Files

Everything except `SKILL.md` is in `relight-portraits-assets/`.

| File | Purpose |
|---|---|
| `SKILL.md` | The main instructions |
| `build_mixer.py` | Builds the HTML mixer |
| `mixer-template.html` | Standard mixer with one slider |
| `detail-template.html` | Mixer with a second slider for AI sharpening |
| `detail_overlay.py` | Makes the AI sharpening layer |
| `generative-sharpening.md` | Instructions for AI sharpening |
| `skin-dehaze.md` | Instructions for clearing hazy skin |
| `skin-curves.cjs` | Helper that fits the skin dehazing curves |
| `video.md` | A separate prompt template for making narrated vertical videos |

## Limits

- Areas that are pure white in the original have no detail to recover.
- The result depends on a reference that lines up with your photo. If the pose or framing changes, the skill rejects it.
