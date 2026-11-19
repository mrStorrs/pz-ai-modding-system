# cjsCommunityTilePack3DModels source quality review

2026-11-19. **31/50 families and 106/468 variants reviewed.**

19 families and 362 variants are not yet completed. In-game checks remain pending.

Current native budget: 296,176 triangles, maximum 4,962, 8 atlas pages, 37,601,280 RGBA
bytes with four mip levels (35.86 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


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


## Wall-mounted extinguisher cabinets: real recessed forms

Parent reviewed industry_tk_02_25/26 original art and full metadata, retaining independent west/north attachment, original container behavior and all source properties. Source shows an empty gray cabinet with narrow rails, sill, mirror finish and a latch; no extinguisher or contents are invented. Its rear directly contacts local X/Y=-.5; observed body extends Z=.693..1.407, with front rails at wall depth .18. Hidden back/inner construction is inferred from the gray source casing.

Parent replaces the builder's flat front image of a cavity with an actual .146-deep geometric recess: the opaque source mirror finish is on the recessed back at depth .034, supported by finite boards and sill, with distinct perimeter rails. Mirror finish remains opaque as observed; dynamic reflection or a clear door is not invented. Pane edges use opaque casing finish rather than default whole-canvas transparent UVs. Rear boards use their own casing finishes. Actual-source dark-pixel bounds determine physical latch width, height and anchor independently in each facing, correcting the oversized builder latch. Foreground latch paint and its two-pixel fringe are removed from underlying sampled art to avoid a second painted latch behind the real one. All source bytes are unchanged. Correct padded pixel-center sampling, opaque edge extension and compensation using real geometric normals improve lit RGB error from 31.1273 to 4.25517 without emission or false normals.

All four section/whole comparisons retain IoU .995363 or higher (exact source alpha bounds); small pixel-edge/color and sampled mirror-finish differences remain. Parent viewed both final source pairs and native full-pack front/rear/side page00. Each actual serialized cabinet has thirteen directed closed positive genus-zero parts with no degenerate, duplicate or nonmanifold faces; all effective normals point outward. Actual triangle intersections prove every part is connected through the wall-supported assembly, not merely overlapping bounds. Cavity rays through the front reach depth .034, behind the .18 rails. Finite wall-contact area exceeds .2. Source hashes, cold/warm/reverse geometry/material determinism and local UV bounds pass. Final exported vertices/normals match reviewed refined-v5 exactly, with equivalent formatted production AST.

Evidence: .runtime/model-quality/community-fire-extinguisher-boxes-parent/parent-geometry-v5.json, parent-source-cache-v5.json, parent-final-equivalence.json, parent-fixed-final.json, fixed-final/ and community-recessed-extinguisher-cabinets-pack-review-v1/. All 466 outside-target vertex/normal streams and original metadata remain exact against the previous bin commit. 156 triangles per sprite and unchanged 25,067,520-byte four-mip atlas allocation; no runtime scanning or per-frame work. Current 42.22/common packaging, registration and dependencies retained. Live symlink and clean primary remain at de4dffdd0b3116add33460e0f9fd4b85d19a9c7f, verified in community-recessed-extinguisher-cabinets-live-review.json. Partial pack stays private while the game runs. Static/native checks do not establish in-game placement, interactions or measured frame times.

Full native loading passes 468 bindings, zero unresolved, 212,096
triangles, max 1,578, 5 pages and 23.91 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-recessed-extinguisher-cabinets-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against cd3ad79edc52aaa4d4562461e08086db448f0ac5. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-recessed-extinguisher-cabinets-before-20261118-161953` contains 491 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved recessed-extinguisher-cabinets integration: `f67fd3624c2f59dfc5959995d4fa1faa9b20998b`.


## Two electronic appliance cabinets: separate covers and front panels

Parent inspected both original DylansRandomFurniture02_34/35 sources, metadata and source-facing details. These are broad closed electronic appliance cabinets with a pale top cover, nearly full-width control strip, outlined lower front access panel and plain side casing. The exact appliance function is not established by the pixels, so the builder's scanner/photocopier interpretation is not treated as authoritative. No paper outlet, drawers, contents or unseen functional parts are invented. All original properties/IDs are unchanged.

Parent adds a separate finite top cover with a real case joint, distinct lower access panel, and a complete source-measured control fascia instead of the builder's partial-width strip on an undivided box. All four solid components overlap at their intended joints. Original colored indicator, strip markings, panel outline and casing finishes use correct projected pixel-center sampling and opaque edge extension. Hidden neutral casing colors are sampled from an actual 5x5 opaque source-side patch per facing, not hard-coded alternate colors. Actual-normal Lambert compensation lowers independently measured lit RGB error from 23.6202 to .76602; no emission, false normals or per-frame work. The two facings retain their own observed control placement.

Four independent section/whole source comparisons give IoU .974630..981847, with small outer-edge differences from the physical raised panels. All final front/rear/side and both exact-scale source pairs were personally viewed by the parent. Each actual OBJ has four directed closed positive genus-zero components, no duplicates/degenerate/nonmanifold faces, outward effective normals and finite floor contact area .7056 at Z=0. Triangle-contact graph proves all covers/panels/strips connect to the floor-supported casing. Rays hit the real front access panel at +.425 in the appropriate facing axis. Source hashes, local UVs and cold/warm/reverse geometry/material determinism pass; final vertices/normals and formatted generator AST match the independently reviewed refined-v3 candidate.

Evidence: .runtime/model-quality/community-electronic-devices-parent/parent-geometry-v3.json, parent-source-cache-v3.json, parent-final-equivalence.json, parent-fixed-final.json, fixed-final/ and community-paneled-electronic-appliances-pack-review-v1/. 48 triangles per sprite. Full pack preserves the preceding five-page, 25,067,520-byte four-mip RGBA allocation. All 466 outside-target vertex/normal streams, original metadata and source properties remain exact against the previous cabinet commit. Current 42.22/common layout, registration/dependencies and live primary are retained. Partial pack remains in the private checkout while the game runs; no live/source/map/load-list/save changes. Static/native checks do not establish in-game placement/interaction or measured frame times.

Full native loading passes 468 bindings, zero unresolved, 212,120
triangles, max 1,578, 5 pages and 23.91 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-paneled-electronic-appliances-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against f67fd3624c2f59dfc5959995d4fa1faa9b20998b. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-paneled-electronic-appliances-before-20261118-162709` contains 491 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved paneled-electronic-appliances integration: `5b3c20789a7d48efe9632851b3e6c587f84f4794`.


## Two tall plastic bins: symmetric hollow forms and independent finishes

Parent reviewed both original trash_containers_tk_01_2/3 sprites and audited properties: empty pale-gray tapered bins with rounded corners, rolled rim and four small molded lugs. No lid, bag, wheels or contents are observed or invented. Source ground shadow remains texture art, not a fake support. All original properties and sprite IDs are retained.

Parent restores the accidentally omitted rounded-corner segment, giving a symmetric sixteen-vertex rounded rectangle instead of the builder's asymmetrical fifteen-vertex loop. The folded rim, inward return, actual recessed floor, body taper and finite molded lugs remain separate real surfaces. Parent removes invented random hidden-surface mottling, uses sampled neutral plastic, and corrects actual geometric-normal lighting through source-owned surface finishes. True openings and all intended lug/body joints are verified on the serialized geometry. The source-art dictionary is no longer mutated for palette/verification caches, production-only metadata extras are normalized narrowly, and model descriptions are strings as required by the production API.

The parent caught an actual cache-order color bug: shared base material names reused E-facing projected fields for S and vice versa. Projected texture keys now carry the source-facing namespace. Cold, warm and reverse generator builds match geometry, local UVs and all material pixel bytes with unchanged source hashes and unchanged source-art keys. This evidence-backed requirement is added to BUILDER_CONTRACT.md. Shared open-container finish extraction also preserves every prior approved short-bin vertex, normal, local UV and material pixel byte for all four variants; the explicit baseline snapshot/equivalence audit is retained. It avoids copying the already-verified visibility/exposure/cropped-field implementation into another bin generator.

Independent four section/whole lit source comparisons have IoU .958054..958601 and mean matched RGB error 3.38242, improved from the builder export's 32.7489 lit error. Small upper-shoulder/base contour differences, simpler hidden finish and low-poly corner shading remain explicit. Parent personally viewed both final source pairs and complete native front/rear/side page00. Each actual exported bin has five directed closed positive genus-zero components with no duplicate/degenerate/nonmanifold faces and outward effective normals. Actual triangle-contact graphs prove all four lugs connect to the body; finite underside contact is at Z=0, and center rays through the real opening reach the inner floor at .09975. Final geometry/normals and both formatted production ASTs match independently audited refined-v3.

Evidence: .runtime/model-quality/community-tall-plastic-bins-parent/parent-geometry-v3.json, parent-source-cache-v3.json, parent-final-equivalence.json, shared-finish-equivalence.json, short-baseline/, parent-fixed-final.json, fixed-final/ and community-rounded-tall-plastic-bins-pack-review-v1/. 332 triangles per variant. Full pack retains the preceding five pages and 25,067,520 four-mip RGBA bytes. All 466 outside-target vertex/normal streams, original properties and source metadata remain exact. Current 42.22/common layout and registration/dependencies retained. Partial pack stays private while the game runs; no live/source/map/load-list/save changes. Static/native checks do not establish in-game interaction/placement or measured frame times.

Full native loading passes 468 bindings, zero unresolved, 212,764
triangles, max 1,578, 5 pages and 23.91 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-rounded-tall-plastic-bins-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 5b3c20789a7d48efe9632851b3e6c587f84f4794. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-rounded-tall-plastic-bins-before-20261118-163444` contains 491 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved rounded-tall-plastic-bins integration: `9d927698af6e1d7253734bee14c008ad6a5d132d`.


## Framed wooden crate: real seams, opaque geometry and authored surface

Parent reviewed industry_ddd_01_9 original pixels and all metadata: closed wooden shipping crate with five top boards, five side planks per side, corner stiles, upper/lower rails and pale folded protectors. No Facing/grid is authored; this is one independently placed object, not a grid assembly. All container/stack/table properties remain exact.

Parent opens actual narrow plank seams backed by a load-bearing core instead of overlapping all planks flush. Timbers and corner protectors meet through finite intersections. The recessed five-board top now matches the actual Surface=32 placement plane, .816496495 high, below the raised rim/caps. The reported .408-height concern assumed tile scale1; active stock Core.getTileScale bytecode returns constant2. The installed TileGeometryEditor formula and five independent actual-OBJ rays verify the correct plane; flags are unchanged. Parent fits the actual solid geometry to the original alpha silhouette while preserving both Z=0 and this authored tabletop plane. No source alpha is used to trim away excess geometry or create holes.

Source ownership/raster visibility keeps metal paint on protectors and wood grain on wood, extending each inferred hidden finish from its own sampled surface. Hidden board grain is rectified from source surface coordinates and follows each board/rail direction. Original full-detail visible grain is retained; a half-resolution trial and a flat-metal trial were rejected for inferior appearance. Pixel-center/padded-UV sampling and compensation with real geometric normals improve independent lit RGB error from 14.1582 to 2.49530. Actual source silhouette IoU improves from .946517 to .959486. Small pixel-edge/corner-shoe deviations and inferred hidden grain remain; about .00575 of sampled albedo channels clip at the native lighting gamut, without emission or false normals.

All 58 actual serialized components have directed closed positive genus-zero shells, no duplicate/degenerate/nonmanifold faces and outward effective normals. Triangle contact graphs connect every part to a finite ground support; all five top-board rays hit the exact authored surface. Installed PackLoads/Recipe/Cook probing of the actual final asset gives floor Z=0, 18 downward floor triangles with area .590312522907, and native height .855829179 including raised caps. Actual exported neutral and textured fixed-camera alpha arrays are pixel-exact, proving transparent art conceals no geometry. Parent personally viewed actual neutral F/R/S, final textured F/R/S and the fixed-scale original/final pair.

Full-detail fields share visible wood by orientation, retain small protector patches, and reuse directional inferred grain. Giving this single texture-heavy crate its own small atlas avoids doubling the previous shared page's width. Full pack now uses six pages / 26,460,160 four-mip RGBA bytes: +1,392,640 bytes (+1.328125 MiB), instead of the rejected +5,570,560-byte shared-page layout. The offline exception is scoped to this Community sprite; other owners and their packing are unchanged. One extra atlas page is an explicit texture/batching tradeoff, not a measured frame-time claim. Geometry remains 680 triangles with no runtime scans or Lua changes.

Evidence: .runtime/model-quality/community-industrial-crate-parent/parent-geometry-v6.json, parent-source-cache-v6.json, parent-final-equivalence.json, neutral-final-geometry.json, neutral-final-fixed.png, neutral-final-frs.png, native-floor-final.json, surface-placement-review.json, silhouette-fit.json, parent-fixed-final.json, fixed-final/ and community-framed-wooden-crate-pack-review-v1/. Final geometry/normals equal the reviewed full-detail refined-v6 candidate and formatted production AST is equivalent. Cold/warm geometry/materials, local UVs and original source hashes pass. All 467 outside-target vertex/normal streams and source metadata remain exact. Updated BUILDER_CONTRACT makes neutral opaque source/FRS checks mandatory; every currently refining lane was notified without returning any frozen-family fix to agents.

Current 42.22/common layout, registration and target/Viewpoint dependencies retained. Primary/live remains clean at de4dffdd0b3116add33460e0f9fd4b85d19a9c7f; the game is running and partial Community stays private. No live/source/map/load-list/save writes. Static/native checks do not establish in-game placement, stacking behavior or measured frame times.

Full native loading passes 468 bindings, zero unresolved, 213,434
triangles, max 1,578, 6 pages and 25.23 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-framed-wooden-crate-geometry-delta.json` verifies all 467 outside-target
vertex/normal streams and source metadata against 9d927698af6e1d7253734bee14c008ad6a5d132d. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-framed-wooden-crate-before-20261118-165130` contains 491 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved framed-wooden-crate integration: `2ebc49e026478024a7fb8adf3b93819ee8f99026`.


## Electronic terminals: real console assemblies and source-positioned controls

Parent reviewed both original DylansRandomFurniture02_20/21 canvases, metadata, source-facing previews and actual neutral/textured export views. Source objects are grounded freestanding electronic terminals with an upright green display, inclined control deck, three green deck fields, six small colored controls, three dark round fittings, a raised pale end pad and a lower service panel. Exact function is not established. The fine upper grille pattern is retained as printed source detail; it is not falsely described as a modeled aperture.

Parent reconstructed the builder's oversized slanted screen plates as finite physical screen/bezel rectangles measured on the real front plane, removed floating false speaker-hole geometry and side cheeks, reshaped both pedestal footprints and monitor hoods, and added a continuous closed neck. The console overlaps the housing, and every field/frame/pad/control and service panel has a real joint. Three dark round fittings and all six colored controls are separately modeled with cap centers analytically placed at their original source pixel anchors; serialized projection errors are below .0002 pixels. Source foreground colors remain on their own surfaces instead of being projected onto underlying panels. Hidden case finishes are inferred; no unseen functional parts are invented.

All 23 actual serialized components per facing are directed closed positive genus-zero shells with no duplicate/degenerate/nonmanifold faces. Actual triangle intersection graphs, checking edges in both directions for equal-size shell pairs, connect every component to the grounded pedestal. Source validation initially missed two valid panel joints because its equal-size test was asymmetric; correcting the validator proved the existing intersections without weakening contact criteria. Floor areas are .656600/.652800. Active installed PackLoads/Recipe/Cook probes confirm floor Z=0 and heights 1.969731/2.040556, with finite downward floor caps. All effective normals are genuinely outward. Neutral opaque and textured fixed-camera alpha arrays are identical, so source transparency conceals no excess solid geometry.

Parent corrected half-texel/padded sampling, facing-specific color cache namespaces and normal/exposure compensation. Final exact source comparisons give silhouette IoU .950466..974856 and matched lit RGB MAE 1.61572/1.72239, without emission or false normals. Source-facing geometry, rear/side volumes, both fixed-scale original/final pairs and neutral views were personally inspected. Small outline/edge differences and hidden finish inference remain; these are static/native results, not in-game interaction or frame-time measurements.

Exact nearest-pixel lookup now uses a separable squared-distance transform in bounded offline texture generation, retaining the original first-seed tie priority. Three meaningful regressions compare tie order, exhaustive randomized small grids and invalid inputs against brute force. Independent actual-model equivalence proves geometry/normals/local UVs/descriptions/material sizes and all pixel bytes exact across four approved short bins, two approved tall bins, the approved crate and both pre-packing terminal candidates. On those checks the crate falls from 10.91s to .44s and each terminal from 37-39s to .52-.54s; these are offline generation timings only. Original art bytes/keys and cold/warm/reverse generation remain exact.

Canonicalizing signed-zero normal group keys removes duplicate coplanar texture fields. Solid-color fields now use one source texel without reducing print detail. Grouping the detailed crate and terminals on the final existing page avoids the initial shared-page allocation increase: final six pages allocate 27,852,800 four-mip RGBA bytes, +1,392,640 over the preceding crate commit rather than +5,570,560. Full pack loads 468 bindings and 214,322 triangles, max 1,578; each terminal has 468 triangles. All 466 outside-target vertex/normal streams and source metadata remain exact. No changes to other owners' packing.

Evidence: .runtime/model-quality/community-electronic-screens-parent/parent-geometry-v9.json, parent-source-cache-v9.json, parent-final-equivalence.json, nearest-real-model-equivalence.json, nearest-benchmark.json, native-floor-final.json, neutral-final-geometry.json, neutral-final-frs.png, parent-fixed-final.json, fixed-final/ and community-supported-electronic-terminals-pack-review-v1/. Current 42.22/common layout, dependencies and registration remain validated. Game remains running; partial Community stays private and the clean primary/live commit de4dffdd0b3116add33460e0f9fd4b85d19a9c7f is unchanged. No source/map/load-list/save changes.

Full native loading passes 468 bindings, zero unresolved, 214,322
triangles, max 1,578, 6 pages and 26.56 MiB four-mip RGBA.
All 313 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-supported-electronic-terminals-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 2ebc49e026478024a7fb8adf3b93819ee8f99026. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-supported-electronic-terminals-before-20261118-180313` contains 493 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved supported-electronic-terminals integration: `3322df5cbac4ec6b8921981892ae70ffb5c6bbd7`.


## Yellow bollard: source-shaped crown and worn paint

Parent reviewed the single city_deco_tk_01_8 source canvas and exact metadata. This is a slim round yellow post with a rounded crown, worn lower paint and a ground shadow. The old broad square base has no source support. Builder's physical source fit is retained: radius .083, crown top .947, circular floor at Z=0, center (-.37491,-.36709). Shadow pixels are excluded from solid geometry; no flange, chain or unseen hardware is invented.

Parent replaces approximate height-based exposure and an incorrectly sampled source-plane finish with a bounded cylindrical texture field. Actual mesh triangle interpolation maps the original visible paint into periodic object-space UVs; real outward smooth vertex normals determine the native Lambert compensation. Genuine geometric face visibility, rather than interpolated shading normals, selects source-facing paint. Hidden rear continues a plain opaque yellow sampled from the body under the measured source-facing light, with native shading retained. A trial that inferred rear horizontal paint bands and left a false pale cap stripe was rejected. The unseen rear/underside finish remains inferred, not claimed as observed. Correct padded pixel-center sampling preserves the original lower wear. No source art or alpha is modified.

Actual fixed-source comparisons give silhouette IoU .941079 including the original ground shadow; remaining shadow/raster edge differences are documented rather than converted into a broad solid foot. Mean lit RGB error improves from the independent builder-export measurement 7.67784 to 2.93122. About .052886 of sampled albedo channels clip at the native lighting gamut for this very bright yellow; no emission or false normals. Parent personally inspected source/final, textured and opaque-neutral export views. Fully opaque neutral/textured alpha arrays are identical, proving no hidden alpha cutout.

The actual exported model has one directed closed positive genus-zero shell, 334 triangles, no duplicates/degenerate/nonmanifold faces, unit outward smooth normals and a finite circular floor cap. Native PackLoads/Recipe/Cook gives minZ0, maxZ.947000027 and 22 downward floor triangles of area .021396048259. Source hashes/keys are unchanged; local UVs and cold/warm/fresh geometry/material determinism pass. The strict source-property assertion accepts only the three known offline grid/standing annotations added by the pack builder; all actual original properties must remain exact.

Evidence: .runtime/model-quality/community-yellow-bollard-post-parent/parent-geometry-v3.json, parent-final-equivalence.json, native-floor-final.json, parent-fixed-initial.json, parent-fixed-final.json, fixed-final/, neutral-final-geometry.json, neutral-final-frs.png and community-rounded-yellow-bollard-pack-review-v1/. Final serialized vertices/normals equal independently reviewed refined-v3 and production AST is equivalent. All 467 outside-target vertex/normal streams and source metadata remain exact. Full pack uses six pages and unchanged 27,852,800 four-mip RGBA bytes. Current 42.22/common, dependencies and registration validated; clean primary/live stays at de4dffdd0b3116add33460e0f9fd4b85d19a9c7f while the game runs. No live/source/map/load-list/save mutation. In-game interaction/placement and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 214,616
triangles, max 1,578, 6 pages and 26.56 MiB four-mip RGBA.
All 313 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-rounded-yellow-bollard-geometry-delta.json` verifies all 467 outside-target
vertex/normal streams and source metadata against 3322df5cbac4ec6b8921981892ae70ffb5c6bbd7. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-rounded-yellow-bollard-before-20261118-182420` contains 493 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved rounded-yellow-bollard integration: `b893c598cd4a8991fc6b1ff3fc31a24d800c201e`.


## Domed galvanized refuse bin: supported flap, true aperture and smooth shell

Parent reviewed trash_containers_tk_01_10's original restored source and cap close-up, exact metadata, initial and final actual OBJ source-facing/neutral/textured views. The source shows a cylindrical galvanized bin, rounded crown and curved access flap with a dark outline. The four raised hinge/tab boxes on the builder's dome created two dark dots absent from the original; parent removes them. The physically closed flap remains seated through a real shell joint. No wheels, liner, handles or unobserved fasteners are invented; hidden rear/interior/underside finish is inferred.

Parent reduces the over-dense 64-sided, 16-ring draft to a 24-sided, 12-ring shell while retaining the crown, rolled shoulder, real wall thickness, recessed floor and service aperture. Two closed components replace six; total triangles fall from 4,300 to 1,336. Genuine smooth outer normals continue across front/rear material boundaries, with the floor kept flat and outward. Native-light compensation uses actual interpolated vertex lighting; no false normals or emission. Source alpha no longer multiplies edge RGB over an invented gray field. Exact nearest-source continuation extends opaque physical finishes; all original art bytes stay untouched. Visible source fields are cropped to their actual projected footprint without reducing detail, and inferred rear/interior tones derive from observed body pixels.

Independent source comparisons improve silhouette IoU .980577 to .983376 and matched lit RGB MAE 2.10506 to 1.40309. About .000874 of sampled albedo channels clip at the native lighting gamut. The remaining one-pixel curved outline/shadow deviations are documented rather than hidden by alpha. Parent personally viewed original/final pairs, neutral and textured front/rear/side volumes. Actual neutral opaque and textured fixed-camera alpha arrays match exactly.

Both serialized components have directed closed positive genus-zero shells, no duplicate/degenerate/nonmanifold faces and unit outward effective normals. Symmetric actual triangle-contact testing proves the curved flap is supported by the grounded shell. Removing the flap from a physical ray lets the ray enter the real service cut and hit the rear interior; adding the flap hits its exterior first. A separate ray hits the recessed interior floor at Z=.024. Actual PackLoads/Recipe/Cook gives minZ0, maxZ1.042000055, 24 downward floor triangles and finite area .138274577539. Exact source hashes/keys, local UVs and cold/warm/fresh geometry/material determinism pass. Final serialized vertices/normals match independently reviewed refined-v3 and formatted production AST is equivalent.

Evidence: .runtime/model-quality/community-domed-garbage-bin-parent/source-cap-detail.png, parent-geometry-v3.json, parent-final-equivalence.json, native-floor-final.json, parent-fixed-initial.json, parent-fixed-final.json, fixed-final/, neutral-final-geometry.json, neutral-final-frs.png and community-domed-refuse-bin-pack-review-v1/. All 467 outside-target geometry/normal streams and all source metadata remain exact. Full native pack: 468 models, 215,916 triangles, max 1,578; six pages and unchanged 27,852,800 four-mip RGBA bytes. Current 42.22/common packaging, dependencies and registration remain validated. The running game's clean primary/live commit de4dffdd0b3116add33460e0f9fd4b85d19a9c7f remains unchanged; partial Community stays private. No source/map/load-list/save changes. Native/static results do not prove in-game interaction, placement or measured frame times.

Full native loading passes 468 bindings, zero unresolved, 215,916
triangles, max 1,578, 6 pages and 26.56 MiB four-mip RGBA.
All 313 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-domed-refuse-bin-geometry-delta.json` verifies all 467 outside-target
vertex/normal streams and source metadata against b893c598cd4a8991fc6b1ff3fc31a24d800c201e. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-domed-refuse-bin-before-20261118-183038` contains 493 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved domed-refuse-bin integration: `b968e34afe18b995b0faf64fc71d54431a1dbf27`.


## Large plastic bins: true open interiors and source-fitted bodies

Parent inspected both trash_containers_tk_01_8/9 original canvases, exact properties and source/actual/neutral views. These are two independent content/finish variants without Facing or grid metadata: a black-lined open bin and an uncovered gray open bin. The builder interpreted the gray interior as a solid lid and filled both openings with inserts. Parent removes those caps, preserving a real deep cavity and floor. The black liner's observed wrinkles follow the curved rim and true interior wall as a source finish, rather than a flat cover. Separate cloth thickness and unseen construction are not resolved by the source. Material/scrap property names do not justify inventing visible contents; every original property remains unchanged.

Parent corrects the body from excessive taper to source-measured nearly straight sides and a wider rounded foot. Centering at the real tile origin removes a 1.28-pixel source-anchor error without floating the model. The side tabs are narrowed and lowered to their observed silhouette, with supported transverse pins. The uncovered gray rim is slightly lower, matching its own original. The inner rolled profile now joins the body continuously, with a finite structural overlap instead of a visible false ledge. The actual foot remains Z=0 throughout.

Radial density falls from 64 to 24 while preserving the rolled rim, molded foot, body wall and ears. Separate inner-wall, floor and shoulder materials prevent UV collisions. Original paint, wear and black liner folds are sampled on actual source-visible surfaces with correct pixel-center/padded periodic coordinates. Occluded texels continue only their own surface's observed paint; hidden areas use sampled inferred plastic. Real interpolated smooth normals determine compensation, with zero observed albedo clipping. Random grain and approximate fixed exposure are removed. The original cache mutated source_art with derived images and keys; parent keeps all textures in the supplied per-build image dictionary. Both original art bytes and source keys stay exact under cold/warm/reversed generation.

Independent actual source comparisons improve silhouette IoU .931704/.920483 to .971658/.969467. Matched lit RGB MAE improves 5.03498/4.40189 to 2.34041/1.48266. Parent personally viewed both final source pairs, textured/neutral front/rear/side and actual interiors. Neutral opaque/textured fixed-camera alpha arrays are identical; source transparency creates no shape or fake opening. Remaining small rim/ear edge differences and inferred rear/interior depth are documented.

Each actual serialized model has six directed closed positive components: hollow body, annular rolled rim, two tabs and two pins. The rim is a genuine genus-one solid ring; the other components are genus zero. No duplicate/degenerate/nonmanifold faces. Actual triangle-contact graphs connect all six to the grounded body. Three independent vertical rays per model pass through the real opening to the interior floor at Z=.1. All effective normals are unit and outward. Native PackLoads/Recipe/Cook gives minZ0, heights .904999971/.880299985, 22 downward floor triangles each and finite contact area .279524511994. Local UVs, exact source hashes and cold/warm/reverse material/geometry determinism pass. Final geometry/normals equal independently reviewed refined-v6 and formatted production AST is equivalent.

Combined geometry falls from the builder's 5,974 to 1,752 triangles, 876 per model. Full native pack: 468 bindings, 217,500 triangles, max 1,578. The first integration doubled a full shared atlas page, allocating 33,423,360 four-mip RGBA bytes. Keeping this detailed pair on a separate small page retains original detail at 29,245,440 bytes across seven pages: +1,392,640 (+1.328125 MiB) over the preceding family instead of +5,570,560. Combining all five detailed models into one page was measured and rejected as less memory-efficient. The extra page is an explicit texture/batching tradeoff, not a measured frame-time improvement. Other owners' packing is unchanged.

Evidence: .runtime/model-quality/community-large-plastic-bins-parent/parent-geometry-v6.json, parent-source-cache-v6.json, parent-final-equivalence.json, native-floor-final.json, shared-page-fit.json, parent-fixed-initial.json, parent-fixed-final.json, fixed-final/, neutral-final-geometry.json, neutral-final-frs.png and community-open-large-plastic-bins-pack-review-v1/. All 466 outside-target vertex/normal streams and all original source metadata remain exact. Current 42.22/common packaging, registration and dependencies validated. Game remains running; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f unchanged, partial Community stays private. No live/source/map/load-list/save changes. In-game placement/interaction and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 217,500
triangles, max 1,578, 7 pages and 27.89 MiB four-mip RGBA.
All 313 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-open-large-plastic-bins-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against b968e34afe18b995b0faf64fc71d54431a1dbf27. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-open-large-plastic-bins-before-20261118-184729` contains 493 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved open-large-plastic-bins integration: `71d80596300ec1cf2bce0c3cbf449445e8e80231`.


## Recording equipment cabinets: grounded case, real annular fixtures and original controls

Parent inspected both DylansRandomFurniture02_32/33 restored originals, rectified front landmarks and actual source/neutral/textured exports. The source shows a closed gray equipment case, dark crown, framed upper label/display, four silver-ringed fixtures, blank bay, bright shelf rail, red console markings and two lower dark panels. The builder's dominant circular dial and reel spokes are not substantiated by the source and are removed. Fine console markings remain original printed detail. The exact equipment function and unseen rear construction are not claimed as known.

Parent rebuilds the front around continuous jambs and single shared horizontal rails, finite recessed panels, four closed annular fixtures and recessed backing centers. This removes duplicated frame seams instead of hiding coplanar caps. The case is fitted to measured source width, crown, floor and side corners: crown1.89, body base.04 and small declared per-facing horizontal source-anchor corrections. Floor stays Z=0. Fixture circles are built after the case adjustment so their object-space cross-sections remain genuinely circular. Each cap center analytically projects to its declared source landmark; serialized round-trip errors are below .0002 pixels. Outer/inner radii .064/.038 are independently verified on all actual annuli.

Each serialized model has 28 directed closed positive components, including four genuine genus-one annular solids, no duplicate/degenerate/nonmanifold faces and real outward unit normals. Actual triangle-intersection/inside tests and opposing coplanar triangle-overlap areas prove every part connects to the grounded plinth. The cap-contact validator is independently checked on overlapping/disjoint/edge-only/separated/same-normal and tilted cases; nested supporting caps are not mistaken for gaps by an edges-only test. Rays through all four fixture centers hit the actual dark backing .00675 behind the rim, while offset rays hit the solid annular front. These are shallow geometric recesses, not painted holes. Native PackLoads/Recipe/Cook confirms minZ0, maxZ1.889999986, two downward floor triangles and area .350548559269 per model.

Parent replaces averaged/grainy side swatches with original visible wear and preserves each facing's source pixels in separate cache namespaces. Shared opaque-surface finishing now supports per-material provenance, so fixture paint stays off underlying panels. Real-normal exposure and padded pixel-center sampling preserve the original controls without emission. Independent actual comparisons improve silhouette IoU .943564/.943638 to .980550/.983098 and lit RGB MAE 24.47562/20.52735 to 1.57993/1.86019. Only about .000276 of sampled albedo channels clip on the second facing; the first has no clipping. Small edge/hardware discrepancies and hidden finish inference remain. Parent personally viewed both final fixed-scale source pairs and textured/neutral front/rear/side. Actual opaque-neutral/textured source-camera alpha arrays are identical.

The finish helper is extracted from the already approved electronic-terminal generator with its default behavior retained. An exact four-model comparison preserves every face, normal, local UV, description, material key/dimension/mode and pixel byte for both approved terminals and both cabinet geometries when using the original versus shared function. Both original artwork bytes and source keys remain exact; cold/warm/reverse geometry/material generation and local UV checks pass. Final geometry/normals equal independently reviewed refined-v5 and formatted production AST is equivalent.

The rebuilt cabinets use 800 triangles each instead of the builder's 1,840, retaining observed structure and reducing both to 1,600 total. Full native pack loads 468 bindings / 219,052 triangles, max 1,578. The initial integration doubled a shared page to 34,816,000 four-mip RGBA bytes. Sharing the existing compact large-bin page retains all source detail at 30,638,080 bytes over seven pages: +1,392,640 (+1.328125 MiB) over the previous family instead of +5,570,560. This is measured allocation, not measured FPS. Other owners' packing is unchanged.

Evidence: .runtime/model-quality/community-recording-towers-parent/parent-geometry-v5.json, parent-source-cache-v5.json, parent-final-equivalence.json, shared-finish-equivalence.json, paired-page-fit.json, native-floor-final.json, parent-fixed-initial.json, parent-fixed-final.json, fixed-final/, neutral-final-geometry.json, neutral-final-frs.png and community-recording-equipment-cabinets-pack-review-v1/. All 466 outside-target vertex/normal streams and all original properties/source metadata stay exact. Current 42.22/common packaging, registration and dependencies validated. Running game's clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f remains unchanged; partial Community stays private. No live/source/map/load-list/save changes. In-game placement/interaction and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 219,052
triangles, max 1,578, 7 pages and 29.22 MiB four-mip RGBA.
All 313 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-recording-equipment-cabinets-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 71d80596300ec1cf2bce0c3cbf449445e8e80231. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-recording-equipment-cabinets-before-20261118-191230` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved recording-equipment-cabinets integration: `741b34943738aff30a7bcba3f9a77d8cd74f4d71`.


## Industrial cargo: complete carton tiers and supported sealed drums

Parent inspected all three unchanged restored originals, source landmark grids and actual exported fixed-camera/textured/opaque-neutral front/rear/side views. industry_tk_02_31 is four sealed brown fiber drums with rolled gray metal rims and flat lids; _32 has a two-by-two footprint and FOUR tiers (sixteen cartons, eight source-visible handling arrows), and _33 has eight cartons in two tiers. The builder incorrectly used six cartons on a non-square footprint for _32; fitting only the outer bounds hid a wrong front/side corner. Parent rebuilds the full tiers around a square footprint and source corner U64, with two finite wrapping straps aligned to source columns U26/U52. There are no invented wheels, cart, openings or contents.

Each carton is a closed economical beveled solid with a smaller bottom cap, allowing actual opposing-cap support without duplicated shared faces. Horizontal and vertical seams are real geometry. Strap segments overlap at finite joints without coincident floor edges. Each drum is one closed 28-sided profiled shell with a sealed flat lid, small rolled rim and real smooth normals. Increased center spacing prevents adjacent rims intersecting. Paper, rim and lid own separate source-projected material fields; gray cap pixels no longer spill onto the paper sides. Unseen paper continues between observed plain-paint boundary colors, preserving native shading. Hidden construction/finish remains inferred.

The active stock IsoObject bytecode establishes that getSurfaceOffsetNoTable includes Surface even without IsTable, and addItemToObjectSurface uses it. Existing tile-scale/Viewpoint conversion makes authored Surface32 equal Z0.8164964952. Both the drum flat lids and short carton stack top are put at that actual support plane; floor stays Z0 and the drum rolled rim rises only to .8262425. The raw source artwork instead implies lower tops (.72/.78 approximately). This is an explicit source-art versus authored-placement discrepancy: parent preserves the original gameplay properties and physical support, with a reversible texture reference correspondence and balanced XY anchor. The raw fixed-camera comparison retains the resulting height mismatch; it is not hidden by moving the camera or adding an invisible platform. No source flags or source artwork are changed.

Serialized directed-closure QA finds four positive drum components, twenty-four positive tall-stack components (16 cartons/8 strap segments) and eight positive short-stack components, no duplicate/nonmanifold/degenerate faces, finite outward unit normals and valid local UVs. Actual triangle contact/intersection and independently checked opposing coplanar triangle-overlap prove every part is supported from the ground. Real flat Surface32 support areas exceed .4 on drums and .61 on the short stack. Native PackLoads/Recipe/Cook confirms floor Z0 and finite downward floor areas .539611/.615340/.577260, heights .826242507/1.640957355/.816496491. The family uses 1,328/800/352 triangles (2,480 total), under the per-sprite cap.

Independent fixed-scale actual-export comparison improves tall-stack IoU .942677 to .996036 and lit RGB MAE20.1801 to2.42905; short-stack IoU .973980 to .963357 due to the required support-height change, RGB18.5365 to4.70397. Drums IoU .983713 to .917557 for the same declared-height reason, RGB14.2447 to8.43976. Zero measured albedo highlight clipping. Parent personally inspected all final textured/neutral views and source pairs; actual opaque-neutral and textured source-camera alpha arrays are identical. Remaining raw-reference silhouette residuals and hidden finish uncertainty are recorded, rather than counting a shifted-camera score as source agreement.

Shared opaque finishing gains opt-in reference-space correspondence and raw hidden albedo. Default output stays exact for all four already approved terminals/recording cabinets: all faces, normals, local UVs, descriptions, material names/sizes/modes and pixel bytes. Cropped nearest-field generation is independently checked against a brute-force full-canvas oracle including seed-order ties. Three meaningful regression tests cover correspondence, hidden-albedo lighting and exact cropped fields; the full 316-test suite passes. Source keys/metadata/art hashes remain exact and cold/warm/reversed builds retain identical geometry, descriptions and all material bytes. Formatted production AST and final serialized geometry/normal streams equal the independently reviewed candidate.

Full native pack loads 468 bindings, zero unresolved, 220,668 triangles, maximum1,578. The first packing used36,208,640 four-mip RGBA bytes; a measured compact group with the existing bins/recorders reduces this to33,423,360 over seven pages, preserving every source detail. Increase over the previous family is2,785,280 bytes instead of5,570,560. Other owners' packing order is unchanged. This is measured allocation, not measured FPS.

Evidence: .runtime/model-quality/community-industrial-cartboxes-parent/ refined-v4/, parent-geometry-refined-v4.json, parent-source-cache-final.json, parent-fixed-builder-final.json, parent-fixed-final.json, fixed-final/, neutral-final-frs.png, neutral-final-geometry.json, native-floor-final.json, parent-final-equivalence.json, production-refined-equivalence.json, shared-default-equivalence.json, compact-page-fit.json and placement/IsoObject-active-bytecode.txt. Integration delta preserves all465 outside-target vertex/normal streams and all original source metadata/properties. Current42.22/common packaging, dependencies, registration and source hashes pass. Partial Community remains private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f stays unchanged. No live/source/map/load-list/save changes. In-game placement, interaction and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 220,668
triangles, max 1,578, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-industrial-cargo-geometry-delta.json` verifies all 465 outside-target
vertex/normal streams and source metadata against 741b34943738aff30a7bcba3f9a77d8cd74f4d71. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-industrial-cargo-before-20261118-200850` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved industrial-cargo integration: `9c220088d87db647093548c2be0ebb9e883c7aad`.


## Garden spades: real round handles, open grip and grounded blade

Parent inspected both unchanged restored source crops/canvases and actual exported source/textured/opaque-neutral front/rear/side views. DylansGardenStuff01_36/37 are mirrored standing spades with green through-opening D-grips, pale wooden handles, metal sockets/shafts and broad thin steel blades. No Facing/grid metadata is invented. Both original sprite properties, including the missing PickUpWeight on37, remain exact.

The builder used densely sampled extruded pixel contours for all four parts. Independent coordinate-based closure found coincident four-valence edges at the adjacent handle caps, and the blade was slightly above the floor. Parent replaces both wooden and steel handle sections with economical twelve-sided tapered round sweeps, finite overlapping joints and original source paint on the observed surfaces. The grip uses24 radial samples instead of128 and the blade contour is simplified with bounded .55-source-pixel error. Its small bottom edge is flattened below Z.007 to the true floor plane without an added platform or offset. Printed shade variations remain source detail; the unseen plain surfaces use original sampled colors with native shading.

The source image defines solid contours and the grip opening, while all actual model materials are now opaque: nearest original paint extends only the otherwise transparent texture margins. Atlas alpha cannot hide excess geometry or make the grip hole. Each exported spade has four directed closed positive components, exactly one genus-one grip shell, zero duplicates/degenerate/nonmanifold faces, finite outward unit normals and valid local UVs. Actual triangle-contact/inside tests prove grip/wood, wood/shaft and shaft/blade joins. A ray through the original grip-hole center remains empty through the entire solid, while a band ray hits the grip. Native PackLoads/Recipe/Cook confirms minZ0, maxZ1.105385303, two downward floor triangles and finite floor areas .000809545091/.000809655646. These are thin resting blade edges, not an invented foot.

Both models use436 triangles instead of1292:872 total, a66.3% family reduction. Independent fixed-camera actual exports have IoU .950269 for both, lit RGB MAE1.81660/1.85243 and zero measured highlight clipping. The small source-edge residual includes the contour simplification and real handle cross-section; the raw fixed source camera is retained. Parent personally inspected both final source pairs and textured/neutral views; their source-camera alpha arrays are identical. Shape openings, surface depth and contact therefore do not depend on texture transparency. Hidden depth/construction remains inferred from the only two mirror references.

Exact source keys/metadata/art hashes and cold/warm/reverse geometry, descriptions and every material byte pass. Formatted production AST and final serialized vertex/face/normal streams equal the independently reviewed refined-v2 candidate. Ruff F821/F823 and all316 offline regression tests pass. Full native pack loads468 bindings, zero unresolved,221518 triangles, max1578; texture allocation stays seven pages/33423360 four-mip RGBA bytes, with no increase from the previous family. Other owners packing is unchanged. This allocation/triangle evidence is not a measured FPS claim.

Evidence: .runtime/model-quality/community-garden-spades-parent/ refined-v2/, parent-geometry-refined-v2.json, parent-source-cache-final.json, parent-fixed-final.json, fixed-final/, neutral-final-frs.png, neutral-final-geometry.json, native-floor-final.json, production-refined-equivalence.json and parent-final-equivalence.json. Full integration preserves all466 outside-target vertex/normal streams and all original source metadata/properties. Current42.22/common packaging, registration, dependencies and source hashes pass. Partial Community stays private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f is unchanged. No live/source/map/load-list/save changes. In-game placement/pickup and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 221,518
triangles, max 1,578, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-garden-spades-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 9c220088d87db647093548c2be0ebb9e883c7aad. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-garden-spades-before-20261118-203348` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved garden-spades integration: `ebf9430e4438a74dac4c9f2e4cd0548eebe836ea`.


## Yellow industrial machines: four original views, rectangular case and real controls

Parent inspected all four restored source crops/canvases, measured top/case/fixture landmarks, and reviewed the actual exported fixed-camera, textured and fully opaque-neutral front/rear/side views. industry_tk_02_0..3 are S/W/N/E views of a yellow floor machine with a black adjustment knob, THREE red/green/red indicators, pale control panel, five rounded side louvers, two painted lower bands and a power cable on the opposite side. Its precise industrial function remains unclaimed. No source sprite/property/grid/facing changes are made.

The draft's square .60x.60 case matched outer bounds while putting the front/side corner in the wrong place. Parent reconstructs the real rectangular .6875x.50 footprint, height58/78.383666=.739950, canonical bounds X[-.46875,.21875],Y[-.46875,.03125], and the original per-facing XY anchors. Every one of the16 declared source top corners agrees with its actual serialized counterpart within .0001 source pixels, including the44px/32px face split. These are measured source-pixel boundaries and serialization errors, not a claim of subpixel certainty in the original artwork. All three actual indicator cap centers likewise match the declared source landmarks. Floor stays Z0 and all four facings use one rigid coherent assembly.

Parent removes an unsubstantiated extra small switch, rebuilds the source-positioned knob as one closed profiled solid, adds the missing third indicator, and places the real pale panel at its source position. The vent is rebuilt to its source height and width, with five closed rounded louver solids and real smooth normals. A ray hits a louver front .025 above the cabinet face; an adjacent gap ray reaches the actual blind backing .003 above it, proving .022 of real recess depth rather than an alpha hole. The cable/gland follow the observed opposite-side curve and attach to the case. Physical knob, cable and louver normals remain real; there is no emission or flattened lighting.

The synthetic noisy swatches are replaced with original case paint, dirt, wear, rim lines and bands from all four views. Each facing prioritizes its own observed finish and recovers reverse finishes from the other actual references. Foreground fixtures are removed from the underlying paint field using source-colored paint neighbors, preventing doubled vent/dial/cable pixels on the case. Only derived fields are changed; original source keys, RGBA bytes and metadata remain exact. Rounded metal/cable surfaces use conservative own-source solid albedo with real shading. Exact hidden construction and unseen paint remain inferred.

Actual coordinate-based directed closure finds22 positive genus-zero components per facing, no duplicate/nonmanifold/degenerate faces and finite outward unit normals. The canonical triangle-intersection/inside/opposing-cap contact graph connects every part to the grounded case; all four actual serialized assemblies independently match the same rigid geometry. Native PackLoads/Recipe/Cook proves minZ0, maxZ.739950120, six downward floor triangles and finite floor area.3493659997 per facing. The family uses532 triangles each/2128 total instead of the builder's roughly700 each, retaining all observed detail economically.

Independent actual-export fixed-camera comparisons improve source IoU .911161/.896943/.909408/.892257 to .968499/.964000/.965471/.965017. Lit RGB MAE improves23.7203/29.7268/23.6243/26.6783 to6.29129/4.33454/3.29198/3.93302. Highlight clipping is zero except .0001293 of sampled channels on E. Small hardware/soft-edge/cable residuals remain. Parent personally inspected all final source pairs and actual textured/neutral views; all source-camera alpha arrays are identical with fully opaque materials, so source alpha cannot hide geometry or substitute for vent gaps.

Original source keys/hashes, cold/warm/reverse faces/normals/descriptions and every material pixel pass. Local UVs pass; extended derived source fields retain original trim correspondence without UVs escaping their material. Formatted production AST and final serialized vertex/face/normal streams match the independently reviewed candidate. Ruff F821/F823 and all316 offline regressions pass. Native full pack loads468 bindings, zero unresolved,223070 triangles, maximum1578. Sharing identical inferred albedo fields avoids hundreds of padded per-normal duplicates without changing their color or actual normals. Measured compact packing fits the four machines on the existing page with bins/recorders/cargo: seven pages and33423360 four-mip RGBA bytes, ZERO allocation increase. An earlier packing attempt required doubling that page; it was rejected. Other owners' packing is unchanged. This is measured allocation and static geometry, not measured frame times.

Evidence: .runtime/model-quality/community-industrial-machines-parent/ source-contact-4x.png, all four source-grid images, refined-v8/, source-landmarks-final.json, parent-geometry-refined-v8.json, parent-source-cache-final.json, native-floor-final.json, parent-fixed-builder-final.json, parent-fixed-final.json, fixed-final/, neutral-final-frs.png, neutral-final-geometry.json, compact-page-fit.json, production-refined-equivalence.json and parent-final-equivalence.json. Full integration delta preserves all464 outside-target vertex/normal streams and every original source property/metadata value. Current42.22/common packaging, registration, dependencies and source hashes pass. Partial Community remains private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f stays unchanged. No live/source/map/load-list/save changes. In-game placement/interaction and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 223,070
triangles, max 1,578, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-industrial-machines-geometry-delta.json` verifies all 464 outside-target
vertex/normal streams and source metadata against ebf9430e4438a74dac4c9f2e4cd0548eebe836ea. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-industrial-machines-before-20261118-203921` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved industrial-machines integration: `c9963bb044a49dd73c50d5788037356945ecfad0`.


## Open and closed safes: visible supported contents, true recesses and correct tabletop offset

Parent inspected all four restored original crops/canvases and grid landmarks, plus actual exported fixed-camera/textured/opaque-neutral front/rear/side views. DylansRandomFurniture02_24/25 are light-gray open safes with four right-hand drawers, a dark left item above pale contents, upper brass hardware and a hinged leaf with an inset panel.26/27 are closed charcoal safes with small dark dials and bright lock fittings. The exact identity of the indistinct contents and unseen interior construction remains inferred. All original IDs/properties/facings are retained.

The initial candidate depended on raw projected source paint for much of its apparent interior, with foreground pixels smeared over the tops and reverse surfaces. Parent replaces synthetic jitter and smeared fields with unchanged originals' measured flat paint modes and sampled metal/brass/contents colors, retaining genuine normals and native shading. All materials are opaque one-pixel albedo fields shared by exact color, so alpha cannot manufacture the opening or conceal excess geometry. The source's plain flat top/side paint is retained; there are no invented labels, emission or flattening of normals. Hidden finishes remain conservative source-derived paint.

Parent refits the open case proportions/anchors, gives the two source facings coherent .421006-high bodies after placement, and reconstructs the leaf's real horizontal/edge-on orientation and full width. The leaf now has a closed stepped shell and genuine shallow inset instead of a dark box protruding in front of it. Actual rays prove panel depths .00593256/.00589735 behind the outer face. Frame rails are narrowed to expose the source interior. Overlapping tray floors and drawer fronts previously filled the gaps; the four real trays/fronts now have separate visible spaces. The dark and pale contents are moved forward into the actual reference-visible bay and sit on real supporting solids; the upper fixture overlaps its mount. Closed-safe handle pegs are extended back into the door to fix independently confirmed floating parts. Circular lock and hinge cross-sections are corrected after the facing-specific scales rather than allowing elliptical cylinders.

Actual serialized coordinate-based directed closure finds30 positive genus-zero components per open safe and five per closed safe, with no duplicate/nonmanifold/degenerate faces and finite outward unit normals. Exact triangle intersections/inside tests and independently checked opposing-cap overlap connect all70 components to their support base. All measured lock/pull/hinge cross-sections are circular within .0000002 model units. Both door inset rays hit the real backing behind the frame; no alpha is involved. Actual neutral and textured source-camera alpha arrays are identical for all four exports. Parent personally inspected every final source pair and textured/neutral view.

All four have IsTableTop + IsSurfaceOffset + Surface34. Active vanilla ISMoveableSpriteProps subtracts34 from renderYOffset for floor placement; the installed WorldMesher.rise adds renderYOffset/96*2.4494896. The packed PackGather path passes that rise into Recipe.model without a second Surface lift. Therefore the correct authored base is34/96*sqrt(6), not zero or34 inches. Headless loading through actual PackLoads/Recipe/Cook proves floor bases at .000000060, six downward floor triangles each and finite floor areas .123539/.118637/.239559/.223855. On a64-pixel support the same actual models land at1.632993102, with no geometry or binding change. This is static installed-code/recipe evidence; in-game placing is still untested. The model skill now records this verified flag-dependent offset rule and the requirement to test both floor and table routes.

Independent final fixed-camera comparisons improve open-safe IoU .840433/.759155 to .928797/.902616 and lit RGB MAE28.2500/28.7522 to14.3785/13.0159. Closed-safe IoU stays .951369/.924498 while RGB MAE6.48747/6.53102 improves to3.86989/3.46758. No measured highlight clipping. Open-source soft edges, tiny blurred fittings, the source's imperfect isometric top perspective and unknown contents retain visible residuals; no independently fitted camera or extra anchor hides them. The source-resolvable structure, four drawers, supports and bounded recesses are actual geometry.

The family uses496 triangles per open safe and172 per closed safe:1336 total, only8 above the builder's1328 while adding two true inset wells and fixing all supports. Source keys/RGBA/metadata and cold/warm/reverse faces/normals/descriptions/all material pixels remain exact. Local UVs pass; formatted production AST and final serialized vertex/face/normal streams equal the independently reviewed refined-v9. Ruff F821/F823 and all316 offline regressions pass. Full native pack loads468 bindings, zero unresolved,224358 triangles, maximum1578, seven pages/33423360 four-mip RGBA bytes: no texture allocation increase. Other owners' packing is unchanged. These are static allocation/geometry checks, not measured frame times.

Evidence: .runtime/model-quality/community-safes-parent/ all four source-grid images, refined-v9/, parent-geometry-refined-v9.json, support-refined-v9.json, parent-source-cache-final.json, native-floor-final.json, native-table64-final.json, NativeOffsetFloorProbe.java, PackGather-active.txt, parent-fixed-builder-final.json, parent-fixed-final.json, fixed-final/, neutral-final-frs.png, neutral-final-geometry.json, production-refined-equivalence.json and parent-final-equivalence.json. Active WorldMesher bytecode evidence is also retained in the frozen builder lane. Full integration preserves all464 outside-target vertex/normal streams and every original property/source-metadata value. Current42.22/common packaging, dependencies, registration and source hashes pass. Partial Community stays private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f is unchanged. No live/source/map/load-list/save changes. In-game interactions, placement and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 224,358
triangles, max 1,578, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-safes-geometry-delta.json` verifies all 464 outside-target
vertex/normal streams and source metadata against c9963bb044a49dd73c50d5788037356945ecfad0. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-safes-before-20261118-205912` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved safes integration: `b277a8735bd435910ce60eaa3924cd2a7ba4e6e6`.


## Desk lamp: supported arm, genuinely hollow shade and verified tabletop placement

Parent inspected the untouched original source and final actual exported fixed-source, textured and opaque neutral reverse views. The reference is a chamfered metal foot, upright with pivot, slightly rising horizontal arm, small top mount and dark curved bell shade. The builder had compensated Surface34 only in texture/QA coordinates; its actual floor-authored mesh would land below the placement plane. Parent authors the real base at34/96*sqrt(6), retaining IsTableTop/IsSurfaceOffset and all original properties. The installed PackLoads/Recipe/Cook path proves floor min .000000060 and table64 min1.632993102, six actual downward contact triangles and .019022001020 floor area. Static placement evidence does not certify in-game interaction.

Parent corrects the arm angle/end joint, base silhouette and source anchor, post radius, shade mounting colors, and curved shade profile. Sixteen radial shade segments retain a real annular lower mouth and inner wall. Smooth normals follow rounded surfaces; no geometry or shading is flattened to fake the projection. Original observed paint is cropped by actual surface/depth ownership and baked using actual interpolated vertex lighting; unseen metal and shade finishes use source-sampled albedo. All final material alpha is255, so texture transparency cannot conceal extra structure or manufacture holes. Original art/metadata/keys remain exact.

Actual serialized directed closure proves732 nondegenerate triangles, six positive closed components with genera0/0/0/0/0/1, zero duplicate/open/overused edges. Triangle intersections, containment and independently tested opposing-cap overlap connect every component to the foot. An upward center ray passes through the shade opening to the mounting cap at1.4140276; an offset ray hits the actual rim at1.1397776, independently proving .27425 of open depth. Actual neutral/textured source silhouettes are identical. Parent visually inspected the final source pair and reverse geometry.

Fixed original-camera IoU improves .689852 after honest placement correction to .8504326; final lit RGB MAE3.44913 and zero highlight clipping. Parent bounded the remaining placement fit without changing the camera. Low-resolution curved edges and softly shaded source regions retain visible residuals; these are documented rather than hidden by alpha. The real observed structure and support chain are modeled. Final732 triangles versus builder588 remains small; full-pack225030 triangles/max1578/468 bindings, zero unresolved, seven atlas pages/33423360 four-mip RGBA bytes, no allocation increase. No added runtime work; frame-time measurement remains unperformed.

Cold/warm/repeated independent dictionaries reproduce faces/normals/descriptions/material dimensions/modes/RGBA exactly; all local UVs pass. Formatted production AST and all final serialized face/vertex/normal streams equal reviewed refined-v4. Ruff F821/F823 and316 regressions pass. Full integration preserves467 outside-target vertex/normal streams, every original property and all source hashes/metadata. Current42.22/common packaging/dependencies/registration verified. Partial Community stays private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f is unchanged. No source/live/map/load-list/save changes.

Evidence: .runtime/model-quality/community-desk-lamp-parent/ refined-v4/, support-final.json, parent-source-cache-final.json, native-placement-0.json, native-placement-64.json, bounded-placement-fit.json, parent-fixed-final.json, fixed-final/, neutral-final-frs.png, neutral-final-geometry.json, production-refined-equivalence.json and parent-final-equivalence.json; full build/test/integration logs under .runtime/model-quality/. In-game placement/pickup/viewpoint pack selection and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 225,030
triangles, max 1,578, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-desk-lamp-geometry-delta.json` verifies all 467 outside-target
vertex/normal streams and source metadata against b277a8735bd435910ce60eaa3924cd2a7ba4e6e6. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-desk-lamp-before-20261118-214404` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved desk-lamp integration: `5c3997869122b1e96a43cfdc91c1d320647be777`.


## Stacked wooden cases: physical woodwork, clean opaque finishes and bounded solid geometry

Parent inspected the unchanged115x188 original: three vertically stacked wooden cases, three-board framed bays, corner posts, broad horizontal ties, small dark nail marks and a genuinely open top with visible interior floor. Rear construction and hidden lower interiors are inferred. Original IDs/properties/source images remain unchanged; no new placement flags.

The builder projected full-canvas alpha over a dense voxel union; its reported .9967 silhouette depended on those alpha margins. Parent uses fully opaque finite source-own finishes and measures honest actual geometry. Source camera, scale and origin stay fixed. Outside-art RGB previously produced black marks on the solid edge; parent extends nearest original opaque wood into only the derived field margins. Actual native lighting exposure is baked on observed surfaces; sampled hidden wood retains normal lighting. No synthetic noise or alpha holes. The three panel boards now have real narrow recessed seams; an X/Y coordinate error in the first panel construction is corrected. Tiny nail marks remain the original finish because the pixels do not establish measurable protrusion.

Parent removes four inaccessible sealed cavity boundaries by filling the invisible lower interior; the actual open top and interior floor remain. Exact union surfaces form one positive closed genus-zero solid rather than disconnected negative cavities. Greedy coplanar rectangle grouping retains every neighboring boundary vertex and explicitly triangulates its perimeter, reducing2468 to2132 triangles without T-junctions or visual changes. Directed edge pairs, positive volume1.0350012, zero duplicates/degenerates/open/overused edges pass on the actual exported OBJ. A real downward center ray first hits the cavity floor at1.24, with floor0 and height1.66. Actual installed PackLoads/Recipe/Cook confirms native floor0,52 downward floor triangles and .810000010729 contact area. Single connected geometry supplies every visible support.

Parent inspected final textured and opaque-neutral source/reverse views; their silhouettes match exactly. Honest raw alpha128 IoU .946531, matched lit RGB MAE .855311 and zero highlight clipping. Fine source edge antialias and small frame irregularities remain; no alpha mask or fitted camera conceals the residual. The source-defined three-case structure, corner posts, framed bays, board seams and top opening are genuine geometry. Cold/warm/repeated dictionary builds retain every face/normal/description/material dimension/mode/RGBA, with original source keys/metadata/pixels exact and local UVs valid. Formatted production AST and final serialized face/normal/vertex streams equal refined-v3.

The first full build expanded a regular page. Parent places this measured small detail family in the existing compact group, restoring seven pages/33423360 four-mip RGBA bytes with no texture downsampling or allocation increase. Full pack468 bindings, zero unresolved,226982 triangles/max2132. All467 outside-target vertex/normal streams, properties and source metadata remain exact; all316 regressions and Ruff F821/F823 pass. Other owners have unchanged grouping. These are static geometry/allocation checks, not frame-time measurements.

Evidence: .runtime/model-quality/community-stacked-wooden-cases-parent/ original-source-3x.png, refined-v3/, support-final.json, native-floor-final.json, parent-source-cache-final.json, production-refined-equivalence.json, parent-final-equivalence.json, parent-fixed-final.json, fixed-final/ and neutral-final-frs.png. Full v2 build/test/integration receipts under .runtime/model-quality/. Current42.22/common metadata/dependencies/registration/source hashes verified. Partial Community remains private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f unchanged. No live/source/map/load-list/save changes. In-game placement/pickup/pack selection and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 226,982
triangles, max 2,132, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-stacked-wooden-cases-geometry-delta.json` verifies all 467 outside-target
vertex/normal streams and source metadata against 5c3997869122b1e96a43cfdc91c1d320647be777. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-stacked-wooden-cases-before-20261118-222209` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved stacked-wooden-cases integration: `493f37fb65216e7e306ad5237cb7aca00d8492ee`.


## Garden gnomes: opaque rounded sculptures, corrected beard relief and bounded geometry

Parent inspected both unchanged16x37 original images, complete flags and trim positions. They are mirrored red bent hats, pale faces/beards, green coats, belts and dark footwear/base pixels. No Facing/Grid/Surface flags are invented. Source packing/properties/RGBA hashes are now exact guarded constants. Single-facing depth and reverse construction remain inferred; source paint is retained without inventing unseen facial features.

The builder used2132 triangles each and a relief centered too low on the green coat. Parent simplifies the loft's linear profile within .35 source pixel, uses16 radial sides and a12x6 beard ellipsoid, and positions the beard from the original pale-pixel centroid. Sampling physical alpha128 rather than the alpha16 fringe corrects the observed silhouette while retaining a fully opaque actual solid. Native smooth normals preserve rounded cap/body/beard forms. Final1044 triangles each,2088 total, about51% below the builder4264.

Parent replaces transparent projected finishes with actual-depth-owned original paint and interpolated vertex-lighting exposure. Subpixel facets initially inherited black transparent RGB where no raster sample existed; complete nearest-original-color fields now cover every field texel, eliminating those black gaps. Hat/beard/base colors are sampled from their actual original regions rather than hardcoded replacements; conservative reverse row palettes retain the observed color bands. Per-sprite derived keys prevent cap/base field collisions across mirrored facings, proved by cold/warm/reverse multi-sprite builds. All final material alpha255; actual opaque-neutral and textured source silhouettes match exactly. No fake openings, camera shifts, emission or flattened normals.

Actual serialized closure proves two positive genus-zero components per gnome,924 body +120 beard triangles, zero duplicate/nonmanifold/open/degenerate faces and finite outward unit normals. Independent triangle intersection/containment proves each beard physically penetrates its core. Installed PackLoads/Recipe/Cook gives exact floor0, height .452900499,14 downward base triangles each and finite contact areas .000051385955/.000051385945. Tiny source-defined base contact and inferred reverse contours are retained honestly; there is no placement-property change. In-game interaction remains untested.

Parent inspected final actual source pairs and opaque/textured front/reverse views. Honest fixed-camera alpha128 IoU .9790419 each; lit RGB MAE2.81448/2.80326, clipping .00503/.00306. The low-resolution antialiased hat/coat/base edge and pale highlight limit retain residuals. Original builder alpha-dependent metrics used a different threshold and are not claimed equivalent. All source keys/properties/RGBA remain exact; cold/warm/reverse faces/normals/descriptions/every material dimension/mode/pixel byte match. Local UVs, formatted production AST and final serialized face/vertex/normal equivalence pass.

Ruff F821/F823 and all316 regressions pass. Full native468 bindings, zero unresolved,229050 triangles/max2132; seven pages/33423360 four-mip RGBA bytes unchanged. All466 outside-target vertex/normal streams and all original metadata/source hashes remain exact. Current42.22/common layout/dependencies/registration verified. No added runtime work; native parsing/allocation checks do not measure frame times. Partial Community remains private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f unchanged. No live/source/map/load-list/save changes.

Evidence: .runtime/model-quality/community-garden-gnomes-parent/ both original source PNGs, refined-v5/, support-final.json, native-floor-final.json, parent-source-cache-final.json, production-refined-equivalence.json, parent-final-equivalence.json, parent-fixed-final.json, fixed-final/, neutral-final-frs.png and neutral-final-geometry.json. Full native/test/integration logs under .runtime/model-quality/. In-game placement/pickup/pack selection and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 229,050
triangles, max 2,132, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-garden-gnomes-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 493f37fb65216e7e306ad5237cb7aca00d8492ee. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-garden-gnomes-before-20261118-223024` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved garden-gnomes integration: `b3c3a44725ed4c313194505bcccb022c826ce08c`.


## Banjos: physical rim depth, clean wall contact and genuinely supported hardware

Parent inspected both original22x65/66 images and WallObject/attachedW/attachedN properties: leaning banjos with pale drum heads, rounded wooden pots, shaped neck/headstocks, tiny hardware and dark bridge marks. Hidden back/side finishes and wall straps remain inferred. Exact original properties/packing/RGBA guards remain, including original source-art identity checks. No source/live/placement-property changes.

The initial candidate extruded along the camera ray, shearing the rear depth relative to the cap plane. Parent extrudes all pot/head/neck profiles perpendicular to their actual object plane, retaining genuine round-section hardware. The floor pose is solved against the actual transformed rim normal rather than interpreting camera-ray depth as physical thickness. The two art views imply different lean angles: actual source-V lengths .72349/.71596 with nearly equal per-pixel scales .01130/.01119; apparent height differences reflect those source poses rather than a change in neck scale. Rear construction remains a source-limited inference.

Independent support review caught original headstock/neck geometry penetrating the wall by .00936/.00314. Parent moves the supported head region within the fixed original projection and reconstructs its inferred strap, leaving all world X/Y coordinates on or in front of the proper -.5 wall plane. The actual pot lower rim remains tangent to floor0; a rounded rim need not have an invented flat platform. Native PackLoads/Recipe/Cook confirms minima0 and heights .706319/.592148, two outward wall triangles per strap with contact areas .002691091038/.002691088244 and no wall penetration. Actual triangle intersections/containment/opposing-cap overlap connect every one of19 positive closed components per sprite to the wall root: pot, head, neck, strap, strings, frets, tuners and bridge. No floating hardware.

Parent reduces pixel-step boundaries within .8 source pixel and uses20 head perimeter segments rather than40; final780 triangles per sprite versus1124 initial,1560 total. Actual directed closure has no open/overused/duplicate/degenerate faces; finite outward unit normals and positive volumes pass. Opaque derived own-surface crops replace alpha-dependent full canvases, so original source fringes cannot conceal unwanted geometry. Original source pixels are extended into derived solid margins only; observed native exposure is baked on real normals while conservative sampled rear finishes retain native lighting. Removed an invented cosine stripe in the hidden wood sampling. Actual opaque-neutral/textured silhouettes are identical.

Parent inspected final fixed original-camera pairs and reverse views: IoU .945227/.957278, lit RGB MAE2.53753/2.62259 and no clipping. The small antialiased rim/headstock irregularities and source-specific lean retain visible residuals; no independently fitted camera/anchor hides them. Tiny hardware placement is inferred from the low-resolution marks, rather than claiming recovered mechanical detail.

The first atlas trials expanded shared pages. Parent proves exact per-face vertex/normal/UV/description/material-dimension/mode/RGBA equality before merging byte-identical fields:195/192 materials become11/11, raw textures55956 to3846 pixels. The measured compact group now holds both with no downsampling or allocation increase. Full pack468 bindings, zero unresolved,230562 triangles/max2132, seven pages/33423360 four-mip RGBA bytes unchanged. All466 outside-target vertex/normal streams and every source/property value stay exact. Cold/warm/reverse determinism, local UVs, formatted production AST and final serialized geometry/normal equality pass; Ruff F821/F823 and all316 regressions pass. Current42.22/common layout/dependencies/registration verified. Static allocation/parsing does not establish measured frame times.

Evidence: .runtime/model-quality/community-musical-instruments-parent/ original source PNGs, refined-v4/, support-refined-v3.json, NativeWallSupportProbe.java, native-wall-floor-final.json, parent-source-cache-final.json, dedup-exact-equivalence.json, measured-packing.json, production-refined-equivalence.json, parent-final-equivalence.json, parent-fixed-final.json, fixed-final/ and neutral-final-frs.png. Full v3 build/test/integration logs under .runtime/model-quality/. Partial Community remains private; clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f unchanged. No live/source/map/load-list/save changes. In-game placement/pickup/pack selection and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 230,562
triangles, max 2,132, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-musical-instruments-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against b3c3a44725ed4c313194505bcccb022c826ce08c. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-musical-instruments-before-20261118-223558` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved musical-instruments integration: `f0bb0862665106037dabf4407060157724460dd1`.


## Platform step ladders: measured frame, four real treads and actual side clearances

Parent inspected both original108x141 crops, complete128x256 canvases and original properties. The source shows a metal platform ladder with curved upper handhold, front cross brace, broad landing, four descending sheet treads and narrow stair-frame clearances. Rear foot/undersides/concealed brackets remain inferred. No Surface/TableTop offset flags apply; authored support is floor0. Source IDs, facings, metadata, raw RGBA and packed values remain exact hash-guarded originals.

The initial draft misplaced the three visible foot anchors and landing, omitted one tread, bowed straight rails through global spline interpolation and used mostly flat sampled gray. Parent independently measured source rail centers, widths, upper curve, platform edges, every tread and source-transparent clearances. Continuous-coordinate E reflection used width-1-u and shifted that facing by a pixel; parent fixes it to width-u, converting tube pixel centers exactly once. Straight legs stay straight; only the actual upper handhold is smoothly swept. Tube widths follow the measured roughly3.2-pixel metal sections, with circular object-space sections. A fourth concealed rear support is inferred from the frame/low stub rather than claimed directly recovered art.

Parent rebuilds the landing and all four descending treads, finite riser infill, folding/stair rails, measured cross brace and supported brackets. Source-visible dark gaps were still filled by sheet thickness or a support rail even after the overall outline matched. Four finite concave side clearances, thinner steel treads, chamfered outer tread corners and an inset support beneath the steps now preserve those actual openings. Front/back notch triangles and inward void-side normals are explicit; alpha cannot manufacture an opening. Eight independent complete-assembly source-camera rays pass through all four reference clearances in both facings. Two tiny one/five-pixel source edge gaps and irregular antialiased metal boundaries retain cosmetic residual; no exact recovery of unseen construction is claimed.

Global tube/cap smoothing had failed the native winding gate. Parent computes smooth normals independently for each sweep's sides, retaining hard outward caps and avoiding disconnected-joint averaging. Collinear stair spans initially produced coincident internal caps; merging their redundant intermediate control points removes those caps and reduces geometry. Actual final serialized closure finds31 positive genus-zero closed components per facing, no duplicate/open/overused edges and finite outward unit normals. Bidirectional exact triangle intersections, containment and independently tested opposing-cap overlap connect all62 components to five actual floor-root parts per facing. The landing, treads, risers, handhold and every bracket are physically supported; bounded notches remain actual open space.

Installed PackLoads/Recipe/Cook on the actual packed models proves floor0, height1.389474869, ten downward floor triangles and .009885979511 contact area per facing. No invisible supporting platform or placement-property edits. Parent personally inspected the actual final fixed-source pair and opaque/textured reverse/oblique views; their source-camera alpha arrays match exactly. Final1172 triangles each/2344 total versus builder1912 each/3824 total, about39% lower despite the fourth tread and real clearances.

Observed finishes use each unchanged source's depth-owned pixels and actual interpolated native vertex lighting. Hidden metal is conservative source-sampled albedo; low-alpha59 cast-shadow pixels are excluded from solid swatches instead of turning them into dark metal paint. All final material alpha255. Four tiny pads previously shared a mostly empty frame-sized finish box; individual crops and one-pixel truly uniform swatches cut that waste. Measured grouping with existing crate/terminal detail assets retains seven pages/33423360 four-mip RGBA bytes without downsampling or allocation increase. The model skill now records continuous versus pixel-index reflection and the sparse-part crop check.

Independent same-camera/alpha128 comparisons improve builder IoU .354219/.361591 to .860693/.861393 and lit RGB MAE20.3838/19.6746 to3.05509/3.07400. Highlight clipping .000855/.000664. Remaining low-resolution outline, small clearance fringe and inferred rear shape are explicit; no camera or independently fitted scale conceals them. Cold/warm/reverse builds preserve every face/normal/description/material dimension/mode/pixel byte; original source keys/metadata/RGBA remain unchanged and all local UVs pass. Formatted production AST and all final serialized geometry/normal streams match reviewed refined-final.

All316 regressions and Ruff F821/F823 pass. Full native pack468 bindings, zero unresolved,232458 triangles/max2132, seven atlas pages/33423360 four-mip RGBA bytes. Integration preserves466 outside-target vertex/normal streams and every original property/source-metadata value. Other owners' grouping stays unchanged. Current42.22/common layout, dependencies, registration, source hashes and clean primary/live link checked. Static geometry/allocation evidence does not measure frame times. Partial Community stays private; primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f unchanged. No source/live/map/load-list/save changes.

Evidence: .runtime/model-quality/community-garden-step-ladder-parent/ original source grids and measurement scripts, refined-final/, support-packed-final.json, clearances-packed-final.json, native-floor-final.json, parent-source-cache-final.json, measured-rebalanced-packing.json, production-refined-equivalence.json, parent-final-equivalence.json, parent-fixed-builder-final.json, parent-fixed-final.json, fixed-final/ and neutral-final-frs.png. Full v3 build/test/integration logs under .runtime/model-quality/. In-game placement/pickup/pack selection and measured frame times remain unverified.

Full native loading passes 468 bindings, zero unresolved, 232,458
triangles, max 2,132, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-garden-step-ladder-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against f0bb0862665106037dabf4407060157724460dd1. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-garden-step-ladder-before-20261118-230327` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved garden-step-ladder integration: `3a8236f349eacfffeb20d65c96d795e9475f9fa6`.


## Red lawnmowers: supported solid wheels and source-measured rigid facings

Parent inspected both original sprites, complete metadata and actual exported textured/opaque source/front/rear/side views. The red pressed blade housing, narrow rear chassis/hood, low gray motor, four profiled rubber wheels, exposed gray hubcaps, axles, parallel handle rails and lower folding brace are finite geometry. No Surface/table flags apply; actual authored/native floor is zero. Hidden rear construction remains inferred from the source structure.

Parent independently rebuilt the draft's overwide housing and tall motor, source-measured handle lines/widths and wheel centers. Solid profiled tires replace hollow torus sections whose undersized hubcaps left central gaps. Each tire has four axial circular rings (.080/.092/.092/.080 radii), real side caps, physically overlapping hub/shaft and connected axles. The second facing uses a metric-preserving world reflection plus source anchor, with corrected normals/winding; this is explicitly a reflection, not a proper rotation. It preserves circular sections and dimensions instead of the draft's height-dependent body warp. Actual serialized reflection vertex residual is below 1.2e-16 with exact mapped normals.

A semantic depth audit caught gray rear hub paint landing on red housing: only6/54 bright rear-hub source pixels reached actual hub faces. Narrowing the chassis exposes the cap; final51/54 pixels hit actual hub geometry, with three boundary pixels on rubber. Front caps similarly own49/52 and51/54 bright pixels. Actual gray motor owns240/241 of263 ROI pixels; remaining red-edge/background residual is explicit. Source-owned finish sampling now rejects gray engine/hub paint on red panels and red paint on rubber/metal. This intentionally accepts modest extra RGB error rather than disguising incorrect geometry. Hidden finishes are original sampled conservative albedo; material alpha255 throughout and no alpha-made holes.

Final actual serialized topology contains26 positive genus-zero closed components per facing, no open/overused/duplicate edges and valid finite outward normals. Independently checked bidirectional contact/intersection/containment joins every component to four actual floor-root tires [5,8,12,15]. Each tire has a .028-long ground tangent edge; ideal round tires do not require invented flat floor triangles. Four-ring radius variation is below2e-7. Installed PackLoads/Recipe/Cook on final packed assets proves floor0, height1.023000002, eight ground-contact vertices and native stance polygon .147133266902 per facing. No invisible platform or property change.

Parent personally inspected final fixed source pairs and opaque/textured front/rear/side exports; their alpha arrays are exact matches. Honest identical-camera alpha128 IoU improves draft .387682/.393139 to .831410/.831410, lit RGB MAE28.7374/25.7962 to4.07007/4.12510, clipping0. Source low-resolution contours, motor/hood edge fringe and unseen construction retain documented cosmetic uncertainty. Final1336 triangles each/2672 total versus draft1524 each/3048 total, about12% lower. Cold/warm/reversed builds preserve all faces, normals, descriptions and material mode/dimensions/RGBA bytes; originals keys, metadata, pixels unchanged and local UVs valid. Formatted production AST and final packed geometry/normal streams match reviewed refined-v5 exactly.

All316 regressions and Ruff F821/F823 pass. Full native pack468 bindings, zero unresolved,235102 triangles/max2132, seven atlas pages/33423360 four-mip RGBA bytes. Measured compact-detail grouping avoids an extra atlas allocation with no downsampling. Integration preserves466 outside-target vertex/normal streams and all original properties/source metadata. Skill adds full-ngon QA rasterization and source-feature geometry ownership checks. Active42.22/common layout, dependencies and unchanged clean primary/live link remain checked. Partial Community pack stays private. Static checks do not prove in-game appearance, pickup or frame times; these remain unverified. No source/live/map/load-list/save changes.

Evidence: .runtime/model-quality/community-red-lawnmower-parent/ refined-v5/, builder-audit/, handle-measurements.json, roles-refined-v2.json, roles-refined-v3.json, support-packed-final.json, native-stance-packed-final.json, rigid-facing-proof.json, parent-source-cache-final.json, measured-rebalanced-packing.json, production-refined-equivalence.json, parent-final-equivalence.json, parent-fixed-builder-final.json, parent-fixed-final.json, fixed-final/ and neutral-final-frs.png. Full build/test/integration logs under .runtime/model-quality/.

Full native loading passes 468 bindings, zero unresolved, 235,102
triangles, max 2,132, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-red-lawnmower-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 3a8236f349eacfffeb20d65c96d795e9475f9fa6. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-red-lawnmower-before-20261119-000226` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved red-lawnmower integration: `edcb9d5a9b8dbd317f199ba3e1adad17e257a40e`.


## Used cardboard stacks: physical worn walls, supported flaps and real carton openings

Parent inspected all four unchanged originals, S/E/N/E properties, trim/packing and source-facing/floor anchors. The art shows a smaller worn upper carton resting on a lower carton, two folded flaps, pale wrapping bands and a narrow dark opening. No distinct contents are visible; the cavity remains empty rather than inventing cargo. Hidden wall finish, crease depth and back-side construction remain bounded inferences. No Surface/TableTop flags apply; actual floor0 is required.

Parent retained the builder's source-measured per-variant footprints/heights/poses, then personally replaced the plain upper walls with finite shallow compressed panels and displaced corner/crease rings. Inner wall rings follow the same creases at inward thickness so dents cannot invert a straight inner lining. The two visibly more worn lower cartons also have finite crease rings; the less worn lower cartons retain straight walls. Every wall segment is explicit outward triangulated geometry, including closed cavity lining/floor/rim; source paint supplements physical folds rather than providing their only depth. Exact individual crumple depths cannot be uniquely recovered from one source angle and are not claimed as exact reconstruction.

Parent extended both flap edges to physically meet their wall rims, retaining the actual central slit. The lower carton rests on its narrow paper band at floor0 instead of sharing a coplanar underside with that band's outer floor. Actual serialized topology gives six positive closed genus-zero components per variant, no duplicate/open/overused edges and valid outward finite normals. Bidirectional triangle contacts, containment and exact opposing-cap contact connect every wall, flap and band to the real floor-root band. Twelve independently cast complete-assembly rays pass the lid slit and reach cavity floors .349650/.354186/.337932/.347382. No alpha-cut opening, invisible supporting slab or placement-property change.

Source hash/packed values and original properties are guarded. Internal _GridCells/_GridBounds augmentation initially exposed an overstrict metadata check during full integration; the final guard excludes only known internal build keys and still matches the complete original properties. Finish keys now include the actual source variant, fixing the draft's shared-neutral cache collision. Actual depth-owned original pixels are compensated using interpolated native vertex lighting, retaining original normals. Hidden cardboard/tape use conservative own-source samples; all supplied material alpha255. Atlas padding is deliberately excluded from material-opacity assertions. All actual used UV rectangles in the final packed models are opaque, and7464 per-triangle RGBA samples exactly match the isolated reviewed fields after repacking. Cold/warm/reversed builds retain every face/normal/description/material dimension/mode/pixel byte and original source keys/metadata/RGBA; local UVs pass.

Parent personally inspected all four final fixed-source comparisons and actual opaque/textured front/rear/side sheet. Their actual alpha arrays match exactly. Same-camera alpha128 IoU draft .920633/.914515/.900395/.922693 becomes .926774/.918291/.901520/.920502; the last small silhouette decrease is retained for physically supported paper thickness and real lower creases. Lit RGB MAE19.2934/20.2850/19.0506/19.5374 improves to .96510/1.02280/1.02230/1.01457. Clipped albedo channel fraction is0/.000054/0/.000175. Final548/548/696/696 triangles,2488 total; extra triangles supply actual worn walls and closed lining rather than invisible detail. Installed PackLoads/Recipe/Cook proves floor0 and two real downward contact triangles per variant, contact area .044032622462/.044032622462/.040534778452/.038283295112 and heights .910250008/.921370029/.890940011/.904190004.

All316 offline regressions, Ruff F821/F823 and full native468-model/binding validation pass, zero unresolved. Full237494 triangles/max2132; seven pages and33423360 four-mip RGBA bytes, exactly the prior allocation. The first placement doubled page0 despite the small fields. Measured separate/compact grouping also grew allocations; putting only the four new fields at the last regular batch keeps original page dimensions without downsampling or a new page. All464 outside-target vertex/normal streams and complete source metadata/properties remain exact against edcb9d5. Active42.22/common layout, dependencies and clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f unchanged. Partial Community remains private; no source/live/map/load-list/save changes.

During rolling coordination an active plant builder reported hundreds of open leaf sheets despite positive aggregate volume. The parent caught this before handoff and directed completion of that current initial build; no frozen-family fixes were returned. The model skill and builder contract now require per-component intended-solid audits, including finite leaves, so aggregate pot volume cannot conceal open foliage. Other active plant builders confirmed their independent closed-shell checks.

Evidence: .runtime/model-quality/community-used-cardboard-crates-parent/ builder-audit/, refined-v4/, support-packed-final.json, openings-packed-final.json, native-floor-packed-final.json, parent-source-cache-final.json, production-refined-equivalence.json, parent-final-equivalence.json, measured-partitions.log, measured-rebalanced-packing.json, parent-fixed-builder-final.json, parent-fixed-final.json, fixed-final/ and neutral-final-frs.png; full v3 build/test/integration logs under .runtime/model-quality/. Static asset checks do not prove in-game appearance, pickup, selection or frame times; these remain unverified.

Full native loading passes 468 bindings, zero unresolved, 237,494
triangles, max 2,132, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-used-cardboard-crates-geometry-delta.json` verifies all 464 outside-target
vertex/normal streams and source metadata against edcb9d5a9b8dbd317f199ba3e1adad17e257a40e. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-used-cardboard-crates-before-20261119-010144` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved used-cardboard-crates integration: `b4b18e4b058940a76d8772190135d028d94b2545`.


## Wooden planters: supported recessed joinery, closed soil and volumetric original-guided planting

Parent inspected both original packed images, every property and the shared bare/planted crate landmarks. Exact DylansGardenStuff01_19/21 IDs, values, RGBA hashes and properties are guarded, including both source references even when one variant is built alone. Known internal build-only grid annotations are excluded from the original-property equality check. No Facing/Surface/TableTop flags apply. The bare crate remains the reference for wood concealed by planting; the planted crate retains its measured1/128-tile X offset. No source/map/gameplay metadata changed.

The frozen draft's native test passed, but full actual-mesh closure exposed coincident butt edges with valence4, and its uneven soil was an open sheet over a separate box. Its floor used X limits on the Y axis. Parent independently repairs the floor footprint, closes the uneven soil into one finite supported fill, recesses upright planks .018 behind actual raised rails/posts and seats all embedded wood ends with bounded overlaps. A dense union prototype was rejected in favor of lean closed wooden members with tucked joints, avoiding coincident exterior/butt caps and needless subdivisions. Four corner posts reach floor0; lower rails clear them by .001. No invisible floor platform. Native hardware remains finite nail heads, conservatively five-sided at source-pixel scale.

Parent rebuilt the planting beyond the draft's32 broad flat heads. Actual original orange connected regions are subdivided into82 measured centers with pixel-center conversion applied once. Each head is a finite domed flower with circular object-space rings, upper crown and closed lower cap; all have rooted stems. Early tilted-flat candidates appeared close only from the source direction and nearly vanished in reverse. Final upward domed heads retain real volume in both views. The inferred canopy is centered over the box with bounded camera-ray depth variation that preserves the fixed original projection; no camera fitting hides dimensions. Exact hidden plant depth/species is not recoverable and is explicitly inferred.

The original saturated-green regions guide94 individual finite diamond leaves and their real petioles. Their directions and sizes follow per-region source moments; modest skyward normal variation preserves rear visibility. Each leaf is an eight-triangle closed volume. Every petiole physically enters a real rooted stem and the leaf interior. Source-owned finish masks keep orange bloom paint on bloom geometry and green paint on leaves/stems. An earlier parent candidate put only851/1291 thresholded orange samples on modeled flowers; the final actual packed depth audit places1099/1291 on flowers. Saturated-green ownership is958/1334 on leaves/stems; remaining low-resolution foliage samples primarily hit the box or silhouette fringe. These cosmetic coverage differences and the inferred rear are recorded rather than claimed as exact recovery.

Actual serialized closure checks62 positive closed components for the bare variant and414 for the planted variant, no open/overused/duplicate edges and valid outward normals. Explicit intersections in both directions, containment and opposing-face overlap connect every component to four real ground roots. A QA defect initially missed16 thin leaf/petiole contacts: its helper reordered by triangle count, so two reversed calls examined the same component's edges. The corrected explicit two-direction test finds those actual joints and rejects a translated disjoint control; it does not weaken tolerances or add imaginary links. This evidence-backed trap is now recorded in the model skill. Seventeen independent complete-assembly rays prove nine soil hits (.98 plus bounded .004 surface relief), four actual open-rim/post heights and four correctly supported interior floor corners. Installed PackLoads/Recipe/Cook on final packed assets proves floor0, eight real downward floor triangles, area .022499992847 per variant and heights1.084409595/1.459756851.

Parent personally inspected final actual fixed-source pairs and opaque/textured front/rear/side sheet. Their source-camera alpha arrays match exactly. Same-camera alpha128 IoU .958227/.932927 in the frozen draft becomes .958227/.946493; lit RGB MAE .71510/10.12290 becomes .70008/5.76687. Final clipping0/.0000717. Rear wood is rectified from the observed bare wood, with known front fastener footprints excluded; no invented rear logos or painted hardware. Final834/4962 triangles,5796 total versus frozen890/4858,5748 total: about0.8% aggregate increase for actual closed soil, more distinct domed blooms and supported source-placed leaves. Both stay below5000; static counts do not measure frame time.

Observed source pixels are depth-owned and compensated for actual interpolated native vertex lighting. All supplied fields and every actually addressed final packed material texel are opaque. A field audit found three mostly overlapping wood-axis crops and a large empty shared nail crop. One continuous wood field per variant plus small individual nail crops and byte-stable shared inferred finishes reduce used RGBA pixels182177 to90661 without changing a single vertex or normal. Cold/warm/reversed builds preserve every face, normal, description and material mode/dimensions/pixel byte; original source keys/metadata/pixels and local UV bounds pass. Formatted production AST and final serialized geometry/normals match independently reviewed refined-final-v2. All17385 nonboundary per-triangle final RGBA samples match the reviewed fields exactly; three samples exactly at rounded8-decimal UV integer boundaries are explicitly excluded. Nearest-sampler opacity bounds test actual addressed pixels, excluding unused atlas padding.

The first full packing grew allocation. Exact measured native material sets identify two swaps: planter19 with DylansJunkstacks02_55 and planted21 with DylansRandomFurniture03_2. These only change atlas grouping. The final full pack retains the original seven pages and33423360 four-mip RGBA bytes, with no downsampling or extra page. All468 models/bindings pass native loading, zero unresolved,243050 triangles/max4962. All316 regressions and Ruff F821/F823 pass. Integration preserves466 outside-target vertex/normal streams and every original property/source-metadata value against b4b18e4b058940a76d8772190135d028d94b2545. Other owners' grouping is unchanged.

Active42.22/common layout, dependencies and clean primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f remain checked. Community is partial and stays private; no source/live/map/load-list/save changes. Source-facing low-resolution foliage residuals and unknown rear construction remain documented cosmetic limits. In-game appearance, pickup, pack selection and measured frame times are unverified.

Evidence: .runtime/model-quality/community-wooden-containers-parent/ original frozen generator/report, builder-audit/, refined-final-v2/, parent-source-cache-final.json, support-packed-final.json, cavity-packed-final.json, native-floor-packed-final.json, roles-packed-final.json, actual-contact-regression.json, shared-cropped-finishes-measurement.json, measured-atlas-swaps.json, measured-swaps.log, production-refined-equivalence.json, parent-final-equivalence.json, parent-fixed-builder-final.json, parent-fixed-final.json, fixed-final/ and neutral-final-frs.png. Full v3 build/test/integration logs are under .runtime/model-quality/.

Full native loading passes 468 bindings, zero unresolved, 243,050
triangles, max 4,962, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-wooden-containers-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against b4b18e4b058940a76d8772190135d028d94b2545. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-wooden-containers-before-20261119-011601` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved wooden-containers integration: `ba1bd321cbc9678852715e10e663e55a04f0471d`.


## Green wall shelves: jointly measured tiers and physically supported planting

Parent inspected both original canvases and all source properties. DylansGardenStuff02_36/37 remain separate E/S wall objects with original IDs, values, pixels and metadata guarded. The long faint E shadow does not establish geometry; neither source has alpha>=64 furniture pixels below canvas Y125. No floor feet or floor compensation apply. Both actual exported meshes remain at Z1.3614..2.17 with their intended facing-specific wall plane at -0.5.

The frozen native-passing draft used source alpha on solid side cheeks, contained coincident stile-knee caps, placed the upper tier too high, staggered its trays in depth and invented seedling grids. Parent replaced that geometry and opaque finishes. Bent stiles have one closed continuous shell. Three measured shelf tops are1.426/1.704/1.933; independent matching E/S pot/bush/tray centers solve shared world landmarks rather than interpreting diagonal image rows as depth. Four rear topiary pots and four front flowering pots occupy the upper tier, four flowering pots the bottom, and two recessed15-cell seed trays sit side by side on the middle tier. The source backboard is predominantly opaque; raised narrow members reproduce its vertical relief over a shallow backing, with distinct planes to avoid coincident rear surfaces. Source side lattice construction is conservatively inferred from visible bars. This does not claim an exact reconstruction of hidden joinery.

Each pot has finite tapered sides, a real rim and recessed soil. Trays contain finite inner walls, a floor and15 closed tapered cells rather than painted holes. Flowers have rooted stems, closed finite leaves, separate centers and rounded finite petals. Measured bloom-size trials improve actual source-pink ownership from68/168 pixels to103/168 in E; remaining low-resolution pink samples mostly hit shelf or pot edges and are recorded cosmetic differences. Finish roles reject petal/white/brown colors on frame geometry. Source-facing exposure uses actual interpolated normals; all materials and addressed packed UV rectangles are fully opaque. Textured and constant-opaque exports have identical source-camera alpha, so geometry is not hidden by artwork alpha.

Actual serialized closure checks238 positive closed components per facing with no open/overused/duplicate edges. Explicit triangle-edge intersections in BOTH directions, containment and opposing-face contacts connect every part to five actual wall-root components. Thirty-two independent rays hit recessed pot soil, seed-cell soil and lower tray floors at their measured heights. Installed PackLoads/Recipe/Cook proves mounted vertical range1.361400008..2.170000076, identity vertical placement,14 wall triangles and actual wall-contact area.096028455649 per facing. Every component remains above the floor intentionally.

Parent personally inspected fixed-scale source pairs and actual textured/neutral front/rear/side exports. Final same-camera alpha128 IoU is.823776 E/.825543 S, lit matched RGB MAE8.61196/8.09496; clipped albedo channel fractions.01727/.01829. The frozen draft reports higher alpha fit while masking surplus geometry with source alpha, so that figure is not a solid-geometry quality comparison. Curved low-resolution foliage, softened source contours and partly inferred side/rear details remain cosmetic limits. Final4912 triangles per sprite versus4824 frozen, within5000.

Per-object finish crops keep small separated pots, flowers, bushes and trays from occupying large empty shared fields. Used material pixels are12999/12807 per facing, with unchanged vertices/normals across that finish refinement. Exact measured material allocations identify swaps36 withDylansJunkstacks02_44 and37 withDylansRandomFurniture03_4, retaining the prior seven-page33423360-byte four-mip allocation without downsampling. Cold/warm/reverse source, cache, local UV and material-byte checks pass; formatted production AST matches the independently reviewed scratch. Final packed equivalence and final native tests are recorded in the evidence folder.

All316 regressions and Ruff F821/F823 pass. Full pack468 bindings has zero unresolved; outside-target vertices/normals and original source metadata are unchanged againstba1bd321cbc9678852715e10e663e55a04f0471d. Community remains partial/private; primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f is unchanged. No save, source, map or load-list mutation. In-game selection, appearance, placement/pickup and frame times remain unverified.

Evidence: .runtime/model-quality/community-green-shelves-parent/ frozen generator/report, builder-audit/, joint landmark JSONs, bloom-fit-results.json, refined-final-v4/, fixed-final-v4/, neutral-final-v4-frs.png, parent-source-cache-final.json, production-refined-equivalence.json, support-packed-final.json, cavity-packed-final.json, native-wall-packed-final.json, parent-final-equivalence.json, cropped-finish-measurement.json and measured-atlas-swaps.json. Full build/test/integration logs under .runtime/model-quality/.

Full native loading passes 468 bindings, zero unresolved, 252,682
triangles, max 4,962, 7 pages and 31.88 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-green-shelves-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against ba1bd321cbc9678852715e10e663e55a04f0471d. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-green-shelves-before-20261119-021004` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved green-shelves integration: `9860606782e2ae4aca3cfefaf4ac710b7f5dc70e`.


## Garden fences: measured solid posts and open-grid rods in all six original variants

Parent inspected every original DylansGardenStuff02_8..13 canvas and complete property set. They are independent brown/white WallWTrans, WallNTrans and WallNWTrans panels/corners with no Facing or grid metadata. Each straight run has seven posts and twelve horizontal strands; each corner shares one real post between its two runs,13 posts total. These are finite floor-supported fences, not floorless wall posters. Every original source value, RGBA hash and property is guarded; source keys and metadata stay unchanged.

The frozen candidate contained the observed grid but source alpha masked portions of the rods. Parent replaced front/source alpha with fully opaque depth-owned exposure-compensated original finishes, retaining circular object-space rod sections. Direct source gap scans recover all twelve strand rows. Separate measurements of alpha-column post centers expose subtle irregular spacing, including the brown corner's shorter-looking right run and the clipped/narrow first brown post. Parent fits the observed post centers rather than relying on uniformly spaced poles. The shared corner stays one physical post, with both runs anchored to it. Source-derived per-facing strand rows retain small original painted differences, without shearing rods or changing camera projection. Unknown wiring depth and unseen fabrication remain inferred.

Actual same-camera alpha128 IoU after removing alpha masking and measuring positions is .880668/.897311/.881563 brown and .938838/.952227/.950741 white. The intermediate opaque but evenly spaced candidate was .796688/.761521/.761377 on brown. Lit matched RGB MAE is2.73038/2.71489/2.72126 brown and5.14337/6.05749/5.58157 white. Brown saturated albedo channels are0..0.000583; white.2202..0.2630 because the source's baked bright paint exceeds a physically lit255 albedo at some normals. No emission or fabricated lighting normals conceal that limit. Fixed-scale source pairs and actual textured/neutral front/rear/side exports were personally inspected; their source-camera alpha is identical. Rounded caps, thin antialiased edges and source paint remain low-resolution cosmetic limits.

All serialized solids close with opposite directed pairs, positive volume and no duplicate/overused/open edges. Each straight panel has19 positive closed components, seven actual floor roots; each corner37 components,13 floor roots. Explicit actual edge/surface contacts in both directions, containment and opposing-face overlap connect every strand to grounded posts. Independent complete-mesh rays verify528 empty grid openings,576 solid strand sections and actual solid posts; the shared corner post is deliberately probed once from each arm. Every actual vertex normal points outward. Installed PackLoads/Recipe/Cook proves floor0, height2.299999952,56/104 real downward floor triangles and finite native floor area about.01851524/.03438545 for straight/corner sections. No artificial base slab.

Source finishes were initially cropped separately for each rod. Actual material measurements show162 used fields/303491 pixels/668851 padded rectangle pixels. Sharing one continuous observed post field and one strand field per source reduces this to24 fields/213556 pixels/278884 padded pixels, about58% less padded area. Geometry and normals remain exact; all six final source-camera IoU/RGB metrics are identical across this memory refinement. The full pack retains seven pages and allocates36208640 four-mip RGBA bytes, up2785280 from the prior33423360. The first unoptimized pass used41779200. This bounded static increase is disclosed; no runtime scanning, per-frame work, extra bindings or extra page is introduced. Grouping-only trials that grew other detail pages were rejected; no speculative atlas changes or source downsampling are used.

Final824 triangles per straight panel and1592 per corner,6480 total. Cold/warm/reverse builds preserve every face, normal, description and material byte; all used materials/UV rectangles are opaque. Formatted production AST matches independently reviewed scratch. Actual repacked per-triangle RGBA samples match the reviewed fields, with only explicitly recorded integer-boundary serialization samples excluded. All316 regressions and Ruff F821/F823 pass. Full native468 bindings have zero unresolved and257842 triangles/max4962. All462 outside-target vertex/normal streams and original properties/source metadata remain exact against9860606782e2ae4aca3cfefaf4ac710b7f5dc70e.

Community remains incomplete/private. Active42.22/common layout and unchanged primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f are retained. No live/source/map/load-list/save mutation. Actual in-game appearance, connection/placement/pickup and measured frame times remain unverified.

Evidence: .runtime/model-quality/community-garden-fencing-parent/ original frozen generator/report, builder-audit/, source.png, measured-strand-heights.json, measured-corner-strand-heights.json, measured-post-alpha-centers.json, refined-v5/, fixed-refined-v5/, neutral-final-frs.png, shared-finish-measurement.json, parent-source-cache-final.json, production-refined-equivalence.json, support-packed-final.json, openings-packed-final.json, native-floor-packed-final.json and parent-final-equivalence.json. Full build/test/integration receipts under .runtime/model-quality/.

Full native loading passes 468 bindings, zero unresolved, 257,842
triangles, max 4,962, 7 pages and 34.53 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-garden-fencing-geometry-delta.json` verifies all 462 outside-target
vertex/normal streams and source metadata against 9860606782e2ae4aca3cfefaf4ac710b7f5dc70e. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-garden-fencing-before-20261119-032340` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved garden-fencing integration: `063c2e8414255bb22b2c29ff084da035e5dca3de`.


## Sloped metal racks: joint measured frame, supported shelves and raised end handles

Parent inspected both exact furniture_storage_ddd_01_30/31 source images and all properties. They are E/S floor-standing four-tier metal racks, not tabletop/wall items. Every source value, RGBA byte hash and original property is guarded, including both reference facings when building either variant. No source or metadata changes.

The frozen native-passing candidate had constant-size folded rear lips,16 added brace rods and an image-direction shear of9.7 pixels on E. The original shows a frame widening toward the floor and two raised open handles at the ends of the top tier. Parent replaces that construction with four actual splayed square uprights, four finite supported plates following those uprights, and two closed end rails. Fourteen independently picked visible top/floor landmarks from both source facings solve one shared rectangular top frame, four actual floor feet and a small rigid E XY placement offset. Maximum landmark residual1.0464 source pixels; shared height1.8199742. No sheared geometry, camera fitting or floating feet. Unseen rear construction remains conservatively inferred.

A bounded joint scan of four physical shelf heights against both source silhouettes refines the actual levels to1.755,1.3375,.805,.3125. Each plate touches all four uprights at its actual corner section; no extra invented brackets are required. Source-faithful narrow top rails leave actual handle openings. Serialized geometry has ten positive closed components per facing, paired opposite directed edges, no open/overused/duplicate triangles and outward vertex normals. Explicit edge/surface intersections in both directions, containment and opposing-face overlap connect every component to four actual floor roots. Twenty-six independent complete-mesh probes verify six open inter-tier bays, four open end handles, eight distinct actual plate top heights and eight real solid posts across the two variants. Installed PackLoads/Recipe/Cook proves floor0, height1.819974184, eight downward floor triangles and native finite support area.002500000447 per facing.

Parent personally inspected fixed original-camera source pairs and actual textured/neutral front/rear/side exports. Same-camera source alpha128 IoU improves from frozen.766074/.682662 to.919250/.868434; lit matched RGB MAE24.63084/21.06603 becomes2.19996/1.95326. Final saturated albedo channel fraction.0000741/.0025537. Remaining subpixel metal edges, the weaker S fit and hidden fabrication are cosmetic limits; no pixel-exact recovery is claimed. Textured and fully opaque neutral masks are identical. The actual original art has no dark cast-shadow pixels at alpha>=128, so those scalar comparisons do not excuse silhouette differences as shadow geometry.

The new offline projected_solid_finish helper bakes depth-owned original paint with actual interpolated normal exposure into opaque shared fields. A source-pixel acceptance callback keeps bright shelf paint off gray frame members, and inferred rear metal uses separately sampled frame/plate palettes. Observed fields retain original painted shading; unsupported rear graphics or logos are not invented. It adds no runtime code or scanning. Cold/warm/reverse faces/normals/descriptions/material bytes, untouched original source dictionaries, opacity and local UV bounds pass. Formatted production AST matches independently reviewed scratch. All720 repacked actual per-triangle RGBA samples match exactly, with zero integer-boundary exclusions, and every addressed material UV rectangle is opaque.

Final120 triangles per facing,240 total versus frozen448 each/896 total, about73% fewer. Full Community pack468 bindings passes native loading with zero unresolved,257826 total triangles/max4962, seven pages and36208640 four-mip RGBA bytes, unchanged texture allocation from the preceding fence approval. All316 regressions and Ruff F821/F823 pass. Integration preserves466 outside-target vertex/normal streams and every original property/source metadata value against063c2e8414255bb22b2c29ff084da035e5dca3de.

Community remains partial/private, with active42.22/common layout and unchanged primary/live de4dffdd0b3116add33460e0f9fd4b85d19a9c7f. No live, source, map, load-list or save changes. In-game selection, appearance, placement/pickup/container access and measured frame times remain unverified.

Evidence: .runtime/model-quality/community-sloped-metal-shelves-parent/ frozen generator/report, builder-audit/, source.png, joint-frame-landmarks.json, measured-level-fit.json, refined-v2/, fixed-refined-v2/, neutral-v2-frs.png, parent-fixed-builder.json, parent-source-cache-final.json, production-refined-equivalence.json, support-packed-final.json, openings-packed-final.json, native-floor-packed-final.json and parent-final-equivalence.json. Full build/test/integration logs under .runtime/model-quality/.

Full native loading passes 468 bindings, zero unresolved, 257,826
triangles, max 4,962, 7 pages and 34.53 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-sloped-metal-shelves-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 063c2e8414255bb22b2c29ff084da035e5dca3de. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-sloped-metal-shelves-before-20261119-033814` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved sloped-metal-shelves integration: `3c0870de26a873c43632d56078ed49008a3e7fec`.


### Microscopes — four facings, parent geometry and placement corrections

Reviewed `DylansRandomFurniture03_4..7` against every original sprite and actual opaque/textured front/rear/side exports. Rebuilt the beveled foot with the measured X/Y depth split, the curved white support, binocular housing, circular eyetubes and focus knobs. A shared height adjustment now changes axes before round construction, retaining circular cross-sections and correct normals. Removed unobserved clamp/collar details. The black stage is a solid rectangular platform with a small real optical aperture, two silver objective barrels and measured air clearance. Each eyecup has a closed finite annular rim and glass recessed 0.007 units; geometry rays prove the mouth, stage solids, objective gap and rim/lens depths rather than relying on paint or alpha.

Corrected the frozen candidate's floor-zero authoring for the verified IsTableTop/IsSurfaceOffset/Surface34 path. The native PackLoads/Recipe/Cook route now lands all four bases at floor Z ~0.00000006 and table surfaces 34/42 at 0.867527604/1.071651697, with actual floor-contact area ~0.090432. This is a native headless placement proof, not an in-game user confirmation. Per facing there are 1,480 triangles, 31 positive closed components, one floor root and a connected intended support graph. No source dictionary mutations or changed source pixels/properties remain; repeated cold/warm/reverse builds produce identical faces, normals, metadata, UVs and materials.

Fixed-scale source IoU is 0.83015/0.79878/0.81143/0.78002, versus 0.59578/0.53957/0.51337/0.59797 for the frozen geometry with comparison-only correct Surface compensation. RGB MAE is 30.71/32.19/25.39/26.73 versus 42.80/54.93/55.07/48.00. Source sprites include baked lighting and subtly inconsistent perspective; finite physical geometry does not reproduce every edge pixel. Selected a hybrid finish: preserve original flat foot/housing/lens detail, fit source-owned uniform coatings on unprinted curved tubes/support and black hardware. This avoids patchy projected shadows on the curves. Highlight clipping remains 0.27–0.54%; no exact color-match claim. Hidden surfaces use the corresponding original sampled coating.

Final evidence is `community-microscopes-parent/refined-final-v2`, `fixed-final-v2` and `neutral-final-v2-frs.png`. Packed geometry/normals match that reviewed candidate exactly; all 17,760 per-triangle RGBA samples match with zero boundary exclusions and every used material rectangle is opaque. All 551/551/560/560 constant-coating faces use a single collapsed packed UV, proving zero gradient under the installed textureGrad/mip route. Optional uniform-coating support leaves the previously approved metal racks byte-exact, including every default-path finish. Full pack atlas count and four-mip allocation remain unchanged. Packed support, optical rays and native floor/table placement pass again; no runtime scans or per-frame work were added.

Full native loading passes 468 bindings, zero unresolved, 263,202
triangles, max 4,962, 7 pages and 34.53 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-microscopes-geometry-delta.json` verifies all 464 outside-target
vertex/normal streams and source metadata against 3c0870de26a873c43632d56078ed49008a3e7fec. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-microscopes-before-20261119-035333` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved microscopes integration: `2680b39e70203cc48ffe54a573c04f6993a209c9`.


### Jelly test tubes — corrected six-vessel arrangement and native tabletop placement

The original 25x28-pixel crop has six distinct pale rims in two diagonal rows of three, not the frozen candidate's four vessels. Counted and inspected each rim and corrected the actual finite geometry, preserving the original single N-facing sprite `DylansRandomFurniture03_2` and all metadata. Measured rim centres establish a shared 0.09375-unit lattice pitch, circular shells and equal heights. Each tube has a sealed beveled bottom, finite glass wall and rim, a real annular gap, and a separately closed teal fill seated on the inner floor. Hidden rear glass finish is inferred from the original sampled coating; no rack or substitute object was added.

Corrected Surface34 authoring from floor-zero and the approximate comparison-only 34*0.0254 lift to the verified 34/96*2.4494896 native placement path. Actual PackLoads/Recipe/Cook tests pass floor and table heights 34/42. All six sealed bases bear on the common intended surface; 12 positive closed components have six supported roots and every fill reaches its corresponding floor. Six centre rays hit the recessed fill, six annular-gap rays remain empty below that fill, six rim rays hit physical top surfaces, six underside probes confirm finite bases, and all actual normals point outward. No alpha masking creates the cavities.

Removed the source-dictionary palette mutation and replaced a full-canvas nearest-pixel finish search with cropped depth-owned source fields on the actual visible surfaces. All used materials are opaque, local UVs are valid, and cold/warm/reverse builds retain identical geometry, normals, descriptions and materials with original source keys/metadata/pixels unchanged. The source fit improves from IoU 0.684 / RGB MAE 31.35 for the frozen four-vessel geometry with comparison-only correct lift to IoU 0.80176 / MAE 7.67 for six physical tubes. Remaining differences are subpixel glass boundaries and baked source highlights; 25.0% sampled albedo channels reach white clipping under native exposure compensation, so the source's brightest glass is approximate. No exact color or hidden-side claim.

Personally inspected the actual fixed-scale source pair and opaque/textured front/rear/side exports in `community-jelly-test-tube-parent/fixed-v1` and `neutral-v1-frs.png`. Production `refined-final` preserves those geometry/material results. Final packed geometry and normals match the reviewed export exactly; all 5,724 per-triangle RGBA samples match with zero exclusions and every used material rectangle is opaque. Packed closure/support/opening/native placement probes pass again. The model uses 1,908 triangles total, modest cropped materials and no additional atlas pages or allocated four-mip bytes. Source atlas/IDs/properties, other geometry, live install and saves are unchanged. Added the rim-counting check to the model skill.

Full native loading passes 468 bindings, zero unresolved, 264,822
triangles, max 4,962, 7 pages and 34.53 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-jelly-test-tube-geometry-delta.json` verifies all 467 outside-target
vertex/normal streams and source metadata against 2680b39e70203cc48ffe54a573c04f6993a209c9. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-jelly-test-tube-before-20261119-052218` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved jelly-test-tube integration: `66ad5a04d8cafd98444029ace1d8474640d17c32`.


### Yellow lawnmowers — four measured rigid facings, sloped deck and supported catcher

Personally inspected all original `DylansGardenStuff01_60..63` canvases and source properties, then the actual exported textured/opaque front/rear/side and fixed-scale source comparisons. Rebuilt the draft's overwide, tall constant-height deck as a rounded rectangular pressed shell with a low sloping front toe. Replaced the small rounded rear shroud with the observed sloped pale cover and original printed label; corrected the lower orange motor, black recoil cap, chamfered crankcase and finite pale front/side casing details. The black undercarriage stays below the deck. Source deck markings remain source-owned paint, rather than an unsupported floating sticker box.

Moved and reshaped the grass catcher behind the cover with its observed rising rear profile and finite hollow interior. Actual bidirectional intersection/containment/coplanar contact checks caught floating draft supports; rebuilt the two under-bag rails and handle bases into the deck and catcher. Every final facing has 49 positive closed components, four tire roots and no unsupported component. Rays through each actual mouth enter the real cavity and first hit its deep inner rear cap at canonical Y=-0.704; offset rays hit the finite mouth rim. Normals are outward on all serialized faces. No source alpha hides geometry or makes an opening.

Counted the four wheels and replaced hollow torus proxies with solid closed four-ring tire profiles, real side caps, hubs and axles. Each tire is genus zero; inverse-transform measurements preserve circular radii to below 1.5e-7. Native PackLoads/Recipe/Cook verifies floor0, height0.638655305, eight tire tangent vertices and stance area0.1961981 in every facing. No invented flat floor or placement-property change. Jointly fitted original ground tangencies and grip endpoints across all four facings: common wheel/handle dimensions, proper rigid yaw and XY anchor translations only; landmark residuals are 0.56–2.49 source pixels. Actual final exports undo to the same geometry within 1.5e-7, without height-dependent shearing or source-camera changes.

Fixed-scale source IoU improves draft0.50870/0.53065/0.62050/0.59239 to0.82449/0.82449/0.74903/0.74912. Lit RGB MAE improves49.78/46.69/32.69/36.87 to17.72/17.51/23.27/22.79. Remaining differences include soft fabric/paint boundaries, small hardware highlights and the source's slightly inconsistent opposing-view dimensions; hidden joinery/finishes are inferred. Source-fitted uniform coatings keep unprinted motor, rubber and metal clean, while cropped depth-owned fields retain deck/cover markings and fabric variation. Highlight clipping is below0.07% of sampled albedo channels. Geometry is2,428 triangles per facing, 9,712 total, versus3,312 each in the frozen draft (26.7% fewer).

Final visual evidence is `community-yellow-lawnmowers-parent/refined-final-v2`, `fixed-final-v2` and `neutral-final-v2-frs.png`. Original source keys, metadata, pixels and properties remain unchanged. Strict source hashes/packing and source-sampled material guards reject unexpected art; cold/warm/reverse geometry, normals, descriptions and material bytes match, local UVs pass, every material is opaque, and production AST matches the reviewed candidate. Final packed geometry/normals match exactly and all29,136 per-triangle RGBA samples agree with zero boundary exclusions. Used packed UV rectangles are opaque; constant-coating faces collapse to a single opaque UV, avoiding mip-gradient issues. Packed closure/support, cavity, circular tire/rigid-facing and native stance checks all pass again. Full-pack pages and four-mip allocation remain unchanged; no per-frame Lua or runtime scan was added.

Full native loading passes 468 bindings, zero unresolved, 274,428
triangles, max 4,962, 7 pages and 34.53 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-yellow-lawnmowers-geometry-delta.json` verifies all 464 outside-target
vertex/normal streams and source metadata against 66ad5a04d8cafd98444029ace1d8474640d17c32. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-yellow-lawnmowers-before-20261119-052905` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved yellow-lawnmowers integration: `5cba3cff517c7cb833e9a4aec958dbb28a16fced`.


### Pink and blue flower planters — measured carcass, original grain and finite rosettes

Reviewed both original `DylansGardenStuff01_30/31` canvases, frozen candidate and actual installed-before/front/rear/side exports. The installed proxy had a plain box with three tall pink plants for both variants. Rebuilt the source's low, framed wooden container with three recessed planks and two narrow vertical battens per side, real corner posts, upper/lower rails, finite fasteners, a raised open rim and recessed soil. Rectified clean original wood patches supply inferred rear grain without copying printed fasteners or whole object pictures. Visible finishes recover their own source pixels on actual depth-owned surfaces; the draft's procedural grain and guessed flower colors were replaced by original sampled wood, foliage, petal and center colors.

The two original lower wood-body crops (rows55–100) are byte-identical; the blue canvas is offset(-5,-1) pixels. That proves a shared0.86-square carcass with the measured separate XY anchors, rather than moving its bounds with foliage. The source-fit carcass height is0.56. Height adjustment happens before round stems/fasteners are constructed. Source yellow centers and colored petal groups guide40 pink and38 blue finite, five-lobed rosette clusters, including rooted stems, attached leaves and pale center volumes. Cluster splitting and hidden root depth remain inferred; no exact botanical/count claim. Fuller closed corollas replace sparse flat petal proxies. The blue and pink contents retain genuinely different original palettes and arrangements.

Every actual serialized solid is closed, consistently outward, positive-volume and duplicate-free:227 pink /219 blue components, one floor root each, and all intended support joints reach that root through the soil/wood structure. All polygon fan triangles and normals pass orientation checks. Four rays per model hit the solid raised rim atZ0.56;47/54 independent clear gaps reach the real recessed soil atZ0.48409917. No material alpha creates those openings or hides excess geometry. Installed PackLoads/Recipe/Cook verifies nativefloor0, height0.606000006, two finite floor triangles and contact area0.67239998827 per planter.

Personally inspected the actual opaque/textured fixed-scale source pairs and front/rear/side models in `community-flower-containers-parent/refined-v7`, `fixed-v7`, `neutral-v7-frs.png`, the equivalent guarded `refined-final`, and the final source/installed-before/packed comparison sheet. Source IoU improves frozen0.92032/0.85388 to0.97733/0.97733; lit RGB MAE29.31/29.58 to8.47/8.73. Sampled albedo-channel clipping is0.20%/0.056%. Remaining differences concern individual flower lobes, soft source fringes and unobserved rear construction, while the distinct body, grain, dense planting and colors now follow the reference. Final triangle counts4708/4524 stay below5000, versus4468 each in the frozen draft.

Strict original source hash/packing/property guards pass; cold/warm/reversed geometry, normals, descriptions and material bytes are identical, local UVs are valid and all materials are opaque. Production AST and final packed geometry/normals match the reviewed candidate. All27,696 actual per-triangle RGBA samples match exactly with zero boundary exclusions; every used packed material rectangle is opaque. Packed closure/support, opening/fan-normal and native floor proofs pass again. The initial packing increased four-mip allocation to41,779,200 bytes; a measured grouping swap (sprite30 with city_deco_tk_01_10) restores36,208,640 bytes on the same seven pages with unchanged geometry and texture detail. No texture downsampling or per-frame work was added. `measured-atlas-swaps.json` records both actual group allocations. Model skill records the shared-body/canvas-offset check; builder contract now requires active-assignment verification before resumed writes so frozen work remains parent-owned.

Full native loading passes 468 bindings, zero unresolved, 282,684
triangles, max 4,962, 7 pages and 34.53 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-flower-containers-geometry-delta.json` verifies all 466 outside-target
vertex/normal streams and source metadata against 5cba3cff517c7cb833e9a4aec958dbb28a16fced. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-flower-containers-before-20261119-055910` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved flower-containers integration: `f7f4120f2388f9a775d5d6bac492fa9e84dda670`.


### Flower barrels — measured shared bodies, hollow handles and individual supported planting

Reviewed all five original `DylansGardenStuff01_38..42` canvases, the frozen candidate and actual primary-before/front/rear/side exports. The old installed assets were solid cylinders carrying whole-object pictures. The draft still used foliage edges to estimate barrel height, gave the dense bush a false sideways anchor from transparent crop margins, treated the dirt-filled variant as empty, floated thin soil disks inside oversized openings and calculated strap radii in inconsistent height units. Parent rebuilt the shared body from visible empty-barrel landmarks and independently checked the lower wood pixels of each planted variant. The measured canvas translations are38(0,0),39(+1,0),40(-6,+1),41(-2,+1),42(-3,-1); their wood colors remain distinct. These crops are similar, not byte-identical.

The new0.232-radius,0.39-high stave body has a flared0.45-high open rim, real inner walls and a0.035-high interior floor. Two finite iron straps follow the actual radius separately at both ends, penetrating the body enough to be supported. Empty and soil-only barrels have two tall elliptical wooden handles with genuine holes. The42 variant contains actual soil atZ0.42; all planted soil volumes overlap their floors/walls, rather than floating inside an open cavity. Visible finishes come from each original depth-owned source region; inferred rear wood uses a clean band-free original stave strip. No original source keys, values, properties or pixels are modified.

Root replaced the broadleaf draft's long generic lobes and painted core with13 measured individual ivy-like outlines on independently tilted finite leaf planes, ear-clipped faces and attached stems, plus24 inferred radial interior/rear leaves. This preserves actual lobe shapes while giving the plant volume. Their unobserved depth and reverse arrangement are inferred. The pink crown now has80 finite five-lobed flower heads with sampled centers around the entire supported green core, rather than front-only shards over a bare magenta rear egg. The dense bush has120 attached leaves distributed around its whole core. All flowers/leaves are opaque geometry; source alpha does not hide excess shape or make holes.

Personally inspected `refined-v7/comparisons/00.png`, `fixed-v7` and `neutral-v7-frs.png`, including actual rear and side views. Fixed-source IoU for38..42 improves frozen0.861/0.789/0.850/0.582/0.870 to0.905/0.823/0.917/0.896/0.905. Lit RGB MAE falls24.04/22.35/34.65/24.83/21.44 to2.65/5.37/13.52/4.09/2.42. The flower variant has1.76% sampled albedo-channel clipping; others zero. Remaining differences concern soft silhouettes, individual occluded leaves/petals, stylized source highlights and unseen plant/joinery depth. No claim of exact botanical reconstruction.

All actual serialized solids are closed, consistently outward, positive-volume, duplicate-free and supported:5/78/173/125/6 components respectively, one floor root per barrel and no unsupported parts. Support checks test opposing edges both directions, containment and coplanar contact. Every polygon fan triangle and normal is outward. Rays verify four solid rim points per empty/soil-only model, the different real interior floors and both unobstructed handle holes bounded by solid wood. Installed native PackLoads/Recipe/Cook proves floor0,14 finite floor triangles and positive contact area0.116269 per barrel. Triangle counts732/3036/4432/4656/856 remain below5000.

Original-source guards, local UV bounds, cold/warm/reverse geometry/normals/descriptions/material determinism and all-opaque materials pass. Production AST matches the reviewed candidate. The final texture optimization stores uniform coatings as1x1 fields and collapses their UVs;41,136 actual per-triangle RGBA samples match the reviewed export exactly with zero boundary exclusions and identical geometry/normals. Visible leaf/petal finishes share depth-owned fields while hidden materials retain their own sampled colors. Final packed equivalence, opening/fan-normal and native floor probes pass. The unsplit build allocated41,779,200 four-mip RGBA bytes. Tested model-grouping swaps and wider pages did not produce a smaller measured fit. Measuring all95 boundaries of the first96-model group found a19/77 split: eight pages allocate37,601,280 bytes, an increase of1,392,640 bytes over the prior seven-page36,208,640-byte pack. This retains source detail while avoiding the much larger doubled first page; no geometry, object order or texture pixels change. `measured-split.json` records actual group allocations. No texture detail is downsampled and no per-frame code is added. The final repack also preserves all463 outside-target meshes/normals and282,464 actual per-triangle RGBA samples exactly, with zero boundary exclusions. Full final native loading covers468 models; the final316-test suite and Ruff checks pass.

Full native loading passes 468 bindings, zero unresolved, 296,176
triangles, max 4,962, 8 pages and 35.86 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`community-flower-barrels-geometry-delta.json` verifies all 463 outside-target
vertex/normal streams and source metadata against f7f4120f2388f9a775d5d6bac492fa9e84dda670. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/community-flower-barrels-before-20261119-065427` contains 495 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de4dffdd0b3116add33460e0f9fd4b85d19a9c7f` unchanged.

Approved flower-barrels integration: `8caaee6b953013fbed8c92db15319cb9d7555cd1`.
