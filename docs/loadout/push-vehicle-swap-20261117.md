# Push Vehicle replacement — 2026-11-17

Installed Steam Workshop 3780639614, mod ID `PushVehicle`, downloaded and validated
with SteamCMD into the workspace cache. Live files at the active userdata root's
`mods/PushVehicle` match the downloaded files byte for byte. Complete upstream
`42/` and lowercase `common/` roots retained. No upstream files patched.

Removed `PushCarMod` and `pushCarCjsTweaks` from default, saved preset and all four
save lists that contained them; inserted `PushVehicle` once in the old position.
Preserved all unrelated IDs and order. Removed old live `PushCar` directory and
`pushCarCjsTweaks` symlink; retained the CJS project and its Git history.
No save world/player data or sandbox values changed. New mod defaults retained.

Continue resolved from latestSave.ini to Sandbox/2026-11-16_20-13-21. Its new mod
occurs exactly once and both old IDs are absent. Game process was closed during
installation. SHA-verified rollback copies of old mod payloads and relevant
configuration lists are outside Git at:
`.runtime/push-vehicle-swap/rollback-20261117-173914`.

## Viewpoint and review

The new mod natively wraps the outside-vehicle radial menu. The installed
Viewpoint harvests that menu, so no CJS vehicle bridge is required. Headless test
executes the actual downloaded mod and installed Viewpoint interaction collector,
sorter, dispatcher and action callback. Passed: single Push Vehicle action,
delayed single-player impulse, stamina deduction, cooldown, speed and exhaustion
checks, distance rejection, side-turn zone and side-pushing sandbox toggle.
Active engine methods checked for CharacterStat endurance, setLastEndurance,
getFudgedMass, getLocalPos, setPhysicsActive and applyImpulseGeneric. All Lua
syntax and translation JSON parse checks passed. No new per-frame scans or
reflection added; native pending-impulse loop returns immediately when empty and
endurance guard table is per player. Multiplayer and physical in-game behavior
were not runtime-tested. Launch and select Push Vehicle near a valid end/side
position for final in-game confirmation.

Review found no blocking issue in the replacement. Latest console predates the
new mod, with unrelated map/translation errors. Installation manifest and test
script are in ignored `.runtime/push-vehicle-swap/`.

## Screenshot subscription check

All four non-Machines items in Screenshot from 2026-11-17 17-36-57.png are present
live and enabled in defaults:

- 3D Helicopter Event (Project Viewpoint), `HeliEvent`
- Real Water, `RealWater`
- Project Viewpoint - KI5 Vehicle Parts Fix, `ProjectViewpointKI5VehiclePartsFix`
- KI5 Disappearing Panels Fix - Viewpoint, `KI5DisappearingPanelsFixViewpoint`

These four are absent from the current Continue save's mod list. They are exactly
the default-versus-Continue ID differences. This was a status inquiry; their
save enablement was left unchanged. Machines was excluded as requested.
