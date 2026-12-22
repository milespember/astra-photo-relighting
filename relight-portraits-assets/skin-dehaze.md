# Restore skin contrast from the camera image

Use this pass when haze, backlighting or washed-out skin persists after color matching, or when the user wants the reference's clearer skin without generative artifacts. Keep the unsharpened matched image as the baseline. Reuse a good aligned lighting reference for the same source. If the user excludes generation, respect that choice and use only permitted references. With no reference, report a manual correction and skip claims of a measured match.

## Diagnose each face

Measure the original, matched baseline and aligned reference using the same verified regions. In floating-point CIELAB, record L* percentiles 2, 12, 50, 88 and 98 plus median a* and b*. Include both cheeks, lit and shaded forehead, nose, eyelids, irises, brows, smile, beard or hair, and nearby exposed neck and hands where visible. Inspect the actual landmarks before sampling. Use each person's own skin and shadow values. Reject changed features, mixed materials and displaced edges.

When cheeks already match but the darkest lashes, hair or smile shadows are too light, deepen only the affected lower tones. When shaded skin is gray, estimate the missing chroma at comparable lightness. Check whether a bright stripe has excessive contrast or a clipped color channel. A single median or uniform contrast adjustment can miss all three problems.

## Fit local curves

1. Keep the native camera grid fixed. Use the source surface labels and a distinct same-material confidence mask for reference measurements. Separate people, skin, hair, facial details, mouth, hands and accessories. Protect jewelry, teeth, eyewear, speculars, silhouettes and occlusions. Include context within the same face for small features, then restrict the effect using the source masks. Reuse no coordinates from another photo.
2. Start with a grid spacing near 1.7% of visible face width and a Gaussian spatial sigma near 6% of face width. Use broader support for neck and hands. Sample corresponding neighborhoods within about 2.6 sigma using identical weights on both sides. Multiply spatial weight by correspondence confidence. Use enough samples for stable percentiles. Where evidence is weak, interpolate from reliable neighbors on that surface or fade to zero. Small distant faces may support only a regional curve.
3. Fit separate local lightness distributions. Pair equivalent quantiles, then smooth the differences as a function of baseline L*. Compare local chroma at the baseline and corresponding corrected lightness. Limit extreme shifts and enforce increasing output lightness. The reference contributes statistics only. Never transfer a high-frequency residual, a warped eye, pores or reconstructed hair into the base.
4. The optional dependency-free Node helper [skin-curves.cjs](skin-curves.cjs) fits one local curve at a time. Pass an array of rows with seven numbers each, in the order shown below. Use L* in 0–100, signed a* and b*, and confidence in 0–1. Omit rejected samples. The helper returns rows of baseline L*, delta L*, delta a* and delta b*. Sparse input yields zero adjustment. It does not perform segmentation, registration, application or review.

```js
const { fit } = require('./skin-curves.cjs')
const curve = fit(samples) // each row [baseL, baseA, baseB, refL, refA, refB, weight]
```

For an equivalent implementation, use quantiles from about 1% through 99%, with more samples near both tails. Smooth with a bandwidth of about 5 L* units for tone and 11 for chroma. Start with bounds of −14 to +10 L* and about ±5 for a* and b*. Reduce strength for unreliable or already well-matched surfaces.

5. Interpolate neighboring curves spatially inside each surface. Evaluate on lightly smoothed baseline lightness and add the resulting smooth delta once to the full-resolution camera-derived baseline. Feather using original edges. Smooth chroma more than lightness. Keep near-black and near-white anchors. Compress out-of-gamut corrections before conversion to sRGB.
6. If real features still lack definition, use restrained local contrast from the camera image alone. Compare bands around 0.25%, 0.75% and 2.75% of face width. Apply modest gains to supported eyelid, brow, smile or beard edges. Avoid boosting flat skin, noise or catchlights. Reduce gains if lashes turn heavy or teeth brighten. For a sharp sun boundary, trace the real transition, lift adjacent shade and roll off strong highlights separately. Ease chroma discontinuities in clipped areas using neighboring skin tone. Preserve light direction and disclose unrecoverable clipping.

## Review and deliver

Compare the baseline, dehazed result and reference at full frame and native scale. Repeat measurements on the same patches. Look for crushed irises, colored whites, red or orange bands, flattened cheeks, smoothed texture, hair halos and bright seams around hands. Check unedited control regions. If a feature moves, remove the offending correction and return to the original grid. Reduce a local correction if it overshoots. Keep the effect only if it improves the skin with generated sharpening off.

Use the stage 6 dehaze mixer. For follow-ups, preserve the prior mixer and use its unsharpened color-matched frame as the midpoint if it is the same photograph and crop. Verify the final JPG at the opening settings matches the camera-derived dehazed JPEG byte for byte. If the user excludes synthetic detail entirely, omit the detail layer. If an explicitly requested overlay remains available, recheck alignment against this final grade and leave it off at opening.
