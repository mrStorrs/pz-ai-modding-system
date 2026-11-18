# cjsCathayaValley3DModels source quality review

2026-11-18. **15/88 families and 46/256 variants reviewed.**

73 families and 210 variants are not yet completed. In-game checks remain pending.

Current native budget: 22,236 triangles, maximum 736, 3 atlas pages, 27,852,800 RGBA
bytes with four mip levels (26.56 MiB).
These are static asset checks; in-game checks remain pending.
All 310 offline regressions.


### Cathaya wall-print and calligraphy families: parent independent final review

Reviewed and refined15 complete families/46 original sprite variants: Poster1/2/3/4/5/6/8/9/10/11/12/13/14/15 and the two-cell Baihe framed calligraphy. Both Poster8 artworks are distinct south-facing contents (Hunting and Society), retained separately. All original facings and grid cells were inspected. Posters remain finite thin paper sheets with original prints and inferred sampled plain backs; Baihe retains a real stepped wooden frame and recessed calligraphy. Geometry contacts the renderer wall plane X/Y=-0.5 and each multi-cell piece owns its section, with no duplicated seam walls.

Parent fixes removed the Baihe global cross-build cache (which omitted textures on a second fresh build), made the sampled Baihe wood and Poster10 edge finishes facing-specific to eliminate order-dependent shared materials, removed scratch path injection, normalized the production shape-description contract, and permitted only the three known offline grid-context fields in strict original-metadata checks. No source-facing properties or IDs changed. Cold/warm/reversed geometry, texture and source immutability checks pass for all46; local UVs remain bounded. Each final production module is AST-equivalent to its independently reviewed refinement.

Personally inspected30 actual front/rear/side whole assemblies plus all46 fixed-scale source-section pairs and30 whole source-camera pairs. Every actual whole assembly has consistent directed closed edges, positive volume, outward native normals, no degenerate/duplicate/overused faces, and a finite rear wall-support area. All46 final pack vertex/normal streams exactly match those reviewed assemblies. Final source-camera alpha128 IoU spans .9408–1.0 for individual sections (lowest Baihe6 reflects the finite frame edge) and approximately .993–1.0 for whole prints. Final atlas repacking retains all silhouette/position metrics; the largest matched RGB error change is under .008 on the0–255 scale. No geometry/normal changes occurred outside the46 targets:210 remaining sprites and all original metadata/source references are unchanged.

Original sprite lighting is baked into the prints. Own-source finishes and real normals are preserved; selected candidates use bounded exposure compensation, with saturation measured per actual final print footprint in parent-fixed-final.json. White source paper remains visibly darker under this offline directional light, including Baihe and the cream posters; physical albedo cannot exceed255. No emission or false normals are used. Reverse colors and paper/frame depths are source-informed inferences. The fine alpha-contour paper edges in a few families retain pixel-scale contour detail; no claim of recovered hidden source geometry or in-game validation is made.

Evidence: cathaya-wall-print-parent/parent-source-cache.json, parent-initial-closure-wall.json, parent-final-geometry.json, parent-production-equivalence.json, parent-fixed-final.json, parent-final-atlas-metric-delta.json, original/actual whole-fixed-page0..2 and sections-page0..2, final fixed-final/* plus cathaya-wall-print-families-pack-review-v1/00..05.png. Native log cathaya-wall-print-families-v3-build.log;310 regression log cathaya-wall-print-families-final-tests.log. Static review has no remaining fixable findings. The game is running, so only the isolated asset worktree was changed; live installation waits for the game to close while catalogue work continues.

Full native loading passes 256 bindings, zero unresolved, 22,236
triangles, max 736, 3 pages and 26.56 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-wall-print-families-geometry-delta.json` verifies all 210 outside-target
vertex/normal streams and source metadata against a14ce31ca3994b17038971f2feeb5814b180f683. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-wall-print-families-before-20261118-121436` contains 274 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved wall-print-families integration: `2424f3316397490afbedf51997021b8ebd20820c`.
