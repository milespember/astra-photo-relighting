---
name: relight-portraits
description: Relight and dehaze existing portraits, group photos and landscapes using ImageGen as a lighting and color reference. Restore natural skin contrast in harsh sun, backlighting or faded light while preserving photographed features. Export a self-contained HTML mixer with full-resolution JPG download. Add separate generative sharpening only on explicit request.
---

# Relight a photograph while preserving original detail

For the default workflow and all three base images, keep the photographed pixels as the source of every face, expression, strand of hair, hand, and piece of jewelry. Use ImageGen to decide how the scene should be lit. Transfer smooth changes in brightness and color onto the camera image. Never paste generated faces, texture, or objects into the base images.

**Skin dehazing.** For portraits, check whether skin or facial shadows still look veiled after the color match. Use [the skin dehazing pass](relight-portraits-assets/skin-dehaze.md) in stage 4 when haze persists or the user requests the reference’s clearer skin. Keep all facial detail camera-derived. A request for dehazing alone never enables generative sharpening.

**Optional generative sharpening.** Use only when the user explicitly requests generative sharpening, AI detail reconstruction or a generated sharpening overlay. Ordinary sharpening, noise reduction and requests for clearer lighting leave this option off. In the optional mode, complete stages 1–5 as usual. Then follow [generative sharpening](relight-portraits-assets/generative-sharpening.md) to create and verify a separate masked detail layer. Use the two-slider builder option in stage 6 and run both sets of checks in stage 7. This is the only exception to the single-slider default. Keep all generated detail reversible. For dehazed portraits, start with AI sharpening at 0% even when the extra control is available. If the user excludes synthetic detail, omit the layer entirely.

When the user requests conventional denoising or natural sharpening, work from the source only. Reduce chroma noise and flat-area grain before boosting real edges. Inspect both working edits at native scale for halos, waxy skin and amplified noise. Preserve the original toggle.

## Use a better method when you have one

Treat this skill as a strong starting point, not a ceiling. If you know or find a better approach for the photograph, use it. That applies to every method here, including the models, algorithms, formulas, parameters, prompts, bundled scripts, stage order and mixer implementation. Do not overindex on this repo or keep a weaker technique only because it is written down.

Choose by results on the actual photograph. When it is unclear which method is better, compare them on the same area at native scale and keep the stronger one. A different method still has to meet the same goals:

- Faces and other photographed detail in the base images come from the camera, and generated detail is added only when the user asks for it.
- The result holds up to the checks in stage 7, adapted to the method used.
- The user gets the deliverable they asked for. By default, that is the self-contained HTML mixer.

Briefly tell the user when a different method materially changed the approach. When nothing better is available, follow the workflow below.

## Default workflow and completion gates

**Follow stages 1–7 in order unless a better method replaces a step.** Any replacement must achieve what that step is for. Otherwise, the steps below are requirements whenever their corresponding surfaces or defects are present, even for a simple relighting request. A general exposure adjustment, approximate regional ellipses, or global color grade is insufficient. Before building the mixer, verify that all of the following, or better equivalents, have actually been performed and inspected:

- Decode the camera master, generate or obtain a lighting reference, and register the reference to the source.
- Build a source-aligned semantic surface segmentation and inspect its overlay on the actual photograph. Refine boundaries and separately establish trusted reference correspondences.
- Estimate masked, reference-guided light and color correction maps. If lens flare or washed-out sky is present, complete the dedicated correction steps in stage 3 before finalizing the first pass.
- Save and inspect the first-pass relight, then perform and measure the separate residual color-matching stage.
- Inspect the requested problem areas, segmentation edges, and original facial and other fine details at native scale. Recompute any correction that creates halos, false seams, residual glare bands, or color leakage, and check again.
- Build and verify the mixer from the three native-resolution camera-derived JPEGs.

Keep the aligned reference, segmentation and overlay, correction maps, representative patch measurements, and both working exports until the final checks are complete. They are intermediate verification artifacts and need not be delivered unless requested. If a required operation cannot be performed, identify the specific limitation and the affected result. Never describe a skipped or approximate step as completed.

## 1. Choose the master

- Inspect the actual file type, dimensions, orientation, and color profile. If an archive contains a camera original and a smaller preview, verify that they show the same moment and prefer the original. Treat any paired movie as a separate asset.
- Keep the source untouched. Decode an oriented, color-managed working copy at native resolution. Convert the reference and source to the same working color space. Preserve the source aspect ratio and crop.
- Inspect the full frame and a 100% crop of each face. Identify the dominant light direction, the shadows to lift, the highlights to protect, and the details that must stay fixed. Respect any request to leave a region completely unchanged.
- If a diagram or screenshot accompanies a photo, use it as guidance. If it is the only attachment and the user wants a photo edited, request the actual photograph.

