"""Finite source-shaped wall-mounted cattle trophy with swept horns."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd4_52", "shisan_rpd4_53"}
PREFIX = "directors_wall_cattle2_"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
MOUNTS = {"shisan_rpd4_52": ("S", 96.0, 44.0), "shisan_rpd4_53": ("E", 32.0, 44.0)}
COLORS = {
    "plaque": (45, 18, 8),
    "neck": (140, 91, 39),
    "head": (126, 77, 34),
    "ear": (106, 65, 28),
    "horn": (204, 176, 109),
    "horn_tip": (93, 61, 22),
    "eye": (23, 16, 8),
    "nose": (48, 29, 12),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    q = math.sqrt(dot(a, a))
    return tuple(v / q for v in a)


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def project(p):
    return (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - K * p[2])


def face(m, ps, k):
    for j in range(1, len(ps) - 1):
        p = [ps[0], ps[j], ps[j + 1]]
        n = cross(sub(p[1], p[0]), sub(p[2], p[0]))
        if dot(n, n) > 1e-20:
            m.face(p, k, [(0, 0), (1, 0), (1, 1)])


def loft(m, rows, k):
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], k)


def axial(m, specs, k, n=24):
    rows = [
        [
            (
                x + rx * math.cos(i * math.tau / n),
                y,
                z - rz * math.sin(i * math.tau / n),
            )
            for i in range(n)
        ]
        for x, y, z, rx, rz in specs
    ]
    face(m, rows[0][::-1], k)
    loft(m, rows, k)
    face(m, rows[-1], k)


def tube(m, nodes, k, n=12, flat=1):
    rows = []
    u = None
    for j, (p, r) in enumerate(nodes):
        t = unit(sub(nodes[min(j + 1, len(nodes) - 1)][0], nodes[max(0, j - 1)][0]))
        if u is None:
            u = unit(cross(t, (0, 0, 1) if abs(t[2]) < 0.9 else (0, 1, 0)))
        else:
            u = unit(tuple(u[q] - t[q] * dot(u, t) for q in range(3)))
        v = cross(t, u)
        rows.append(
            [
                tuple(
                    p[q]
                    + r
                    * (
                        flat * u[q] * math.cos(i * math.tau / n)
                        + v[q] * math.sin(i * math.tau / n)
                    )
                    for q in range(3)
                )
                for i in range(n)
            ]
        )
    face(m, rows[0][::-1], k)
    if k == "horn":
        loft(m, rows[:-1], k)
        loft(m, rows[-2:], "horn_tip")
        face(m, rows[-1], "horn_tip")
    else:
        loft(m, rows, k)
        face(m, rows[-1], k)


def blob(m, c, r, k, n=16, rings=6):
    p = Mesh()
    p.ellipsoid(*c, *r, k, n, rings)
    for ps, key, uv in p.faces:
        face(m, ps, key)


def geometry(name=None):
    m = Mesh()
    parts = []

    def part(label, fn):
        i = len(m.faces)
        fn()
        parts.append((label, i, len(m.faces)))

    def plaque():
        # Oval shoulders and a small lower shield point follow the observed mount.
        outline = []
        for i in range(48):
            a = i * math.tau / 48
            x = 0.198 * math.cos(a)
            z = -0.34 * math.sin(a)
            if z < -0.26:
                x *= 0.77
                z -= 0.025 * (-z - 0.26) / 0.08
            outline.append((x, z))
        rows = [
            [(x * s, y, z * s) for x, z in outline]
            for s, y in [(1, 0), (1, 0.016), (0.95, 0.029), (0.88, 0.036)]
        ]
        face(m, rows[0][::-1], "plaque")
        loft(m, rows, "plaque")
        face(m, rows[-1], "plaque")

    part("plaque", plaque)
    part(
        "neck",
        lambda: axial(
            m,
            [
                (0, 0.022, 0.005, 0.169, 0.252),
                (0, 0.07, 0.010, 0.182, 0.259),
                (0, 0.14, 0.020, 0.165, 0.237),
                (0, 0.21, 0.035, 0.125, 0.19),
                (0, 0.265, 0.065, 0.085, 0.125),
            ],
            "neck",
            28,
        ),
    )
    part(
        "head",
        lambda: axial(
            m,
            [
                (0, 0.175, 0.095, 0.105, 0.145),
                (0, 0.26, 0.1375, 0.115, 0.1525),
                (0, 0.34, 0.15, 0.108, 0.15),
                (0, 0.405, 0.145, 0.093, 0.165),
                (0, 0.475, 0.0675, 0.072, 0.1325),
                (0, 0.55, 0.0075, 0.058, 0.0795),
                (0, 0.61, -0.0125, 0.060, 0.0535),
                (0, 0.635, -0.0125, 0.047, 0.041),
                (0, 0.65, -0.0125, 0.024, 0.022),
                (0, 0.657, -0.0125, 0, 0),
            ],
            "head",
            24,
        ),
    )
    for sign in [-1, 1]:
        nodes = [
            ((sign * 0.085, 0.28, 0.19), 0.016),
            ((sign * 0.130, 0.29, 0.19), 0.024),
            ((sign * 0.175, 0.315, 0.17), 0.020),
            ((sign * 0.20, 0.33, 0.145), 0.002),
        ]
        part("ear", lambda nodes=nodes: tube(m, nodes, "ear", 10, 0.40))
        nodes = [
            ((sign * 0.065, 0.37, 0.265), 0.041),
            ((sign * 0.115, 0.405, 0.305), 0.039),
            ((sign * 0.20, 0.45, 0.355), 0.028),
            ((sign * 0.28, 0.49, 0.388), 0.018),
            ((sign * 0.325, 0.525, 0.405), 0.010),
            ((sign * 0.35, 0.54, 0.416), 0.008),
            ((sign * 0.35, 0.54, 0.448), 0.003),
        ]
        if name == "shisan_rpd4_53" and sign == 1:
            nodes[-2] = ((0.334375, 0.524375, 0.416), 0.008)
            nodes[-1] = ((0.334375, 0.524375, 0.488), 0.003)
        part("horn", lambda nodes=nodes: tube(m, nodes, "horn", 12))
        part(
            "eye",
            lambda sign=sign: blob(
                m, (sign * 0.066, 0.472, 0.151), (0.012, 0.016, 0.012), "eye", 16, 5
            ),
        )
        part(
            "nostril",
            lambda sign=sign: blob(
                m, (sign * 0.040, 0.625, 0.007), (0.014, 0.018, 0.012), "nose", 12, 4
            ),
        )
    # Area-weighted shared normals stay smooth across each physical volume.
    for label, a, b in parts:
        sums = {}
        for ps, k, uv in m.faces[a:b]:
            n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
            for p in ps:
                s = sums.setdefault(p, [0, 0, 0])
                for j in range(3):
                    s[j] += n[j]
        for i in range(a, b):
            ps, k, uv = m.faces[i]
            nn = [unit(sums[p]) for p in ps]
            flat = normal(ps)
            m.face_normals[i] = nn if all(dot(flat, n) > 0 for n in nn) else [flat] * 3
    m.parts = parts
    return m


def mount(name):
    f, px, py = MOUNTS[name]
    xy = ((px - 96) / 64, -0.5) if f == "S" else (-0.5, (32 - px) / 64)
    return f, xy, (224 + 32 * sum(xy) - py) / K


def point_for(name, p, vector=False):
    f, xy, z = mount(name)
    x, y, h = p
    if f == "E":
        x, y = y, -x
    return (x, y, h) if vector else (x + xy[0], y + xy[1], h + z)


def transform(m, name):
    out = Mesh()
    for i, (ps, k, uv) in enumerate(m.faces):
        out.face(
            [point_for(name, p) for p in ps],
            k,
            uv,
            [point_for(name, n, True) for n in m.face_normals[i]],
        )
    return out


def raster(m):
    labels = [None] * (128 * 256)
    shade = [1.0] * (128 * 256)
    depth = [-1e20] * (128 * 256)
    for fi, (ps, k, uv) in enumerate(m.faces):
        if dot(normal(ps), CAM) <= 0:
            continue
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(n, LIGHT)))
            for p, n in zip(ps, m.face_normals[fi])
        ]
        a, b, c = pp
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        for y in range(
            max(0, math.floor(min(p[1] for p in pp))),
            min(256, math.ceil(max(p[1] for p in pp)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(p[0] for p in pp))),
                min(128, math.ceil(max(p[0] for p in pp)) + 1),
            ):
                aa = (
                    (b[1] - c[1]) * (x + 0.5 - c[0]) + (c[0] - b[0]) * (y + 0.5 - c[1])
                ) / den
                bb = (
                    (c[1] - a[1]) * (x + 0.5 - c[0]) + (a[0] - c[0]) * (y + 0.5 - c[1])
                ) / den
                cc = 1 - aa - bb
                if min(aa, bb, cc) < -1e-8:
                    continue
                d = aa * a[2] + bb * b[2] + cc * c[2]
                i = y * 128 + x
                if d > depth[i]:
                    depth[i] = d
                    labels[i] = k
                    shade[i] = aa * a[3] + bb * b[3] + cc * c[3]
    return labels, shade


def materials(images, art, meshes):
    if PREFIX + "shisan_rpd4_52_head" in images:
        return
    for name in sorted(NAMES):
        v, im = art[name]
        src = Image.new("RGBA", (128, 256))
        src.alpha_composite(im, (v[4], v[5]))
        labels, shade = raster(meshes[name])
        for kind, base in COLORS.items():
            key = PREFIX + name + "_" + kind
            known = {}
            todo = deque()
            for i, k in enumerate(labels):
                if k != kind:
                    continue
                x, y = i % 128, i // 128
                r, g, b, a = src.getpixel((x, y))
                if a < (30 if kind == "horn_tip" else 150):
                    continue
                if kind in ["head", "neck", "ear"] and max(r, g, b) < 42:
                    continue
                if kind == "plaque" and (r > 90 or g > 60):
                    continue
                known[x, y] = tuple(
                    min(255, round(c / shade[i])) for c in [r, g, b]
                ) + (255,)
                todo.append((x, y))
            seeds = list(known)
            images[key + "_plain"] = Image.new("RGBA", (2, 2), base + (255,))
            if not seeds:
                images[key] = Image.new("RGBA", (2, 2), base + (255,))
                images[key].info.update(rect=None, source_seeds=[])
                continue
            xs = [x for x, y in seeds]
            ys = [y for x, y in seeds]
            rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
            while todo:
                x, y = todo.popleft()
                for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                    if (
                        rect[0] <= q[0] < rect[2]
                        and rect[1] <= q[1] < rect[3]
                        and q not in known
                    ):
                        known[q] = known[x, y]
                        todo.append(q)
            pic = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
            pic.putdata(
                [
                    known[x, y]
                    for y in range(rect[1], rect[3])
                    for x in range(rect[0], rect[2])
                ]
            )
            pic.info.update(rect=rect, source_seeds=seeds)
            images[key] = pic


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original wall trophy views are required")
    meshes = {n: transform(geometry(n), n) for n in NAMES}
    materials(images, source_art, meshes)
    out = Mesh()
    for i, (ps, kind, uv) in enumerate(meshes[name].faces):
        use = next(
            (
                n
                for n in [name] + sorted(NAMES - {name})
                if dot(normal(meshes[n].faces[i][0]), CAM) > 0
                and images[PREFIX + n + "_" + kind].info["rect"]
            ),
            None,
        )
        if use:
            key = PREFIX + use + "_" + kind
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1))),
                )
                for p in meshes[use].faces[i][0]
            ]
        else:
            key = PREFIX + name + "_" + kind + "_plain"
            uv = [(0.5, 0.5)] * 3
        out.face(ps, key, uv, meshes[name].face_normals[i])
    return (
        out,
        "Wall-mounted cattle trophy with finite shield plaque, broad neck, tapered bovine face and blunt muzzle, paired ears, swept tapered horns, dark eyes and nostril forms",
    )
