"""Narrow variegated fountain foliage and hanging plantlets in a raised metal bowl stand."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_plant_44"}
P = "plant7_"
K = 78.383666
FOLIAGE_GAIN = 1.25
CX = -0.01953125
CY = -0.04296875
BASE = 0.52
H = 0.705
FEET = [
    (-0.1796875, -0.0078125),
    (0.0078125, 0.1171875),
    (0.140625, -0.078125),
    (-0.046875, -0.203125),
]
# Measured projected tip and arc-control positions of the visible main blades.
BLADES = [
    (46, 131, 57, 132),
    (51, 137, 59, 139),
    (57, 129, 61, 136),
    (64, 134, 64, 138),
    (67, 137, 66, 142),
    (75, 132, 70, 136),
    (80, 140, 75, 143),
    (86, 135, 78, 137),
    (90, 142, 80, 144),
    (95, 139, 82, 140),
    (99, 143, 85, 145),
    (106, 141, 88, 145),
    (42, 139, 53, 140),
    (39, 144, 51, 141),
    (35, 150, 48, 146),
    (32, 151, 49, 148),
    (40, 154, 48, 149),
    (34, 158, 47, 152),
    (32, 164, 49, 151),
    (92, 148, 82, 148),
    (100, 152, 85, 150),
    (104, 156, 88, 149),
    (108, 161, 89, 151),
    (105, 165, 89, 153),
    (109, 170, 93, 155),
    (104, 174, 91, 155),
    (105, 177, 92, 155),
    (101, 182, 91, 157),
    (96, 185, 87, 156),
    (92, 187, 85, 157),
    (32, 173, 42, 157),
    (34, 176, 43, 158),
    (37, 183, 42, 160),
    (38, 188, 43, 162),
    (42, 193, 45, 162),
    (45, 198, 48, 163),
    (48, 200, 49, 165),
    (51, 202, 51, 165),
    (54, 199, 55, 166),
    (57, 196, 58, 164),
    (60, 190, 60, 166),
    (46, 189, 48, 163),
    (42, 185, 46, 162),
    (37, 179, 43, 158),
    (53, 145, 58, 145),
    (71, 143, 68, 145),
    (79, 150, 72, 150),
    (47, 161, 55, 155),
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
            0.03 + width * (math.sin(math.pi * (i / steps) ** 0.7) ** 0.55)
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


def bowl():
    profile = [
        (0.140, BASE),
        (0.145, BASE + 0.008),
        (0.150, BASE + 0.026),
        (0.154, H - 0.023),
        (0.157, H - 0.008),
        (0.157, H),
        (0.145, H),
        (0.144, H - 0.015),
        (0.127, BASE + 0.012),
    ]
    rows = [
        [
            (
                CX + r * math.cos(j * math.tau / 20),
                CY + r * math.sin(j * math.tau / 20),
                z,
            )
            for j in range(20)
        ]
        for r, z in profile
    ]
    m = Mesh()
    m.face(rows[0][::-1], P + "bowl")
    for a, b in zip(rows, rows[1:]):
        for j in range(20):
            k = (j + 1) % 20
            m.face([a[j], a[k], b[k], b[j]], P + "bowl")
    m.face(rows[-1], P + "bowl")
    return m


def mask(m):
    out = Image.new("1", (128, 256))
    d = ImageDraw.Draw(out)
    for ps, k, u in m.faces:
        d.polygon([screen(p) for p in ps], fill=1)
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
    v, im = art["shisan_plant_44"]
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
    if kind == "leaf" and FOLIAGE_GAIN != 1:

        def tone(c):
            value = c * FOLIAGE_GAIN
            return round(
                value
                if value <= 225
                else 225 + 30 * (1 - math.exp(-(value - 225) / 30))
            )

        for y in range(h):
            for x in range(w):
                r, g, b, a = tex.getpixel((x, y))
                tex.putpixel((x, y), (tone(r), tone(g), tone(b), 255))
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


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Original Plant7 artwork required")
    leaves = []
    petioles = Mesh()
    runners = Mesh()
    depths = []
    crowns = Mesh()
    for i, (tx, ty, cx, cy) in enumerate(BLADES):
        depth = [-0.30, 0.24, -0.16, 0.10, -0.08, 0.31, -0.24, 0.16][i % 8]
        roll = [0.4, -1.2, 0.8, -0.7, 1.4, -1.0, 0.5, -0.4][i % 8]
        root = (64 + (i % 5 - 2) * 0.55, 158 + (i % 3 - 1) * 1.1, CX + CY)
        lm, centers = blade(
            root, (cx, cy), (tx, ty), depth, roll, 0.60 if i < 30 else 0.85
        )
        leaves.append(lm)
        depths.append(depth)
        soilroot = (
            CX + (i % 4 - 1.5) * 0.012,
            CY + ((i * 3) % 5 - 2) * 0.012,
            H - 0.031,
        )
        tube(petioles, [soilroot, centers[1]], 0.0017, P + "green", 4)
    for i, (tx, ty) in enumerate(
        [
            (62, 151),
            (67, 153),
            (69, 157),
            (60, 158),
            (65, 146),
            (64, 149),
            (68, 162),
            (62, 164),
        ]
    ):
        root = (64 + (i % 3 - 1) * 1.5, 170 + (i % 2), CX + CY)
        control = ((root[0] + tx) / 2, ty + 4)
        depth = [-0.08, 0.10, 0.02][i % 3]
        lm, cs = blade(root, control, (tx, ty), depth, 0.3 * (-1) ** i, 0.9, 3)
        leaves.append(lm)
        depths.append(depth)
        soilroot = (CX + (i % 3 - 1) * 0.007, CY, H - 0.031)
        tube(petioles, [soilroot, cs[1]], 0.0017, P + "green", 4)
    # Two observed pendant runners terminate in small radial plantlets.
    for j, (path, tips) in enumerate(
        [
            (
                [(67, 160), (77, 174), (81, 184), (85, 191)],
                [
                    (80, 193),
                    (82, 189),
                    (85, 187),
                    (89, 190),
                    (92, 192),
                    (89, 194),
                    (86, 197),
                ],
            ),
            (
                [(64, 160), (66, 180), (70, 191), (73, 199)],
                [
                    (67, 198),
                    (70, 195),
                    (74, 195),
                    (77, 198),
                    (77, 202),
                    (73, 204),
                    (70, 202),
                ],
            ),
        ]
    ):
        d = 0.10 if j == 0 else 0.18
        pts = [point(x, y, d) for x, y in path]
        rootsoil = (CX + 0.015, CY - 0.005, H - 0.032)
        control = point(path[0][0] + 4, 151, d)
        entry = [
            tuple(
                (1 - t) ** 2 * rootsoil[k]
                + 2 * (1 - t) * t * control[k]
                + t * t * pts[0][k]
                for k in range(3)
            )
            for t in [0, 0.2, 0.4, 0.6, 0.8, 1]
        ]
        tube(runners, entry + pts[1:], 0.0012, P + "runner")
        crowns.ellipsoid(*pts[-1], 0.005, 0.005, 0.005, P + "green", 8, 4)
        center = path[-1]
        for k, (tx, ty) in enumerate(tips):
            control = ((center[0] + tx) / 2, (center[1] + ty) / 2 - 1.5)
            lm, cs = blade(
                (center[0], center[1], d),
                control,
                (tx, ty),
                d + (0.035 if k % 2 else -0.035),
                (-1) ** k * 0.7,
                0.35,
                3,
            )
            leaves.append(lm)
            depths.append(d)
    container = bowl()
    soil = Mesh()
    soil.frustum(
        CX, CY, BASE + 0.011, 0.128, 0.143, H - 0.021 - (BASE + 0.011), P + "soil", 20
    )
    stand = Mesh()
    for x, y in FEET:
        radius = math.hypot(x - CX, y - CY)
        top = (
            CX + (x - CX) * 0.145 / radius,
            CY + (y - CY) * 0.145 / radius,
            BASE + 0.001,
        )
        tube(stand, [(x, y, 0), (x, y, BASE - 0.04), top], 0.0045, P + "stand", 6)
    stand.torus(CX, CY, BASE - 0.002, 0.145, 0.006, P + "stand", 24, 6)
    for a, b in ((0, 2), (1, 3)):
        stand.segment((*FEET[a], 0.16), (*FEET[b], 0.16), 0.0045, P + "brace", 8)
    if P + "green" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        colors = [
            can.getpixel((x, y))
            for y in range(148, 166)
            for x in range(59, 72)
            if can.getpixel((x, y))[3] > 150
            and can.getpixel((x, y))[1] > can.getpixel((x, y))[0] * 1.05
        ]
        rgb = tuple(round(sum(c[k] for c in colors) / len(colors)) for k in range(3))
        images[P + "green"] = Image.new("RGBA", (4, 4), rgb + (255,))
        images[P + "runner"] = Image.new("RGBA", (4, 4), rgb + (255,))
        top = Mesh()
        top.face(soil.faces[1][0], P + "soil")
        foot = mask(top)
        colors = []
        for y in range(161, 177):
            for x in range(53, 80):
                r, g, b, a = can.getpixel((x, y))
                if (
                    foot.getpixel((x, y))
                    and a > 200
                    and max(r, g, b) < 70
                    and r >= g * 0.95
                    and b <= g * 0.95
                ):
                    colors.append((r, g, b))
        if not colors:
            raise ValueError("No original dark soil samples")
        rgb = tuple(round(sum(c[k] for c in colors) / len(colors)) for k in range(3))
        images[P + "soil"] = Image.new("RGBA", (4, 4), rgb + (255,))
    out = Mesh()
    if P + "stand" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        foot = mask(stand)
        colors = []
        for y in range(190, 232):
            for x in range(49, 80):
                r, g, b, a = can.getpixel((x, y))
                if (
                    foot.getpixel((x, y))
                    and a > 70
                    and min(r, g, b) > 45
                    and max(r, g, b) - min(r, g, b) < 55
                    and r >= g * 0.92
                ):
                    colors.append((r, g, b))
        if not colors:
            raise ValueError("No actual stand metal samples")
        rgb = tuple(round(sum(c[k] for c in colors) / len(colors)) for k in range(3))
        images[P + "stand"] = Image.new("RGBA", (4, 4), rgb + (255,))
    if P + "brace" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        braces = Mesh()
        for ps, k, u in stand.faces:
            if k == P + "brace":
                braces.face(ps, k, u)
        foot = mask(braces)
        colors = []
        for y in range(200, 219):
            for x in range(51, 78):
                r, g, b, a = can.getpixel((x, y))
                if (
                    foot.getpixel((x, y))
                    and a > 100
                    and min(r, g, b) > 80
                    and max(r, g, b) - min(r, g, b) < 50
                ):
                    colors.append((r, g, b))
        if not colors:
            raise ValueError("No actual cross brace finish samples")
        rgb = tuple(round(sum(c[k] for c in colors) / len(colors)) for k in range(3))
        images[P + "brace"] = Image.new("RGBA", (4, 4), rgb + (255,))
    out.add(stand)
    # Cylindrical finish sampling excludes green foliage and continues observed metal around hidden surfaces.
    if P + "bowl_finish" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        tex = Image.new("RGBA", (65, 33))
        seeds = []
        missing = []
        for y in range(33):
            z = BASE + (H - BASE) * (1 - y / 32)
            for x in range(65):
                theta = x * math.tau / 64
                delta = theta - math.pi / 4
                theta = math.pi / 4 + math.atan2(math.sin(delta), abs(math.cos(delta)))
                px, py = screen(
                    (CX + 0.151 * math.cos(theta), CY + 0.151 * math.sin(theta), z)
                )
                px = max(0, min(127, round(px)))
                py = max(0, min(255, round(py)))
                r, g, b, a = can.getpixel((px, py))
                valid = (
                    a > 150 and min(r, g, b) > 20 and max(r, g, b) - min(r, g, b) < 38
                )
                if valid:
                    seeds.append((x, y, (r, g, b, 255)))
                    tex.putpixel((x, y), (r, g, b, 255))
                else:
                    missing.append((x, y))
        if not seeds:
            raise ValueError("No original metal bowl samples")
        for x, y in missing:
            tex.putpixel(
                (x, y),
                min(seeds, key=lambda p: (x - p[0]) ** 2 + 4 * (y - p[1]) ** 2)[2],
            )
        images[P + "bowl_finish"] = tex
        images[P + "bowl_inner"] = Image.new("RGBA", (4, 4), (76, 66, 58, 255))
    container.smooth({P + "bowl"})
    for i, (ps, k, u) in enumerate(container.faces):
        if len(ps) > 4:
            out.face(ps, P + "bowl_inner")
            continue
        us = [(math.atan2(p[1] - CY, p[0] - CX) % math.tau) / math.tau for p in ps]
        if max(us) - min(us) > 0.5:
            us = [1 if a < 1e-7 else a for a in us]
        out.face(
            ps,
            P + "bowl_finish",
            list(zip(us, [max(0, min(1, 1 - (p[2] - BASE) / (H - BASE))) for p in ps])),
            container.face_normals.get(i),
        )
    out.add(soil)
    out.add(petioles)
    out.add(runners)
    out.add(crowns)
    for i, lm in enumerate(leaves):
        key = P + "leaf" + str(i)
        rect = finish(images, key, source_art, lm, "leaf")
        if i < 56:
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
                        (x, y), (round(r * 0.75), round(g * 0.8), round(b * 0.75), 255)
                    )
            images[under] = tex
        mapped(out, lm, key, rect, under)
    return (
        out,
        "Dense curved variegated narrow blades with two hanging plantlets, soil and metal bowl on four-legged crossed-brace stand",
    )
