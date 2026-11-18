# Ignored mod entries repaired

The earlier vehicle/water installer appended four `mod =` entries inside
`maps {}` instead of `mods {}`. Project Zomboid's ActiveModsFile parser ignores
mod entries in that block. Whole-file searches incorrectly reported them enabled.

Moved HeliEvent, RealWater, ProjectViewpointKI5VehiclePartsFix and
KI5DisappearingPanelsFixViewpoint into `mods {}` in the active user-data files:

- `mods/default.txt`
- `Saves/Sandbox/2026-11-17_21-16-17/mods.txt` (resolved through latestSave.ini)

The `b42-4` preset in `Lua/pz_modlist_settings.cfg` already contains each ID once.
It is a saved selection, not the startup list. MainScreen copies the in-memory
`default` selection into `currentGame` for new games; Continue copies the save's
selection. ZomboidFileSystem.readDefaultModsTxt reads `mods/default.txt`.

Verified both repaired files with the installed 42.22.2 ActiveModsFile.read
under bundled Java 25: 441 ordered mods, identical lists, all four IDs once.
Unrelated mod order and maps entries were preserved. Verified installed IDs and
ZombieBuddy/Viewpoint dependencies. No mod payloads or world data changed.
A full game restart is required to load the Java fixes; runtime rendering and
Samara skin behavior remain unverified. This repair does not establish a cause
for the reported Samara skin problem.

Verified configuration rollback copies and hashes are in the ignored directory
`.runtime/loadout-reconciliation/20261118-004142/`. No automatic save backup
was created, following the user's backup preference.

Updated the modding skill to require block-aware edits and native parser
validation. No blocking findings in the focused mod-list review. Other saves
were not changed: this request targeted the current save and startup selection.
