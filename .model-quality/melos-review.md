# cjsMelosTilesForMiles3DModels source quality review

2026-11-20. **50/50 families and 479/479 variants reviewed.**

All source and native-loader checks passed. In-game checks remain pending.

Current native budget: 216,468 triangles, maximum 1,492, 9 atlas pages, 100,270,080 RGBA
bytes with four mip levels (95.62 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


## Storefront signs, posters and weathered wall prints

Reviewed four families and 126 variants, including all 114 shop signs.
The warning placards and posters have thin backing, the larger shop
panels have deeper cases, and the separate raised lettering preserves
the actual openings between characters. The weathered wall prints
preserve their original torn edges and interior gaps.

All nine native scopes passed 126 closed and supported scenes. Source
guards rejected 756 mutations, and 219 material fields reproduced in
reverse build order. Packed geometry matched the reviewed exports with
127,015 matching texel samples and 65 exact-boundary cases. The 353
other bindings match the preceding package.

The native pack passed all 479 bindings at 50,468
triangles, with a 508 triangle maximum and 6
shared atlas pages. The four-mip unpadded budget is 37.19 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `melos-printed-signs-geometry-delta.json`.
Rollback `.runtime/model-quality/melos-printed-signs-before-20261120-044805` holds 503 verified mod files
and 7 verified configurations.

Approved printed-signs integration: `126055b6e8d024e1dfd395dfffc718a4ac4f02dd`.


## Curtain rods, folded fabric and open panels

Reviewed four families and 76 variants. Each panel follows its source
hem and hanging width, with finite cloth folds, a fitted rod, and two
wall mounts. The open variants hang as two separate panels. The white,
gray, blue, red and stained fabric variants use their original colors.

All six native scopes passed 76 supported scenes and 316 closed
components. Source guards rejected 456 changes. Packed geometry and
56,304 sampled target texels match the reviewed exports. All 403
remaining bindings match the preceding package.

The native pack passed all 479 bindings at 68,476
triangles, with a 508 triangle maximum and 6
shared atlas pages. The four-mip unpadded budget is 50.47 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `melos-hung-curtains-geometry-delta.json`.
Rollback `.runtime/model-quality/melos-hung-curtains-before-20261120-045106` holds 504 verified mod files
and 7 verified configurations.

Approved hung-curtains integration: `b05cad753117e84104880982766df7b676d389a6`.


## Windows and wall fixtures

Reviewed 13 families and 28 variants. The rustic windows have separate
recessed panes and a finite weathered sash. Wall lamps have open shades,
supported bulbs and fitted mounting plates. The vent models preserve
their recessed intake and raised louvers. The two birdhouses have
round recessed entrances, gabled roofs and perches. The utility cases,
mirrors and sunburst fixtures retain their fitted fronts and backings.

All 28 native scenes passed support and closure across 214 components.
Source guards rejected 168 mutations. Packed geometry and 31,335
target texel samples match the reviewed exports, with nine exact
boundary cases. All 451 other bindings match their preceding package.

The native pack passed all 479 bindings at 78,404
triangles, with a 1,284 triangle maximum and 6
shared atlas pages. The four-mip unpadded budget is 53.12 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `melos-wall-fixtures-geometry-delta.json`.
Rollback `.runtime/model-quality/melos-wall-fixtures-before-20261120-050307` holds 504 verified mod files
and 7 verified configurations.

Approved wall-fixtures integration: `4880e8796bdbc95876c01ae4827fd42e7fc2cc32`.


## Climbing and fallen ivy

Reviewed all 128 ivy variants. The climbing models have finite
wall-seated relief, with the original leaf and branch colors. Window
and doorway openings stay clear. The sixteen fallen variants use a
finite ground-seated underside and raised leaf relief.

All 128 native scenes passed. The source guard rejected 768 mutations
and reproduced all 256 material fields in reverse order. Packing
matched 223,140 target texel samples and 41,244 stable UV-boundary
samples. All 351 other bindings match the preceding package.

The native pack passed all 479 bindings at 166,020
triangles, with a 1,308 triangle maximum and 9
shared atlas pages. The four-mip unpadded budget is 85.00 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `melos-climbing-ivy-geometry-delta.json`.
Rollback `.runtime/model-quality/melos-climbing-ivy-before-20261120-050447` holds 504 verified mod files
and 7 verified configurations.

Approved climbing-ivy integration: `f130e604b7c411d48c3d4e1fa787a4e7906e210b`.


## Remaining furniture, plants and garden props

Reviewed the final 28 families and 121 variants. The custom range has
separate burners, controls and oven door. The red dresser, padded
Bordeaux couch and both record cabinets join across their source
cells. The cabinet shelves hold separate record sleeves and actual
stereo components. The chairs, counters, shelf planks and timber
beams follow their source forms and finishes.

The garden set includes 27 potted plants with seated soil and supported
leaves, flowers or fronds, plus wall planters, nursery trays, the
overgrown ladder, both garden forks and tipped pottery. The fallen
fence, chair, portrait and refuse bins have finite geometry and
separate grounded parts or supports.

All 121 variants passed the independent native comparison across
108 scenes and 3,205 supported components. Source guards rejected
726 mutations. The packed geometry matched 170,283 target samples
and nine stable UV boundary samples. All 358 other bindings match
the preceding package.

The native pack passed all 479 bindings at 216,468
triangles, with a 1,492 triangle maximum and 9
shared atlas pages. The four-mip unpadded budget is 95.62 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `melos-final-furniture-geometry-delta.json`.
Rollback `.runtime/model-quality/melos-final-furniture-before-20261120-051956` holds 510 verified mod files
and 7 verified configurations.

Approved final-furniture integration: `17478fd5810a116471ccdd71d5eaa8321b42ada9`.

## Live installation

Installed checked commit `17478fd5810a116471ccdd71d5eaa8321b42ada9` with Project Zomboid closed.
The existing live symlink resolves to the standalone Melos model mod.
All 479 bindings match the reviewed worktree. Rollback
`.runtime/model-quality/melos-live-before-20261120-052608` contains 503 verified mod files and
7 verified configurations. The native
load passed with 216,468 triangles and a 1,492-triangle largest mesh.
In-game placement and representative frame-time checks remain pending.
