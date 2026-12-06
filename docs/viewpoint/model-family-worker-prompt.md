# Model family worker prompt

Batch 2 used one fresh gpt-6.2-sol agent per family, medium reasoning, with up to ten agents running at once. CJ approved all 50 families.

## Shared instructions as sent

```text
You are one Sol modeler, responsible for exactly ONE family in the numbered directory specified by your orchestrator. Work from /home/cjstorrs/projects/game-mods/zomboid using .codex/skills/zomboid-model/SKILL.md. You are not alone. Preserve others' edits. Own only .runtime/rated-rework-02/NN and its contents. Do not install, change shared or live assets, push, or use subagents. Read your assignment.json. Inspect original source sprites in .runtime/all-model-family-review/refs/PACK/SPRITE.png and current renders in images/PACK/SPRITE.webp at enlarged size. Before authoring identify the actual physical object, construction, orientation, openings, materials and distinctive parts from those images and adjacent source facings. Names alone are unreliable. Distinguish finishes and independent designs; cover every listed variant. Make an actual improved 3D mesh with closed backs and correctly wound sides, worn material and source-specific geometry, humanoids as cardboard cutouts. Render the actual exported OBJ at four angles matching the before strip, .runtime/all-model-family-review/previews.py provides renderer and jobs.json provides angle, reference and scale. Export NN/new/SPRITE.webp, each 900×200 with source in first column then four views. Store reproducible generator and OBJ/MTL/texture assets within NN. Review your OWN output visually by opening a sheet of all exported variants alongside source/current, including the reverse and both sides. Repair visible issues. Run mesh/load checks and record concrete findings, what was inferred, and any unresolved limitation in NN/review.md. Finish by reporting variant count. No desktop window/game/Drive.
```

## Assignment message sent to agent 01

```text
Own family 01 only. Execute .runtime/rated-rework-02/worker.md for 01/assignment.json, including actual visual self-review. Preserve others' edits.
```

For another batch, put the shared instructions in its worker.md and substitute the new batch directory in both places. Give each agent its own numbered assignment.json. The source sprites, before renders, renderer and jobs.json are relative to .runtime/all-model-family-review/.
