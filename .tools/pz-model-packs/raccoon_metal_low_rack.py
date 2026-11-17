"""Two-cell three-level metal rack with real slatted crate and food container."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_bar_{i}" for i in (56, 57, 58, 59)}
ORDER = ["shisan_bar_56", "shisan_bar_57", "shisan_bar_59", "shisan_bar_58"]
PREFIX = "metal_low_rack_"
K = 78.383666
LEVELS = [6 / K, 58 / K, 109 / K]
X0, X1 = -0.355, 1.32375
Y0, Y1 = -0.48, 0.355
CRATE = (0.4921875, 1.0859375, -0.4765625, 0.3515625)
BIN = (0.25, 1.16, -0.36, 0.26)
BIN_BOTTOM = LEVELS[0]
BIN_TOP = LEVELS[1] - 0.085


def sub(a, b):
    return tuple(a[j] - b[j] for j in range(3))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    length = math.sqrt(sum(q * q for q in a))
    return tuple(q / length for q in a)


def tri(m, ps, key, uv=None, normals=None):
    if sum(q * q for q in cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))) < 1e-17:
        return
    m.face(ps, key, uv or [(0, 1), (1, 1), (1, 0)], normals)


def box(m, x0, x1, y0, y1, z0, z1, key):
    b = Mesh()
    b.box(x0, x1, y0, y1, z0, z1, key)
    for ps, k, uv in b.faces:
        tri(m, ps[:3], k, uv[:3])
        tri(m, [ps[0], ps[2], ps[3]], k, [uv[0], uv[2], uv[3]])


def cap(m, row, key, reverse=False):
    center = tuple(sum(p[j] for p in row) / len(row) for j in range(3))
    for i, p in enumerate(row):
        ps = [center, p, row[(i + 1) % len(row)]]
        tri(m, ps[::-1] if reverse else ps, key)


def loft(m, rows, key, bottom=None, top=None):
    cap(m, rows[0], bottom or key, True)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            tri(m, [a[i], a[j], b[j]], key)
            tri(m, [a[i], b[j], b[i]], key)
    cap(m, rows[-1], top or key)


def rr(cx, cy, rx, ry, r, z, n=3):
    out = []
    for x, y, start in [
        (rx - r, ry - r, 0),
        (-rx + r, ry - r, 90),
        (-rx + r, -ry + r, 180),
        (rx - r, -ry + r, 270),
    ]:
        for j in range(n):
            a = math.radians(start + j * 90 / (n - 1))
            out.append((cx + x + r * math.cos(a), cy + y + r * math.sin(a), z))
    return out


def transform(p, view):
    x, y, z = p
    return (x, y, z) if view == 0 else (y, 1 - x, z)


def project(p, view):
    x, y, z = transform(p, view)
    return (64 * (x - y) + 64 + (64 if view else 0), 224 + 32 * (x + y) - K * z)


def source_whole(art, view):
    out = Image.new("RGBA", (256, 320))
    names = ORDER[:2] if view == 0 else ORDER[2:]
    for name in names:
        v, im = art[name]
        gx, gy = (
            (0, 0)
            if name in ("shisan_bar_56", "shisan_bar_59")
            else ((1, 0) if view == 0 else (0, 1))
        )
        out.alpha_composite(
            im, (v[4] + 64 * (gx - gy) + (64 if view else 0), v[5] + 32 * (gx + gy))
        )
    return out


def materials(images):
    if PREFIX + "steel" in images:
        return
    for key, rgb in [
        ("steel", (132, 129, 105)),
        ("cap", (119, 117, 96)),
        ("shelf", (165, 172, 176)),
        ("under", (90, 93, 89)),
        ("crate", (48, 54, 53)),
        ("cardboard", (107, 77, 41)),
        ("card_edge", (151, 112, 56)),
        ("bin", (211, 214, 210)),
        ("bolt", (31, 31, 26)),
    ]:
        images[PREFIX + key] = Image.new("RGBA", (8, 8), rgb + (255,))


def bolt(m, cx, cy, z, axis, sign):
    # Tiny finite heads seat inside the actual collar face.
    direction = (sign if axis == 0 else 0, sign if axis == 1 else 0, 0)
    center = (cx, cy, z)
    rows = []
    for d in (0.032, 0.037):
        row = []
        for i in range(6):
            a = math.tau * i / 6
            u = 0.008 * math.cos(a)
            v = 0.008 * math.sin(a)
            row.append(
                (
                    cx + direction[0] * d + (u if axis == 1 else 0),
                    cy + direction[1] * d + (u if axis == 0 else 0),
                    z + v,
                )
            )
        if axis == 0 and sign < 0 or axis == 1 and sign > 0:
            row.reverse()
        rows.append(row)
    loft(m, rows, PREFIX + "bolt")


def ring(m, x0, x1, y0, y1, z0, z1, wall, key):
    def row(x0, x1, y0, y1, z):
        return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]

    bo = row(x0, x1, y0, y1, z0)
    to = row(x0, x1, y0, y1, z1)
    bi = row(x0 + wall, x1 - wall, y0 + wall, y1 - wall, z0)
    ti = row(x0 + wall, x1 - wall, y0 + wall, y1 - wall, z1)
    for i in range(4):
        j = (i + 1) % 4
        for ps in (
            [to[i], to[j], ti[j], ti[i]],
            [bo[j], bo[i], bi[i], bi[j]],
            [bo[i], bo[j], to[j], to[i]],
            [bi[j], bi[i], ti[i], ti[j]],
        ):
            tri(m, ps[:3], key)
            tri(m, [ps[0], ps[2], ps[3]], key)


def liner(m, x0, x1, y0, y1, z0, z1):
    outer = lambda z: rr(
        (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0.006, z
    )
    inner = lambda z: rr(
        (x0 + x1) / 2,
        (y0 + y1) / 2,
        (x1 - x0) / 2 - 0.008,
        (y1 - y0) / 2 - 0.008,
        0.004,
        z,
    )
    loft(m, [outer(z0), outer(z1), inner(z1), inner(z0 + 0.010)], PREFIX + "cardboard")
    # The observed tan corner flap slopes into the open liner.
    a = [
        (x0 + 0.015, y1 - 0.004, z1 - 0.005),
        (x0 + 0.24, y1 - 0.004, z1 - 0.005),
        (x0 + 0.24, y1 - 0.18, z1 - 0.10),
        (x0 + 0.015, y1 - 0.18, z1 - 0.10),
    ]
    a.reverse()
    b = [(x, y, z - 0.006) for x, y, z in a]
    cap(m, a, PREFIX + "card_edge")
    cap(m, b, PREFIX + "cardboard", True)
    for i in range(4):
        j = (i + 1) % 4
        tri(m, [a[j], a[i], b[i]], PREFIX + "card_edge")
        tri(m, [a[j], b[i], b[j]], PREFIX + "card_edge")


def whole():
    m = Mesh()
    steel = PREFIX + "steel"
    cx = (X0 + X1) / 2
    cy = (Y0 + Y1) / 2
    for level in LEVELS:
        loft(
            m,
            [
                rr(
                    cx,
                    cy,
                    (X1 - X0) / 2 + 0.025,
                    (Y1 - Y0) / 2 + 0.025,
                    0.015,
                    level - 0.025,
                ),
                rr(cx, cy, (X1 - X0) / 2 + 0.025, (Y1 - Y0) / 2 + 0.025, 0.015, level),
            ],
            PREFIX + "shelf",
            PREFIX + "under",
            PREFIX + "shelf",
        )
        for y in (Y0, Y1):
            box(
                m,
                X0 - 0.015,
                X1 + 0.015,
                y - 0.021,
                y + 0.021,
                level - 0.052,
                level - 0.018,
                steel,
            )
        for x in (X0, X1):
            box(
                m,
                x - 0.021,
                x + 0.021,
                Y0 - 0.015,
                Y1 + 0.015,
                level - 0.052,
                level - 0.018,
                steel,
            )
    for x in (X0, X1):
        for y in (Y0, Y1):
            loft(
                m,
                [
                    rr(x, y, 0.027, 0.027, 0.005, 0.008),
                    rr(x, y, 0.027, 0.027, 0.005, LEVELS[-1] - 0.010),
                ],
                steel,
            )
            for level in LEVELS:
                loft(
                    m,
                    [
                        rr(x, y, 0.035, 0.035, 0.006, max(0, level - 0.087)),
                        rr(x, y, 0.037, 0.037, 0.006, max(0.002, level - 0.075)),
                        rr(x, y, 0.035, 0.035, 0.006, level - 0.005),
                    ],
                    PREFIX + "cap",
                )
                z = max(0.026, level - 0.052)
                for axis in (0, 1):
                    for sign in (-1, 1):
                        bolt(m, x, y, z, axis, sign)
    x0, x1, y0, y1 = CRATE
    z0 = LEVELS[1]
    z1 = z0 + 22 / K
    box(m, x0, x1, y0, y1, z0, z0 + 0.020, PREFIX + "crate")
    for z in (z0 + 0.020, z0 + 0.145, z1 - 0.020):
        ring(
            m,
            x0 - 0.010,
            x1 + 0.010,
            y0 - 0.010,
            y1 + 0.010,
            z,
            z + 0.020,
            0.020,
            PREFIX + "crate",
        )
    for y in (y0, y1):
        for i in range(9):
            x = x0 + (x1 - x0) * i / 8
            box(
                m,
                x - 0.010,
                x + 0.010,
                y - 0.012,
                y + 0.012,
                z0 + 0.012,
                z1 - 0.005,
                PREFIX + "crate",
            )
    for x in (x0, x1):
        for i in range(12):
            y = y0 + (y1 - y0) * i / 11
            if i not in (0, 11):
                box(
                    m,
                    x - 0.012,
                    x + 0.012,
                    y - 0.010,
                    y + 0.010,
                    z0 + 0.012,
                    z1 - 0.005,
                    PREFIX + "crate",
                )
    liner(m, x0 + 0.025, x1 - 0.025, y0 + 0.027, y1 - 0.027, z0 + 0.018, z1 - 0.008)
    x0, x1, y0, y1 = BIN
    bcx = (x0 + x1) / 2
    bcy = (y0 + y1) / 2
    rx = (x1 - x0) / 2
    ry = (y1 - y0) / 2
    loft(
        m,
        [
            rr(bcx, bcy, rx - 0.018, ry - 0.018, 0.055, BIN_BOTTOM + 0.038, 5),
            rr(bcx, bcy, rx, ry, 0.065, BIN_BOTTOM + 0.098, 5),
            rr(bcx, bcy, rx, ry, 0.065, BIN_TOP - 0.02, 5),
            rr(bcx, bcy, rx - 0.012, ry - 0.012, 0.055, BIN_TOP, 5),
        ],
        PREFIX + "bin",
    )
    for foot_y in (y0 + 0.065, y1 - 0.065):
        loft(
            m,
            [
                rr(bcx, foot_y, rx - 0.035, 0.055, 0.025, BIN_BOTTOM, 5),
                rr(bcx, foot_y, rx - 0.035, 0.055, 0.025, BIN_BOTTOM + 0.07, 5),
            ],
            PREFIX + "bin",
        )
    for i, (ps, key, uv) in enumerate(m.faces):
        m.face_normals[i] = [unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))] * 3
    m.smooth({steel, PREFIX + "cap", PREFIX + "bin"})
    for i, (ps, key, uv) in enumerate(m.faces):
        n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        if any(sum(a * b for a, b in zip(n, q)) <= 0 for q in m.face_normals[i]):
            m.face_normals[i] = [n] * 3
    return m


def fill(source, predicate):
    from collections import deque

    out = Image.new("RGBA", source.size)
    known = set()
    todo = deque()
    for y in range(source.height):
        for x in range(source.width):
            p = source.getpixel((x, y))
            if predicate(x, y, p):
                known.add((x, y))
                todo.append((x, y))
                out.putpixel((x, y), p[:3] + (255,))
    if not todo:
        raise ValueError("No physical source finish samples")
    while todo:
        x, y = todo.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= xx < source.width
                and 0 <= yy < source.height
                and (xx, yy) not in known
            ):
                known.add((xx, yy))
                todo.append((xx, yy))
                out.putpixel((xx, yy), out.getpixel((x, y)))
    return out


def finishes(m, images, art, own_view):
    targets = {PREFIX + k for k in ("steel", "shelf", "bin", "cardboard", "crate")}

    def group(key):
        return (
            PREFIX + "steel"
            if key == PREFIX + "cap"
            else (PREFIX + "cardboard" if key == PREFIX + "card_edge" else key)
        )

    cameras = [(0.612372, 0.612372, 0.5), (-0.612372, 0.612372, 0.5)]
    if PREFIX + "photo_shelf0" not in images:
        for view in (0, 1):
            source = source_whole(art, view)
            w, h = source.size
            depth = [-1e9] * (w * h)
            winner = [None] * (w * h)
            shade = [1.0] * (w * h)
            for fi, (ps, key, uv) in enumerate(m.faces):
                n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
                if sum(a * b for a, b in zip(n, cameras[view])) <= 0:
                    continue
                vs = []
                for p, normal in zip(ps, m.face_normals[fi]):
                    px, py = project(p, view)
                    nx, ny, nz = (
                        normal if view == 0 else (normal[1], -normal[0], normal[2])
                    )
                    light = 0.65 + 0.35 * max(0, 0.3 * nx + 0.4 * ny + 0.8660254 * nz)
                    vs.append(
                        (px, py, sum(a * b for a, b in zip(p, cameras[view])), light)
                    )
                a, b, c = vs
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-9:
                    continue
                for y in range(
                    max(0, math.floor(min(p[1] for p in vs))),
                    min(h, math.ceil(max(p[1] for p in vs)) + 1),
                ):
                    for x in range(
                        max(0, math.floor(min(p[0] for p in vs))),
                        min(w, math.ceil(max(p[0] for p in vs)) + 1),
                    ):
                        u = (
                            (b[1] - c[1]) * (x + 0.5 - c[0])
                            + (c[0] - b[0]) * (y + 0.5 - c[1])
                        ) / den
                        v = (
                            (c[1] - a[1]) * (x + 0.5 - c[0])
                            + (a[0] - c[0]) * (y + 0.5 - c[1])
                        ) / den
                        t = 1 - u - v
                        if min(u, v, t) < -1e-8:
                            continue
                        z = u * a[2] + v * b[2] + t * c[2]
                        q = y * w + x
                        if z > depth[q]:
                            depth[q] = z
                            winner[q] = group(key)
                            shade[q] = u * a[3] + v * b[3] + t * c[3]
            for key in targets:
                suffix = key[len(PREFIX) :]
                target = PREFIX + "photo_" + suffix + str(view)

                def valid(x, y, p):
                    if winner[y * w + x] != key or p[3] < 210:
                        return False
                    r, g, b = p[:3]
                    if suffix == "crate":
                        return 20 < max(p[:3]) < 145 and b > g * 0.60 and g > r * 0.70
                    if suffix in ("cardboard", "card_edge"):
                        return r > g * 1.12 and g > b * 1.1 and max(p[:3]) < 195
                    if suffix in ("steel", "cap", "shelf"):
                        return max(p[:3]) - min(p[:3]) < 65 and max(p[:3]) > 40
                    return True

                if not any(
                    valid(x, y, source.getpixel((x, y)))
                    for y in range(h)
                    for x in range(w)
                ):
                    images[target] = images[key]
                    continue
                recovered = fill(source, valid)
                from collections import deque

                lights = [shade[q] if winner[q] == key else None for q in range(w * h)]
                queue = deque(q for q, n in enumerate(lights) if n is not None)
                while queue:
                    q = queue.popleft()
                    x, y = q % w, q // w
                    for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        j = yy * w + xx
                        if 0 <= xx < w and 0 <= yy < h and lights[j] is None:
                            lights[j] = lights[q]
                            queue.append(j)
                for y in range(h):
                    for x in range(w):
                        recovered.putpixel(
                            (x, y),
                            tuple(
                                min(255, round(c / lights[y * w + x]))
                                for c in recovered.getpixel((x, y))[:3]
                            )
                            + (255,),
                        )
                if suffix == "crate":
                    base = images[PREFIX + "crate"].getpixel((0, 0))
                    recovered.putdata(
                        [
                            tuple(
                                round(0.35 * c + 0.65 * b)
                                for c, b in zip(p[:3], base[:3])
                            )
                            + (255,)
                            for p in recovered.getdata()
                        ]
                    )
                points = [
                    project(p, view)
                    for ps, k, uv in m.faces
                    if group(k) == key
                    and sum(
                        a * b
                        for a, b in zip(
                            unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))),
                            cameras[view],
                        )
                    )
                    > 0
                    for p in ps
                ]
                bounds = (
                    max(0, math.floor(min(x for x, y in points)) - 2),
                    max(0, math.floor(min(y for x, y in points)) - 2),
                    min(w, math.ceil(max(x for x, y in points)) + 3),
                    min(h, math.ceil(max(y for x, y in points)) + 3),
                )
                crop = recovered.crop(bounds)
                crop.info["source_crop"] = bounds
                images[target] = crop
    for fi, (ps, key, uv) in enumerate(m.faces):
        key = group(key)
        if key not in targets:
            continue
        n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        if max(sum(a * b for a, b in zip(n, camera)) for camera in cameras) <= 0.06:
            continue
        view = (
            own_view
            if sum(a * b for a, b in zip(n, cameras[own_view])) > 0.03
            else max(range(2), key=lambda v: sum(a * b for a, b in zip(n, cameras[v])))
        )
        target = PREFIX + "photo_" + key[len(PREFIX) :] + str(view)
        image = images[target]
        if "source_crop" not in image.info:
            continue
        x0, y0, x1, y1 = image.info["source_crop"]
        coords = []
        for p in ps:
            x, y = project(p, view)
            coords.append(
                (
                    max(0, min(1, (x - x0 - 0.5) / (image.width - 1))),
                    max(0, min(1, (y - y0 - 0.5) / (image.height - 1))),
                )
            )
        m.faces[fi] = (ps, target, coords)


def section_mesh(mesh, props):
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    view = 0 if props["Facing"] == "S" else 1
    axis = view
    cell = gx if view == 0 else gy
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        points = [transform(p, view) for p in ps]
        normals = (
            mesh.face_normals[fi]
            if view == 0
            else [(n[1], -n[0], n[2]) for n in mesh.face_normals[fi]]
        )
        if cell == 1 and all(abs(p[axis] - 0.5) < 1e-10 for p in points):
            continue
        vertices = list(zip(points, uv, normals))
        result = []
        last = vertices[-1]
        dl = (last[0][axis] - 0.5) * (1 if cell == 0 else -1)
        for cur in vertices:
            dc = (cur[0][axis] - 0.5) * (1 if cell == 0 else -1)
            if (dl <= 0) != (dc <= 0):
                t = dl / (dl - dc)
                result.append(
                    (
                        tuple(
                            last[0][j] + t * (cur[0][j] - last[0][j]) for j in range(3)
                        ),
                        tuple(
                            last[1][j] + t * (cur[1][j] - last[1][j]) for j in range(2)
                        ),
                        unit(
                            tuple(
                                last[2][j] + t * (cur[2][j] - last[2][j])
                                for j in range(3)
                            )
                        ),
                    )
                )
            if dc <= 0:
                result.append(cur)
            last, dl = cur, dc
        for j in range(1, len(result) - 1):
            vs = [result[0], result[j], result[j + 1]]
            tri(
                out,
                [(p[0] - gx, p[1] - gy, p[2]) for p, u, n in vs],
                key,
                [u for p, u, n in vs],
                [n for p, u, n in vs],
            )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original rack sections are required")
    materials(images)
    m = whole()
    finishes(m, images, source_art, 0 if props["Facing"] == "S" else 1)
    return (
        section_mesh(m, props),
        "Three open metal shelves on four grounded fastened posts, slatted upper crate with open tan liner and folded corner, lower opaque rounded printed food container",
    )
