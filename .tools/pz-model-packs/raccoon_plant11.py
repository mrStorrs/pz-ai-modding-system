"""Five individually bladed crowns on source-shaped woody forks in a mottled dark pot."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_plant_48"}
P = "plant11_"
K = 78.383666
FOLIAGE_GAIN = 1.30
SURFACE_GAIN = 1.25
CX = -0.02734375
CY = -0.06640625
H = 0.22
CROWNS = [
    (
        (76, 94, -0.15),
        [
            (71, 68),
            (75, 70),
            (80, 72),
            (89, 70),
            (95, 75),
            (92, 79),
            (90, 84),
            (99, 84),
            (99, 88),
            (96, 91),
            (93, 94),
            (89, 97),
            (84, 100),
            (79, 103),
            (72, 99),
            (68, 95),
            (63, 91),
            (59, 87),
            (58, 83),
            (61, 78),
            (66, 74),
            (70, 81),
        ],
    ),
    (
        (59, 114, 0.05),
        [
            (35, 103),
            (33, 107),
            (31, 111),
            (34, 115),
            (38, 119),
            (40, 123),
            (45, 125),
            (50, 128),
            (56, 126),
            (61, 122),
            (65, 118),
            (69, 112),
            (70, 107),
            (66, 101),
            (60, 96),
            (56, 91),
            (51, 89),
            (47, 92),
            (43, 95),
            (40, 99),
        ],
    ),
    (
        (82, 119, -0.02),
        [
            (68, 102),
            (70, 98),
            (76, 98),
            (82, 101),
            (91, 97),
            (96, 100),
            (102, 103),
            (101, 108),
            (101, 113),
            (98, 117),
            (96, 121),
            (94, 126),
            (91, 129),
            (87, 131),
            (81, 130),
            (76, 126),
            (70, 124),
            (66, 121),
            (65, 116),
            (66, 109),
        ],
    ),
    (
        (58, 149, 0.10),
        [
            (34, 131),
            (31, 137),
            (32, 143),
            (30, 148),
            (34, 151),
            (39, 150),
            (43, 147),
            (45, 144),
            (42, 137),
            (40, 130),
            (45, 126),
            (50, 127),
            (55, 130),
            (60, 130),
            (66, 131),
            (70, 134),
            (72, 139),
            (72, 144),
            (67, 149),
            (64, 153),
            (60, 154),
            (54, 152),
        ],
    ),
    (
        (79, 145, 0.18),
        [
            (66, 133),
            (69, 130),
            (75, 128),
            (80, 128),
            (90, 129),
            (97, 130),
            (98, 135),
            (94, 139),
            (96, 143),
            (94, 148),
            (91, 152),
            (88, 155),
            (87, 158),
            (82, 156),
            (78, 153),
            (73, 150),
            (68, 146),
            (64, 142),
            (63, 137),
            (62, 133),
        ],
    ),
]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(v):
    length = math.sqrt(dot(v, v))
    return tuple(x / length for x in v)


def screen(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def point(px, py, d):
    u = (px - 64) / 64
    return ((d + u) / 2, (d - u) / 2, (224 + 32 * d - py) / K)


def tube(m, points, r, key, sides=6):
    rings = []
    for i, p in enumerate(points):
        a = points[max(0, i - 1)]
        b = points[min(len(points) - 1, i + 1)]
        axis = unit(tuple(b[j] - a[j] for j in range(3)))
        u = unit(cross(axis, (1, 0, 0)))
        v = cross(axis, u)
        rings.append(
            [
                tuple(
                    p[k]
                    + r
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    m.face(rings[0][::-1], key)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rings[-1], key)


def blade(root, control, tip, depth, roll, width=0.55, steps=6):
    centers = []
    for i in range(steps + 1):
        t = i / steps
        px = (1 - t) ** 2 * root[0] + 2 * (1 - t) * t * control[0] + t * t * tip[0]
        py = (1 - t) ** 2 * root[1] + 2 * (1 - t) * t * control[1] + t * t * tip[1]
        d = root[2] + (depth - root[2]) * math.sin(t * math.pi / 2)
        centers.append(point(px, py, d))
    rows = []
    camera = (0.612372436, 0.612372436, 0.5)
    for i, p in enumerate(centers):
        a = centers[max(0, i - 1)]
        b = centers[min(steps, i + 1)]
        axis = unit(tuple(b[j] - a[j] for j in range(3)))
        sa, sb = screen(a), screen(b)
        dx, dy = sb[0] - sa[0], sb[1] - sa[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        w = (
            nx * 0.70710678 + ny * 0.30151134 + camera[0] * roll,
            -nx * 0.70710678 + ny * 0.30151134 + camera[1] * roll,
            -ny * 0.90453403 + camera[2] * roll,
        )
        dp = dot(w, axis)
        w = unit(tuple(w[k] - dp * axis[k] for k in range(3)))
        n = unit(cross(axis, w))
        if dot(n, camera) < 0:
            n = tuple(-q for q in n)
        q = screen(tuple(p[k] + w[k] for k in range(3)))
        s = screen(p)
        half = (
            0.25
            + 0.9 * (1 - i / steps) ** 2
            + width * (math.sin(math.pi * (i / steps) ** 0.7) ** 0.55)
        ) / math.hypot(q[0] - s[0], q[1] - s[1])
        thick = 0.00065
        rows.append(
            [
                tuple(p[k] + half * side * w[k] + level * n[k] for k in range(3))
                for side, level in [(-1, 0), (0, thick), (1, 0), (0, -thick)]
            ]
        )
    axis = unit(tuple(centers[1][k] - centers[0][k] for k in range(3)))
    n = cross(
        tuple(rows[0][1][k] - rows[0][0][k] for k in range(3)),
        tuple(rows[0][2][k] - rows[0][0][k] for k in range(3)),
    )
    if dot(n, axis) < 0:
        rows = [r[::-1] for r in rows]
    m = Mesh()
    m.face(rows[0][::-1], P + "leaf_cap")
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            k = (j + 1) % 4
            ps = [a[j], a[k], b[k], b[j]]
            n = cross(
                tuple(ps[1][t] - ps[0][t] for t in range(3)),
                tuple(ps[2][t] - ps[0][t] for t in range(3)),
            )
            mk = P + "leaf_front" if dot(n, camera) > 0 else P + "leaf_back"
            m.face(ps, mk)
    m.face(rows[-1], P + "leaf_cap")
    return m, centers


def mask(m):
    out = Image.new("1", (128, 256))
    d = ImageDraw.Draw(out)
    for ps, k, u in m.faces:
        d.polygon([screen(p) for p in ps], fill=1)
    return out


def compensated(tex, gain):
    if gain == 1:
        return tex
    out = tex.copy()

    def tone(c):
        value = c * gain
        return round(
            value if value <= 225 else 225 + 30 * (1 - math.exp(-(value - 225) / 30))
        )

    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = out.getpixel((x, y))
            out.putpixel((x, y), (tone(r), tone(g), tone(b), 255))
    return out


def finish(images, key, art, m, kind):
    q = [screen(p) for ps, k, u in m.faces for p in ps]
    x0 = math.floor(min(x for x, y in q))
    y0 = math.floor(min(y for x, y in q))
    w = max(1, math.ceil(max(x for x, y in q)) - x0)
    h = max(1, math.ceil(max(y for x, y in q)) - y0)
    rect = x0, y0, w, h
    if key in images:
        return rect
    v, im = art["shisan_plant_48"]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    foot = mask(m)
    tex = can.crop((x0, y0, x0 + w, y0 + h))
    seeds = []
    missing = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = tex.getpixel((x, y))
            valid = a > 35 and foot.getpixel((x + x0, y + y0))
            if kind == "leaf":
                valid = valid and g >= r and g > b * 1.15 and g > 15
            if kind == "bark":
                valid = valid and r > g * 1.10 and g > b * 1.10 and r > 18
            if valid:
                seeds.append((x, y, (r, g, b, 255)))
            else:
                missing.append((x, y))
    if not seeds:
        raise ValueError("No actual surface finish " + key)
    for x, y in missing:
        tex.putpixel(
            (x, y), min(seeds, key=lambda q: (x - q[0]) ** 2 + (y - q[1]) ** 2)[2]
        )
    tex.putalpha(255)
    tex = compensated(
        tex, FOLIAGE_GAIN if kind == "leaf" else SURFACE_GAIN if kind == "bark" else 1
    )
    images[key] = tex
    return rect


def mapped(out, m, key, rect, under=None):
    x, y, w, h = rect
    for i, (ps, k, u) in enumerate(m.faces):
        a, b, c = ps[:3]
        n = cross(
            tuple(b[j] - a[j] for j in range(3)), tuple(c[j] - a[j] for j in range(3))
        )
        mk = under if under and dot(n, (0.612372436, 0.612372436, 0.5)) < 0 else key
        out.face(
            ps,
            mk,
            [((screen(p)[0] - x) / w, (screen(p)[1] - y) / h) for p in ps],
            m.face_normals.get(i),
        )


def tapered(points, radii):
    m = Mesh()
    rows = []
    sides = 10
    for i, (p, r) in enumerate(zip(points, radii)):
        a = points[max(0, i - 1)]
        b = points[min(len(points) - 1, i + 1)]
        axis = unit(tuple(b[k] - a[k] for k in range(3)))
        u = unit(cross(axis, (1, 0, 0)))
        v = cross(axis, u)
        rows.append(
            [
                tuple(
                    p[k]
                    + r
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    m.face(rows[0][::-1], P + "bark")
    for a, b in zip(rows, rows[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            m.face([a[j], a[k], b[k], b[j]], P + "bark")
    m.face(rows[-1], P + "bark")
    return m


def pot():
    profile = [
        (0.102, 0),
        (0.106, 0.012),
        (0.110, H - 0.016),
        (0.112, H - 0.006),
        (0.112, H),
        (0.096, H),
        (0.094, H - 0.012),
        (0.091, 0.016),
    ]
    rows = [
        [
            (
                CX + r * math.cos(j * math.tau / 24),
                CY + r * math.sin(j * math.tau / 24),
                z,
            )
            for j in range(24)
        ]
        for r, z in profile
    ]
    m = Mesh()
    m.face(rows[0][::-1], P + "pot")
    for a, b in zip(rows, rows[1:]):
        for j in range(24):
            k = (j + 1) % 24
            m.face([a[j], a[k], b[k], b[j]], P + "pot")
    m.face(rows[-1], P + "pot")
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Original Plant11 artwork required")
    leaves = []
    nodes = Mesh()
    wood = []
    woodall = Mesh()
    paths = [
        (
            [
                (65, 205, CX + CY),
                (64, 176, -0.07),
                (66, 140, -0.09),
                (70, 113, -0.11),
                (76, 94, -0.15),
            ],
            [0.025, 0.021, 0.016, 0.012, 0.010],
        ),
        (
            [(67, 205, CX + CY), (69, 172, -0.04), (70, 146, 0), (82, 119, -0.02)],
            [0.019, 0.017, 0.013, 0.010],
        ),
        (
            [(63, 205, CX + CY), (62, 179, 0), (57, 161, 0.06), (58, 149, 0.10)],
            [0.016, 0.014, 0.011, 0.009],
        ),
        ([(66, 140, -0.09), (61, 129, -0.02), (59, 114, 0.05)], [0.011, 0.009, 0.008]),
        ([(69, 172, -0.04), (72, 157, 0.10), (79, 145, 0.18)], [0.011, 0.010, 0.009]),
    ]
    for i, (stations, radii) in enumerate(paths):
        points = [point(x, y, d) for x, y, d in stations]
        if i < 3:
            points[0] = (points[0][0], points[0][1], H - 0.026)
        part = tapered(points, radii)
        wood.append(part)
        woodall.add(part)
    for j, (root, tips) in enumerate(CROWNS):
        center = point(*root)
        nodes.ellipsoid(*center, 0.020, 0.020, 0.025, P + "crown", 8, 4)
        for k, (tx, ty) in enumerate(tips):
            rx, ry, d = root
            rx += (k % 3 - 1) * 0.35
            ry += (k % 2 - 0.5) * 0.45
            control = ((rx + tx) / 2, (ry + ty) / 2 - 1.5)
            if j == 3 and tx >= 64 and ty < ry - 6:
                control = (tx + 2, ry - 6)
            if j == 4 and tx <= 72 and ty < ry - 6:
                control = (tx - 2, ry - 4)
            depth = d + [-0.19, 0.16, -0.10, 0.22, -0.16, 0.10][(k + j) % 6]
            roll = [0.4, -0.9, 0.7, -0.6, 1.1, -0.3][(k + 2 * j) % 6]
            length = math.hypot(tx - rx, ty - ry)
            lm, cs = blade(
                (rx, ry, d),
                control,
                (tx, ty),
                depth,
                roll,
                0.75,
                4 if length > 20 else 3,
            )
            leaves.append((lm, length))
        for k, (dx, dy) in enumerate(
            [(-4, -5), (-1, -8), (3, -6), (5, -2), (-6, -12), (6, -11)]
        ):
            rx, ry, d = root
            lm, cs = blade(
                (rx, ry, d),
                ((rx + rx + dx) / 2, ry + dy * 0.6 - 1),
                (rx + dx, ry + dy),
                d + (0.025 if k % 2 else -0.025),
                (-1) ** k * 0.5,
                0.70,
                3 if math.hypot(dx, dy) > 10 else 2,
            )
            leaves.append((lm, math.hypot(dx, dy)))
    container = pot()
    soil = Mesh()
    soil.frustum(CX, CY, 0.015, 0.092, 0.094, H - 0.016 - 0.015, P + "soil", 20)
    if P + "crown" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        greens = []
        for root, tips in CROWNS:
            x, y, d = root
            for yy in range(round(y) - 2, round(y) + 3):
                for xx in range(round(x) - 2, round(x) + 3):
                    r, g, b, a = can.getpixel((xx, yy))
                    if a > 100 and g > r and g > b * 1.15:
                        greens.append((r, g, b))
        if not greens:
            raise ValueError("No original crown green samples")
        rgb = tuple(round(sum(p[k] for p in greens) / len(greens)) for k in range(3))
        images[P + "crown"] = Image.new("RGBA", (4, 4), rgb + (255,))
        top = Mesh()
        top.face(soil.faces[1][0], P + "soil")
        foot = mask(top)
        colors = []
        for y in range(198, 212):
            for x in range(55, 79):
                r, g, b, a = can.getpixel((x, y))
                if (
                    foot.getpixel((x, y))
                    and a > 180
                    and max(r, g, b) < 50
                    and max(r, g, b) - min(r, g, b) < 25
                ):
                    colors.append((r, g, b))
        if not colors:
            raise ValueError("No original soil samples")
        rgb = tuple(round(sum(p[k] for p in colors) / len(colors)) for k in range(3))
        images[P + "soil"] = Image.new("RGBA", (4, 4), rgb + (255,))
    if P + "stone" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        tex = Image.new("RGBA", (65, 49))
        seeds = []
        missing = []
        for y in range(49):
            z = H * (1 - y / 48)
            for x in range(65):
                theta = x * math.tau / 64
                delta = theta - math.pi / 4
                theta = math.pi / 4 + math.atan2(math.sin(delta), abs(math.cos(delta)))
                px, py = screen(
                    (CX + 0.108 * math.cos(theta), CY + 0.108 * math.sin(theta), z)
                )
                px = max(0, min(127, round(px)))
                py = max(0, min(255, round(py)))
                r, g, b, a = can.getpixel((px, py))
                valid = (
                    a > 120 and min(r, g, b) > 10 and max(r, g, b) - min(r, g, b) < 30
                )
                if valid:
                    seeds.append((x, y, (r, g, b, 255)))
                    tex.putpixel((x, y), (r, g, b, 255))
                else:
                    missing.append((x, y))
        if not seeds:
            raise ValueError("No original dark pot finish")
        for x, y in missing:
            tex.putpixel(
                (x, y),
                min(seeds, key=lambda p: (x - p[0]) ** 2 + 4 * (y - p[1]) ** 2)[2],
            )
        images[P + "stone"] = compensated(tex, SURFACE_GAIN)
        mean = tuple(round(sum(p[2][k] for p in seeds) / len(seeds)) for k in range(3))
        images[P + "inner"] = Image.new(
            "RGBA", (4, 4), tuple(round(c * 0.65) for c in mean) + (255,)
        )
    out = Mesh()
    container.smooth({P + "pot"})
    for i, (ps, k, u) in enumerate(container.faces):
        if len(ps) > 4:
            out.face(ps, P + "inner")
            continue
        us = [(math.atan2(p[1] - CY, p[0] - CX) % math.tau) / math.tau for p in ps]
        if max(us) - min(us) > 0.5:
            us = [1 if a < 1e-7 else a for a in us]
        out.face(
            ps,
            P + "stone",
            list(zip(us, [max(0, min(1, 1 - p[2] / H)) for p in ps])),
            container.face_normals.get(i),
        )
    out.add(soil)
    for i, part in enumerate(wood):
        key = P + "bark" + str(i)
        rect = finish(images, key, source_art, part, "bark")
        part.smooth({P + "bark"})
        part.face_normals.pop(0, None)
        part.face_normals.pop(len(part.faces) - 1, None)
        mapped(out, part, key, rect)
    out.add(nodes)
    for i, (lm, length) in enumerate(leaves):
        key = P + "leaf" + str(i)
        rect = finish(images, key, source_art, lm, "leaf")
        if length > 12:
            lm.smooth({P + "leaf_front", P + "leaf_back"})
        lm.face_normals.pop(0, None)
        lm.face_normals.pop(len(lm.faces) - 1, None)
        under = key + "_under"
        if under not in images:
            tex = images[key].copy()
            for y in range(tex.height):
                for x in range(tex.width):
                    r, g, b, a = tex.getpixel((x, y))
                    tex.putpixel(
                        (x, y), (round(r * 0.75), round(g * 0.80), round(b * 0.75), 255)
                    )
            images[under] = tex
        mapped(out, lm, key, rect, under)
    return (
        out,
        "Five spiky narrow-bladed crowns on individually tapered woody trunks and forks, dark soil and hollow mottled gray cylindrical pot",
    )
