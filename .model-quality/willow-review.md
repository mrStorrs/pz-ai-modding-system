# cjsWillowbrookBastion3DModels source quality review

2026-11-20. **147/147 families and 986/986 variants reviewed.**

All source and native-loader checks passed. In-game checks remain pending.

Current native budget: 683,585 triangles, maximum 4,962, 18 atlas pages, 178,257,920 RGBA
bytes with four mip levels (170.00 MiB).
These are static asset checks; in-game checks remain pending.
All 317 offline regressions.


## Willowbrook wall artwork and inserts

Rebuilt 58 families and 289 placements as finite, wall-mounted pieces with
closed edges and backs. The wall face uses the corresponding source poster,
sign, banner, or architectural insert, with edge thickness and backing color
inferred per material. All variants passed the directed-edge, contact-plane,
and local UV checks. The front comparison for every variant produced
99.92% median opaque silhouette overlap and
90.95% minimum. Sparse, diagonal calligraphy produced the
lowest results. The median absolute RGB channel error was
7.28 out of 255 on shared opaque pixels.

All 289 isolated meshes matched their packed positions, normals, and sampled
material. The asset compiler reduced six existing planter variants by four
triangles each in a strip at their grid seam. Four-angle renders differed by
at most 14 pixels per variant per angle. The other 691 untouched geometry and
material samples matched. All 986 original sprite properties, native geometry
references, and binding entries are preserved. The 289 wall guards rejected
1,156 deliberate source changes.

The native pack passed all 986 bindings at 237,901
triangles, with a 2,808 triangle maximum and 11
shared atlas pages. The four-mip unpadded budget is 63.75 MiB.
All 317 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `willow-wall-prints-geometry-delta.json`.
Rollback `.runtime/model-quality/willow-wall-prints-before-20261120-072237` holds 1,020 verified mod files
and 7 verified configurations.

Approved wall-prints integration: `143a71b43646cc6d271079e425f14f2cb2a1cf40`.


## Willowbrook casework

Reviewed 19 families and all 88 variants. Rebuilt the vanities with basin,
rails and mirror, the open and closed cabinetry with physical shelves and
panels, and the fridge with separate doors and hardware. Drawers, counter
surfaces, shelving and trim use closed geometry. The visible faces use
matching source grain, paint and cabinet artwork. Hidden finish is inferred.
The yellow wardrobe uses its observed east-facing artwork for the model's
second cell without altering the source tile's recorded facing.

All 74 individual and assembled checks passed for finite wall or floor
support, directed-edge closure and local UVs. All 88 meshes matched the
native comparison exports. Outside the scope, geometry matched all 898
variants, with 236,820 matching texels and 25 values verified after rounding
stable atlas boundaries. All source records and binding entries are unchanged.

The native pack passed all 986 bindings at 267,453
triangles, with a 2,808 triangle maximum and 13
shared atlas pages. The four-mip unpadded budget is 98.28 MiB.
All 317 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `willow-cabinet-geometry-delta.json`.
Rollback `.runtime/model-quality/willow-cabinet-before-20261120-073043` holds 1,021 verified mod files
and 7 verified configurations.

Approved cabinet integration: `23491a804516d5d6225097ef6e5fb4f85505a735`.


## Willowbrook seating, tables, beds, and display pieces

Reviewed 41 families and all 139 variants. The domestic furniture uses rounded
or spindle-backed seating as appropriate, upholstered cushions, physical bed
frames and headboards, rail-supported tabletop surfaces, real cabinet openings,
books and fittings where the sprite shows them. Visible surfaces retain the
source colors and patterns. The source supplied two duplicate facing fields
on the parquet table. Both model cells use the observed east-facing artwork
and retain the original binding and tile properties.

The 21 families of display figures and fragments use original painted figures
and original sculptural inserts with compatible dimensions and poses. Their
clothing, accessories, and sculptural details are distinct.

All 106 single-tile and assembled geometry checks passed for closed faces,
support, and local UV coordinates. The rebuilt 139 meshes matched packed
positions and normals and all 394,116 sampled texture points. Geometry and
texture comparisons matched for the other 847 variants, including 23 shared
atlas texel-boundary values verified after stable rounding.

