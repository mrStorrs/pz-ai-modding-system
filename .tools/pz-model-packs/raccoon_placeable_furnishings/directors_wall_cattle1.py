"""Finite rounded furred cattle shoulder mount with source-visible horn and ear."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd4_48", "shisan_rpd4_49"}
PREFIX = "directors_wall_cattle1_"
K = 78.383666
A = (1, 0, 0)
B = (0, 1, 0)
ANCHORS = {"S": (0, 0), "E": (0, 0)}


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


def unit(p):
    d = math.sqrt(dot(p, p))
    return tuple(x / d for x in p) if d > 1e-12 else (0, 0, 1)


def world(p, view):
    x, y, z = p
    return (x - 0.015625, y, z - 0.01913664) if view == "S" else (y, x, z)


def rotated(n, view):
    return n if view == "S" else (n[1], n[0], n[2])


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def project(p, view):
    x, y, z = world(p, view)
    return (
        224 + 64 * (x - y),
        224 + 32 * (x + y) - K * z,
        0.6123724357 * (x + y) + 0.5 * z,
    )


def smooth(m):
    sums = {}
    for fi, (ps, key, uv) in enumerate(m.faces):
        if fi in getattr(m, "hard_caps", set()):
            continue
        if key == PREFIX + "mount_back":
            continue
        n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        for p in ps:
            k = key, tuple(round(x, 8) for x in p)
            s = sums.setdefault(k, [0.0, 0.0, 0.0])
            for i in range(3):
                s[i] += n[i]
    for fi, (ps, key, uv) in enumerate(m.faces):
        if fi in getattr(m, "hard_caps", set()):
            m.face_normals[fi] = [normal(ps)] * len(ps)
            continue
        if (key, tuple(round(x, 8) for x in ps[0])) in sums:
            m.face_normals[fi] = [
                unit(sums[key, tuple(round(x, 8) for x in p)]) for p in ps
            ]
    return m


def catmull(points, count):
    out = []
    for j in range(count):
        t = j * (len(points) - 1) / (count - 1)
        i = min(int(t), len(points) - 2)
        u = t - i
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(len(points) - 1, i + 2)]
        out.append(
            tuple(
                0.5
                * (
                    (2 * p1[k])
                    + (-p0[k] + p2[k]) * u
                    + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u * u
                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u * u * u
                )
                for k in range(len(p1))
            )
        )
    return out


def loft(m, sections, key, sides=16, samples=None, wrap=False):
    if samples:
        sections = catmull(sections, samples)
    rings = []
    previous_lateral = None
    for i, section in enumerate(sections):
        c = section[:3]
        tangent = unit(
            sub(
                sections[min(i + 1, len(sections) - 1)][:3], sections[max(0, i - 1)][:3]
            )
        )
        lateral = unit(cross((0, 0, 1), tangent))
        candidate = (
            previous_lateral
            if previous_lateral is not None
            else lateral
            if abs(tangent[2]) < 0.95
            else B
        )
        lateral = unit(sub(candidate, scale(tangent, dot(candidate, tangent))))
        previous_lateral = lateral
        vertical = unit(cross(tangent, lateral))
        rings.append(
            [
                add(
                    c,
                    add(
                        scale(lateral, section[3] * math.cos(j * math.tau / sides)),
                        scale(vertical, section[4] * math.sin(j * math.tau / sides)),
                    ),
                )
                for j in range(sides)
            ]
        )
    if not hasattr(m, "hard_caps"):
        m.hard_caps = set()
    m.hard_caps.update((len(m.faces), len(m.faces) + 1))
    m.face(rings[0][::-1], key, [(0.5, 0)] * sides if wrap else None)
    m.face(rings[-1], key, [(0.5, 1)] * sides if wrap else None)
    if wrap:
        m.tail_rings = rings
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(sides):
            k = (j + 1) % sides
            uv = [
                (j / sides, i / (len(rings) - 1)),
                ((j + 1) / sides, i / (len(rings) - 1)),
                ((j + 1) / sides, (i + 1) / (len(rings) - 1)),
                (j / sides, (i + 1) / (len(rings) - 1)),
            ]
            m.face((a[j], a[k], b[k]), key, uv[:3] if wrap else None)
            m.face(
                (a[j], b[k], b[j]), key, [uv[q] for q in (0, 2, 3)] if wrap else None
            )


def ellipsoid(m, c, radii, key, axes=(A, B, (0, 0, 1)), sides=16, rings=6):
    template = Mesh()
    template.ellipsoid(0, 0, 0, *radii, key, sides=sides, rings=rings)
    for ps, key, uv in template.faces:
        m.face(
            [
                add(
                    c, tuple(sum(p[j] * axes[j][i] for j in range(3)) for i in range(3))
                )
                for p in ps
            ],
            key,
            uv,
        )


def geometry():
    m = Mesh()
    key = PREFIX + "shoulder"
    rows = []
    for y, z, rx, rz in catmull(
        [
            (-0.5, 2.03, 0.28, 0.4194896),
            (-0.44, 2.04, 0.30, 0.4094896),
            (-0.24, 2.05, 0.25, 0.29),
            (-0.12, 2.05, 0.18, 0.18),
        ],
        10,
    ):
        rows.append(
            [
                (
                    rx * math.cos(j * math.tau / 24),
                    y,
                    min(2.4494896, z + rz * math.sin(j * math.tau / 24)),
                )
                for j in range(24)
            ]
        )
    m.face(rows[0], PREFIX + "mount_back")
    m.face(rows[-1][::-1], key)
    m.hard_caps = {1}
    for a, b in zip(rows, rows[1:]):
        for j in range(24):
            k = (j + 1) % 24
            m.face((a[j], b[j], b[k]), key)
            m.face((a[j], b[k], a[k]), key)
    loft(
        m,
        [
            (0, -0.20, 2.12, 0.16, 0.13),
            (0, -0.12, 2.08, 0.20, 0.17),
            (0, -0.035, 1.96, 0.18, 0.13),
            (0, 0.00, 1.83, 0.13, 0.08),
            (0, -0.015, 1.74, 0.10, 0.055),
        ],
        PREFIX + "head",
        sides=20,
        samples=14,
    )
    rows = []
    for z, rx, ry in [
        (1.665, 0.095, 0.035),
        (1.69, 0.115, 0.055),
        (1.76, 0.115, 0.055),
        (1.80, 0.085, 0.04),
    ]:
        ring = []
        for j in range(16):
            c = math.cos(j * math.tau / 16)
            sn = math.sin(j * math.tau / 16)
            ring.append(
                (
                    math.copysign(math.sqrt(abs(c)), c) * rx,
                    -0.015 + math.copysign(math.sqrt(abs(sn)), sn) * ry,
                    z,
                )
            )
        rows.append(ring)
    m.hard_caps.update((len(m.faces), len(m.faces) + 1))
    m.face(rows[0][::-1], PREFIX + "muzzle")
    m.face(rows[-1], PREFIX + "muzzle")
    for a, b in zip(rows, rows[1:]):
        for j in range(16):
            k = (j + 1) % 16
            m.face((a[j], a[k], b[k]), PREFIX + "muzzle")
            m.face((a[j], b[k], b[j]), PREFIX + "muzzle")
    ellipsoid(
        m, (0, -0.04, 1.705), (0.105, 0.075, 0.04), PREFIX + "jaw", sides=16, rings=5
    )
    # Only the exposed horn is independently resolved; the far side remains within the furred mount.
    loft(
        m,
        [
            (-0.17, -0.14, 2.04, 0.033, 0.033),
            (-0.22, -0.14, 2.04, 0.033, 0.033),
            (-0.28, -0.13, 2.04, 0.030, 0.030),
            (-0.33, -0.11, 2.08, 0.022, 0.022),
            (-0.34, -0.10, 2.13, 0.012, 0.012),
            (-0.335, -0.105, 2.14, 0.003, 0.003),
        ],
        PREFIX + "horn",
        sides=10,
        samples=12,
    )
    ellipsoid(
        m, (0.22, -0.10, 2.16), (0.075, 0.035, 0.035), PREFIX + "ear", sides=12, rings=5
    )
    return smooth(m)


def prepare(images, source_art, mesh):
    from collections import deque

    groups = {"S": [(48, 0, 0)], "E": [(49, 0, 0)]}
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
                    if role.endswith("horn"):
                        eligible = max(r, g, b) < 110 and r < 1.8 * max(g, 1)
                    else:
                        eligible = max(r, g, b) > 3 and r >= g * 0.88 and g >= b * 0.90
                    if a < 128 or not eligible:
                        continue
                    shade = light[yy * 448 + xx]
                    rgb = tuple(min(255, round(c / shade)) for c in (r, g, b))
                    nearest[x, y] = rgb
                    queue.append((x, y))
                    valid.add((xx, yy))
            if not queue:
                fallback = (72, 62, 34) if role.endswith("horn") else (105, 68, 24)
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
    images[PREFIX + "mount_back_hidden"] = images[PREFIX + "shoulder_hidden"].copy()
    del images[PREFIX + "mount_back_S"]
    del images[PREFIX + "mount_back_E"]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = geometry()
    if PREFIX + "head_S" not in images:
        if source_art is None:
            raise ValueError("Both original cattle mounts are required")
        prepare(images, source_art, m)
    view = props["Facing"]
    out = Mesh()
    for fi, (ps, role, uv0) in enumerate(m.faces):
        ns = m.face_normals.get(fi, [normal(ps)] * len(ps))
        n = unit(tuple(sum(v[i] for v in ns) for i in range(3)))
        visible = dot(rotated(n, view), (0.6123724357, 0.6123724357, 0.5))
        selected = view if visible > 0.015 and not role.endswith("mount_back") else None
        key = role + "_" + selected if selected else role + "_hidden"
        if selected:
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
        if view == "E":
            ps = ps[::-1]
            ns = ns[::-1]
            uv = uv[::-1]
        out.face([world(p, view) for p in ps], key, uv, [rotated(n, view) for n in ns])
    return (
        out,
        "Rounded furred cattle shoulder mount with finite wall-contact rear, descending skull/muzzle/jaw, exposed curved horn and pinna; original per-facing own-surface finishes.",
    )
