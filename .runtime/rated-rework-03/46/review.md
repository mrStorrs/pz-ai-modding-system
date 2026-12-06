# Family 46 · Raccoon City hanging figure

Completed both assigned sprite variants, `shisan_resident_14` (S) and `shisan_resident_15` (E). The source refs and current web strips were inspected at enlarged size along with neighboring resident props. The adjacent scarecrow panels and floor skeletons are separate designs. These two orientations show the same hanging figure with a narrow dark cord, bowed head, pale sleeve bent behind the body, exposed fingertips, red-brown staining, and torn lower clothing. The torso's dark patches are printed shading. The finger and hem gaps that reach the outside are part of the cut profile.

Both exports use a 0.026-tile closed cardboard blank with the corresponding sprite's front print, a fiber-textured kraft reverse with mottled moisture stains and a crease, and a layered edge. A separate closed eight-sided cord flares at its small attachment. The two planes turn by a quarter turn, in the marked S/E order. The exact die trim follows each facing's artwork because the source poses and outlines do not match under a rigid turn. Cardboard thickness, hidden finish, cord section, and how its knot seats to the blank are inferred. Depth uses the existing pack's placement datum. Two tiny enclosed alpha voids in variant 14 (3 and 6 pixels at the tracing threshold) are backed by card.

## Visual self-review

- Opened `reference.png` before modeling. The current smooth mannequin loses the bowed head, hand, torn hem, and red-brown weathering.
- Opened the exported before/after `comparison.png` for both sprites and checked all four matched angles. Both fronts retain the pose and clothing details. The backs carry their own cardboard finish. The hand and hem remain legible in the oblique views. A tan fringe was pronounced in the first export, so I reduced thickness and darkened the print-side cut edge, then rebuilt and opened the new sheet.
- Opened `edge-review.png` after the adjustment. Both card edges are continuous under backface culling, including the narrow views at 45° and 225° for S and 135° and 315° for E. The cord visibly reaches the card. The upper ends stop at the source crop with no inferred ceiling fixture.
- Opened the fixed-camera overlays in `checks/`. The biggest residuals are at the cord and ragged hem. The sightline exposes the edge thickness and some partly transparent dark pixels in the art are excluded by the stock scorer.

## Verification

| Sprite | Triangles | Fixed-camera fit | Raw IoU |
| --- | ---: | ---: | ---: |
| `shisan_resident_14` | 516 | 0.9765 | 0.8918 |
| `shisan_resident_15` | 488 | 0.9846 | 0.9064 |

- Both exports passed the workspace's headless `ModelPackAudit` using the installed Viewpoint JAR and the two-binding scratch manifest. The audit checked triangle budget, finite coordinates, winding, UVs, atlas size and native mip levels.
- Independent OBJ topology checks confirmed two closed, outward-wound shells per sprite, one use of each directed edge, nondegenerate triangles, bounded UVs, and overlapping cord/card bounds. The 256×256 texture and 900×200 WebP for each sprite decoded successfully.
- Rebuilding with `build.py` from the workspace root produced identical SHA-256 hashes for all assets and both WebPs. The proof uses only offline generation and static meshes. The previous models had 1,440 triangles per variant.
- In-world ceiling alignment, draw distance and exact lighting still need confirmation if these drafts are integrated. This assignment used the headless loader and rasterizer and was limited to the family handoff directory.
