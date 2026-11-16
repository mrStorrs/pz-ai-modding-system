# Weather and sun update — 2026-11-15

Updated live Here Goes the Sun 1.0 → 2.1 and Unseasonal Weather 1.0 → 1.6.5 from the current local Steam Workshop payloads. Steam pages were checked; the downloaded installed/latest manifests agree. The Unseasonal page reports an update November 15; its cached changelog is older, so it was not used as precise version proof.

- [Here Goes the Sun](https://steamcommunity.com/sharedfiles/filedetails/?id=3618557184): manifest 2930518010900336574; selected payload 42.15.
- [Unseasonal Weather](https://steamcommunity.com/sharedfiles/filedetails/?id=3582891045): manifest 1570150048337537290; selected payload 42.20.0.

Unseasonal's upstream update already fixes cloud index 8, separates wind angle index 7, and uses ClimateBool 0 for precipitation-as-snow. No weather code patch was necessary. This is the full upstream update, including its newer forecasts, weather transitions and sandbox options, rather than a backport of those three fixes.

Added separate `hereGoesTheSunCjsTweaks` 1.0.0, overriding only `HGTS_GodRays.lua` to suppress the flat overlay. Seasonal color and storm modules remain upstream. Viewpoint settings, including its own godrays/sunshafts, remain unchanged. Patch is enabled immediately after HereGoesTheSun in both saves containing the original, default and b42-4 preset. Continue was resolved from latestSave.ini as Sandbox/2026-11-15_21-13-04.

## Backup

`/home/cjstorrs/projects/game-mods/zomboid/.runtime/weather-sun-update/20261115-230516` — 9,529 files SHA-256 verified, including saves, Lua/config and both old mods. Original live directories are also preserved as `replaced-live-*`.

`/home/cjstorrs/projects/game-mods/zomboid/.runtime/weather-sun-update/20261115-230516/preinstall-230655` — another 9,514 save/config files verified immediately before live installation.

## Verification and review

All 52 sun and 80 weather files match Workshop SHA-256 exactly (only empty lowercase common roots were added). All upstream Lua syntax passed. A restricted Lua harness executed the actual upstream active-event climate reapply function: temperature, rain, fog, wind, independent cloud/wind-direction values, and true/false snow override all passed. Current 42.22.2 Java constants and ClimateBool setter signatures were verified with javap. The ray override adds no callbacks or texture loads. All four touched load lists have exactly one patch entry in correct order, and the live symlink resolves correctly.

Focused zomboid-review found no blocking issue in the installation or patch. Latest relevant logs predate installation and cannot prove runtime success. No in-game launch, weather simulation/performance measurement, or binary save editing was performed. Restart and inspect a weather event plus dawn/dusk; large upstream behavior beyond the targeted climate path is not certified by the harness.
