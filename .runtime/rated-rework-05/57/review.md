# Family 57 · Willowbrook Bastion Yellow Table

Four sprite bindings represent one two-tile workshop table. The east-facing pair is `zhb9_41` at (0,0) and `zhb9_42` at (0,1). The south-facing pair is `zhb9_43` at (0,0) and `zhb9_44` at (1,0). The Workshop and active binary `dahai.tiles` files both parsed completely and agree on those properties and `Surface=27`. The assigned source crops match the active packed pixels byte for byte. The Workshop crops have the same dimensions, trim offsets and alpha, with very small RGB differences. The assigned active crops provide the texture reference.

## Construction and visual review

The enlarged paired sprites show a thin honey-colored tabletop with a darker edge, broad rectangular charcoal posts, a shallow dark apron under the top, and one low brown shelf with clear space above it. The source views reveal three legs. The fourth leg, shelf ledgers and concealed underside follow the observed symmetry and load-bearing layout. The cool color of the frame suggests a dark coating. The underlying frame material is indistinct in the source.

One canonical assembly supplies both east and south. The mesh is split at the shared world tile plane. The top, apron runs, ledgers and shelf have matching closed ends along that seam. Both top sections sample the same UV field, so the visible grain continues across the joint. Of the 8,192 tabletop texels, 8,060 sample the painted grain directly from the assigned sprites. Edge wear follows the grain, the frame has subdued scuffing and the lower shelf has a dark wood finish. The golden corners and dark patches in the source shelf were interpreted as baked lighting. The rebuilt shelf shows softer wear under the preview lighting.

I opened the enlarged sources, adjacent sprites and current strips before modeling. The current reverse views showed stretched yellow panels and broken slivers where the source assembly has an open frame. I opened the first exported comparison, saw the shelf edge was too thick and the post profile too narrow, then refit both assembled views. I reopened the final individual strips, both pairs of serialized OBJ halves joined at their tile offsets, and the fixed-projection overlays. The reverse views retain the open frame and closed underside edges. Both sides show a single shelf landing on the dark supports. There is no visible step or gap in the joined wood grain. Some four-angle views reveal the closed tile cuts when a half is displayed alone.

- [Source, current and rebuilt strips for all four variants](comparison.png)
- [Joined east and south exports, four angles each](assemblies.png)
- [Source assembly](source-assembly.png)
- [East overlay](fit-east.png) and [south overlay](fit-south.png)

## Verification

| Sprite or assembly | Current silhouette fit | Rebuilt silhouette fit | Rebuilt silhouette IoU |
| --- | ---: | ---: | ---: |
| `zhb9_41` | 0.8190 | 0.8750 | 0.7480 |
| `zhb9_42` | 0.9536 | 0.9749 | 0.9141 |
| `zhb9_43` | 0.8118 | 0.8725 | 0.7424 |
| `zhb9_44` | 0.9484 | 0.9733 | 0.9092 |
| East assembled | 0.9705 | 0.9941 | 0.9643 |
| South assembled | 0.9671 | 0.9941 | 0.9620 |

The two first-tile sprites omit parts hidden by the adjacent tile's art. Their isolated world-space sections expose those surfaces and fall below the 0.95 fit threshold. Both reconstructed pairs pass on padded, unclipped scoring canvases. The final assembly overlays still show a small shelf-edge offset and slightly different post widths.

The installed Viewpoint manifest and OBJ/MTL/PNG loaders passed headlessly for all four exports. Each tile has 108 triangles across nine closed solids. The audit checked finite coordinates, valid atlas UVs and dependency paths, nondegenerate triangles, outward normals, paired directed edges, positive volume, and floor contact. The generator also checked shelf-to-frame support and equality of the six matching seam faces in each orientation. Geometry falls from 192 to 108 triangles per sprite. The one 256 × 128 atlas has four mip levels and uses approximately 170 KiB of RGBA pixels per loaded copy. The candidate adds no runtime script. In-game frame times and placed-table behavior remain unmeasured.

The four deliverable strips decode as 900 × 200 WebP. A second build reproduced all 22 generated assets, previews, overlays and check files byte for byte. Run the generator `build.py` to rebuild, optionally with `--fit` to recompute the fitted dimensions. Run `check-native.sh` with Bash for the native load check. Independent Vigil review was excluded by the worker instruction to use no subagents.

Started at approximately 21:11 PST on December 5, 2026. This is an offline candidate in the family 57 staging directory.
