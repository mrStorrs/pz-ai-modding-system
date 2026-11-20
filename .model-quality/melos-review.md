# cjsMelosTilesForMiles3DModels source quality review

2026-11-20. **8/50 families and 202/479 variants reviewed.**

42 families and 277 variants remain. In-game checks remain pending.

Current native budget: 68,476 triangles, maximum 508, 6 atlas pages, 52,920,320 RGBA
bytes with four mip levels (50.47 MiB).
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
