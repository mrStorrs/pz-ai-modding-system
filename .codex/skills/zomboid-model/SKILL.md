---
name: zomboid-model
description: Create and validate lightweight Project Viewpoint 3D model packs for Project Zomboid map/mod furniture and decorations, including missing custom-tile furniture, doors, gates, wall details, and inventory spawn commands.
---

# Zomboid Models

Build actual Viewpoint model assets from the target mod's verified tile data and
art. Preserve the source mod and save-facing sprite IDs. Scope coverage to the
requested objects; furniture work does not imply replacing entire buildings,
terrain, loot, or collision rules.

## Workspace and safety

- Read workspace `AGENTS.md`, `b42.20-codex-instructions.md`, and the local
  `zomboid-modding` skill. The active-build section takes precedence over old
  version notes and directory names. A model pack that only supplies meshes,
  textures and bindings is not a map mod: inspecting source-map furniture does
  not trigger map-install/cell-rollout procedures. Apply map instructions when
  actually changing map payloads or map enablement.
- Keep models in **CJS <Target Name> 3D Models**, folder/ID
  `cjs<TargetName>3DModels`, repo `pz-cjs-<target-name>-3d-models`.
  Require the target and Viewpoint, not its tweaks mod. Keep gameplay/map
  repairs in the separate tweaks mod.
- Inspect the installed Viewpoint JAR and a working pack before choosing an API.
  Workshop-first checks apply to source art, tiledefs, and existing model packs.
- Build updates in a separate Git worktree. CJ authorizes installing model-only
  updates while the game runs. Verify rollback copies of the mod and relevant
  configuration, replace each asset atomically, and publish the manifest after
  its dependencies. Keep the user's game running. Verify disk installation
  separately from Viewpoint reloading the pack. Follow CJ's save-backup preference.
- Ship only what the pack's build produces. Never copy generated OBJs or atlas
  pages into a pack from a one-off installer: that is how the Community pack
  drifted from its build. A group that needs its own finishes and page belongs
  in `named_pages.py`. Before installing, run
  `python3 .tools/pz-model-packs/check_reproducible.py OWNER PACK_WORKTREE`; it
  must report that the build reproduces HEAD exactly. `pack_equivalence.py`
  compares two packs model by model when a layout change is intended.
  Generators share one texture dictionary and the first writer of a key wins:
  give per-sprite finishes per-sprite keys.

## Required workflow

Follow these steps for every new or rebuilt family. The rules below and
`references/family-lessons.md` refine them; they do not replace them.

1. **Identify the object.** Name the real-world object type and list its parts,
   supports and openings from the source art, e.g. "A-frame barricade: two
   trestles of front and rear plank legs, hinge caps, lamps, front sign, rear
   board". Record the number of whole objects before counting legs, shelves or rails.
   For touching objects such as paired wheels, check that a side or rear view shows the separation.
   For an invisible fixture, trace the placed sprites near the player across floors and adjacent squares.
   Render the bound pieces together in each placed orientation and check joints and span continuity.
   For a targeted addition, verify unrelated meshes and atlas pages remain byte-identical.
   For paint, trim or attachments on another object, identify the host sprite
   from the placed tile stack. Resolve its binding across the active Viewpoint
   packs, including third-party packs enabled in the live profile. Render the
   finish on that host from both sides with depth testing. Use the native
   fallback for comparisons only when the host has no active replacement.
   Model every humanoid object as a cardboard cutout, including mannequins,
   human-shaped statues and humanoid robots such as the bar robot. Trace the
   figure's silhouette and openings into a thin, closed board. Use the source
   figure art on the printed front, preserving its pose, colors and grime.
   Give the back and cut edges a cardboard finish. Preserve any separate base
   or fixture as solid geometry. Check the exported front, back and both edges
   with backface culling enabled so a missing face is visible in review.
2. **Build one assembly in world space.** Write a parametric canonical model
   (named dimensions in tile units, origin at the tile centre, Z up) made of
   closed, supported solids. Derive the other facings by turning that assembly;
   do not keep separate hand-typed coordinate tables per facing.
3. **Fit forward; never back-project pixels.** Fit the dimensions with
   `.tools/pz-model-packs/source_fit.py`: render the model in the fixed game
   projection, compare it with the sprite (`score`, `overlay`) and adjust the
   parameters (`fit`) until silhouette and part masks agree. Do not place
   individual source pixels at guessed depths or planes: every guess bends the
   geometry where it meets another guess.
