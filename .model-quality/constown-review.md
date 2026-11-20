# cjsConstown3DModels source quality review

2026-11-20. **7/91 families and 32/231 variants reviewed.**

84 families and 199 variants are not yet completed. In-game checks remain pending.

Current native budget: 26,572 triangles, maximum 1,028, 3 atlas pages, 18,104,320 RGBA
bytes with four mip levels (17.27 MiB).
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
