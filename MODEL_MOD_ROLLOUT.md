# Viewpoint Model Pack Rollout

## Scope and workflow

User requested model packs for custom placeable furniture in all other enabled
maps after approving the Grapeseed pilot. This is model-asset work, not new map
installation: do not modify map cells, terrain, save binaries, or source mods.
Use separate `CJS <Source Name> 3D Models` projects. When several maps use one
shared tile pack, model its sprites once under the actual source owner to avoid
competing bindings. Preserve selected existing Viewpoint packs and original
Grapeseed models. Do not push unless requested.

## Grapeseed completed

- `cjsGrapeseed3DModels` 1.1.0 installed at commit `c40ded3`; live symlink verified.
- 260 models / 267 sprite bindings / 83 families / 44,752 total triangles;
  maximum new mesh 1,260. Source coverage and native loader checks pass.
- Installed while the game was closed. User has since restarted it. New packs
  can be built in unlinked project directories; defer their live installation
  until game exit or an explicit user-authorized asset update while running.
- Fresh verified preinstall rollback:
  `.runtime/grapeseed-model-expansion/preinstall-20261115-072136/`.
  No save backup per user preference; no saves or load lists edited by install.
  External cleanup removed some old saves after the snapshot; do not restore
  them. Viewpoint settings differ only in serialization/comments, not values.
- Expanded models still need in-game visual checks; initial three were reported
  working by CJ. Spawn reference: `cjsGrapeseed3DModels/SPAWN.md`.

## Discovery checkpoint

`.tools/pz-model-audit.py` reads the enabled default loadout, selected active
version/common roots, binary registered tile definitions, compiled lotheader
sprite dictionaries, and selected Viewpoint pack bindings/groups. Results live
under ignored `.runtime/model-map-audit/audit.json`. Header references are
candidate coverage, not proof of an actual placement; some dictionaries can
contain unused sprites. Before building a source pack, exclude supported vanilla
names and verify actual artwork, geometry and source ownership.

Initial audit found 25 map-bearing mods. Maps with no unmatched custom moveable
references need no additional pack. A source tiledef contains Windows-1252
property text in Melos; the audited reader handles UTF-8 and that narrow legacy
encoding instead of dropping the file.

Native geometry finding: installed Viewpoint 0.1.7-rc4 `TileMeshes.lookup` and
assignment lookup still hardcode the `game` namespace. Mod-provided
`tileGeometry.txt` / depth assignments are reusable source data, but their
existence alone does not prove Viewpoint coverage. Prototype an offline export
using the actual game parser and Viewpoint MeshBuilder to preserve authored
shapes and mirrored UVs. Author only missing shapes; avoid replacing thousands
of source models with generic guesses. Java export prototype is at
`.runtime/model-map-audit/ModelGeometryExport.java`; native geometry exports and
index are under `.runtime/model-map-audit/geometry/`.

## Source-owner queue

Counts below are unmatched custom moveable names referenced by enabled map
headers before native geometry/assignment evaluation, not final modeling totals.

| Source owner | Candidate variants | Maps using these sprites | State |
|---|---:|---|---|
| RavenCreekB42 | 1 | RavenCreekB42 | 4 models; native tests + visual preview pass; unlinked; commit bbc6b3a |
| Erikas_Tiles | 11 | BlackpineCounty | Audit native shapes/artwork next |
| PertsPartyTiles | 15 | BlackpineCounty | 22 models; native checks pass; decorative figures need authored volume; unlinked |
| melos_tiles_for_miles_pack | 142 | BlackpineCounty | Audit native shapes/artwork next |
| Cathaya Valley 2.0 B42 version | 156 | Cathaya Valley 2.0 B42 version | Audit native shapes/artwork next |
| Constown42 | 200 | Constown42 | Audit native shapes/artwork next |
| UnofficialMappersCommunityTilePack | 224 | BlackpineCounty, Cathaya Valley 2.0 B42 version | Audit native shapes/artwork next |
| Estate 39 | 413 | Estate 39 | 610 models +26 native floor variants; no unresolved; visual QA ongoing; unlinked |
| Willowbrook Bastion! | 529 | Willowbrook Bastion! | Audit native shapes/artwork next |
| LiuDing_Tiles | 540 | Begonia_Town | Audit native shapes/artwork next |
| Roccos_Tiles | 750 | Begonia_Town, dawn_town | Audit native shapes/artwork next |
| HavenFall | 767 | HavenFall | Audit native shapes/artwork next |
| RaccoonCityB42 | 1441 | RaccoonCityB42 | Audit native shapes/artwork next |

