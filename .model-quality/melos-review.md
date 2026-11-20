# cjsMelosTilesForMiles3DModels source quality review

2026-11-20. **4/50 families and 126/479 variants reviewed.**

46 families and 353 variants remain. In-game checks remain pending.

Current native budget: 50,468 triangles, maximum 508, 6 atlas pages, 38,993,920 RGBA
bytes with four mip levels (37.19 MiB).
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
