"""Source-shaped bar end cap, tapered support and attached raised silver foot plate."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_bar_15"}
PREFIX = "bar_middle_counter_en_"
K = 78.383666
TOP = 87 / K
UNDER = 81 / K
STEP = 0.235


def hull(points):
    points = sorted(set(points))

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    lower = []
    upper = []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in points[::-1]:
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def unproject(px, py, z):
    difference = (px - 64) / 64
    total = (py - 224 + K * z) / 32
    return (total + difference) / 2, (total - difference) / 2


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None

    def raw(x, y, z):
        px = 64 + 64 * (x - y)
        py = 224 + 32 * (x + y) - K * z
        ix, iy = int(px - values[4]), int(py - values[5])
        if 0 <= ix < image.width and 0 <= iy < image.height:
            return image.getpixel((ix, iy))
        return (0, 0, 0, 0)

    def color(key, rgb):
        key = PREFIX + key
        if key not in images:
            images[key] = Image.new("RGBA", (4, 4), (*rgb, 255))
        return key

    tan_points = []
    metal_points = []
    for iy in range(image.height):
        for ix in range(image.width):
            r, g, b, a = image.getpixel((ix, iy))
            px, py = ix + values[4], iy + values[5]
            if (
                a >= 225
                and r > 140
                and g > 100
                and b > 65
                and r > g * 1.05
                and g > b * 1.1
            ):
                tan_points.append((px, py))
            if (
                a >= 225
                and 12 <= px <= 43
                and 190 <= py <= 215
                and min(r, g, b) > 75
                and abs(r - g) < 25
                and abs(g - b) < 35
            ):
                metal_points.append((px, py))

    def footprint(points, z, padding):
        outline = hull(points)
        if len(outline) < 4:
            raise ValueError("Missing source footprint")
        cx = sum(x for x, y in outline) / len(outline)
        cy = sum(y for x, y in outline) / len(outline)
        out = []
        for x, y in outline:
            distance = math.hypot(x - cx, y - cy)
            scale = (distance + padding) / distance
            out.append(unproject(cx + (x - cx) * scale, cy + (y - cy) * scale, z))
        return out

    top_loop = footprint(tan_points, TOP, 0.55)
    step_loop = footprint(metal_points, STEP, 0.45)

    def inside(x, y, loop):
        return all(
            (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) >= -1e-9
            for a, b in zip(loop, loop[1:] + loop[:1])
        )

    def recover(label, size, point, accept=lambda c, p: True):
        key = PREFIX + label
        if key in images:
            return key
        w, h = size
        seeds = {}
        for iy in range(h):
            for ix in range(w):
                p = point(ix / (w - 1), iy / (h - 1))
                c = raw(*p)
                if c[3] >= 225 and accept(c, p):
                    seeds[ix, iy] = c[:3]
        if not seeds:
            raise ValueError("No physical-surface finish seeds " + label)
        queue = deque(seeds)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in seeds:
                    seeds[q] = seeds[x, y]
                    queue.append(q)
        out = Image.new("RGBA", size)
        for p, c in seeds.items():
            out.putpixel(p, (*c, 255))
        images[key] = out
        return key

    tx0, tx1 = min(x for x, y in top_loop), max(x for x, y in top_loop)
    ty0, ty1 = min(y for x, y in top_loop), max(y for x, y in top_loop)
    topkey = recover(
        "original_tan",
        (64, 64),
        lambda u, v: (tx0 + (tx1 - tx0) * u, ty0 + (ty1 - ty0) * v, TOP),
        lambda c, p: inside(p[0], p[1], top_loop)
        and c[0] > 130
        and c[1] > 90
        and c[0] > c[1] * 1.03,
    )
    silver = color("silver", (157, 158, 145))
    purple = color("hidden_purple", (46, 16, 55))
    bronze = color("warm_step_joint", (123, 84, 47))
    m = Mesh()
    parts = []

    def plate(loop, z0, z1, key, toplabel):
        start = len(m.faces)
        x0, x1 = min(x for x, y in loop), max(x for x, y in loop)
        y0, y1 = min(y for x, y in loop), max(y for x, y in loop)
        m.face([(x, y, z0) for x, y in loop[::-1]], key, [(0.5, 0.5)] * len(loop))
        m.face(
            [(x, y, z1) for x, y in loop],
            toplabel,
            [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in loop],
        )
        for j, ((x, y), (a, b)) in enumerate(zip(loop, loop[1:] + loop[:1])):
            ps = [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)]
            edgekey = key
            # A photographed front edge is recovered only from its own projected face.
            if (b - y) - (a - x) > 0:
                edgekey = recover(
                    "edge_" + str(start) + "_" + str(j),
                    (16, 8),
                    lambda u, v, x=x, y=y, a=a, b=b, z0=z0, z1=z1: (
                        x + (a - x) * u,
                        y + (b - y) * u,
                        z1 - (z1 - z0) * v,
                    ),
                )
            m.face(ps, edgekey, [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append(
            ("countertop" if z1 == TOP else "raised_footplate", start, len(m.faces))
        )

    plate(top_loop, UNDER, TOP, silver, topkey)
    # The actual end piece is one tapered cheek, with the missing cropped foot completed finitely.
    topfront = [unproject(11, 141, TOP), unproject(38, 156, TOP)]
    top = [
        (topfront[0][0], topfront[0][1] - 0.07, UNDER + 0.004),
        (topfront[1][0], topfront[1][1] - 0.07, UNDER + 0.004),
        (topfront[1][0], topfront[1][1], UNDER + 0.004),
        (topfront[0][0], topfront[0][1], UNDER + 0.004),
    ]
    bottom_left = -0.45 - (topfront[1][0] - topfront[0][0])
    bottom = [
        (bottom_left, 0.44, 0),
        (-0.45, 0.44, 0),
        (-0.45, 0.48, 0),
        (bottom_left, 0.48, 0),
    ]
    start = len(m.faces)
    m.face(bottom[::-1], purple, [(0.5, 0.5)] * 4)
    m.face(top, purple, [(0.5, 0.5)] * 4)

    def body_ok(c, p):
        px = 64 + 64 * (p[0] - p[1])
        py = 224 + 32 * (p[0] + p[1]) - K * p[2]
        return (
            max(c[:3]) < 145
            and not (12 < px < 44 and 189 < py < 216)
            and not (max(c[:3]) - min(c[:3]) < 30 and max(c[:3]) > 80)
        )

    for j in range(4):
        nj = (j + 1) % 4
        ps = [bottom[j], bottom[nj], top[nj], top[j]]
        key = purple
        a, b, c = ps[:3]
        aa = [b[k] - a[k] for k in range(3)]
        bb = [c[k] - a[k] for k in range(3)]
        normal = [
            aa[1] * bb[2] - aa[2] * bb[1],
            aa[2] * bb[0] - aa[0] * bb[2],
            aa[0] * bb[1] - aa[1] * bb[0],
        ]
        if normal[0] + normal[1] + normal[2] * 0.816 > 0:

            def point(u, v, ps=ps):
                return tuple(
                    (ps[0][k] * (1 - u) + ps[1][k] * u) * (1 - v)
                    + (ps[3][k] * (1 - u) + ps[2][k] * u) * v
                    for k in range(3)
                )

            key = recover(
                "original_cheek_" + str(j),
                (32, 96),
                lambda u, v: point(u, 1 - v),
                body_ok,
            )
        # Triangles preserve the source's slight skew while keeping consistent outward faces.
        m.face(ps[:3], key, [(0, 1), (1, 1), (1, 0)])
        m.face([ps[0], ps[2], ps[3]], key, [(0, 1), (1, 0), (0, 0)])
    parts.append(("tapered_cheek", start, len(m.faces)))
    sx0, sx1 = min(x for x, y in step_loop), max(x for x, y in step_loop)
    sy0, sy1 = min(y for x, y in step_loop), max(y for x, y in step_loop)
    stepkey = recover(
        "original_footplate",
        (48, 32),
        lambda u, v: (sx0 + (sx1 - sx0) * u, sy0 + (sy1 - sy0) * v, STEP),
        lambda c, p: inside(p[0], p[1], step_loop)
        and min(c[:3]) > 65
        and max(c[:3]) - min(c[:3]) < 65,
    )
    plate(step_loop, 0.20, STEP, silver, stepkey)
    # The original warm-colored joint physically bridges the raised plate to the cheek.
    start = len(m.faces)
    m.box(-0.40, -0.32, 0.40, 0.47, 0.20, STEP, bronze)
    for i in range(start, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    parts.append(("footplate_joint", start, len(m.faces)))
    m.authored_parts = parts
    m.top_outline = top_loop
    m.step_outline = step_loop
    return (
        m,
        "Empty rounded bar end cap with original tan/grey finishes, tapered purple cheek and attached raised silver foot plate; no invented stool or contents",
    )
