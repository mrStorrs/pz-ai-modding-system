# Door removal and marker repair

User canceled door debugging and explicitly requested removal. Removed the
CyesPushDoors ID from defaults, Continue save mods.txt and the b42-4 preset
(three changed load points). Remaining ordered save/default IDs verified
against pre-change backup, with only CyesPushDoors removed. Removed the real
live payload after SHA-256 verifying its backup; Workshop subscription retained.
No Cye compatibility patch was created. Game must restart to unload Cye code.

Verified backup: .runtime/door-and-marker-fixes/20261115-103829-remove-door,
including all saves, defaults/preset and the removed live CyesPushDoors payload.
Original Loot Tracker marker patch is backed up in sibling 20261115-103603.

Loot Tracker changes/review reside in lootTrackerCjsTweaks/reviews/
20261115-marker-api-and-counts.md and its own Git commit. Added a review rule:
public Java signatures are not proof of Lua exposure; use the exposed wrapper
used by current vanilla. This addresses the mock/API validation gap that let
our original marker creation fail. No unrelated root changes staged.
