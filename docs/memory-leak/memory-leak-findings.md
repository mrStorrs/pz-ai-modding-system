# Project Zomboid B42.20 memory-pressure findings

Status: living investigation ledger  
Last reviewed: 2026-08-11  
Build: Project Zomboid B42.20.0 on Linux

This report is deliberately evidence-first. It records potential causes and the
tests still needed to prove or reject them; it does not identify a single guilty
mod yet.

## Current assessment

The active load is 381 mods. The available runtime evidence shows severe resident
memory pressure, but not a Java `OutOfMemoryError` and not enough evidence to
attribute the whole increase to one mod.

The leading candidates are:

1. **Wandering Zombies WIP**, together with `wanderingZombiesWipCjsTweaks` and
   the path diagnostics wrapper. It performs global zombie-update interception,
   per-zombie Lua object allocation, an `OnTick` linked-list pass, horde scans,
   and path requests that can target unloaded/out-of-cell positions. The runtime
   counters show substantial path-request activity even when the active WZ list
   is currently empty.
2. **VorpallySauced**. Its per-weapon runtime table is keyed by weapon ID and is
   created lazily, but the live source has reset logic without an eviction path
   for discarded weapon IDs. That is a concrete long-session retention candidate.
3. **SaucedCarts plus `saucedCartsCjsTweaks`**. Both are active and expose the
   same `SaucedCarts/*` module namespace. The log reports recursive requires while
   the tweak payload also contains a fork of the core modules. This is primarily
   a load-order/re-entrant-initialization defect candidate; it becomes a memory
   risk if initialization installs duplicate handlers or retains old closures.
4. **Large map/content payloads**, especially `PIE42`. These are a credible
   baseline memory load, not proof of a leak. The selected active payloads contain
   about 4.95 GB of files, including a 1.71 GB map-asset proxy; `PIE42` alone is
   about 1.26 GB of payload and a 1.26 GB map-asset proxy.

Secondary activity candidates are `CompanionDogs` and its companion modules,
`DWAP`, `B42_PZLinux`, `CleanUI`, `TakeABathAndShowerNew`, `AutoLoot`, container/
proximity inventory mods, and the RV interior stack. They have substantial
event/UI/update or persistent-state activity, but the current evidence does not
prove that any one of them retains memory indefinitely.

## Runtime evidence

| Evidence | Observation | Interpretation |
| --- | --- | --- |
| Current active load | `default.txt` contains 381 entries; `console.txt` line 103 reports `loadMods(381 mods)` | This is the authoritative checklist source for the current run. |
| Previous diagnostic run | 48 samples from 2026-08-09 19:42:30 to 20:06:10; RSS rose from 4,704 KiB to a peak of 31,566,560 KiB (~30.1 GiB) | Severe growth/pressure. The first sample is process startup, so this is not by itself a Lua-leak measurement. |
| Peak host pressure | At the peak sample, host available memory was 6,151,620 KiB and free swap was 172 KiB | The system was close to exhausting practical memory. |
| Native-memory snapshot | NMT reported total reserved 203,237,006 KB and committed 11,543,718 KB; Java heap committed 10,924,032 KB | ZGC address-space reservation is not the same as resident memory. RSS includes more than Java heap. |
| Current process | PID 1975090, about 1 hour old at the last sample, RSS 32,014,712 KiB (~30.5 GiB); `jcmd GC.heap_info`: ZGC used 9,890M, capacity 11,674M, max 12,288M | The current run remains resident-heavy while the Java heap is below its maximum. |

The running game was already present when this investigation began. No launch,
mod-list mutation, live-mod mutation, or process termination was performed.

## Priority findings

### 1. Wandering Zombies WIP: pathing and object-churn candidate — high

Active IDs: `WanderingZombiesWIP`, `wanderingZombiesWipCjsTweaks`, and
`cjsModDiagnostics`.

Source evidence in the selected `WanderingZombiesWIP` payload:

