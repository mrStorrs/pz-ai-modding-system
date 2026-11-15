---
name: zomboid-model
description: Create and validate lightweight Project Viewpoint 3D model packs for Project Zomboid map/mod furniture and decorations, including missing custom-tile models and inventory spawn commands.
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
- Do not edit a live-linked project while the game runs. Build in a separate
  Git worktree; install only after the game closes. Do not close the user's game.
  Keep verified mod/config rollback copies. Follow the user's save-backup
  preference; do not create unsolicited save backups.

## Catalogue before modeling

Read the selected binary `.tiles` definitions as authoritative, checking the
`tdef` header and complete parse. Text exports help inspection but can drift.
Enumerate `IsMoveAble`, `GroupName`, `CustomName`, `Facing`, `MoveType`, attached
wall flags, `SpriteGridPos`, `Surface`, and dimensions. Match sprites to packed
textures, including trim offsets and original image size. Produce contact sheets
and inspect them before designing geometry. Missing pixels are a source-data
issue; do not invent substitute art without reporting it.

Record every requested sprite as modeled, already supported, or explicitly
unresolved. Do not claim complete coverage from family counts alone. Separate
wall signs/art, floor decals, freestanding objects, and multi-square pieces.
For multi-square furniture, preserve each piece's origin and placement; binding
the whole object to every piece duplicates geometry.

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
For a canonical south-facing model, confirmed turns are S=0, E=270, N=180, W=90.
Verify against source art instead of inferring direction from index order.
Offsets are world-space tile units. Keep the floor at Z=0 for floor-standing
objects; account for wall and tabletop placement separately.

Register once on `Events.OnGameStart` using:

```lua
Viewpoint.ModelPacks.register("cjsExample3DModels", "media/models/package.properties")
```

Use the model mod's ID. Fail clearly if registration fails when Viewpoint is a
required dependency. A nightly legacy pack may need selection in Viewpoint's
addon manager; enabled PZ load lists alone do not prove pack selection. Do not
edit consent records to bypass that selection.

Use bounded, offline-generated geometry, shared textures/materials, modest
polygon counts, and deterministic builds. Volumetric furniture needs real
geometry; thin wall art or decals can use appropriately placed planar surfaces.
Avoid per-frame Lua, scene scans, runtime texture extraction, or object mutation.
Preserve user-confirmed models when expanding coverage.

For planar art on the confirmed 128×256, 2× sprite canvas, the local projection
is `screenX=64*(X-Y)+64`, `screenY=224+32*(X+Y)-78.383666*Z`. Retain packed trim
offsets when deriving UVs/geometry; verify the projection for other scales.
Grapeseed pole signs can carry wall-attachment flags despite standing on the
ground. Inspect the pixels and object type before choosing a wall plane, and
check the pole's visible base against Z=0. Missing `Facing` also needs artwork
inspection rather than an assumed index-to-rotation rule.

## Verification and delivery

- Run the installed Viewpoint manifest parser and mesh/MTL/PNG loader against
  every model. Check coverage, finite vertices, normals/winding, non-degenerate
  triangles, UVs, bounding boxes, dependency paths, and texture memory/budgets.
  `cjsGrapeseed3DModels/tests/` is a local example; inspect current APIs before
  reusing its reflective test harness.
- Inspect rendered previews, including rear and side views for volumetric
  objects. Mod-authored tile-depth boxes often depend on sprite alpha and
  are coarse occlusion proxies, not finished furniture meshes. Exporting them
  directly can leave holes or turn chairs into blocks; inspect the actual
  generated OBJ and add real legs/openings or solid backs as appropriate.
  Native parsing and low polygon counts do not establish good visuals or
  measured runtime performance.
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
