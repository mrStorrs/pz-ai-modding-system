# CJS model work checkpoint

Codex handles the catalogue solo.

**Current pack** `cjsHavenFall3DModels` at reviewed asset commit `e1c01cbab360f2a268fe1cdd0becf07020c9d244`.

Paused at 57/252 HavenFall families. The next group covers 32 Storage-01 cabinet, counter and carton variants. Start with [refined-v1 evidence](.runtime/model-quality/havenfall-storage01-furniture-parent/refined-v1/comparisons). It passes family native loading and support checks. The alternate paint trial exceeded the standalone atlas budget. Finish source-fit review and verify the group in the packed build.

[Latest visual evidence](.runtime/model-quality/havenfall-market-storage-props-pack-review-v1) · [Native verification](.runtime/model-quality/havenfall-market-storage-props-parent/full-build-v4.log) · [Pack progress](MODEL_QUALITY_PROGRESS.md)

## Resume work

Read this checkpoint and query the current pack from the workspace root.
Add `--family` with the ledger ID or exact sprite ID to show one family's evidence.

```sh
python3 .tools/pz-model-packs/quality_tracker.py --pack cjsHavenFall3DModels --limit 12
```

- Compare every variant to its source and inspect the actual exported front, rear, side and assembled views. Run native loading and relevant geometry checks per family.
- Group visually reviewed families from the same pack into one integration. Before committing, build the whole pack and run native, atlas, regression and outside-family checks once for that integration. Fix and recheck any failures before crediting the families.
- Keep detailed evidence on disk and fetch only the entries needed for the current work. Preserve verified mod/config rollback copies and install complete packs with the game closed.

The [family ledger](.model-quality/progress.json) records exact completion. The [builder archive](.model-quality/agent-work.json) preserves earlier drafts and handoffs.