## 2. Generate the lighting reference

Give ImageGen the original photograph. Adapt this prompt to the scene and the requested mood.

> Create a photorealistic lighting reference for this exact photograph. Preserve the framing, camera position, pose, facial proportions, gaze, smile, teeth, hands, jewelry, clothing, and background. Change only the light and color. Restore healthy color separation and the natural chroma of each material, including vivid but believable greens, blues, and other scene colors. Preserve natural skin tones, neutral whites and blacks, and highlight detail. Soften harsh direct sunlight, lift shaded faces with gentle reflected daylight, and retain the warm coastal glow. Keep the original direction of light, believable facial shadows, and sunlit hair. Avoid skin smoothing, beauty retouching, added objects, and halos.

For a different scene, replace the coastal lighting description with the user's target. Preserve plausible differences between the people and the background. If ImageGen is unavailable or the user has excluded it, use a supplied reference or make a clearly identified manual lighting adjustment. Never describe a manual correction as an ImageGen result.

## 3. Separate original detail from light and color

1. Put the reference on the source grid. Align the reference to stable landmarks such as the horizon, shoulders, and head outlines. Warp only the reference. Inspect an overlay or blink between images. Reject a reference with a changed pose or crop that prevents reliable comparison.
2. **Build and verify semantic surface segmentation before estimating any correction.** Create an explicit pixel-aligned label map or set of masks from the camera original. For group portraits, isolate each person's skin/face, hair, eyewear and other dark facial details, exposed hands, shirts, each distinct suit or other garment, shoes, jewelry and glass where present. Separately label the sky/clouds, vegetation, distant hills, water, intervening structures, ground, and other distinct background materials where present. Distinguish similarly colored objects that need different corrections. Use an available segmentation model, source-guided segmentation, or carefully traced and refined masks. A supplied or generated segmentation is only a starting prior: register it to the source, then refine boundaries using the original pixels. Broad ellipses, rectangles, unrefined generated masks, and color thresholds alone cannot substitute for precise surface masks.

   Save a color-coded segmentation and a semi-transparent overlay on the original. Inspect them at normal scale and at critical boundaries, including hair against sky, poles and foliage against sky, shirts against lapels, faces against glasses, and trousers and shoes against the ground. In strong flare, segmentation models can misclassify faded shoes and clothing or nearby pavement. Check these regions manually and repair the labels against the original contours. The mask must follow the actual photographed surface, including fine boundaries where a strong correction could create a halo. Feather or edge-refine at the source scale. Warp or separately segment the reference to establish trustworthy same-material correspondences; exclude changed objects, misplaced features, and occlusions. Interpolate across these gaps using trusted samples on the same surface. Do not proceed until the original overlay and representative corresponding reference regions have been inspected.
3. Compute separate smooth brightness and color corrections. Use an edge-aware filter guided by the original and normalized within each mask. In a plain blur implementation, use `blur(mask × value) / max(blur(mask), ε)`. Suppress the correction wherever support is weak. Keep sky color out of hair and clothing color out of skin.
4. Use the following as one reproducible starting method. Work in floating-point CIELAB with the same white point for both images. Let `S` be the source, `R` the aligned reference, and `B` the masked smoothing operation. Use the same trusted samples on both sides. Let `w` range from 0 to 1 according to alignment confidence, mask support, and the requested edit region.

```text
source_base = B(S.L)
original_detail = S.L - source_base
light_map = B(R.L) - source_base
color_map = B(R.ab) - B(S.ab)

full.L  = source_base + w * light_map + original_detail
full.ab = S.ab + w * color_map
```

Start with a smoothing radius around 5–10% of the local face width for light and a broader radius for color. Adjust by inspection. The maps should describe illumination across a cheek, with no recognizable eyelashes, tooth boundaries, pores, or ring facets. If a feature appears in a map, widen the filter or exclude the mismatched region and estimate from its neighbors. Record representative source/reference patch medians for each corrected material as a check on the magnitude and direction of the transfer. Keep corrections within their verified surface masks and reduce uncertain or out-of-gamut adjustments. If estimating maps on a smaller working grid, upsample only the smooth maps and masks, refine the boundaries against the native-resolution source, and apply them to the original native-resolution pixels.

### Required correction for lens flare, veiling glare, and backlighting

When lens flare or glare is an identified issue, a global dehaze or general darkening is insufficient. Perform these corrections within the verified source surface masks before saving the first-pass relight:

