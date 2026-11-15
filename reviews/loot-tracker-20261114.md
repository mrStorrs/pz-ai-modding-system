# Loot Tracker 1.8.5: installation and performance review

Reviewed 2026-11-14 against Workshop 3823828778, installed under the active
Zomboid user-data `mods/LootTracker/42/` tree. Game: 42.22.2, Viewpoint rc4.
This is a source audit, not a measured FPS or in-game compatibility benchmark.

## Assessment

Reasonable to enable at defaults. Routine work has throttles, caches, spatial
indexing, and incremental jobs. No evidence supports a specific FPS-loss figure.
The remaining risks are concentrated around very large containers, large building
geometry, and drawing many tracked buildings on an open map. No upstream source
was modified and item memory remains enabled at its default.

## Findings

- Medium, `shared/LootTracker/LT_Items.lua:149`: recording a container enumerates
  every direct item synchronously, then sorts all distinct types in `encode`
  (line 132). The 40-type storage limit applies after scanning and sorting; it
  does not bound recording cost. This matters with CJS's enlarged storage and
  large piles of individually stored ammunition/materials. Recording occurs on
  search/transfer/finish-watch paths, not as a continuous global inventory scan.
  If opening or leaving large containers hitches, compare with “Remember
  container items” disabled before adding a patch.
- Medium, `client/LootTracker/LT_MapDraw.lua:261`: spatial queries and offscreen
  culling reduce drawing, but far zoom can iterate all tracked buildings. Actual
  visible drawing has no total time budget. Geometry resolution is capped at 15
  new buildings per world-map frame and 5 per minimap frame, but one complex
  building's rectangle merging is synchronous. Large explored worlds and complex
  mall/bunker geometry remain the relevant stress cases.
- Low, independent scan/search budgets can accumulate. The 2 ms limits are soft
  checks inside jobs, not one shared limit across the entire mod. Building and
  highlight scans check time every 16 squares and may overshoot on an expensive
  square; do not interpret these constants as guaranteed measured frame costs.

## Existing safeguards verified in code

- `LT_Scan.lua`: building detection every 30 player updates; one active count job,
  at most 120 squares per tick and a soft 2 ms limit. Partial counts retry at
  intervals, with six retries per visit. Idle jobs return immediately.
- `LT_Highlight.lua`: player/building checks every 500 ms; eligible-building
  rescans every 5 seconds; at most 100 squares and a soft 2 ms per scan tick.
  Default highlighting applies when three or fewer containers remain.
- `LT_Items.lua`: 40 stored types per container; a 20,000-container retention
  threshold, trimming toward 19,500. Search uses incremental phases and a soft
  2 ms / 2,000-unit scan budget; at most 200 result buildings. Reindex/trim work
  is split into jobs, though some units are whole building records.
- `LT_Clicks.lua`: idle early returns, five-tick active polling, 300 ms transfer
  debounce, queued proximity counts, and wrappers for Auto Loot/CleanUI.
- `LT_VehiclesUI.lua`: real-time one-second vehicle polling and nearby refresh
  every ten polls.
- Map geometry and labels are cached. Ordinary map queries use a spatial index.

## Installation review

All nine requested Workshop items installed as eleven enabled mod IDs, including
Visible Vehicle Corpses Core and both Viewpoint/isometric renderers. Optional
Motorious Zone integration excluded because MZInteriors is absent. All payload
bytes matched Workshop before packaging-only additions: missing lowercase common
folders and copying Fishing Overhaul's root poster/icon into its selected 42 root.

Validation: 145 active Lua files passed Lua 5.1 syntax checks; no common Lua files.
Required IDs enabled; referenced posters/icons present. All three new tiledefs
parsed completely within B42 limits; tile IDs 742, 6031, 6034 have no collisions
in the enabled loadout. Nine Vehicle Corpses Java patches passed offline advice
weaving against installed game/Viewpoint classes. This does not exercise runtime
reflection or every game action.

Default and current Continue lists match at 424 IDs. The b42-4 preset and all four
saves carrying the current Guns of Marz loadout were updated; historical loadouts
were preserved. Install details and rollback path: `loadouts/new-mods-20261114.json`.

Latest console predates this installation and contains existing SpriteConfig and
ContextMenu_Read_Note errors; it is not runtime evidence for these new mods.
Full restart and in-game verification remain required. Knox Aquarium's published
Viewpoint limitation (tanks invisible in 3D) remains; installation does not add
3D models. No automatic launch or desktop interaction was performed.
