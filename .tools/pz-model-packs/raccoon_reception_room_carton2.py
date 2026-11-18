"""Two source-measured worn cartons with finite scored folds and original prints."""

import math
import hashlib
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "reception_room_carton2_"
NAMES = {"shisan_rpd4_112"}
GROUPS = {"source": ("shisan_rpd4_112",)}
HASH = "cf12b1e9f535c7587f90236b67136ac1b4753aaca501c8353e8a993edecb6220"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
COMPENSATE = True


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return tuple(
        a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
        for j in range(3)
    )


def normal(ps):
    n = cross(
        [ps[1][j] - ps[0][j] for j in range(3)], [ps[2][j] - ps[0][j] for j in range(3)]
    )
    length = math.sqrt(dot(n, n))
    assert length > 1e-12
    return tuple(v / length for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def carton(m, center, u, v, z0, ztop, kind, crease):
    # Shared perimeter subdivisions keep the closed scored top and all four walls paired.
    e = 0.045 if kind == "upper" else 0.025
    q = 0.065
    outline = [
        (-1 + e, -1),
        (1 - e, -1),
        (1, -1 + e),
        (1, -q),
        (1, 0),
        (1, q),
        (1, 1 - e),
        (1 - e, 1),
        (0.5, 1),
        (0, 1),
        (-0.5, 1),
        (-1 + e, 1),
        (-1, 1 - e),
        (-1, q),
        (-1, 0),
        (-1, -q),
        (-1, -1 + e),
    ]

    def point(s, t, z):
        return (center[0] + u[0] * s + v[0] * t, center[1] + u[1] * s + v[1] * t, z)

    rows = []
    heights = [z0, 0.14, ztop - 0.008, ztop] if kind == "lower" else [z0, ztop]
    for j, z in enumerate(heights):
        ring = []
        for s, t in outline:
            ss, tt = s, t
            if kind == "lower" and j in (1, 2):
                # A shallow crush at the exposed front fold is part of the actual lower carton.
                tt -= 0.025 * max(0, 1 - abs(s) / 0.60) * max(0, t)
            if j == len(heights) - 1:
                z = ztop - crease * max(0, 1 - abs(t) / q)
                if kind == "lower":
                    z -= 0.004 * max(0, -s) * max(0, t)
            ring.append(point(ss, tt, z))
        rows.append(ring)
    n = len(outline)
    bottom = point(0, 0, z0)
    top = point(0, 0, ztop - crease)
    for i in range(n):
        j = (i + 1) % n
        m.face([bottom, rows[0][j], rows[0][i]], kind + "_body")
        m.face([top, rows[-1][i], rows[-1][j]], kind + "_top")
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            j = (i + 1) % n
            for ps in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                m.face(ps, kind + "_body")


def geometry():
    m = Mesh()
    carton(
        m,
        (-0.0234375, -0.0390625),
        (0.059175, -0.217125),
        (0.168875, 0.046025),
        0,
        0.28,
        "lower",
        0.002,
    )
    lower_end = len(m.faces)
    carton(
        m,
        (-0.012421875, 0.003203125),
        (0.21875, -0.125),
        (0.1015625, 0.1484375),
        0.277,
        0.43,
        "upper",
        0.005,
    )
    m.primitive_ranges = [
        ("lower_carton", 0, lower_end),
        ("upper_carton", lower_end, len(m.faces)),
    ]
    return m


def raster(m):
    size = 128 * 256
    depth = [-1e9] * size
    labels = [""] * size
    shades = [1.0] * size
    heights = [0.0] * size
    for fi, (ps, kind, uv) in enumerate(m.faces):
        nn = normal(ps)
        if dot(nn, CAM) <= 1e-10:
            continue
        light = 0.65 + 0.35 * max(0, dot(nn, LIGHT))
        pp = [project(p) + (dot(p, CAM), p[2]) for p in ps]
        a, b, c = pp
        ax, ay, az, ah = a
        bx, by, bz, bh = b
        cx, cy, cz, ch = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-10:
            continue
        for y in range(
            max(0, math.floor(min(ay, by, cy))),
            min(256, math.ceil(max(ay, by, cy)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(ax, bx, cx))),
                min(128, math.ceil(max(ax, bx, cx)) + 1),
            ):
                aa = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                bb = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                cc = 1 - aa - bb
                if min(aa, bb, cc) < -1e-9:
                    continue
                z = aa * az + bb * bz + cc * cz
                idx = y * 128 + x
                if z > depth[idx]:
                    depth[idx] = z
                    labels[idx] = kind
                    shades[idx] = light
                    heights[idx] = aa * ah + bb * bh + cc * ch
    return labels, shades, heights


def fill(seeds, rect):
    queue = deque(seeds)
    while queue:
        x, y = queue.popleft()
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                rect[0] <= q[0] < rect[2]
                and rect[1] <= q[1] < rect[3]
                and q not in seeds
            ):
                seeds[q] = seeds[x, y]
                queue.append(q)
    tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
    tex.putdata(
        [seeds[x, y] for y in range(rect[1], rect[3]) for x in range(rect[0], rect[2])]
    )
    return tex