- `media/lua/client/RYUKU_WanderingZombies.lua:8-24` lazily creates a global
  `WZLinkedList`, allocates `WZZombie:new(zombie)` for each newly observed
  zombie, and registers `Events.OnZombieUpdate`.
- The same file at `:65-113` runs the list and horde processing from
  `Events.OnTick`, with one-zombie-per-second scaling and removal only after the
  object becomes invalid.
- `media/lua/shared/RYUKU_WanderingZombies_ZombieBase.lua:50-58` stores the
  engine zombie reference in every Lua wrapper. The file explicitly says at
  `:18` that the wrapper should probably be pooled.
- `...ZombieBase.lua:316-368` scans Z levels and can add missing squares to an
  out-of-cell path request. This is a pressure/CPU risk when the world has many
  unloaded targets.
- `media/lua/shared/RYUKU_WanderingZombies_LinkedList.lua:143-180` removes a
  link from the circular list but does not clear the removed link's `_ref`,
  `_list`, `_next`, or `_prev` fields. Most callers clear their own link fields,
  so this is an edge-case retention smell rather than proof of a leak. It should
  be checked with a long run that repeatedly creates and invalidates zombies.

Runtime evidence from the current debug log:

- The latest heartbeat in `Logs/2026-08-11_10-55_DebugLog.txt` reports
  `requests=6029`, `rejected=1916`, `suspicious=3089`,
  `last_unloaded_candidates=2`, `wz_zombies=270`, and `wz_hordes=6`;
  the same line reports `completed=6029` and `warnings_suppressed=2651`.
- Earlier in this run the counters were much lower, including a heartbeat with
  `requests=1840`, `rejected=1259`, and an empty WZ list. A separate earlier
  run recorded 13,261 requests, 79 WZ zombies, 7 hordes, and 5,928
  suspicious/rejected-path diagnostics.

`wanderingZombiesWipCjsTweaks` wraps `WZZombieBase.pathTo`, but its state is a
small finite set of counters and its log is throttled. It is an interaction and
loadout component, not an independently demonstrated leak. `cjsModDiagnostics`
also has a bounded 16-entry event ring and throttled counters; it is measuring the
WZ behavior, not retaining an unbounded diagnostic history.

**Next proof test:** hold the save and map load constant, run a copied loadout
with the WZ pair disabled while retaining diagnostics where possible, and compare
RSS slope, post-GC heap, path-request counters, and the number of active wrappers.

### 2. VorpallySauced: per-weapon runtime retention candidate — high

Source evidence:

- `media/lua/shared/VorpallySauced/WeaponData.lua:39` initializes
  `WeaponData._runtime = {}`.
- `:60-68` creates and stores a runtime table at
  `WeaponData._runtime[weaponId]` on first access.
- `:81-96` (`resetRuntime`) resets fields and nested caches but does not remove
  the key from `_runtime`.
- A source-wide search found no non-test assignment that evicts
  `WeaponData._runtime[weaponId]`; the only direct `= nil` examples are in test
  files. This means every touched VPS weapon ID can remain represented for the
  life of the Lua VM, even after the item is discarded.
- The same runtime entries can contain `_attachDeltas` and `_origCache`, so the
  retained object is larger than the scalar defaults.

This is a credible long-session leak candidate, especially in a world with many
generated/looted weapons. It is not enough to explain the whole 30 GiB event
without measuring the number of VPS weapon IDs and the size of the runtime table.

