# cjsEstate393DModels source quality review


## Full-pack review on 2026-11-21

Visually compared all 703 Estate 39 models with the local map sprites.
Reviewed fixed-scale source projections and oblique views. The finished
revision updates all 361 models initially flagged for visual changes and 16
related variants. The live pack is at `3c9fd78`.

The Viewpoint model loader and the headless first-person render-recipe
substitution passed for all 703 bindings. The substitution test used actual
map example coordinates for 483 sprites and a synthetic square for the other
220. A separate run covered four closed-to-open door transitions. The
generator regression suite passed all 317 tests.

The final pack has 497,490 triangles, with a 3,840-triangle maximum.
Unreferenced atlases were removed and 14 active pages were cropped. The
65 remaining pages total 175.36 MiB of unpadded RGBA across four mip levels,
down from 199.22 MiB at the start of this full-pack review. All 145,262
remapped UVs retain their sampled texels and the geometry is byte-identical
to the version before atlas compaction.

The per-model review and install history is in
`.runtime/estate-revisions/progress.csv`. The original side-by-side comparisons
are in `.runtime/estate-individual-review/`. Revision comparisons and the
native audit logs are in `.runtime/estate-revisions/`. See the placement and
lighting column in the tracker for the original 124 gameplay checks. Actual
first-person lighting, interaction and placement were outside the offline
verification.

## Previous furniture review

2026-11-20. **188/188 families and 610/610 variants reviewed.**

All source and native-loader checks passed. In-game checks remain pending.