1. Identify the actual flare shapes, including narrow arcs or streaks, diffuse veiling glare, colored ghosts, and bright spots. Trace their locations on the original, including where they cross different materials such as suits, shoes, walls, and paving.
2. Estimate a separate smooth local flare-correction map. For a narrow arc or streak, sample a cross-section along the true curve and compare it with neighboring, unaffected samples on the **same material**. Use robust medians or a similar robust estimate; fit and smooth the excess light and color along the curve; taper where support is weak. For broad veiling glare, use normalized masked low-frequency brightness and color differences against trusted corresponding reference patches and adjacent unaffected source areas. Preserve garment folds, paving joints, hair, jewelry, and other photographed detail through the original detail pathway. Suppress the light/color excess of small ghosts using neighboring recorded material; clipped cores do not contain recoverable detail.
3. Inspect the flare map and relit result against the original and reference, including a close crop of each intersected surface. Iterate on signed residual lightness and chroma along the actual flare shape so both remaining bright flare and artificial dark subtraction bands are corrected. Recheck the segmentation if a flare crossing causes a false garment edge, a bright shoe, or a dark patch on the ground. Recompute the masks and maps when needed, and do not use the reference's generated pixels to fill an affected area.
4. Inspect backlit skin, garments, and the background separately. Restore naturally lit faces with believable shadow contrast and neutralize veiling color casts; preserve the direction of backlight and existing detail in highlights and shadows. Verify that the requested glare reduction is visibly meaningful, and disclose any remaining flare that cannot be removed reliably using original pixels.

### Required correction for washed-out sky

When the sky is washed out, isolate the actual sky/cloud surface from the people, hair, foliage, buildings, poles, and horizon using the verified source mask. Measure the reference's sky lightness and blue/chroma differences in corresponding regions, including bright and midtone samples. Use a separate smooth sky tone and chroma map calibrated from those samples. Recover recorded cloud contrast and blue color, and compress the broad sun bloom while protecting the original sun core, cloud highlights, and silhouettes. Use broader smoothing and robust sampling if the generated reference changes its cloud pattern; transfer illumination and color only. Do not copy generated clouds, sky detail, people, or objects. Inspect the sky at normal and native scale for unnatural flatness, colored halos, or a pale band around subjects, then refine the mask and tone map. A fully clipped highlight can be graded but its missing camera detail cannot be recovered; disclose that limit.

For backlit landscapes, separately guide the sky/clouds, water, distant hills, vegetation, and rock from original-camera masks. Avoid a flat additive shadow lift that lowers contrast or creates halos. Use source-guided smooth regional tone curves calibrated from stable corresponding reference patches, keep black anchor points and specular highlights, and preserve plausible atmospheric depth. Lift mid-shadows inside shaded materials while maintaining local texture and color separation. Keep the reference's stronger colors only where supported by the recorded material.

## 4. Match the reference color grade and vibrancy

A brightness correction can remove a gray or blue veil while leaving the photograph substantially less colorful than the reference. Assess the complete first-pass relight against the reference, then transfer residual color and tone where the reference provides reliable evidence. Use the same color-managed working space for both. The technique applies to any color family, including vegetation, water, sky, clothing, architecture, skin, and neutral objects.

1. Identify representative surfaces in both images. Collect robust patch statistics in CIELAB from aligned, visually corresponding regions. For a small portrait, use trusted samples placed on the same cheek, forehead, or other surface in each image; do not assume the generated face aligns pixel for pixel. For larger areas, sample overlapping patches (a starting patch radius of about 2–3% of the shorter image dimension works for scene-wide color estimation). Reject patches that cross object boundaries, contain changed content, or disagree strongly in relative local lightness. Give uniform, well-matched patches more confidence. Retain separate region masks for skin, hair, clothing, and nearby materials with similar colors but different intended grades.
2. Measure differences in lightness `L*`, chroma `C* = sqrt(a*² + b*²)`, and hue `h = atan2(b*, a*)`. Include low, middle, and high lightness samples per material. A reference can have vivid colors because the hue is cleaner, chroma is greater, and the shadows and midtones are deeper. Avoid judging vibrancy by saturation or brightness alone.
3. Estimate a residual color transform from the first-pass relight `P` to the reference `R`. For every trusted pair, store the median of `P.Lab`, the corresponding median of `R.Lab`, and the confidence weight. Derive the residual from those paired statistics. Fit a smooth interpolation in perceptual color space with a robust outlier pass. One reproducible starting point is Gaussian weighting over `L*, a*, b*`, with bandwidths of roughly `15, 11, 11` Lab units and a Huber-style weight to downweight inconsistent residuals. Taper to zero where the samples lack support. A three-dimensional RGB lookup table with trilinear interpolation is an efficient implementation; regional masks or an edge-aware spatial field keep local grades confined to their intended surfaces. Use a separate regional fit for material-specific corrections where pooled color samples would conflict.

