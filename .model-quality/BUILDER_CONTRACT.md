# Builder refinement contract

Updated by CJ's instruction on 2026-11-17: keep nine builders plus the parent. Builders now build AND refine each assigned family against the original reference before final handoff. This supersedes earlier initial-draft-only instructions in task files and conversation history.

## Builder model

Use `gpt-6-luna` with reasoning effort `high`, explicitly configured when starting a builder. Do not rely on inherited/default settings. Keep nine builders plus the parent (ten active threads); the parent retains independent review and all final fixes. A model change resumes preserved, checkpointed work without returning final-review fixes to builders.

## Ownership and rolling delivery

- Each builder owns only its assigned scratch directory. You are not alone; preserve other edits. Read your TASK.md for exact sprites and responsibility. Before the first write on every resumed turn, read `.model-quality/agent-work.json` and select your canonical agent’s single `Refining` assignment; its `artifacts/TASK.md` is the only current write scope. A previous final report or compacted context never reopens a handed-off family. `Parent finishing` families and `.PARENT_HANDOFF_FROZEN.json` markers forbid further builder edits; the parent alone applies their final fixes.
- Iterate on your own family through modeling, actual export, visual comparison and correction. The parent remains the final reviewer, final fixer, integrator and committer. No production/worktree/live/save/config/Git changes, desktop/game launch, or subagents.
- Keep all nine builder lanes available. Each family moves independently; no full-batch waits. After independent review, a builder immediately receives a different family when the result is approved or the parent takes exclusive ownership of remaining final work. An unapproved parent-finishing family stays in the parent queue and is never counted complete; pack integration does not gate handoffs.
- Inspect helper modules before importing: imports execute module-level code. Never import a legacy QA runner that writes, mutates files or executes tests at import time. The import-safe closure/contact helpers are in `.runtime/model-quality/erikas-trash-parent/closure.py` and `parent_support.py`; verify their current code before reuse and run new QA only in your assigned lane.
- Once a ready/final report is sent, freeze that exact tested generator, report and export while awaiting handoff. Do not begin another trial after announcing readiness; the reported source must match the tested artifacts.
- Drafts and self-refined candidates are not counted complete. Only parent-reviewed, verified local commits enter the completion ledger. No final-review fixes are delegated back to builders; the parent owns that last pass.

## Refinement loop

Keep a source snapshot before scripted generator rewrites. Export the exact tested generator with the review artifacts; source hashes alone cannot restore an overwritten file.
The generator `make()` API must return `(Mesh, description_string)`. Keep diagnostics in the report or a separate artifact; a dictionary description fails full-pack integration.

Do not exempt horizontal soil planes or three-valence edges from closure checks. Soil is a finite supported volume; validate every exported triangle and every intended solid with the same directed-edge rules.
A source-visible thin structure can have no pixels above alpha128 because of subpixel coverage. Do not dismiss visible strands, pale details or hardware using an alpha cutoff alone. Inspect the alpha-composited original, spatial continuity and physical context; distinguish genuine structure from a cast shadow or fully transparent leftover RGB. Preserve supported thin structures with bounded real geometry and compare their actual alpha-aware exported appearance. Record genuinely unresolved source ambiguity.

