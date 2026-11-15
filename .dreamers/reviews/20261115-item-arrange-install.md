# Item Arrange and Extension install review

No unresolved installation findings. Runtime validation remains pending restart.

Installed/refreshed direct Workshop payloads:
- ItemArrange, Workshop 3767639280, 42.19 + common, v2.9: 34 files.
- CAItemArrangeExtension, Workshop 3813943783, 42 + common, v1.23.0: 39 files.

Public Workshop descriptions and downloaded metadata/changelog checked. The
base page identifies v2.9; the extension changelog ends at 1.23.0 (Nov 8), matching
the latest page update. Source URLs:
https://steamcommunity.com/sharedfiles/filedetails/?id=3767639280
https://steamcommunity.com/sharedfiles/filedetails/?id=3813943783

Replaced the complete stale ItemArrange folder; obsolete global transfer patch
is absent. All installed files byte-match Workshop, including line endings.
Verified selected mod.info IDs, poster assets, lowercase common roots and
extension dependency. Lua syntax passes (8 base, 14 extension files).

Inserted ItemArrange then CAItemArrangeExtension before Orderly Chaos in defaults,
Continue save Sandbox/2026-11-15_08-23-22/mods.txt and b42-4 preset. Each occurs
exactly once, before universalBoxing. All preexisting IDs retain order; no other
preset or historical saves changed. Continue resolved fresh from latestSave.ini.

Actual base drop factory test confirms unshifted corpse drops delegate unchanged,
Shift drops use arrange action. Refreshed Orderly Chaos transfer regression
still passes. Boxing's wrapper was adjusted separately to forward extension
options; its regression and normal/mixed-box placement tests pass. No separate
compatibility mod needed. Read-only log inspection cannot validate newly enabled
code until a new game session; no automated host input or save-content mutation.

Performance: base rearranges on drop/pickup/context actions, extension's render
hook exits while not dragging/Shift; nearby-board discovery is cached for a drag
and player square. Mesh catalog/profile generation occurs at game start. Boxing
forwarding adds no scan/table/event. No representative in-game performance claim.

Hash-verified backups (workspace root):
.runtime/item-arrange-update/20261115-121521
.runtime/item-arrange-extension/20261115-121625
Cover all saves and relevant mod/config files; payload manifests retained there.
Running-game copies were verified per file, not claimed atomic engine snapshots.

Restart checks: normal corpse-to-ground drop, Shift-drop onto a Viewpoint-picked
surface, boxing mixed-item placement, and absence of new Lua errors. The removed
CJS x-ray overlay remains absent. Extension's own Shift-drag world highlight is
upstream behavior, not a screen UI overlay.
