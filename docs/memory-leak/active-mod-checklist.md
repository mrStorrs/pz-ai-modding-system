# Active-mod memory review checklist

Status: living checklist  
Snapshot: 2026-08-11  
Authoritative source: `/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods/default.txt`

The current console confirms `loadMods(381 mods)`. This checklist preserves the exact order of those 381 active entries. The first checkbox means the entry was resolved to a selected live B42.20 payload and included in the static pass. The `Deep review` column tracks source/runtime review separately.

## Investigation gates

- [x] Parse the current `default.txt` load list.
- [x] Confirm the count against the current console (`381`).
- [x] Resolve all 381 active IDs to selected live payloads; missing active payloads: 0.
- [x] Run the same static metrics across every selected payload and its sibling `common/` directory where present.
- [~] Deep-review the highest-risk source/runtime candidates.
- [ ] Run controlled A/B loadouts; no loadout was changed during this pass.
- [ ] Reconcile RSS/heap/path counters after each controlled test.

## Static-pass scope

The resolver prefers a `42.20` payload, then `42`, then the highest available `42.*` payload, then `common`/root fallback. It excludes backup, disabled, and quarantine trees. The payload column is the selected version directory plus sibling `common/` content when present; it is not a claim that every inactive legacy folder is loaded.

Signal tuple `E/T/I/M/R/A/W` means:

- `E`: `Events.*.Add/Remove` registrations.
- `T`: `OnTick`, `OnPlayerUpdate`, `OnRender`, and `Every*` terms.
- `I`: common inventory/container API terms.
- `M`: `getModData`/modData terms.
- `R`: `require(...)` calls.
- `A`: constructor/table allocation terms (`:new`, `new(`, `table.insert/remove`, `setmetatable`).
- `W`: common world-object/cell API terms.

These are triage signals, not leak measurements. Matches include comments and legitimate content code; a flag means “inspect,” not “disable.”

## Current static totals

- Selected payload files: **4,952,925,835 bytes** (4.61 GiB).
- Map-asset proxy: **1,712,815,369 bytes** (1.60 GiB). This includes files under `media/maps`, `media/tiledefinitions`, and selected map extensions.
- Lua source: **34,499,269 bytes** across 2,735 files.
- Rows with at least one triage flag: **95 / 381**.
- Deep-review state carried forward: **9 complete, 3 triage, 369 pending**.

| Static signal | Rows |
| --- | ---: |
| payload > 100 MiB | 10 |
| map proxy > 10 MiB | 11 |
| event registrations >= 20 | 30 |
| tick/update/render signals >= 10 | 27 |
| inventory API terms >= 25 | 25 |
| ModData terms >= 25 | 45 |
| require calls >= 20 | 8 |
| allocation/table terms >= 50 | 45 |
| world API terms >= 25 | 24 |

## Deep-review queue

- [x] `WanderingZombiesWIP` + `wanderingZombiesWipCjsTweaks` — high-priority pathing/object-churn candidate.
- [x] `VorpallySauced` — high-priority per-weapon runtime-table candidate.
- [x] `SaucedCarts` + `saucedCartsCjsTweaks` — high-priority shared-module/load-order candidate.
- [~] `CompanionDogs` stack — coordinate/ID caches and many update loops.
- [~] `DWAP` and `B42_PZLinux` — high static activity; dedicated source/test pass pending.
- [~] Static high-signal follow-up — `cjsEvolvingTraitsWorld`, `WayMoreCars`, `TakeABathAndShowerNew`, `CleanUI`, `rSemiTruck`, and `TombWardrobeALTVanilla`; static counts alone do not establish retention.
- [~] `PIE42` and map/content stack — asset baseline; isolate one map candidate at a time.
- [~] UI/inventory bucket — `CleanUI`, `TakeABathAndShowerNew`, `AutoLoot`, container/proximity mods.

## Exact active load-list checklist

