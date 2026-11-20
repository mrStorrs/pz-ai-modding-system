# Grapeseed source quality review

**82 of 82 families and 267 of 267 variants reviewed.**

The first three working models remain byte-identical to `b318191`. The toolbox,
cabinet and safe use ten original sprite bindings. The original OBJ, MTL and
texture files match the first package. All ten rotations also pass the native audit.

All six pallet heights now have separate planks and runner channels. The
two steel drums have real hoops, recessed lids, and individually placed bungs.
The six tire stacks have visible open centers through their full height and
individual rubber sidewalls. Fixed-camera silhouette overlap is .943–.959 for
pallets, .939–.940 for drums, and .871–.911 for tires. All 14 variants pass
support and closure checks across 399 components. The native geometry passed
66 rays through pallet channels and tire bores or against their sidewalls.

All 14 packed models and their shared 1024×512 page match the reviewed exports.
The other 251 package files retain their bytes. All 84 source-drift cases
were rejected. Build order preserves geometry and the 23 material fields.
The entire native pack still has 260 models, 267 bindings and 49,456 triangles.
All 316 offline regressions passed. The preview tool reads the built package.
Placement, camera appearance and measured frame time remain pending.

Rollback `.runtime/model-quality/grapeseed-reference-furniture-before-20261120-005026`
contains 281 mod files and seven configurations with verified hashes.
The live installation stays on `c40ded3` while the pack review continues.

Approved review commit `7ec7eff529f2b33c25c6f580aa83e339b4b21948`.


## Store furniture

The covered table has a shaped cloth edge and a usable lower slatted shelf. The
damaged and overturned chairs share the source upholstery with different physical
poses. The tabletop console has separate faceplate, vents and connectors. Both ATM
facings have sloped hardware, inset readouts and original labels. The pale appliance
has its own side metalwork, separated handle and piece-specific finish. The five
tabletop arrangements have open crates and individual objects at the source surface
height. Their hidden finishes use the source color samples.

All 12 assembled or single scenes pass closure and support checks across 218 parts.
Fixed-camera silhouette overlap is .893–.900 for the ATM, .922 for the console,
.954 for the appliance and .845–.877 for the chairs. The sparse tabletop variants
range from .713 to .830. The 12 packed assets and their atlas exactly match the
isolated export. The 255 assets outside this batch retain their bytes.

The full pack parses 260 models and 267 bindings with 53,108 triangles and
the original rotation data. The pack-wide offline cap was raised from 50,000
to 55,000 triangles to accommodate the detailed surfaces. The 1,500-triangle
per-model cap and existing material page size limits remain in force. In-game
placement and measured frame time remain pending. All 316 offline regressions passed.

Rollback `.runtime/model-quality/grapeseed-store-furniture-before-20261120-010418`
contains 288 mod files and seven configuration files with verified hashes.

Approved store furniture commit `7134f41da15bcd7ac773b3ba194e13763e537175`.


## Framed art, flags, prints and floor textiles

All 56 variants retain the original artwork. The framed art has a continuous
timber surround and a recessed face through both two-tile orientations. The
flags have actual folded depth and a flat upper mounting strip. The signs and
menu have thin backing, and the tabletop books, desk plaque and carpet pieces
use shallow solids at their original positions. The multi-cell assemblies
include only one joined frame or cloth body, with each binding carrying its
section of the geometry.

All 42 scenes passed closure and support checks. The two paintings are
.982–.992 fixed-camera overlap. The flags range from .899 to .980. The eight
carpet pieces reach .956, and the smaller tabletop items range from .720 to
.786. All 336 source perturbation checks failed closed. The 56 packed models
and the 1024×1024 material page match the isolated previews byte for byte after
normalizing the material filename. All 213 assets outside the batch match
the rollback copy.

The full native pack has 260 models, 267 bindings and 54,844 triangles. All 316
offline regressions passed. Rollback
`.runtime/model-quality/grapeseed-prints-and-fabric-before-20261120-011326`
contains 290 mod files and seven checked configurations. In-game verification
remains pending.

