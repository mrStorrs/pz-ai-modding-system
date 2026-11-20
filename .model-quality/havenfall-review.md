# cjsHavenFall3DModels source quality review

2026-11-19. **1/252 families and 2/836 variants reviewed.**

251 families and 834 variants are not yet completed. In-game checks remain pending.

Current native budget: 61,276 triangles, maximum 748, 9 atlas pages, 61,276,160 RGBA
bytes with four mip levels (58.44 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


### HavenFall strapped shipping crate piles

I reviewed both exact source facings and their front, rear and side renders. The approved assembly keeps separate tall and short cases, a four-post crate with an open top and a real interior floor, and raised straps wrapping from the sides to the tops. I replaced the original through-body band boxes with shallow strips that avoid coincident caps, removed mutable geometry-build state, and added source-sampled board seams and separate wood finishes across the previously flat backs. Exact source art and tile properties are required for both facings.

The overlap with the original canvas is 0.9405 in S and 0.9294 in E, with mean overlapping RGB error 1.43 and 2.56. Each facing has 588 triangles and 49 supported positive-volume components with paired directed edges and no duplicates. Vertical rays enter the open crate and reach its floor. The original tabletop/surface-offset metadata stays intact, with authoring roots at the corresponding 30- and 28-pixel support planes. Cold, warm and reverse-order builds agree. Hidden grain and band finishes are inferred from the visible source wood.

All 3,528 family RGBA samples and all 60,100 retained outside-family samples matched. Retained geometry is identical. The regenerated shared grid splitter drops one duplicate interior placement-plane quadrilateral from arcade section 104. The identical polygon remains on neighboring section 105 in world coordinates, and the ordered remaining faces stayed identical. No arcade family is credited.

Full native loading passes 836 bindings, zero unresolved, 61,276
triangles, max 748, 9 pages and 58.44 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-storage-crates-first-geometry-delta.json` verifies all 833 outside-target
vertex/normal streams and source metadata against 099833d6b7ef70094593b8bf52dc9f39effc2ef1. 1 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-storage-crates-first-before-20261119-200149` contains 866 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved storage-crates-first integration: `f1e9bd57ae1bf4d331a39ac563da7aee3f502639`.
