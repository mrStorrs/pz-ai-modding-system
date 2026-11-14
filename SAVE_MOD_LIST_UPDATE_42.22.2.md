# Existing-save mod-list update

Updated 29 save-specific mods.txt files with the matching B42.22 compatibility tweaks; 0 lists needed no additions. Existing IDs and their relative order were preserved. Each matching tweak occurs exactly once immediately after its parent. Removing the inserted lines reproduces every original file byte-for-byte.

Fresh full save backup: `/home/cjstorrs/projects/game-mods/zomboid/.runtime/upgrade-20261114/save-lists-20261114-073419`. All 197165 backup files were SHA-256 verified before editing. Post-change verification confirms that only the recorded mods.txt files changed; no save files were added or removed. Worlds/characters were not loaded or converted.

Default and saved profiles already contain these tweaks from the prior upgrade. Installed 42.22 descriptors and live links were checked. No mod code changed. Review found no issues in the list edits; existing-world runtime compatibility still requires a normal game load.

To undo only this follow-up, restore each changed file from the matching relative path under the backup's Saves folder. Exact paths, additions and before/after hashes are in [save-list-migration.json](.runtime/upgrade-20261114/save-list-migration.json). Preserve any subsequent mod-list edits when restoring.
