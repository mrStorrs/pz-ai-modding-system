# Runtime error fixes and Rolling Hills removal

User authorized fixing the main log errors and removing Rolling Hills.

- Rolling Hills: moved the live ViewpointRollingHills directory into `.runtime/main-errors-20261114/rollback/ViewpointRollingHills`; removed its exact ID from default, preset and all save-specific mod lists. Compared every edited list against its rollback copy; only this ID was removed. This also removes the incompatible CameraView.place hook. Terrain/world save data was not edited.
- Toppling Zombies CJS Tweaks: complete 42.22 payload 0.2.8 uses actual IsoWindowFrame instances and isNorth(), replacing removed static helper calls. Commit `33aabb2`.
- CJS Viewpoint Tweaks 1.0.2: register the procedural Near Vegetation asset root at initialization and after model-registry resets. Preserve rejection outside that root. Living Props active-state hook uses nightly managed addon selection and global view/model toggles, with lazy cached method handles and selection invalidation on list replacement. Commit `a4a6131`.
- VorpallySauced: adopted the current Workshop native getText argument forwarding fix in the tooltip formatter only, preserving unrelated local Core.lua and DualVMTests.lua edits. Commit `0094f08`. No full upstream refresh performed.

Near Vegetation and Living Props installed JARs match the local Workshop payloads; those upstream versions still have the incompatibilities. Upstream JAR bytes remain unchanged.

Rollback configuration copies and prior compat JAR: `.runtime/main-errors-20261114/rollback/`. Save backups omitted per the user's recorded backup preference. Native approval updated only for the new CJS Viewpoint Tweaks JAR SHA-256 `85286c04ae2473312d439ad314e8d268d62fccceb6e8de699a497b76963a7678`.

Review: all three Toppling Lua behavioral suites passed, including window damage/conversion, event timing and server commands; all selected Lua parses. Installed game javap confirms the removed helper and current instance orientation API. Real nightly JAR tests reproduce the model-root refusal, accept normal/dense models after registration, retain outside-root rejection and restore admission after reset. Living Props enabled/disabled addon, global model, and view toggle checks pass. Byte Buddy weaving passes for all three new hooks. Existing list-binding regression passes. Tooltip forwarding probe passes. Verified live symlinks and exact removal-only load-list changes; reviewed diffs and git diff --check. No review blocker found in this scope.

No game was launched or controlled. Full restart and in-game checks of vegetation, Living Props effects and zombie window traversal remain necessary. Existing map metadata diagnostics were not changed. No push performed. Arc lifecycle commands were unavailable: no authorized provider session.
