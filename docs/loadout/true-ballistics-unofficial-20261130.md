# True Ballistics update for 42.22.2

The live ViewpointTrueBallistics folder was replaced with MERCY's Workshop item 3838190887, version 1.4.9. Continue, the main menu and b42-4 use the original mod ID. The game parser found 476 mods in the same order for Continue and the main menu and returned requiresResetLua=false.

The installed files matched the validated SteamCMD download. In a headless JVM the replacement's own detector found the four required combat methods and the 42.22 addPlacedItemHits network hook. Gameplay after a restart remains unverified.

The original 1.4.6 install was backed up in the active user-data tree at .codex-backups/vtb-update-20261130-220020/original. The G1 replacement was excluded.
