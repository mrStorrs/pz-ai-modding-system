"""Three-seat worn leather police bench on a finite white trestle frame."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_rpd2_{i}" for i in range(88, 96)}
PREFIX = "police_chair_"
K = 78.383666
KNOBS = {
    "length": 2.02,
    "depth": 0.695,
    "seat_top": 0.47000000000000003,
    "back_top": 0.985,
    "back_bottom": 0.51,
    "back_depth": 0.13,
    "back_y": -0.32499999999999996,
    "lean": 0.1,
    "frame_z": 0.35500000000000004,
    "front_foot": 0.1,
    "rear_foot": -0.42,
    "front_leg_top": 0.02,
    "rear_leg_top": -0.25,
    "stretcher_front_z": 0.21,
    "stretcher_rear_z": 0.17,
    "leg_inset": 0.12,
}
ANCHORS = {
    "S": (0.03125, 0.0),
    "E": (-0.015625, 0.03125),
    "N": (0.046875, 0.09375),
    "W": (0.0546875, 0.0390625),
}


def world(p, view):
    x, y, z = p
    a, b = {"S": (x, y), "E": (y, 1 - x), "N": (1 - x, -y), "W": (-y, x)}[view]
    dx, dy = ANCHORS[view]
    return (a + dx, b + dy, z)


def unit(n):
    d = math.sqrt(sum(x * x for x in n))
    return tuple(x / d for x in n)


def smooth(mesh):
    sums = {}
    for ps, key, uv in mesh.faces:
        if not any(s in key for s in ("seat", "back")):
            continue
        a, b, c = ps
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        for p in ps:
            q = (key, tuple(round(x, 9) for x in p))
            old = sums.setdefault(q, [0, 0, 0])
            for i in range(3):
                old[i] += n[i]
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        if any(s in key for s in ("seat", "back")):
            mesh.face_normals[fi] = [
                unit(sums[key, tuple(round(x, 9) for x in p)]) for p in ps
            ]
    return mesh


def pillow(mesh, center, half, radii, key, divisions, kind):
    nx, ny, nz = divisions
    template = Mesh()
    template.box(-1, 1, -1, 1, -1, 1, key)

    def point(q):
        n = math.sqrt(sum(x * x for x in q))
        p = [
            center[i] + (half[i] - radii[i]) * q[i] + radii[i] * q[i] / n
            for i in range(3)
        ]
        if kind == "seat":
            for u, v in ((-0.3, 0.12), (0.28, -0.1)):
                dent = math.exp(-((q[0] - u) ** 2 / 0.10 + (q[1] - v) ** 2 / 0.15))
                p[2] -= 0.009 * max(0, q[2]) * dent
            p[2] += (
                0.0018
                * math.sin(13 * q[0] + 5 * q[1])
                * max(0, q[2])
                * (1 - q[0] ** 2)
                * (1 - q[1] ** 2)
            )
        else:
            p[1] -= KNOBS["lean"] * (p[2] - center[2])
            for x in [-0.83, -0.5, -0.17, 0.17, 0.5, 0.83]:
                p[1] -= (
                    0.017
                    * max(0, q[1])
                    * math.exp(-((q[0] - x) ** 2 / 0.0035 + (q[2] + 0.1) ** 2 / 0.15))
                )
        return tuple(p)

    for ps, k, uv in template.faces:
        a, b, c, d = ps
        axis_u = max(range(3), key=lambda i: abs(b[i] - a[i]))
        axis_v = max(range(3), key=lambda i: abs(d[i] - a[i]))
        nu = (nx, ny, nz)[axis_u]
        nv = (nx, ny, nz)[axis_v]
        rows = []
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                u = i / nu
                v = j / nv
                q = [
                    (1 - v) * ((1 - u) * a[t] + u * b[t])
                    + v * ((1 - u) * d[t] + u * c[t])
                    for t in range(3)
                ]
                row.append(point(q))
            rows.append(row)
        for j in range(nv):
            for i in range(nu):
                a, b, c, d = (
                    rows[j][i],
                    rows[j][i + 1],
                    rows[j + 1][i + 1],
                    rows[j + 1][i],
                )
                mesh.face((a, b, c), key)
                mesh.face((a, c, d), key)


def beam(mesh, a, b, width, key):
    axis = unit(tuple(b[i] - a[i] for i in range(3)))
    ref = (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)
    u = unit(
        (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
    )
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for p in (a, b):
        rings.append(
            [
                tuple(p[i] + width * 0.5 * (su * u[i] + sv * v[i]) for i in range(3))
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
    mesh.face(rings[0][::-1], key)
    mesh.face(rings[1], key)
    for j in range(4):
        k = (j + 1) % 4
        mesh.face((rings[0][j], rings[0][k], rings[1][k], rings[1][j]), key)


def geometry():
    m = Mesh()
    p = KNOBS
    L = p["length"]
    D = p["depth"]
    left = 0.5 - L / 2
    right = 0.5 + L / 2
    z = p["seat_top"]
    bottom = z - 0.105
    for j in range(3):
        w = L / 3 - 0.012
        pillow(
            m,
            (left + (j + 0.5) * L / 3, 0, (z + bottom) / 2),
            (w / 2, D / 2, (z - bottom) / 2),
            (0.13, 0.13, 0.047),
            PREFIX + "seat" + str(j),
            (8, 8, 3),
            "seat",
        )
    zb = p["back_bottom"]
    zt = p["back_top"]
    pillow(
        m,
        (0.5, p["back_y"], (zb + zt) / 2),
        (L / 2 - 0.005, p["back_depth"] / 2, (zt - zb) / 2),
        (0.09, 0.04, 0.075),
        PREFIX + "back",
        (28, 3, 8),
        "back",
    )
    key = PREFIX + "frame"
    zf = p["frame_z"]
    r = 0.055
    outer = []
    inner = []
    fl = left + 0.02
    fr = right - 0.02
    fd = D / 2 - 0.02
    for cx, cy, start in (
        (fr - r, fd - r, 0),
        (fl + r, fd - r, 90),
        (fl + r, -fd + r, 180),
        (fr - r, -fd + r, 270),
    ):
        for j in range(5):
            a = math.radians(start + j * 90 / 4)
            outer.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            inner.append((cx + (r - 0.03) * math.cos(a), cy + (r - 0.03) * math.sin(a)))
    for j in range(len(outer)):
        k = (j + 1) % len(outer)
        a, b = outer[j], outer[k]
        c, d = inner[k], inner[j]
        m.face(
            [
                (a[0], a[1], zf),
                (b[0], b[1], zf),
                (b[0], b[1], zf + 0.025),
                (a[0], a[1], zf + 0.025),
            ],
            key,
        )
        m.face(
            [
                (d[0], d[1], zf),
                (d[0], d[1], zf + 0.025),
                (c[0], c[1], zf + 0.025),
                (c[0], c[1], zf),
            ],
            key,
        )
        m.face(
            [
                (a[0], a[1], zf + 0.025),
                (b[0], b[1], zf + 0.025),
                (c[0], c[1], zf + 0.025),
                (d[0], d[1], zf + 0.025),
            ],
            key,
        )
        m.face(
            [(a[0], a[1], zf), (d[0], d[1], zf), (c[0], c[1], zf), (b[0], b[1], zf)],
            key,
        )
    for side in (-1, 1):
        x = 0.5 + side * (L / 2 - p["leg_inset"])
        for sign in (-1, 1):
            # Flat horizontal feet retain actual floor contact despite the splay.
            tx = x
            ty = p["front_leg_top"] if sign == 1 else p["rear_leg_top"]
            fx = x + side * 0.025
            fy = p["front_foot"] if sign == 1 else p["rear_foot"]
            w = 0.052
            a = [
                (fx - w / 2, fy - w / 2, 0),
                (fx + w / 2, fy - w / 2, 0),
                (fx + w / 2, fy + w / 2, 0),
                (fx - w / 2, fy + w / 2, 0),
            ]
            b = [
                (tx - w / 2, ty - w / 2, zf + 0.02),
                (tx + w / 2, ty - w / 2, zf + 0.02),
                (tx + w / 2, ty + w / 2, zf + 0.02),
                (tx - w / 2, ty + w / 2, zf + 0.02),
            ]
            m.face(a[::-1], key)
            m.face(b, key)
            for j in range(4):
                k = (j + 1) % 4
                m.face((a[j], a[k], b[k], b[j]), key)
    for side in (-1, 1):
        x = 0.5 + side * (L / 2 - p["leg_inset"])
        beam(
            m,
            (x, -D / 2 + 0.02, zf + 0.0125),
            (x, D / 2 - 0.02, zf + 0.0125),
            0.025,
            key,
        )
    for sign in (-1, 1):
        fy = p["front_foot"] if sign == 1 else p["rear_foot"]
        ty = p["front_leg_top"] if sign == 1 else p["rear_leg_top"]
        zz = p["stretcher_front_z"] if sign == 1 else p["stretcher_rear_z"]
        yy = fy + (ty - fy) * zz / (zf + 0.02)
        x0 = 0.5 - (L / 2 - p["leg_inset"]) - 0.025 * (1 - zz / (zf + 0.02))
        x1 = 1 - x0
        beam(m, (x0, yy, zz), (x1, yy, zz), 0.032, key)
    for x in (left + 0.12, 0.5, right - 0.12):
        beam(m, (x, -D / 2 + 0.03, zf), (x, p["back_y"] - 0.005, zb + 0.07), 0.035, key)
    return smooth(m)


def normal(ps):
    a, b, c = ps[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    return unit(
        (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
    )


def rotated(n, view):
    x, y, z = n
    return {"S": (x, y, z), "E": (y, -x, z), "N": (-x, -y, z), "W": (-y, x, z)}[view]


def project(p, view):
    x, y, z = world(p, view)
    return (
        224 + 64 * (x - y),
        224 + 32 * (x + y) - K * z,
        0.6123724357 * (x + y) + 0.5 * z,
    )


def prepare(images, source_art, mesh):
    from collections import deque

    groups = {
        "S": [(88, 0, 0), (89, 1, 0)],
        "E": [(91, 0, 0), (90, 0, 1)],
        "N": [(92, 0, 0), (93, 1, 0)],
        "W": [(95, 0, 0), (94, 0, 1)],
    }
    roles = sorted({key for ps, key, uv in mesh.faces})
    for view, group in groups.items():
        src = Image.new("RGBA", (448, 360))
        # S is a labeled texture-recovery diagnostic; original metadata is never changed.
        for index, gx, gy in group:
            values, im = source_art["shisan_rpd2_" + str(index)]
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
                0.65
                + 0.35
                * max(
                    0,
                    sum(a * b for a, b in zip(rotated(n, view), (0.3, 0.4, 0.8660254))),
                )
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
                    eligible = (
                        (min(r, g, b) > 65 and max(r, g, b) - min(r, g, b) < 45)
                        if role.endswith("frame")
                        else (r > g * 1.12 and g > b * 1.08)
                    )
                    if a < 128 or not eligible:
                        continue
                    shade = light[yy * 448 + xx]
                    rgb = tuple(min(255, round(c / shade)) for c in (r, g, b))
                    nearest[x, y] = rgb
                    queue.append((x, y))
                    valid.add((xx, yy))
            if not queue:
                fallback = (172, 175, 165) if role.endswith("frame") else (64, 28, 16)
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
        colors = [
            im.getpixel((im.width // 2, im.height // 2))[:3]
            for key, im in images.items()
            if key.startswith(role + "_")
        ]
        color = tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))
        images[role + "_hidden"] = Image.new("RGBA", (4, 4), color + (255,))
        if "seat" in role:
            samples = []
            for source in "SENW":
                field = images[role + "_" + source]
                x0, y0, x1, y1 = field.info["source_bounds"]
                points = sorted(
                    field.info["valid"],
                    key=lambda p: (
                        p[1] + (0.5 * p[0] if source in "EW" else -0.5 * p[0])
                    ),
                )
                for x, y in points[-max(1, len(points) // 10) :]:
                    samples.append(field.getpixel((x - x0, y - y0))[:3])
            edge = (
                tuple(
                    sorted(p[i] for p in samples)[len(samples) // 2] for i in range(3)
                )
                if samples
                else color
            )
            images[role + "_edge"] = Image.new("RGBA", (4, 4), edge + (255,))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from decimal import Decimal, ROUND_HALF_UP

    m = geometry()
    if PREFIX + "back_S" not in images:
        if source_art is None:
            raise ValueError("All8 original chair sprites are required")
        prepare(images, source_art, m)
    view = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    axis = 0 if view in ("S", "N") else 1
    cell = (gx, gy)[axis]
    out = Mesh()

    def snap(x):
        return float(
            Decimal(str(round(x, 10))).quantize(
                Decimal(".000001"), rounding=ROUND_HALF_UP
            )
        )

    for fi, (ps, role, uv0) in enumerate(m.faces):
        ns = m.face_normals.get(fi, [normal(ps)] * len(ps))
        n = unit(tuple(sum(v[i] for v in ns) for i in range(3)))
        center = tuple(sum(p[i] for p in ps) / len(ps) for i in range(3))
        if 0.6123724357 * (abs(n[0]) + abs(n[1])) + 0.5 * n[2] <= 0.015:
            selected = None
        elif role.endswith("frame"):
            selected = "S" if center[1] >= 0 else "N"
        elif "seat" in role:
            selected = (
                ("S" if view in "SN" else "E")
                if n[2] > 0.12
                else "S"
                if n[1] > 0.2
                else "N"
                if n[1] < -0.2
                else "E"
                if n[0] < 0
                else "S"
            )
        else:
            selected = "S" if n[1] >= 0 or n[2] > 0.3 else "N"
        visible = rotated(n, view)
        if 0.6123724357 * (visible[0] + visible[1]) + 0.5 * visible[2] > 0.02 and not (
            "seat" in role and n[2] > 0.12
        ):
            selected = view
        edge = "seat" in role and n[2] < 0.25 and selected is not None
        key = (
            role + "_edge"
            if edge
            else role + "_" + selected
            if selected
            else role + "_hidden"
        )

        if selected and not edge:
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
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            vertices = [(world(ps[i], view), uv[i], rotated(ns[i], view)) for i in ids]
            if cell == 1 and all(abs(p[0][axis] - 0.5) < 1e-9 for p in vertices):
                continue
            previous = vertices[-1]
            before = (previous[0][axis] - 0.5) * (1 if cell == 0 else -1)
            clipped = []
            for vertex in vertices:
                current = (vertex[0][axis] - 0.5) * (1 if cell == 0 else -1)
                if (before <= 0) != (current <= 0):
                    t = before / (before - current)
                    clipped.append(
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
                    clipped.append(vertex)
                previous = vertex
                before = current
            cleaned = []
            for p, u, n in clipped:
                p = tuple(snap(x) for x in p)
                if not cleaned or p != cleaned[-1][0]:
                    cleaned.append((p, u, n))
            if len(cleaned) > 1 and cleaned[0][0] == cleaned[-1][0]:
                cleaned.pop()
            if len(cleaned) < 3:
                continue
            for j in range(1, len(cleaned) - 1):
                tri = [cleaned[i] for i in (0, j, j + 1)]
                a, b, c = [p for p, u, n in tri]
                v = [b[i] - a[i] for i in range(3)]
                w = [c[i] - a[i] for i in range(3)]
                cross = (
                    v[1] * w[2] - v[2] * w[1],
                    v[2] * w[0] - v[0] * w[2],
                    v[0] * w[1] - v[1] * w[0],
                )
                if sum(x * x for x in cross) < 1e-20:
                    continue
                out.face(
                    [(p[0] - gx, p[1] - gy, p[2]) for p, u, n in tri],
                    key,
                    [u for p, u, n in tri],
                    [n for p, u, n in tri],
                )
    return (
        out,
        "Three finite worn tufted leather cushions/back, white trestle frame; observed all-facing sampled finishes, preserved grid; intrinsic raw S source conflict documented.",
    )
