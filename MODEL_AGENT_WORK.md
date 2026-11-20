# CJS model work checkpoint

Codex handles the catalogue solo.

**Current pack** `cjsPertsPartyTiles3DModels` at reviewed asset commit `e7c243fd5028c3b1afd13010c265a60295f39b33`.

8/8 families reviewed and committed. Latest integration: reference.

[Latest visual evidence](.runtime/model-quality/perts-reference-pack-review-v1) · [Native verification](.runtime/model-quality/perts-reference-parent/integration-build.log) · [Pack progress](MODEL_QUALITY_PROGRESS.md)

## Resume work

Read this checkpoint and query the current pack from the workspace root.
Add `--family` with the ledger ID or exact sprite ID to show one family's evidence.

```sh
python3 .tools/pz-model-packs/quality_tracker.py --pack cjsPertsPartyTiles3DModels --limit 12
```

- Compare every variant to its source and inspect the actual exported front, rear, side and assembled views. Run native loading and relevant geometry checks per family.
- Group visually reviewed families from the same pack into one integration. Before committing, build the whole pack and run native, atlas, regression and outside-family checks once for that integration. Fix and recheck any failures before crediting the families.
- Keep detailed evidence on disk and fetch only the entries needed for the current work. Preserve verified mod/config rollback copies and install complete packs with the game closed.

The [family ledger](.model-quality/progress.json) records exact completion. The [builder archive](.model-quality/agent-work.json) preserves earlier drafts and handoffs.
