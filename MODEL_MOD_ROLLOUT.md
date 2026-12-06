# Viewpoint Model Pack Rollout

## Current status — 2026-11-15

Created 13 separate CJS model packs for custom furniture and decorations used by
the enabled maps. All are committed locally, pass static validation and are now **installed**.
Thirteen exact direct-child project links and additions to default, b42-4 and
the current save mod list were verified with the game closed. Viewpoint consent
records remain unchanged. Empty
private repositories have been configured; no commits or assets were pushed.

These packs supply meshes, textures and sprite bindings. They do not change map
cells, source maps, collision, loot, save binaries or furniture behavior. Shared
tile libraries get one source-owner pack, avoiding competing bindings. Existing
selected Viewpoint packs and Grapeseed's user-confirmed models are preserved.

| Pack / details | Models | Triangles | Atlas MiB¹ | Local commit | Inventory commands |
|---|---:|---:|---:|---|---|
| [Estate39](mods/cjsEstate393DModels/README.md) | 610 | 13,338 | 29.22 | `bd3a15c` | [Spawn](mods/cjsEstate393DModels/SPAWN.md) |
| [PertsPartyTiles](mods/cjsPertsPartyTiles3DModels/README.md) | 22 | 2,779 | 1.33 | `e52fcc0` | [Spawn](mods/cjsPertsPartyTiles3DModels/SPAWN.md) |
| [RoccosTiles](mods/cjsRoccosTiles3DModels/README.md) | 1,007 | 71,376 | 45.49 | `08da24f` | [Spawn](mods/cjsRoccosTiles3DModels/SPAWN.md) |
| [HavenFall](mods/cjsHavenFall3DModels/README.md) | 836 | 60,162 | 55.78 | `099833d` | [Spawn](mods/cjsHavenFall3DModels/SPAWN.md) |
| [LiuDingTiles](mods/cjsLiuDingTiles3DModels/README.md) | 232 | 29,670 | 13.28 | `b3a54e3` | [Spawn](mods/cjsLiuDingTiles3DModels/SPAWN.md) |
| [RaccoonCity](mods/cjsRaccoonCity3DModels/README.md) | 1,621 | 184,956 | 95.62 | `23726e0` | [Spawn](mods/cjsRaccoonCity3DModels/SPAWN.md) |
| [MelosTilesForMiles](mods/cjsMelosTilesForMiles3DModels/README.md) | 479 | 8,612 | 37.19 | `502be97` | [Spawn](mods/cjsMelosTilesForMiles3DModels/SPAWN.md) |
| [ErikasTiles](mods/cjsErikasTiles3DModels/README.md) | 76 | 3,744 | 2.66 | `de5de1a` | [Spawn](mods/cjsErikasTiles3DModels/SPAWN.md) |
| [CommunityTilePack](mods/cjsCommunityTilePack3DModels/README.md) | 468 | 210,660 | 23.91 | `de4dffd` | [Spawn](mods/cjsCommunityTilePack3DModels/SPAWN.md) |
| [Constown](mods/cjsConstown3DModels/README.md) | 231 | 16,668 | 11.95 | `a05c303` | [Spawn](mods/cjsConstown3DModels/SPAWN.md) |
| [CathayaValley](mods/cjsCathayaValley3DModels/README.md) | 256 | 17,796 | 21.25 | `a14ce31` | [Spawn](mods/cjsCathayaValley3DModels/SPAWN.md) |
| [WillowbrookBastion](mods/cjsWillowbrookBastion3DModels/README.md) | 986 | 126,789 | 58.44 | `2987744` | [Spawn](mods/cjsWillowbrookBastion3DModels/SPAWN.md) |
| [RavenCreek](mods/cjsRavenCreek3DModels/README.md) | 4 | 40 | 1.33 | `f7cea8c` | [Spawn](mods/cjsRavenCreek3DModels/SPAWN.md) |
| **Total new packs** | **6,828** | **746,590** | **397.44** | | |

¹ Unpadded RGBA atlas budget including four mip levels; not measured GPU
residency or frame-time performance. Furniture uses 1× textures derived from
2× source canvases, retaining resolution for text, artwork and thin graphics.
Largest individual mesh: 1,578 triangles. Registration runs once at game start;
there are no per-frame Lua scans or runtime model generation.

## Coverage and limits

Discovery examined 25 enabled map-bearing mods, their registered binary tiledefs,
map-header sprite references, source art and existing selected Viewpoint bindings.
Header dictionaries can contain unused names: references are candidates, not
proof that each object is placed. Coverage includes the referenced furniture
and decoration candidates plus their rotation and multi-square family partners.

