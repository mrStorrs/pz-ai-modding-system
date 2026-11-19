# cjsCommunityTilePack3DModels source quality review

2026-11-18. **2/50 families and 36/468 variants reviewed.**

48 families and 432 variants are not yet completed. In-game checks remain pending.

Current native budget: 212,072 triangles, maximum 1,578, 5 atlas pages, 25,067,520 RGBA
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


## Four short plastic bins: actual hollow tapered shells

Parent reviewed every exact source (trash_containers_tk_01_4..7), source properties and original alpha silhouette. Yellow E/S and charcoal E/S remain independent variants with actual chamfered tapered bodies, thick folded rims, inward cavity walls and an interior floor; no invented lids, contents, handles or feet. All original bin/container properties remain unchanged. The source-facing body is derived from its own art; hidden finishes are inferred from sampled same-container surfaces.

Parent corrections retain real geometric normals, remove inappropriate broad smoothing, compensate actual Lambert exposure, correct projected sampling through padded pixel-center fields, and prevent occluded inner surfaces inheriting foreground rim paint. Serialized source-camera visibility determines each surface's own finish; interior colors use robust same-surface samples. Small uniform rim/interior finishes and cropped body fields replace repeated full-height images. Four candidate iterations rejected visible diagonal streaks and unnecessary atlas growth. The final full-pack atlas allocation is exactly unchanged from the prior approved Community build: 25,067,520 four-mip RGBA bytes, five pages. Actual geometry stays 108 triangles each; no runtime allocation/work is introduced.

Independent eight section/whole source comparisons retain IoU .966130..967240; mean matched RGB error is recorded in parent-fixed-final.json, improving the builder's 15.7413 lit error while preserving the source's low-resolution contour. Small pixel-edge differences and simplified uniform inner finish remain visible and documented. All four actual exports are one directed closed positive genus-zero component, without degenerate/duplicate/nonmanifold faces; effective normals point outward, center rays reach the true recessed floor, and finite underside areas contact Z=0. Parent source/cache/local-UV tests pass cold, warm and reverse builds with unchanged source hashes. Final native meshes/normals exactly equal reviewed refined-v4, and formatted production AST is equivalent.

Parent personally viewed all four final source pairs and full-pack front/rear/side page00. Evidence: .runtime/model-quality/community-short-plastic-bins-parent/parent-geometry-v4.json, parent-source-cache-v4.json, parent-final-equivalence.json, parent-fixed-final.json, fixed-final/, and community-hollow-short-plastic-bins-pack-review-v1/. All 464 outside-target vertex/normal streams, original properties and source metadata remain exact against the painting commit. Current 42.22/common packaging and registration/dependencies retained; all work is in the private checkout. Primary/live is unchanged; partial Community pack is not installed. Static/native checks do not establish in-game behavior or measured frame times.

Full native loading passes 468 bindings, zero unresolved, 212,072
triangles, max 1,578, 5 pages and 23.91 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-hollow-short-plastic-bins-geometry-delta.json` verifies all 464 outside-target
vertex/normal streams and source metadata against 68c4a7ac2a357c1f602e71d474291259fda71076. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-hollow-short-plastic-bins-before-20261118-161223` contains 491 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved hollow-short-plastic-bins integration: `cd3ad79edc52aaa4d4562461e08086db448f0ac5`.