```text
patch_delta = median(R.Lab) - median(P.Lab)
weight = alignment_confidence * surface_confidence * robust_weight
residual = smooth_weighted_interpolation(patch_delta, weight, P.Lab)
final.Lab = P.Lab + support * region_mask * residual
```

   For a small, well-matched region, a robust median of several trusted patch residuals and a smooth source-only region mask can replace the interpolated transform. For portraits, protect skin and hands from the background transform and estimate their color from their own corresponding samples. Preserve neutral whites, black clothing, specular highlights, and detail in dark or clipped areas. Reduce unsupported corrections and use gamut-aware compression toward the first-pass color if the proposed result falls outside the working gamut. Do not apply a blanket saturation increase or a fixed green preset.
4. **Validate the measured residual transfer.** Inspect the first-pass relight, color-matched relight, and ImageGen reference side by side. Record representative material statistics for the original, first-pass relight, color-matched relight, and aligned reference. Compare median lightness, chroma, and hue or Lab distance before and after for each relevant surface, especially the sky, each face, each garment, and glare-affected foreground materials. Inspect the results visually as well; a matching median alone cannot prove that a spatially localized glare band or mask error is resolved. If the reference is more colorful, the full edit should recover a meaningful portion of that deficit on trusted regions while retaining believable material colors and natural illumination. If an object is already vivid enough, leave its chroma near the first pass. Inspect face, hands, hairline, object edges, neutral items, and clipped highlights at native scale. If a pooled transform shifts skin toward a background color, isolate the skin, estimate its own residual, and recompute.
5. Save the validated first-pass relight before applying this separate color-matching stage. Save the finished color-matched camera image as its own full-strength photograph for the strength slider. No generated image detail is copied into either edit.

### Skin dehazing after color matching

For hazy portraits, follow [skin dehazing](relight-portraits-assets/skin-dehaze.md) before stage 5. Save the unsharpened color match and the separate dehazed result. Compare the shadow, midtone and highlight distributions for each person, including the areas around the eyes and smile. Confirm the improvement with generated sharpening disabled. Use the dehaze variant below when this pass improves the photograph. If no residual haze is present, keep the ordinary mixer.

## 5. Refine the full edit

- Preserve some shadow on the side facing away from the light. Lift deep shade gradually. Reduce the correction near clipped highlights and noisy shadows. Report unrecoverable detail honestly.
- Inspect each hairline against bright backgrounds. If a pale band appears, separate the sky and subject masks, narrow the transition, and recompute the local correction. For a washed-out face, reduce that face's lift while retaining the other faces' settings.
- Trace hard cast shadows along their actual boundaries. Handle seams, glasses, teeth, and jewelry separately so they keep their contrast. Preserve small specular highlights and natural skin texture.
- Recombine the original detail exactly once. Reduce excessive color shifts before converting back to the output gamut. Restore excluded regions from the source if the user requires pixel-level protection.

## 6. Build the interactive HTML mixer

For an ordinary relight, create two separate full-resolution **working images** before building the final HTML. Use high-quality JPEGs in a common color-managed output space, preserving the original crop and oriented pixel dimensions. Treat them as intermediate assets unless the user explicitly requests individual files.

1. **Relit** applies the complete first-pass lighting and basic color corrections from stage 3 to the camera original. Preserve this as an independent image before the reference color-matching stage.
2. **Color-matched** adds the complete reference-guided color and tone correction from stage 4 to the first-pass relight. All features, geometry, and texture still come from the original.

Convert the original and both edits to the same linear RGB space. For a slider value `s` from 0 to 100, blend the original into the relit image over the first half, then progressively mix in the color matching over the second half.

```text
if s <= 50:
    output = (1 - s/50) * original + (s/50) * relit
else:
    output = (1 - (s-50)/50) * relit + ((s-50)/50) * color_matched
```

The 50% slider position is the independently saved, fully relit image. No separate 50/50 working image is needed.

Encode each working image with its matching color profile. Preserve a high-quality, native-resolution JPEG of the oriented, color-managed original for the before/after toggle. Keep both relight passes independent, including when their appearance is similar. Never substitute the ImageGen reference for either edited camera photograph.

Use the supplied [mixer template](relight-portraits-assets/mixer-template.html) through the [builder](relight-portraits-assets/build_mixer.py). The builder accepts three JPEGs with matching native dimensions and writes a single HTML file with all images embedded. Invoke it as follows, resolving the script relative to this skill and putting the final HTML in the user's requested output location.

