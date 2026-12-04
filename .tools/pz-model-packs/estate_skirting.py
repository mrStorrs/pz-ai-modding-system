"""Estate 39 timber skirting with continuous corner grain and clear doorways."""

from model_geometry import Mesh
from PIL import Image

INDICES = range(32, 38)
HEIGHT = 0.17
DEPTH = 0.045


def make(index, art, images):
    mesh = Mesh()
    keys = []
    for donor in (33, 32):
        key = f"estate_skirting_{donor}"
        keys.append(key)
        if key in images:
            continue
        _, tile = art[f"robin_wallspecial01_{donor}"]
        panel = Image.new("RGBA", (64, 16))
        for u in range(64):
            x = round(
                (0.02 + 0.96 * ((63 - u if donor == 32 else u) / 63)) * (tile.width - 1)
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

        def face(points, uv):
            if axis == 0:
                points, uv = points[::-1], uv[::-1]
            mesh.face(points, key, uv)

        for j, (d, z) in enumerate(profile):
            k = (j + 1) % len(profile)
            ps = [rings[0][j], rings[1][j], rings[1][k], rings[0][k]]
            face(ps, [(p[axis] + 0.5, 1 - p[2] / HEIGHT) for p in ps])
        # The profile is concave at the foot; split its ends into height bands.
        for end_id, ring in enumerate(rings):
            if corner and end_id == 0:
                continue
            # A fan from the upper rear corner stays inside this stepped profile.
            for j in range(1, len(profile) - 1):
                pts = [ring[-1], ring[j - 1], ring[j]]
                if end_id == 1:
                    pts.reverse()
                face(pts, [(0.5, 1 - p[2] / HEIGHT) for p in pts])

    if index == 34:
        run(1, -0.5, 0.5, True)
        run(0, -0.5, 0.5, True)
    else:
        axis = int(index in (32, 36))
        spans = (
            ((-0.5, 0.5),)
            if index in (32, 33)
            else ((-0.5, -0.469),)
            if index == 35
            else ((-0.5, -0.432), (0.405, 0.5))
        )
        for lo, hi in spans:
            run(axis, lo, hi)
    return mesh
