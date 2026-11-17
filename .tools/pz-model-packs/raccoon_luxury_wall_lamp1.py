"""Finite gilt floral wall sconce with observed translucent flowers and jade leaves."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_98", "shisan_otherfurniture_99"}


def materials(images, art):
    p = "luxury_wall_lamp1_"
    names = ("gold", "goldlight", "goldshade", "petal", "green", "center")
    if all(p + k in images for k in names):
        return {k: p + k for k in names}
    samples = {k: [] for k in names}
    for sprite in sorted(NAMES):
        im = art[sprite][1]
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = im.getpixel((x, y))
                if a > 150 and r > g * 0.95 and g > b * 1.18:
                    samples[
                        "goldlight" if r > 175 else "gold" if r > 95 else "goldshade"
                    ].append((r, g, b, a))
                if 100 < a < 220 and b > r * 1.06 and g > r * 1.05 and b > g * 0.93:
                    samples["petal"].append((r, g, b, a))
                if a > 210 and g > r * 1.3 and g > b * 1.15:
                    samples["green"].append((r, g, b, a))
    im = art["shisan_otherfurniture_98"][1]
    for cx, cy in ((17, 7), (16, 28), (2, 31), (29, 44)):
        for y in range(max(0, cy - 1), min(im.height, cy + 2)):
            for x in range(max(0, cx - 1), min(im.width, cx + 2)):
                r, g, b, a = im.getpixel((x, y))
                if a > 100 and g > r * 1.3 and g > b * 1.15:
                    samples["center"].append((r, g, b, a))
    for key, values in samples.items():
        if not values:
            raise ValueError("Missing observed finish: " + key)
        rgb = tuple(
            min(255, round(sum(v[j] for v in values) / len(values) / 0.8))
            for j in range(3)
        )
        alpha = (
            255
            if key.startswith("gold")
            else round(sum(v[3] for v in values) / len(values))
        )
        images[p + key] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return {k: p + k for k in names}


def point(px, py, y=-0.455):
    x = (px - 64) / 64 + y
    z = (224 + 32 * (x + y) - py) / 78.383666
    return (x, y, z)


def pipe(m, pts, r, key, n=6):
    rows = []
    prior = None
    for i, c in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        w = [b[j] - a[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in w))
        w = [v / length for v in w]
        ref = prior or (1, 0, 0)
        dot = sum(ref[j] * w[j] for j in range(3))
        u = [ref[j] - dot * w[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in u))
        if length < 1e-8:
            ref = (0, 1, 0)
            dot = sum(ref[j] * w[j] for j in range(3))
            u = [ref[j] - dot * w[j] for j in range(3)]
            length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        prior = u
        v = [
            w[1] * u[2] - w[2] * u[1],
            w[2] * u[0] - w[0] * u[2],
            w[0] * u[1] - w[1] * u[0],
        ]
        rows.append(
            [
                tuple(
                    c[j]
                    + r
                    * (
                        u[j] * math.cos(k * math.tau / n)
                        + v[j] * math.sin(k * math.tau / n)
                    )
                    for j in range(3)
                )
                for k in range(n)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], a[j], b[j]], key, [(0, 1), (1, 1), (1, 0)])
            m.face([a[i], b[j], b[i]], key, [(0, 1), (1, 0), (0, 0)])


def curve(pts, steps=2):
    out = []
    for i in range(len(pts) - 1):
        a = pts[max(0, i - 1)]
        b = pts[i]
        c = pts[i + 1]
        d = pts[min(i + 2, len(pts) - 1)]
        for j in range(steps):
            t = j / steps
            out.append(
                tuple(
                    0.5
                    * (
                        (2 * b[k])
                        + (-a[k] + c[k]) * t
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t
                    )
                    for k in range(3)
                )
            )
    return out + [pts[-1]]


def leaf(m, c, angle, length, width, thickness, key):
    part = Mesh()
    part.ellipsoid(0, 0, 0, length, thickness, width, key, 8, 4)
    ca, sa = math.cos(angle), math.sin(angle)
    for ps, k, uv in part.faces:
        m.face(
            [
                (c[0] + x * ca - z * sa, c[1] + y, c[2] + x * sa + z * ca)
                for x, y, z in ps
            ],
            k,
            uv,
        )


def flower(m, c, r, t, turn=0, tilt=0):
    part = Mesh()
    for i in range(5):
        a = turn + i * math.tau / 5
        center = (
            r * 0.50 * math.cos(a),
            0.002 * math.cos(a * 2),
            r * 0.50 * math.sin(a),
        )
        leaf(part, center, a, r * 0.52, r * 0.30, 0.0045, t["petal"])
    part.ellipsoid(0, 0.004, 0, r * 0.27, 0.009, r * 0.27, t["center"], 8, 4)
    ca, sa = math.cos(tilt), math.sin(tilt)
    for ps, k, uv in part.faces:
        m.face(
            [
                (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z)
                for x, y, z in ps
            ],
            k,
            uv,
        )


def wall_plate(m, t):
    n = 20
    cx, cz = 0.01, 1.59
    back = [
        (
            cx + 0.045 * math.cos(i * math.tau / n),
            -0.5,
            cz + 0.066 * math.sin(i * math.tau / n),
        )
        for i in range(n)
    ]
    front = [(x, -0.481, z) for x, y, z in back]
    m.face(back, t["goldshade"])
    m.face(front[::-1], t["gold"])
    for i in range(n):
        j = (i + 1) % n
        m.face(
            [back[i], front[i], front[j], back[j]],
            t["gold"],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    c = point(94, 85, -0.46)
    m.ellipsoid(c[0], c[1], c[2], 0.029, 0.020, 0.034, t["goldlight"], 10, 4)
    for px, py, a, l, w, key in [
        (91, 83, 0.8, 0.03, 0.014, "goldlight"),
        (95, 83, -0.8, 0.035, 0.014, "gold"),
        (93, 87, 1.57, 0.04, 0.015, "goldshade"),
        (97, 85, -0.35, 0.027, 0.012, "gold"),
        (90, 86, 2.4, 0.03, 0.014, "goldlight"),
        (95, 90, 1.4, 0.025, 0.009, "goldshade"),
        (87, 85, 0, 0.025, 0.009, "gold"),
        (99, 85, 0.3, 0.032, 0.012, "goldlight"),
        (97, 88, -0.8, 0.029, 0.011, "gold"),
    ]:
        leaf(m, point(px, py, -0.455), a, l, w, 0.010, t[key])


def whole(images, art):
    t = materials(images, art)
    m = Mesh()
    wall_plate(m, t)
    paths = [
        ([(83, 64), (83, 66), (82, 69)], -0.435, -0.45, 0.0045),
        (
            [
                (94, 87),
                (91, 82),
                (88, 77),
                (89, 72),
                (92, 68),
                (94, 63),
                (92, 59),
                (91, 56),
            ],
            -0.455,
            -0.42,
            0.008,
        ),
        (
            [
                (94, 88),
                (87, 87),
                (84, 83),
                (85, 77),
                (87, 72),
                (86, 68),
                (83, 64),
                (80, 65),
            ],
            -0.46,
            -0.43,
            0.007,
        ),
        (
            [(95, 85), (101, 83), (107, 79), (108, 80), (106, 83), (102, 86)],
            -0.46,
            -0.455,
            0.0045,
        ),
        (
            [(94, 63), (98, 60), (99, 56), (98, 54), (96, 53), (94, 54)],
            -0.455,
            -0.455,
            0.006,
        ),
        (
            [(92, 60), (88, 58), (86, 53), (88, 49), (91, 49), (93, 51), (92, 54)],
            -0.455,
            -0.455,
            0.0065,
        ),
        (
            [(94, 88), (95, 93), (97, 98), (100, 99), (101, 97), (100, 95)],
            -0.46,
            -0.455,
            0.006,
        ),
        ([(91, 82), (84, 79), (79, 79), (76.4, 78.8)], -0.455, -0.35, 0.0055),
        ([(95, 88), (100, 89), (103, 92)], -0.455, -0.35, 0.0055),
        ([(94, 84), (92, 79), (90, 76)], -0.455, -0.38, 0.006),
        (
            [(94, 84), (95, 78), (95, 72), (94, 68), (95, 65), (97, 62)],
            -0.46,
            -0.455,
            0.0075,
        ),
        (
            [(94, 84), (98, 79), (99, 74), (100, 70), (101, 67), (99, 65), (97, 65)],
            -0.46,
            -0.41,
            0.0065,
        ),
    ]
    for coords, y0, y1, r in paths:
        pts = [
            point(x, z, y0 + (y1 - y0) * i / (len(coords) - 1))
            for i, (x, z) in enumerate(coords)
        ]
        pipe(m, curve(pts), r, t["gold"])
    for px, py, y, r, a, tilt in [
        (91.3, 55.5, -0.42, 0.062, 0.2, 0),
        (90.3, 76, -0.38, 0.065, 0.6, 0),
        (76.7, 78.8, -0.35, 0.067, 0.1, 0.17),
        (103.2, 91.9, -0.35, 0.067, 0.4, -0.17),
    ]:
        flower(m, point(px, py, y), r, t, a, tilt)
    for px, py, y, a, l, w in [
        (80, 64.8, -0.43, 1.3, 0.038, 0.015),
        (100.5, 74.8, -0.40, 0.6, 0.052, 0.027),
    ]:
        leaf(m, point(px, py, y), a, l, w, 0.007, t["green"])
    for px, py, y, rx, rz in [
        (107, 79, -0.455, 0.021, 0.024),
        (82, 69, -0.45, 0.015, 0.015),
        (85, 85, -0.45, 0.018, 0.012),
    ]:
        c = point(px, py, y)
        m.ellipsoid(c[0], c[1], c[2], rx, 0.012, rz, t["gold"], 8, 4)
    m.smooth(set(t.values()))
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Floral sconce requires both original facings")
    m = whole(images, source_art)
    if props["Facing"] == "E":
        out = Mesh()
        for i, (ps, k, uv) in enumerate(m.faces):
            out.face(
                [(y, x + 0.03125, z) for x, y, z in ps[::-1]],
                k,
                uv[::-1],
                (
                    [(ny, nx, nz) for nx, ny, nz in m.face_normals[i][::-1]]
                    if i in m.face_normals
                    else None
                ),
            )
        m = out
    return (
        m,
        "Gilt wall-mounted floral sconce with curled vine arms, four translucent blue-gray flowers and jade-green centers/leaves",
    )