4. **Map prints onto their own faces.** Use `source_fit.rectify` with a
   `row_span_mask` of the print so only print pixels land on the face. Inspect
   each facing's rectified texture before export.
5. **Pass the review gate.** `review_family.py` scores every sprite and fails
   below fit 0.95 (`source_fit.MIN_FIT`, a 1 px boundary-tolerant F-score; raw
   IoU is reported too). Inspect the `source_fit/` overlays (red: model only;
   blue: source only) as well as the front/rear/side comparisons; a passing
   score does not prove correct structure. The scorer treats dark pixels below
   alpha 200 as floor shadow, so check overlays of dark translucent art. Use
   `--fit-exception REASON` only when a correct model cannot match the sprite
   (art outside its own tile, partial multi-square pieces, translucent
   effects); the reason is recorded in coverage.
6. **Score the shipped meshes.** After the integration build, run
   `python3 source_fit.py built SPRITES --pack WORKTREE` and require the same
   scores as the generator review. Package wrappers (for example
   `cathaya_fixtures/signs.py` `FITS`, print recolors, `paint_observed_faces`)
   can still shear, rescale or repaint a mesh; remove stale wrapper tuning when
   a generator is rebuilt.
7. Complete the verification and delivery steps below.

## Pace for catalogue batches

- Record the start time when picking up a design. Iterate on its own four-angle preview. Once its structure, source wear and required checks pass, queue it for integration. Each additional polish pass needs a specific visible defect or failed check.
- Use **10 minutes on one design or two unsuccessful fixes for the same defect**, whichever comes first, as the default checkpoint. At the next action boundary, tell CJ what is failing and how many designs have reached the current batch milestone. Save the best candidate, comparison and remaining defect in the ledger. If the fix is still open-ended, move to the next independent design and revisit the open item before catalogue close-out.
- Integrate ready designs from the same pack together. Run the full build, native loader, atlas budget, semantic comparison and reproducibility check on the integration. Inspect each changed design's actual exported views before installation. When CJ requests email updates, count distinct designs toward the interval after verifying the live files.

## Catalogue before modeling

Read the selected binary `.tiles` definitions as authoritative, checking the
`tdef` header and complete parse. Text exports help inspection but can drift.
Enumerate `IsMoveAble`, `GroupName`, `CustomName`, `Facing`, `MoveType`, attached
wall flags, `SpriteGridPos`, `Surface`, and dimensions. Match sprites to packed
textures, including trim offsets and original image size. Produce contact sheets
and inspect them before designing geometry. Missing pixels are a source-data
issue; do not invent substitute art without reporting it.
Measure the visible alpha silhouette, not just the packed rectangle: source
sprites can contain large transparent margins. Check source pixels for each
color variant; upstream color labels can disagree with the actual artwork.
Require an explicit source-color rule for every material. A fallback foliage predicate can paint nails or hardware green where source leaves overlap them.
Before a scripted generator rewrite, preserve its last valid source. Review exports must retain the exact tested generator and reject source changes during the run; compile the captured bytes instead of trusting timestamp-based Python caches.
The generator `make()` contract is `(Mesh, description_string)`; a metadata dictionary can pass older family previews but fails the full pack builder’s string-prefix checks.

Pad fixed-camera comparisons to contain the entire projected model and assert those bounds. A clipped source canvas can falsely improve overlap by hiding excess geometry during scale or position fitting.

Record every requested sprite as modeled, already supported, or explicitly
unresolved. Do not claim complete coverage from family counts alone. Separate
wall signs/art, floor decals, freestanding objects, and multi-square pieces.
For multi-square furniture, preserve each piece's origin and placement; binding
the whole object to every piece duplicates geometry.

Family-specific lessons (plants and planters, doors and gates, placement
offsets and stacks, textures and atlases, multi-square assemblies, curved parts
and chains, projected finishes) are in `references/family-lessons.md`. Read the
sections relevant to the family before modeling it and before review.

## Model and binding contract

The confirmed 0.1.7-rc4 path uses OBJ + MTL + PNG and a `package.properties`:

```properties
id=cjs-example-3d-models
name=CJS Example 3D Models
format=1
model.cabinet=cabinet.obj
bind.example_tiles_0=cabinet,0,0,0,0,1
```

