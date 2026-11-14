# Frozen shove/fall poses: Real Limbs refresh

The user reported zombies freezing visually during shoves, with landing sound followed by a sudden ground pose. Latest console confirms Real Limbs is taking ownership of bodies; it also reports a bad initial skeleton calibration.

Installed Real Limbs 0.5.0 was older than local Workshop item 3827957976, despite identical version text. The old Hooks.viewpointPort calls SkeletonPort.leave only when AnimationPlayer.updateBones is false. Viewpoint 0.1.7-rc4 SkeletonPort.updated restores that flag to true while retaining its posed slot; SkeletonPort.model can therefore continue returning the retained pose. Current upstream Real Limbs explicitly releases that slot for owned bodies regardless of updateBones (outside its opt-in SafeMode). This is a concrete match for the visual ownership conflict; in-game confirmation remains required.

Refreshed the full live RealLimbs folder from verified local Workshop files. No custom patch or source import added. Lowercase common directory present. Updated its exact-hash native approval to c4e86dafe9f205a03427d574b0482ee4129dc19ada9767b6e20cc2494c8e22e3. Version label remains 0.5.0.

Rollback: `.runtime/real-limbs-nightly/rollback-085823/RealLimbs/` is the byte-verified previous live mod. `mod_approvals.json` in that parent preserves prior approvals. No save data changed or save backups created, per user preference.

Review/validation: compared old/new handoff bytecode and decompiled implementations; verified selected metadata and installed payload bytes against Workshop. Byte Buddy weaving passed against actual game/Viewpoint classes for CarNotBraked, NoCrashState, HitWentThrough, ZombieHit, ZombieHitByVehicle, CorpsePoseLoaded, ViewpointSkeletonsLeaveOurs and ViewpointFullRate. Updated upstream may also change vehicle-hit and other body behavior. No runtime/GPU validation was performed and no game process was controlled. Restart fully and shove zombies, checking continuous fall motion and the latest Real Limbs calibration. The latest pre-update log also has a generic Viewpoint.Main invocation error without its cause; this refresh does not claim to resolve that separate entry.

No push. Arc lifecycle calls unavailable (no authorized provider session).