1. Inspect every original source facing/content variant and complete metadata. Make a checklist of visible silhouette, dimensions, pose, supports/openings, contents, colors and defining details. Names can be misleading.
2. Build real finite reference-shaped geometry and original sampled finishes. Preserve known opposite-side details and actual content variants. Do not replace observable shapes with generic blocks, mannequins or a photo on a depth box. Restrict finish recovery/inpainting seeds to the physical surface footprint; matching colors elsewhere in a sprite can copy unrelated objects.
3. Export the actual OBJ/MTL/PNG/bindings. Compare every facing and full multi-cell assembly with original art and installed-before models, including front, rear and side views. Use fixed-scale source-projection overlays to verify anchors and proportions; independently fitted thumbnails can hide errors.
4. Inspect your rendered images yourself, identify the largest visible differences, then correct them and regenerate. Repeat until no obvious fixable reference mismatch remains in shape, pose, color, placement, contents or finish. Do not hand off a first draft with a list of anatomy, fit, UV or material fixes for the parent. Prioritize source-visible improvements over polishing unobservable details.
5. Validate the final serialized exports: exact sprites and properties, native loader, local material UV bounds before atlas packing, finite outward faces/normals, real openings, closed volumes where appropriate, no duplicate surfaces, actual intended limb/core/handle/bracket/fixture joints (closed shells alone can still float apart), grounded supports and verified wall/ceiling/support contact in actual renderer coordinates (2D fitting alone cannot settle depth), exclusive grid ownership, cold/warm consistency and unchanged source images. Keep <=5000 triangles per sprite and modest source-resolution textures.
6. Hand over a self-refined candidate with source/actual-export comparisons, fixed-scale overlays, a short record of discrepancies corrected, counts and checks, and remaining evidence-based limitations. Distinguish inferred hidden details and genuinely unresolved source ambiguity from fixable unfinished work. If matching is blocked, report what you attempted and the concrete constraint; do not claim a match or bypass a check.

The parent independently verifies the result and personally applies remaining final touches. Static/native validity does not establish measured game performance or in-game behavior.

Measure actual atlas allocation as well as triangle count. Prefer shared cropped texture fields for continuous surfaces over per-triangle images: padding and power-of-two pages can dominate memory. Keep real normals and verify exported color/alignment after exposure baking.

For source-projected finishes, use pixel-center raster samples and the actual texture sampler's half-texel convention consistently. Check actual-export source alignment; edge-coordinate sampling can shift small fittings and upholstery even when silhouettes agree.

`Mesh.face` local UVs use image-top-origin V. `Atlas.uv()` flips V once when writing OBJ, and `read_obj()` restores image-top-origin sampling; do not preflip source V. If opaque geometry looks missing in a textured export, compare a neutral opaque render before changing source-measured dimensions.

Actual OBJ UVs read back from an atlas are globally normalized; sample u*width,v*height within the owning page rectangle directly, retaining page offsets when combining atlases. The local-material half-texel transform must not be applied twice. Use the corrected shared renderer and regenerate final QA after sampler changes.

Use an independent original-camera check for every individual section: `U=64+64*(X-Y)`, `V=224+32*(X+Y)-78.383666*Z`. When composing original 128x256 canvases, add only `64*(gx-gy),32*(gx+gy)` to the shared canvas origin; the source image already contains its 64-pixel local anchor. An extra 64 on both source and model can hide a half-tile placement error. Confirm individual local bounds separately from whole/fitted previews.

Count and mark each source bay, shelf and support on the original before modeling, then check those same interior landmarks on the serialized export. A high outer-silhouette IoU can hide extra shelves behind projected source paint.

Check corresponding floor, cap, rim and panel-corner positions as well as the overall silhouette. Matching outer bounds can hide a wrong front/side depth split or carcass height. Recover the observed source corners at a common physical floor/height, verify real support independently, and retain the original grid ownership.

Edge valence two and positive total volume do not prove consistent outward winding. Require opposite directed pairs on every shared edge, including cavity ceilings, floors and side walls; verify actual serialized openings with rays to their real inner surfaces.

Projected texture cache keys must distinguish source variants when base material names are shared; include the source/facing namespace and verify material pixel bytes in cold, warm and reverse build order.

For solid furniture, always compare neutral opaque geometry in the fixed source camera and front/rear/side views. Source alpha must not conceal excess geometry or substitute for real openings.

Audit every intended solid component separately, including finite leaf/flower volumes. Positive aggregate volume does not excuse open leaf sheets whose reverse faces disappear; use lean closed tetrahedra/prisms and reduce redundant leaf count to keep the triangle budget.

Solve corresponding physical landmarks jointly across genuinely matching source facings before fitting contents or carcass depth. A diagonal arrangement in an isometric image does not imply staggered world depth; verify tier heights and distinct container sizes independently.

A final report must account for every major source-visible feature in its initial checklist, with the actual export evidence. A substantially wrong observed crown, console, pose or finish remains unfinished work; iteration count or slow improvement alone is not an external constraint. Continue refining the current unfrozen assignment before handoff. Never reopen a frozen family to satisfy this rule.
