"""Bottle-stocked two-cell timber trestle display with original grid arrangement."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_3_{i}" for i in (12, 13, 14, 15)}


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def beam(m, a, b, width, depth, k):
    # Rectangular timber runs between endpoints without screen-space deformation.
    part = Mesh()
    box(part, -width / 2, width / 2, -depth / 2, depth / 2, 0, 1, k)
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    w = [v / length for v in axis]
    ref = (1, 0, 0) if abs(w[0]) < 0.8 else (0, 1, 0)
    u = [
        ref[1] * w[2] - ref[2] * w[1],
        ref[2] * w[0] - ref[0] * w[2],
        ref[0] * w[1] - ref[1] * w[0],
    ]
    l = math.sqrt(sum(v * v for v in u))
    u = [v / l for v in u]
    v = [
        w[1] * u[2] - w[2] * u[1],
        w[2] * u[0] - w[0] * u[2],
        w[0] * u[1] - w[1] * u[0],
    ]
    for ps, mat, uv in part.faces:
        m.face(
            [
                tuple(a[j] + x * u[j] + y * v[j] + z * length * w[j] for j in range(3))
                for x, y, z in ps
            ],
            mat,
            uv,
        )


def bottle(m, x, y, z, height, r, k, label, cap, lay=False):
    b = Mesh()
    rings = []
    n = 6 if lay else 10
    for h, rr in [
        (0, r),
        (0.17 * height, r),
        (0.54 * height, r),
        (0.66 * height, r),
        (0.76 * height, 0.42 * r),
        (0.97 * height, 0.42 * r),
        (height, 0.37 * r),
    ]:
        rings.append(
            [
                (rr * math.cos(i * math.tau / n), rr * math.sin(i * math.tau / n), h)
                for i in range(n)
            ]
        )
    b.face(list(reversed(rings[0])), k)
    b.face(rings[-1], cap)
    for j, (aa, bb) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            q = (i + 1) % n
            angle = (i + 0.5) * math.tau / n
            band = (
                label
                if math.sin(angle) < -0.35
                else label + "_cream" if math.sin(angle) > 0.35 else k
            )
            b.face(
                [aa[i], aa[q], bb[q], bb[i]],
                cap if j == 5 else band if j == 1 else k,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
    if lay:
        # Lying bottles point toward the back of the crate; maintain handedness.
        for ps, mat, uv in b.faces:
            m.face([(x + a, y - c, z + bb) for a, bb, c in ps], mat, uv)
    else:
        m.add(b.transformed(dx=x, dy=y, dz=z))


def textures(images, art):
    p = "vegetable_rack3_"
    colors = {
        "edge": (160, 130, 74),
        "shadow": (109, 78, 35),
        "amber": (117, 55, 14),
        "amberlight": (154, 75, 20),
        "green": (43, 91, 35),
        "purple": (81, 43, 74),
        "blueglass": (37, 41, 78),
        "label": (23, 46, 96),
        "label_cream": (214, 204, 155),
        "cap": (96, 91, 33),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))
    if p + "wood" not in images:
        s = art["shisan_furniture_3_15"][1]
        im = s.crop((65, 43, 89, 48))
        if im.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Bottle table wood sample crosses source alpha")
        im = im.resize((128, 32))
        im.putalpha(255)
        images[p + "wood"] = im
    return {k: p + k for k in [*colors, "wood"]}


def whole(images, art):
    t = textures(images, art)
    m = Mesh()
    # Six joined planks form the tabletop; small seams preserve real board boundaries.
    for i in range(6):
        y = -0.45 + i * 0.15
        box(m, -0.49, 1.49, y, y + 0.147, 1.01, 1.06, t["wood"])
    for x in (-0.30, 1.30):
        for y in (-1, 1):
            beam(m, (x, y * 0.48, 0.035), (x, y * 0.25, 1.02), 0.075, 0.075, t["wood"])
        beam(m, (x, -0.38, 0.40), (x, 0.38, 0.40), 0.055, 0.065, t["wood"])
        beam(m, (x, -0.33, 0.72), (x, 0.33, 0.72), 0.045, 0.055, t["edge"])
    beam(m, (-0.30, 0, 0.34), (1.30, 0, 0.34), 0.06, 0.06, t["edge"])
    # Lower slatted crates contain rows of laid amber bottles with visible blue labels.
    for c in (0, 1):
        x0 = c - 0.43
        x1 = c + 0.43
        y0 = -0.33
        y1 = 0.33
        box(m, x0, x1, y0, y1, 0.28, 0.31, t["wood"])
        for z in (0.315, 0.405, 0.495):
            box(m, x0, x1, y0, y0 + 0.025, z, z + 0.065, t["wood"])
            box(m, x0, x1, y1 - 0.025, y1, z, z + 0.065, t["wood"])
            box(m, x0, x0 + 0.025, y0 + 0.025, y1 - 0.025, z, z + 0.065, t["wood"])
            box(m, x1 - 0.025, x1, y0 + 0.025, y1 - 0.025, z, z + 0.065, t["wood"])
        for i in range(8):
            for j in range(2):
                bottle(
                    m,
                    x0 + 0.07 + i * 0.102,
                    -0.12 + j * 0.25,
                    0.40,
                    0.22,
                    0.031,
                    t["amberlight"],
                    t["label"],
                    t["cap"],
                    True,
                )
    # Sparse mixed-color tall wine stock in the first cell, dense amber stock in the second.
    wines = [
        (-0.26, -0.18, "green"),
        (0.02, -0.12, "green"),
        (0.26, -0.18, "green"),
        (-0.18, 0.18, "purple"),
        (0.12, 0.16, "purple"),
        (0.33, 0.18, "green"),
    ]
    for i, (x, y, color) in enumerate(wines):
        bottle(
            m,
            x,
            y,
            1.06,
            0.37 if i != 3 else 0.43,
            0.043,
            t[color],
            t["label"],
            t["cap"],
        )
    for i in range(5):
        for j in range(4):
            bottle(
                m,
                0.66 + i * 0.15,
                -0.25 + j * 0.16,
                1.06,
                0.32,
                0.043,
                t["amberlight" if (i + j) % 3 else "amber"],
                t["label"],
                t["cap"],
            )
    # Timber ends are grounded exactly, including the tilted square-section support faces.
    low = min(p[2] for ps, _, _ in m.faces for p in ps)
    return m.transformed(dz=-low)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Bottle trestle display requires source records")
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    m = whole(images, source_art).transformed(
        0 if props["Facing"] == "S" else 90, dx=-gx, dy=-gy
    )
    return (
        partition(m, p),
        "Two-cell timber trestle display with mixed wine bottles, dense amber bottles and stocked wooden crates",
    )
