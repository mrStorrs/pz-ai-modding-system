# Recurring error spam repair

Found three independent causes in the latest console:
- 285 repeated Loot Tracker catchUp errors: absent Kahlua global next. Fixed in
  lootTrackerCjsTweaks; regression removes next/package and old code fails.
- 326 missing Base.CompositeFishingRod messages: ShortcutConfig.lua slot 11
  still referenced removed Caster Plus item. TheShortcut ShortcutItem.lua:96
  calls instanceItem for a missing owned item, recreating its preview repeatedly.
  Replaced only that slot type with the active Base.FishingRod definition; no
  inventory item created/deleted and no gameplay save altered.
- One GoM startup exception at CustomParams.lua:807: old Hot Brass lacked its
  pressure-profile API. Refreshed active project payload from verified Workshop.

Backup .runtime/error-spam-fix/20261115-113745 includes saves, ShortcutConfig,
mod lists/options, original Loot Tracker/Hot Brass and console. Fresh preinstall
backup recorded in .runtime/error-spam-fix/preinstall. SHA-256 copies verified.
ShortcutConfig Lua compilation passed, replacement count exactly one. Native
vanilla FishingRod item definition confirmed. Updated skill guidance to test
without next as well as package.loaded. No unrelated root edits staged.

Some startup-only translation format warnings also appear in this log; those
are separate from the recurring spam fixed here and were not changed. No game
launch or desktop automation performed. Restart/runtime log confirmation and
GoM casing check remain required.
