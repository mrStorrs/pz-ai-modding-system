# Viewpoint nightly 0.1.7-rc4

Installed the user-provided `/home/cjstorrs/Downloads/Viewpoint-nightly-0.1.7-rc4.zip` over live Viewpoint 0.1.6.2. Replaced the complete mod directory; all 47 installed files match the archive payload. Its descriptor supports B42.22 and retains id=Viewpoint, so load-list edits were unnecessary. Lua syntax checks passed. Poster compatibility targets PackGather.object/part retain their required signatures; the existing list compatibility shim targets other mods and was retained.

Only the exact new Viewpoint JAR hash was added to ZombieBuddy approvals; prompt policy unchanged. Archive/JAR hashes and installed file manifest are in `.runtime/viewpoint-nightly-20261114/install.json`.

The game was running and was left open. A full restart is required; this nightly has not been runtime-tested. No saves were touched. At CJ's request the automatic save copy was stopped and the partial copy removed; future automatic save backups are disabled by the recorded AGENTS.md preference.

Rollback: with the game closed, move live `mods/Viewpoint` aside and restore `.runtime/viewpoint-nightly-20261114/previous-0.1.6.2` to that exact live path. Prior Viewpoint settings and native approvals are in the sibling `config-before` directory. Restore approvals only after preserving any subsequent approvals. Keep the original downloaded ZIP untouched.

Review: archive integrity/path safety, B42.22 metadata and dependencies, matching complete file set/hashes, Lua syntax, narrow exact-hash approval, relevant poster patch signatures, and configuration rollback checked. Remaining verification is the next full restart and in-world first-person test.