A bind contains `model,degrees,x,y,z,scale`. OBJ coordinates are world X/Y with
Z up. The installed loader transforms them to `(-x,z,-y)` and reverses triangle
winding. Use outward source faces/normals and validate the loader's output.
Record semantic part ranges when authoring them; never infer face indices from a primitive's triangle count. Check that glass and bezels remain inside their actual housings in opposite views: connectivity alone cannot detect a protruding screen.
For a canonical south-facing model, confirmed turns are S=0, E=270, N=180, W=90.
Verify against source art instead of inferring direction from index order.
Offsets are world-space tile units. Keep the floor at Z=0 for floor-standing
objects; account for wall and tabletop placement separately.
The confirmed renderer centers tile-model origins at square X/Y plus 0.5. For
verified north/west wall-mounted art, check local Y/X near -0.5 with appropriate
face clearance (the established planar-art default is -0.47). A 2D source fit can
hide half-tile wall gaps by trading depth against XY/Z; verify actual support
contact independently. Attachment flags alone do not establish object type.

Register once on `Events.OnGameStart` using:

```lua
Viewpoint.ModelPacks.register("cjsExample3DModels", "media/models/package.properties")
```

Use the model mod's ID. Fail clearly if registration fails when Viewpoint is a
required dependency. A nightly legacy pack may need selection in Viewpoint's
addon manager; enabled PZ load lists alone do not prove pack selection. Do not
edit consent records to bypass that selection.

Use bounded, offline-generated geometry, shared textures/materials, modest
polygon counts, and deterministic builds. Recreate volumetric objects in 3D
from the reference. Model each visible part, opening, and depth change that
defines the object. Keep whole-sprite projection off volumetric meshes. Map
cropped source art to the specific surface it belongs to, such as screen
glass, labels, or upholstery. Thin wall art and decals can use planar surfaces.
Avoid per-frame Lua, scene scans, runtime texture extraction, or object mutation.

For planar art on the confirmed 128×256, 2× sprite canvas, the local projection
is `screenX=64*(X-Y)+64`, `screenY=224+32*(X+Y)-78.383666*Z`. Retain packed trim
offsets when deriving UVs/geometry; verify the projection for other scales.
Mirror pixel indices with `width-1-index`, but continuous projected coordinates
with `width-coordinate`; apply the pixel-center conversion exactly once.
`source_fit.project` implements this projection for every canvas scale.

## Verification and delivery

- Run the installed Viewpoint manifest parser and mesh/MTL/PNG loader against
  every model. Check coverage, finite vertices, normals/winding, non-degenerate
  triangles, UVs, bounding boxes, dependency paths, and texture memory/budgets.
  `mods/cjsGrapeseed3DModels/tests/` is a local example; inspect current APIs before
  reusing its reflective test harness.
- Treat coverage and visual quality as separate gates. Before shipping a family,
  compare its source art, previous model and rebuilt whole assembly from front,
  rear and side. Preserve color/content variants even when gameplay labels are
  identical. Use other source facings to recover observed side finishes before
  treating an opposite surface as hidden or painting it plain.
  Check proportions and anchors with fixed-scale source-projection overlays;
  independently fitted thumbnails can hide an incorrect pose or placement.
- Inspect each object's native-size sprite and enlarged export for the location,
  color and strength of wear. Compare lids, vertical streaks, chipped edges,
  hems and ground-contact grime separately across all modeled sides. Sample
  the appropriate material from source facings and keep cleaner variants distinct.
  Follow a recognizable source mark onto the same physical part in each available
  facing. Inspect plain panels and curved surfaces for copied vents, bolts or
  repeating streaks. Smooth color noise alone cannot reproduce a localized stain.
- For individual-sprite batch sheets run `compare_furniture.py BEFORE_REPO
  AFTER_PACK OUTPUT --batch RECIPE --revision PRE_EDIT_COMMIT --art SOURCE_PACK`.
  The JSON recipe contains a title and a designs object mapping each label to its
  ordered sprite IDs. Its first sprite goes on the design sheet and additional
  facings go on the variant sheet. Keep the recipe and baseline SHA with the
  evidence. Verify multi-piece furniture as a complete assembly as well.
