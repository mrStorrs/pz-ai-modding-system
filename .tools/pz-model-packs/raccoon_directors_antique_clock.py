"""Source-shaped static grandfather clock with recessed arched door and finite case."""

import math
from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh

P = "directors_clock_"
NAMES = {f"shisan_rpd4_{i}" for i in range(44, 48)}
TURNS = {
    "shisan_rpd4_44": 0,
    "shisan_rpd4_45": 270,
    "shisan_rpd4_46": 180,
    "shisan_rpd4_47": 90,
}
K = 78.383666
SHIFTS = {
    "shisan_rpd4_44": (0, 0),
    "shisan_rpd4_45": (0.0078125, -0.0078125),
    "shisan_rpd4_46": (-0.00390625, -0.05859375),
    "shisan_rpd4_47": (-0.05859375, -0.00390625),
}


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def turn(p, deg):
    a = math.radians(deg)
    x, y, z = p
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)


def height_fit(z):
    # Rear-source height correction preserves the circular dial and socket in object space.
    profile = [
        (0, 0),
        (1.4, 1.3818),
        (1.428, 1.407525),
        (1.722, 1.701525),
        (1.75, 1.72725),
        (3, 2.961),
    ]
    for (a, u), (b, v) in zip(profile, profile[1:]):
        if z <= b:
            return u + (z - a) * (v - u) / (b - a)
    raise ValueError("Clock height outside calibrated profile")


def place(p, name):
    x, y, z = turn(p, TURNS[name])
    dx, dy = SHIFTS[name]
    return x + dx, y + dy, height_fit(z) if TURNS[name] in (90, 180) else z


