# Family 36 · Willowbrook Bastion

Started December 5, 2026 at 21:00 PST. Rebuilt **1 of 1** assigned variants, `zhb7_39`.

## Source and construction

The silhouette shows a white-haired mage with an extended left hand, silver armor, a navy robe with gold edging, and a blue crystal on a long staff. The irregular hem divides into boots and pointed fabric ends. Two enclosed gaps between the staff and the robe are cut through the board. The previous model shows a blue-cloaked figure holding a pale rectangular object. The neighboring `zhb7_38` and `zhb7_40` sprites show distinct armed figures, with banners before them and a lamp and chairs afterward. There is no alternate facing of this standee among those tiles.

The active source and Steam Workshop item 3479667649 both yielded the same RGBA crop and full-canvas trim through the pack reader, at `(0, 28)` on a 128 × 256 canvas. The complete binary `tdef` parse identified `Facing=S`, `GroupName=Zhena`, `CustomName=Bed`, `IsMoveAble`, `IsLow`, and `Surface=60` in both sources. The preview binding retains the existing rotation and scale. The fixture is interpreted visually as a standee under the humanoid rule.

## Visual self-review

Opened the enlarged [neighboring source sprites and current strip](source-comparison.png), [before and after OBJ comparison](comparison.png), [final 900 × 200 strip](new/zhb7_39.webp), and [fixed-projection overlay](source-fit.png).

- **0°** preserves the face, the blue crystal and its gold socket, the navy and gold garment and the extended hand. The first pass showed the rear easel between the boots. I narrowed it and moved it behind the left boot, then reopened all four views. The gap stays dark and open in the revised front view.
- **90°** shows the kraft edge and the triangular easel in profile. The easel meets the board behind the lower robe and reaches the floor.
- **180°** shows continuous unprinted kraft with the same cut-through gaps and darker handling wear toward the hem and feet. The brace is visibly attached on the reverse. The crystal and staff reverse with the silhouette.
- **270°** shows a thin corrugated edge, a narrow sliver of print, and the rear support. All four views use the catalogue renderer with backface culling.

The art only supplies the front. The 0.032-tile board thickness, upright plane yaw, kraft wear, and rear cardboard easel are inferred. The tallest point is the staff tip at 2.586 tiles. In-game clearance and placement are unverified.

## Verification

- The serialized OBJ scored **0.9995** on the one-pixel-tolerant gate and **0.9537** raw IoU, with 420 model-only pixels and 80 source-only pixels. Residual differences are mostly the exposed cut edge and small changes at the printed silhouette. The projected geometry stays inside the canvas sampling area.
- Welded geometry checks passed finite coordinates and UVs, triangle area, edge pairing, outward winding, and floor contact. The board is one closed 1,260-triangle shell. The easel is a second closed 8-triangle shell with positive volume.
- The installed Viewpoint manifest parser and OBJ/MTL/PNG loader passed headlessly using Willowbrook's `ModelPackAudit.java`, including the material path, winding, finite attributes, and four mip levels. The current installed pack loaded 986 models in the existing game log. The family candidate was tested through its isolated manifest.
- The candidate uses 1,268 triangles versus the current 1,952 and one 256 × 256 atlas. It adds no runtime Lua or per-frame logic. Runtime frame times were unmeasured.
- Pyflakes passed for both scripts. The second export reproduced the OBJ, MTL, manifest, atlas, four-angle preview, and build-generated sheets byte for byte.

## Handoff

[Generator](build.py) · [Mesh check](check.py) · [OBJ](assets/zhb7_39.obj) · [MTL](assets/placeables.mtl) · [Texture](assets/cardboard.png) · [Review manifest](assets/package.properties)

The generator uses Python 3.12, NumPy, Pillow, Shapely 2.1.2 and the workspace catalogue renderer and source-fit utilities. It finds Shapely in the family's ignored `.deps/` directory or the Python environment. The export remains in family 36 for integration.
