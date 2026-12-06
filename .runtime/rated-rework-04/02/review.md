# Family 02 · Resident Evil Knife Shelf

Rebuilt all four assigned sprites into one two-tile display rack with distinct
left and right halves. The source tile definitions pair 4 with 5 facing south
and 6 with 7 facing east. The east pieces turn the same geometry 270 degrees
and use their original grid positions.

The enlarged source shows a shallow brown rack with flat tapered end boards,
an open interior, a long rear brace, upper rails and individual slots in the
base. Both pieces carry a tall, narrow upright and a pale finial on a dark
shaft. The first half has a curved dark head, a set of narrow forked elements,
a twisted silver shaft and a broad dark hanging piece. The second has an
irregular rusted head, an adjacent dark hook and a broad brown lower profile.
The source also shows a broad crosswise head from the east, which is mostly
edge-on from the south. The exact depth and order of the overlapping ornaments,
hidden finishes, and fixing hardware were inferred. The wood finish uses
the east-facing outer board as its color reference.

## Visual self-review

Opened the enlarged sources and the existing and replacement renders for
every assigned sprite in [the comparison sheet](comparison.png). Opened
[both assembled facings](assembled-review.png) from four diagonal views and
straight on from the front, rear and both ends. The actual OBJ renderer uses
backface culling. The reverse shows the brace and the open bays through the
rack. Both ends show a closed tapered board and the profile depth of the
display pieces. Upper rails and the base meet at the join in both facings.

The first preview showed a wider base, thick regular bands and an empty area
next to the east-facing tall upright. Reduced and forward-fitted the frame,
added the crosswise display element, and put the narrower, worn bands into the
shared texture. Lowered shaft feet into the base and added top-rack saddles at
the narrow uprights. Reopened the final exported strips and assembled sheet
after these changes.

## Verification

| Sprite | Previous fit | New fit | New raw IoU | Triangles |
| --- | ---: | ---: | ---: | ---: |
| `shisan_resident_4` | 0.6491 | 0.8825 | 0.6429 | 764 |
| `shisan_resident_5` | 0.5382 | 0.8884 | 0.6850 | 612 |
| `shisan_resident_6` | 0.5827 | 0.9227 | 0.7275 | 764 |
| `shisan_resident_7` | 0.6519 | 0.8871 | 0.6813 | 612 |

Fit uses the original packed sprites and the exported meshes on a padded
fixed-projection canvas. The overlap around the seam, the fine forked
silhouette and the dense dark ornaments still differ from the source.
All four improved over the prior assets and remain below the 0.95
integration threshold. The source artwork obscures some individual profiles,
which retain simplified shapes and reconstructed finishes. Keep this as a
review draft. In-world placement, lighting, and frame times remain unverified.

The installed Viewpoint parser and mesh/MTL/PNG loader passed all four bindings.
Every exported shell has paired directed edges and positive volume. The audit
also checked degeneracy, finite coordinates, UVs, floor height, matching
geometry after the grid transforms, texture size and 900×200 WebP dimensions.
The four bindings use 2,752 triangles in total, down from 4,024, and share one
256×512 RGBA atlas. The draft adds no gameplay or runtime code.

`build.py` exports the assets and fixed-projection overlays. `preview.py`
renders the exports from the catalogue jobs and generates the two review
sheets. `verify.py` runs the geometry and installed-loader checks.
