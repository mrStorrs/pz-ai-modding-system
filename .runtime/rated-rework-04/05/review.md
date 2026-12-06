# Family 05 — Skeleton3

Completed one variant, `shisan_resident_20`. Work began at 19:24 local time.

## Source and construction

I opened the enlarged source sprite beside tiles 16–19 and 21 and the previous export. The binary Workshop tile definition names 16–17 Skeleton1, 18–19 Skeleton2, and 21 Shroud1. Tile 20 is the only Skeleton3 entry and has no `Facing` property. Its 88 × 74 review crop matches the audited source texture bytes at canvas offset (20, 171).

The source shows a mound of loose skulls and crossed bones. Eight distinguishable skull forms include ivory crowns, warmer rear crowns and forward faces near the bottom. A narrow bone projects past the left crest. There is no assembled human figure or visible stand. The new mesh uses closed crania with recessed eye sockets and nasal cavities, separate lower jaws with mouth gaps and teeth, and crossed shafts with flared ends. Short, partly hidden fragments pack the underside. I inferred the orientation of occluded skulls and the arrangement of the rear and underside from the single source angle. The finish uses mottled ivory, ochre and earth-stained brown sampled by eye from the sprite.

## Visual self-review

I opened [the enlarged comparison](comparison.png) for the source, previous export and new export at 0°, 90°, 180° and 270°, with backface culling enabled. The first pass left holes beneath the upper tier and a visible loop of loose shafts around the far base. I packed the lower tiers with overlapping fragments, moved the right skull up and in, and lowered the crest to match the source. I replaced repeating per-face texture patches on the fragments with continuous UVs and seated the teeth in the lower jaws.

I reopened the final comparison. At 0°, the crowns, dark sockets, left crest projection and crossed base are distinct. The 90° view shows skulls staggered in depth. At 180°, the crania have complete rounded backs and the denser fragment bed reads through the remaining irregular gaps. At 270°, the side jaws and teeth remain visible without a rectangular base edge. The export retains some small gaps between loose bones, and its rear layout and weathering are inferred.

## Verification

- Exported [the 900 × 200 strip](new/shisan_resident_20.webp) with the source followed by four renders of the exported OBJ.
- Fixed-scale silhouette fit rose from 0.8440 to 0.9693, above the 0.95 threshold. Raw IoU rose from 0.6656 to 0.8578. The [fit overlay](fit.png) shows residual differences around the outer crowns and fragments.
- The OBJ passed projected bounds, finite positions, nondegenerate triangles, ground contact, paired edge winding and positive-volume checks across 55 closed shells. The Viewpoint manifest parser and asset loader passed binding, UV, triangle winding and texture checks.
- The candidate uses 3,514 triangles versus 3,832 in the previous asset, with a 512 × 128 RGBA texture. Consecutive builds produced identical asset and preview hashes. Runtime frame time, world placement and pack integration remain unverified. The family is staged as a standalone draft.

The reproducible generator is [build.py](build.py), and the headless loader probe is [LoadCheck.java](LoadCheck.java). Exported OBJ, MTL, texture and standalone manifest are in [assets](assets).
