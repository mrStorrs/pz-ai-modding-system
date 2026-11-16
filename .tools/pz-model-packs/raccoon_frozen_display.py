"""Three-bay Frozen-theme open refrigerated display, built once before cell partitioning."""

from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_1_{i}" for i in (80, 81, 82, 88, 89, 90)}


def solid(images, key, rgb):
    key = "raccoon_frozen_display_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    before = len(m.faces)
    m.box(*args)
    for i in range(before, len(m.faces)):
        p, k, u = m.faces[i]
        m.faces[i] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def triangles(ring):
    ids = list(range(len(ring)))
    result = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(ring[a], ring[b], ring[c]) <= 1e-10:
                continue
            if any(
                all(
                    cross(ring[u], ring[v], ring[q]) >= -1e-10
                    for u, v in ((a, b), (b, c), (c, a))
                )
                for q in ids
                if q not in (a, b, c)
            ):
                continue
            result.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Non-simple side profile")
    return result + [tuple(ids)]


def profile(m, x0, x1, ring, key):
    for tri in triangles(ring):
        m.face([(x0, *ring[i]) for i in reversed(tri)], key, [(0, 0)] * 3)
        m.face([(x1, *ring[i]) for i in tri], key, [(0, 0)] * 3)
    for i, (y, z) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face(
            [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def prepare(images, art):
    side = "raccoon_frozen_display_illustrated_side"
    if side in images:
        return
    v, im = art["shisan_furniture_1_82"]
    c = Image.new("RGBA", (128, 256), (201, 204, 210, 255))
    c.alpha_composite(im, (v[4], v[5]))
    images[side] = c
    whole = Image.new("RGBA", (320, 352), (26, 153, 192, 255))
    for i in (80, 81, 82):
        v, im = art[f"shisan_furniture_1_{i}"]
        gx = i - 80
        whole.alpha_composite(im, (v[4] + 64 * gx, v[5] + 32 * gx))
    images["raccoon_frozen_display_canopy_source"] = whole
    shaded = Image.new("RGBA", (16, 128))
    for y in range(128):
        z = 2.02 - (2.02 - 0.59) * y / 127
        distance = min(
            (s - z for s in (0.77, 1.08, 1.39, 1.70, 2.02) if s >= z), default=0.3
        )
        factor = 0.68 + 0.32 * min(1, distance / 0.17)
        for x in range(16):
            shaded.putpixel(
                (x, y), tuple(round(c * factor) for c in (177, 178, 173)) + (255,)
            )
    images["raccoon_frozen_display_cavity"] = shaded


def graphic(m, points, key, images, side=False):
    w, h = images[key].size
    uv = []
    for x, y, z in points:
        if side:
            x = 0.5
        u = (64 * (x - y) + 64) / w
        v = (224 + 32 * (x + y) - 78.383666 * z) / h
        uv.append((max(0, min(1, u)), max(0, min(1, v))))
    m.face(points, key, uv)


def whole(images, art):
    prepare(images, art)
    m = Mesh()
    c = {
        k: solid(images, k, rgb)
        for k, rgb in {
            "ivory": (199, 198, 190),
            "shelf": (206, 205, 197),
            "rim": (211, 214, 217),
            "back": (155, 161, 163),
            "blue": (164, 190, 233),
            "dark": (63, 70, 77),
            "cream": (209, 189, 145),
            "rear": (143, 149, 153),
        }.items()
    }
    box(m, -0.48, 2.48, -0.46, 0.50, 0, 0.17, c["ivory"])
    box(m, -0.475, 2.475, 0.493, 0.505, 0.025, 0.05, c["dark"])
    box(m, -0.475, 2.475, 0.493, 0.505, 0.11, 0.128, c["dark"])
    box(m, -0.46, 2.46, -0.46, -0.385, 0.17, 2.15, c["rear"])
    box(m, -0.445, 2.445, -0.383, -0.37, 0.59, 2.02, c["back"])
    m.face(
        [
            (2.445, -0.369, 0.59),
            (-0.445, -0.369, 0.59),
            (-0.445, -0.369, 2.02),
            (2.445, -0.369, 2.02),
        ],
        "raccoon_frozen_display_cavity",
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )
    for i in range(3):
        x0, x1 = -0.44 + i, 0.44 + i
        box(m, x0, x1, -0.35, 0.45, 0.17, 0.205, c["blue"])
        # A raised rear ramp defines each lower bin without closing its top.
        p = [(-0.35, 0.205), (-0.15, 0.205), (-0.35, 0.63)]
        profile(m, x0, x1, p, c["blue"])
    for x in (0.5, 1.5):
        profile(
            m,
            x - 0.012,
            x + 0.012,
            [
                (-0.37, 0.17),
                (0.49, 0.17),
                (0.49, 0.47),
                (0.43, 0.53),
                (0.19, 0.74),
                (-0.37, 0.74),
            ],
            c["rim"],
        )
    for z, y in ((0.77, 0.30), (1.08, 0.27), (1.39, 0.24), (1.70, 0.21)):
        box(m, -0.445, 2.445, -0.37, y, z, z + 0.045, c["shelf"])
        box(m, -0.445, 2.445, y - 0.012, y + 0.012, z - 0.032, z + 0.048, c["rim"])
        for x in (0.5, 1.5):
            box(m, x - 0.008, x + 0.008, -0.378, -0.355, z + 0.05, z + 0.29, c["ivory"])
    box(m, -0.445, 2.445, 0.205, 0.248, 1.94, 2.015, c["cream"])
    # The canopy is a closed bent sheet with source-derived top and fascia art.
    canopy = [
        (-0.47, 2.16),
        (0.32, 2.00),
        (0.35, 2.055),
        (0.35, 2.17),
        (0.28, 2.22),
        (-0.47, 2.22),
    ]
    start = len(m.faces)
    profile(m, -0.46, 2.46, canopy, c["rim"])
    m.faces = m.faces[:start] + m.faces[start:-6] + [m.faces[-6], m.faces[-1]]
    for (y, z), (yy, zz) in zip(canopy[1:], canopy[2:]):
        graphic(
            m,
            [(2.46, y, z), (-0.46, y, z), (-0.46, yy, zz), (2.46, yy, zz)],
            "raccoon_frozen_display_canopy_source",
            images,
        )
    graphic(
        m,
        [
            (-0.46, -0.47, 2.221),
            (2.46, -0.47, 2.221),
            (2.46, 0.28, 2.221),
            (-0.46, 0.28, 2.221),
        ],
        "raccoon_frozen_display_canopy_source",
        images,
    )
    ring = [
        (-0.47, 0),
        (0.50, 0),
        (0.50, 0.46),
        (0.46, 0.53),
        (0.22, 0.76),
        (0.12, 1.95),
        (0.31, 2.01),
        (0.35, 2.055),
        (0.35, 2.17),
        (0.28, 2.23),
        (-0.47, 2.23),
    ]
    for x0, x1, sign in ((-0.50, -0.46, -1), (2.46, 2.50, 1)):
        profile(m, x0, x1, ring, c["rim"])
        x = x0 - 0.001 if sign < 0 else x1 + 0.001
        inner = [
            (0.02 + (y - 0.02) * 0.955, 1.115 + (z - 1.115) * 0.978) for y, z in ring
        ]
        for tri in triangles(inner):
            points = [(x, *inner[i]) for i in tri]
            if sign < 0:
                points.reverse()
            graphic(m, points, "raccoon_frozen_display_illustrated_side", images, True)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Frozen display requires original source art")
    m = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if props["Facing"] == "S":
        cells = [(0, 0), (1, 0), (2, 0)]
        m = m.transformed(dx=-gx)
    else:
        cells = [(0, 0), (0, 1), (0, 2)]
        m = m.transformed(270, dy=2).transformed(dy=-gy)
    p = dict(props, _GridCells=cells)
    return (
        partition(m, p),
        "Frozen-theme three-bay open refrigerated display with four shelves, lower bins, illustrated side cheeks and canopy",
    )
