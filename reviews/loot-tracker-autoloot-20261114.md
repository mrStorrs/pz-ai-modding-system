# Auto Loot item-memory policy review

No blocking findings in the scoped patch. Reviewed the staged source and tests,
installed Loot Tracker 1.8.5 and Auto Loot permission API, version layout,
dependency order, live symlink, and default/Continue/preset/save list updates.
Upstream Loot Tracker bytes still match Workshop.

The patch only wraps item recording and the existing Auto Loot permission toggle.
It adds no ticking/scanning handler. Exclusion passes a reusable empty view to
upstream recording, maintaining private record counters and notifications without
reading the real inventory or changing global options. The standard updater owns
persistence dirty marking. Existing searched records and physical items are
preserved. Each toggle inspects only that object's container slots.

The regression suite executes the actual upstream recording implementation and
covers unmarked/allowed/excluded containers, removing and restoring stored memory,
repeat exclusions, neighboring records, Lua truthiness, per-player flags, global
memory disablement, idempotent installation, and zero excluded inventory reads.
Lua 5.1 syntax and Git whitespace checks passed. Primary-player scope matches the
existing cupboard-close tweak; this is not independent split-screen memory.

Game logs precede the patch. Runtime validation after restart is still required:
remember a cupboard, exclude it, confirm item search drops it while its searched
status remains, then allow it again. Previously excluded unloaded containers are
not swept; their stale memories clear on subsequent interaction.

Files: lootTrackerCjsTweaks/42.22/media/lua/client/LootTrackerCjsTweaks.lua,
metadata, README, tests, common root; loadout record at
loadouts/loot-tracker-autoloot-20261114.json. No upstream code or save contents
beyond mod lists were edited. Verified rollback snapshots are recorded there.
