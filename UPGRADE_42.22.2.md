# Project Zomboid 42.22.2 upgrade

Installed 2026-11-14 using the current native Linux Steam payload (build 26486631), retaining the existing installation path and launcher. ZombieBuddy 2.3.4 and the 12 GB heap are preserved. No direct game-JAR modification was made.

W900's obsolete vehicle hook was replaced with the current upstream fix (`rSemiTruck` commit `d7c7c83`). Updated upstream Viewpoint, ShelfContents3D, Near Vegetation, sour_kisel voxel models, Neat Building 1.8.3 and the Standardized Vehicle Upgrades heavy-chain recipe. Existing CJS firearm aiming behavior was ported to the new game API without balance changes.

Five separate compatibility mods were added: `tchernoLibCjsTweaks`, `autoLootCjsTweaks`, `viewpointCjsTweaks`, `modOptionsCjsTweaks`, and `rebalancedYieldsButcheringCjsTweaks`. Eligibility caps were extended for the other validated existing payloads. Default/new-game and saved profiles were updated. Existing save mod lists were subsequently updated at the user’s request; see `SAVE_MOD_LIST_UPDATE_42.22.2.md`. World and character data were not modified.

## Evidence and undo records

All task artifacts are under [.runtime/upgrade-20261114](.runtime/upgrade-20261114/):

- [WORK_LOG.md](.runtime/upgrade-20261114/WORK_LOG.md): actions and rollback journal.
- [UNDO.md](.runtime/upgrade-20261114/UNDO.md): precise rollback procedure.
- [commits.json](.runtime/upgrade-20261114/commits.json): local mod commits; nothing pushed.
- [promotion.json](.runtime/upgrade-20261114/promotion.json): every changed mod path and prior project HEAD.
- [REVIEW.md](.runtime/upgrade-20261114/REVIEW.md): review findings and limits.
- [runtime-validation.json](.runtime/upgrade-20261114/runtime-validation.json): final fresh-world test.
- [save-integrity.json](.runtime/upgrade-20261114/save-integrity.json): 197165 existing save files verified before the follow-up mod-list update.

Full backup: `backup-20261114-004445` under the artifact directory, 617125 files verified by SHA-256. Fresh pre-install save/config backup: `pre-install-20261114-011504`, 197169 files verified. The previous active game directory is also retained as `previous-active-game`.

## Validation scope

The final isolated VM run loaded all 404 original mods plus five tweaks and the test-only harness, entered a newly created world, saved after 120 ticks, and exited to desktop at 240 ticks. No Lua runtime, world-dictionary or Java linkage exception occurred in that final run. The harness was not installed live. Native linkage/behavior tests, translation-boundary and repeated-butchering regression tests passed.

Stock asset/metadata diagnostics and four upstream translation parsing warnings remain documented. An intermittent glovebox exception in earlier exploratory runs was not reproduced in the final single-process run; no speculative engine/vehicle edit was made. The test is not a complete audit of every crafting action, map location or first-person model.
