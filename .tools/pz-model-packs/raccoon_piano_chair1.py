"""Burgundy tufted piano bench with painted turned legs and end adjustment wheel."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_62", "shisan_otherfurniture_63"}


def textures(images, art):
    p = "piano_chair1_"
    colors = {
        "frame": (235, 235, 225),
        "leg": (235, 235, 225),
        "silver": (125, 134, 130),
        "dark": (72, 78, 72),
        "button": (99, 25, 58),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))
    s = art["shisan_otherfurniture_62"][1]
    if p + "tuft" not in images:
        im = s.transform(
            (64, 40),
            Image.Transform.QUAD,
            (23, 4, 8, 12, 40, 27, 57, 19),
            Image.Resampling.BICUBIC,
        )
        assert im.getchannel("A").getextrema()[0] >= 240
        im.putalpha(255)
        images[p + "tuft"] = im
    if p + "burgundy" not in images:
        im = s.crop((39, 31, 46, 34))
        assert im.getchannel("A").getextrema()[0] >= 240
        im = im.resize((14, 6))
        im.putalpha(255)
        images[p + "burgundy"] = im
    return {k: p + k for k in [*colors, "tuft", "burgundy"]}


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def outline(a, b, r, z):
    row = []
    for cx, cy, start in [
        (a - r, b - r, 0),
        (-a + r, b - r, 90),
        (-a + r, -b + r, 180),
        (a - r, -b + r, 270),
    ]:
        for j in range(8):
            q = math.radians(start + 90 * j / 7)
            row.append((cx + r * math.cos(q), cy + r * math.sin(q), z))
    return row


def cushion(m, t):
    n = 32
    rings = [
        outline(0.305, 0.165, 0.043, 0.36),
        outline(0.325, 0.185, 0.052, 0.405),
        outline(0.315, 0.175, 0.050, 0.465),
    ]
    m.face(rings[0][::-1], t["burgundy"])
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            q = (i + 1) % n
            m.face(
                [a[i], a[q], b[q], b[i]],
                t["burgundy"],
                [
                    (i / n, 1 - j / 2),
                    ((i + 1) / n, 1 - j / 2),
                    ((i + 1) / n, 1 - (j + 1) / 2),
                    (i / n, 1 - (j + 1) / 2),
                ],
            )
    buttons = [(x, y) for x in (-0.19, -0.065, 0.065, 0.19) for y in (-0.09, 0, 0.09)]

    def height(x, y, rho):
        return (
            0.465
            + 0.029 * (1 - rho**4)
            - sum(
                0.009 * math.exp(-((x - a) ** 2 / 0.0007 + (y - b) ** 2 / 0.0005))
                for a, b in buttons
            )
        )

    rows = []
    for rho in (0.20, 0.40, 0.60, 0.80, 1):
        rows.append(
            [(x * rho, y * rho, height(x * rho, y * rho, rho)) for x, y, z in rings[-1]]
        )
    # Force the outer edge to meet the rolled cushion sides exactly.
    rows[-1] = rings[-1]
    center = (0, 0, height(0, 0, 0))

    def uv(p):
        return (p[0] / 0.63 + 0.5, p[1] / 0.35 + 0.5)

    for i in range(n):
        q = (i + 1) % n
        m.face(
            [center, rows[0][i], rows[0][q]],
            t["tuft"],
            [uv(center), uv(rows[0][i]), uv(rows[0][q])],
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            q = (i + 1) % n
            ps = [a[i], b[i], b[q], a[q]]
            m.face(ps, t["tuft"], [uv(p) for p in ps])
    # Small inset buttons add real detail while source artwork retains the tuft pattern.
    top_faces = [ps for ps, key, uv in m.faces if key == t["tuft"]]

    def seated_z(x, y):
        for ps in top_faces:
            for i in range(1, len(ps) - 1):
                a, b, c = ps[0], ps[i], ps[i + 1]
                det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(det) < 1e-12:
                    continue
                u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / det
                v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / det
                w = 1 - u - v
                if min(u, v, w) >= -1e-7:
                    return u * a[2] + v * b[2] + w * c[2]
        raise ValueError("Button lies outside actual cushion")

    for x, y in buttons:
        z = seated_z(x, y)
        m.frustum(x, y, z - 0.001, 0.006, 0.006, 0.002, t["button"], 8)


def turned_leg(m, x, y, k):
    n = 12
    profile = [
        (0, 0.019),
        (0.010, 0.024),
        (0.027, 0.025),
        (0.045, 0.017),
        (0.068, 0.015),
        (0.18, 0.019),
        (0.255, 0.025),
        (0.315, 0.025),
    ]
    rows = []
    for z, r in profile:
        rows.append(
            [
                (
                    x + r * math.cos(i * math.tau / n),
                    y + r * math.sin(i * math.tau / n),
                    z,
                )
                for i in range(n)
            ]
        )
    m.face(rows[0][::-1], k)
    m.face(rows[-1], k)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            m.face(
                [a[i], a[q], b[q], b[i]],
                k,
                [
                    (i / n, 1 - j / 7),
                    ((i + 1) / n, 1 - j / 7),
                    ((i + 1) / n, 1 - (j + 1) / 7),
                    (i / n, 1 - (j + 1) / 7),
                ],
            )


def whole(images, art):
    t = textures(images, art)
    m = Mesh()
    cushion(m, t)
    for y in (-0.14, 0.14):
        box(m, -0.285, 0.285, y - 0.016, y + 0.016, 0.295, 0.36, t["frame"])
    for x in (-0.285, 0.285):
        box(m, x - 0.016, x + 0.016, -0.124, 0.124, 0.295, 0.36, t["frame"])
    for x in (-0.274, 0.274):
        for y in (-0.129, 0.129):
            turned_leg(m, x, y, t["leg"])
    m.segment((0.300, 0, 0.355), (0.334, 0, 0.355), 0.014, t["dark"], 8)
    m.segment((0.334, 0, 0.355), (0.350, 0, 0.355), 0.032, t["silver"], 14)
    m.segment((0.350, 0, 0.355), (0.354, 0, 0.355), 0.017, t["silver"], 12)
    m.smooth({t["leg"], t["burgundy"], t["tuft"]})
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Piano bench requires original source artwork")
    return (
        whole(images, source_art).transformed({"S": 0, "E": 90}[props["Facing"]]),
        "Low burgundy tufted piano bench with white painted apron, four turned legs and silver short-end adjustment wheel",
    )