The native pack passed all 986 bindings at 383,749
triangles, with a 2,808 triangle maximum and 14
shared atlas pages. The four-mip unpadded budget is 108.91 MiB.
All 317 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `willow-interiors-geometry-delta.json`.
Rollback `.runtime/model-quality/willow-interiors-before-20261120-074313` holds 1,025 verified mod files
and 7 verified configurations.

Approved interiors integration: `ccdf4c1c70a2e6465cb13ae3efca5bcda71fdc38`.


## Willowbrook electronics, garden, and utility objects

Reviewed the last 29 families and all 470 placements. Rebuilt 321 meshes
for the electronics, work fixtures, shelving, planters, garden equipment,
plants, canopies and other props. Both sides of the portable CRT use a
physical housing, carry handle, bezel, screen, speaker slots and knobs.
Their native preview reached 83.9% opaque silhouette overlap in each
source facing, with about 1.2 average RGB error per shared channel.
Open wire shelving, exposed soil, tray cavities, slots and physical wall
mounts remain visible in side and rear previews. The thin plants, bicycles
and tiny fittings retain approximations of depth, attachment and silhouette.

130 additional placements use independently authored Community Tile Pack
geometry verified against their pixel-identical Willowbrook source art,
including the 64 junk stacks. That reuse occurs when building assets. The
installed pack uses Willowbrook's own bindings and includes those meshes and
materials. Nineteen existing bar stools, forklift sections and beehives passed
a reference comparison and retained their independently validated source geometry.

All 321 locally rebuilt parts passed closed-face and local UV checks.
The six pairs of bicycle model sections join into supported whole assemblies.
The guards rejected 1,414 deliberately changed crop or property inputs.
All 986 original binding entries and audited sprite properties were retained.

All 451 rebuilt or reused meshes matched the isolated OBJ positions and normals.
They matched 1,217,319 texture samples, with 6,633 atlas texel-boundary samples
verified after stable rounding. The 535 untouched meshes also matched, including
the 19 retained placements, with 275,573 matching texture samples and 28 verified
at shared texel boundaries.

The native pack passed all 986 bindings at 683,585
triangles, with a 4,962 triangle maximum and 18
shared atlas pages. The four-mip unpadded budget is 170.00 MiB.
All 317 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `willow-final-assets-geometry-delta.json`.
Rollback `.runtime/model-quality/willow-final-assets-before-20261120-075602` holds 1,027 verified mod files
and 7 verified configurations.

Approved final-assets integration: `4611dfb4a62473e57315b5eeed90200b17abb1de`.

## Verified live installation

Installed commit 4611dfb4a62473e57315b5eeed90200b17abb1de with Project Zomboid closed. The live Willowbrook
symlink resolves to the reviewed project, and all 1,023 model,
material, atlas, and manifest files match the reviewed worktree by SHA-256.
Rollback [willow-live-before-20261120-080847](/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/willow-live-before-20261120-080847) contains 1,020
verified files and 7 configuration snapshots.
The persisted mod selections match their pre-install hashes. The fresh in-world
placement and frame-time results are still pending.

All 14 model packs are at their reviewed live commits. The ledger contains
1,849 completed families and 7,091 in-scope variants.

## Tabletop placement correction

The catalogue-wide surface-offset audit found four desktop computer placements
and one striped table lamp entirely below their supports. The export now
compensates for the offsets recorded by the native tile loader. All ten
floor and tabletop cases passed through stock Zomboid stacking and Viewpoint
mesh placement. All 986 bindings and 317 offline tests passed. Asset commit
21e4eda28f6dff43a17b59cf2cf8d825d809e9f7 was verified in the isolated worktree. See the
[native placement audit](/home/cjstorrs/projects/game-mods/zomboid/.runtime/begonia-tv-diagnosis/willow-placement-after.log).

The placement correction was installed while Project Zomboid was running at the user's request. All updated files match the reviewed commit. In-game visibility still requires confirmation because Viewpoint may retain cached meshes. The [verified live rollback](/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/willow-live-before-20261120-151237) contains 1,035 mod files and 7 configuration snapshots.
