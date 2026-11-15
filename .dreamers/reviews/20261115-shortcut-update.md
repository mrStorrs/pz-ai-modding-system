# The Shortcut update and persistent configuration

No blocking findings in scoped review. User reports settings revert after a
restart and asks for an update plus review of a presumed tweaks mod.

Installed active payload was 42.14, modversion 1.2.6; local Workshop 3470659758
contains 1.2.19. Steam description also documents the current .txt config path
and legacy migration: https://steamcommunity.com/sharedfiles/filedetails/?id=3470659758

Confirmed saving cause in old active ShortcutConfig.lua: getFileWriter targets
ShortcutConfig.lua, blocked by B42's extension restriction. New upstream targets
ShortcutConfig.txt, migrates legacy .lua, parses data without loadstring and
updates its runtime cache even when saving fails. New item shortcut handling
also avoids virtual InventoryItem construction for missing items.

Refreshed complete active 42.14 and lowercase common from Workshop, 150 files
byte-verified. ID TheShortcut and NeatUI_Framework dependency preserved. Retired
42.12/42.13 folders left alone. This mod is a direct Workshop-backed live folder,
not project-backed; no unnecessary project fork or CJS patch created.

No separate Shortcut tweaks mod found in enabled IDs, live/project mod metadata,
or other live Lua references/overrides of ShortcutConfig/TheShortcut. Therefore
none disabled; upstream now owns the saving fix. Load lists unchanged.

Copied legacy saved config byte-for-byte to ShortcutConfig.txt, keeping original
.lua. Existing layout and shortcut assignments retained. Does not recover edits
already lost by the old writer. No player inventory or save gameplay data edited.

Offline tests execute actual upstream config code with next/package/loadstring/
loadfile unavailable and game file I/O stubs: migrate legacy config, preserve
saved 3x5 layout and fishing rod slot, change rows/columns and item slot, clear a
slot, reload module and verify disk values, cache repeated getConfig calls and
reject executable malformed data. Initial test omitted the OnGameBoot event
stub; corrected, then all assertions passed. Active Lua syntax compilation passed.
No interactive game launch used. Remaining runtime validation: full restart,
change one setting/slot, close and restart to confirm persistence with native I/O.

Verified original backup .runtime/shortcut-update/20261115-115154 includes all
saves, old live mod, default/preset and legacy config. Fresh preinstall backup
.runtime/shortcut-update/20261115-115245-preinstall includes saves/config/load
lists. SHA-256 verified. Tests remain scratch artifacts under that runtime root.
