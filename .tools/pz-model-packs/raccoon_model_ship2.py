"""Miniature three-masted sailing ship, with closed hull and finite billowed sails."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_bedroom import planar_uv

NAMES = ("shisan_furniture_4_29", "shisan_furniture_4_30")
P = "model_ship2_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def textures(images, art):
    if P + "canvas" in images:
        return
    v, im = art[NAMES[0]]
    c = Image.new("RGBA", (128, 256))
    c.paste(im, (v[4], v[5]))
    for k, b, sz in [
        ("canvas", (62, 159, 69, 170), (48, 96)),
        ("wood", (75, 219, 81, 224), (48, 24)),
    ]:
        crop = c.crop(b)
        assert crop.getchannel("A").getextrema()[0] >= 240, (k, "source alpha")
        crop.putalpha(255)
        images[P + k] = crop.resize(sz, Image.Resampling.BICUBIC)


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        m.faces[i] = (ps, ma, [(0, 1), (1, 1), (1, 0), (0, 0)])


def sail(m, y, z0, z1, width, k, rope):
    n = 6
    rows = 4
    grid = []
    for j in range(rows + 1):
        v = j / rows
        row = []
        for i in range(n + 1):
            u = i / n
            x = (u - 0.5) * width * (1 - 0.10 * v)
            z = z1 + (z0 - z1) * v + 0.025 * math.sin(math.pi * u) * v
            yy = y + 0.11 * math.sin(math.pi * u) * math.sin(math.pi * v)
            row.append((x, yy, z))
        grid.append(row)
    for j in range(rows):
        for i in range(n):
            ps = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            uv = [
                (i / n, j / rows),
                ((i + 1) / n, j / rows),
                ((i + 1) / n, (j + 1) / rows),
                (i / n, (j + 1) / rows),
            ]
            m.face(ps, k, uv)
            m.face([(x, y - 0.005, z) for x, y, z in ps[::-1]], k, uv[::-1])
    boundary = (
        grid[0]
        + [grid[j][-1] for j in range(1, rows + 1)]
        + grid[-1][-2::-1]
        + [grid[j][0] for j in range(rows - 1, 0, -1)]
    )
    for i, a in enumerate(boundary):
        b = boundary[(i + 1) % len(boundary)]
        m.face(
            [a, (a[0], a[1] - 0.005, a[2]), (b[0], b[1] - 0.005, b[2]), b],
            k,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    for row in (grid[0], grid[-1]):
        for a, b in zip(row, row[1:]):
            m.segment(a, b, 0.0025, rope, 4)


def whole(images, art):
    textures(images, art)
    canvas = P + "canvas"
    wood = P + "wood"
    deck = mat(images, "deck", (120, 70, 39))
    hull = mat(images, "hull", (68, 45, 24))
    trim = mat(images, "trim", (132, 91, 41))
    mast = mat(images, "mast", (104, 66, 30))
    rope = mat(images, "rope", (80, 77, 57))
    dark = mat(images, "dark", (42, 32, 20))
    m = Mesh()
    stations = [
        (-0.62, 0.10, 0.34),
        (-0.46, 0.18, 0.29),
        (-0.18, 0.20, 0.27),
        (0.18, 0.18, 0.27),
        (0.48, 0.10, 0.29),
        (0.68, 0.006, 0.34),
    ]
    rings = []
    for (y, w, z), low in zip(stations, (0.17, 0.05, 0, 0, 0.08, 0.22)):
        mid = low + 0.46 * (z - low)
        bottom = low + 0.13 * (z - low)
        rings.append(
            [
                (-w, y, z),
                (-w * 0.90, y, mid),
                (-w * 0.38, y, bottom),
                (0, y, low),
                (w * 0.38, y, bottom),
                (w * 0.90, y, mid),
                (w, y, z),
            ]
        )
    m.face(rings[0], hull)
    m.face(rings[-1][::-1], hull)
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face(
                [a[i], b[i], b[j], a[j]],
                deck if i == len(a) - 1 else wood,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
    # Gunwale strips and tiny posts run along the actual hull curve.
    for sign in (-1, 1):
        for (y, w, z), (yy, ww, zz) in zip(stations, stations[1:]):
            m.segment(
                (sign * w, y, z + 0.018), (sign * ww, yy, zz + 0.018), 0.010, trim, 6
            )
            m.segment(
                (sign * w, y, z + 0.085), (sign * ww, yy, zz + 0.085), 0.006, mast, 5
            )
        for y, w, z in stations[:-1]:
            m.segment((sign * w, y, z), (sign * w, y, z + 0.087), 0.006, mast, 5)
    # Raised stern deck, low cabins and deck fittings remain visible through rigging.
    box(m, -0.12, 0.12, -0.61, -0.39, 0.30, 0.35, deck)
    box(m, -0.10, 0.10, -0.49, -0.34, 0.35, 0.40, mast)
    box(m, -0.09, 0.09, 0.00, 0.16, 0.272, 0.305, trim)
    box(m, -0.07, 0.07, 0.02, 0.14, 0.306, 0.311, dark)
    for y in (-0.27, 0.25):
        m.frustum(0, y, 0.28, 0.035, 0.035, 0.045, mast, 8)
    # Three mast heights and square sail pairs reproduce the source's stepped silhouette.
    for y, height in ((-0.44, 0.91), (-0.06, 1.12), (0.38, 0.88)):
        m.segment((0, y, 0.27), (0, y, height), 0.008, mast, 8)
    for y, z0, z1, w in (
        (-0.06, 0.72, 1.01, 0.49),
        (-0.06, 0.43, 0.71, 0.53),
        (0.38, 0.54, 0.79, 0.43),
        (0.38, 0.32, 0.53, 0.44),
    ):
        sail(m, y + 0.015, z0, z1, w, canvas, rope)
        m.segment((-w * 0.54, y, z1), (w * 0.54, y, z1), 0.005, mast, 6)
        for x in (-w * 0.45, 0, w * 0.45):
            m.segment((x, y, z1), (x, y + 0.015, z1), 0.0016, rope, 4)
    # A thick triangular mizzen cloth sits lengthwise near the raised stern.
    a = (-0.003, -0.45, 0.84)
    b = (-0.003, -0.15, 0.52)
    c = (-0.003, -0.51, 0.45)
    m.face([a, b, c], canvas, [(0, 0), (1, 1), (0, 1)])
    m.face([(0.003, p[1], p[2]) for p in (c, b, a)], canvas, [(0, 1), (1, 1), (0, 0)])
    for aa, bb in ((a, b), (b, c), (c, a)):
        m.face(
            [aa, bb, (0.003, bb[1], bb[2]), (0.003, aa[1], aa[2])],
            canvas,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    # Bowsprit and small low sail project ahead of the curved bow.
    m.segment((0, 0.48, 0.30), (0, 0.91, 0.23), 0.007, mast, 6)
    sail(m, 0.81, 0.08, 0.25, 0.32, canvas, rope)
    for y, h in ((-0.44, 0.91), (-0.06, 1.12), (0.38, 0.88)):
        for x in (-0.15, 0.15):
            m.segment((0, y, h - 0.06), (x, y + 0.13, 0.30), 0.0022, rope, 4)
            m.segment((0, y, h - 0.13), (x, y - 0.14, 0.31), 0.0022, rope, 4)
    for a, b in [
        ((0, -0.44, 0.91), (0, -0.06, 1.12)),
        ((0, -0.06, 1.12), (0, 0.38, 0.88)),
        ((0, 0.38, 0.88), (0, 0.91, 0.23)),
        ((0, -0.44, 0.91), (0, -0.62, 0.39)),
    ]:
        m.segment(a, b, 0.0025, rope, 4)
    planar_uv(m, wood, 0.1)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass assigned source art"
    m = whole(images, source_art)
    if props.get("Facing") == "E":
        m = m.transformed(270)
    left, top, right, bottom = image.getbbox()
    left += values[4]
    right += values[4] - 1
    top += values[5]
    bottom += values[5] - 1
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    radial = (right - left) / (max(xs) - min(xs))
    lo, hi = 0.5, 1.5
    for _ in range(24):
        vertical = (lo + hi) / 2
        ys = [
            224 + 32 * (x + y) * radial - 78.383666 * z * vertical for x, y, z in points
        ]
        if max(ys) - min(ys) < bottom - top:
            lo = vertical
        else:
            hi = vertical
    vertical = (lo + hi) / 2
    m.faces = [
        ([(x * radial, y * radial, z * vertical) for x, y, z in ps], k, u)
        for ps, k, u in m.faces
    ]
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    ys = [224 + 32 * (x + y) - 78.383666 * z for x, y, z in points]
    difference = ((left + right) - (min(xs) + max(xs))) / 128
    total = (bottom - max(ys)) / 32
    m = m.transformed(dx=(total + difference) / 2, dy=(total - difference) / 2)
    return (
        m,
        "Three-masted wooden tabletop ship with curved hull, deck, cream billowed sails, bowsprit and fine rigging",
    )