Current native budget: 378,924 triangles, maximum 1,500, 18 atlas pages, 194,969,600 RGBA
bytes with four mip levels (185.94 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


## Kitchen, lab, and pub counters

Reviewed 11 families and 40 original variants against Estate 39's local
texture crops and tile properties. The pub counter bodies keep their wood,
inset details, and L-shaped corners. The Ro-Miku galley counters retain their
worktop finishes, real corner notches, vented door fronts, and concealed wall
mounts. The lab grille and pulls now connect to their cabinet. The steel and
white sinks have supported taps, recessed bowls, and the separate low plates
visible in the source sheet. The function of those lower plates is unclear
from the source art. The counter behind each white sink meets the wall at its
source-facing position.

The front, rear, and side comparison exports cover all 40 variants. The
physical checks found 483 closed, connected or directly supported components
across the 40 scenes. The source checks rejected 352 crop, property and
same-family dependency changes. The full build matched 59,554 sampled texels
on the changed models and 11,751 on the other 570, plus normalized samples on
21 exact texel boundaries. All original tile properties, bindings, and
source hashes were retained.

The native pack passed all 610 bindings at 31,622
triangles, with a 1,308 triangle maximum and 9
shared atlas pages. The four-mip unpadded budget is 48.14 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-shop-and-lab-counters-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-shop-and-lab-counters-before-20261120-023620` holds 636 verified mod files
and 7 verified configurations.

Approved shop-and-lab-counters integration: `d19b0dea7e76799af676568389d0b11f5dc78997`.


## Wall paintings and rugs

Reviewed all 58 painting sections and 46 rugs, grouped into 31 original
families. Framed portraits have solid wall-contact backs and the measured
raised edges. The wide Singer print, Dancer diptych and Ro-Miku AP artwork
retain their joined grids and original print seams. Each rug has a closed
thin floor-contact shell and its own source pattern. A shared geometry
routine handles the simple prints and rugs, and their exact source crops
remain individually guarded. The 46 rugs use 1,480 triangles total. The
comparison passes found projected silhouette overlap of at least 93.5%
across the 87 source scenes, with 99 supported closed components.

All 104 revised variants and the other 506 matched their independent
ground-truth mesh and packed texel checks. Both the source code and the new
pack also reproduce the previously reviewed white counter toe rail after
correcting an omitted material argument in the prior builder commit.

The native pack passed all 610 bindings at 42,578
triangles, with a 1,308 triangle maximum and 9
shared atlas pages. The four-mip unpadded budget is 53.46 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-prints-and-rugs-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-prints-and-rugs-before-20261120-024605` holds 641 verified mod files
and 7 verified configurations.

Approved prints-and-rugs integration: `eb2678c9c7e119de5914f7092aae94ed9b9b5698`.


## Beds, tables, cabinets, and bath fixtures

Reviewed 24 families and 90 variants from the original source. The joined
double bed has pillows, a duvet, a separate wood frame, and its source
checker comforter. Both pool tables have modeled rails and pockets or a
separate ball tray. The long desk retains the joined top, speaker and
woofer, controls, cable, and supports. I connected the chair back and
lowered its footrest to match the original. The wall-mounted vanities now
fit the original height with open wells, raised rims, and paired rear
brackets. The floor shading underneath the original vanity is part of its
sprite rather than a physical object. The bath shelf organizer rests at
the native tabletop height. The recycling bins have open wells, source
symbols on the observed sides, and consistent aqua paint on their reverse.

The comparison sheets cover 62 source-facing assemblies and independent
variants. Every scene passed physical support and outward closure checks.
Glass retains the source transmission and is drawn with alpha dithering by
Viewpoint. The opaque offline preview omits much of that low-alpha area.
The audit found 397 potentially missing used furniture and decoration
variants represented in the 610-sprite pack. The 16 other reported entries
are solid terrain floors with the FloorTile placement type. The full
source membership and exact source file digests are recorded in the
source-scope receipt.

The final build matched 131,016 texel samples on the new variants and
39,497 on the other 520, including five boundary samples resolved by the
same rounding normalization. Source tests rejected 898 drift cases.

The native pack passed all 610 bindings at 83,174
triangles, with a 1,308 triangle maximum and 10
shared atlas pages. The four-mip unpadded budget is 79.69 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-furnishings-and-bath-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-furnishings-and-bath-before-20261120-025018` holds 641 verified mod files
and 7 verified configurations.

Approved furnishings-and-bath integration: `5952500e2bd92221f47b95237df95839512b9461`.


## Garden tables, pottery, stone arrangements, and lighting

Reviewed 14 families and 61 variants. The garden workbench has a continuous
slatted top, correct shorter bottom shelf, supported end posts, and the
original two-cell seam. The pottery uses hollow lathed shells, source
colors and continuous ceramic finishes around each body. The flower
heads and leaves retain their observed silhouettes and have individual
stems distributed in depth. All 22 Japanese rock garden variants retain
their own stones, earth pattern, and original floor anchors. Installed
source variants of the black cherry blossom curtain, wall track lights,
floor lanterns, and light signs were compared at their original positions.

All 896 closed components in 54 scenes passed physical support and
outward closure checks. The paired pottery families use 1,420 triangles or
fewer per variant. The source checks rejected 924 mutations. Native
validation and independent packed comparisons passed, including 96,472
texel matches on the reviewed variants and 82,186 on the other 549.

The native pack passed all 610 bindings at 114,348
triangles, with a 1,420 triangle maximum and 10
shared atlas pages. The four-mip unpadded budget is 87.66 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-gardens-and-lighting-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-gardens-and-lighting-before-20261120-025935` holds 643 verified mod files
and 7 verified configurations.

Approved gardens-and-lighting integration: `9474b34239ba34e14a1384c3f372423bdc9d56a6`.


## Tabletop decorations, cabinets, curtains, and stair rails

Reviewed 15 families and 62 variants. The lavender tray has hollow blue
ceramics, individually supported leaves and blooms, and a grounded
serving board. The fruit service uses separate molded fruit, open cups
and bowls, and source colors. I attached the rolling cabinet's casters,
handles, and lattice to the frame. The curved jukebox retains its glass,
record carousel, and original control accents. The wall hardware now
supports all stair and curtain variants at the intended mounting planes.
The stair glazing retains the original low-alpha treatment for Viewpoint.

All 1,161 components in the 62 scenes passed support and closure checks.
The assembled tabletop positions retain their original native Surface
values. The headset's accent palette is sampled only from its two source
facings, so the full native build matches the standalone exports. The
final comparison confirmed 110,457 matching texels on the new variants
and 113,601 on the other 548, with another 10 on exact texel boundaries.

The native pack passed all 610 bindings at 150,428
triangles, with a 1,490 triangle maximum and 11
shared atlas pages. The four-mip unpadded budget is 98.28 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-small-furnishings-and-rails-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-small-furnishings-and-rails-before-20261120-030345` holds 643 verified mod files
and 7 verified configurations.

Approved small-furnishings-and-rails integration: `c914f913875da14e6ef7881a298a9f870992dda4`.


## Service cabinets, lab tables, and shelving

Reviewed 14 families and 38 variants. The wooden wall shelf and separate
slatted wall bin have their original outlines and structural mounts. I
added drawer slides and connected pulls, trim and shelf hardware so they
stay attached in side and rear views. The lab bench has a continuous
two-tile top, supported control panels and an open equipment bay. The
glazed fridge keeps its stocked shelves and original number painted on
the observed side. The appliance decor retains open slots, optical tubes,
recesses, and the individual sample racks. The mailbox has an open slot,
source-colored grid roof, supported siding and a grounded post.

There were 1,065 outward closed, supported components across 32
source scenes. Exact source tests rejected 314 drift cases. The full
build confirmed 64,956 packed texel matches on the new variants and
149,228 on the other 572, with eight further samples on exact boundaries.

The native pack passed all 610 bindings at 170,888
triangles, with a 1,490 triangle maximum and 12
shared atlas pages. The four-mip unpadded budget is 108.91 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-service-cabinets-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-service-cabinets-before-20261120-031134` holds 645 verified mod files
and 7 verified configurations.

Approved service-cabinets integration: `f64fc63864b5cc67ce069c1c5f45b99d33fbcf8f`.


## Raised wooden planters

Reviewed two families and 15 variants. Each raised wood crate has individual
slats, continuous rails, and recessed soil. The foliage has separated leaves
and flower heads in the original colors. The 3D leaves and visible stems keep
the planting readable from the side and rear. The densest sprite clusters use
simpler geometry than the source art.

The native exports passed with 20,524 triangles total and 1,663 closed,
supported components. All 300 drift cases were rejected. The packed textures
matched 61,565 sampled texels on the 15 reviewed variants and 170,733 on the
other 595, plus 12 samples resolved at exact texel boundaries.

The native pack passed all 610 bindings at 191,262
triangles, with a 1,490 triangle maximum and 13
shared atlas pages. The four-mip unpadded budget is 119.53 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-wooden-planters-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-wooden-planters-before-20261120-032133` holds 647 verified mod files
and 7 verified configurations.

Approved wooden-planters integration: `13ffc69c4d077f2ddae99373a54544161dea81ca`.


## Two-pot trellis benches

Reviewed four families and eight variants. They share the source bench
proportions, four grounded legs, two open planter boxes, and a separate
wooden lattice. The pink, yellow, green, and bronze shrubs use different
source-derived leaf finishes, and climbing foliage attaches to the
lattice. The lightweight foliage still leaves more of the rails visible
than the original dense sprite clusters.

The native build validated all eight scenes, with 11,456 triangles and
1,144 closed, supported components. Source guards rejected 104 changes.
Fixed source-view silhouette overlap ranged from 65.8% to 68.7%.
Packed geometry and sampled texture colors matched the reviewed export.

The native pack passed all 610 bindings at 202,638
triangles, with a 1,490 triangle maximum and 13
shared atlas pages. The four-mip unpadded budget is 119.53 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-garden-trellises-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-garden-trellises-before-20261120-032829` holds 649 verified mod files
and 7 verified configurations.

Approved garden-trellises integration: `27bfb60b5443ab24884047e43f453b19815c66b5`.


## Stocked garden shelving

Reviewed six families and 12 variants. Each shelf supports its original
arrangement of pots, jars, bottles, cartons or garden supplies. The watering
rack has a shaped can with a separate handle and spout, plus blue handled
jugs with their visible markings. The rose display has real gaps between
its slats and separately supported flowers. The foliage is sparser than
the painted reference, especially on the tall watering rack.

All 12 native models passed with 14,360 triangles total and 1,034 closed,
supported components. Fixed source-view silhouette overlap ranged from
64.5% to 79.1%. The crop and metadata checks rejected 204 changes. The
final pack retained the reviewed geometry and sampled textures.

The native pack passed all 610 bindings at 216,878
triangles, with a 1,490 triangle maximum and 13
shared atlas pages. The four-mip unpadded budget is 119.53 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-stocked-garden-shelves-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-stocked-garden-shelves-before-20261120-033747` holds 649 verified mod files
and 7 verified configurations.

Approved stocked-garden-shelves integration: `5d0db6abb27e674294c418f5185a45c4bf43b195`.


## Paired ornamental pots

Reviewed six families and 12 variants. The dracaena has curved leaves with
separate supporting canes. The other plants have their own small flowers,
color-specific leaves, stalks and branches. Each pair uses the reference
pot positions and profiles, including tapered ceramic, bulbous white
vases, and terracotta. The second vessel pass corrected soil visible
through the narrower base and added a source-sampled ceramic finish.

All 12 variants passed native validation with 16,180 triangles total and
1,259 closed, supported parts. Fixed source-view silhouette overlap ranged
from 53.3% to 66.3%, with the most visible remaining difference in the
density of dracaena and berry foliage. Source guards rejected 204 changes
and the full pack preserved the reviewed geometry and sampled texels.

The native pack passed all 610 bindings at 232,146
triangles, with a 1,490 triangle maximum and 15
shared atlas pages. The four-mip unpadded budget is 138.12 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-paired-floriculture-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-paired-floriculture-before-20261120-034250` holds 649 verified mod files
and 7 verified configurations.

Approved paired-floriculture integration: `e49c694037b2764b918b6726f658a52eaa901376`.


## Garden supply crates and potting displays

Reviewed two families and 20 variants. Crates now have full-height wood
slats, a supported floor beneath the pots and fitted grain from the
original views. The trays, cartons, bottles and shears each rest on a
physical surface. The three sunflowers have distinct tilted heads and
broad leaves, and the other potted displays have their own stems and
flower colors. Dense shrubs still read as fewer, larger clusters than
the original art.

The two native scopes passed 21,756 triangles and 1,402 closed, supported
components. Exact source checks rejected 318 changes. Final packed
geometry and stable texel samples matched the reviewed exports.

The native pack passed all 610 bindings at 253,132
triangles, with a 1,490 triangle maximum and 15
shared atlas pages. The four-mip unpadded budget is 138.12 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-plant-stock-displays-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-plant-stock-displays-before-20261120-035258` holds 653 verified mod files
and 7 verified configurations.

Approved plant-stock-displays integration: `c563596544bc0866d2b7b023b725eee7aba297c4`.


## Wall lamps, lettering and display shelves

Reviewed 11 families and 25 variants. The two strings of lights use
round bulbs, fitted wiring and wall clips. The timber lanterns have
layered caps, backplates, and recessed panes. The Live Music and Rusty
Rifle lettering has finite depth and the original open gaps. The
lightbox preserves the four-cell image and edge bulbs. The two shelves
and pub sign have supported rims, hardware, bottles, and pendants.

The native exports passed with 23,188 triangles and 356 closed,
supported components across 20 assembled scenes. The exact source
checks rejected 202 changes. The full pack retained the reviewed
geometry and the sampled texture colors.

The native pack passed all 610 bindings at 275,916
triangles, with a 1,500 triangle maximum and 15
shared atlas pages. The four-mip unpadded budget is 146.09 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-lamps-and-wall-signs-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-lamps-and-wall-signs-before-20261120-035916` holds 653 verified mod files
and 7 verified configurations.

Approved lamps-and-wall-signs integration: `9fb9b99f1a6f3bcf5c9205d7825a9f83a7adfd25`.


## Tabletop ornaments and gift displays

Reviewed 16 families and 32 variants. The tea service has hollow cups,
a continuous handle loop, and an open teapot spout. The record players
have fitted casework, actual discs and controls, with a translucent
cover on the POW deck. Both record crates hold separate jackets on
their floors. The espresso machine has an open brew bay, a supported
grate and projecting controls. The gifts, handled bottles, porcelain
vases, record displays, bust and rover use separate supported forms.

All three native scopes passed 34,974 triangles and 1,459 supported
components across 32 scenes. Source guards rejected 236 changes. The
full packed exports matched 104,919 sampled texels for the changed
variants, plus three exact-boundary cases.

The native pack passed all 610 bindings at 310,402
triangles, with a 1,500 triangle maximum and 16
shared atlas pages. The four-mip unpadded budget is 164.69 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-tabletop-ornaments-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-tabletop-ornaments-before-20261120-041145` holds 653 verified mod files
and 7 verified configurations.

Approved tabletop-ornaments integration: `9e0efe5c4c17a22c71de29400c41dddf608ddb2a`.


## Showcases, lockers and drafting desks

Reviewed 12 families and 31 variants. The drafting desk has a blue
print sampled from both source orientations, crossed legs and attached
tools. Wall shelves carry towels and toiletries. The lockers have
open or closed compartments as shown in the artwork, with rail-mounted
doors and raised pulls. The two-cell counter preserves its drawers
and pegboard holes across the seam. The shallow floral artwork uses
a fitted frame and an opaque rear.

All three native scopes passed, with 21,572 triangles and 1,264
supported components across 27 scenes. Source guards rejected 272
changes. Packed geometry and 64,714 sampled texels match the reviewed
variants. All 579 other variants match the preceding package.

The native pack passed all 610 bindings at 331,254
triangles, with a 1,500 triangle maximum and 16
shared atlas pages. The four-mip unpadded budget is 170.00 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-showcase-casework-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-showcase-casework-before-20261120-042340` holds 655 verified mod files
and 7 verified configurations.

Approved showcase-casework integration: `f1fea1d53fa7746438002acfb84da126b92f90e7`.


## Utility, laboratory and spa furnishings

Reviewed 8 families and 28 variants. The paired showers have chrome
riser pipes, valves, mounted heads and floor drains. The steel crate
graphics follow the original sprites, and the AC-02 lids have actual
recessed grilles. The lab bench has a molded tray, connected bracing
and grounded casters. The spa models include the assembled bath, open
trolleys with reeds and cosmetics, and a separate vase and rolled towel.

All three native scopes passed, with 24,140 triangles and 986 supported
components across 23 scenes. Source guards rejected 250 changes.
The packed geometry and 72,420 sampled texels match the reviewed
variants. All 582 other variants match the preceding package.

The native pack passed all 610 bindings at 354,566
triangles, with a 1,500 triangle maximum and 17
shared atlas pages. The four-mip unpadded budget is 180.62 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-utility-casework-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-utility-casework-before-20261120-042849` holds 655 verified mod files
and 7 verified configurations.

Approved utility-casework integration: `d9fc0be026f4ecf5b790f09f86ba9bf29e0b074d`.


## Powered furniture and consoles

Reviewed the final 12 families and 32 variants. The joined command desk
has physical drawer stacks, a source-painted control bank, separate
screens, a mounted dish and strapped field cases. The terminal monitor
prints retain the R and H graphics independently. The medical towers
have fitted stock, tinted panes and warning plaques. The wardrobe,
jukebox, refrigerator, optical display, flowering sand garden and
vial console preserve the main source forms and markings.

The three native scopes passed 25,336 triangles and 1,584 supported
components across 24 scenes. The source guard rejected 280 mutations
and rebuilt 161 material fields identically in reverse order. The
packed meshes matched 76,006 sampled texels and two boundary cases
for this batch. All 578 other bindings passed the geometry and
texture-equivalence check.

The completed 610-variant scope covers the placeable furniture and
decorations in the audited source inventory. Sixteen owner-tagged
`robin_floor01_*` definitions are terrain floor tiles outside the
furniture scope.

The native pack passed all 610 bindings at 378,924
triangles, with a 1,500 triangle maximum and 18
shared atlas pages. The four-mip unpadded budget is 185.94 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `estate-powered-furniture-geometry-delta.json`.
Rollback `.runtime/model-quality/estate-powered-furniture-before-20261120-044116` holds 657 verified mod files
and 7 verified configurations.

Approved powered-furniture integration: `34cb3c98a54727ab24615933db1bcc1cf1ec5420`.

## Live installation

Installed checked commit `34cb3c98a54727ab24615933db1bcc1cf1ec5420` with Project Zomboid closed.
The existing live symlink resolves to the standalone Estate 39 model mod.
All 610 bindings match the reviewed worktree. Rollback
`.runtime/model-quality/estate-live-before-20261120-044641` contains 636 verified mod files and
7 verified configs. Native validation
passed at 378,924 triangles and a 1,500-triangle maximum per mesh.
In-game placement and representative frame-time checks remain pending.

## Doors, stairs, roofs, and pack-wide visual review

Estate 39's compiled map places 20 instances of the open sliding-door tiles
`robin_wallspecial01_6`, `_7`, `_14`, and `_15`. Their tile definitions
lack door flags. The four closed source partners are two sprite slots earlier.
All eight now have two-sided frames and handles matching their source art.
The clear panes are open areas in the packed geometry. The installed game
and Viewpoint mesher confirmed all four closed-to-open sprite mappings.

The installed pack adds 12 timber and metal stair variants and 73 roof and
fascia variants. The map places 12 stair sections and 381 corresponding roof
tiles. The models use the game's three-part stair rise, the source's roof
pitch and ridges, and raised skylight frames with clear centers. Three stair
flights and a west-side roof assembly were checked at their compiled map
coordinates. All 85 structural models reached the native Viewpoint mesher.

Compared all 618 previously installed models, including the new doors, with
their original sprites and exported front and rear views. The rock garden
review found tall stones with flat, stretched backs. Updated its 22 variants
with textured rear surfaces and more physical depth.

The full pack passed native model loading, source hashes and registration tests
with 703 bindings. The 115 door, roof, stair, and revised rock sprites match
the local Workshop art and tile properties. In-game appearance remains pending
after Viewpoint reloads the pack. Review previews and logs are in `.runtime/estate-doors`.

- Door install `bef86306711f1f5555dfa2db4b7d82bc3b7c523b`. Rollback `.runtime/custom-door-audit/estate-doors-install-before-20261121-130521`.
- Stair, roof and rock install `d77e1eb4204703e321c187735ae5b6e285df8a61`. Rollback `.runtime/custom-door-audit/estate-structure-install-before-20261121-131525`.

## CSL display cupboards and VAX consoles

The two CSL cupboard variants now place their stock directly on the shelves.
The east-facing case reflects the source's visible side, keeping its turquoise
emblem on the correct panel. An inferred rear service hatch and vent detail
give the previously plain housing depth.

The VAX-A screens are shorter and all four vials meet their widened tray.
The VAX-R consoles have shorter vented monitors and place the rack and printout
on the tabletop. Six meshes changed. Their original bindings and support heights
were checked against the installed pack. All 703 bindings passed Viewpoint's
native loader. The final comparison is `.runtime/estate-cupboards-computers/comparison-final.jpg`.

Installed `90975b03595c1dfd8d56d2d35087eb612cc33674`. Verified rollback
`.runtime/custom-door-audit/estate-cupboards-install-before-20261121-132015`.

## Follow-up on the 703-model audit

The audit of `90975b0` recorded 218 preview matches, 361 visible revision
findings and 124 placement or lighting checks. Its original per-sprite
verdicts and source comparisons are in `.runtime/estate-individual-review`.
The follow-up renderer composites glazing over the opaque mesh behind it.
This showed that some stocked displays had been obscured by the earlier
preview rather than missing their contents.

| Installed pack commit | Variants | Revision | Verified rollback |
| --- | ---: | --- | --- |
| `ef932cc` | 22 | Four sliding doors and two open lattice variants retain the original glazing. Four skylight rims and 12 stair treads were revised. | `.runtime/estate-revisions/before-20261121-133639` |
| `2cae6ae` | 10 | Four medical display cabinets have visible stocked shelves. Six command desk pieces have vented monitor backs and supported rear details. | `.runtime/estate-revisions/before-20261121-133938` |
| `f80ed42` | 10 | Two drawer, two tall locker and six glazed locker variants have corrected pulls, shelves, tint or orientation. | `.runtime/estate-revisions/before-20261121-134125` |
| `e1c1860` | 6 | Two Dancer painting halves retain the orange palette. All four pub service counter orientations share the revised shelf layout. | `.runtime/estate-revisions/before-20261121-134627` |
| `9717414` | 8 | Four kitchen and four bath sink variants use a raised rectangular basin with a visible well and drain. | `.runtime/estate-revisions/before-20261121-134724` |

| `a4bd2c0` | 8 | String-light heads and track lamps have thicker supports, exposed trim and outward-facing lenses. | `.runtime/estate-revisions/before-20261121-135035` |
| `3c5d3bb` | 14 | The smaller rock garden pieces use rounded, grounded pebble geometry. Large boulder revisions remain open. | `.runtime/estate-revisions/before-20261121-135350` |
| `03dcf56` | 16 | Shared bed finishes align across tiles, pool table legs retain their material and pub chair cushions are squarer. | `.runtime/estate-revisions/before-20261121-145409` |
| `d93c443` | 6 | The east-facing steel rack faces the reference direction. Wardrobes have taller cubbies and larger umbrella fittings. | `.runtime/estate-revisions/before-20261121-145611` |
| `19be39a` | 4 | The DDR1 fridge has a clean ribbed top and rear vent. The VM02 vending machine has four shelf tiers and lighter glazing. | `.runtime/estate-revisions/before-20261121-145718` |
| `114b031` | 6 | Storage chests have closed tops and fitted feet. Headsets have solid cups and a coiled cable. | `.runtime/estate-revisions/before-20261121-150053` |
| `c022995` | 4 | The record box fronts carry the original sleeve art. | `.runtime/estate-revisions/before-20261121-150337` |
| `435ebb9` | 6 | Porcelain patterns continue around each vessel, and the bust has a fuller hair shape. | `.runtime/estate-revisions/before-20261121-150601` |
| `07b4864` | 8 | The lab counters have fitted supports, and the white corner counters use continuous marble. | `.runtime/estate-revisions/before-20261121-150905` |
| `26b19ec` | 6 | The VAX units have supported vial racks, clean writing pads and sloped display housings. | `.runtime/estate-revisions/before-20261121-151018` |
| `0c8fc7f` | 16 | Sectional cabinets have attached drawer pulls, narrower backs and continuous striped worktops. | `.runtime/estate-revisions/before-20261121-151211` |
| `4156ce7` | 2 | The turntable lids show the record and tonearm through their tinted tops. | `.runtime/estate-revisions/before-20261121-151414` |
| `4855181` | 3 | Espresso grates sit in an enclosed tray, and the MK2 has wider wheels, rims and supported suspension. | `.runtime/estate-revisions/before-20261121-151550` |
| `d67f4be` | 8 | The keyboard graphics stay on the control deck. Both three-piece desks were assembled with closed joins, thinner trim and supported hardware. | `.runtime/estate-revisions/before-20261121-151810` |
| `f580ef0` | 6 | CSL cabinets have lighter glass and the source's amber warning sticker. DDR2 fridge stock and VM01 empty shelf trays are easier to distinguish. | `.runtime/estate-revisions/before-20261121-152053` |
| `75356d1` | 4 | The jukeboxes have individually colored records, thinner glazing, enclosed backs and glass or wood sides to match each source. | `.runtime/estate-revisions/before-20261121-152227` |
| `29fcefe` | 2 | The equipment rack has deeper steel shelf fascias and plain interior materials. The cabinet retains its front graphics. | `.runtime/estate-revisions/before-20261121-152402` |
| `a68ba9a` | 6 | ASR workbenches have source-specific screens, separate short or glazed tall pegboards and supported tabletop accessories. | `.runtime/estate-revisions/before-20261121-152744` |
| `7dcd05e` | 4 | Assembled vanity mirrors span the join. Striped worktops and original dresser lettering have dedicated finishes. | `.runtime/estate-revisions/before-20261121-152953` |
| `5edd112` | 4 | Medical light tables have raised rims, dark grille slots and cables attached at both ends. Both two-tile layouts were checked assembled. | `.runtime/estate-revisions/before-20261121-153127` |
| `76bb239` | 2 | GLC counter faces use the source stone finish, and the book groups sit inside the display surface. | `.runtime/estate-revisions/before-20261121-153310` |
| `1644292` | 4 | Garden worktable slats and shelves continue across the join. Leg and bracket positions follow the assembled reference. | `.runtime/estate-revisions/before-20261121-153553` |
| `615003b` | 4 | The four P01 urns have continuous glaze bands and dark recessed interiors. | `.runtime/estate-revisions/before-20261121-153643` |
| `42ffca0` | 5 | Pottery groups have continuous glazed rings and open rims. Seed heads have depth and separated stems. | `.runtime/estate-revisions/before-20261121-153916` |
| `c444845` | 9 | Crate pots, tabletop stock and cases sit on supported surfaces. The floriculture pots have differentiated rims and recessed soil. | `.runtime/estate-revisions/before-20261121-154407` |
| `3b33bb5` | 12 | Garden shelf sets have fuller potted stock, clearer sprayers and a watering can with a formed spout and handles. | `.runtime/estate-revisions/before-20261121-154628` |
| `59515fd` | 8 | Trellis pots have fitted lips, and the climbing vines run from the planters to the upper frame. | `.runtime/estate-revisions/before-20261121-154812` |
| `b90c14b` | 15 | Raised beds have deeper slat gaps, filled shrub crowns, and species-specific flower colors and forms. | `.runtime/estate-revisions/before-20261121-155138` |

| `b203201` | 12 | Paired planters have rounded ceramic backs, denser berries and lavender, and thicker dracaena leaves. | `.runtime/estate-revisions/before-20261121-155432` |
| `46aa7a7` | 8 | Wardrobes have clear glazing and clean seams. Recycling frames and workshop cabinets have fitted braces. | `.runtime/estate-revisions/before-20261121-155619` |
| `91def22` | 10 | Both three-bay shelf arrangements have continuous boards and upright posts at joins. | `.runtime/estate-revisions/before-20261121-155739` |
| `7c999b3` | 12 | Lab furniture has casters and fitted frames. Both assembled spa beds retain the source height and foot positions. | `.runtime/estate-revisions/before-20261121-160055` |
| `5238242` | 8 | Revised bathware includes the cup and bottle groups, wooden fixture, cascade and vase. The six-section arrangement was checked assembled. | `.runtime/estate-revisions/before-20261121-160502` |
| `6e51da3` | 10 | Stock has supported bottles and open handles. Folded textiles and microscopes use formed geometry. | `.runtime/estate-revisions/before-20261121-160956` |
| `042b50d` | 8 | Boulders use closed faceted volumes and separate pebble clusters. Pale mineral veins continue around the larger stones. | `.runtime/estate-revisions/before-20261121-161408` |
| `e072917` | 6 | Wooden display cradles now support both scabbards. The wall-mounted fox masks have sculpted faces and molded backs. | `.runtime/estate-revisions/before-20261121-161541` |

| `5ceff5e` | 6 | Open cups have cream rims, the jugs sit on their trays, and beverage dispensers have tinted reservoirs and formed housings. | `.runtime/estate-revisions/before-20261121-161725` |
| `4cc653f` | 6 | The fruit bowls have a lower layer of fruit to support the top cluster. The flower heads, book covers and page stack are separate volumes. | `.runtime/estate-revisions/before-20261121-161936` |
| `ff5a132` | 8 | Florist bowls sit on their plinths, with finer stems, fuller canopies and sunflowers angled to read from the sides. | `.runtime/estate-revisions/before-20261121-162404` |
| `ec3eb29` | 6 | The two decorative planters have wrapped glaze and broader leaves at several depths. Flowering pots and the tabletop bouquet have fuller foliage. | `.runtime/estate-revisions/before-20261121-162558` |
| `bfd4c05` | 4 | The sakura branches cross the two tile boundaries. Both complete arrangements were compared for height, spread and join placement. | `.runtime/estate-revisions/before-20261121-162757` |
| `c041e4c` | 7 | Shelves have supported tools and stock, the lanterns have nine panes, and the sign has a linked strand and shaped hanging ornament. | `.runtime/estate-revisions/before-20261121-162819` |
| `66cabe4` | 8 | Toiletries sit on their individual tray positions. Shower pan and chrome hardware follow the source silhouettes. Towels drape from the wall shelves. | `.runtime/estate-revisions/before-20261121-163215` |
| `d3e6daf` | 10 | Baskets have standing wicker staves, gift displays have ribbon loops and continuous luggage straps, and the two assembled drafting desks have single foot rails. | `.runtime/estate-revisions/before-20261121-163523` |
| `3c9fd78` | Assets | Removed six unused texture pages and cropped 14 others. Geometry and sampled texture pixels were preserved. | `.runtime/estate-revisions/before-20261121-163833` |

All 361 visual findings have revised models installed. The five related
models that also had placement or lighting flags retain those flags for
the in-game check. The revised stair flights preserve their native rise.

The installed raised-bed comparisons are in
`.runtime/estate-revisions/raisebeds-after`. The earlier rejected draft is
in `.runtime/estate-revisions/planters-after`.
