# Rocco reference-quality pass

2026-11-16. **269/269 families and 1,007/1,007 sprite variants model-complete.**
Release: 0.2.0. In-game placement, pickup/replacement, storage access, wall mounting
and late-game performance checks remain pending.

All supplied furniture families passed source/before/front/rear/side review,
including complete grid assemblies and every supplied facing. Earlier approved
787 models retain their vertex/normal geometry. The original first-pass storage,
barrel, stove, case and portable-TV models are preserved.

The pass corrects cupboard orientation and open bays, drawer/mailbox layouts,
painted locker and counter colors, storage racks, shop displays, steps, radiators,
rolling boards, barriers, cable reels, concrete and composite special props.
Physical ovens/mail tubes, charges, round table/chair stacks, dumpster beds,
canopies, bags, shelving contents and mounted bodies replace coarse proxies.

The final 220 botanical variants have open containers with solid backs, patterned
pot exteriors, separate inner glaze, continuous snake/aloe/grass blades, rooted
flower stalks and twigs, modeled mushrooms, ruffled kale, dense flower beds,
cloth folds, rubbish, trailing ivy and actual trellises. Grouped plants reuse their
matching individual source plants; arrangements 107 and 110 each have three pots.
The military chest has a full 3D flower bed. The rose can has a removable-looking
leaning lid, corrugations, worn metal and fallen flowers.

Wall-box mounting follows the visible empty-container silhouette. Lowered boxes
22/30/38/42 are 36 opaque pixels below their reference; packed-frame padding does
not determine mounting. Hanging foliage retains its original container position.
Pale petals and dark sunflower centers survive source masking. Container pixels
are excluded from leaf clusters, and painted pot surfaces remain opaque.

Visual evidence, relative to the Zomboid workspace:

- `.runtime/model-quality/rocco-reference-review/`, `rocco-displays-review/`,
  `rocco-retained-review/`: furniture and retained construction/art assemblies.
- `rocco-palette-review-0.png` and `rocco-palette-review-1.png` in the same runtime
  directory: corrected counter and label-mismatched locker colors.
- `.runtime/model-quality/rocco-remaining-review-v4/`: every special-prop facing
  and concrete piece; plant views there are superseded.
- `.runtime/model-quality/rocco-table-native-proof.png`: actual exported table
  with the radio, speaker and unoccluded placard.
- `.runtime/model-quality/rocco-botany-review-v11/`: all 156 botanical comparisons,
  including all 42 wall-box variants; every page inspected.
- `.runtime/model-quality/rocco-botany-review-v12/`: updated 114 planter/pot/prop
  comparisons; every page inspected, together with v11 covering all 220 variants.
- `.runtime/model-quality/rocco-botany-review-v14/`: final flower chests and
  continuous can-weathering UVs; `rocco-botany-review-v16/` supersedes its pea vines.
  All source/before/front/rear/side and whole-assembly views inspected.

Native installed-Viewpoint manifest/OBJ/MTL/PNG loading, source hashes, Lua syntax
and one-time registration checks pass: 1,007 bindings, zero unresolved, 626,172
triangles, maximum 4,744, eleven atlas pages and 32,901,120 RGBA bytes with four
mip levels (31.38 MiB). All 53 offline regressions and undefined-name checks pass.
These are static budgets, not measured in-game frame times. Hidden faces are
inferred from visible materials because the source supplies one projected view.

Review gate: only asset-pack files, documentation and offline tooling changed.
Source IDs/properties, map payloads, collision, loot and saves are unchanged.
Dependencies and one-time registration remain stable. Payload roots are 42.22/
and lowercase common/. No runtime generation, scans or per-frame Lua were added.
No game launch, closure, test-object injection or automatic save backup occurred.

Verified baseline rollback: `.runtime/model-quality/rocco-before-20261116-074925/`.
Latest isolated phase rollback: `.runtime/model-quality/rocco-v7-before-20261116-120441/`
(1,042 files verified against asset commit a3b7701). A fresh mod/config rollback is
required immediately before live installation.

Installed release commit: `6c1386a2422d88f3705455e06ccd6f426c6e700b`.
The existing live symlink resolves to the clean main project at that commit.
All 1,042 tracked files match the reviewed worktree, and all seven mod/Viewpoint/
loadout configuration files are byte-identical. Fresh verified install rollback:
`.runtime/model-quality/rocco-preinstall-20261116-132122/`.
Receipt: `.runtime/model-quality/rocco-reference-install.json`.

## Begonia portable TV placement correction

The installed authored variants lay entirely below the floor or table because
the exporter did not compensate for the source's 31-pixel surface offset. The
stock engine calculates the offset, and the Viewpoint world mesher uses it.
The corrected isolated asset commit dc209a4d512187da79a09988e593d3126d5cb6dd passes 16 native placement checks
across all eight variants on the floor and on the table from 11747, 7771, 0.
Every other packaged asset retained its exact bytes. All 1,007 bindings and
317 offline tests passed. See [placement audit](/home/cjstorrs/projects/game-mods/zomboid/.runtime/begonia-tv-diagnosis/placement-after.log).

The pre-change rollback is
[rocco-tv-placement-before-20261120-123620](/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/rocco-tv-placement-before-20261120-123620).

The placement correction was installed while Project Zomboid was running at the user's request. All updated files match the reviewed commit. In-game visibility still requires confirmation because Viewpoint may retain cached meshes. The [verified live rollback](/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/rocco-live-before-20261120-151237) contains 1,042 mod files and 7 configuration snapshots.