- A high source fit only proves the outline. A model of textured boxes, or
  one whose hidden faces reuse stretched front art, fails review. Model the
  parts that define the object (drawers, pulls, latches, open crates, legs).
  Hidden faces keep the same part's finish and wear, never a clean blur:
  rebuild them from reshuffled strips of a visible panel without painted
  features (`_weathered` in the reference). Do not mirror painted features
  onto them. Rectify worn finishes with `nearest=True`; bilinear sampling
  averages away the sprite's grime.
  Judge a large close-up render as well as the 220 px sheets.
  `community_filing_cabinet_pile.py` is the reference junk-pile rebuild;
  the pile workflow and `pile_tools.py` are under "Junk piles" in
  `references/family-lessons.md`.
- Native parsing and low polygon counts do not establish good visuals or
  measured runtime performance.
  Compare source art with actual OBJ previews: empty-view checks cannot detect
  a wrong object type, floating floor furniture or a missing composite part.
  Gameplay names can be misleading (a lamp holder may be a table). Keep original
  properties intact and record render-only interpretation separately. Run
  undefined-name and used-before-assignment checks (Ruff F821/F823) on offline
  generators as well as complete native builds; loop variables can shadow helpers.
  `WallObject` describes placement, not planar geometry: mounted cabinets and
  toilets still need volume. Restrict special-case geometry to verified sprites;
  generic decoration names can cover bottles, clocks and figures in one sheet.
- Apply `zomboid-review`, verify layout and live links, review the diff, and
  create local commits covering only task changes. Do not push without a user
  request. Distinguish completed static checks from remaining in-game checks.
- Provide copy/paste inventory spawn commands for representative families:

```lua
local i = instanceItem("Moveables.Moveable"); assert(i:ReadFromWorldSprite("example_tiles_0")); getPlayer():getInventory():AddItem(i)
```

This follows the active game's moveable creation path. These are furniture
items; place them with the furniture placement tool to see the world model.
Test all supported orientations, pickup/replacement, container access, wall
alignment and multi-piece assembly as relevant. Do not inject test objects into
the user's save on your own. Record user confirmations as runtime evidence.

## Maintain the offline HTML family review

The reusable [HTML template](assets/family-review.html) owns the layout, navigation and save logic. The [Python builder](scripts/build_family_review.py) embeds the batch data and images. Edit those two tracked files when the workflow changes. Keep generated decks and returned feedback in the batch workspace.

- For delegated batches, use the [saved worker prompt](../../../docs/viewpoint/model-family-worker-prompt.md). Assign one family per worker, have each worker inspect every exported variant, then combine the batch into one deck.
- Show **one family per page**. The variant selector changes the original isometric reference and the matching **Current** and **New** four-angle renders together. Keep their camera order, scale and orientation consistent. Include the modeler’s review and an assembled view for multi-tile objects.
- Give each family a stable `queue_id`, a pack, a label and an ordered `variants` list of `[sprite, "pack-folder/sprite"]` pairs in `batch.json`. Preserve batch order once shared. Each numbered directory (`01/`, `02/`, …) supplies `review.md`, `new/SPRITE.webp` and, when applicable, `assembly.png`. Both render strips are 900 × 200 with the source in column one and the four exported views in the remaining columns. The catalogue supplies `refs/PACK/SPRITE.png` and `images/PACK/SPRITE.webp`.
- Build with Python and Pillow from the skill directory using `python3 scripts/build_family_review.py BATCH_DIR CATALOGUE_DIR OUTPUT.html --title "Batch review"`. Use a fresh output filename. For a correction, include only the rejected families, retain their queue IDs, and add `--previous-batch ORIGINAL_BATCH_DIR` so **Current** shows exactly what the reviewer rejected.
- Start new and correction decks on family one with zero ratings. Left means Bad and right means Good. Keep checkboxes, swipe, variant and pack selection, and a family note box. Saving downloads a self-contained rated HTML that can be reopened or shared offline. Preserve the cursor, selected variant, notes, ratings, and the sprite selected when each note or rating was made.
- To process returned feedback, read the saved file’s `state` and `catalog` JSON blocks. A rating key is a zero-based index into **that file’s** catalogue. Resolve it to `queue_id` and use `noteVariants` or `ratedVariants` to locate the sprite. Keep the returned HTML as the original feedback. On approval, record the batch and asset revision for each `queue_id`. Integrate the approved retry when it supersedes an earlier version.
- After template changes, open a freshly built deck offline. Check all three images for every variant, change variants, type a note containing `</script>`, and use both arrow ratings. Save and reopen partway through and again after completion. Verify ratings, notes, variant identity and completion survive. When a background Firefox tab is requested, verify the deck opened without changing the active tab or window focus.
