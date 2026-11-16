# Viewpoint Steam release refresh — 2026-11-15

Replaced the direct live Viewpoint 0.1.7-rc4 alpha installation with the downloaded Steam Workshop 3809306528 release 0.1.7. Source: https://steamcommunity.com/sharedfiles/filedetails/?id=3809306528 (page reports November 15 update). Generic 42 payload and lowercase common retained, with stable Viewpoint ID, B42.22 eligibility, ZombieBuddy dependency and upstream JAR signature file.

Backup: `.runtime/viewpoint-steam-update/20261115-184916`. All saves, Lua configuration, default mod list, latestSave.ini, Viewpoint properties and previous mod payload were copied and SHA-256 verified (6,787 files). The previous live directory is also retained there outside the active mods root. No game process was active at replacement.

Installed all 50 upstream files, with exact path and SHA-256 equality to the local Workshop source. JAR SHA-256: `8d0d5a73227d3ba0724cab076f621435ebaed8ed2c73bfaf7d32a90b0a249e1f`. ZIP integrity and all upstream Lua syntax passed. Properties, default/preset/Continue mod lists remain byte-identical to the backup.

## Review and compatibility verification

No blocking findings in the installation review. Existing CJS compatibility checks passed against the installed release: removed PZArrayList ports and live game descriptors; Near Vegetation shader adaptation, filters and translucent preservation; asset roots and registry reset; Living Props managed addon selection and Java hook weaving; window glass priority and unchanged unrelated ordering; Visceral wound shader adaptations, renderer hook weaving/retransformation, retry and recursion guard.

Existing test limitation: Visceral's upstream five-argument Iris hook differs from this release's four-argument Iris hook; the active default graphics pack is unaffected. No new workaround was added. Latest pre-update console was inspected; it cannot validate the new release. No game or existing save was launched for testing. Restart and confirm first-person driving, vegetation, furniture and gore rendering in game.

Existing tweaks and their built artifacts remain unchanged. No per-frame code or configuration changes were introduced.

## Author signature removal

At the user's request, removed only `42/media/java/client/Viewpoint.jar.zbs` after ZombieBuddy displayed an Invalid author signature in the supplied screenshot. The Steam JAR and all remaining 49 upstream files are unchanged and match Workshop by SHA-256. No author metadata field exists. The original signature and fresh saves/configuration backup are preserved at `.runtime/viewpoint-signature-removal/20261115-185624`; all 6,791 copied files were hash verified. Review found no other payload change. Restart required to verify the approval dialog now treats Viewpoint as unsigned and allows manual approval.