The twelve general-source ledgers record **zero unresolved in-scope sprites**,
312 already-supported floor variants and 637 explicit exclusions. Exclusions
cover building walls/pavilions/cornices/bridges, full-size vehicle wrecks and
motorcycles, giant city monuments, Raccoon's landscape trees, and eight
unreferenced ambiguous Willow display fragments. This is not a replacement for
all scenery in these maps. Raven Creek's separate pack covers four custom signs.

Blackpine uses Perts, Melos, Erika and Community packs; Begonia uses LiuDing and
Rocco; Dawn uses Rocco. Other packs cover their named source maps. Mods without
unmatched in-scope custom references need no extra model pack.

Native authored geometry is retained when usable. Missing shapes use inspected,
low-polygon geometry with the original source artwork. Irregular clutter and
figurines are coarse 3D approximations; hidden surfaces are inferred. Static
checks cannot establish exact visual fidelity. In-game rotations, alignment,
multi-piece assembly, pickup/replacement, container access and representative
late-game performance remain to be checked. No test objects were added to saves.

## Verification

- Installed Viewpoint manifest/OBJ/MTL/PNG loaders pass all 6,828 models, including
  finite vertices, bounds, UVs, winding, nondegenerate faces, budgets and mip levels.
- Every OBJ was rendered from front and rear; all 13 galleries have zero empty
  or near-empty view flags. Representative objects and multi-piece assemblies
  were inspected against source artwork and corrected.
- Eight geometry regression checks, Python compilation, undefined-name lint,
  Lua syntax and one-time registration checks pass.
- Zero duplicate new direct bindings and zero conflicts with selected existing
  pack bindings/groups. Source hashes and active 42.22/common packaging checked.
- A Perts rebuild in an isolated detached worktree produced byte-identical
  runtime assets and coverage.json. The temporary worktree was removed.

Detailed evidence is ignored under `.runtime/model-map-audit/`: audit.json,
source checks, per-pack coverage/build/native-loader logs, verified-render logs,
render galleries, binding-overlaps.json and model-pack-commits.json. The current
console log predates these uninstalled packs and cannot verify their runtime use.

## Source provenance

Raven, Perts, Rocco, Cathaya, Melos, Community and Raccoon relevant source assets
match local Workshop payloads. Estate, Erika, Constown, Haven, LiuDing and Willow
have differences; their current installed/project source payloads are deliberately
retained and hash-pinned. No map was refreshed as part of modeling. See
`.runtime/model-map-audit/workshop-source-check.json` for per-file comparisons.

## Installed — 2026-11-15

Installed using `.tools/pz-model-packs/install_packs.py` after verifying the game
was closed. All 13 exact direct-child project symlinks, clean local commits,
42.22/common payloads and dependency IDs were checked. Each ID appears once in
mods/default.txt, preset b42-4 and Sandbox/2026-11-15_08-23-22/mods.txt.
Existing order, map blocks and favorites are preserved. No save/world binaries
were changed and no automatic save backup was created.

Fresh byte-verified configuration rollback and link-state receipt:
`.runtime/model-map-audit/preinstall-20261115-215158/`.
Installation receipt: `.runtime/model-map-audit/installed-model-packs.json`.
The copied configuration hashes were checked again after installation; Viewpoint
properties remain byte-identical. Pack code/assets were committed beforehand;
no assets or commits were pushed. Earlier tooling/skill commit: `bf2e4a2`.

Start the game and select the new CJS packs in Viewpoint's addon manager.
Consent records were not changed or bypassed. No game was launched for testing;
the existing console log cannot validate these newly installed packs. Native,
source, preview and geometry checks above passed; in-game checks remain pending.

## Grapeseed already installed

`cjsGrapeseed3DModels` 1.1.0 is live at `c40ded3`: 260 models / 267 bindings /
83 families / 44,752 triangles (maximum new mesh 1,260). The original toolbox,
cabinet and safe are byte-identical and CJ reported them working perfectly.
Expanded models pass source/native/preview checks; expanded in-game checks remain
pending. [Inventory commands](mods/cjsGrapeseed3DModels/SPAWN.md).

Verified mod/config rollback:
`.runtime/grapeseed-model-expansion/preinstall-20261115-072136/`.
No save backup or save/world binary changes. Historical source/map review remains
in MAP_MOD_ROLLOUT.md; these asset-only packs do not alter the map-cell ledger.

## Begonia quality follow-up — 2026-11-15

CJ reported that bulk models fell below the original three-model quality and
identified the portable TV. A focused 160-variant rebuild is staged in two
isolated worktrees; live 0.1.0 packs above remain unchanged while the game runs.
See [BEGONIA_MODEL_QUALITY.md](BEGONIA_MODEL_QUALITY.md) for exact scope,
source/before/after previews, verification, rollback and pending runtime checks.
