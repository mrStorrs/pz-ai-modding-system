"""Estate 39 colored cornice strips mounted just below the ceiling."""

from model_geometry import Mesh
from PIL import Image

INDICES = range(16, 22)
STOREY = 2.4494896
K = 78.383666


def make(index, art, images):
    variant = (index - 16) % 3
    first = 16 if index < 19 else 19

    def finish(axis):
        source_index = first + 1 - axis
        key = f"estate_cornice_{source_index}"
        if key not in images:
            _, tile = art[f"robin_wallspecial01_{source_index}"]
            band = Image.new("RGBA", (64, 8))
            for u in range(64):
                x = 2 + (63 - u if axis else u)
                solid = [
                    tile.getpixel((x, y))
                    for y in range(tile.height)
                    if tile.getpixel((x, y))[3] >= 240
                ]
                for v in range(8):
                    band.putpixel(
                        (u, v), solid[round(v * (len(solid) - 1) / 7)][:3] + (255,)
                    )
            images[key] = band
        return key

    material = finish(1 if variant == 0 else 0)
    mesh = Mesh()
    # At the northwestern wall intersection the visible top starts eight pixels below ceiling projection.
    high = STOREY - 8 / K
    low = high - 5 / K
    outer, inner = -0.5, -0.45
    if variant == 0:
        outline = [(outer, outer), (inner, outer), (inner, 0.5), (outer, 0.5)]
    elif variant == 1:
        outline = [(outer, outer), (0.5, outer), (0.5, inner), (outer, inner)]
    else:
        outline = [
            (outer, outer),
            (inner, outer),
            (0.5, outer),
            (0.5, inner),
            (inner, inner),
            (inner, 0.5),
            (outer, 0.5),
            (outer, inner),
        ]

    def cap(poly):
        for z, ring in [(high, poly), (low, poly[::-1])]:
            mesh.face(
                [(x, y, z) for x, y in ring],
                material,
                [(x + 0.5, y + 0.5) for x, y in ring],
            )

    if variant == 2:
        for x0, x1, y0, y1 in [
            (outer, inner, outer, inner),
            (inner, 0.5, outer, inner),
            (outer, inner, inner, 0.5),
        ]:
            cap([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    else:
        cap(outline)
    for j, a in enumerate(outline):
        b = outline[(j + 1) % len(outline)]
        axis = int(a[0] == b[0])
        mesh.face(
            [(*a, low), (*b, low), (*b, high), (*a, high)],
            finish(axis),
            [
                (a[axis] + 0.5, 1),
                (b[axis] + 0.5, 1),
                (b[axis] + 0.5, 0),
                (a[axis] + 0.5, 0),
            ],
        )
    return mesh