def materials(images, src, m):
    if P + "field_upper_top" in images:
        return
    labels, shades, heights = raster(m)
    for kind in ("lower_body", "lower_top", "upper_body", "upper_top"):
        seeds = {}
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            x, y = idx % 128, idx // 128
            c = src.getpixel((x, y))
            if c[3] < 220:
                continue
            seeds[x, y] = tuple(
                min(255, round(v / (shades[idx] if COMPENSATE else 1))) for v in c[:3]
            ) + (255,)
        assert seeds, ("No own physical source finish pixels", kind)
        original = list(seeds)
        bounds = [project(p) for ps, k, uv in m.faces if k == kind for p in ps]
        rect = (
            math.floor(min(p[0] for p in bounds)) - 2,
            math.floor(min(p[1] for p in bounds)) - 2,
            math.ceil(max(p[0] for p in bounds)) + 3,
            math.ceil(max(p[1] for p in bounds)) + 3,
        )
        tex = fill(seeds, rect)
        tex.info.update(
            rect=rect, source_seeds=original, source_seed_count=len(original), kind=kind
        )
        images[P + "field_" + kind] = tex
    # The unobserved reverse keeps label-free material from its own actual carton.
    for target, kind, test in (
        ("upper_plain", "upper_top", lambda c, h: True),
        (
            "lower_cream",
            "lower_body",
            lambda c, h: h > 0.18 and c[0] > 120 and c[1] > 105 and c[0] > c[2] * 1.15,
        ),
        (
            "lower_blue",
            "lower_body",
            lambda c, h: h < 0.145
            and c[2] > c[0] * 1.12
            and c[1] > c[0] * 1.05
            and max(c[:3]) < 140,
        ),
        ("lower_lid", "lower_top", lambda c, h: True),
    ):
        seeds = []
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            xy = idx % 128, idx // 128
            c = src.getpixel(xy)
            if c[3] >= 220 and test(c, heights[idx]):
                seeds.append(
                    (
                        xy,
                        tuple(
                            min(255, round(v / (shades[idx] if COMPENSATE else 1)))
                            for v in c[:3]
                        )
                        + (255,),
                    )
                )
        assert seeds, ("No clean own-carton finish", target)
        boxes = {
            "upper_plain": (52, 182, 73, 189),
            "lower_blue": (63, 221, 85, 231),
            "lower_cream": (48, 208, 74, 222),
            "lower_lid": (43, 203, 91, 216),
        }
        rect = boxes[target]
        chosen = {
            xy: c
            for xy, c in seeds
            if rect[0] <= xy[0] < rect[2] and rect[1] <= xy[1] < rect[3]
        }
        assert chosen, ("No clean patch inside physical surface", target)
        original = list(chosen)
        tex = fill(chosen, rect)
        tex.info.update(
            source_seeds=original,
            source_seed_count=len(original),
            kind=kind,
            inferred_hidden_clean=True,
        )
        images[P + target] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert hashlib.sha256(image.tobytes()).hexdigest() == HASH, "Original source drift"
    assert tuple(values) == (837, 750, 55, 57, 37, 179, 128, 256), "Original trim drift"
    src = Image.new("RGBA", (128, 256))
    src.paste(image, (values[4], values[5]))
    m = geometry()
    materials(images, src, m)
    out = Mesh()
    for ps, kind, uv in m.faces:
        if dot(normal(ps), CAM) > 1e-8:
            key = P + "field_" + kind
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1),
                    (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1),
                )
                for p in ps
            ]
        else:
            target = (
                "upper_plain"
                if kind.startswith("upper")
                else (
                    "lower_lid"
                    if kind.endswith("top")
                    else (
                        "lower_blue"
                        if max(p[2] for p in ps) <= 0.140001
                        else "lower_cream"
                    )
                )
            )
            key = P + target
            center, u, v, z0, height = (
                (
                    (-0.012421875, 0.003203125),
                    (0.21875, -0.125),
                    (0.1015625, 0.1484375),
                    0.277,
                    0.153,
                )
                if kind.startswith("upper")
                else (
                    (-0.0234375, -0.0390625),
                    (0.059175, -0.217125),
                    (0.168875, 0.046025),
                    0,
                    0.28,
                )
            )
            det = u[0] * v[1] - u[1] * v[0]
            local = []
            for x, y, z in ps:
                dx, dy = x - center[0], y - center[1]
                local.append(
                    ((dx * v[1] - dy * v[0]) / det, (u[0] * dy - u[1] * dx) / det, z)
                )
            axis = (
                0
                if max(p[0] for p in local) - min(p[0] for p in local)
                >= max(p[1] for p in local) - min(p[1] for p in local)
                else 1
            )

            def unit(value):
                assert -1e-9 <= value <= 1 + 1e-9
                return max(0, min(1, value))

            if abs(normal(ps)[2]) > 0.9:
                uv = [(unit((s + 1) / 2), unit((t + 1) / 2)) for s, t, z in local]
            elif target == "lower_blue":
                uv = [(unit((p[axis] + 1) / 2), unit(1 - p[2] / 0.14)) for p in local]
            elif target == "lower_cream":
                uv = [
                    (unit((p[axis] + 1) / 2), unit(1 - (p[2] - 0.14) / 0.14))
                    for p in local
                ]
            else:
                uv = [
                    (unit((p[axis] + 1) / 2), unit(1 - (p[2] - z0) / height))
                    for p in local
                ]
        out.face(ps, key, uv)
    out.primitive_ranges = m.primitive_ranges
    return (
        out,
        "Two independently rotated worn closed cartons, blue printed lower wrap, crushed pale closure folds, scored upper lid seam and original dark shipping mark",
    )
