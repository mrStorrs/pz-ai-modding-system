# Vehicle and water loadout — 2026-11-16

Removed Toyota Tacoma (`ToyotaTacoma`) and '97 ADI Bushmaster (`97bushmaster`) from live discovery, default, all three save mod lists, and b42-4 preset. Original payloads are preserved in the backup. No dependent mod descriptors were found for these vehicle IDs. Existing spawned vehicles of these types may no longer be available; their saved records were not altered.

Added unmodified downloaded Workshop payloads:

| Workshop | Folder / enabled ID | Selected root |
| --- | --- | --- |
| 3818359767 | HeliEvent | 42 + common |
| 3832474484 | RealWater, version 1.0.4 | 42 + common |
| 3815019204 | ProjectViewpoint-KI5VehiclePartsFix / ProjectViewpointKI5VehiclePartsFix, version 1.3 | 42 + common |
| 3840742780 | KI5DisappearingPanelsFix-Viewpoint / KI5DisappearingPanelsFixViewpoint, version 1.0 | 42 + common |

User explicitly clarified that both KI5 fixes should be enabled. They are ordered older fix then RC4 fix, after Viewpoint. Both target ModelPass.shown. Static bytecode checks confirm that the new fix targets the installed shown(ModelDraws,int) method and accepts installed VALUES=68, SPHERE=24. The older fix also accepts this layout. The newer guard preserves an already-visible result. This establishes matching hook structure, not runtime certification; older fix Workshop comments report crashes with newer Viewpoint, so validate startup/rendering after restart. No third-party code or signatures were modified.

Push Vehicle (3780639614) was initially installed, then moved out of live discovery following user steering. Existing Push Cars (`PushCarMod`) and `pushCarCjsTweaks` were restored with original ordering and bytes. The tweaks symlink was verified using the project link script. Push Vehicle remains archived disabled in the backup. Its extra multiplayer/endurance guard machinery was not a sufficient benefit to replace the existing single-player setup.

## Backup and validation

Backup: `.runtime/vehicle-water-loadout/20261116-190831` (12,785 SHA-256 verified files). Fresh follow-up backup: its `before-followup-191106` subdirectory (12,783 verified files). Both include all saves and Lua configuration; original vehicle payloads are in `removed-mods/`.

- Continue resolved from latestSave.ini: Sandbox/2026-11-16_16-57-44.
- Default and all three save lists have 442 IDs and equal the original ordered list minus the two removed vehicles, plus the four additions. Existing IDs/order preserved. b42-4 verified separately; no duplicate task IDs.
- 11,548 non-mod-list world/character files match the original SHA-256 manifest.
- All installed source files match Workshop bytes. Both KI5 poster references resolve through common/. Java jar references exist. Generic 42/ and lowercase common/ roots verified.
- All selected added Lua files pass Lua 5.1 compilation; this is syntax-only.
- Active console inspected: no post-install launch has occurred. No game or desktop was opened. Real Water's author requests Water Quality High; current options.ini has water=0, left unchanged.
- Real Water and HeliEvent Workshop descriptions explicitly support 42.22.2; no external distribution code was edited. Somewhat Water was preserved.
- Review: no packaging/load-list blockers found. Both KI5 hooks and water/swimming/helicopter behavior require in-game confirmation. No performance measurements were made; no custom scans, hooks, or polling were added by this task.

Workshop pages checked: https://steamcommunity.com/sharedfiles/filedetails/?id=3818359767 and https://steamcommunity.com/sharedfiles/filedetails/?id=3832474484 and https://steamcommunity.com/sharedfiles/filedetails/?id=3815019204. New KI5 page and Push Vehicle page were inaccessible through browsing; local subscribed Workshop payloads supplied metadata and code evidence.