def triangulate(poly):
    ids = list(range(len(poly)))
    out = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(poly[a], poly[b], poly[c]) <= 1e-12:
                continue
            if any(
                k not in (a, b, c)
                and min(
                    cross(poly[a], poly[b], poly[k]),
                    cross(poly[b], poly[c], poly[k]),
                    cross(poly[c], poly[a], poly[k]),
                )
                >= -1e-12
                for k in ids
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Cannot triangulate clock profile")
    out.append(tuple(ids))
    return out


def prism(poly, y0, y1, key):
    if (
        sum(poly[i - 1][0] * p[1] - p[0] * poly[i - 1][1] for i, p in enumerate(poly))
        < 0
    ):
        poly = list(reversed(poly))
    m = Mesh()
    a = [(x, y0, z) for x, z in poly]
    b = [(x, y1, z) for x, z in poly]
    for tri in triangulate(poly):
        m.face([a[i] for i in tri], key)
        m.face([b[i] for i in tri[::-1]], key)
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        m.face([a[i], b[i], b[j], a[j]], key)
    return m


def box(x0, x1, y0, y1, z0, z1, key):
    m = Mesh()
    m.box(x0, x1, y0, y1, z0, z1, key)
    return m


def loft(rings, key):
    m = Mesh()
    rows = [
        [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
        for x0, x1, y0, y1, z in rings
    ]
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            m.face([a[i], a[j], b[j], b[i]], key)
    return m


def dial_surround():
    cz = 1.575
    r = 0.147
    lo, hi = 1.427, 1.831
    w = 0.294
    angles = sorted(
        set(
            [i * math.tau / 48 for i in range(48)]
            + [
                math.atan2(z - cz, x) % math.tau
                for x, z in [(-w, lo), (w, lo), (w, hi), (-w, hi)]
            ]
        )
    )
    outer = []
    inner = []
    for a in angles:
        dx, dz = math.cos(a), math.sin(a)
        t = min(
            w / abs(dx) if abs(dx) > 1e-10 else 1e10,
            (hi - cz) / dz if dz > 1e-10 else (lo - cz) / dz if dz < -1e-10 else 1e10,
        )
        outer.append((t * dx, cz + t * dz))
        inner.append((r * dx, cz + r * dz))
    m = Mesh()
    for i in range(len(angles)):
        j = (i + 1) % len(angles)
        for y, rev in [(-0.205, False), (-0.175, True)]:
            ps = [
                (outer[i][0], y, outer[i][1]),
                (outer[j][0], y, outer[j][1]),
                (inner[j][0], y, inner[j][1]),
                (inner[i][0], y, inner[i][1]),
            ]
            m.face(ps[::-1] if rev else ps, "wood")
        for rows, rev in [(outer, False), (inner, True)]:
            ps = [
                (rows[i][0], -0.205, rows[i][1]),
                (rows[i][0], -0.175, rows[i][1]),
                (rows[j][0], -0.175, rows[j][1]),
                (rows[j][0], -0.205, rows[j][1]),
            ]
            m.face(ps[::-1] if rev else ps, "wood")
    return m


def body_x(x):
    return x if abs(x) <= 0.16 else math.copysign(0.16 + (abs(x) - 0.16) * 0.8, x)


def body_y(y):
    return -0.328125 + (y + 0.328125) * 0.8928571428571429


def parts():
    out = []

    def add(tag, m):
        out.append((tag, m))

    add(
        "plinth",
        loft(
            [
                (-0.344, 0.344, -0.53125, -0.125, 0),
                (-0.344, 0.344, -0.53125, -0.125, 0.045),
                (-0.326, 0.326, -0.51325, -0.143, 0.067),
                (-0.326, 0.326, -0.51325, -0.143, 0.115),
                (-0.337, 0.337, -0.52425, -0.132, 0.128),
                (-0.337, 0.337, -0.52425, -0.132, 0.17),
                (-0.326, 0.326, -0.51325, -0.143, 0.18),
                (-0.326, 0.326, -0.51325, -0.143, 0.29),
                (-0.344, 0.344, -0.53125, -0.125, 0.325),
                (-0.344, 0.344, -0.53125, -0.125, 0.36),
                (-0.294, 0.294, -0.48125, -0.175, 0.395),
            ],
            "wood",
        ),
    )
    add("back_panel", box(-0.294, 0.294, -0.48125, -0.449, 0.39, 1.82, "wood"))
    for side in (-1, 1):
        x0, x1 = (0.269, 0.294) if side > 0 else (-0.294, -0.269)
        add("side_panel_" + str(side), box(x0, x1, -0.45, -0.175, 0.39, 1.82, "wood"))
        x0, x1 = (0.28, 0.31) if side > 0 else (-0.31, -0.28)
        for j, (y0, y1) in enumerate([(-0.485, -0.447), (-0.211, -0.17)]):
            add(
                "side_stile_" + str(side) + "_" + str(j),
                box(x0, x1, y0, y1, 0.39, 1.83, "wood"),
            )
    for side in (-1, 1):
        x0, x1 = (0.205, 0.282) if side > 0 else (-0.282, -0.205)
        add("door_jamb_" + str(side), box(x0, x1, -0.215, -0.158, 0.395, 1.48, "wood"))
    add("door_bottom", box(-0.21, 0.21, -0.215, -0.158, 0.395, 0.45, "wood"))
    arch = [
        (
            0.205 * math.cos(math.pi - i * math.pi / 16),
            1.20 + 0.15 * math.sin(math.pi - i * math.pi / 16),
        )
        for i in range(17)
    ]
    poly = [(-0.282, 1.43), (-0.282, 1.20)] + arch + [(0.282, 1.20), (0.282, 1.43)]
    add("arched_spandrel", prism(poly, -0.215, -0.158, "wood"))
    add("head_top", box(-0.294, 0.294, -0.449, -0.175, 1.79, 1.831, "wood"))
    add("dial_surround", dial_surround())
    # The dark source glass hides the mechanism; no unsupported pendulum or invented moving part.
    pane = [(-0.205, 0.449), (0.205, 0.449)] + arch[::-1]
    add("recess_back", prism(pane, -0.45, -0.441, "interior"))
    add("arched_glass", prism(pane, -0.205, -0.202, "glass"))
    add(
        "crown",
        loft(
            [
                (-0.294, 0.294, -0.48125, -0.175, 1.82),
                (-0.294, 0.294, -0.48125, -0.175, 1.861),
                (-0.344, 0.344, -0.53125, -0.125, 1.877),
                (-0.344, 0.344, -0.53125, -0.125, 1.902),
                (-0.31, 0.31, -0.49725, -0.159, 1.923),
            ],
            "wood",
        ),
    )
    add(
        "pediment",
        prism(
            [
                (-0.344, 1.898),
                (0.344, 1.898),
                (0.344, 1.935),
                (-0.07, 2.025),
                (-0.344, 1.935),
            ],
            -0.183,
            -0.125,
            "wood",
        ),
    )
    # Finite circular dial and rim, with original markings sampled on their actual front facets.
    dial = [
        (
            0.147 * math.cos(i * math.tau / 48),
            1.575 + 0.147 * math.sin(i * math.tau / 48),
        )
        for i in range(48)
    ]
    add("dial", prism(dial, -0.215, -0.201, "dial"))
    result = []
    for tag, m in out:
        if tag in ("plinth", "crown", "pediment"):
            result.append((tag, m))
            continue
        fitted = Mesh()
        for ps, k, uv in m.faces:
            fitted.face([(body_x(x), body_y(y), z) for x, y, z in ps], k, uv)
        result.append((tag, fitted))
    return result


def paint_face(ps, key, source_name, art, images, tag, part, contexts):
    if key == "interior":
        material = P + key + "_" + source_name
        if material not in images:
            v, im = art[source_name]
            samples = []
            for x in (-0.06, 0, 0.06):
                for z in (0.65, 0.85, 1.05):
                    u, w = project(place((x, body_y(-0.202), z), source_name))
                    px, py = round(u) - v[4], round(w) - v[5]
                    if (
                        0 <= px < im.width
                        and 0 <= py < im.height
                        and im.getpixel((px, py))[3] > 210
                    ):
                        samples.append(im.getpixel((px, py))[:3])
            rgb = (
                tuple(
                    sorted(c[j] for c in samples)[len(samples) // 2] for j in range(3)
                )
                if samples
                else (8, 7, 4)
            )
            images[material] = Image.new("RGBA", (4, 4), rgb + (255,))
        return material, [(0.5, 0.5) for _ in ps]
    v, im = art[source_name]
    points = [project(place(p, source_name)) for p in ps]
    context_key = (tag, source_name)
    if context_key not in contexts:
        polygons = [
            [project(place(p, source_name)) for p in poly] for poly, _, _ in part.faces
        ]
        allpoints = [p for poly in polygons for p in poly]
        xmin = math.floor(min(p[0] for p in allpoints)) - 1
        ymin = math.floor(min(p[1] for p in allpoints)) - 1
        xmax = math.ceil(max(p[0] for p in allpoints)) + 1
        ymax = math.ceil(max(p[1] for p in allpoints)) + 1
        contexts[context_key] = (polygons, xmin, ymin, xmax, ymax)
    polygons, xmin, ymin, xmax, ymax = contexts[context_key]
    material = (
        P + "glass_" + source_name if key == "glass" else P + source_name + "_" + tag
    )
    if material not in images:
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        mask = Image.new("L", (max(2, xmax - xmin), max(2, ymax - ymin)))
        draw = ImageDraw.Draw(mask)
        for poly in polygons:
            draw.polygon([(x - xmin, y - ymin) for x, y in poly], fill=255)
        tex = can.crop((xmin, ymin, xmin + mask.width, ymin + mask.height))
        q = deque()
        valid = set()
        for y in range(tex.height):
            for x in range(tex.width):
                c = tex.getpixel((x, y))
                if mask.getpixel((x, y)) and c[3] > 210:
                    valid.add((x, y))
                    q.append((x, y))
                    tex.putpixel((x, y), c[:3] + (255,))
        if not q:
            tex = Image.new("RGBA", tex.size, (69, 25, 12, 255))
        else:
            while q:
                x, y = q.popleft()
                c = tex.getpixel((x, y))
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (
                        0 <= nx < tex.width
                        and 0 <= ny < tex.height
                        and (nx, ny) not in valid
                    ):
                        valid.add((nx, ny))
                        q.append((nx, ny))
                        tex.putpixel((nx, ny), c)
        if key == "glass":
            tex.putalpha(100)
        images[material] = tex
    w, h = images[material].size
    return material, [((x - xmin) / (w - 1), (y - ymin) / (h - 1)) for x, y in points]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Clock requires all four original facings")
    deg = TURNS[name]
    result = Mesh()
    contexts = {}
    for tag, m in parts():
        for ps, key, uv in m.faces:
            a = [ps[1][i] - ps[0][i] for i in range(3)]
            b = [ps[2][i] - ps[0][i] for i in range(3)]
            n = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            nworld = turn(n, deg)
            if nworld[0] + nworld[1] + nworld[2] * 0.8 > 1e-8:
                src = name
            else:
                src = max(
                    sorted(NAMES),
                    key=lambda x: sum(turn(n, TURNS[x])[:2])
                    + turn(n, TURNS[x])[2] * 0.8,
                )
            material, uv = paint_face(
                ps, key, src, source_art, images, tag, m, contexts
            )
            result.face([place(p, name) for p in ps], material, uv)
    return (
        result,
        "Static source-shaped grandfather clock: stepped grounded plinth, wood case, arched inset glass, original round dial and raised crown",
    )
