"""Estate 39 timber and painted skirting with continuous corner grain and clear doorways."""

from model_geometry import Mesh
from PIL import Image

INDICES = (*range(32, 38), *range(40, 46), *range(48, 54))
HEIGHT = 0.17
DEPTH = 0.045


def make(index, art, images):
    mesh = Mesh()
    keys = []
    first = index - index % 8
    variant = index - first
    for donor in (first + 1, first):
        key = f"estate_skirting_{donor}"
        keys.append(key)
        if key in images:
            continue
        _, tile = art[f"robin_wallspecial01_{donor}"]
        panel = Image.new("RGBA", (64, 16))
        for u in range(64):
            x = round(
                (0.02 + 0.96 * ((63 - u if donor == first else u) / 63))
                * (tile.width - 1)
            )
            column = [
                tile.getpixel((x, y))
                for y in range(tile.height)
                if tile.getpixel((x, y))[3] >= 220
            ]
            for v in range(16):
                panel.putpixel(
                    (u, v), column[round(v / 15 * (len(column) - 1))][:3] + (255,)
                )
        if first != 32:
            # The isometric raster alternates half-pixel diagonals along the paint bevel.
            for v in range(16):
                row = sorted((panel.getpixel((u, v)) for u in range(3, 61)), key=sum)
                for u in range(64):
                    panel.putpixel((u, v), row[len(row) // 2])
        images[key] = panel
    # A miter puts the two moulded profiles in contact along a single diagonal.
    profile = (
        (0, 0),
        (DEPTH, 0),
        (DEPTH, 0.034),
        (0.043, 0.051),
        (0.039, 0.130),
        (0.030, 0.151),
        (0.027, HEIGHT),
        (0, HEIGHT),
    )

    if first != 32:
        profile = (
            (0, 0),
            (0.052, 0),
            (0.052, 0.095),
            (0.044, 0.108),
            (0.025, 0.131),
            (0, 0.131),
        )
    height = profile[-1][1]

    def run(axis, start, end, corner=False):
        key = keys[axis]

        def vertex(along, depth, z, miter):
            if miter:
                along += depth
            return (along, -0.5 + depth, z) if axis == 0 else (-0.5 + depth, along, z)

        rings = [
            [vertex(t, d, z, corner and t == start) for d, z in profile]
            for t in (start, end)
        ]

        def face(points, uv, finish=key):
            if axis == 0:
                points, uv = points[::-1], uv[::-1]
            mesh.face(points, finish, uv)

        for j, (d, z) in enumerate(profile):
            k = (j + 1) % len(profile)
            ps = [rings[0][j], rings[1][j], rings[1][k], rings[0][k]]
            face(ps, [(p[axis] + 0.5, 1 - p[2] / height) for p in ps])
        # The profile is concave at the foot; split its ends into height bands.
        for end_id, ring in enumerate(rings):
            if corner and end_id == 0:
                continue
            # A fan from the upper rear corner stays inside this stepped profile.
            for j in range(1, len(profile) - 1):
                pts = [ring[-1], ring[j - 1], ring[j]]
                if end_id == 1:
                    pts.reverse()
                face(
                    pts,
                    [(0.5, 1 - p[2] / height) for p in pts],
                    key if first == 32 else keys[1 - axis],
                )

    if variant == 2:
        run(1, -0.5, 0.5, True)
        run(0, -0.5, 0.5, True)
    else:
        axis = int(variant in (0, 4))
        spans = (
            ((-0.5, 0.5),)
            if variant in (0, 1)
            else ((-0.5, -0.469),)
            if variant == 3
            else ((-0.5, -0.432), (0.405, 0.5))
        )
        for lo, hi in spans:
            run(axis, lo, hi)
    return mesh
