# cjsWillowbrookBastion3DModels source quality review

2026-11-20. **58/147 families and 289/986 variants reviewed.**

89 families and 697 variants remain. In-game checks remain pending.

Current native budget: 237,901 triangles, maximum 2,808, 11 atlas pages, 66,846,720 RGBA
bytes with four mip levels (63.75 MiB).
These are static asset checks; in-game checks remain pending.
All 317 offline regressions.


## Willowbrook wall artwork and inserts

Rebuilt 58 families and 289 placements as finite, wall-mounted pieces with
closed edges and backs. The wall face uses the corresponding source poster,
sign, banner, or architectural insert, with edge thickness and backing color
inferred per material. All variants passed the directed-edge, contact-plane,
and local UV checks. The front comparison for every variant produced
99.92% median opaque silhouette overlap and
90.95% minimum. Sparse, diagonal calligraphy produced the
lowest results. The median absolute RGB channel error was
7.28 out of 255 on shared opaque pixels.

All 289 isolated meshes matched their packed positions, normals, and sampled
material. The asset compiler reduced six existing planter variants by four
triangles each in a strip at their grid seam. Four-angle renders differed by
at most 14 pixels per variant per angle. The other 691 untouched geometry and
material samples matched. All 986 original sprite properties, native geometry
references, and binding entries are preserved. The 289 wall guards rejected
1,156 deliberate source changes.

The native pack passed all 986 bindings at 237,901
triangles, with a 2,808 triangle maximum and 11
shared atlas pages. The four-mip unpadded budget is 63.75 MiB.
All 317 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `willow-wall-prints-geometry-delta.json`.
Rollback `.runtime/model-quality/willow-wall-prints-before-20261120-072237` holds 1,020 verified mod files
and 7 verified configurations.

Approved wall-prints integration: `143a71b43646cc6d271079e425f14f2cb2a1cf40`.
