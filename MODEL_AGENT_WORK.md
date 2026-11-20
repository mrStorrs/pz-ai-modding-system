# CJS model work checkpoint

Codex handles the catalogue solo.

**Current pack** `cjsMelosTilesForMiles3DModels` at reviewed asset commit `b05cad753117e84104880982766df7b676d389a6`.

8/50 families reviewed and committed. Latest integration: hung-curtains.

[Latest visual evidence](.runtime/model-quality/melos-reference/hung_curtains-approved/comparisons) · [Native verification](.runtime/model-quality/melos-reference/hung_curtains-native.log) · [Pack progress](MODEL_QUALITY_PROGRESS.md)

## Resume work

Read this checkpoint and query the current pack from the workspace root.
Add `--family` with the ledger ID or exact sprite ID to show one family's evidence.

```sh
python3 .tools/pz-model-packs/quality_tracker.py --pack cjsMelosTilesForMiles3DModels --limit 12
```

- Compare every variant to its source and inspect the actual exported front, rear, side and assembled views. Run native loading and relevant geometry checks per family.
- Group visually reviewed families from the same pack into one integration. Before committing, build the whole pack and run native, atlas, regression and outside-family checks once for that integration. Fix and recheck any failures before crediting the families.
- Keep detailed evidence on disk and fetch only the entries needed for the current work. Preserve verified mod/config rollback copies and install complete packs with the game closed.

The [family ledger](.model-quality/progress.json) records exact completion. The [builder archive](.model-quality/agent-work.json) preserves earlier drafts and handoffs.
