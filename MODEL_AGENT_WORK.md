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

Done: 01_45, 01_56, 02_11, 01_60, 01_44, 01_57, 01_34, 01_58, 01_61, 01_63,
02_50, 01_9, 01_47, 01_27, 02_21, 01_50, 02_7, 02_5, 01_42, 01_52, 01_24,
01_32, 01_26, 01_54, 01_43, 01_28, 01_53, 01_46, 01_41, 02_59.

The salvage queue is empty. Next: the other Junkstacks sprites (built by
`community_junkstacks1/2` as flat-swatch boxes), worst built fit first, each
a fitted-part module routed through `PILES` in
`community_salvage_reference.py`; they pack on split `junk-piles-N` pages.
Done: 02_15, 02_28 (0.94), 01_20 (0.93; thin legs cap the score), 01_38,
02_40, 02_38, 01_59, 02_12, 01_25, 01_62, 01_35, 01_6, 02_8, 01_4, 01_29 (0.94; the stove overhangs the tile), 01_21, 01_51, 02_32, 02_34,
01_33, 02_0, 02_20, 02_52, 01_40, 01_5,
02_29, 02_36, 02_44 (0.95), 02_2, 02_54, 02_9, 01_22, 01_49, 01_17, 01_23, 01_3, 02_1, 01_11, 02_63, 02_35, 02_56, 01_12, 01_1, 01_30, 01_14, 02_47, 02_24, 01_55.
Queue:
01_16, 02_30, 01_37, 02_45, 02_19, 01_2, 02_3,
01_10, 02_51, 02_37, 02_39, 02_62, 02_6, 01_0, 02_61, 02_18, 02_46, 01_39,
02_43, 02_22, 01_48, 01_8, 02_49, 01_19, 02_42, 02_27, 01_18, 01_36, 02_33,
02_16, 01_13, 01_15, 02_25, 01_7, 02_14, 02_17, 02_23, 01_31, 02_4, 02_60,
02_26, 02_41, 02_31, 02_13, 02_53, 02_48, 02_10, 02_57, 02_55, 02_58.
Then survey DylansToppledFurniture, trash_containers_tk, DylansOvergrown,
DylansGardenStuff and the rest by eye (scores alone mislead on multi-tile
wrecks such as junkyard_singles).
