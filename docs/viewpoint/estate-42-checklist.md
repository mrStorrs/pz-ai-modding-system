# Estate 42 model review checklist

The map and pack use the internal name Estate 39. The review ledger contains 216 distinct designs. Facings, finishes, and later repairs to a design share its original count.

## Completed

- [x] Recorded four PNG milestone emails covering designs 1–200. All four message IDs have verified Sent and Inbox labels in the [milestone ledger](../../.runtime/estate39-rollout/milestone-state.json).
- [x] Recorded designs 201–216 for the next email.
- [x] Reconciled 112 flagged placed tile IDs. Geometry records or renderer evidence cover 27 stair and partition IDs across 58 placements. The remaining 85 IDs are floors, wall planes, corners, doorways, and gables across 1,188 placements. [Fixture evidence](../../.runtime/estate39-rollout/placed-native-crosscheck-2c95ad3-reviewed.json) · [Structural evidence](../../.runtime/estate39-rollout/structural-placement-review/classified-85.json)
- [x] Installed the sand garden lanterns, DDR1 and DDR2 fridges, and VAX-1, MSL, and CSL cabinet repairs. Cabinet release `cacc4606` passed installed geometry, texture, and switching-group checks.
- [x] Reviewed all four ASR-R/H short-counter variants with the source wood grain and powered controls. The native loader checked four bindings and 2,672 triangles. All 16 switching transitions passed. [Comparison](../../.runtime/estate39-rollout/power-recipe-test/asr_short-states-candidate/comparison.png)

- [x] Installed and verified the short counters in pack `c88c58f6`. [Installation rollback](../../.runtime/live-mod-backups/estate39-20261205T080030Z) · [Email queue backup](../../.runtime/estate39-rollout/short-counter-email-backup-20261205T075915Z)

## Resume here

- [ ] Resolve transparency on the **ASR-S tall counter** (tiles 40–41). The monitor and red button switch correctly. Both packed draws have the glass flag cleared, producing a speckled pane. Verify a smooth translucent pane in both facings and check the frame, monitor, and controls stay opaque. [Dispatch evidence](../../.runtime/estate39-rollout/power-recipe-test/asrs-watcher/dispatch/result.log)
- [ ] Review and finish the GLC illuminated counter (46–47), MA-DT table (48–51), and VAX-A, VAX-P, VAX-R, and VAX-G workstations (56–63) individually. The GLC model implementation has had an initial inspection. Check each against source art and actual placements, including joins for multi-tile pieces.
- [ ] For each remaining repair, preserve grime and wear, check all visible faces in both power states where applicable, verify the installed binding, and save its four-angle source/before/after PNG. Continue with headless checks.
- [ ] Reconcile all eligible source tiles, including unplaced artwork and overlays, against the final installed pack and design ledger.
- [ ] Email the next PNG batch at 250 distinct designs, or send the final remainder at catalogue completion if earlier. Include the outstanding comparisons and verify delivery. [Email supplements](../../.runtime/estate39-rollout/email-04-supplements.json)