Approved prints and fabric commit `fca8886a88b23bed93a3b107ba32ecf05c34b50c`.


## Road and direction signs

The 25 variants use separate standing supports and printed plates. Each
two-cell sign has a continuous printable panel across the original seam.
The tools sign and manufacturing sign have distinct lower placards. The
manufacturing sign uses two round timber posts, and the bulletin board has
two legs and a cross member. Metadata with absent or inconsistent facings
retains its original values. The meshes follow the source artwork.

All 20 composed or individual signs pass closure and support across 51
components. The large assembled signs reach .936–.952 fixed-camera overlap.
The thinner single-pole variants range from .742–.921, with the largest
differences at pole and border edges. All 25 packed OBJ files and atlas
content matched the isolated review, with all other assets byte-identical.
All 150 source drift checks and 316 offline regressions passed.

The native pack loads 260 models and 267 bindings at 55,824 triangles and
keeps the original ten storage rotations. The pack audit cap is 56,000
triangles for this checkpoint. Rollback
`.runtime/model-quality/grapeseed-road-signs-before-20261120-011952` covers
292 mod files and seven verified configurations. In-game checks remain pending.

Approved asset commit `e858d4d9c4ae4640148a68a37bbe498912e03f31`.


## Mailboxes, refuse bins and street furnishings

The 32 variants have fitted mailboxes with curved metal cases, distinct
doors, and individually placed flags. Each mailbox keeps its own source
colors. Street trash containers have supported lids and handles. Both
yellow dumpsters join across their original two cells. The green bins
have real pockets with separate wheels and bags. The four sidewalk boards
have finite timber frames and printed faces. The masonry pillar has a
supported round cap and the tire keeps its open bore.

All 30 scenes pass support and closure across 286 components. The closed
waste containers range from .913 to .933 fixed-camera overlap, with the
paired dumpsters at .893–.896. The advert boards reach .860–.879. The
smallest mailbox differs at its flag and post edges. Mailbox silhouettes
range from .620 to .873. All 192 source drift checks reject mutations and
the 65 material fields reproduce in reversed order. All 32 packed assets
match the isolated approved exports. The 241 outside assets keep their bytes.

The complete native pack parses 260 models and 267 bindings at 59,424
triangles. The audit cap is 60,000 triangles for this checkpoint.
The original three assets remain byte-identical. All 316 offline
regressions passed. Rollback
`.runtime/model-quality/grapeseed-street-furniture-before-20261120-012407`
contains 294 verified mod files and seven verified configurations.

Approved asset commit `84a35fc901b87021847ee35b4dab1916b8682ecb`.


## Garden debris and loose props

The 23 variants use fitted solid rocks and balls, hollow wound hoses, corrugated sheet metal, planks, and loose brick assemblies. All 23 scenes passed closure and support across 168 parts. Fixed-camera silhouette overlap is .807–.908 for rocks, .903–.910 for balls, .635–.691 for hoses, .689–.735 for corrugated pieces, and .644 and .808 for brick piles. The revised plank pair reaches .885.

All 23 packed assets match their approved exports. The 252 outside assets retain their bytes. The source checks rejected all 138 drift cases and reproduced all 35 material fields in reverse order. The full native pack passed with 62,664 triangles and a 63,000 triangle cap. All 316 offline regressions passed. Rollback `.runtime/model-quality/grapeseed-garden-floor-props-before-20261120-012948` contains 296 verified mod files and seven configurations.

Approved asset commit `47c8f66a26856bf7018bc1115e6818392db3a69f`.


## Raised lettering and arcade sign

The nine sections retain their source letter faces and have finite-depth rims and physically open counters. The three joined signs use the source cell positions and preserve the exact orientation metadata. Five assembled scenes passed support and closure across ten components, with .973–.998 fixed-camera silhouette overlap.

