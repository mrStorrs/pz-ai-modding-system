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
For planted variants, compare matching empty-container art: subtract the aligned
container to retain pale petals and derive mounting from the container itself.
For colour variants, compare unchanged body pixels independently of foliage;
identical body crops can establish shared geometry and an exact canvas offset.
Trailing foliage bounds must not shift its box, and painted green boxes are not leaves.
For broadleaf plants, measure individual lobe outlines as well as the canopy.
Build finite stem-supported leaves; a matching outer crown can hide the wrong leaf shape.
Do not exempt horizontal soil planes or three-valence edges from closure checks. Soil is a finite supported volume; validate every exported triangle and every intended solid with the same directed-edge rules.
For filled pots and planters, a soil disk that misses both walls and floor is unsupported. Fill down to the supporting base and prove that every leaf reaches the ground through stems, soil and the container. Avoid orienting every leaf toward the source camera; inspect the canopy volume from opposite views. A connected support graph can also conceal unintended intersections: independently check clearance between separate containers and keep openings unobstructed after camera fitting.
Require an explicit source-color rule for every material. A fallback foliage predicate can paint nails or hardware green where source leaves overlap them.
Before a scripted generator rewrite, preserve its last valid source. Review exports must retain the exact tested generator and reject source changes during the run; compile the captured bytes instead of trusting timestamp-based Python caches.
The generator `make()` contract is `(Mesh, description_string)`; a metadata dictionary can pass older family previews but fails the full pack builder’s string-prefix checks.

Pad fixed-camera comparisons to contain the entire projected model and assert those bounds. A clipped source canvas can falsely improve overlap by hiding excess geometry during scale or position fitting.

Record every requested sprite as modeled, already supported, or explicitly
unresolved. Do not claim complete coverage from family counts alone. Separate
wall signs/art, floor decals, freestanding objects, and multi-square pieces.
For multi-square furniture, preserve each piece's origin and placement; binding
the whole object to every piece duplicates geometry.

For a missing door, gate, or wall, resolve the actual map square to its source
sprite first. Structural tiles can lack `IsMoveAble` and will be absent from
furniture catalogues. Compare every placed sprite against the selected tile
definitions and check its source siblings. Open doors can lack all door flags:
match their artwork and confirm the game's closed-to-open sprite offsets.
Check native rendering and existing Viewpoint binds before adding a replacement.
For double gates, verify the active game's `DoubleDoor` roles, sprite offsets,
and square relocations. Bind each closed/open section on its actual edge and
test the open assembly for clearance. Keep the engine's door and collision
properties intact. List inventory commands only for placeable items.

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
For verified `IsTableTop` + `IsSurfaceOffset` items, vanilla placement subtracts
`Surface` from `renderYOffset`; the installed `WorldMesher.rise` adds
`renderYOffset / 96 * 2.4494896`. An authored base at
`Surface / 96 * 2.4494896` therefore lands on the floor after that placement.
Verify the active packed-model route before compensating, and test both floor
and table offsets through `Recipe/Cook`. Do not interpret `Surface` as inches
or apply this compensation to objects without those flags.
For stackable crates, replay the placed sprite sequence through
`IsoGridSquare.FixStackableObjects` and `WorldMesher.rise`. Match the resolved
model's bearing height to the native stack pitch and check mixed facings for
flush contact. Check replacement sprites before baking a tier offset.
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
Do not cache offline meshes by `id(images)`: Python can reuse object IDs between
builds. Cache textures in the supplied per-build dictionary, or rebuild cheap meshes.
Deduplicate identical material images by exact size, mode and pixel bytes before paying atlas gutters for repeated coatings; prove local UVs and every material pixel remain unchanged.
Measure allocated atlas pages, not only source-image pixels: per-face padding and
power-of-two sizing can dominate memory. Prefer shared cropped material fields
over per-triangle images for a continuous surface; retain real normals and
verify actual-export color alignment after shared exposure baking.
For separated tiny parts, compare individual finish crops with the mostly empty
bounding box of one shared field; four small feet need not consume a frame-sized texture.
Preserve user-confirmed models when expanding coverage.

For planar art on the confirmed 128×256, 2× sprite canvas, the local projection
is `screenX=64*(X-Y)+64`, `screenY=224+32*(X+Y)-78.383666*Z`. Retain packed trim
offsets when deriving UVs/geometry; verify the projection for other scales.
Mirror pixel indices with `width-1-index`, but continuous projected coordinates
with `width-coordinate`; apply the pixel-center conversion exactly once.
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
- Treat coverage and visual quality as separate gates. Before shipping a family,
  compare its source art, previous model and rebuilt whole assembly from front,
  rear and side. Preserve color/content variants even when gameplay labels are
  identical. Use other source facings to recover observed side finishes before
  treating an opposite surface as hidden or painting it plain.
  Check proportions and anchors with fixed-scale source-projection overlays;
  independently fitted thumbnails can hide an incorrect pose or placement.
  QA rasterizers must draw every fan triangle of each OBJ polygon; its first
  three vertices alone can make a correct volume appear mostly empty.
  Count and mark individual source bays, shelves and supports, then verify those
  interior landmarks on the actual export; source projection can hide an extra shelf.
  Count distinct rims and contents in occluded clusters before inferring a grid;
  hidden bases can conceal extra vessels even when the overall bounds match.
  Match solid platform area and measured apertures: a dark painted patch does not
  establish a broad opening. Check other facings and the actual rim geometry.
  Check that source features hit their actual modeled parts, such as hub pixels
  hitting hub faces: low RGB error can conceal hardware painted onto a wrong surface.
  Check the actual export in close, eye-level perspective for stretched graphics,
  painted-on depth, and missing geometry.
  Also measure corresponding floor/cap/rim/panel corners: equal outer bounds
  can conceal a wrong front/side depth split or carcass height.
  Solve shared landmarks jointly across matching facings; a diagonal image
  arrangement does not by itself establish staggered world depth.
  Never call a coarse depth proxy a finished model because it loads
  or has no empty-view flags. Use the original three Grapeseed storage models as
  the local baseline for solid surfaces and individually built details.