## Next actions

1. Finish native geometry/alias coverage census and validate exported coordinates,
   normals and texture mapping against a representative native source model.
2. Complete Raven Creek's four custom Ominous sign variants first (the other
   registered road-sign names are vanilla overrides), then process each source
   owner in the queue, retaining an explicit modeled/covered/unresolved ledger.
3. Keep authored geometry when available. Inspect contact sheets before building
   missing furniture; verify grid sections, rotations, references, all native
   loaders, previews, bounds, budgets, source drift and spawn commands.
4. Create local commits, install completed packs with verified mod/config rollback
   and precise dependency/load-list updates, and report remaining visual checks.

## Native export checkpoint

Other source packs are unlinked prototypes. Initial native-loader checks passed
for Rocco (781 models), HavenFall (539), LiuDing (138), Raccoon (64), Melos
(417), Erika (4) and Community (83). Their unresolved sprites remain recorded
in each coverage.json. No completion or live enablement is implied. Constown,
Cathaya and Willowbrook still need authored geometry. Exact full-canvas alpha
silhouette matches can recover shared native shapes only when the resulting
shape is unambiguous; inspect actual output before installation.

Estate live robin.tiles/robin.pack differ from the Workshop payload, while its
floor pack matches. The current project is the live source (clean commit
d579a84); models intentionally target it. Do not refresh map payloads as part
of this asset-only task. Raven Creek and Perts source packs/tiledefs match their
local Workshop files byte-for-byte.

## Completed project checkpoints

- Raven Creek: `bbc6b3a`, 4 custom signs, 40 triangles; unlinked.
- Estate 39: `86ab7b6`, 610 models plus 26 native floors; 13,620 triangles;
  catalogue/source/Lua/native checks pass; unlinked; in-game placement pending.
- Erika: `86e4923`, 76 models plus 1 native floor; 3,408 triangles;
  catalogue/source/Lua/native checks pass; unlinked; in-game placement pending.
  Live Erika tiledefs/pack differ from Workshop; clean live/project sources are
  intentionally retained and hash-pinned. Do not refresh the map dependencies.

The broader prototypes now include generated furniture approximations; these
need review against source art and actual OBJ previews. Native geometry is
preferred where available. No generic prototype is installed or claimed as
finished. Shared atlas GPU allocations are deduplicated by canonical texture
path in the current Viewpoint PackArt cache (verified bytecode); frame-time
performance still requires representative in-game measurement.

## Current validation checkpoint

Every generated OBJ in Estate 39 (610) and Erika (76) was rendered from front
and rear; neither catalogue has an empty-view flag. The source strings/IDs and
original art are retained; representative and lowest-coverage views were
inspected. Full in-game assembly and placement remain pending.

Rocco now accounts for all 1,007 requested variants, 64,808 triangles, at most
488 triangles per mesh. Its source tiledef and pack exactly match Workshop
3666137359. Atlas packing reduced the unpadded four-mip RGBA footprint from
168,509,440 to 103,403,520 bytes; this is an asset budget, not measured GPU
residency or frame-time performance. Full render pass is being rerun after
repairing one-sided display planes. Perts now has solid Halloween display
figures; all 22 models pass native checks and front/rear empty-view probes.
