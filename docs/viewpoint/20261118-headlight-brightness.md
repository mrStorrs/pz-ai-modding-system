# Viewpoint headlight brightness

Requested: brighter vehicle headlights in Viewpoint.

Set `debug.headlightBrightness` from `1.0` to `2.0` in the active user-data
`viewpoint-live.properties`. The running game owns its settings, so application
is queued until PID 4136510 exits. The watcher checks Linux process start time
to avoid waiting on a reused PID. Next launch loads the new value.

Queue implementation and result log:
`.runtime/viewpoint-headlights/apply-after-exit.py` and
`.runtime/viewpoint-headlights/apply.log`.

Verified initial rollback:
`.runtime/viewpoint-headlights/rollback-20261118-122932.properties`.
The watcher also verifies a fresh rollback immediately before application.
No save files, mods, load lists, beam reach, aim, width, shadows, tail lamps,
or fog-beam strength are changed.

Review: active installed Viewpoint Headlights bytecode declares brightness range
0–4 in 0.05 increments and directly reads this setting for headlamp intensity.
2.0 is valid. Changing only intensity does not add lights, shadows, range, or
per-frame code. Actual perceived brightness depends on exposure, vehicle lamp
condition, and weather; visual confirmation remains in game after relaunch.
Application verifies a single matching key and preserves every other byte.
No game restart or interactive input is performed by the watcher.
