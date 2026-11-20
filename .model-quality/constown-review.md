# cjsConstown3DModels source quality review

2026-11-20. **91/91 families and 231/231 variants reviewed.**

All source and native-loader checks passed. In-game checks remain pending.

Current native budget: 99,250 triangles, maximum 1,488, 5 atlas pages, 55,705,600 RGBA
bytes with four mip levels (53.12 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


## Locker bays, storage furniture and joined shelving

The 32 variants use fitted sloped lockers, recessed open bays, a white display
cabinet with finite panes, a rolling toolbox with separate drawers and casters,
and a bevelled vault with a finite four-spoke handle. The four VHS shelf facings
join across their two source cells. The shelves have real openings and continuous
boards. All 28 assemblies pass support and closure across 620 components. Fixed-camera overlap is .918–.950 for toolboxes,
.947–.967 for sloped lockers, .966–.976 for display lockers, .953–.968
for the vault and .974–.978 for VHS shelving.

The 231-variant scope covers all 200 missing variants in the audited active map
and their 31 rotation and grid partners. The source library also defines 92
variants outside the active map census. The per-sprite source list is in
`.runtime/model-quality/constown-reference/source-scope.json`.

The native pack retains the exact model manifest and original properties.
Of the packed atlas samples, 33,737 target and 15,319 outside-target pixels match
directly. Twelve UV rounding boundaries match after normalization. The source
guard rejected 200 mutations and all 51 material fields reproduced in reverse
build order.

The native pack passed all 231 bindings at 26,572
triangles, with a 1,028 triangle maximum and 3
shared atlas pages. The four-mip unpadded budget is 17.27 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `constown-container-furniture-geometry-delta.json`.
Rollback `.runtime/model-quality/constown-container-furniture-before-20261120-015512` holds 249 verified mod files
and 7 verified configurations.

Approved container-furniture integration: `e306ceffe6f9f024eb974533e26251ecee6e955d`.


## Seating, tables and clothing racks

The 24 variants cover a continuous upholstered couch in four two-cell facings,
two connected bed facings, shaped hay seating, round and square pedestal tables,
two open-spoke wheelchairs, and open clothing racks with paired casters or
separate bin interiors. All 16 scenes passed support and closure across 419
components. The selective wheel and upholstery changes keep the wheelchairs at
1,488 triangles each and the couch below 800 triangles per tile.

Fixed-camera overlap is .758–.865 for the couch, .907–.911 for the bed,
.945–.952 for hay seating, .809 and .838 for the pedestal tables, and
.675–.721 for the bin racks. The wheelchairs retain the open spokes and
separate footrests. Fine gaps and sprite shadows contribute to their .519–.573
mask overlap and the clothing rails' .343–.353 overlap. The rails assemble
across their source cell boundaries with aligned seams and grounded feet.

The atlas verification matches 41,628 revised and 23,572 outside-target samples.
The exact source check rejected all 230 mutations and reproduced 50 material
fields in reverse build order.

The native pack passed all 231 bindings at 37,448
triangles, with a 1,488 triangle maximum and 3
shared atlas pages. The four-mip unpadded budget is 22.58 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `constown-seating-and-racks-geometry-delta.json`.
Rollback `.runtime/model-quality/constown-seating-and-racks-before-20261120-021244` holds 250 verified mod files
and 7 verified configurations.

Approved seating-and-racks integration: `01b52512792c3433f28ea7c121ea0f878ee5de10`.


## Household furniture and tabletop equipment

The 35 variants include open shelf bays and drawer cubbies, chest lids and
latches, a recessed ice cabinet, a toilet with a hollow bowl and wall feed,
and the source-specific profiles of the microscope, camcorder, record player
and espresso machine. The tabletop variants use their measured height and
offset. The espresso machine has two anchored grates and open dispensing
space. The curved microscope arm surrounds the annular stage. The record
player has separate controls, a tonearm and a finite tinted dust cover.
All 35 scenes passed closure and support across 966 components.

The fixed-camera fit retains the source furniture's open and closed areas.
Small details, transparency, and cast shadows remain visible differences in
the camcorder, record player and microscope previews. The espresso housings
retain the direction of the original controls and attached parts.

The atlas audit matched 76,787 revised and 34,744 outside-target samples.
One target sample matched after normalizing a UV rounding boundary. The exact
source check rejected all 300 mutations and reproduced 92 material fields
across build orders. The final native check ran using the unmodified source
properties after filtering builder-only metadata from the geometry callbacks.

Replacing the eight drawer models retired their old vanilla geometry provider.
The original Constown texture and tile-definition fingerprints, placement
properties and every model binding still match the baseline.

The native pack passed all 231 bindings at 60,340
triangles, with a 1,488 triangle maximum and 3
shared atlas pages. The four-mip unpadded budget is 26.56 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `constown-household-furniture-geometry-delta.json`.
Rollback `.runtime/model-quality/constown-household-furniture-before-20261120-021625` holds 250 verified mod files
and 7 verified configurations.

Approved household-furniture integration: `f9b7aa080ea4748cb4ac735c02b973825d7c6c2a`.


## Fixtures, shop carts and musical displays

The 29 variants include open wire shopping baskets with fitted handles, grounded
casters, two joined portable barriers, floor lamps with open fabric shades,
mounted guitar profiles, a vented amplifier, and the strip stands and industry
fixture. The amp grille now joins the supported bezel. The carts retain their
tapered mesh and use the low push handles shown in the source art. The two
barrier assemblies use fitted rail and picket spacing across their tile pairs.
All 27 scenes passed closure and support across 743 components.

The revised lamps and carts stay within the 1,500-triangle model budget. The
fine outlines of the wire carts and barriers contribute to lower fixed-camera
mask overlap. Their front, rear and side previews show the openings and
supporting undercarriages.

The exact source audit rejected 240 mutations and reproduced all 105 material
fields in reverse build order. The atlas audit matched 79,451 target and
52,478 outside-target samples directly, with 15 identical results after
normalizing UV rounding boundaries.

The native pack passed all 231 bindings at 78,968
triangles, with a 1,488 triangle maximum and 4
shared atlas pages. The four-mip unpadded budget is 37.19 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `constown-store-baskets-and-fixtures-geometry-delta.json`.
Rollback `.runtime/model-quality/constown-store-baskets-and-fixtures-before-20261120-022144` holds 250 verified mod files
and 7 verified configurations.

Approved store-baskets-and-fixtures integration: `58853d6e9a14414ffff2f1a82d6d0d3ad5b925e4`.


## Exterior fixtures, canopies and directional signs

The 17 variants include the folded black and grey canopies, the three striped
awning colors, a grounded roof antenna, and the joined Summer Tree and Constown
signs. The canopies have genuine panel thickness, hems, and wall supports.
The grey cloth finish excludes the bracket colors from the fabric samples.
The directional signs preserve the original printed panels over their joined
cell boundaries and use physically supported posts.

All 13 scenes passed support and closure across 125 components. The canopies
reach .817–.918 fixed-camera overlap, and the signs reach .946 and .968.
The antenna's thin spokes and source shadows yield .361 mask overlap. Its
views show a finite mast, support feet, crossed booms and individual directors.

The exact source check rejected 126 mutations and reproduced 57 material fields
in reverse build order. The packed atlas matched 11,386 target and 78,130
outside-target samples, with four exact results after boundary normalization.

The native pack passed all 231 bindings at 81,928
triangles, with a 1,488 triangle maximum and 4
shared atlas pages. The four-mip unpadded budget is 37.19 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `constown-exterior-and-canopies-geometry-delta.json`.
Rollback `.runtime/model-quality/constown-exterior-and-canopies-before-20261120-022618` holds 252 verified mod files
and 7 verified configurations.

Approved exterior-and-canopies integration: `4aa164cfc9210b05c1d628a82e22338e94c42e23`.


## Storefront signs and motel lightboxes

The 19 variants retain exact source prints and fitted mounts, poles or
lightbox feet. The joined Starshine VHS and Red Thread signs follow their
source grid positions. The L lightbox now rests on two connected standoffs.
The M and T boxes have finite contact with their source wall plane. The Open
sign preserves the original attachment metadata and uses the wall orientation
shown in the art.

The 14 scenes pass closure and support across 28 components. Fixed-camera
overlap ranges from .858 to .991. The source guard rejected 132 mutations, and
63 material fields reproduced in reverse order. The packed atlas samples
match across 4,703 target and 81,852 outside-target checks. One additional
sample matches after normalizing UV rounding boundaries.

The two Carhartt sections retain their letter cutouts at 172 and 224 triangles,
with .935 source-mask overlap for the joined sign.

The native pack passed all 231 bindings at 83,420
triangles, with a 1,488 triangle maximum and 5
shared atlas pages. The four-mip unpadded budget is 42.50 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `constown-storefront-signs-geometry-delta.json`.
Rollback `.runtime/model-quality/constown-storefront-signs-before-20261120-022930` holds 252 verified mod files
and 7 verified configurations.

Approved storefront-signs integration: `4be8cd4fb0e264feb132b1ab995eef815ec0462a`.


## Framed artwork, wall displays and multisection shop signs

The final 75 variants retain the original prints, physical frame thickness,
wall contacts and fitted ornaments. The long Hardware, Post Office and
flaming storefront signs join across all their source cells. The Old Tire
display uses a supported treaded ring, wheel hardware and raised source-mask
lettering. It retains a 1,332-triangle maximum across its four panels.
All 55 scenes passed closure and support across 196 components.

Fixed-camera overlap for the joined shop signs ranges from .868 to .982.
The framed paintings and other wall displays retain the depicted text, colors
and silhouettes. The figures and narrow tabletop ornaments have source-fitted
volumes with less precise silhouettes where the original view conceals depth.

All 562 exact source mutation checks passed, with 256 material fields
reproduced across build orders. The atlas verifier matched 50,030 target
and 82,571 outside-target samples. Five additional samples matched after
normalizing rounding at UV boundaries. All 231 original bindings and
placement properties are preserved.

The native pack passed all 231 bindings at 99,250
triangles, with a 1,488 triangle maximum and 5
shared atlas pages. The four-mip unpadded budget is 53.12 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `constown-wall-displays-geometry-delta.json`.
Rollback `.runtime/model-quality/constown-wall-displays-before-20261120-023323` holds 254 verified mod files
and 7 verified configurations.

Approved wall-displays integration: `bb5ff2355303895bc843cba1be6b9229047bcdfc`.

## Live installation

Installed checked commit `bb5ff2355303895bc843cba1be6b9229047bcdfc` with Project Zomboid closed.
The live symlink resolves to the separate model project and its 231 bindings
match the reviewed worktree. Rollback `.runtime/model-quality/constown-live-before-20261120-023501` contains
249 verified mod files and seven verified configurations.
The native audit passed at 99,250 triangles, with a 1,488-triangle largest
mesh, five shared pages and 53.12 MiB unpadded RGBA at four mip levels.
In-game placement and representative frame-time checks remain pending.
