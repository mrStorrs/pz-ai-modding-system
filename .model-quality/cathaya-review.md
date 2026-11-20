# cjsCathayaValley3DModels source quality review

2026-11-20. **88/88 families and 256/256 variants reviewed.**

0 families and 0 variants are not yet completed. In-game checks remain pending.

Current native budget: 213,622 triangles, maximum 4,764, 6 atlas pages, 66,846,720 RGBA
bytes with four mip levels (63.75 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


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


### Cathaya emoji decorations: parent review and final reconstruction

Completed22 families/43 variants: Angry, Bored, Dead, Drunk, Endurance, Cold, Heavy Load, Hungry, Hungover, Hyperthermia, Hypothermia, Injured, Pain, Panic, Restricted, Sick, Stressed, Thirsty, Zombie, Unhappy, Wet and Windchill. Personally inspected every original and all actual front/rear/side exports. These source items are wall-mounted pictograms: their observable printed/icon silhouettes are retained as finite contoured reliefs/cutouts, with a domed red Angry face and shallow shaped Unhappy relief. This does not substitute for volumetric furniture elsewhere in the catalogue.

Parent rebuilt Dead's two open rectangular faces as two separately closed source-contoured skull/jaw pieces with3mm thickness and finite wall backing. Alpha32 traces the physical skull core; softer outer pixels are antialias fringe. Parent replaced Endurance's coarse3-pixel step mesh with a fitted lung contour and a real bronchial opening, reducing3336 triangles to784/800. Its3mm cut edge follows the opaque observed body; white tracheal branches and the complete original print remain. Independent actual wall-normal rays pass through both final openings with zero hits; both closed components have genus1. Parent corrected Windchill's rear/pole materials so the visible black pole continues as black around the rear/rim. Parent repaired half-texel source sampling on Hungry/Injured/Hungover/Hypothermia/Thirsty; Injured now retains15 closed bone/fragment components per facing using the lower16.5 alpha contour and unsimplified tiny loops when simplification would erase them. Its fixed-source alpha128 IoU improved .882/.909 to .990/.990. Production scratch-path dependencies were removed and strict source checks accept only the three known offline grid-context fields.

All43 actual final meshes pass directed closed topology, positive-volume components, no duplicates/degenerates/overused edges, finite unit outward normals, and finite support area at the correct X/Y=-0.5 wall for every separate component. Final vertex/normal streams exactly match the independently reviewed candidates (41 from refined-v3 and the final2 lung contours from lung-contour-v5). Parent inspected all43 fixed-scale original/actual section pairs and whole/front/rear/side views; final source-camera alpha128 silhouette overlap is .9725–.9992. All86 final whole/section comparisons retain their original local anchors. Cold/warm/reversed source/geometry/texture/localUV checks pass for all43; production/tested parent generators are AST-equivalent. The213 outside-target sprites retain all geometry and source-facing metadata, including the previously approved46 poster variants.

Cutout/relief thickness, edge/reverse finishes and face curvature are inferences from the wall graphics. Some backs continue the original motif; others use source-sampled plain finish. They are explicitly inferred, not newly discovered reverse art. Tiny alpha fringes or isolated subpixel residue are distinguished from the retained white branches, fragments, chain, droplet and flag/pole structures. Bright source artwork is pre-lit; bounded exposure correction and real normals cannot reproduce all white highlights under directional light. Actual per-print footprint RGB errors and saturated-channel fractions are recorded in parent-fixed-final.json. No emission, false normals, open rectangular stand-ins, runtime extraction or per-frame work is used. Static/native checks do not establish measured game frame times or in-game appearance.

Evidence: cathaya-emoji-parent/originals0/1, parent-final-geometry.json, parent-final-lung-openings.json, parent-final-outward-normals.json, parent-source-cache.json, parent-production-equivalence.json, parent-fixed-final.json, parent-fixed-sheet0..2, parent-refined-frs0/1 and final-pack comparisons cathaya-emoji-cutout-families-pack-review-v1/00..08.png. Native log cathaya-emoji-cutout-families-final-v2-build.log;310 regression log cathaya-emoji-cutout-families-final-v2-tests.log. No remaining fixable static findings. Game remains running; only isolated assets/tools were changed, with no live/save/config changes.

Full native loading passes 256 bindings, zero unresolved, 71,836
triangles, max 3,008, 4 pages and 37.19 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-emoji-cutout-families-geometry-delta.json` verifies all 213 outside-target
vertex/normal streams and source metadata against 2424f3316397490afbedf51997021b8ebd20820c. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-emoji-cutout-families-before-20261118-122903` contains 275 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved emoji-cutout-families integration: `9caf09c26302c2ca3844d8cadeba599353daa87e`.


### Final four Cathaya multi-cell poster families

Completed Poster16/17/18/19:32 sprites, eight full four-cell prints. Personally inspected original E/S art, complete metadata, all final source/previous/front/rear/side assemblies and32 individual fixed-scale source pairs. Original prints, text, contents and local/grid origins are preserved. The models use real finite2–3mm paper sheets and opaque source-sampled inferred backs, independently supported at wall X/Y=-0.5.

Parent corrected section ownership on Poster16/17/19. Uniform64px or nominal world-cell cuts had assigned neighboring source artwork to some individual sprites even though the full prints looked correct. The final source-band cuts derive from original packed alpha bounds, original trim and world grid offsets, with each adjacent seam owned exclusively. Poster19 raw section silhouette minimum improved .8250 to .9958; Poster17 improved .8036 to .9822 and Poster16 .8695 to .9678. Remaining small Poster16 differences reflect intentional overlapping bleed in the original tile crops; retaining both overlapping copies would duplicate shared paper geometry. Whole assemblies remain aligned, with final source-camera IoU .9975–.9996; final individual IoU .9678–1.0. Parent also corrected source half-texel and front-depth UV sampling for Poster17/19, made Poster16's back opaque, normalized the descriptive return contract, removed unused draft contour helpers and scratch path dependencies, and restricted strict source checks to ignore only the known offline grid context fields.

All32 final serialized geometry streams exactly match the reviewed candidates. Each of the eight actual assembled meshes is one consistently wound closed positive-volume component, without duplicate/degenerate faces or overused edges; intended cell seams have no overlapping interior caps. Every whole sheet has finite rear wall-support area. Cold/warm/reverse-order geometry, source hashes, textures and local UV checks pass; final production generators match the parent refinements. All224 outside-target geometry streams and original metadata/source references remain unchanged, including89 approved sprites.

As in the original tile artwork, several full poster lower corners extend approximately.02–.08 world units below localZ=0 (exact values in parent-final-geometry.json); their source anchors and silhouettes are deliberately retained rather than shifted arbitrarily. In-game wall elevation/placement and floor clipping remain runtime checks. Paper thickness, hidden finish and mounting are inferred. Bright baked source art still darkens under the actual directional light; Poster18 has measured bounded highlight clipping from inverse exposure. Final per-print RGB errors and saturated-channel fractions are recorded. No emission, false normals or transparent backing used to hide an oversized sheet; no per-frame code or runtime extraction.

Evidence: cathaya-final-posters-parent/parent-final-geometry.json, parent-production-equivalence.json, parent-source-cache.json, parent-fixed-final.json, parent-fixed-sheet0/1 and fixed-final/*, plus actual final comparison pages cathaya-final-wall-print-families-pack-review-v1/00/01.png. Full native catalogue256bindings72020tri/max3008/4pages38993920fourmipRGBA/0unresolved. Logs cathaya-final-wall-print-families-v1-build.log and310-test cathaya-final-wall-print-families-tests.log; Black/Ruff pass. No remaining fixable static findings within the source evidence. Game remains running, so live packs/configs/saves are unchanged and installation waits while catalogue work continues.

Full native loading passes 256 bindings, zero unresolved, 72,020
triangles, max 3,008, 4 pages and 37.19 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-final-wall-print-families-geometry-delta.json` verifies all 224 outside-target
vertex/normal streams and source metadata against 9caf09c26302c2ca3844d8cadeba599353daa87e. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-final-wall-print-families-before-20261118-125158` contains 277 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved final-wall-print-families integration: `f36e8b3026d4bc72d4c7d4302df81081f495e558`.


### Radioactive steel drums: parent reconstruction

Rebuilt both original54/55 variants as real cylindrical steel drums, source-fitted from the full original alpha bounds, floor anchor and cap ellipse. Parent replaced the distorted separately overlaid hazard symbol with the complete original paint, radiation symbol, seams and wear mapped onto the curved body itself. The body has thin rolled rims, a flat supported underside, source-textured steel top and a real9mm closed bung recess. No open decal sheet, invented radiation triangle pattern or heavy gray base flange remains.

The periodic body field projects only the observed original visible surface; the hidden hemisphere uses source-sampled label-free green. The seam lies on the back, with wrapped gutter pixels and corrected half-texel coordinates. The top derives from its own observed cap surface; a measured dark source cluster locates the bung. True cylindrical smooth normals are confined to the straight body, with actual geometric normals on the rim, cap and recess. Both actual exports are a single closed positive-volume genus0 solid with consistent directed edges, no duplicates, degenerates, non-manifold edges or floating separate decorations. Independent actual serialized rays first hit each bung floor9mm below the cap. Native PackLoads/Recipe/Cook testing confirms Z0 placement,30 outward floor triangles each and finite contact areas .383587/.395772.

Personally compared each original with actual full-pack front/rear/side previews and fixed-scale original-camera pairs. Final silhouette IoU .9897/.9821; matched RGB error is approximately4.49/4.76 on0–255. Saturated albedo channels are about5.3%, primarily the bright pre-lit yellow mark; clipping remains physically bounded. No emission or false normals are used. Hidden paint, rolled-edge thickness and unseen bung construction are inferred; source-specific alpha fitting produces subpixel dimensional differences between the two art variants. Source/cold/warm/reverse-order/localUV checks pass, and final geometry/normal streams exactly match the floor/recess-probed candidates. The final production generator is AST-equivalent to the reviewed parent generator. All254 outside-target geometry streams and all source metadata/IDs remain unchanged.

Evidence: cathaya-containers-parent/barrel-originals-zoom.png, barrel-geometry-v1.json, barrel-native-floor-v1.json, barrel-final-geometry.json, parent-source-cache.json (barrel pair), parent-fixed-barrel-final.json, fixed-barrel-final/*, and cathaya-source-steel-drums-pack-review-v1/00.png. Full native build cathaya-source-steel-drums-v1-build.log and310-test cathaya-source-steel-drums-tests.log; Black/Ruff F821/F823 pass. No remaining static findings. In-game placement/lighting and measured frame times are pending; the game remains running and live packs/saves/configs are unchanged.

Full native loading passes 256 bindings, zero unresolved, 72,756
triangles, max 3,008, 4 pages and 37.19 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-source-steel-drums-geometry-delta.json` verifies all 254 outside-target
vertex/normal streams and source metadata against f36e8b3026d4bc72d4c7d4302df81081f495e558. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-source-steel-drums-before-20261118-131258` contains 277 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved source-steel-drums integration: `289c816ac431f382b2e32ebac87bff1daba28bf2`.


### Bark umbrella buckets: parent reconstruction

Rebuilt both original identical 6/7 variants as actual straight round bark tubes with source-fitted width, floor anchor and height. The thick annular rim and eccentric black opening follow the observed source cluster, rather than the oversized concentric opening in the initial handoff. The real cavity has supported inner floor at Z=.052 and a solid underside at Z=0. The nearest-sampled original bark finish follows the visible cylindrical surface; the hidden rear uses inferred continuation of its own label-free bark patch. Wrapped texture gutters and correct half-texel UVs remove the visible front seam. Canonical angular samples make the exact serialized wrap seam watertight, including decimal rounding ties.

Each actual exported variant is one closed positive-volume genus0 solid, 576 triangles, no duplicated/degenerate/non-manifold faces, with consistent directed edges and outward effective normals. Independent rays reach the actual cavity floor at .052 and the solid annular rim at .5740992. Native PackLoads/Recipe/Cook testing confirms Z0 support with 48 floor triangles and finite contact area .13087674 per variant. Personally reviewed original-camera source pairs and actual final front/rear/side exports. Fixed-scale silhouette IoU is .975986, matched RGB error 6.503 on 0–255, saturated albedo channels zero. Hidden grain and unseen inner construction remain inferred; subpixel silhouette/lighting differences remain, not represented as pixel-exact fidelity.

Final production generator is AST-equivalent to the probed parent candidate. Its actual serialized geometry/normals match that candidate exactly; cold/warm/reverse-order source and local-UV checks pass. All254 outside-target geometry streams and original source properties/metadata remain unchanged. All310 offline tests, Black24.10.0 and Ruff F821/F823 pass. Full native loading passes256 bindings/73628 triangles, max3008,4 atlas pages/38993920 four-mip RGBA bytes, zero unresolved. Evidence: cathaya-containers-parent/bark-geometry-v7.json, bark-native-floor-v7.json, bark-final-geometry.json, bark-production-cache.log, parent-fixed-bark-final.json, fixed-bark-final/*, and cathaya-source-bark-tubes-pack-review-v1/00.png. No remaining static findings. In-game placement, lighting, pickup and measured frame times remain pending. Game currently running under PID202518; live pack, saves and configs unchanged.

Full native loading passes 256 bindings, zero unresolved, 73,628
triangles, max 3,008, 4 pages and 37.19 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-source-bark-tubes-geometry-delta.json` verifies all 254 outside-target
vertex/normal streams and source metadata against 289c816ac431f382b2e32ebac87bff1daba28bf2. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-source-bark-tubes-before-20261118-134112` contains 277 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved source-bark-tubes integration: `cf74e1014c538e0b668b205085c1c5b5fa2bce56`.


### Open ammunition crates: parent refinement

Retained the useful single hollow shell from the frozen handoff and corrected its actual object-space dimensions, taper, height and both floor anchors against the original alpha outlines. Replaced the incorrect .085-deep floor with an inferred supported .24 cavity floor matching the visible interior footprint. The 252-triangle shell includes three raised molded ribs, chamfered corners, finite walls, continuous annular rim, real opening and flat Z0 underside. Both facings retain their original AMMO stencil on the correct observed end.

Corrected the source material half-texel mapping and baked exposure with real geometric normals. Offline depth rasterization now gives each source pixel to its actual visible surface group; hidden wall and floor areas receive their own observed median finish rather than copied foreground lettering or rib patterns. A one-pixel texture gutter across group boundaries preserves thin source lettering. Cropped opaque fields bound atlas allocation. There is no alpha-hidden body, floating label sheet, emission, runtime rasterizer or per-frame work. Opposite unseen paint, interior continuation, cavity depth and small molding thickness remain inferred; original pixel-art asymmetry means source-fit silhouette overlap is .9640/.9646, not exact. Matched RGB error1.145/.887 on0–255; saturated albedo fractions1.29%/.92%, primarily the pre-lit white lettering.

Parent personally inspected originals, source-coordinate landmarks, actual exported front/rear/side views and fixed-scale source pairs. Independent actual serialized closure checks find one positive genus0 shell per variant with consistent opposite directed edges, no duplicate/degenerate/non-manifold faces, outward effective normals and supported underside. Actual opening rays first hit the real inner floor at .24. Native PackLoads/Recipe/Cook probe confirms Z0 contact, six floor triangles and area .435016 per variant. Final production generator is AST-equivalent to the reviewed candidate and final serialized vertex/normal streams match the independently probed candidate exactly. Source/cold/warm/reverse-cache/localUV checks pass. All254 outside-target vertex/normal streams and original source metadata/properties/IDs remain unchanged.

Evidence: cathaya-containers-parent/ammo-source-v8/comparisons/00.png, ammo-geometry-v8.json, ammo-native-floor-v8.json, ammo-final-geometry.json, ammo-production-cache.json/log, parent-fixed-ammo-final.json, fixed-ammo-final/*, and cathaya-source-open-ammo-crates-pack-review-v1/00.png. Full native256 bindings/74108tri/max3008/4atlas38993920 four-mip RGBA bytes/0unresolved;310 offline tests, Black24.10.0 and Ruff F821/F823 pass. No remaining static findings. In-game pickup/placement/lighting and measured frame times remain pending. The game is running, so live pack, saves and configs remain unchanged.

Full native loading passes 256 bindings, zero unresolved, 74,108
triangles, max 3,008, 4 pages and 37.19 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-source-open-ammo-crates-geometry-delta.json` verifies all 254 outside-target
vertex/normal streams and source metadata against cf74e1014c538e0b668b205085c1c5b5fa2bce56. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-source-open-ammo-crates-before-20261118-135154` contains 277 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved source-open-ammo-crates integration: `20c9e777d19e425e600a509099f1a5bd21a8fc78`.


### Green and gray grocery cages: parent reconstruction

Rebuilt both original families, four facing/color variants, as tall rectangular metal cages with two perforated bays and a continuous red framed seven-board access panel. Parent replaced the diamond wire lattice and invalid coincident component seams with three continuous finite perforated metal sheets. Each side has36 source-positioned round through-holes and two actual rounded handle openings. The green source was rectified and its dark hole/handle clusters measured; sourceE/S alpha is an exact horizontal mirror, so opposite observed panels retain the matching layout. Hole cross-sections remain round in object space after recovering the actual rectangular width/depth and floor anchors. The original source has a wider access face than its metal side; parent corrected the initially assumed square footprint using shared physical X/Y/Z dimensions and independently checked original-camera corner bounds.

The .012-thick perforated sheets have real reinforcing bands around the handle rows, bevel clearance at their apertures, four grounded posts, a supported solid lower tray, a finite red frame and seven supported wood slats. Parts overlap at intended structural joints; none floats unsupported. All22 actual serialized parts per variant are closed positive outward volumes with consistent directed edge pairs, no duplicated/degenerate/non-manifold geometry. Each main sheet has genus38, each handle collar and access frame genus1. Independent actual geometry rays pass through all114 round-hole/handle apertures per variant; effective normals point outward. Native PackLoads/Recipe/Cook testing confirms Z0 support, ten outward floor triangles and finite contact area .5278294 per variant. Parent contact graph reaches every component from five floor roots.

Restored each variant's own original metal shading, handle wear, red paint and wood grain on its actual visible surfaces, using depth ownership, correct half-texel UVs and real geometric normals. Unobserved interior/rear paint and perforation continuation are inferred from its own finishes. Per-surface cropped fields and omission of unobserved fields halve the family atlas allocation from1024x2048 to1024x1024,5.33MiB with four mip levels. Offline triangulation uses a bounded cache keyed by explicit immutable geometry, never object identity. There is no runtime modeling or per-frame Lua. Each variant has4604 triangles, below the5000 ceiling; the complete pack has92476 triangles/max4604, five atlas pages/44564480 four-mip RGBA bytes. Measured in-game frame times remain pending.

Personally compared all original art with actual full-pack front/rear/side exports and eight fixed-scale source/whole pairs. Silhouette IoU .9528–.9567, matched RGB error about1.12–1.43 on0–255, zero saturated albedo channels. The actual open interior/perforations can reveal background where the original pre-lit sprite painted opaque shadow; no false blocking sheet was added to conceal those real openings. Small original pixel-art asymmetries and baked lighting remain bounded fidelity limitations. Final production generator is AST-equivalent to the reviewed parent candidate; actual serialized geometry/normals match the independently closure/support/opening/native-floor-probed candidate exactly. Source/cold/warm/reverse-cache/localUV checks pass. All252 outside-target geometry streams and all original source metadata/properties/IDs remain unchanged.

Evidence: cathaya-containers-parent/original60..63 zooms, grocery-hole-centers.png/json, grocery-physical-fit.json, grocery-structure-v9.json, grocery-openings-v9.json/log, grocery-native-floor-v9.json, grocery-production-equivalence.json, grocery-production-cache.json/log, grocery-final-geometry.json, parent-fixed-grocery-final.json, fixed-grocery-final/* and cathaya-grocery-perforated-cages-pack-review-v1/00.png. Full native256 bindings/0unresolved and310 offline tests, Black24.10.0 and Ruff F821/F823 pass. No remaining static findings. In-game placement/pickup/lighting remain pending. Game running, live pack/saves/configs unchanged.

Full native loading passes 256 bindings, zero unresolved, 92,476
triangles, max 4,604, 5 pages and 42.50 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-grocery-perforated-cages-geometry-delta.json` verifies all 252 outside-target
vertex/normal streams and source metadata against 20c9e777d19e425e600a509099f1a5bd21a8fc78. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-grocery-perforated-cages-before-20261118-141639` contains 277 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved grocery-perforated-cages integration: `b332936913092bd62fdb9f0a1fd7184ed3ad5071`.


### Four wheelie-bin families: parent reconstruction

Rebuilt all16 red hazardous, blue recyclable, green kitchenwaste and gray otherwaste facings. Parent recovered the shorter front/longer side profile and a gradual full-height taper, replacing the old straight body and incorrect front/side split. Actual source glyphs and worn plastic are retained, including the original white X, three-arrow marks and kitchenwaste symbol; no invented triangle geometry substitutes for them. The finite hollow body has a closed raised-rim lid, real recessed handhold floor, connected rear handle, paired compressed tire contact patches, a continuous axle, actual hubs and body-mounted brackets. Parent fixed the old wheel/bracket flotation and the radial air gap between hubs and tire rings. Source-specific front/rear standing profiles follow the visibly differing authored facings; all tire/axle/handle cross-sections remain round in object space, with global uniform scaling for the complete running gear. No screen-ray inflation or false normals are used.

Own-surface depth ownership and corrected half-texel cropped fields retain the original paint/labels. Observed opposite-facing art supplies the known reverse finish instead of leaving those sides plain. Hidden underside/construction, small plastic wall thicknesses and contact compression are inferred. All13 front-mode and12 rear-mode parts are closed positive-volume directed shells with no duplicate/degenerate/non-manifold geometry and a connected actual triangle-contact graph from three finite floor roots. Independent actual serialized rays first hit the recessed grip floor .025*profile-height below the cap; all effective geometric/smooth normals point outward. Actual final full-pack PackLoads/Recipe/Cook confirms floorZ0 and finite contact area for all16, minimum .0179673.

Personally reviewed all16 original images against actual full-pack front/rear/side and fixed-camera exports. Final32 individual/whole comparisons give alpha128 IoU .8599–.9203 and matched RGB error1.74–3.46 on0–255; maximum saturated albedo channels2.07%. These are bounded low-poly reconstructions, not pixel-exact copies: original facings differ slightly in shape/anchor, and small silhouette/wheel/molding deviations remain. Native lighting/white-ink gamut and hidden construction are documented limitations. All visible identifying hardware, content variants and markings are present. A higher-segment rounded-corner alternative exceeded the family atlas budget for negligible silhouette gain and was rejected; the final8-corner profile keeps916/904 triangles per front/rear variant and14,560 total for the16.

Final production generator is AST-equivalent to the independently checked candidate; final serialized vertex/normal streams exactly match it. Source/cold/warm/reverse-order/cache/localUV checks pass. All240 outside-target geometry streams and all original properties/source metadata/IDs remain unchanged. Full native loading passes256 bindings/0unresolved,106708 triangles/max4604, six atlas pages/55705600 four-mip RGBA bytes. All310 offline tests, Black24.10.0 and Ruff F821/F823 pass; no runtime Lua or game logic changed. Measured in-game frame times and placement/pickup/camera checks remain pending.

Evidence: cathaya-containers-parent/wheeled-bin-originals.png, bins-structure-v9.json, bins-recess-normals-v9.json, bins-native-floor-final.json, bins-final-equivalence.json, bins-production-cache.json/log, parent-fixed-bins-final.json, fixed-bins-final/*, and cathaya-source-wheelie-bins-pack-review-v1/00..03.png. Latest relevant console/live-link review is cathaya-source-wheelie-bins-live-review.json; the new payload is not live, so existing-game logs do not certify it. No remaining static findings. Primary/live pack unchanged; no task edits to saves, maps or load lists. Installation waits for the completed pack.

Full native loading passes 256 bindings, zero unresolved, 106,708
triangles, max 4,604, 6 pages and 53.12 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-source-wheelie-bins-geometry-delta.json` verifies all 240 outside-target
vertex/normal streams and source metadata against b332936913092bd62fdb9f0a1fd7184ed3ad5071. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/cathaya-source-wheelie-bins-before-20261118-154254` contains 279 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved source-wheelie-bins integration: `e76720b0f84d067770bcaf3398d92dd6b45a9a4d`.


The 46 Cathaya shelves use four source-measured steel structures across 11 families. The matching artwork on the four open-frame stock shelves and on the artistic, chemical and garden shelves is shared. Every original sprite and its container properties remain independent. Each whole rack has continuous formed trays, full-height steel uprights and through-slots with interior walls. The two-level forms leave their middle open. The bare frame has perimeter rails and one bottom tray. Rear and side faces use sampled steel tones.

All 22 assembled facings pass closure and support checks across 322 parts. The fixed source camera scores .836–.852 for the three-cell goods shelf, .659–.667 for the bare frame, .726–.780 for the two-tier shelves, and .814–.855 for the three-tier shelves. RGB error is below one channel value in all 22 source-overlap samples. All 276 tested property, trim and image changes were rejected and reverse-order output is identical. The largest remaining silhouette differences are the edges of thin braces, the post apertures and low-alpha printed shadows. All 225,268 atlas samples matched the independently reviewed targets and prior models, including nine samples aligned at the same pixel boundary after OBJ UV rounding.

Full native loading passes 256 bindings, zero unresolved, 143,492
triangles, max 4,604, 6 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-steel-shelves-geometry-delta.json` verifies all 210 outside-target
vertex/normal streams and source metadata against e76720b0f84d067770bcaf3398d92dd6b45a9a4d. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/cathaya-steel-shelves-before-20261120-002618` contains 281 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved steel-shelves integration: `2d5375900b7300b64d41b8114a6b7ffaf7b22136`.


The 33 variants include continuous wood locker cabinets, an inset shelf display fridge, raised open crates, loaded pallets, a fitted timber shipping chest, a hollow stone well, a tabletop helicopter, and supported floor and wall fixtures. The locker windows, fridge graphics, advertising and warning prints use the originals. The crate blue floor and the timber walls use separate bounded paint regions. The helicopter replaces the generic skids with source-derived wheels and independently grounded gear, a recessed cabin profile and connected thin rotor blades. The well has a real basin, rim, connected crank and rope. Road fixtures use complete wire loops supported by a continuous floor frame. All 27 assembled or single facing comparisons pass native closure and support checks across 629 components.

Fixed-source silhouette overlap is .966–.979 for the locker, .960–.971 for the fridge, .955–.964 for the shipping crate, and .737–.745 for the open crate. The well reaches .766–.816, the tabletop model .678 and paired road fixtures .677–.706. Thin detail and anti-aliasing around rails and rotors account for the largest shape differences. Matte white and saturated printed colors remain darker under the preview lighting on the wall placards. All 198 tested source changes were rejected, and all 93 material fields reproduce with reverse build order. All 198,108 atlas samples matched the approved export or prior texture, including two samples aligned at a shared OBJ UV rounding boundary.

Full native loading passes 256 bindings, zero unresolved, 158,740
triangles, max 4,604, 6 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-fixtures-and-storage-geometry-delta.json` verifies all 223 outside-target
vertex/normal streams and source metadata against 2d5375900b7300b64d41b8114a6b7ffaf7b22136. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/cathaya-fixtures-and-storage-before-20261120-002818` contains 281 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved fixtures-and-storage integration: `77d5214807b4075aa6402df481f4a0e4edd552e6`.


The final 30 Cathaya variants cover porcelain baths, toilets and urinals, tabletop displays, figures and wrapped floor props. The two-cell tub is continuous across the tile boundary and has a real rounded basin, mixing taps and a supported showerhead. Both toilet types have recessed bowls. The bare skulls, headphone display and plastic skeleton retain finite physical features and open gaps. The repaired mannequin boots, hoods and hoses, supported smaller details and joined posed-figure shells pass the geometry audit. The block and bundled figures keep their face artwork and exact property sets.

All 26 final assembled or individual scenes pass closure and support checks across 911 components. The six porcelain facings average .843 fixed-camera silhouette overlap, with the two tubs at .885 and .902. The visibly thin skeleton reaches .513–.557 across its two facings, with differences in the smallest ribs and joint shapes. The two-cell bundles reach .941–.960. The 22 native ray probes verified recessed surfaces in both well facings and all six bathroom assemblies. All 180 tested source drifts were rejected and all 153 material fields reproduced in reverse build order. All 339,394 packed atlas samples matched the isolated or prior approved export, including 786 samples aligned at the same pixel boundary. Atlas memory stays at six pages and 63.75 MiB. The largest piece is a three-skull display at 4,764 triangles.

Full native loading passes 256 bindings, zero unresolved, 213,622
triangles, max 4,764, 6 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`cathaya-final-furniture-geometry-delta.json` verifies all 226 outside-target
vertex/normal streams and source metadata against 77d5214807b4075aa6402df481f4a0e4edd552e6. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/cathaya-final-furniture-before-20261120-004204` contains 281 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `a14ce31ca3994b17038971f2feeb5814b180f683` unchanged.

Approved final-furniture integration: `0fe1c7e58f453c95434100a1df6eebedb147cc79`.

## Live installation

Installed commit `0fe1c7e58f453c95434100a1df6eebedb147cc79` through the existing live symlink with the game closed. The live pack contains all 256 reviewed bindings. The rollback `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/cathaya-live-before-20261120-005004` contains 274 verified mod files and 7 verified configurations. The configuration hashes matched after installation. In-game placement, camera appearance and measured frame times remain pending.