- Inspect rendered previews, including rear and side views for volumetric
  objects. Mod-authored tile-depth boxes often depend on sprite alpha and
  are coarse occlusion proxies, not finished furniture meshes. Exporting them
  directly can leave holes or turn chairs into blocks; inspect the actual
  generated OBJ and add real legs/openings or solid backs as appropriate.
  Judge printed art in the actual lit export as well as unlit rectification.
  For exposure compensation, retain real normals, measure before/after on the
  same physical print footprint and record clipped-highlight limits; do not
  invent emission to match baked source brightness.
  Preserve usable composite source geometry; replacing a stacked-desk assembly
  with a generic table loses real parts. Thin disconnected panels can form a
  nonplanar object, so test each connected surface for two-sided rendering.
  Edge valence two and positive total volume do not prove consistent winding:
  require opposite directed edge pairs and check recess walls toward the void.
  Audit each intended solid component separately, including finite leaf/flower
  volumes; positive aggregate volume must not conceal hundreds of open sheets.
  Check that closed-shell edge faces point outward. Consistent triangle winding
  alone can pass while an entire backrest edge faces inward and disappears.
  Triangulate concave outlines explicitly; the loader's polygon fan can reverse
  individual triangles inside an otherwise consistently wound face.
  Packed art can be uniformly translucent; alpha below 200 is not missing art.
  Do not infer a world assembly from tileGeometry sheet coordinates alone;
  complete per-sprite borders and absent world-grid metadata can establish independent rugs.
  Source `SpriteGridPos` values are world-oriented: undo `Facing` before choosing
  canonical end panels, arms or headboards. Preview whole assemblies as well as
  individual sections. Some depth files repeat the complete object per section;
  partition verified identical world geometry between grid cells to avoid overlap.
  Composite original grid sprites back-to-front by world grid depth (gx+gy), rather than numeric sprite IDs,
  to preserve source occlusion.
  In source composites, add only grid offsets `64*(gx-gy),32*(gx+gy)` to
  the shared origin: each 128x256 canvas already contains its local 64-pixel
  anchor. Independently project individual sections; an extra 64 on the source
  composite can conceal a half-tile model-placement error.
  Give faces exactly on a shared cell plane one owner; inclusive clipping alone
  can duplicate those surfaces in adjacent sections.
  For rounded surfaces, use opt-in smooth vertex normals after geometry edits;
  verify the native loader and actual OBJ assembly preview preserve them.
  Keep rounded cross-sections in object space; screen-aligned depth inflation
  can shear opposite views even when the reference-facing silhouette matches.
  Apply height edits to tube axes before construction, retaining circular radii.
  Compare a source-fitted uniform coating when projected shadows stamp patches
  onto an unprinted curved part; retain actual printed art and observed wear.
  Closed positive shells can still float apart. Verify intended limb/core,
  handle, bracket and fixture joints on the actual serialized geometry; floor
  contact and closed-edge checks alone do not prove a supported assembly.
  Test edges of both parts against the opposing surfaces; a helper that reorders
  by triangle count can make reversed calls repeat the same one-sided test.
  For interlocking chains, verify actual centerline linking and wire clearance;
  near centers or intersecting shells do not prove linked parts. Check both
  endpoints against the real neighboring supports in their world grid positions.
  For source-projected finishes, rasterize at pixel centers `(x+0.5,y+0.5)`
  and match the texture sampler's half-texel convention. Verify round trips on
  the actual export; mismatched conventions shift small hardware and upholstery.
  OBJ UVs read back from an atlas are already normalized globally: sample them
  with `u*width,v*height` within their owning page rectangle, without applying
  the local-material half texel twice. Preserve this convention in assembly QA.
  Check local material UV bounds before atlas packing; valid atlas coordinates
  can still sample a neighboring material when local UVs exceed their bounds.
  Assign explicit UVs to directional grain and labels; primitive defaults can
  skew them. For curved labels, follow the mesh facets and check surface
  clearance and reading direction; bounding-box checks can miss floating
  tangent rectangles. Remove foreground fixture pixels from sampled finishes before
  mapping them onto underlying surfaces. Exclude transparent margins from solid
  finish crops before forcing opacity; otherwise transparent RGB turns into
  painted black seams.
  For cylindrical source finishes, project visible paint onto the actual profile
  and fit radius, height and anchor to the alpha silhouette. Do not mirror labels
  onto hidden sides or search sideways through transparent pixels: both fold
  paint bands around the rear. Continue a clean label-free paint field across a
  periodic seam. Infer empty-container depth from the visible inner floor and
  sample inner paint only where that surface is visible through the opening.
  Native parsing and low polygon counts do not establish good visuals or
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
