# Rocco botanical review

All remaining **220 variants** pass the model visual gate. The final review,
source comparisons, native budgets, tests and remaining in-game checks are recorded
in [the complete Rocco review](rocco-review.md).

Rejected drafts exposed missing pale petals, pot pixels mistaken for foliage,
wrong pot counts, ambiguous overlapping canopies, empty lowered window boxes,
fragmented stalks, flat cloth and a sparse military flower chest. The final assets
use source-matched individual plants, physical stalks/blades/flowers, measured
container mounting and cropped original-resolution pot art. Weathering wraps once
around the rose can instead of repeating on every panel. Folded pea leaves are
explicit triangles so exported normals match their actual surfaces.

Opaque container bottoms for lowered boxes are at pixel 209 rather than the
packed rectangle's transparent 223 boundary: the correct offset is 36 pixels.
See the v11/v12 full galleries and v14/v16 focused exported-OBJ comparisons listed
in the final review. Native loading alone was not treated as visual approval.
