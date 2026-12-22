---
name: astra-photo-relighting
description: Diagnose and correct lighting and color in existing photos while preserving faces and camera detail. Use for portraits, groups, or landscapes when asked to improve the light, investigate a concern, or fix glare, shadows, washed-out color, or mixed lighting.
---

# Astra Photo Relighting

Use ImageGen as a lighting reference. Apply smooth light and color changes to the photograph. **All geometry, expressions, and texture must come from the camera.** Never transplant generated pixels.

## 1. Diagnose before editing

Open the best camera original. Verify orientation, color profile, dimensions, and visible image content. Retry a blank decode with another decoder. Keep the source untouched. Apply any requested crop once, before all stages. Otherwise keep the framing.

Inspect the whole frame, every face, and suspect areas at 100%. Check light direction, uneven exposure, hard shadows, color casts, clipping, and lost contrast. Follow bright sources across the frame for streaks, arcs, haze, and small colored reflections. Check dark clothing and foreground surfaces too.

- **Open-ended request.** Identify and prioritize the most visible problems yourself. Preserve intentional mood and natural differences between people. If the light already works, keep the edit subtle.
- **Named concern.** Inspect it first, even when phrased as “consider” or “check for.” Confirm it visually before correcting it. Trace where it occurs and check related causes. If the evidence points elsewhere, explain briefly. Honor “only” and “leave unchanged” instructions.
- **Diagnosis only.** Report what you see, likely causes, and what can be recovered. Stop before editing.

For an edit, briefly state what you found, where, and what you’ll preserve. Carry each finding into the reference prompt and final review.

## 2. Establish the reference and masks

Give ImageGen the framed photo. Describe the observed issues by location and request specific changes while preserving composition, people, objects, materials, and light direction. Match the scene and requested mood. If ImageGen is unavailable or excluded, use a supplied reference or disclose a manual adjustment.

Align only the reference to stable source landmarks. Inspect the overlay. Reject changed or misaligned samples. Convert both images to a common color space.

Trace or segment distinct surfaces on the original. Separate skin, hair, glasses, hands, garments, shoes, and accessories per person. Isolate distinct background materials. Inspect the mask overlay at real edges and refine against native pixels. Pair only matching materials across images.

## 3. Make two independent edits

**Relit · 50%.** Estimate separate brightness and color maps in floating-point CIELAB. Within each surface, smooth the paired reference-minus-source differences using confidence weights. Normalize by smoothed weights and taper weak support. Start near 5–10% of face width for light, broader for color. Apply the maps once at native resolution. Inspect the maps for transferred facial features or texture. Widen smoothing or reject mismatched samples if either appears.

| Finding | Local correction |
| --- | --- |
| Uneven light or hard shadows | Follow shadow boundaries. Lift shaded midtones while retaining shape, black levels, and highlights. |
| Flare or haze | Trace each streak. Compare cross-sections with unaffected samples on both sides on the same material. Fit a separate smooth correction for streaks, diffuse veil, and colored spots. Check for remaining bright bands and overcorrection. |
| Washed-out sky | Isolate sky from silhouettes. Measure bright and midtone patches. Restore recorded color and cloud contrast while protecting the sun. Never invent clipped detail. |

Save and inspect the complete relight before grading.

**Matched · 100%.** Measure remaining lightness, chroma, and hue differences using paired patch medians per surface. Fit a smooth residual correction, downweight outliers, protect neutrals, and reduce out-of-gamut shifts. Preserve the midpoint file. Without a reference, use a restrained manual grade and identify it as such.

## 4. Verify and deliver

Compare source, both edits, and reference at full frame and 100%. Revisit each named and discovered issue. Compare patch measurements and inspect faces, hands, hairlines, and boundaries for shifts, halos, or color spill. Correct and recheck failures. Restore protected areas from the source before final inspection.

Export three upright, equally sized, high-quality sRGB JPEGs with embedded profiles and no private metadata. Keep the native dimensions of the chosen framing.

Build a self-contained HTML mixer with inline CSS and JavaScript. Embed all three JPEGs as base64 and include static previews for browsers with JavaScript disabled. Use one touch- and keyboard-friendly strength slider with a live percentage and clickable Original (0%), Relit (50%), and Matched (100%) labels. Blend adjacent stages in linear RGB. Convert back to sRGB for display and download. The original toggle must preserve the selected strength. Download the displayed image at native resolution, using the embedded JPEG directly at labeled stops.

Test the offline slider at 0%, 25%, 50%, 75%, and 100%, the original toggle, native JPG downloads, and static previews. Check linear RGB blending between adjacent stages and exact JPEGs at labeled stops. Report untested behavior and unrecoverable detail.

Deliver one `<stem>-edit-mixer.html` per photo unless requested otherwise.
