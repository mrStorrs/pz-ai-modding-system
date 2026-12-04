# CJS model work checkpoint

Codex handles the catalogue solo.

**Current pack** `cjsWillowbrookBastion3DModels` at reviewed asset commit `4611dfb4a62473e57315b5eeed90200b17abb1de`.

All 14 packs reviewed and installed. The ledger has 1,849 families and 7,091 variants.

[Latest visual evidence](.runtime/model-quality/willow-reference/final_assets-approved/comparisons) · [Native verification](.runtime/model-quality/willow-reference/final_assets-native.log) · [Pack progress](MODEL_QUALITY_PROGRESS.md)

## Resume work

Read this checkpoint and query the current pack from the workspace root.
Add `--family` with the ledger ID or exact sprite ID to show one family's evidence.

```sh
python3 .tools/pz-model-packs/quality_tracker.py --pack cjsWillowbrookBastion3DModels --limit 12
```

- Compare every variant to its source and inspect the actual exported front, rear, side and assembled views. Run native loading and relevant geometry checks per family.
- Group visually reviewed families from the same pack into one integration. Before committing, build the whole pack and run native, atlas, regression and outside-family checks once for that integration. Fix and recheck any failures before crediting the families.
- Keep detailed evidence on disk and fetch only the entries needed for the current work. Preserve verified mod/config rollback copies and install complete packs with the game closed.

The [family ledger](.model-quality/progress.json) records exact completion. The [builder archive](.model-quality/agent-work.json) preserves earlier drafts and handoffs.

## Community salvage junk-pile rebuild

Rebuilding `cjsCommunityTilePack3DModels` salvage piles as fitted-part
generators, worst built fit first, three per batch. Method: "Junk piles" in
`.codex/skills/zomboid-model/references/family-lessons.md`.

Done: 01_45, 01_56, 02_11, 01_60, 01_44, 01_57.

Queue (sprite `DylansJunkstacks<ID>`, current built fit, scene function):

| ID | Fit | Scene | ID | Fit | Scene |
|---|---|---|---|---|---|
| 01_34 | 0.898 | chair_and_radio | 01_27 | 0.944 | tool_dresser |
| 01_58 | 0.902 | salvage_shelf | 02_21 | 0.947 | fenced_salvage |
| 01_61 | 0.914 | medical_cart | 01_50 | 0.949 | generator_table |
| 01_63 | 0.917 | fenced_salvage | 02_7 | ≥0.95 | shipping_crates |
| 02_50 | 0.919 | crt_table | 02_5 | ≥0.95 | blue_door |
| 01_9 | 0.933 | oven_and_tv | 01_42 | ≥0.95 | flagged_fridge |
| 01_47 | 0.937 | salvage_shelf | 01_52 | ≥0.95 | tire_dresser |

Then, all ≥0.95 but still textured boxes: 01_24 pallet_rubbish, 01_32
salvaged_door, 01_26 green_cabinet, 01_54 tv_cabinet, 01_28 pipe_carton,
01_53 stacked_ovens, 01_46 boxed_tires, 01_41 signed_dresser, 01_43
salvaged_door, 02_59 stacked_cartons. Remove a row when its batch installs.