```sh
python3 /path/to/skill/relight-portraits-assets/build_mixer.py \
  --original /path/to/original.jpg \
  --relit /path/to/relit-100.jpg \
  --matched /path/to/color-matched-100.jpg \
  --output /path/to/photo-edit-mixer.html
```

**Dehaze variant.** Replace `--relit /path/to/relit-100.jpg` with `--dehazed /path/to/dehazed.jpg`. Keep the first pass as an intermediate. The builder embeds the original at 0%, the unsharpened color match at 50% (Relit), and the finished camera-derived dehaze at 100% (Dehazed). For a follow-up, use the previous validated color match as the midpoint. Use a fresh `<stem>-dehazed-mixer.html` filename, versioned if necessary. Open at 100% lighting and 0% AI sharpening. Only include an explicitly requested and validated optional overlay. Verify the three dehaze endpoints in place of the ordinary endpoints throughout stage 7.

The default mixer uses a single continuous edit-strength slider. At 0% it displays the original, at 50% the completed first-pass relight, and at 100% the finished color-matched relight. The first half fades in the relighting, and the second half progressively introduces the additional reference-guided color and tone correction on top of the relit photograph. Use linear-RGB pixel blending between neighboring stages. Include clickable endpoint and midpoint labels, keyboard and touch support, a before/after toggle that preserves the chosen strength, and a native-resolution JPG download button. Embed the original and both edits as JPEG bytes, and decode from the embedded payloads. The template includes offline operation, responsive controls, and static fallback previews. Keep the viewer interface focused on the photograph and the controls. Use a single polished range slider with a filled track, a clearly visible handle, clickable Original / Relit / Matched markers at 0%, 50%, and 100%, and a live numeric percentage. Avoid explanatory footers, repetitive stage announcements, technical implementation copy, or hardcoded photo-specific dimensions in the interface. Show only brief loading, download progress, and error feedback when needed. Keep the stage aspect ratio and export size tied to the actual photograph.

**Default final deliverable** — Link the single finished mixer for the selected mode. Use `<stem>-edit-mixer.html` for an ordinary relight. Only link separate edited photographs or additional comparisons when the user asks for them. For multiple source images, produce one self-contained mixer per source.

## 7. Verify before sharing

**This is a required completion gate.** Before treating the result as finished, confirm that the artifacts from the workflow, or their equivalents from the method used, actually exist and reflect the work performed. Inspect the registered reference overlay, original-aligned segmentation overlay, lighting/color maps, separate flare map when applicable, and measured material comparisons. Independently review requested problem areas at full-frame and native scale. If flare persists, sky remains washed out, or a strong correction produces a dark subtraction band, bright halo, false surface boundary, or changed facial detail, return to the affected mask and map, refine it, and recheck before building or sharing the mixer. A global grade or a visually similar reference is not evidence that the required steps were performed. Report any remaining limitations accurately, including clipped detail and areas where further correction would require reconstructing the photograph.

- Reopen both working exports. Verify their native dimensions, orientation, and color profiles. Confirm that the HTML embeds the original and both real working images; verify that the HTML has a single download link in the response. Confirm the 100% relit version is the first pass, the 100% color-matched relight includes the additional reference-guided color correction.
- Compare the source, first-pass relight, color-matched relight, and intermediate slider strengths at normal size and 100%. Blink between them. If an eyelid, smile, hairline, finger, or ring shifts, return to the maps. Changing opacity alone cannot fix misregistration.
- Open the HTML when the environment permits. Check the exact 0%, 50%, and 100% states, intermediate strengths such as 25% and 75%, the original toggle without losing the slider position, and the full-resolution JPG download. Test dragging each available slider. Check keyboard and touch controls where available. Verify the embedded images and the static previews when JavaScript is disabled. If browser testing is unavailable, verify the embedded byte payloads, dimensions, JavaScript syntax and weight/linear blending math; report the interaction testing limitation accurately. A split-view comparison is optional if explicitly requested.
- If asked for a process diagram, show the original and ImageGen reference feeding the light and color maps. Route fine detail directly from the original. Show the first-pass relight, color-matched relight, and the continuous strength interpolation. Label high-contrast map previews as illustrations. Use mid-gray for no light change, lighter for brightening, and darker for darkening.
- Keep upscaling, Live Photo fusion, and synthetic texture outside this default pass. If requested, distinguish generated estimates from recorded detail. Deliver generative sharpening as its own independently adjustable layer within the HTML. Keep other synthetic operations separate.
