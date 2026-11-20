# cjsEstate393DModels source quality review

2026-11-20. **11/188 families and 40/610 variants reviewed.**

177 families and 570 variants remain. In-game checks remain pending.

Current native budget: 31,622 triangles, maximum 1,308, 9 atlas pages, 50,483,200 RGBA
bytes with four mip levels (48.14 MiB).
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