The journal's `DiscoveryLog` is less suspicious: it has an explicit `BOND_CAP =
32` and evicts old lost entries. The recursive-load warnings at `console.txt`
lines 12787-12788 (`API.lua` and `WeaponData.lua` requiring `Core.lua`) remain a
separate re-entrancy concern.

**Next proof test:** on a copied save, count unique VPS weapon IDs touched while
discarding weapons, then compare `WeaponData._runtime` size before/after an
inventory/chunk cleanup cycle. A fix would need an item/world lifecycle eviction
policy, not only `resetRuntime`.

### 3. SaucedCarts and CJS tweaks: shared-module collision — high interaction risk

Both IDs are consecutive in the active list (`default.txt` lines 231-232), and
both provide `media/lua/**/SaucedCarts/*.lua` modules. The tweak payload contains
a forked `SaucedCarts/Core.lua` with schema version 4, while the base payload's
core reports schema version 3.

The active console reports recursive requires at lines 12736-12743 while loading
`CapacityOverride`, `Core`, `CartTransferInterceptor`, `Network`,
`ISCartTransferAction`, `Sync`, `CorpseStorage`, and `GrabCorpseInterceptor`.
The source explains why: the core eagerly requires modules that themselves
require `SaucedCarts/Core`; several files even contain comments warning that this
causes recursive-require warnings.

This can produce partially initialized namespaces, duplicate event handlers, or
closures bound to the wrong fork when both payloads are active. Lua's module cache
means a recursive warning alone is not proof of repeated allocation, so this must
be isolated rather than blamed outright.

Conditional issue: `SaucedCarts.Network._capturedMessages` is unbounded while test
mode is enabled (`SaucedCarts/Network.lua:40-68,221-283`). The source default is
`_testMode = false`, and no evidence currently shows that test mode is enabled;
keep this as a conditional checklist item, not a current root-cause claim.

**Next proof test:** run the same copied save with the base and tweak payloads
tested separately, then together in the current order. Capture event-handler
counts and RSS after loading the menu, entering a world, transferring carts, and
leaving/re-entering the world.

### 4. PIE42 and the map/content stack: baseline pressure — high load risk, leak unproven

The active-source inventory totals approximately:

- 4,952,925,835 bytes of selected active payload files (~4.61 GiB).
- 1,712,815,369 bytes in the map-asset proxy (~1.60 GiB). The proxy includes
  files under `media/maps`, `media/tiledefinitions`, and selected map file
  extensions; it is a comparison signal, not a measurement of resident memory.
- `PIE42`: 1,266,119,481 bytes of selected payload and 1,258,360,147 bytes in
  the map-asset proxy (~1.18 GiB and ~1.17 GiB respectively).
- `Authentic Z - Current`: 229,072,491 bytes in the selected `42` payload;
  only 11,651 bytes match the map-asset proxy there. Its root-level legacy tree
  was not counted in the version-selected total and should not be mixed into
  attribution without confirming what the B42 loader consumes.

The console also reports duplicate tile metadata, missing mesh assets, missing
`objects.lua` tokens, missing room/building references, and duplicate
`RoomDef.metaID` errors. These are load-integrity and possible asset-shadowing
issues. They can amplify memory use during map loading, but none alone proves a
retained Lua object.

**Next proof test:** compare a fresh world using the same non-map mods with the
map stack removed, then add map candidates one at a time according to the existing
map rollout/physical-cell ledger. Do not alter the live map load while the current
game is running.

### 5. CompanionDogs stack: many update loops and coordinate/ID caches — medium

`CompanionDogs` is a large active script payload with several `OnTick` and
`OnPlayerUpdate` handlers. The source has bounded follow-stream buffers and cleanup
for several per-ID transient tables, which is good. It also maintains state such as
`CD.dishStock` keyed by world coordinates and server `doorRefreshAt` keyed by
coordinate strings; the source pass did not find an eviction path for those two
tables. They can grow with the number of unique bowls/doors encountered during a
long exploration.

The related active IDs `cjsCompanionDogsCombatTweaks` and
`CompanionDogsRottweiler` must be tested as a stack. This is currently a memory and
CPU activity candidate, not a proven leak.

### 6. DWAP and B42_PZLinux: high static activity — medium triage priority

The static pass flagged `DWAP` for many Lua files, event registrations, and
chunk/object hooks. Its generator code registers load/reuse-chunk and periodic
handlers and keeps custom object state in ModData. `B42_PZLinux` produced one of
the highest heuristic scores because of its event/UI/ModData footprint, but its
selected payload needs a dedicated source review before any attribution.

Treat these as test buckets, not conclusions. Their static scores are inflated by
legitimate content, UI, and compatibility code.

### 7. UI/inventory/update bucket: medium-to-low until correlated

The broad static scan highlighted `CleanUI`, `TakeABathAndShowerNew`, `AutoLoot`,
`manageContainers`, `cjsProximityInventory`, and related inventory/foraging mods.
The common risk pattern is repeated inventory/container scanning or event wrappers,
which can create large transient garbage and retain UI closures if install/remove
guards fail. The static score alone cannot distinguish that from normal UI work.

`CleanUI` does contain explicit OnTick removal paths in its compatibility patch,
and several inventory routines allocate local result tables per operation. That is
more consistent with transient GC pressure than a persistent leak, pending runtime
correlation.

### 8. Additional static-only candidates — inspect before attributing

The full pass adds several candidates that were not in the first manual queue:

- `cjsEvolvingTraitsWorld` stores evolving-trait state in player ModData,
  including unique-clothing, unique-animal, delayed-trait, and weapon-category
  structures. `ETW_ModData.lua:105-149,261-284` creates these structures and
  `ETW_CombinedTraitChecks.lua:127-129` / `ETW_TraitsLogic.lua:223-224`
  append unique values. The delayed-trait table has cleanup, and the event code
  frequently removes before re-adding handlers, so this is a persistent-save
  growth candidate rather than a demonstrated Lua leak.
- `WayMoreCars` resolves to the live `More Car Features + Spawn Zones
  Expansion` payload. Its vehicle/fuel-station ModData paths include
  `MoreCarFeatures_VehicleUI.lua:801-849,1545-1605`; vehicle-spawn code installs
  transient `OnTick`/chunk watchers and removes them in
  `OnSpawnVehicleAdditionalFeatures.lua:101-127`. The risk to check is
  per-vehicle ModData growth or repeated watcher installation.
- `rSemiTruck` is large because of vehicle content and has shared vehicle
  event/state code. Its `common/media/lua/client/PayloadDamping.lua:39`
  explicitly clears `requestedMassByVehicleId[key]`, which is a good cleanup
  signal; its remaining risk is baseline vehicle memory and interaction with
  `w900SemiTruckCjsTweaks`, not a proven unbounded table.
- `TombWardrobeALTVanilla` has a very high allocation-term count but little
  event/update activity; this is likely generated/static data noise until a
  runtime path shows otherwise. It should not be prioritized above the
  event/ModData candidates solely from the count.

## Log and integrity signals that should not be conflated with a leak

- `console.txt:28203` and `:28454` report
  `IsoChunk.Save: BufferOverflowException, growing ByteBuffer`. This indicates
  chunk serialization exceeded the current buffer and it grew. It may be caused
  by unusually large object/item ModData or a large chunk, but it is not itself a
  Java heap OOM.
- `console.txt:12736-12743` and `:12787-12788` are recursive Lua `require`
  warnings. They are actionable load-order defects, but the warning does not
  quantify retained memory.
- Map warnings around `console.txt:26258-26272` and duplicate room IDs around
  `:28039-28045` indicate map merge/metadata problems. Resolve map shadowing and
  tile integrity before treating every downstream room warning as an independent
  leak.
- Failed mesh loads around `console.txt:12969-12972` are asset failures, not
  direct evidence of a resident-memory leak.

## Full active-list static coverage

The current resolver and static pass cover all 381 IDs in `default.txt`; no active
ID is missing. It prefers a `42.20` payload, then `42`, then the highest
available `42.*` payload, and then `common`/root fallback, while excluding
disabled/quarantine folders. Each checklist row records the selected source,
Lua size, total selected payload size, map-asset proxy size, and the same seven
static signal counts.

Current totals:

- Selected payload files: **4,952,925,835 bytes** (~4.61 GiB).
- Lua source: **34,499,269 bytes** across **2,735 files**.
- Map-asset proxy: **1,712,815,369 bytes** (~1.60 GiB).
- Rows with at least one triage flag: **95 / 381**.

| Static flag | Rows | Meaning |
| --- | ---: | --- |
| Payload > 100 MiB | 10 | Baseline content/load pressure |
| Map proxy > 10 MiB | 11 | Map/content isolation target |
| Event registration terms >= 20 | 30 | Handler-install review target |
| Tick/update/render terms >= 10 | 27 | Per-frame or periodic work target |
| Inventory API terms >= 25 | 25 | Repeated container-scan target |
| ModData terms >= 25 | 45 | Persistent-state/save-growth target |
| require calls >= 20 | 8 | Load-order/re-entrant-init target |
| Allocation/table terms >= 50 | 45 | Object/table churn target |
| World API terms >= 25 | 24 | Cell/entity traversal target |

The signal tuple in the checklist is `E/T/I/M/R/A/W`: event registrations,
tick/update/render terms, inventory/container APIs, ModData terms, require calls,
constructor/table-allocation terms, and common world-object/cell APIs. The scan
matches comments and legitimate content code, so these are inspection flags and
not leak probabilities.

Representative high-signal rows, ordered for follow-up rather than blame:

| Mod ID | Lua files / bytes | Payload | E/T/I/M/R/A/W | Why it remains on the queue |
| --- | ---: | ---: | ---: | --- |
| `cjsEvolvingTraitsWorld` | 38 / 418,125 | 3,135,641 B | 195/96/0/474/83/176/1 | Player ModData systems and many guarded periodic handlers |
| `SaucedCarts` | 101 / 1,476,566 | 6,770,286 B | 75/37/441/347/2/206/149 | Shared namespace plus recursive-load warnings |
| `B42_PZLinux` | 31 / 538,755 | 6,550,002 B | 43/23/52/891/0/411/124 | Large persistent-state/API footprint; source pass pending |
| `WayMoreCars` | 39 / 890,270 | 1,432,549 B | 121/67/78/178/0/161/108 | Vehicle/fuel-station ModData and transient vehicle hooks |
| `TakeABathAndShowerNew` | 111 / 705,392 | 35,887,780 B | 58/19/44/125/282/276/133 | UI/update and high require/allocation signal |
| `CleanUI` | 52 / 908,236 | 1,943,812 B | 26/18/379/32/0/468/81 | Inventory UI scanning; explicit tick cleanup lowers confidence |
| `DWAP` | 119 / 2,732,792 | 3,758,323 B | 86/31/39/146/50/463/65 | Chunk/object activity and ModData |
| `VorpallySauced` | 103 / 1,654,885 | 4,176,008 B | 47/25/82/651/0/178/10 | Per-weapon runtime-table candidate |
| `rSemiTruck` | 72 / 537,368 | 78,063,224 B | 52/24/117/164/0/144/132 | Large vehicle payload and per-vehicle state |
| `CompanionDogs` | 35 / 1,140,103 | 14,873,175 B | 37/46/73/35/0/88/116 | Many update loops and coordinate/ID caches |

The full per-ID inventory is in
[`active-mod-checklist.md`](active-mod-checklist.md); it is the operational
tracking file for the 381-entry load list.

## Controlled-test queue

These tests are recorded but were not launched during this pass:

- [ ] Preserve the current save and load list; use a copied loadout/world for
  each comparison.
- [ ] Baseline the full current list with a fresh console/debug log and periodic
  RSS plus `jcmd GC.heap_info` samples.
- [ ] Remove only the WZ pair for one run; compare path counters, heap after GC,
  and RSS slope.
- [ ] Remove only VorpallySauced for one run; inspect runtime-table cardinality
  on the retained run if the debug console permits it.
- [ ] Test `SaucedCarts` and `saucedCartsCjsTweaks` separately, then together.
- [ ] Test the map/content stack with `PIE42` isolated before adding other map
  candidates one at a time.
- [ ] Test the CompanionDogs stack and inspect coordinate/ID cache cardinality.
- [ ] Correlate `IsoChunk.Save` buffer growth with item/container ModData and
  inventory-heavy mods.

The companion checklist in [`active-mod-checklist.md`](active-mod-checklist.md)
tracks all 381 active IDs in `default.txt`; use this report for findings and that
file for per-mod review progress.
