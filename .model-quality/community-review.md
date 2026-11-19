# cjsCommunityTilePack3DModels source quality review

2026-11-18. **1/50 families and 32/468 variants reviewed.**

49 families and 436 variants are not yet completed. In-game checks remain pending.

Current native budget: 211,680 triangles, maximum 1,578, 5 atlas pages, 25,067,520 RGBA
bytes with four mip levels (23.91 MiB).
These are static asset checks; in-game checks remain pending.
All 310 offline regressions.


## Waterbeach Hills framed paintings: 32 original prints

Parent personally corrected and reviewed every source print (DylansWallDeco01_0..31), including the actual exported front/rear/side pages 00..06 and all 32 independent fixed-scale source pairs (parent-final-sheet0..3). Finite 0.03-deep, source-contoured, wood-finished panels retain all original paintings, independent E/S placement, and actual north/west wall contact at -0.5. No runtime work or gameplay changes.

Parent corrections remove masked-paste alpha squaring, explicitly restrict the generator to these 32 sprites, use correct pixel-center/half-texel sampling, retain real geometric normals, compensate source-baked lighting, and clip the finite extrusion to the measured silhouette. Sprite28 contains one detached cyan source pixel at (2,42), RGBA(118,158,183,137); its verified 3480-pixel main component determines physical shape, without modifying source art or inventing a support for the stray pixel. Hidden backs use a sampled wood finish.

Independent 64 section/whole source comparisons give silhouette IoU .965912..982565 and mean matched RGB error 8.8066, improved from baseline 26.306. White highlights exceed the native Lambert gamut and remain visibly dimmer; source pixelation and this measured lighting limit are retained explicitly, without emission or false normals. All 32 serialized meshes match the reviewed refined-v2 geometry/normals exactly. Each has one directed closed positive genus-zero component, outward effective normals, and finite wall-contact area (minimum .6552467794). Cold/warm/reverse build geometry/materials, local UVs, source hashes and formatted production-generator AST equivalence passed.

Evidence: .runtime/model-quality/community-waterbeach-paintings-parent/parent-geometry-v2.json, parent-components-v2.json, parent-source-cache-v2.json, parent-final-equivalence.json, parent-fixed-final.json, fixed-final/, parent-final-sheet0..3.png and community-framed-waterbeach-paintings-pack-review-v1/. All 434 unaffected vertex/normal streams remain exact. The current shared grid splitter also removes one duplicate six-vertex boundary cap from bicycle sections48 and51; independently verified ordered remaining faces are exact, with the identical world-space cap retained by neighboring sections49 and50 respectively. The separate shared-cap audit records actual polygons; no unique assembly surface is removed and no bicycle family is credited. Other metadata and original source properties remain exact.

Actual pack registration/dependencies and 42.22/common layout retained. Builds occur only in the private worktree while the game runs; primary/live remains de4dffdd0b3116add33460e0f9fd4b85d19a9c7f. Partial Community pack is not installed. Native loading and static budgets establish asset validity, not measured in-game performance.

Full native loading passes 468 bindings, zero unresolved, 211,680
triangles, max 1,578, 5 pages and 23.91 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-framed-waterbeach-paintings-geometry-delta.json` verifies all 434 outside-target
vertex/normal streams and source metadata against de4dffdd0b3116add33460e0f9fd4b85d19a9c7f. 2 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-framed-waterbeach-paintings-before-20261118-160209` contains 490 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved framed-waterbeach-paintings integration: `68c4a7ac2a357c1f602e71d474291259fda71076`.
