# HavenFall ESHF_rice01 porcelain vessel refit

Family `2bde5ffc15b9` / sprite `HavenFall-Storage-02_30` (`ESHF_rice01`,
gameplay name `box`). The source art is a single south-facing sprite of a
blue-and-white porcelain ginger jar: flared decorated rim, shoulder meander
band, floral scroll body, pale shallow basin and a tan unglazed foot. One
facing exists, so every hidden side is an inference.

## Source reading

The sprite silhouette was measured row by row. In the game tile projection a
surface-of-revolution silhouette edge satisfies `x + y = 0`, so
`screenY = 224 - K*Z` and the opaque half-width equals `64*sqrt(2)*rh`;
that yields `rh(z)` directly and the profile table in both scripts. The
ellipse depth axis stays at `rh/1.215`, the aspect the shipped family was
fitted with.

## What changed

- Geometry is rebuilt from scratch in headless Blender
  (`porcelain_urn_parts_blender.py` -> `porcelain_urn_parts.obj`): each
  lathe chain is revolved with `bmesh.ops.spin`, welded, oriented outward and
  exported with angle-split vertex normals (50 deg) so the rim roll and waist
  crease stay crisp while walls shade smoothly. 64 segments, 2,176 triangles
  (baseline 2,400).
- The finish is one full-360 cylindrical wrap on a 512x128 canvas: the
  authored art rectified (supersampled) onto the front arc, painted bands
  continued by hole-filled periodic tiling, the floral body continued with
  translated source motif patches composited over clean worn glaze, and a
  thin darker edge line at the rim top. Every outer and rim face samples
  that single wrap, so no viewing angle mixes two mapping conventions.
- The baseline's mirrored floral bow-tie, chevron folds, gray flank column
  and wrap-seam line are gone; the first refit's half-projection/half-panel
  seam and perspective smear are gone with the fixed-projection UV scheme.
- Source mod, tile properties, sprite IDs, binding and coverage are
  unchanged; no other family or atlas page was touched by the generator.

## Verification

- `review_family.py` gate: fit 0.9975, silhouette IoU 0.9623 (gate 0.95);
  baseline scores were 0.9965 / 0.9627. Native Viewpoint loader pass:
  1 model/binding, 2,176 triangles.
- Four-angle headless Blender EEVEE close-ups and the comparison sheet under
  `.runtime/model-quality/havenfall-rice01-refit/` (front matches the source
  art; flanks and rear carry continuous bands and motifs, no mirrored paint).
- Wrap-panel texel scan during development: no transparent or off-palette texels remain.

## Residuals (close-up scale, documented not fixed)

- Motif clusters on hidden sides are softer than the front arc: the source
  trim is 83x94 px, so any hidden-side floral repeat is an upscaled patch.
- Grazing-angle limb banding persists at extreme close-ups; at the native
  83x94 sprite scale and in-game iso view it is sub-pixel.

## Inventory probe

Spawn the read-only inventory probe with:

    blender --background --python .runtime/model-quality/havenfall-rice01-refit/scratch/render_views.py -- <review-export> <output-dir> 720
