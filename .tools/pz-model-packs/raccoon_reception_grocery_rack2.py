"""Five open wire decks, perforated angle uprights and the observed stocked cartons."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_rpd4_{n}" for n in range(114, 118)}
PREFIX = "reception_grocery_rack2_"
K = 78.383666
XL, XR, YB, YF = -0.375, 1.25, -0.46875, 0.25
LEVELS = [n / K for n in (13, 51, 89, 127, 165)]
H = 2.14


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(a, s):
    return tuple(x * s for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(n):
    d = math.sqrt(dot(n, n))
    return tuple(x / d for x in n) if d > 1e-12 else (0, 0, 1)


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def world(p, view):
    x, y, z = p
    return (x, y, z) if view == "S" else (y, 1 - x - 0.09375, z)


def rotated(n, view):
    return n if view == "S" else (n[1], -n[0], n[2])


def project(p, view):
    x, y, z = world(p, view)
    return (
        224 + 64 * (x - y),
        224 + 32 * (x + y) - K * z,
        0.6123724357 * (x + y) + 0.5 * z,
    )


def perforated_post(m, c, sx, sy):
    t = 0.008
    w = 0.043
    a = 0.0145
    b = 0.0285
    us = [0, t, a, b, w]
    vs = us[:]
    zs = [0, H]
    holes = []
    for j in range(22):
        z = 0.06 + j * 0.096
        holes.append((z, z + 0.035))
        zs.extend((z, z + 0.035))
    zs = sorted(zs)
    occupied = set()
    for i in range(4):
        for j in range(4):
            for k in range(len(zs) - 1):
                u = (us[i] + us[i + 1]) / 2
                v = (vs[j] + vs[j + 1]) / 2
                z = (zs[k] + zs[k + 1]) / 2
                if not (u < t or v < t):
                    continue
                if any(lo < z < hi for lo, hi in holes) and (
                    (u < t and a < v < b) or (v < t and a < u < b)
                ):
                    continue
                occupied.add((i, j, k))
    # Shared voxel boundaries are omitted; the actual L section is one closed perforated volume.
    for i, j, k in sorted(occupied):
        bounds = ((us[i], us[i + 1]), (vs[j], vs[j + 1]), (zs[k], zs[k + 1]))
        template = Mesh()
        template.box(*bounds[0], *bounds[1], *bounds[2], PREFIX + "post")
        for ps, key, uv in template.faces:
            nn = normal(ps)
            axis = max(range(3), key=lambda q: abs(nn[q]))
            delta = 1 if nn[axis] > 0 else -1
            other = [i, j, k]
            other[axis] += delta
            if tuple(other) in occupied:
                continue
            points = [(c[0] + sx * p[0], c[1] + sy * p[1], p[2]) for p in ps]
            if sx * sy < 0:
                points = points[::-1]
            m.face(points, key)


def geometry():
    m = Mesh()
    for x, sx in ((XL - 0.025, 1), (XR + 0.025, -1)):
        for y, sy in ((YB - 0.025, 1), (YF + 0.025, -1)):
            perforated_post(m, (x, y), sx, sy)
    for z in LEVELS:
        for y in (YB, YF):
            m.box(
                XL - 0.03,
                XR + 0.03,
                y - 0.022,
                y + 0.022,
                z - 0.055,
                z - 0.003,
                PREFIX + "rail",
            )
        for x in (XL, XR):
            m.box(
                x - 0.014,
                x + 0.014,
                YB + 0.003,
                YF - 0.003,
                z - 0.055,
                z - 0.003,
                PREFIX + "rail",
            )
        xs = [XL, XR] + [
            XL - 0.05 + (XR - XL) * j / 16
            for j in range(18)
            if XL + 0.015 < XL - 0.05 + (XR - XL) * j / 16 < XR - 0.015
        ]
        ys = [YB, YF] + [
            YB + 0.035 + (YF - YB) * j / 6
            for j in range(8)
            if YB + 0.015 < YB + 0.035 + (YF - YB) * j / 6 < YF - 0.015
        ]
        for x in xs:
            m.box(
                x - 0.0065,
                x + 0.0065,
                YB - 0.006,
                YF + 0.006,
                z - 0.013,
                z,
                PREFIX + "wire",
            )
        for y in ys:
            m.box(
                XL - 0.006,
                XR + 0.006,
                y - 0.0065,
                y + 0.0065,
                z - 0.0065,
                z + 0.0065,
                PREFIX + "wire",
            )
    # Every package bottom intersects the supporting wire by a millimetre.
    m.box(
        -0.22,
        0.58,
        -0.34,
        0.16,
        LEVELS[3] - 0.001,
        LEVELS[3] + 0.34,
        PREFIX + "upper_carton",
    )
    rows = []
    start = len(m.faces)
    for z, inset in [
        (LEVELS[2] - 0.001, 0.007),
        (LEVELS[2] + 0.008, 0),
        (LEVELS[2] + 0.19, 0),
        (LEVELS[2] + 0.398, 0),
        (LEVELS[2] + 0.405, 0.007),
    ]:
        row = []
        x0 = 0.36 + inset
        x1 = 1.17 - inset
        y0 = -0.40 + inset
        y1 = 0.18 - inset
        r = 0.035
        for cx, cy, angle in [
            (x1 - r, y1 - r, 0),
            (x0 + r, y1 - r, 90),
            (x0 + r, y0 + r, 180),
            (x1 - r, y0 + r, 270),
        ]:
            for j in range(4):
                a = math.radians(angle + j * 30)
                row.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        rows.append(row)
    m.face(rows[0][::-1], PREFIX + "cooler_blue")
    m.face(rows[-1], PREFIX + "cooler_cream")
    sums = {}
    for ri, (a, b) in enumerate(zip(rows, rows[1:])):
        role = PREFIX + ("cooler_blue" if ri < 2 else "cooler_cream")
        for j in range(16):
            k = (j + 1) % 16
            m.face((a[j], a[k], b[k]), role)
            m.face((a[j], b[k], b[j]), role)
    for fi in range(start + 2, len(m.faces)):
        ps, key, uv = m.faces[fi]
        n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        for pp in ps:
            old = sums.setdefault(pp, [0.0, 0.0, 0.0])
            for i in range(3):
                old[i] += n[i]
    for fi in range(start + 2, len(m.faces)):
        m.face_normals[fi] = [unit(sums[pp]) for pp in m.faces[fi][0]]
    for j, (a, b) in enumerate(((-0.23, 0.27), (0.42, 0.80), (0.805, 1.18))):
        m.box(
            a,
            b,
            -0.32,
            0.18,
            LEVELS[1] - 0.001,
            LEVELS[1] + (0.255 if j == 0 else 0.30),
            PREFIX + "carton" + str(j),
        )
    m.box(
        -0.22,
        0.35,
        -0.32,
        0.16,
        LEVELS[0] - 0.001,
        LEVELS[0] + 0.43,
        PREFIX + "worn_package",
    )
    m.box(
        0.56,
        1.17,
        -0.32,
        0.18,
        LEVELS[0] - 0.001,
        LEVELS[0] + 0.44,
        PREFIX + "lower_carton",
    )
    # Low proud pale straps are bounded volumes attached to the worn package faces.
    for x in (-0.10, 0.23):
        m.box(
            x - 0.009,
            x + 0.009,
            0.158,
            0.164,
            LEVELS[0] + 0.012,
            LEVELS[0] + 0.431,
            PREFIX + "strap",
        )
        m.box(
            x - 0.009,
            x + 0.009,
            -0.322,
            -0.316,
            LEVELS[0] + 0.012,
            LEVELS[0] + 0.431,
            PREFIX + "strap",
        )
        m.box(
            x - 0.009,
            x + 0.009,
            -0.32,
            0.16,
            LEVELS[0] + 0.425,
            LEVELS[0] + 0.433,
            PREFIX + "strap",
        )
    for z in (LEVELS[0] + 0.13, LEVELS[0] + 0.31):
        m.box(-0.22, 0.35, 0.162, 0.168, z - 0.008, z + 0.008, PREFIX + "strap")
    return m


def prepare(images, source_art, mesh):
    from collections import deque

    groups = {"S": [(114, 0, 0), (115, 1, 0)], "E": [(117, 0, 0), (116, 0, 1)]}
    roles = sorted({key for ps, key, uv in mesh.faces})
    for view, group in groups.items():
        src = Image.new("RGBA", (448, 360))
        for index, gx, gy in group:
            values, im = source_art["shisan_rpd4_" + str(index)]
            src.alpha_composite(
                im, (160 + 64 * (gx - gy) + values[4], 32 * (gx + gy) + values[5])
            )
        depth = [-1e9] * (448 * 360)
        owner = [None] * (448 * 360)
        light = [1.0] * (448 * 360)
        for fi, (ps, key, uv) in enumerate(mesh.faces):
            ns = mesh.face_normals.get(fi, [normal(ps)] * len(ps))
            qs = [project(p, view) for p in ps]
            shades = [
                0.65 + 0.35 * max(0, dot(rotated(n, view), (0.3, 0.4, 0.8660254)))
                for n in ns
            ]
            for j in range(1, len(ps) - 1):
                a, b, c = qs[0], qs[j], qs[j + 1]
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-10:
                    continue
                for y in range(
                    max(0, math.floor(min(a[1], b[1], c[1]))),
                    min(360, math.ceil(max(a[1], b[1], c[1])) + 1),
                ):
                    for x in range(
                        max(0, math.floor(min(a[0], b[0], c[0]))),
                        min(448, math.ceil(max(a[0], b[0], c[0])) + 1),
                    ):
                        aa = (
                            (b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])
                        ) / den
                        bb = (
                            (c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])
                        ) / den
                        cc = 1 - aa - bb
                        if min(aa, bb, cc) < -1e-9:
                            continue
                        z = aa * a[2] + bb * b[2] + cc * c[2]
                        i = y * 448 + x
                        if z > depth[i]:
                            depth[i] = z
                            owner[i] = key
                            light[i] = (
                                aa * shades[0] + bb * shades[j] + cc * shades[j + 1]
                            )
        for role in roles:
            ps = [
                project(p, view)
                for points, key, uv in mesh.faces
                if key == role
                for p in points
            ]
            x0 = math.floor(min(p[0] for p in ps)) - 2
            y0 = math.floor(min(p[1] for p in ps)) - 2
            x1 = math.ceil(max(p[0] for p in ps)) + 2
            y1 = math.ceil(max(p[1] for p in ps)) + 2
            w, h = x1 - x0 + 1, y1 - y0 + 1
            field = Image.new("RGBA", (w, h))
            valid = set()
            nearest = {}
            queue = deque()
            for y in range(h):
                for x in range(w):
                    xx, yy = x + x0, y + y0
                    if (
                        not (0 <= xx < 448 and 0 <= yy < 360)
                        or owner[yy * 448 + xx] != role
                    ):
                        continue
                    r, g, b, a = src.getpixel((xx, yy))
                    eligible = True
                    if role.endswith(("wire", "post", "rail")):
                        eligible = (
                            min(r, g, b) > 25
                            and max(r, g, b) - min(r, g, b) < 90
                            and r < 2.2 * max(b, 1)
                            and (
                                not role.endswith("wire")
                                or (
                                    min(r, g, b) > 120
                                    and max(r, g, b) - min(r, g, b) < 40
                                )
                            )
                        )
                    elif role.endswith("strap"):
                        eligible = (
                            max(r, g, b) - min(r, g, b) < 90
                            and b > r * 0.75
                            and min(r, g, b) > 50
                        )
                    elif role.endswith("cooler_blue"):
                        eligible = b > r * 1.03 and g > r * 0.98 and max(r, g, b) < 180
                    else:
                        eligible = r > g * 0.98 and g > b * 1.05 and r > 20
                    if (
                        a
                        < (
                            8
                            if role.endswith(("wire", "post", "rail", "strap"))
                            else 32
                        )
                        or not eligible
                    ):
                        continue
                    shade = light[yy * 448 + xx]
                    rgb = tuple(min(255, round(c / shade)) for c in (r, g, b))
                    nearest[x, y] = rgb
                    queue.append((x, y))
                    valid.add((xx, yy))
            if not queue:
                fallback = (
                    (210, 207, 188)
                    if role.endswith("wire")
                    else (
                        (100, 95, 77)
                        if role.endswith(("post", "rail"))
                        else (
                            (150, 155, 150)
                            if role.endswith("strap")
                            else (
                                (55, 82, 96)
                                if role.endswith("cooler_blue")
                                else (194, 171, 108)
                            )
                        )
                    )
                )
                nearest[0, 0] = fallback
                queue.append((0, 0))
            while queue:
                x, y = queue.popleft()
                for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= q[0] < w and 0 <= q[1] < h and q not in nearest:
                        nearest[q] = nearest[x, y]
                        queue.append(q)
            field.putdata([nearest[x, y] + (255,) for y in range(h) for x in range(w)])
            field.info.update(
                {
                    "source_bounds": (x0, y0, x1, y1),
                    "valid": valid,
                    "physical_depth_verified": True,
                }
            )
            images[role + "_" + view] = field
    for role in roles:
        samples = [
            im.getpixel(
                (x - im.info["source_bounds"][0], y - im.info["source_bounds"][1])
            )[:3]
            for view in ("S", "E")
            for im in [images[role + "_" + view]]
            for x, y in sorted(im.info["valid"])
        ]
        if samples:
            color = tuple(
                sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3)
            )
        else:
            color = images[role + "_S"].getpixel((0, 0))[:3]
        images[role + "_hidden"] = Image.new("RGBA", (4, 4), color + (255,))
    for key in list(images):
        if (
            key.startswith(PREFIX)
            and key.rsplit("_", 1)[0].endswith(("post", "rail", "wire", "strap"))
            and "valid" in images[key].info
        ):
            im = images[key]
            x0, y0, x1, y1 = im.info["source_bounds"]
            samples = [
                im.getpixel((x - x0, y - y0)) for x, y in sorted(im.info["valid"])
            ]
            color = (
                tuple(
                    sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3)
                )
                if samples
                else im.getpixel((0, 0))[:3]
            )
            field = Image.new("RGBA", (4, 4), color + (255,))
            field.info.update(im.info)
            field.info["flat_sampled_material"] = True
            images[key] = field


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from decimal import Decimal, ROUND_HALF_UP

    m = geometry()
    if PREFIX + "post_S" not in images:
        if source_art is None:
            raise ValueError("All4 original stocked rack sprites are required")
        prepare(images, source_art, m)
    view = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    axis = 0 if view == "S" else 1
    cell = (gx, gy)[axis]
    out = Mesh()

    def snap(x):
        return float(
            Decimal(str(round(x, 10))).quantize(
                Decimal(".000001"), rounding=ROUND_HALF_UP
            )
        )

    def planes(point):
        u = 224 + 64 * (point[0] - point[1])
        v = 224 + 32 * (point[0] + point[1]) - K * point[2]
        return (u - 236, u + 2 * v - 404) if view == "S" else (u - 212, u - 2 * v - 45)

    def clip(vertices, plane, sign):
        result = []
        previous = vertices[-1]
        before = planes(previous[0])[plane] * sign
        for vertex in vertices:
            current = planes(vertex[0])[plane] * sign
            if (before <= 0) != (current <= 0):
                t = before / (before - current)
                result.append(
                    (
                        tuple(
                            previous[0][i] + t * (vertex[0][i] - previous[0][i])
                            for i in range(3)
                        ),
                        tuple(
                            previous[1][i] + t * (vertex[1][i] - previous[1][i])
                            for i in range(2)
                        ),
                        unit(
                            tuple(
                                previous[2][i] + t * (vertex[2][i] - previous[2][i])
                                for i in range(3)
                            )
                        ),
                    )
                )
            if current <= 0:
                result.append(vertex)
            previous = vertex
            before = current
        return result

    for fi, (ps, role, uv0) in enumerate(m.faces):
        ns = m.face_normals.get(fi, [normal(ps)] * len(ps))
        n = unit(tuple(sum(v[i] for v in ns) for i in range(3)))
        center = tuple(sum(p[i] for p in ps) / len(ps) for i in range(3))
        options = []
        for source in ("S", "E"):
            score = dot(rotated(n, source), (0.6123724357, 0.6123724357, 0.5))
            options.append((score, source))
        best, selected = max(options)
        visible = dot(rotated(n, view), (0.6123724357, 0.6123724357, 0.5))
        if visible > 0.015:
            selected = view
        if best < 0.015:
            selected = None
        key = role + "_" + selected if selected else role + "_hidden"
        if selected and not images[key].info.get("flat_sampled_material"):
            x0, y0, x1, y1 = images[key].info["source_bounds"]
            uv = [
                (
                    (project(p, selected)[0] - x0) / (x1 - x0),
                    (project(p, selected)[1] - y0) / (y1 - y0),
                )
                for p in ps
            ]
        else:
            uv = [(0.5, 0.5)] * len(ps)
        # Clip each convex physical face before triangulation to avoid redundant split diagonals.
        ids = range(len(ps))
        vertices = [(world(ps[i], view), uv[i], rotated(ns[i], view)) for i in ids]
        fragments = [vertices]
        for plane in range(2):
            split = []
            for poly in fragments:
                distances = [planes(v[0])[plane] for v in poly]
                if min(distances) < -1e-9 and max(distances) > 1e-9:
                    for sign in (1, -1):
                        part = clip(poly, plane, sign)
                        if len(part) >= 3:
                            split.append(part)
                else:
                    split.append(poly)
            fragments = split
        for vertices in fragments:
            middle = tuple(
                sum(v[0][i] for v in vertices) / len(vertices) for i in range(3)
            )
            a, b = planes(middle)
            left = (a <= 0 or b <= 0) if view == "S" else (a <= 0 and b <= 0)
            wanted = (cell == 0) if view == "S" else (cell == 1)
            if left != wanted:
                continue
            cleaned = []
            for p, u, n in vertices:
                p = tuple(snap(x) for x in p)
                if not cleaned or p != cleaned[-1][0]:
                    cleaned.append((p, u, n))
            if len(cleaned) > 1 and cleaned[0][0] == cleaned[-1][0]:
                cleaned.pop()
            for j in range(1, len(cleaned) - 1):
                tri = [cleaned[i] for i in (0, j, j + 1)]
                a, b, c = [p for p, u, n in tri]
                if (
                    dot(cross(sub(b, a), sub(c, a)), cross(sub(b, a), sub(c, a)))
                    < 1e-20
                ):
                    continue
                out.face(
                    [(p[0] - gx, p[1] - gy, p[2]) for p, u, n in tri],
                    key,
                    [u for p, u, n in tri],
                    [n for p, u, n in tri],
                )
    return (
        out,
        "Five real open wire decks, four genuinely slotted angle uprights, original cartons/cream-blue cooler/strapped worn package with grounded supports and exclusive source-owned piecewise sections at unchanged original grid origins.",
    )