| Done | # | Active mod ID | Selected payload | Lua (files/bytes) | Payload | Map proxy | Signals E/T/I/M/R/A/W | Potential flags | Deep review |
| --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [x] | 001 | `ZombieBuddy` | `ZombieBuddy/42` | 2/7.45 KiB | 201 KiB | — | 2/0/0/0/1/1/0 | — | [ ] pending |
| [x] | 002 | `cjsLinuxPathCompat` | `cjsLinuxPathCompat/42.20` | 0/— | 2.58 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 003 | `EatSmart` | `EatSmart/42` | 3/19.9 KiB | 1.00 MiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 004 | `MoodleFramework` | `MoodleFramework/42.0` | 4/58.4 KiB | 117 KiB | — | 8/0/0/24/0/10/0 | — | [ ] pending |
| [x] | 005 | `neonMoodleLevels` | `neonMoodleIndicator/42` | 1/18.6 KiB | 103 KiB | — | 5/0/0/0/0/7/0 | — | [ ] pending |
| [x] | 006 | `NeatUI_Framework` | `NeatUI_Framework/42` | 11/68.6 KiB | 2.19 MiB | — | 0/0/0/0/0/26/0 | — | [ ] pending |
| [x] | 007 | `NeatUI_Hairstyler` | `NeatUI_Hairstyler/42.19` | 22/216 KiB | 493 KiB | — | 21/7/5/5/5/109/0 | events>=20, alloc | [ ] pending |
| [x] | 008 | `Neat_Crafting` | `Neat_Crafting/42` | 37/347 KiB | 3.35 MiB | — | 5/5/3/5/0/220/4 | alloc | [ ] pending |
| [x] | 009 | `Neat_Building` | `Neat_Building/42.20` | 27/317 KiB | 8.28 MiB | 170 B | 16/10/8/7/0/135/35 | tick/update>=10, alloc, world | [ ] pending |
| [x] | 010 | `BuildingCraft` | `BuildingCraft/42.0` | 56/2.47 MiB | 3.68 MiB | 10.5 KiB | 19/0/34/95/2/261/244 | inventory, modData, alloc, world | [ ] pending |
| [x] | 011 | `RibsFramework` | `RibsFramework/42.0` | 6/21.9 KiB | 244 KiB | — | 5/11/0/0/5/19/0 | tick/update>=10 | [ ] pending |
| [x] | 012 | `TooltipLib` | `TooltipLib/42` | 11/239 KiB | 277 KiB | — | 11/1/5/25/0/17/8 | modData | [ ] pending |
| [x] | 013 | `1337` | `Every Texture Optimized/42` | 0/— | 128 MiB | — | 0/0/0/0/0/0/0 | payload>100MiB | [ ] pending |
| [x] | 014 | `InvisiblePatches` | `InvisiblePatches/42` | 0/— | 16.3 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 015 | `42Grapeseed` | `Grapeseed/42.0` | 3/75.2 KiB | 123 MiB | 26.1 MiB | 0/0/0/0/0/0/0 | payload>100MiB, map>10MiB | [ ] pending |
| [x] | 016 | `grapeseedCjsTweaks` | `grapeseedCjsTweaks/42` | 3/16.0 KiB | 5.63 MiB | — | 5/0/0/5/0/1/8 | — | [ ] pending |
| [x] | 017 | `Authentic Z - Current` | `Authentic Z - Current/42` | 43/514 KiB | 218 MiB | 11.4 KiB | 21/13/24/74/16/656/11 | payload>100MiB, events>=20, tick/update>=10, modData, alloc | [x] asset-size pass — large content/map baseline |
| [x] | 018 | `authenticZCjsTweaks` | `authenticZCjsTweaks/42.20` | 1/2.11 KiB | 128 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 019 | `Constown42` | `Constown/42` | 8/166 KiB | 36.1 MiB | 14.4 MiB | 0/0/0/0/0/0/0 | map>10MiB | [ ] pending |
| [x] | 020 | `StarlitLibrary` | `StarlitLibrary/42` | 31/99.8 KiB | 153 KiB | — | 75/8/16/0/16/47/6 | events>=20 | [ ] pending |
| [x] | 021 | `DWAP` | `DWAP/42` | 119/2.61 MiB | 3.58 MiB | 33.1 KiB | 86/31/39/146/50/463/65 | events>=20, tick/update>=10, inventory, modData, requires>=20, alloc, world | [~] triage pass — chunk/object hooks; controlled test pending |
| [x] | 022 | `RavenCreekB42` | `Raven Creek B42/42` | 5/336 KiB | 114 MiB | 111 MiB | 0/0/0/0/0/0/0 | payload>100MiB, map>10MiB | [ ] pending |
| [x] | 023 | `DWAP_RavenCreek_Apts` | `DWAP_RavenCreek_Farm/42` | 7/27.8 KiB | 88.8 KiB | 2.19 KiB | 3/0/0/4/0/4/0 | — | [ ] pending |
| [x] | 024 | `Estate 39` | `Estate 39/42` | 4/6.17 KiB | 24.3 MiB | 1.69 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 025 | `Fort_Boonesborough` | `Fort Boonesborough/42` | 2/6.13 KiB | 1.88 MiB | 1.62 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 026 | `HazelnutManor` | `Hazelnut Manor/42` | 2/1.52 KiB | 1.87 MiB | 1.55 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 027 | `Louisville_Quarantine_Zone` | `Louisville Quarantine Zone/42` | 2/12.8 KiB | 1.74 MiB | 1.46 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 028 | `Louisville_River_Marina` | `Louisville River Marina/42` | 2/15.8 KiB | 1.32 MiB | 1.11 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 029 | `Louisville_Riverboat` | `Louisville_Riverboat/42` | 3/10.5 KiB | 370 KiB | 91.7 KiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 030 | `PIE42` | `PIE42/42.0` | 9/1.76 MiB | 1.18 GiB | 1.17 GiB | 1/0/0/0/0/32/0 | payload>100MiB, map>10MiB | [x] asset-size pass — large map baseline; isolate before attribution |
| [x] | 031 | `PROJECTRVInterior42` | `modPROJECTRVInterior/42` | 7/61.4 KiB | 20.5 MiB | 17.4 MiB | 29/26/0/100/4/17/14 | map>10MiB, events>=20, tick/update>=10, modData | [ ] pending |
| [x] | 032 | `serellancustomspawn` | `SerellanCustomSpawn/42` | 3/1.90 KiB | 931 KiB | 457 KiB | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 033 | `Willowbrook Bastion!` | `Willowbrook Bastion!/42` | 5/31.0 KiB | 45.2 MiB | 12.9 MiB | 0/0/0/0/0/0/0 | map>10MiB | [ ] pending |
| [x] | 034 | `willowbrookBastionCjsTweaks` | `willowbrookBastionCjsTweaks/42` | 2/7.87 KiB | 1.32 MiB | — | 3/0/0/4/0/0/1 | — | [ ] pending |
| [x] | 035 | `damnlib` | `damnlib/42.0` | 30/141 KiB | 18.2 MiB | — | 16/4/151/58/0/262/6 | inventory, modData, alloc | [ ] pending |
| [x] | 036 | `67gt500` | `67gt500/42.0` | 8/17.6 KiB | 8.48 MiB | — | 5/1/0/15/0/18/0 | — | [ ] pending |
| [x] | 037 | `70dodge` | `70dodge/42.0` | 8/18.1 KiB | 8.92 MiB | — | 5/1/0/15/0/18/0 | — | [ ] pending |
| [x] | 038 | `73fordFalcon` | `73fordFalcon/42.0` | 10/23.8 KiB | 6.43 MiB | — | 8/2/0/16/0/18/0 | — | [ ] pending |
| [x] | 039 | `73fordFalconPS` | `73fordFalconPS/42.0` | 2/480 B | 327 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 040 | `89fordBronco` | `89fordBronco/42.0` | 9/17.6 KiB | 5.03 MiB | — | 4/0/0/15/0/18/0 | — | [ ] pending |
| [x] | 041 | `91range` | `91range/42.0` | 8/24.4 KiB | 10.6 MiB | — | 8/2/0/15/0/18/0 | — | [ ] pending |
| [x] | 042 | `97bushmaster` | `97bushmaster/42.0` | 9/26.6 KiB | 5.40 MiB | — | 4/0/0/7/0/18/0 | — | [ ] pending |
| [x] | 043 | `KATTAJ1_ClothesCore` | `KATTAJ1 Clothes Core/42.15` | 9/27.4 KiB | 9.92 MiB | — | 1/0/0/0/0/16/0 | — | [ ] pending |
| [x] | 044 | `[J&G] Neon Vandals Uniform` | `[J&G] Neon Vandals Uniform/42` | 3/1.17 KiB | 11.6 MiB | — | 1/0/0/0/1/3/0 | — | [ ] pending |
| [x] | 045 | `tsarslib` | `tsarslib/common` | 46/490 KiB | 9.17 MiB | — | 18/3/205/339/0/145/51 | inventory, modData, alloc, world | [ ] pending |
| [x] | 046 | `ATA_Samara` | `ATA_Samara/42.12` | 6/22.7 KiB | 10.2 MiB | — | 0/0/0/0/0/36/0 | — | [ ] pending |
| [x] | 047 | `RAboi' s Customize Samara Skin900 b42` | `[B42]RAboi' s Customize Samara Skin900/42` | 3/23.0 KiB | 10.6 MiB | — | 0/0/0/0/0/1/0 | — | [ ] pending |
| [x] | 048 | `raboiSCustomizeSamaraSkin900CjsTweaks` | `raboiSCustomizeSamaraSkin900CjsTweaks/42` | 1/17.8 KiB | 124 KiB | — | 0/0/0/0/0/1/0 | — | [ ] pending |
| [x] | 049 | `autotsartrailers` | `autotsartrailers/common` | 5/28.7 KiB | 26.0 MiB | — | 3/0/0/14/0/5/9 | — | [ ] pending |
| [x] | 050 | `ATT_Hauler` | `att_hauler/common` | 0/— | 908 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 051 | `MM2PursuitSpecial` | `mad max 2 pursuit special [fhq]/42.0` | 3/5.00 KiB | 618 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 052 | `1299328280/ToadTraits` | `More Traits/42` | 15/288 KiB | 1.31 MiB | — | 31/12/130/94/6/85/1 | events>=20, tick/update>=10, inventory, modData, alloc | [ ] pending |
| [x] | 053 | `KillCount` | `KillCount/42.0` | 22/121 KiB | 172 KiB | — | 40/10/0/22/6/28/0 | events>=20, tick/update>=10 | [ ] pending |
| [x] | 054 | `cjsEvolvingTraitsWorld` | `cjsEvolvingTraitsWorld/42` | 38/408 KiB | 2.99 MiB | — | 195/96/0/474/83/176/1 | events>=20, tick/update>=10, modData, requires>=20, alloc | [ ] pending |
| [x] | 055 | `2927625589/EasyOutfits` | `EasyOutfits/42.0` | 1/12.6 KiB | 105 KiB | — | 3/0/21/43/0/10/2 | modData | [ ] pending |
| [x] | 056 | `easyOutfitsCjsTweaks` | `easyOutfitsCjsTweaks/42` | 1/10.5 KiB | 96.7 KiB | — | 2/2/4/5/0/4/0 | — | [ ] pending |
| [x] | 057 | `Animalsdonotattackbuildings` | `Animals do not attack buildings/42.0` | 1/75.0 B | 86.4 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 058 | `Animalsdonotattackothermale` | `Animals do not attack other male/42.0` | 1/117 B | 94.8 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 059 | `Animalsdonotattackplayer` | `Animals do not attack player/42.0` | 1/162 B | 86.7 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 060 | `Animalsdonotstressaboveground` | `Animals do not stress above ground/42.0` | 1/84.0 B | 131 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 061 | `attach-bag-to-sheet-rope` | `attach-bag-to-sheet-rope/42` | 4/73.5 KiB | 246 KiB | — | 1/0/15/23/0/21/30 | world | [ ] pending |
| [x] | 062 | `WayMoreCars` | `More Car Features + Spawn Zones Expansion/42` | 39/869 KiB | 1.37 MiB | — | 121/67/78/178/0/161/108 | events>=20, tick/update>=10, inventory, modData, alloc, world | [ ] pending |
| [x] | 063 | `better-auto-mechanics` | `better-auto-mechanics/common` | 0/— | 1.33 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 064 | `AutoReload` | `AutoReload/common` | 2/14.6 KiB | 14.9 KiB | — | 0/0/4/0/0/4/0 | — | [ ] pending |
| [x] | 065 | `autoReloadCjsTweaks` | `autoReloadCjsTweaks/42` | 2/6.84 KiB | 2.47 MiB | — | 0/0/0/0/0/6/0 | — | [ ] pending |
| [x] | 066 | `HideDebugMenu` | `HideDebugMenu/42` | 1/1.59 KiB | 66.0 KiB | — | 4/0/0/0/0/1/0 | — | [ ] pending |
| [x] | 067 | `B42_PZLinux` | `B42 PZLinux/42` | 31/526 KiB | 6.25 MiB | — | 43/23/52/891/0/411/124 | events>=20, tick/update>=10, inventory, modData, alloc, world | [ ] dedicated source review pending — high static signal |
| [x] | 068 | `B42PackMuleBags` | `B42PackMuleBags/42` | 3/12.5 KiB | 62.9 KiB | — | 8/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 069 | `B42PackMulev2` | `B42PackMule/42` | 3/20.6 KiB | 74.1 KiB | — | 12/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 070 | `B42PackMuleVests` | `B42PackMuleVests/42` | 2/14.4 KiB | 63.3 KiB | — | 3/0/0/0/0/2/0 | — | [ ] pending |
| [x] | 071 | `BaanchoAnimalGenomes` | `AnimalGenome/42` | 4/19.7 KiB | 222 KiB | — | 1/0/4/0/0/9/1 | — | [ ] pending |
| [x] | 072 | `BarricadeHurtZombies` | `BarricadeHurtZombies/42.0` | 1/2.48 KiB | 44.1 KiB | — | 2/0/0/3/0/0/2 | — | [ ] pending |
| [x] | 073 | `BB_StairsAlert` | `StairsAlert/42.0` | 2/7.93 KiB | 1021 KiB | — | 5/3/0/0/0/4/3 | — | [ ] pending |
| [x] | 074 | `BB_WhereAmI` | `WhereAmI (1)/42.0` | 4/34.8 KiB | 1.10 MiB | — | 1/0/0/0/0/3/1 | — | [ ] pending |
| [x] | 075 | `BetterSortCC42` | `BetterSorting-42/42.0` | 61/1.04 MiB | 1.22 MiB | — | 2/0/0/0/54/0/0 | requires>=20 | [ ] pending |
| [x] | 076 | `BravoItemDetails` | `BravoItemDetails/42` | 3/38.8 KiB | 133 KiB | — | 1/0/0/0/2/1/0 | — | [ ] pending |
| [x] | 077 | `ButcherHookAnimalSizeFix` | `ButcherHookChanges/42` | 2/2.62 KiB | 103 KiB | — | 0/0/0/6/0/5/2 | — | [ ] pending |
| [x] | 078 | `CalorieFix` | `CalorieFix/42` | 3/4.83 KiB | 15.1 KiB | — | 1/1/0/0/0/0/0 | — | [ ] pending |
| [x] | 079 | `CatseyeInTheDark` | `CatseyeInTheDark/42` | 1/1.85 KiB | 29.1 KiB | — | 1/0/0/0/0/2/2 | — | [ ] pending |
| [x] | 080 | `CleanHotBar` | `CleanHotBar/42` | 12/109 KiB | 634 KiB | — | 6/1/1/4/0/28/0 | — | [ ] pending |
| [x] | 081 | `SmarterStorage` | `SmarterStorage/42` | 3/36.4 KiB | 79.3 KiB | — | 0/0/0/110/0/13/0 | modData | [ ] pending |
| [x] | 082 | `CleanUI` | `CleanUI/42.15` | 52/940 KiB | 1.92 MiB | — | 26/18/380/32/1/471/80 | events>=20, tick/update>=10, inventory, modData, alloc, world | [~] triage pass — UI/update hooks; controlled test pending |
| [x] | 083 | `cjsCleanUIInventoryIconScale` | `cjsCleanUIInventoryIconScale/42` | 1/8.28 KiB | 47.9 KiB | — | 4/2/0/0/0/0/0 | — | [ ] pending |
| [x] | 084 | `cjsSpoilageSorter` | `cjsSpoilageSorter/42` | 2/12.0 KiB | 51.8 KiB | — | 4/2/0/0/0/2/0 | — | [ ] pending |
| [x] | 085 | `ChuckleberryFinnAlertSystem` | `chuckleberryModdingAlertSystem/42.0` | 4/30.5 KiB | 254 KiB | — | 4/0/0/0/0/20/0 | — | [ ] pending |
| [x] | 086 | `errorMagnifier` | `errorMagnifier/42.0` | 3/14.5 KiB | 155 KiB | — | 16/0/0/0/0/6/0 | — | [ ] pending |
| [x] | 087 | `Conditional-Speech` | `zomboid-cnd-speech/42.0` | 19/55.9 KiB | 1.92 MiB | — | 18/8/0/20/0/19/0 | — | [ ] pending |
| [x] | 088 | `moreTraitsCjsTweaks` | `moreTraitsCjsTweaks/42` | 4/14.1 KiB | 79.6 KiB | — | 6/4/2/2/0/7/0 | — | [ ] pending |
| [x] | 089 | `CraftSimpleWeaponsWithoutNeedingRecipe` | `CraftSimpleWeaponsWithoutNeedingRecipe/42.0` | 0/— | 84.3 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 090 | `dailystatisticsandgains` | `Daily Report Journal/42.20` | 9/116 KiB | 1.18 MiB | — | 10/6/0/52/9/35/0 | modData | [ ] pending |
| [x] | 091 | `DangerAwareness` | `Danger Awareness/42` | 2/6.27 KiB | 481 KiB | — | 1/1/0/0/0/1/0 | — | [ ] pending |
| [x] | 092 | `DG_MIVehicles` | `More immersive vehicles/42` | 1/3.79 KiB | 1.37 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 093 | `Drink_Smart` | `DrinkSmart/42` | 1/14.5 KiB | 255 KiB | — | 0/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 094 | `DynamicInfiniteSearchModeb42` | `InfiniteSearchMode/42.0` | 3/17.0 KiB | 153 KiB | — | 6/2/0/0/0/0/0 | — | [ ] pending |
| [x] | 095 | `equipwhilerunning` | `EquipItemsWhileRunning/42` | 2/5.90 KiB | 421 KiB | — | 2/1/4/0/0/6/0 | — | [ ] pending |
| [x] | 096 | `ExerciseWithCorpses` | `ExerciseWithCorpses/42` | 1/1.70 KiB | 127 KiB | — | 2/2/0/0/0/0/0 | — | [ ] pending |
| [x] | 097 | `ExpRecovery` | `Exp Recovery/42` | 8/17.0 KiB | 46.5 KiB | — | 5/1/0/11/1/1/0 | — | [ ] pending |
| [x] | 098 | `extendedBatteryLife` | `extendedBatteryLife/42.0` | 1/1.68 KiB | 12.1 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 099 | `FixBlowTorchPropaneTank` | `FixBlowTorchPropaneTank/42.0` | 3/1.09 KiB | 55.5 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 100 | `FWOBenchPress&Treadmill` | `FWO Treadmill & BenchPress/42` | 5/16.0 KiB | 5.68 MiB | — | 2/0/4/0/0/10/15 | — | [ ] pending |
| [x] | 101 | `FWOFitnessWorkoutOverhaul` | `FWO Fitness Workout Overhaul/42` | 3/7.08 KiB | 276 KiB | — | 6/1/1/0/0/2/0 | — | [ ] pending |
| [x] | 102 | `GetUpQuick` | `GetUpQuick/common` | 1/297 B | 453 B | — | 1/3/0/0/0/0/0 | — | [ ] pending |
| [x] | 103 | `HephasVitamins` | `HephasVitamines/42` | 2/7.69 KiB | 176 KiB | — | 2/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 104 | `HereGoesTheSun` | `HereGoesTheSun/42` | 1/9.37 KiB | 1.88 MiB | — | 5/1/0/0/0/0/0 | — | [ ] pending |
| [x] | 105 | `ImmersivePreservationCanningJarring` | `ImmersivePreservationCanningJarring/42` | 3/17.9 KiB | 65.3 KiB | — | 4/0/2/2/0/4/0 | — | [ ] pending |
| [x] | 106 | `ImprovedFarmingInfoWindow` | `Improved Farming Info Window/42.0` | 3/36.7 KiB | 104 KiB | — | 1/1/0/1/0/5/8 | — | [ ] pending |
| [x] | 107 | `IndoorFarming` | `IndoorGrowing/42` | 3/12.6 KiB | 138 KiB | — | 3/2/0/0/0/0/5 | — | [ ] pending |
| [x] | 108 | `Ivmakk_RestoreEngineQuality` | `RestoreEngineQuality/42` | 10/36.6 KiB | 183 KiB | — | 1/0/5/0/0/14/0 | — | [ ] pending |
| [x] | 109 | `JM3_clothing_washer` | `ModTemplate/42` | 2/6.54 KiB | 1.47 MiB | — | 1/0/4/0/0/8/7 | — | [ ] pending |
| [x] | 110 | `LSMRR` | `Louder Noisemakers + Extended Range Remotes/42` | 5/17.7 KiB | 28.5 KiB | — | 5/0/13/21/1/3/0 | — | [ ] pending |
| [x] | 111 | `Mad_EasySetAlarm` | `EasySetAlarm/42` | 1/1.59 KiB | 365 KiB | — | 1/0/0/0/0/1/0 | — | [ ] pending |
| [x] | 112 | `mapcursorcord` | `MapCordCursor/42` | 1/7.22 KiB | 542 KiB | — | 0/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 113 | `MapSymbolSizeSlider` | `Map Symbol Size Slider/42` | 1/8.32 KiB | 162 KiB | — | 0/0/0/2/0/3/0 | — | [ ] pending |
| [x] | 114 | `MiniHealthPanel` | `MiniHealthPanel/42` | 4/59.0 KiB | 397 KiB | — | 5/0/8/0/0/102/0 | alloc | [ ] pending |
| [x] | 115 | `miniHealthPanelCjsTweaks` | `miniHealthPanelCjsTweaks/42` | 1/13.8 KiB | 2.39 MiB | — | 0/0/15/0/0/14/0 | — | [ ] pending |
| [x] | 116 | `ModernStatus` | `ModernStatus/42` | 54/1.22 MiB | 4.04 MiB | — | 15/4/11/117/1/508/2 | modData, alloc | [ ] pending |
| [x] | 117 | `ModLoadOrderSorter_b42` | `ModLoadOrderSorter_b42/42.0` | 5/55.3 KiB | 173 KiB | — | 0/0/0/2/10/35/0 | — | [ ] pending |
| [x] | 118 | `MoreDescriptionForTraits42` | `MoreDescriptionForTraits4166/42.0` | 4/70.1 KiB | 385 KiB | — | 3/0/0/0/3/2/0 | — | [ ] pending |
| [x] | 119 | `MoreItemInformation` | `MoreItemInformation/42.0` | 2/36.4 KiB | 74.6 KiB | — | 0/0/0/0/0/16/0 | — | [ ] pending |
| [x] | 120 | `MoreVarietyLoot` | `MoreVarietyLoot/42` | 1/4.29 KiB | 116 KiB | — | 0/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 121 | `MutiesContextMenuIcons` | `MutiesContextMenuIcons/common` | 0/— | 2.28 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 122 | `MutiesContextMenuIconsStorage42` | `MutiesContextMenuIconsStorage (1)/common` | 0/— | 89.7 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 123 | `MutiesContextMenuIconsExpanded42` | `MutiesContextMenuIconsExpanded (1)/common` | 7/5.05 KiB | 5.40 KiB | — | 0/0/0/0/1/0/0 | — | [ ] pending |
| [x] | 124 | `MutiesContextMenuIconsRedrawn42` | `MutiesContextMenuIconsRedrawn (1)/common` | 1/641 B | 956 B | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 125 | `NepMoreOnFloor` | `Nep More on Floor/42` | 1/497 B | 99.0 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 126 | `NepNearbyTraps` | `Nep Nearby Traps/42` | 1/1.34 KiB | 130 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 127 | `TrapManager` | `TrapManager/42.15` | 5/227 KiB | 3.45 MiB | — | 9/6/0/7/0/128/1 | alloc | [ ] pending |
| [x] | 128 | `OffroadGoBrrr` | `OffroadGoBrrr/42` | 1/12.2 KiB | 318 KiB | — | 5/3/2/0/0/0/0 | — | [ ] pending |
| [x] | 129 | `P4TidyUpMeister` | `P4TidyUpMeister/42` | 2/46.0 KiB | 263 KiB | — | 4/3/4/11/1/16/1 | — | [ ] pending |
| [x] | 130 | `PickupCorpse` | `PickupCorpse/42` | 3/9.41 KiB | 9.56 KiB | — | 7/4/4/14/0/14/5 | — | [ ] pending |
| [x] | 131 | `ProgressiveRandomZombiesB42` | `ProgressiveRandomZombies/42` | 3/26.9 KiB | 244 KiB | — | 4/3/0/17/0/1/10 | — | [ ] pending |
| [x] | 132 | `Project_Cook` | `Project_Cook/42` | 14/181 KiB | 1.01 MiB | — | 7/5/33/2/0/94/2 | inventory, alloc | [ ] pending |
| [x] | 133 | `projectCookCjsTweaks` | `projectCookCjsTweaks/42` | 1/5.19 KiB | 44.8 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 134 | `cjsProximityInventory` | `cjsProximityInventory/42` | 18/76.3 KiB | 176 KiB | — | 7/3/15/5/51/9/0 | requires>=20 | [ ] dedicated source review pending — proximity/inventory signal |
| [x] | 135 | `RebalancedYieldsButchering` | `rebalancedyieldsbutchering/42` | 5/70.9 KiB | 106 KiB | — | 1/0/4/15/1/231/5 | alloc | [ ] pending |
| [x] | 136 | `ReplaceBandage` | `ReplaceBandage/42.13` | 5/17.9 KiB | 310 KiB | — | 0/0/11/0/3/24/0 | — | [ ] pending |
| [x] | 137 | `RightClickWatchToSetAlarm` | `RightClickWatchToSetAlarm/42` | 1/2.71 KiB | 68.1 KiB | — | 2/0/0/0/0/5/0 | — | [ ] pending |
| [x] | 138 | `RUNE-EXP` | `Rune Exp/42` | 3/36.6 KiB | 387 KiB | — | 4/0/0/0/0/19/0 | — | [ ] pending |
| [x] | 139 | `SafeIndoorCampfire` | `Safe Indoor Campfire/42` | 2/695 B | 117 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 140 | `sandboxpresetsaver` | `SandboxPresetSaver/42.0` | 1/4.50 KiB | 377 KiB | — | 4/2/0/0/0/2/0 | — | [ ] pending |
| [x] | 141 | `SandboxSettings` | `B42SandboxOptions/42` | 1/2.24 KiB | 933 KiB | — | 2/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 142 | `b42SandboxOptionsCjsTweaks` | `b42SandboxOptionsCjsTweaks/42` | 1/300 B | 39.9 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 143 | `ShowFishAbundance` | `ShowFishAbundance/42` | 6/25.5 KiB | 185 KiB | — | 0/0/0/0/0/0/2 | — | [ ] pending |
| [x] | 144 | `SIMBA_TheySEEyou` | `SIMBA_TheySEEyou/42` | 2/24.6 KiB | 7.35 MiB | — | 9/5/0/30/0/9/2 | modData | [ ] pending |
| [x] | 145 | `BetterLockpickingContinued` | `BetterLockpickingContinued/42` | 23/121 KiB | 4.54 MiB | — | 13/2/32/69/0/139/33 | inventory, modData, alloc, world | [ ] pending |
| [x] | 146 | `betterLockpickingCjsTweaks` | `betterLockpickingCjsTweaks/42` | 1/3.88 KiB | 220 KiB | — | 3/0/0/2/0/0/0 | — | [ ] pending |
| [x] | 147 | `SimpleReadWhileWalking41` | `SimpleReadWhileWalking/42` | 2/15.7 KiB | 49.8 KiB | — | 4/0/4/0/0/11/1 | — | [ ] pending |
| [x] | 148 | `SmartHutch` | `SmartHutch/42.0` | 1/5.81 KiB | 312 KiB | — | 0/2/0/0/1/6/0 | — | [ ] pending |
| [x] | 149 | `Starman.Computer` | `Computer/common` | 22/88.9 KiB | 5.80 MiB | — | 8/5/5/44/0/37/46 | modData, world | [ ] pending |
| [x] | 150 | `StarvingZombies` | `starving-zombies/42.15` | 5/21.7 KiB | 52.7 KiB | — | 6/1/7/43/4/18/7 | modData | [ ] pending |
| [x] | 151 | `StrongerFurnitureBarricades` | `StrongerFurntitureBarricades/42` | 1/268 B | 1.77 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 152 | `survivingthroughseasons` | `SurvivingThroughSeasons/42.0` | 1/5.07 KiB | 516 KiB | — | 1/1/0/0/0/0/0 | — | [ ] pending |
| [x] | 153 | `SwapIt` | `SwapIt/42.0` | 4/8.05 KiB | 117 KiB | — | 1/0/5/0/2/6/0 | — | [ ] pending |
| [x] | 154 | `TchernoLib` | `TchernoLib/common` | 45/170 KiB | 178 KiB | — | 39/16/2/49/0/61/30 | events>=20, tick/update>=10, modData, alloc, world | [ ] pending |
| [x] | 155 | `TheShortcut` | `TheShortcut/42.12` | 19/288 KiB | 4.14 MiB | — | 19/9/16/0/0/81/5 | alloc | [ ] pending |
| [x] | 156 | `throw-your-bag-across` | `throw-your-bag-across/42` | 4/17.4 KiB | 96.8 KiB | — | 1/0/28/0/0/9/10 | inventory | [ ] pending |
| [x] | 157 | `timeToCook` | `TimeToCook/common` | 1/1.61 KiB | 21.7 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 158 | `twistonfirebetterfishing` | `TwisTonFire - Better Fishing/42.15` | 2/10.6 KiB | 1.35 MiB | — | 1/0/0/0/0/0/1 | — | [ ] pending |
| [x] | 159 | `twistorderlychaos` | `twistonfire - orderly chaos/42.20` | 10/62.2 KiB | 1.22 MiB | — | 14/5/61/37/0/9/19 | inventory, modData | [ ] pending |
| [x] | 160 | `orderlyChaosCjsTweaks` | `orderlyChaosCjsTweaks/42` | 3/4.88 KiB | 537 KiB | — | 5/2/3/4/0/0/4 | — | [ ] pending |
| [x] | 161 | `twisttrapping` | `TwisTonFire - Better Trapping/42.15` | 12/159 KiB | 1.41 MiB | — | 10/5/14/2/0/96/3 | alloc | [ ] pending |
| [x] | 162 | `cjsTrappingCompat` | `cjsTrappingCompat/42` | 3/16.5 KiB | 142 KiB | — | 1/0/6/0/0/3/3 | — | [ ] pending |
| [x] | 163 | `UnseasonalWeather` | `Unseasonal Weather/42` | 2/25.9 KiB | 171 KiB | — | 5/5/0/0/0/0/0 | — | [ ] pending |
| [x] | 164 | `vac_mod_b42_12` | `Carry More Animal/42` | 3/6.22 KiB | 163 KiB | — | 1/0/0/0/0/3/0 | — | [ ] pending |
| [x] | 165 | `vac_mod_b42_utils` | `Vac Mod Utils/42` | 3/43.9 KiB | 157 KiB | — | 26/7/3/2/0/10/6 | events>=20 | [ ] pending |
| [x] | 166 | `VehicleRecyclingB42` | `VehicleRecycling/42` | 4/18.6 KiB | 1.22 MiB | — | 0/0/9/0/0/5/4 | — | [ ] pending |
| [x] | 167 | `VestandOveralls` | `Wear overalls with vests/42` | 2/3.85 KiB | 2.94 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 168 | `WanderingZombiesWIP` | `wandering-zombies-wip/42.15` | 28/161 KiB | 242 KiB | — | 13/4/0/30/38/96/2 | modData, requires>=20, alloc | [x] high-priority deep pass — path/object churn; see findings §1 |
| [x] | 169 | `wanderingZombiesWipCjsTweaks` | `wanderingZombiesWipCjsTweaks/42` | 1/2.63 KiB | 36.8 KiB | — | 0/0/0/0/1/0/0 | — | [x] deep pass — finite wrapper; WZ interaction |
| [x] | 170 | `cjsModDiagnostics` | `cjsModDiagnostics/42` | 3/20.7 KiB | 60.2 KiB | — | 4/3/0/0/0/1/2 | — | [x] deep pass — bounded diagnostics; not a leak candidate |
| [x] | 171 | `WeightlessKeys42` | `weightlesskeys42/42` | 1/241 B | 6.30 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 172 | `XPBackstab` | `Yes' XP on Backstab/42` | 1/1.06 KiB | 485 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 173 | `MilitaryPonchosRELOADED` | `militaryponchosreloaded/42` | 2/52.1 KiB | 2.88 MiB | — | 0/0/0/0/0/634/0 | alloc | [ ] pending |
| [x] | 174 | `TacticalSlingReborn` | `Tactical Sling Reborn/42` | 12/41.6 KiB | 18.1 MiB | — | 3/0/0/0/0/147/0 | alloc | [ ] pending |
| [x] | 175 | `TwoWeaponsBcjs` | `cjsTwoWeaponsonBack/42` | 8/11.1 KiB | 733 KiB | — | 0/0/0/0/0/32/0 | — | [ ] pending |
| [x] | 176 | `3519629457` | `TearAllClothes/42` | 5/16.5 KiB | 78.8 KiB | — | 2/0/20/0/0/7/0 | — | [ ] pending |
| [x] | 177 | `tearAllClothingCjsTweaks` | `tearAllClothingCjsTweaks/42` | 1/3.79 KiB | 21.5 KiB | — | 1/0/3/0/0/2/0 | — | [ ] pending |
| [x] | 178 | `AirCond42` | `AirCond42/42` | 10/41.5 KiB | 6.64 MiB | — | 10/4/0/13/4/44/9 | — | [ ] pending |
| [x] | 179 | `AnimalsHighGroundChill` | `AnimalsCanChillAboveGroundLevel/42` | 1/1.85 KiB | 8.83 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 180 | `ArmoredVests` | `ArmoredVestsWORKSHOP/42` | 1/2.85 KiB | 318 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 181 | `B42RainsFirearmsAndGunPartsExpanded` | `B42 Rain's Firearms & Gun Parts Expanded/42` | 16/200 KiB | 11.2 MiB | — | 8/0/11/32/0/1801/0 | modData, alloc | [ ] pending |
| [x] | 182 | `B42RainsFirearmsAndGunPartsMoreCombos` | `Rain's Firearms & Gun Parts - More Combos/42` | 3/912 B | 606 KiB | — | 0/0/0/0/0/6/0 | — | [ ] pending |
| [x] | 183 | `B42Survival` | `B42Survival/42` | 2/3.43 KiB | 528 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 184 | `Bigsalt` | `Big Salt/42.0` | 1/2.81 KiB | 866 KiB | — | 0/0/0/0/0/2/0 | — | [ ] pending |
| [x] | 185 | `CasterPlus` | `Caster Plus/42` | 4/50.8 KiB | 9.94 MiB | 19.8 KiB | 0/0/0/6/0/478/0 | alloc | [ ] pending |
| [x] | 186 | `Ladders` | `Ladders/common` | 0/— | 50.1 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 187 | `CollapsibleLadders` | `collapsibleladder/42` | 2/9.74 KiB | 676 KiB | — | 2/0/6/0/0/4/0 | — | [ ] pending |
| [x] | 188 | `DrivingSkill` | `DrivingSkill [B42]/common` | 0/— | 2.97 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 189 | `ExtraBooks` | `ExtraBooks/42.0` | 2/77.9 KiB | 187 KiB | — | 0/0/0/0/0/870/0 | alloc | [ ] pending |
| [x] | 190 | `FeedThatAnimal` | `FeedThatAnimal/42` | 0/— | 61.7 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 191 | `Gelevator` | `gun's elevator/42.12` | 15/188 KiB | 3.22 MiB | 5.00 KiB | 22/15/4/362/0/123/225 | events>=20, tick/update>=10, modData, alloc, world | [ ] pending |
| [x] | 192 | `HephasStalkerPDA` | `HephasStalkerPDA/42` | 6/23.3 KiB | 1.44 MiB | — | 11/2/11/0/3/21/0 | — | [ ] pending |
| [x] | 193 | `hephasStalkerPdaCjsTweaks` | `hephasStalkerPdaCjsTweaks/42` | 1/3.93 KiB | 2.07 MiB | — | 2/0/1/0/0/0/0 | — | [ ] pending |
| [x] | 194 | `Ivmakk_MilkThemAll` | `MilkThemAll/42` | 18/133 KiB | 452 KiB | — | 3/3/18/0/68/43/0 | requires>=20 | [ ] pending |
| [x] | 195 | `JB_Fireflys` | `JB_Fireflys/42` | 4/17.3 KiB | 1.36 MiB | — | 11/7/0/0/3/21/2 | — | [ ] pending |
| [x] | 196 | `JetBrainsMono` | `JetBrainsMono/42` | 0/— | 5.71 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 197 | `SKITTLE_LongTermPreservation` | `modname/42.12` | 2/4.52 KiB | 236 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 198 | `LongTermPreservationExtended` | `LongTermPreservationExtended/42.12` | 0/— | 154 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 199 | `Makefruitinjar` | `B42Makefruitinjar/42` | 1/1.10 KiB | 477 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 200 | `manageContainers` | `ManageContainers/42` | 10/65.5 KiB | 653 KiB | — | 2/0/6/25/0/75/0 | modData, alloc | [ ] dedicated source review pending — inventory/container signal |
| [x] | 201 | `manageContainersCjsTweaks` | `manageContainersCjsTweaks/42` | 1/12.6 KiB | 105 KiB | — | 5/5/4/0/0/1/1 | — | [ ] dedicated source review pending — inventory/container interaction |
| [x] | 202 | `N&CsNarcotics` | `N&C's Narcotics/42` | 14/200 KiB | 28.0 MiB | 10.8 KiB | 26/17/0/618/0/9/0 | events>=20, tick/update>=10, modData | [ ] pending |
| [x] | 203 | `PivotMod` | `PivotMod/42` | 1/982 B | 111 KiB | — | 3/3/0/10/0/0/0 | — | [ ] pending |
| [x] | 204 | `Project_Cook_Pixel_Icon_Pack` | `Project_Cook_Pixel_Icon/42` | 0/— | 50.6 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 205 | `ProteinShakeCjs` | `cjsProteinShake/42` | 1/18.7 KiB | 904 KiB | — | 0/0/0/0/0/210/0 | alloc | [ ] pending |
| [x] | 206 | `RebalancedPropMoving` | `Rebalanced Prop Moving/42.0` | 1/196 KiB | 302 KiB | — | 1/0/31/47/0/77/113 | inventory, modData, alloc, world | [ ] pending |
| [x] | 207 | `RepairAnyClothes` | `RepairAnyClothes/42` | 1/902 B | 28.6 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 208 | `RiskyInspectWeapon` | `InspectWeapon/42.0` | 3/68.2 KiB | 1.33 MiB | — | 7/0/48/7/0/84/0 | inventory, alloc | [ ] pending |
| [x] | 209 | `herbalist` | `Herbalist/42` | 2/3.81 KiB | 1.61 MiB | — | 1/1/1/0/0/0/0 | — | [ ] pending |
| [x] | 210 | `SimpleOverhaulTraitsAndOccupations` | `SimpleOverhaulTraitsAndOccupations/42.15` | 21/205 KiB | 954 KiB | — | 75/50/0/162/0/1/0 | events>=20, tick/update>=10, modData | [ ] pending |
| [x] | 211 | `SimpleShortSpears` | `SimpleShortSpears/42` | 0/— | 345 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 212 | `StandardizedVehicleUpgrades3Core` | `StandardizedVehicleUpgrades3Core/42` | 4/230 KiB | 966 KiB | — | 2/0/3/87/0/1/1 | modData | [ ] pending |
| [x] | 213 | `StandardizedVehicleUpgrades3V` | `standardizedvehicleupgrades3vanilla/42` | 4/64.1 KiB | 11.5 MiB | — | 1/0/0/0/0/35/0 | — | [ ] pending |
| [x] | 214 | `TakeABathAndShowerNew` | `Take A Bath And Shower New/42.15` | 111/689 KiB | 34.2 MiB | 18.6 KiB | 58/19/44/125/282/276/133 | events>=20, tick/update>=10, inventory, modData, requires>=20, alloc, world | [ ] dedicated source review pending — update/UI signal |
| [x] | 215 | `TheOnlyCureCjs` | `cjsTheOnlyCure/42` | 46/271 KiB | 8.60 MiB | — | 37/13/24/37/126/93/13 | events>=20, tick/update>=10, modData, requires>=20, alloc | [ ] pending |
| [x] | 216 | `Vanilla_MRE_42` | `vanilla mre - main - b42/42` | 3/6.09 KiB | 2.26 MiB | — | 1/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 217 | `VanillaFoodsExpanded` | `Vanilla Foods Expanded/42.15` | 4/129 KiB | 97.0 MiB | — | 2/0/1/0/0/46/0 | — | [ ] pending |
| [x] | 218 | `w_betterwringing` | `W_BetterWringing/42` | 1/4.42 KiB | 15.6 KiB | — | 1/0/1/0/0/7/0 | — | [ ] pending |
| [x] | 219 | `PIP` | `Plysken Irrigation Pipes/42.1` | 14/99.8 KiB | 1.19 MiB | — | 17/11/22/24/0/32/71 | tick/update>=10, world | [ ] pending |
| [x] | 220 | `Willowbrook Bastion! (items part)` | `willowbrook bastion! (items part)/42` | 0/— | 17.3 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 221 | `AMMS_Standalone` | `AddMoreMapSymbols/42` | 1/11.9 KiB | 884 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 222 | `B42MoodleDescriptionsExpanded` | `[B42] Moodle Descriptions Expanded/42` | 0/— | 270 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 223 | `ChairBarricade` | `ChairBarricade/42.20` | 1/11.9 KiB | 72.2 KiB | — | 3/0/4/9/0/5/13 | — | [ ] pending |
| [x] | 224 | `item-checker` | `ItemChecker/42` | 1/4.01 KiB | 459 KiB | — | 2/0/0/0/0/3/0 | — | [ ] pending |
| [x] | 225 | `itemCheckerCjsTweaks` | `itemCheckerCjsTweaks/42` | 1/5.30 KiB | 450 KiB | — | 7/3/6/0/0/1/0 | — | [ ] pending |
| [x] | 226 | `cjsWanderingHorde` | `cjsWanderingHorde/42` | 3/52.0 KiB | 169 KiB | — | 2/1/0/20/0/21/4 | — | [x] deep pass — bounded active-horde table; low concern |
| [x] | 227 | `SaucedCarts` | `SaucedCarts/42` | 101/1.41 MiB | 6.46 MiB | — | 75/37/441/347/2/206/149 | events>=20, tick/update>=10, inventory, modData, alloc, world | [x] high-priority deep pass — shared-module/re-entrant load risk; see findings §3 |
| [x] | 228 | `saucedCartsCjsTweaks` | `saucedCartsCjsTweaks/42` | 20/363 KiB | 539 KiB | — | 27/6/106/100/2/47/33 | events>=20, inventory, modData, world | [x] high-priority deep pass — shared-module/re-entrant load risk; see findings §3 |
| [x] | 229 | `cjsFurnitureStorageBoost` | `cjsFurnitureStorageBoost/42` | 1/26.0 KiB | 138 KiB | — | 4/0/5/36/0/0/1 | modData | [ ] pending |
| [x] | 230 | `cjsSimpleBows` | `cjsSimpleBows/42` | 16/33.9 KiB | 20.2 MiB | — | 21/2/8/15/0/6/0 | events>=20 | [ ] pending |
| [x] | 231 | `hf_point_blank` | `HF_PointBlankMod/42` | 3/40.7 KiB | 2.46 MiB | — | 14/1/0/0/0/0/4 | — | [ ] pending |
| [x] | 232 | `TripleBackstabDamage` | `cjsBackstabDamage/42` | 1/15.3 KiB | 18.8 KiB | — | 2/0/0/6/0/0/0 | — | [ ] pending |
| [x] | 233 | `twistnimblexp` | `TwisTonFire - NimbleXP/42.18` | 2/14.7 KiB | 1008 KiB | — | 3/2/0/11/0/0/4 | — | [ ] pending |
| [x] | 234 | `AutoLoot` | `AutoLoot42/common` | 21/142 KiB | 271 KiB | — | 13/3/34/57/5/75/6 | inventory, modData, alloc | [ ] dedicated source review pending — inventory scan signal |
| [x] | 235 | `cjsStealthOverhaul` | `cjsStealthOverhaul/42` | 1/2.60 KiB | 33.9 KiB | — | 2/0/0/0/0/3/0 | — | [ ] pending |
| [x] | 236 | `cjsNightTorpor` | `cjsNightTorpor/42` | 0/— | 21.7 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 237 | `cjsFirearmDamageChanceFix` | `cjsFirearmDamageChanceFix/42` | 0/— | 53.3 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 238 | `cjsFirearmAimingOverhaul` | `cjsFirearmAimingOverhaul/42` | 0/— | 71.2 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 239 | `cjsQuickZoom` | `cjsQuickZoom/42` | 1/912 B | 132 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 240 | `cjsGarbageFire` | `cjsGarbageFire/42` | 4/25.3 KiB | 135 KiB | — | 4/2/12/13/0/5/13 | — | [ ] pending |
| [x] | 241 | `cjsArmorWearingSkill` | `cjsArmorWearingSkill/42` | 4/11.8 KiB | 83.6 KiB | — | 5/1/0/15/1/2/0 | — | [ ] pending |
| [x] | 242 | `cjsCorpseDragStamina` | `cjsCorpseDragStamina/42` | 1/3.37 KiB | 113 KiB | — | 3/1/0/0/0/0/0 | — | [ ] pending |
| [x] | 243 | `cjsContextMenuOrder` | `cjsContextMenuOrder/42` | 1/9.37 KiB | 48.9 KiB | — | 0/0/0/0/0/14/0 | — | [ ] pending |
| [x] | 244 | `cjsPkmnTradingCards` | `cjsPkmnTradingCards/42` | 6/52.7 KiB | 83.3 MiB | — | 1/0/14/0/1/8/0 | — | [ ] pending |
| [x] | 245 | `LBB42` | `legendarybackpack/42.15` | 2/13.0 KiB | 22.4 MiB | — | 2/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 246 | `LDB42` | `LegendaryDuffelbag/42.0` | 4/11.0 KiB | 4.59 MiB | — | 2/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 247 | `LSB42` | `LegendarySatchel/42.0` | 3/10.7 KiB | 2.76 MiB | — | 2/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 248 | `LFB42` | `legendaryfannypack/42.15` | 4/16.4 KiB | 1.89 MiB | — | 2/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 249 | `cjsZombiesCantHide` | `cjsZombiesCantHide/42` | 2/14.7 KiB | 1.63 MiB | — | 5/1/0/0/1/0/7 | — | [ ] pending |
| [x] | 250 | `cjsEfficiencySkillMod` | `cjsEfficiencySkillMod/42` | 9/37.6 KiB | 208 KiB | — | 7/0/4/6/1/20/0 | — | [ ] pending |
| [x] | 251 | `SafehouseInventory` | `SafehouseInventory/42` | 12/154 KiB | 269 KiB | — | 13/4/43/9/2/40/20 | inventory | [ ] pending |
| [x] | 252 | `NavSysDemo` | `MinimapNavigation/42` | 1/10.8 KiB | 465 KiB | — | 2/1/0/0/0/6/0 | — | [ ] pending |
| [x] | 253 | `cjsFastTravelWaypoints` | `cjsFastTravelWaypoints/42` | 4/80.3 KiB | 90.4 KiB | — | 10/3/2/10/0/18/31 | world | [ ] pending |
| [x] | 254 | `cjsMultiCorpseTrash` | `cjsMultiCorpseTrash/42` | 1/46.2 KiB | 155 KiB | — | 2/1/9/0/0/14/21 | — | [ ] pending |
| [x] | 255 | `cjsAutoForageWalkTo` | `cjsAutoForageWalkTo/42` | 1/8.88 KiB | 48.5 KiB | — | 1/0/3/0/0/3/2 | — | [ ] pending |
| [x] | 256 | `cjsShortBladeTweaks` | `cjsShortBladeTweaks/42` | 1/6.75 KiB | 152 KiB | — | 7/0/4/0/0/1/0 | — | [ ] pending |
| [x] | 257 | `cjsLegendaryBagsRareLoot` | `cjsLegendaryBagsRareLoot/42` | 2/12.3 KiB | 141 KiB | — | 4/0/1/0/0/3/0 | — | [ ] pending |
| [x] | 258 | `ATA_Bus` | `ATA_Bus/common` | 6/26.7 KiB | 4.73 MiB | — | 0/0/1/0/0/37/0 | — | [ ] pending |
| [x] | 259 | `KI5campers` | `KI5campers/42.0` | 9/23.8 KiB | 8.57 MiB | — | 0/0/0/5/1/10/0 | — | [ ] pending |
| [x] | 260 | `DJG_BoundMaterials` | `DJG_BoundMaterials/42` | 1/6.89 KiB | 1.84 MiB | — | 0/0/1/8/0/2/0 | — | [ ] pending |
| [x] | 261 | `NepEasyDistro` | `Nep Easy Distributions/42` | 1/4.30 KiB | 97.0 KiB | — | 0/0/0/0/0/3/0 | — | [ ] pending |
| [x] | 262 | `MorePlushies` | `MorePlushies/42` | 7/43.5 KiB | 22.5 MiB | — | 4/0/4/1/1/12/0 | — | [ ] pending |
| [x] | 263 | `drivestraight` | `No more wiggly Vehicle/42.0` | 2/5.03 KiB | 2.83 MiB | — | 3/1/0/0/0/1/0 | — | [ ] pending |
| [x] | 264 | `RVInteriorExpansion` | `rvupdate/42` | 1/177 KiB | 68.8 MiB | 68.5 MiB | 75/0/0/0/0/1/0 | map>10MiB, events>=20 | [ ] stack review pending — map/vehicle-interior interaction |
| [x] | 265 | `RVInteriorExpansionPart2` | `rvupdate2/42` | 1/27.2 KiB | 17.2 MiB | 17.1 MiB | 11/0/0/0/0/1/0 | map>10MiB | [ ] stack review pending — map/vehicle-interior interaction |
| [x] | 266 | `SomewhatWater` | `SomewhatWater/42` | 0/— | 156 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 267 | `StopJumpingOffStairs` | `StopJumpingOffStairs/42` | 1/1.68 KiB | 83.6 KiB | — | 1/1/0/0/0/0/1 | — | [ ] pending |
| [x] | 268 | `TacHold Complete` | `TacHold/42` | 4/15.4 KiB | 3.28 MiB | — | 6/2/0/6/0/11/0 | — | [ ] pending |
| [x] | 269 | `Video_Game_Consoles` | `Video Game Consoles/42` | 2/14.2 KiB | 4.04 MiB | — | 2/0/0/0/0/3/3 | — | [ ] pending |
| [x] | 270 | `rSemiTruck` | `rSemiTruck/42` | 72/525 KiB | 74.4 MiB | — | 52/24/117/164/0/144/132 | events>=20, tick/update>=10, inventory, modData, alloc, world | [ ] pending |
| [x] | 271 | `w900SemiTruckCjsTweaks` | `w900SemiTruckCjsTweaks/42` | 1/730 B | 332 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 272 | `rvInteriorsCjsPatch` | `rvInteriorsCjsPatch/42` | 3/6.73 KiB | 17.8 KiB | — | 6/3/0/13/1/2/3 | — | [ ] pending |
| [x] | 273 | `Kposter` | `Korkuluk's Poster Tube/42` | 5/18.1 KiB | 776 KiB | — | 3/0/1/0/1/10/4 | — | [ ] pending |
| [x] | 274 | `Gooner` | `Korkuluk's Gooner Poster Tiles NSFW/42` | 2/4.14 KiB | 28.9 MiB | 30.9 KiB | 3/0/3/0/0/0/0 | — | [ ] pending |
| [x] | 275 | `Delishious` | `Korkuluk's Delishious Poster Tiles NSFW/42` | 1/543 B | 37.0 MiB | 42.3 KiB | 2/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 276 | `HBVCEFb42` | `Hot_Brass_Visible_Casing_Ejection_Framework/42` | 8/91.9 KiB | 5.26 MiB | — | 9/1/7/14/10/5/11 | — | [ ] pending |
| [x] | 277 | `ReactiveSoundEvents` | `ReactiveSoundEvents/42` | 3/22.2 KiB | 14.7 MiB | — | 3/2/0/39/1/11/1 | modData | [ ] pending |
| [x] | 278 | `ProjectArcade` | `ProjectArcade/42.15` | 29/234 KiB | 127 MiB | 512 KiB | 29/2/17/16/2/531/51 | payload>100MiB, events>=20, alloc, world | [ ] pending |
| [x] | 279 | `GasMaskGlasses` | `GasMaskAndGlasses/42` | 1/4.73 KiB | 97.7 KiB | — | 3/0/1/7/0/1/0 | — | [ ] pending |
| [x] | 280 | `cjsWeaponConditionMerge` | `cjsWeaponConditionMerge/42` | 5/55.1 KiB | 1.07 MiB | — | 10/4/11/17/0/7/0 | — | [ ] pending |
| [x] | 281 | `InteractiveTailoring` | `InteractiveTailoring/common` | 5/111 KiB | 236 KiB | — | 0/0/6/9/0/24/0 | — | [ ] pending |
| [x] | 282 | `interactiveTailoringCjsTweaks` | `interactiveTailoringCjsTweaks/42` | 2/13.0 KiB | 60.6 KiB | — | 0/0/0/4/0/1/0 | — | [ ] pending |
| [x] | 283 | `ShouldersWatchSlots` | `ShouldersWatchSlots/42.12` | 2/6.77 KiB | 34.3 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 284 | `UndeadSurvivor42` | `Undead Survivor/42` | 11/20.4 KiB | 7.86 MiB | — | 3/0/12/0/0/17/1 | — | [ ] pending |
| [x] | 285 | `undeadSurvivorCjsTweaks` | `undeadSurvivorCjsTweaks/42` | 1/857 B | 40.5 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 286 | `VorpallySauced` | `VorpallySauced/42` | 103/1.58 MiB | 3.98 MiB | — | 47/25/82/651/0/178/10 | events>=20, tick/update>=10, inventory, modData, alloc | [x] high-priority deep pass — per-weapon runtime retention candidate; see findings §2 |
| [x] | 287 | `cjsNoWeaponHeadCondition` | `cjsNoWeaponHeadCondition/42` | 3/14.7 KiB | 1.03 MiB | — | 1/0/3/3/0/1/0 | — | [ ] pending |
| [x] | 288 | `cjsSpecialLootSpawnsCompat` | `cjsSpecialLootSpawnsCompat/42` | 1/2.60 KiB | 128 KiB | — | 0/0/2/0/0/0/0 | — | [ ] pending |
| [x] | 289 | `A_SlowerSprinters_30` | `A_SlowerSprinters - Sprinters -30%/42` | 0/— | 140 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 290 | `TombWardrobeALTVanilla` | `Tomb's Wardrobe - Alternative - Vanilla/42.15` | 2/208 KiB | 57.6 MiB | — | 0/0/0/0/0/2429/0 | alloc | [ ] pending |
| [x] | 291 | `DBD_NearbyAnimals` | `DBD_NearbyAnimals/42` | 1/77.9 KiB | 202 KiB | — | 9/6/0/14/0/12/4 | — | [ ] pending |
| [x] | 292 | `ItemInspectionUI` | `ItemInspectionUI/42` | 59/341 KiB | 1.45 MiB | — | 4/4/0/0/1/31/0 | — | [ ] pending |
| [x] | 293 | `StarWarsEntirePrequelTrilogyonvhs` | `StarWarsPrequelsVHS/42` | 2/545 KiB | 1.28 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 294 | `NepHighBeams` | `Nep High Beams/42` | 1/11.8 KiB | 44.4 KiB | — | 5/0/0/7/0/0/0 | — | [ ] pending |
| [x] | 295 | `BuildableGarageDoors` | `buildable-garage-doors/common` | 4/9.89 KiB | 86.4 KiB | — | 5/0/0/9/0/1/4 | — | [ ] pending |
| [x] | 296 | `2VCESSPONGIESEXPANSION` | `2 - Spongies Clothing Expansion/42` | 3/16.5 KiB | 8.28 MiB | — | 0/0/3/1/0/16/0 | — | [ ] pending |
| [x] | 297 | `cjsFrozenFoodRecipes` | `cjsFrozenFoodRecipes/42` | 1/3.90 KiB | 25.2 KiB | — | 2/0/1/0/0/0/0 | — | [ ] pending |
| [x] | 298 | `cjsZombieRestore` | `cjsZombieRestore/42` | 1/26.3 KiB | 135 KiB | — | 2/4/0/1/0/1/6 | — | [ ] pending |
| [x] | 299 | `cjsZombieCountGuard` | `cjsZombieCountGuard/42` | 1/28.9 KiB | 142 KiB | — | 8/10/0/8/0/2/5 | tick/update>=10 | [ ] pending |
| [x] | 300 | `cjsB42BodyLocationCompat` | `cjsB42BodyLocationCompat/42` | 2/10.3 KiB | 136 KiB | — | 10/5/0/0/0/0/0 | — | [ ] pending |
| [x] | 301 | `Proper_Infected_Wounds_b42` | `Proper Infected Wounds [B42]/42.15` | 1/3.16 KiB | 239 KiB | — | 1/1/0/0/0/0/0 | — | [ ] pending |
| [x] | 302 | `PainSense` | `PainSense/42` | 1/7.92 KiB | 54.7 MiB | — | 4/4/0/0/0/0/0 | — | [ ] pending |
| [x] | 303 | `cjsB42TranslationCompat` | `cjsB42TranslationCompat/42` | 0/— | 1.48 MiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 304 | `cjsSprinterProximitySounds` | `cjsSprinterProximitySounds/42` | 1/6.89 KiB | 1.53 MiB | — | 3/1/0/0/0/2/3 | — | [ ] pending |
| [x] | 305 | `cjsSprintCancelAttacks` | `cjsSprintCancelAttacks/42` | 1/1.38 KiB | 127 KiB | — | 1/1/0/0/0/1/0 | — | [ ] pending |
| [x] | 306 | `CompanionDogs` | `CompanionDogs/42` | 35/1.09 MiB | 14.2 MiB | — | 37/46/73/35/0/88/116 | events>=20, tick/update>=10, inventory, modData, alloc, world | [~] triage pass — many update loops and caches; controlled test pending |
| [x] | 307 | `cjsCompanionDogsCombatTweaks` | `cjsCompanionDogsCombatTweaks/42` | 4/52.9 KiB | 179 KiB | — | 7/2/1/0/0/0/4 | — | [ ] stack review pending — CompanionDogs interaction |
| [x] | 308 | `CompanionDogsRottweiler` | `CompanionDogsRottweiler/42` | 4/12.8 KiB | 2.66 MiB | — | 2/0/0/0/0/0/0 | — | [ ] stack review pending — CompanionDogs interaction |
| [x] | 309 | `twisttreebugfix` | `TwisTonFire - Tree Drop Rebalance/42` | 1/10.2 KiB | 1.29 MiB | — | 0/0/0/0/0/0/1 | — | [ ] pending |
| [x] | 310 | `Roccos_Tiles` | `Rocco_Tiles/42` | 4/27.4 KiB | 19.8 MiB | 298 KiB | 0/0/6/0/0/4/3 | — | [ ] pending |
| [x] | 311 | `Roccos_Tiles_Buildable` | `Roccos_Tiles_Buildable/42` | 2/6.61 KiB | 662 KiB | — | 1/1/0/10/0/0/4 | — | [ ] pending |
| [x] | 312 | `dawn_town` | `DawnTown/42` | 3/4.15 KiB | 2.28 MiB | 2.14 MiB | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 313 | `dawnTownCjsTweaks` | `dawnTownCjsTweaks/42` | 2/3.06 KiB | 153 KiB | — | 2/0/1/0/0/1/2 | — | [ ] pending |
| [x] | 314 | `HavenFall` | `HavenFall/42` | 5/48.9 KiB | 43.2 MiB | 10.0 MiB | 0/0/0/0/0/0/0 | map>10MiB | [ ] pending |
| [x] | 315 | `havenFallCjsTweaks` | `havenFallCjsTweaks/42` | 2/1.65 KiB | 151 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 316 | `Maplewood` | `Maplewood/42` | 6/31.1 KiB | 2.72 MiB | 2.33 MiB | 1/0/0/0/0/4/0 | — | [ ] pending |
| [x] | 317 | `maplewoodCjsTweaks` | `maplewoodCjsTweaks/42` | 1/1.10 KiB | 151 KiB | — | 1/0/2/0/0/0/0 | — | [ ] pending |
| [x] | 318 | `PertsPartyTiles` | `Perts Party Tiles/42` | 4/19.3 KiB | 83.0 MiB | 237 KiB | 0/0/0/0/0/1/0 | — | [ ] pending |
| [x] | 319 | `melos_tiles_for_miles_pack` | `Melos Tiles for Miles/42` | 3/214 KiB | 784 MiB | 7.20 MiB | 0/0/0/0/0/1/0 | payload>100MiB | [ ] pending |
| [x] | 320 | `Project_Seasons_B42` | `Project Seasons/42` | 17/179 KiB | 3.32 MiB | — | 176/17/4/0/3/7/38 | events>=20, tick/update>=10, world | [ ] pending |
| [x] | 321 | `UnofficialMappersCommunityTilePack` | `CommunityTilePack/42` | 7/59.7 KiB | 112 MiB | 813 KiB | 0/0/0/0/0/1/0 | payload>100MiB | [ ] pending |
| [x] | 322 | `Erikas_Tiles` | `Erikas Tiles/42.20` | 5/28.2 KiB | 139 MiB | 1.53 MiB | 2/0/0/0/0/2/0 | payload>100MiB | [ ] pending |
| [x] | 323 | `BlackpineCounty` | `Blackpine County/42.0` | 2/67.4 KiB | 38.3 MiB | 38.0 MiB | 0/0/0/0/0/0/0 | map>10MiB | [ ] pending |
| [x] | 324 | `blackpineCountyCjsTweaks` | `blackpineCountyCjsTweaks/42` | 4/74.5 KiB | 38.2 MiB | 38.0 MiB | 3/0/0/5/0/1/4 | map>10MiB | [ ] pending |
| [x] | 325 | `WILDSTEEL` | `WILDSTEEL/42.0` | 2/10.6 KiB | 3.38 MiB | 2.82 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 326 | `wildsteelCjsTweaks` | `wildsteelCjsTweaks/42` | 4/13.9 KiB | 2.97 MiB | 2.82 MiB | 1/0/0/0/0/0/1 | — | [ ] pending |
| [x] | 327 | `LiuDing_Tiles` | `LiuDing_Tiles/42` | 2/6.51 KiB | 17.7 MiB | 111 KiB | 6/4/0/0/0/1/1 | — | [ ] pending |
| [x] | 328 | `liuDingTilesCjsTweaks` | `liuDingTilesCjsTweaks/42` | 1/4.52 KiB | 154 KiB | — | 6/4/0/0/0/1/1 | — | [ ] pending |
| [x] | 329 | `Begonia_Town` | `Begonia_Town/42` | 2/26.8 KiB | 6.34 MiB | 6.20 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 330 | `begoniaTownCjsTweaks` | `begoniaTownCjsTweaks/42` | 4/63.5 KiB | 6.38 MiB | 6.23 MiB | 3/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 331 | `Cathaya Valley 2.0 B42 version` | `Cathaya Valley 2.0/42` | 9/37.7 KiB | 9.92 MiB | 4.00 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 332 | `cathayaValleyCjsTweaks` | `cathayaValleyCjsTweaks/42` | 2/29.2 KiB | 4.09 MiB | 3.96 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 333 | `littletown` | `LittleTown/42` | 2/17.9 KiB | 2.21 MiB | 2.05 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 334 | `littleTownCjsTweaks` | `littleTownCjsTweaks/42` | 3/29.1 KiB | 2.14 MiB | 2.05 MiB | 1/0/0/0/0/1/4 | — | [ ] pending |
| [x] | 335 | `rustbury_2026_b42` | `RustBury/42` | 2/9.13 KiB | 2.79 MiB | 2.47 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 336 | `rustBuryCjsTweaks` | `rustBuryCjsTweaks/42` | 2/13.8 KiB | 2.63 MiB | 2.47 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 337 | `fairhavenmap` | `Fairhaven/42` | 2/19.6 KiB | 2.25 MiB | 2.08 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 338 | `fairhavenCjsTweaks` | `fairhavenCjsTweaks/42` | 3/20.8 KiB | 2.12 MiB | 2.08 MiB | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 339 | `RaccoonCityB42` | `RaccoonCityB42/42` | 30/259 KiB | 112 MiB | 8.66 MiB | 20/4/17/134/0/57/21 | payload>100MiB, events>=20, modData, alloc | [ ] pending |
| [x] | 340 | `raccoonCityCjsTweaks` | `raccoonCityCjsTweaks/42.20` | 8/128 KiB | 8.38 MiB | 8.31 MiB | 18/13/3/6/0/3/0 | tick/update>=10 | [ ] pending |
| [x] | 341 | `EndlessHarvest` | `Endless Harvest/42` | 1/5.25 KiB | 3.08 MiB | — | 4/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 342 | `Low-Tech Reservoir Planter` | `LowTechHydro/42` | 9/55.2 KiB | 702 KiB | 290 B | 13/7/8/12/0/7/22 | — | [ ] pending |
| [x] | 343 | `lowTechReservoirPlanterCjsTweaks` | `lowTechReservoirPlanterCjsTweaks/42.20` | 0/— | 144 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 344 | `PSR` | `Plysken Solar Revolution/42.1` | 35/293 KiB | 3.59 MiB | 2.02 KiB | 28/15/31/102/6/129/109 | events>=20, tick/update>=10, inventory, modData, alloc, world | [ ] pending |
| [x] | 345 | `cjsRollingBlackouts` | `cjsRollingBlackouts/42` | 3/28.2 KiB | 44.0 KiB | — | 5/1/0/0/0/0/2 | — | [ ] pending |
| [x] | 346 | `UniversalTranslationCompat` | `UniversalTranslationCompat/42` | 3/30.3 KiB | 30.8 KiB | — | 3/2/5/0/0/1/0 | — | [ ] pending |
| [x] | 347 | `Obvious_Skill_Tapes` | `Obvious_Skill_Tapes/42` | 1/3.64 KiB | 8.22 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 348 | `CutThatTree` | `CutThatTree/42` | 6/59.9 KiB | 9.91 MiB | — | 5/0/1/12/0/14/9 | — | [ ] pending |
| [x] | 349 | `K12BombsExpanded` | `BombsExpanded/42` | 8/22.8 KiB | 111 KiB | — | 6/0/8/0/0/38/3 | — | [ ] pending |
| [x] | 350 | `bombsExpandedCjsTweaks` | `bombsExpandedCjsTweaks/42` | 0/— | 64.4 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 351 | `FightZ` | `FightZ/42` | 7/144 KiB | 500 KiB | — | 12/4/1/138/1/11/16 | modData | [ ] pending |
| [x] | 352 | `fistsOfSurvivalCjsTweaks` | `fistsOfSurvivalCjsTweaks/42` | 3/7.26 KiB | 125 KiB | — | 4/2/0/4/0/2/0 | — | [ ] pending |
| [x] | 353 | `SawAllLogsDropPlanks` | `Saw All Logs Drop Planks/42` | 4/23.7 KiB | 546 KiB | — | 1/0/30/0/0/3/2 | inventory | [ ] pending |
| [x] | 354 | `Tempo_PerfKit` | `Tempo_PerfKit/42` | 9/58.1 KiB | 284 KiB | — | 17/26/0/0/0/0/6 | tick/update>=10 | [ ] pending |
| [x] | 355 | `AutoFFWalkTo` | `AutoFFWalkTo/42.15` | 2/4.55 KiB | 12.3 KiB | — | 1/1/0/0/0/0/0 | — | [ ] pending |
| [x] | 356 | `cjsAutoFFWalkToDangerAwarenessCompat` | `cjsAutoFFWalkToDangerAwarenessCompat/42` | 1/1.58 KiB | 41.2 KiB | — | 1/1/0/0/0/0/0 | — | [ ] pending |
| [x] | 357 | `BuildingQueue` | `BuildingQueue/42` | 4/43.9 KiB | 208 KiB | — | 6/1/5/0/0/15/4 | — | [ ] pending |
| [x] | 358 | `cjsTempoMoreItemInfoCompat` | `cjsTempoMoreItemInfoCompat/42` | 1/4.32 KiB | 4.59 KiB | — | 3/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 359 | `EffortlessTowing` | `towing/42` | 3/1.38 KiB | 139 KiB | — | 2/2/0/0/2/1/0 | — | [ ] pending |
| [x] | 360 | `effortlessTowingCjsTweaks` | `effortlessTowingCjsTweaks/42` | 1/1.73 KiB | 138 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 361 | `TopplingZombies` | `toppling-zombies/42.0` | 1/3.29 KiB | 32.0 KiB | — | 1/0/0/0/0/0/2 | — | [ ] pending |
| [x] | 362 | `topplingZombiesCjsTweaks` | `topplingZombiesCjsTweaks/42` | 3/23.1 KiB | 52.1 KiB | — | 2/0/0/28/2/1/26 | modData, world | [ ] pending |
| [x] | 363 | `EURY_TRANSMOG` | `Better Dressed/42.15` | 30/233 KiB | 10.4 MiB | — | 21/5/19/23/9/83/5 | events>=20, alloc | [ ] pending |
| [x] | 364 | `betterDressedCjsTweaks` | `betterDressedCjsTweaks/42` | 2/6.38 KiB | 32.6 KiB | — | 1/0/3/1/0/0/0 | — | [ ] pending |
| [x] | 365 | `UsefulPauseScreen` | `UsefulPauseScreen/42` | 1/76.0 KiB | 181 KiB | — | 4/0/0/4/0/2/1 | — | [ ] pending |
| [x] | 366 | `BetterCarving` | `BetterCarving/42.17` | 11/55.0 KiB | 129 KiB | — | 4/0/6/0/0/7/0 | — | [ ] pending |
| [x] | 367 | `betterCarvingCjsTweaks` | `betterCarvingCjsTweaks/42` | 4/30.6 KiB | 35.9 KiB | — | 4/0/2/0/0/6/0 | — | [ ] pending |
| [x] | 368 | `cjsMoveableWashers` | `cjsMoveableWashers/42` | 1/1.08 KiB | 110 KiB | — | 2/0/0/4/0/0/1 | — | [ ] pending |
| [x] | 369 | `LTWB42` | `LegendaryTacticalWeapons/42.15` | 8/38.1 KiB | 33.5 MiB | — | 3/0/11/0/0/7/0 | — | [ ] pending |
| [x] | 370 | `legendaryTacticalWeaponsCjsTweaks` | `legendaryTacticalWeaponsCjsTweaks/42` | 6/15.3 KiB | 181 KiB | — | 8/0/5/1/0/2/1 | — | [ ] pending |
| [x] | 371 | `OCsPacking` | `OCsPacking/42.15` | 2/4.96 KiB | 201 KiB | — | 1/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 372 | `universalBoxing` | `universalBoxing/42` | 10/104 KiB | 128 KiB | — | 16/5/72/41/0/14/13 | inventory, modData | [ ] pending |
| [x] | 373 | `cjsBuildTweaks` | `cjsBuildTweaks/42` | 0/— | 1.76 KiB | — | 0/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 374 | `ChevalDeFriseFix` | `ChevalDeFrise/42.15` | 2/4.34 KiB | 190 KiB | 1.64 KiB | 2/1/0/16/0/0/4 | — | [ ] pending |
| [x] | 375 | `chevalDeFriseCjsTweaks` | `chevalDeFriseCjsTweaks/42` | 1/2.95 KiB | 72.5 KiB | — | 2/1/0/6/0/0/4 | — | [ ] pending |
| [x] | 376 | `cjsHoverFavorite` | `cjsHoverFavorite/42` | 1/2.89 KiB | 42.5 KiB | — | 2/0/0/0/0/1/0 | — | [ ] pending |
| [x] | 377 | `cjsNonDebugLuaConsole` | `cjsNonDebugLuaConsole/42` | 1/2.19 KiB | 334 KiB | — | 3/0/0/0/0/0/0 | — | [ ] pending |
| [x] | 378 | `cjsWakefulTraitFix` | `cjsWakefulTraitFix/42` | 1/1.22 KiB | 127 KiB | — | 0/0/0/0/1/0/0 | — | [ ] pending |
| [x] | 379 | `cjsDamageNumbers` | `cjsDamageNumbers/42` | 1/5.21 KiB | 1.70 MiB | — | 2/0/0/0/0/8/0 | — | [ ] pending |
| [x] | 380 | `ItemArrange` | `ItemArrange/42.19` | 5/122 KiB | 239 KiB | — | 3/0/0/0/0/4/8 | — | [ ] pending |
| [x] | 381 | `cjsHideUnwantedItems` | `cjsHideUnwantedItems/42.20` | 1/6.70 KiB | 76.5 KiB | — | 3/2/0/0/0/8/0 | — | [ ] pending |

## Review notes

- `[x]` in `Done` means the row has complete static coverage and a selected live source, not that the mod is cleared.
- `[~]` and `[ ]` in `Deep review` are deliberately separate from static coverage. A pending row still has per-mod source metrics above.
- The live game was already running during this pass. Do not change the load list or live mod files until a copied-save A/B test is planned and the current session is safe to close.
