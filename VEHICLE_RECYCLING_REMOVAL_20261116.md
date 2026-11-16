# Vehicle Recycling removal — 2026-11-16

Removed Vehicle Recycling Continued (B42), ID `VehicleRecyclingB42`, and the archived B41 copy, ID `VehicleRecyclingContinued`, from the active installation. Both directories were moved outside the game user-data tree into the task backup. Steam subscriptions/downloads were not changed.

Removed the recycling ID from default.txt, both Sandbox save mods.txt files (2026-11-15_08-23-22 and Continue 2026-11-15_21-13-04), and preset b42-4. All other mod order is preserved. No custom patch or dependent mod was found. Vanilla burnt/smashed wreck dismantling remains available; intact vehicle recycling is removed after restart.

Backup: `.runtime/vehicle-recycling-removal/20261116-155508`. SHA-256 verified 9,583 files before mutation, including saves, Lua configuration, default list, latestSave.ini, and both removed mod copies. Original files and removed directories are retained there. Verified all 8,282 non-mod-list save-content files unchanged after removal.

Review: no findings. Verified zero target IDs in the intended load lists, exact preservation of other ordered mod/preset entries, removed directories absent, and vanilla ISRemoveBurntVehicle.lua present. No Lua or game binary changes. Existing console shows the prior loaded recycling scripts and predates removal; restart/in-game menu verification remains pending. No game launch performed.
