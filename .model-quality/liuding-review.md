# LiuDing model review — 2026-11-15

Model-complete and installed at c224b6b, version 0.2.0. All 232 supplied sprite
variants / 50 enabled-map catalogue families reviewed, including 111 separate
color/content comparisons, all grid assemblies and front/rear/side views.
146 variants now have individually authored replacement profiles. The remaining
source meshes and planar art match their intended type and are retained.

Native installed Viewpoint manifest/OBJ/MTL/PNG loading passed all 232 models:
140,692 triangles total, max 4,576, three atlases / 9.30 MiB unpadded RGBA with
four mips. Python compile/undefined-name lint and twenty regression checks pass.
Every OBJ's final front/rear render has no empty-view flag. Source art, scripts,
tiledefs, object IDs, collision and loot are unchanged. Workshop drift remains
intentional and hash-pinned; no source-map refresh or save alteration occurred.

Final comparison sheets: `.runtime/model-quality/liuding-final-review/00.png`
through `22.png`. Final native build: `liuding-final-build.log`; every-model
render receipt: `liuding-final-renders/visibility.json`, in that same parent.
The mesh source avoids whole-sprite projection for volumetric stools/crates,
keeps mold layers/openings and source proportions, restores variant-specific
grill supports/lids, and builds small bamboo leaves in their proper width basis.
Thin carved panels/hatch states retain source silhouettes, holes and wall plane.
Trompe-l'oeil floor prints remain prints, not guessed collision/stair geometry.

Verified fresh preinstall mod/config rollback:
`.runtime/model-quality/preinstall-20261116-074742/`.
Both model project links and installed commits checked after targeted link helpers.
Default/preset/two current save mod lists and Viewpoint properties remain byte-
identical. No automatic save backup, save/world binary write or push occurred.
Rocco's previously reviewed first pass was installed at 8a54519 in the same window;
its other families remain unreviewed and the whole pack is not model-complete.

Model-complete covers the supplied enabled-map furniture catalogue and its
rotation/grid partners, with original documented scenery exclusions retained.
Hidden surfaces are inferred from available art. In-game wall/floor/tabletop
alignment, pickup, containers and representative frame times remain pending.
