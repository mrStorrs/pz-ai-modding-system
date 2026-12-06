# Offline Viewpoint model tooling

Run from the Zomboid workspace. These tools never mutate maps, saves or live
mod lists. New projects stay unlinked. Build 42.22.2 and Viewpoint 0.1.7-rc4
were used for the current API and file-format checks.

```bash
python3 .tools/pz-model-audit.py
python3 .tools/pz-model-packs/export_geometry.py
python3 .tools/pz-model-packs/geometry_census.py
python3 .tools/pz-model-packs/build_native.py --owner 'Estate 39'
python3 .tools/pz-model-packs/match_source_shapes.py
python3 .tools/pz-model-packs/build_native.py --owner 'Estate 39' --update-unlinked
python3 .tools/pz-model-packs/contact_sheet.py 'Estate 39'
python3 .tools/pz-model-packs/preview_pack.py --root mods/cjsEstate393DModels --output .runtime/model-map-audit/estate-preview.png
```

`owners.json` contains the current source-owner queue. The initial native-only
build produces coverage.json files that the optional shape matcher consumes.
Inspect source contact sheets before adding source-specific profiles. Exact or
near-exact silhouette matches are geometry starting points; they do not certify
rear surfaces or object details. Do not fill alpha boxes indiscriminately:
open furniture needs real legs, shelves and openings. WIP packs explicitly list
unresolved variants and must not be described as complete.

`ModelPackAudit.java` loads every OBJ/MTL/PNG through the actual installed
Viewpoint loader, validates normals, UVs, bounds and per-model budgets. This is
a headless static check, without starting the game. Inspect actual OBJ previews
as well; the loader cannot determine whether a mesh resembles its source.
Native source geometry may be a coarse occlusion box rather than a finished
model. All conversion and catalogue scans run offline; registration Lua runs
once at game start.

The current Viewpoint GPU art cache uses the canonical texture path, allowing
models on one atlas page to share its GPU allocation. Keep shared MTL texture
paths identical. Native-loader inspection establishes sharing behavior, not
measured frame-time performance in a populated game world.

Builds are staged under ignored `.runtime/model-map-audit/builds/`. Catalogue,
source hashes, Lua and the native mesh loader must pass before replacing the
unlinked project payload. Failed conversions leave the previous payload in
place. Previews and in-game visual checks remain separate gates.
