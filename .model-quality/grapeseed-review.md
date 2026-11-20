# Grapeseed source quality review

**12 of 82 families and 36 of 267 variants reviewed.**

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