All nine packed models match the approved exports. The source check rejected 54 drift cases and reproduced all 27 material fields in reverse order. The native pack passed at 65,684 triangles with a 66,000 triangle cap. All 316 regressions passed. Rollback `.runtime/model-quality/grapeseed-letter-signs-before-20261120-013448` contains 298 verified mod files and seven configurations.

Approved asset commit `c9d9cbcba69f54202adfe657860dfea1715a8510`.


## Flower benches and planted garden props

The 36 variants use closed, raised wooden trays with four grounded feet and soil beds. Each planter has its own rim, recessed soil and finish. The source foliage is carried by finite curved facets, with stems and branches anchored in the soil. Three dense topiaries have solid planted crowns. Stone beds have individual supported masonry, and the cover has a collar, inset dome and side handles. The original placement metadata is preserved.

All 36 scenes passed support and closure across 1,923 components. The bench silhouettes reach .870–.915, the individual potted plants .840–.968, and stone arrangements .830–.921. The fitted gnome and bench reaches .805 and the clustered gnome and pots .763–.871. The tall plant reaches .906. All 216 source drift cases rejected mutations and 141 material fields reproduced in reversed order. The 36 packed meshes match the approved exports. The full native pack passed at 86,878 triangles with an 87,000 triangle cap. All 316 offline regressions passed. Rollback `.runtime/model-quality/grapeseed-garden-benches-before-20261120-014609` contains 300 verified mod files and seven configurations.

Approved asset commit `933e22d9cbcc5b2848d6f1b37c9ffd94667af673`.


## Garden-store displays, timber stock and ornaments

The final 50 variants include open metal flower racks, timber shelves, stacked clay pots, loose and grouped flowerpots, birdbaths, bagged soil, a recessed dirt barrel, planters, gnomes and the fitted bear statue. Each palette uses individually seated stock. The two timber palettes have continuous panels and raised end rails in both facings. The 46 scenes pass closure and support across 2,225 assembled components. The timber pot stacks reach .938–.939 fixed-camera overlap and attached panel stacks reach .826–.838. Fine flowers and open wire racks reach .641–.887 and the two mounted gnomes .646–.674. The separate front, rear and side views retain the frame openings, seated pots and original printed faces.

The 50 packed meshes match their isolated approved exports and all 231 outside assets keep their bytes. The source guard rejected all 308 mutation cases and reproduced 110 material fields with reversed build order. The full source catalogue matches all 267 binary tile definitions. The native loader passed 260 models and 267 bindings at 109,018 triangles. The largest mesh has 1,468 triangles and the ten referenced texture pages account for 39,004,800 unpadded RGBA bytes across four mip levels. This is an asset budget. In-world alignment and frame-time checks are pending. All five original storage assets and the complete 267-binding legacy manifest remain byte-identical. All 316 offline regressions passed. Rollback `.runtime/model-quality/grapeseed-garden-shop-before-20261120-015054` contains 302 verified mod files and seven configurations.

Approved asset commit `301a6286807b1febe53407a502cc1ce97be3ba02`.

## Live installation

Installed checked commit `301a6286807b1febe53407a502cc1ce97be3ba02` with Project Zomboid closed.
The live entry resolves to the separate model project and all 267 source bindings
match the reviewed worktree. The rollback at `.runtime/model-quality/grapeseed-live-before-20261120-015305` contains
285 verified mod files and seven verified configurations.

## Isolated game verification

Project Zomboid 42.22.2 loaded the installed pack on a virtual display in a
fresh Grapeseed world. Viewpoint registered all 260 models and 267 sprite
bindings. Seven inventory probes passed, including the original toolbox,
bear statue, flower rack, joined timber stock, flowerpot, gnome bench and
garden cover. The run used its own save and mod selection. In-world appearance
and representative frame-time measurements remain pending.
The log is in `.runtime/model-quality/grapeseed-offscreen-test/installed-smoke.log`.
