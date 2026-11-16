# Begonia furniture quality pass — 2026-11-15

## Status

First focused quality pass: **160 existing sprite variants rebuilt**, not a
claim that all Begonia furniture is finished. Changes are staged in isolated
worktrees because Zomboid is running. The live packs remain at their installed
0.1.0 commits. No live/configuration/save mutation and no push in this pass.

| Pack | Rebuilt variants | Total models | New total triangles | Max mesh | Atlas MiB, four mips |
|---|---:|---:|---:|---:|---:|
| LiuDing | 60 | 232 | 38,602 | 680 | 10.62 |
| Rocco | 100 | 1,007 | 139,092 | 1,252 | 40.84 |

LiuDing: scissor lifts, floor jacks, engine cranes, pallet jacks, both stepladder
styles, cafe chairs, long benches and parcel carts. Rocco: both portable TVs,
water dispensers, IBC tanks, barrels, gas stoves and all flight-case sizes/colors.
The existing 172 other LiuDing and 907 other Rocco model records are unchanged.
Shared atlases/UV positions can be repacked during builds. No map, source script,
custom item, loot, collision, sprite ID or registration behavior changes.

## Why these replacements

The first bulk pass prioritized coverage and accepted coarse source depth
proxies and projected whole sprites where individually authored parts were
needed. The original three Grapeseed models used solid doors, handles, hinges
and wheels; this pass uses that approach. Small opaque materials replace baked
whole-sprite projection. Bodies, slats, supports, handles, trim, latches, wheels,
taps, controls and vents are actual geometry. Hidden surfaces remain inferred;
these are low-poly interpretations of the source art, not exact replicas.

The portable TV already had all eight bindings, but its previous 24-triangle
placeholder was a generic upright panel. The replacement matches the low
portable cabinet, both colors and all orientations. Source item mappings were
checked: Base.PortableTvWhite -> sprite _1, Base.PortableTvBlack -> sprite _5.
The existing runtime log confirms the Rocco pack registered, and the user's
Viewpoint settings show it selected. A completely invisible TV still requires
runtime reproduction; this work does not claim that symptom proven fixed.

```lua
getPlayer():getInventory():AddItem("Base.PortableTvWhite")
getPlayer():getInventory():AddItem("Base.PortableTvBlack")
```

Place these with the device/furniture placement action; inventory presence alone
does not validate the world model. Check floor/tabletop height and all directions.
No objects were injected into the user's save.

## Visual evidence

Source artwork / installed before / rebuilt front / rear / side comparisons:

- [Portable televisions](.runtime/begonia-model-quality/rocco-final-comparison/06.png)
- [Stoves and dispenser](.runtime/begonia-model-quality/rocco-final-comparison/01.png)
- [Ladders, jacks and crane](.runtime/begonia-model-quality/liuding-final-comparison/00.png)
- [Seating, lift and cart](.runtime/begonia-model-quality/liuding-final-comparison/01.png)

All comparison sheets are under those directories. Identical gameplay labels
can hide different color/content variants: each is compared separately. Source
sprites are assembled with their original trim offsets and grid positions;
models are assembled from the actual bound OBJs before comparing.

## Verification and remaining checks

Native installed Viewpoint manifest/OBJ/MTL/PNG checks pass both complete packs
(1,239 models), including source hashes, complete scope, bounds, winding, UVs,
nondegenerate faces and budgets. Lua syntax/one-time registration checks pass.
Fourteen regression checks, Python compilation and undefined-name lint pass.
Every rebuilt OBJ is rendered from front and rear; final visibility receipt is
`.runtime/begonia-model-quality/rendered/visibility.json`. Before/after source
comparisons cover 41 color/content families, including assembled multi-tile items.

Rocco tiledefs, packed artwork and portable-TV item definitions still match
local Workshop. Installed LiuDing pack/tiledefs intentionally differ; the current
installed source is retained and hash-pinned. Per-file current evidence:
`.runtime/begonia-model-quality/source-check.json`. No map refresh occurred.

In-game placement, rear/side appearance under game lighting, orientations,
pickup/replacement, containers, tabletop offsets and representative frame times
remain pending. Latest console logs contain unrelated translator/loot-tracker
errors and source custom-item entity warnings; they predate these replacements
and cannot validate their runtime behavior.

## Rollback and delivery

Verified pre-change mod rollback (1,291 files, SHA-256 checked):
`/home/cjstorrs/projects/game-mods/zomboid/.runtime/begonia-model-quality/rollback-20261116-044607/`.
No automatic save backup per user preference. Make another fresh mod/config
rollback immediately before live installation if the game closes later.

Local commits: LiuDing `5bd74c2` (includes `55fac53`), Rocco `8a54519`.
Nothing pushed.

Both 0.1.1 replacements are in
`.runtime/begonia-model-quality/worktrees/<pack>/`, on
`feature/begonia-furniture-quality`. Keep live main branches unchanged until
Zomboid exits, then verify clean original heads and fast-forward only these two
projects to their reviewed commits. Verify exact live links and unchanged load
lists/Viewpoint consent. Do not close the user's game or push without a request.

The model skill now requires per-family source/before/after assembly comparison;
loader success, coverage and empty-view probes are separate from visual quality.

## Full LiuDing catalogue review and install

LiuDing 0.2.0 is now model-complete at `c224b6b` (232 variants / 50 catalogue
families, 146 reconstructed). Rocco's first pass `8a54519` is also installed;
Rocco's remaining families are the active work. See
[completion tracker](MODEL_QUALITY_PROGRESS.md) and
[LiuDing review](.model-quality/liuding-review.md). The earlier first-pass status
above is historical. Fresh verified mod/config rollback:
`.runtime/model-quality/preinstall-20261116-074742/`. Load lists, Viewpoint
settings and save binaries were unchanged. Runtime checks remain pending.
