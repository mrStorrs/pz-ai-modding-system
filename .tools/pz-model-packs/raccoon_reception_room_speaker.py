"""Original small wooden reception speaker, with real circular apertures and cones."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from raccoon_casino_logo import triangulate

P = "reception_room_speaker_"
NAMES = ("shisan_rpd4_70", "shisan_rpd4_71")
R = 0.10546875
T = 0.012
H = 0.316
CX = 0.01953125
CY = -0.00390625
K = 78.383666
HASHES = {
    "shisan_rpd4_70": "466246828378adb4ff5383eef05a8137e38a1525e6cbfe8dc3530e537cd702ae",
    "shisan_rpd4_71": "ee52d4d48ac2e762643c2878ec3f447b608461d22cc17a8c33d247aac2d54bd6",
}
DRIVERS = ((0.105, 0.0775, 0.068, 20), (0.235, 0.041, 0.034, 16))
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    l = math.sqrt(dot(n, n))
    assert l > 1e-12
    return tuple(v / l for v in n)


def orient(p, turn=0):
    x, y, z = p
    if turn == 270:
        x, y = y, -x
    return (x + CX, y + CY, z)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def sample(src, p, turn=0):
    x, y = project(orient(p, turn))
    x -= 0.5
    y -= 0.5
    ix = math.floor(x)
    iy = math.floor(y)
    fx = x - ix
    fy = y - iy
    out = [0.0, 0.0, 0.0, 0.0]
    for dx, dy, w in [
        (0, 0, (1 - fx) * (1 - fy)),
        (1, 0, fx * (1 - fy)),
        (0, 1, (1 - fx) * fy),
        (1, 1, fx * fy),
    ]:
        if 0 <= ix + dx < 128 and 0 <= iy + dy < 256:
            c = src.getpixel((ix + dx, iy + dy))
            for i in range(4):
                out[i] += w * c[i]
    return out


def geometry():
    m = Mesh()
    parts = []

    def record(start, label, parent=None, contact=None):
        parts.append(
            {
                "label": label,
                "start": start,
                "end": len(m.faces),
                "parent": parent,
                "contact": contact,
            }
        )
        return len(parts) - 1

    start = len(m.faces)
    outer = Mesh()
    outer.box(-R, R, -R, R, 0, H, "wood")
    for i, (ps, k, uv) in enumerate(outer.faces):
        if i == 3:
            continue
        key = (
            "bottom"
            if i == 0
            else (
                "top" if i == 1 else "rear" if i == 2 else "left" if i == 4 else "right"
            )
        )
        m.face(ps, key)
    ri = R - T
    inner = Mesh()
    inner.box(-ri, ri, -ri, ri, T, H - T, "inside")
    for i, (ps, k, uv) in enumerate(inner.faces):
        if i != 3:
            m.face(ps[::-1], "inside")
    holes = []
    for zc, r, inn, n in DRIVERS:
        holes.append(
            [
                (r * math.cos(-i * math.tau / n), zc + r * math.sin(-i * math.tau / n))
                for i in range(n)
            ]
        )
    for depth, rr, z0, z1, reverse, key in [
        (R, R, 0, H, True, "front"),
        (ri, ri, T, H - T, False, "inside"),
    ]:
        poly, tris = triangulate([(-rr, z0), (rr, z0), (rr, z1), (-rr, z1)], holes)
        for ids in tris:
            ps = [(poly[i][0], depth, poly[i][1]) for i in ids]
            m.face(ps[::-1] if reverse else ps, key)
    for zc, r, inn, n in DRIVERS:
        a = [
            (r * math.cos(i * math.tau / n), R, zc + r * math.sin(i * math.tau / n))
            for i in range(n)
        ]
        b = [(x, ri, z) for x, y, z in a]
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], b[i], b[j], a[j]], "inside")
    case = record(start, "hollow wood cabinet with two through-baffle apertures")

    def revolve(profile, zc, key, label, parent=None, contact=None, n=24):
        start = len(m.faces)
        rows = [
            [
                (r * math.cos(i * math.tau / n), y, zc + r * math.sin(i * math.tau / n))
                for i in range(n)
            ]
            for r, y in profile
        ]
        for a, b in zip(rows, rows[1:] + rows[:1]):
            for i in range(n):
                j = (i + 1) % n
                m.face([a[i], b[i], b[j], a[j]], key)
        return record(start, label, parent, contact)

    def cone(zc, ro, key, parent, n):
        start = len(m.faces)
        profile = [
            (ro, R + 0.0012),
            (ro * 0.79, R - 0.007),
            (ro * 0.38, R - 0.017),
            (ro * 0.18, R - 0.013),
        ]
        fronts = [
            [
                (r * math.cos(i * math.tau / n), y, zc + r * math.sin(i * math.tau / n))
                for i in range(n)
            ]
            for r, y in profile
        ]
        backs = [[(x, y - 0.002, z) for x, y, z in row] for row in fronts]
        for rows, reverse in [(fronts, False), (backs, True)]:
            for a, b in zip(rows, rows[1:]):
                for i in range(n):
                    j = (i + 1) % n
                    ps = [a[i], b[i], b[j], a[j]]
                    m.face(ps[::-1] if reverse else ps, key)
            c = (0, R - 0.009 - (0.002 if reverse else 0), zc)
            for i in range(n):
                j = (i + 1) % n
                ps = [rows[-1][i], c, rows[-1][j]]
                m.face(ps[::-1] if reverse else ps, key)
        a, b = fronts[0], backs[0]
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], a[j], b[j], b[i]], key)
        return record(
            start,
            key + " finite recessed diaphragm",
            parent,
            (ro * 0.998, R + 0.0005, zc),
        )

    for index, (zc, r, inn, n) in enumerate(DRIVERS):
        rim = revolve(
            [
                (r + 0.0015, R - 0.009),
                (r + 0.0015, R + 0.0032),
                (inn, R + 0.0032),
                (inn, R - 0.009),
            ],
            zc,
            "rim" if index == 0 else "tweeter_rim",
            "woofer metal rim" if index == 0 else "tweeter metal rim",
            case,
            (r + 0.0007, R - 0.004, zc),
            n,
        )
        cone(zc, inn + 0.001, "woofer" if index == 0 else "tweeter", rim, n)
    for x in [-0.073, 0.073]:
        start = len(m.faces)
        n = 8
        rr = 0.007
        a = [
            (
                x + rr * math.cos(i * math.tau / n),
                R - 0.002,
                0.185 + rr * math.sin(i * math.tau / n),
            )
            for i in range(n)
        ]
        b = [(xx, R + 0.0012, z) for xx, y, z in a]
        m.face(a, "screw")
        m.face(b[::-1], "screw")
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], b[i], b[j], a[j]], "screw")
        record(start, "small dark front fastener", case, (x, R - 0.001, 0.185))
    m.smooth({"woofer", "tweeter", "rim", "tweeter_rim"})
    for fi, (ps, key, uv) in enumerate(m.faces):
        if fi not in m.face_normals:
            continue
        nn = normal(ps)
        if any(dot(nn, n) < 0.08 for n in m.face_normals[fi]):
            m.face_normals[fi] = [nn] * len(ps)
    m.parts = parts
    return m


def prepare(images, art):
    if P + "front" in images:
        return
    sources = {}
    for n in NAMES:
        v, im = art[n]
        src = Image.new("RGBA", (128, 256))
        src.alpha_composite(im, (v[4], v[5]))
        sources[n] = src
    configs = {
        "front": ((32, 48), lambda u, v: (-R + 2 * R * u, R, H * (1 - v)), 0),
        "right": ((32, 48), lambda u, v: (R, -R + 2 * R * u, H * (1 - v)), 0),
        "left": ((32, 48), lambda u, v: (-R, R - 2 * R * u, H * (1 - v)), 270),
        "top": ((32, 32), lambda u, v: (-R + 2 * R * u, -R + 2 * R * v, H), 0),
        "frontE": ((32, 48), lambda u, v: (-R + 2 * R * u, R, H * (1 - v)), 270),
        "rear": ((24, 40), lambda u, v: (R, -R + 2 * R * u, H * (1 - v)), 0),
    }
    for key, (size, point, turn) in configs.items():
        w, h = size
        colors = {}
        queue = deque()
        src = sources[NAMES[1] if turn else NAMES[0]]
        shade = (
            0.79
            if key in ["front", "left"]
            else 0.755 if key in ["frontE", "right", "rear"] else 0.953
        )
        for y in range(h):
            for x in range(w):
                p = point((x + 0.5) / w, (y + 0.5) / h)
                c = sample(src, p, turn)
                r, g, b, a = c
                if a >= 160 and r > g * 1.08 and r > b * 1.25 and r > 40:
                    colors[x, y] = tuple(min(255, round(q / shade)) for q in c[:3]) + (
                        255,
                    )
                    queue.append((x, y))
        assert colors, key
        while queue:
            x, y = queue.popleft()
            for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in colors:
                    colors[q] = colors[x, y]
                    queue.append(q)
        tex = Image.new("RGBA", size)
        tex.putdata([colors[x, y] for y in range(h) for x in range(w)])
        images[P + key] = tex
    images[P + "bottom"] = images[P + "top"].copy()
    images[P + "inside"] = images[P + "rear"].copy()
    for key, rgb in [
        ("rim", (177, 179, 171)),
        ("rimE", (205, 207, 198)),
        ("tweeter_rim", (136, 139, 131)),
        ("tweeter_rimE", (150, 154, 144)),
        ("screw", (27, 29, 26)),
    ]:
        images[P + key] = Image.new("RGBA", (1, 1), rgb + (255,))
    for key, index, turn in [
        ("woofer", 0, 0),
        ("tweeter", 1, 0),
        ("wooferE", 0, 270),
        ("tweeterE", 1, 270),
    ]:
        zc, r, inn, n = DRIVERS[index]
        size = 24
        colors = {}
        queue = deque()
        for y in range(size):
            for x in range(size):
                px = (x + 0.5) / size * 2 * inn - inn
                pz = zc + inn - (y + 0.5) / size * 2 * inn
                c = sample(sources[NAMES[1] if turn else NAMES[0]], (px, R, pz), turn)
                if c[3] >= 160 and max(c[:3]) < 55 and max(c[:3]) - min(c[:3]) < 20:
                    colors[x, y] = tuple(
                        min(255, round(q / (0.755 if turn else 0.79))) for q in c[:3]
                    ) + (255,)
                    queue.append((x, y))
        assert colors, key
        while queue:
            x, y = queue.popleft()
            for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if 0 <= q[0] < size and 0 <= q[1] < size and q not in colors:
                    colors[q] = colors[x, y]
                    queue.append(q)
        tex = Image.new("RGBA", (size, size))
        tex.putdata([colors[x, y] for y in range(size) for x in range(size)])
        images[P + key] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == HASHES[name], "Original source drift"
    assert source_art and all(n in source_art for n in NAMES)
    for n in NAMES:
        assert art_hash(*source_art[n]) == HASHES[n], "Context source drift"
    assert props["Facing"] == ("S" if name == NAMES[0] else "E")
    prepare(images, source_art)
    m = geometry()
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        if key in ["front", "rear", "inside"]:
            uv = [((x + R) / (2 * R), (H - z) / H) for x, y, z in ps]
        elif key == "right":
            uv = [((y + R) / (2 * R), (H - z) / H) for x, y, z in ps]
        elif key == "left":
            uv = [((R - y) / (2 * R), (H - z) / H) for x, y, z in ps]
        elif key in ["top", "bottom"]:
            uv = [((x + R) / (2 * R), (y + R) / (2 * R)) for x, y, z in ps]
        elif key in ["woofer", "tweeter"]:
            zc, r, inn, n = DRIVERS[0 if key == "woofer" else 1]
            uv = [
                (
                    (x + inn + 0.001) / (2 * (inn + 0.001)),
                    (zc + inn + 0.001 - z) / (2 * (inn + 0.001)),
                )
                for x, y, z in ps
            ]
        else:
            uv = [(0.5, 0.5)] * len(ps)
        out.face(
            ps,
            P
            + (
                key + "E"
                if key in ["front", "woofer", "tweeter", "rim", "tweeter_rim"]
                and name == NAMES[1]
                else key
            ),
            uv,
            m.face_normals.get(fi, [normal(ps)] * len(ps)),
        )
    result = out.transformed(0 if name == NAMES[0] else 270, dx=CX, dy=CY)
    result.parts = m.parts
    assert result.triangles() <= 5000
    return (
        result,
        "Original small wooden bookshelf speaker: hollow cabinet, two true baffle apertures, silver woofer/dark tweeter rims and finite recessed diaphragms, two observed front fasteners; source opposite side wood retained",
    )
