# Grapeseed source quality review

**6 of 82 families and 24 of 267 variants reviewed.**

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
