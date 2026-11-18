"""Finite opal twin-globe wall sconce on verified native wall planes."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_rpd4_{i}" for i in range(72, 76)}
PREFIX = "reception_room_lamp_"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
MOUNTS = {
    "shisan_rpd4_72": ("S", 87.0, 66.25),
    "shisan_rpd4_73": ("E", 43.0, 73.75),
    "shisan_rpd4_74": ("N", 37.75, 87.5),
    "shisan_rpd4_75": ("W", 89.25, 87.5),
}
RADIUS = 0.0605
SEP = 0.10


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
    length = math.sqrt(dot(a, a))
    return tuple(x / length for x in a)


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def project(p):
    return (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - K * p[2])


def face(m, ps, key):
    for j in range(1, len(ps) - 1):
        tri = [ps[0], ps[j], ps[j + 1]]
        nn = cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
        if dot(nn, nn) > 1e-20:
            m.face(tri, key, [(0, 0), (1, 0), (1, 1)])


def loft(m, rings, key):
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def lathe(m, cx, cy, profile, key, sides=24):
    rows = [
        [
            (
                cx + r * math.cos(i * math.tau / sides),
                cy + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for r, z in profile
    ]
    loft(m, rows, key)


def curve(nodes):
    out = []
    for i in range(len(nodes) - 1):
        a, b, c, d = (
            nodes[max(0, i - 1)],
            nodes[i],
            nodes[i + 1],
            nodes[min(len(nodes) - 1, i + 2)],
        )
        for j in range(4):
            t = j / 4
            out.append(
                tuple(
                    0.5
                    * (
                        (2 * b[q])
                        + (-a[q] + c[q]) * t
                        + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t
                        + (-a[q] + 3 * b[q] - 3 * c[q] + d[q]) * t * t * t
                    )
                    for q in range(3)
                )
            )
    return out + [nodes[-1]]


def tube(m, nodes, r, key, sides=8):
    points = curve(nodes)
    t0 = unit(sub(points[1], points[0]))
    t1 = unit(sub(points[-1], points[-2]))
    points[0] = tuple(points[0][j] - 0.003 * t0[j] for j in range(3))
    points[-1] = tuple(points[-1][j] + 0.003 * t1[j] for j in range(3))
    u = None
    rows = []
    for j, p in enumerate(points):
        tangent = unit(sub(points[min(len(points) - 1, j + 1)], points[max(0, j - 1)]))
        if u is None:
            u = unit(cross(tangent, (0, 0, 1) if abs(tangent[2]) < 0.9 else (1, 0, 0)))
        else:
            u = unit(tuple(u[q] - tangent[q] * dot(u, tangent) for q in range(3)))
        v = cross(tangent, u)
        rows.append(
            [
                tuple(
                    p[q]
                    + r
                    * (
                        u[q] * math.cos(i * math.tau / sides)
                        + v[q] * math.sin(i * math.tau / sides)
                    )
                    for q in range(3)
                )
                for i in range(sides)
            ]
        )
    face(m, rows[0][::-1], key)
    loft(m, rows, key)
    face(m, rows[-1], key)


def geometry(rear=False):
    m = Mesh()
    parts = []

    def part(label, fn):
        start = len(m.faces)
        fn()
        parts.append((label, start, len(m.faces)))

    def plate():
        specs = [(0, 0), (1, 0), (1, 0.012), (0.92, 0.022), (0.70, 0.029), (0, 0.031)]
        rows = []
        sides = 32
        for r, y in specs:
            rows.append(
                [
                    (
                        0.085 * r * math.cos(i * math.tau / sides),
                        y,
                        0.016 + 0.076 * r * math.sin(i * math.tau / sides),
                    )
                    for i in range(sides)
                ]
            )
        # These rings progress around a solid dish whose front normal is +Y.
        for a, b in zip(rows, rows[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                face(m, [a[j], a[i], b[i], b[j]], "plate")

    part("wallplate", plate)
    root = (0, 0.025, 0)
    junction = (0, 0.045, -0.018)
    part("neck", lambda: tube(m, [root, junction], 0.009, "metal"))
    for sign in [-1, 1]:
        nodes = [
            junction,
            (sign * 0.050, 0.100, -0.057),
            (sign * 0.085, 0.130, -0.026),
            (sign * SEP, 0.138, 0.040),
            (sign * SEP, 0.125, 0.102),
        ]
        part("arm", lambda nodes=nodes: tube(m, nodes, 0.014, "metal"))
        x = sign * SEP
        y = 0.125
        profile = [
            (0, 0.075),
            (0.014, 0.075),
            (0.035, 0.085),
            (0.055, 0.110),
            (0.064, 0.140),
            (0.064, 0.151),
            (0.061, 0.155),
            (0.055, 0.155),
            (0.052, 0.140),
            (0.038, 0.115),
            (0.019, 0.102),
            (0, 0.102),
        ]
        part("cup", lambda x=x, y=y, profile=profile: lathe(m, x, y, profile, "cup"))
        part(
            "socket",
            lambda x=x, y=y: lathe(
                m,
                x,
                y,
                [(0, 0.100), (0.019, 0.100), (0.019, 0.178), (0, 0.178)],
                "socket",
                16,
            ),
        )

        def bulb(x=x, y=y):
            p = Mesh()
            p.ellipsoid(x, y, 0.230, RADIUS, RADIUS, 0.064, "bulb", 24, 8)
            for ps, k, uv in p.faces:
                face(m, ps, k)

        part("bulb", bulb)
    profile = [
        (0, -0.120),
        (0.004, -0.118),
        (0.008, -0.101),
        (0.006, -0.075),
        (0.006, -0.025),
        (0.009, -0.018),
        (0, -0.018),
    ]
    if rear:
        profile = [
            (r, (-0.025 + (z + 0.025) * 0.72 if z < -0.025 else z)) for r, z in profile
        ]
    part("finial", lambda: lathe(m, 0, 0.045, profile, "metal", 16))
    m.smooth({"plate", "metal", "cup", "socket", "bulb"})
    for fi, (ps, key, uv) in enumerate(m.faces):
        n = normal(ps)
        if fi not in m.face_normals or any(dot(n, v) <= 0 for v in m.face_normals[fi]):
            m.face_normals[fi] = [n] * len(ps)
    m.parts = parts
    return m


def mount(name):
    facing, px, py = MOUNTS[name]
    if facing == "S":
        xy = ((px - 96) / 64, -0.5)
    elif facing == "E":
        xy = (-0.5, (32 - px) / 64)
    elif facing == "N":
        xy = ((px - 32) / 64, 0.5)
    else:
        xy = (0.5, (96 - px) / 64)
    return facing, xy, (224 + 32 * sum(xy) - py) / K


def point_for(name, p, vector=False):
    facing, xy, z = mount(name)
    x, y, h = p
    if facing == "E":
        x, y = y, -x
    elif facing == "N":
        x, y = -x, -y
    elif facing == "W":
        x, y = -y, x
    return (x, y, h) if vector else (x + xy[0], y + xy[1], h + z)


def transform(m, name):
    out = Mesh()
    for fi, (ps, k, uv) in enumerate(m.faces):
        out.face(
            [point_for(name, p) for p in ps],
            k,
            uv,
            [point_for(name, n, True) for n in m.face_normals[fi]],
        )
    return out


COLORS = {
    "plate": (133, 127, 95),
    "metal": (183, 184, 159),
    "cup": (217, 216, 191),
    "socket": (143, 141, 109),
    "bulb": (239, 239, 221),
}


def raster(m):
    depth = [-1e9] * (128 * 256)
    labels = [""] * (128 * 256)
    shades = [1.0] * (128 * 256)
    for fi, (ps, key, uv) in enumerate(m.faces):
        if dot(normal(ps), CAM) <= 0:
            continue
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(n, LIGHT)))
            for p, n in zip(ps, m.face_normals[fi])
        ]
        a, b, c = pp
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-11:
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
                z = aa * a[2] + bb * b[2] + cc * c[2]
                idx = y * 128 + x
                if z > depth[idx]:
                    depth[idx] = z
                    labels[idx] = key
                    shades[idx] = aa * a[3] + bb * b[3] + cc * c[3]
    return labels, shades


def belongs(kind, c):
    r, g, b, a = c
    if a < 180:
        return False
    if kind == "bulb":
        return min(r, g, b) > 80 and max(r, g, b) - min(r, g, b) < 70
    if kind in ["cup", "metal"]:
        return g > 70 and max(r, g, b) - min(r, g, b) < 75
    if kind == "socket":
        return g > 50 and max(r, g, b) - min(r, g, b) < 90
    return max(r, g, b) > 40


def materials(images, art, meshes):
    if PREFIX + "shisan_rpd4_72_field_bulb" in images:
        return
    for name in sorted(NAMES):
        v, im = art[name]
        src = Image.new("RGBA", (128, 256))
        src.paste(im, (v[4], v[5]))
        labels, shades = raster(meshes[name])
        for kind, base in COLORS.items():
            prefix = PREFIX + name + "_"
            images[prefix + "plain_" + kind] = Image.new("RGBA", (2, 2), base + (255,))
            known = {}
            todo = deque()
            for i, label in enumerate(labels):
                if label != kind:
                    continue
                x, y = i % 128, i // 128
                c = src.getpixel((x, y))
                if not belongs(kind, c):
                    continue
                known[x, y] = tuple(min(255, round(v / shades[i])) for v in c[:3]) + (
                    255,
                )
                todo.append((x, y))
            seeds = list(known)
            if not known:
                images[prefix + "field_" + kind] = Image.new(
                    "RGBA", (1, 1), base + (255,)
                )
                images[prefix + "field_" + kind].info.update(
                    fallback=True, source_seeds=[]
                )
                continue
            xs = [x for x, y in known]
            ys = [y for x, y in known]
            rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
            while todo:
                x, y = todo.popleft()
                for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (
                        rect[0] <= p[0] < rect[2]
                        and rect[1] <= p[1] < rect[3]
                        and p not in known
                    ):
                        known[p] = known[x, y]
                        todo.append(p)
            tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
            tex.putdata(
                [
                    known[x, y]
                    for y in range(rect[1], rect[3])
                    for x in range(rect[0], rect[2])
                ]
            )
            tex.info.update(rect=rect, source_seeds=seeds, fallback=False)
            images[prefix + "field_" + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original sconce facings are required")
    meshes = {n: transform(geometry(n.endswith(("_74", "_75"))), n) for n in NAMES}
    materials(images, source_art, meshes)
    out = Mesh()
    m = meshes[name]
    for fi, (ps, kind, uv) in enumerate(m.faces):
        use = next(
            (
                n
                for n in [name] + sorted(NAMES - {name})
                if dot(normal(meshes[n].faces[fi][0]), CAM) > 0
                and not images[PREFIX + n + "_field_" + kind].info.get("fallback")
            ),
            None,
        )
        if use:
            key = PREFIX + use + "_field_" + kind
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1))),
                )
                for p in meshes[use].faces[fi][0]
            ]
        else:
            key = PREFIX + name + "_plain_" + kind
            uv = [(0.5, 0.5)] * len(ps)
        out.face(ps, key, uv, m.face_normals[fi])
    return (
        out,
        "Two opaque opal globes in finite hollow ivory cups on curved twin arms, socket necks, lower finial and shallow wall-contact oval metal plate",
    )
