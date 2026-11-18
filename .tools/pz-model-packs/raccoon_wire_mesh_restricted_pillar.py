"""Finite forked security pillar and original weathered concrete support."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_metalfence_5"
NAMES = {NAME}
PREFIX = "wire_mesh_restricted_pillar_"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
CX = -0.328125
CY = -0.328125
TOP = 38.75 / K
PC = -0.34375
JOINT = (PC, PC, (202 - 41) / K)
ARM = 0.158203125
RISE = 19.625 / K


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
    l = math.sqrt(dot(a, a))
    return tuple(v / l for v in a)


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def project(p):
    return (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - K * p[2])


def face(m, ps, key, uv=None):
    uv = uv or [(0, 0), (1, 0), (1, 1), (0, 1)][: len(ps)]
    for i in range(1, len(ps) - 1):
        m.face([ps[0], ps[i], ps[i + 1]], key, [uv[0], uv[i], uv[i + 1]])


def tube(m, a, b, r=0.033, wall=0.0065, sides=24):
    axis = unit(sub(b, a))
    ref = (1, 0, 0)
    u = unit(cross(axis, ref))
    v = cross(axis, u)

    def ring(center, radius):
        return [
            tuple(
                center[j]
                + radius
                * (
                    u[j] * math.cos(i * math.tau / sides)
                    + v[j] * math.sin(i * math.tau / sides)
                )
                for j in range(3)
            )
            for i in range(sides)
        ]

    # The blind interior reaches below the joint while the annular tip remains open.
    innerbottom = tuple(a[j] + axis[j] * 0.02 for j in range(3))
    rings = [ring(a, r), ring(b, r), ring(b, r - wall), ring(innerbottom, r - wall)]
    for q, (aa, bb, key) in enumerate(
        [
            (rings[0], rings[1], "rust_upper" if b[0] < PC else "rust"),
            (rings[1], rings[2], "rim"),
            (rings[2], rings[3], "inside"),
        ]
    ):
        for i in range(sides):
            n = (i + 1) % sides
            face(m, [aa[i], aa[n], bb[n], bb[i]], key)
    for i in range(1, sides - 1):
        face(m, [rings[0][0], rings[0][i + 1], rings[0][i]], "rust")
        face(m, [rings[3][0], rings[3][i], rings[3][i + 1]], "inside")
    return {
        "start": a,
        "tip": b,
        "axis": axis,
        "radius": r,
        "inner_radius": r - wall,
        "inner_bottom": innerbottom,
    }


def geometry():
    m = Mesh()

    def ring(radius, z, shift=0):
        return [
            (CX + shift - radius, CY - shift - radius, z),
            (CX + shift + radius, CY - shift - radius, z),
            (CX + shift + radius, CY - shift + radius, z),
            (CX + shift - radius, CY - shift + radius, z),
        ]

    rings = [
        ring(0.173828125, 0, 0.001953125),
        ring(0.166015625, 4 / K, 0.002),
        ring(0.1484375, 18 / K, 0.001),
        ring(0.140625, TOP),
    ]
    face(m, rings[0][::-1], "concrete")
    face(m, rings[-1], "concrete_top")
    for low, high in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            face(m, [low[i], low[j], high[j], high[i]], "concrete")
    basefaces = len(m.faces)
    trunk = Mesh()
    trunk.segment(
        (PC, PC, TOP - 0.055),
        tuple(JOINT[j] + (0, 0, 0.025)[j] for j in range(3)),
        0.033,
        "rust",
        24,
    )
    for ps, key, uv in trunk.faces:
        face(m, ps, key, uv)
    trunkend = len(m.faces)
    tips = []
    for sign in (-1, 1):
        start = tuple(
            JOINT[j] - (sign * 0.012, sign * 0.012, RISE * 0.012 / ARM)[j]
            for j in range(3)
        )
        tip = (PC + sign * ARM, PC + sign * ARM, JOINT[2] + RISE)
        first = len(m.faces)
        details = tube(m, start, tip)
        details["faces"] = (first, len(m.faces))
        tips.append(details)
    # Smooth only corresponding cylindrical walls; preserve the hard annular lips.
    m.smooth({"rust", "rust_upper", "inside"})
    m.parts = {"base": (0, basefaces), "trunk": (basefaces, trunkend), "arms": tips}
    return m


def raster(m):
    depth = [-1e9] * (128 * 256)
    shades = [1.0] * (128 * 256)
    labels = [""] * (128 * 256)
    for fi, (ps, key, uv) in enumerate(m.faces):
        n = normal(ps)
        if dot(n, CAM) <= 0:
            continue
        ns = m.face_normals.get(fi, [n] * len(ps))
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(nn, LIGHT)))
            for p, nn in zip(ps, ns)
        ]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, math.floor(min(p[1] for p in (a, b, c)))),
                min(256, math.ceil(max(p[1] for p in (a, b, c))) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(p[0] for p in (a, b, c)))),
                    min(128, math.ceil(max(p[0] for p in (a, b, c))) + 1),
                ):
                    aa = (
                        (b[1] - c[1]) * (x + 0.5 - c[0])
                        + (c[0] - b[0]) * (y + 0.5 - c[1])
                    ) / den
                    bb = (
                        (c[1] - a[1]) * (x + 0.5 - c[0])
                        + (a[0] - c[0]) * (y + 0.5 - c[1])
                    ) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < -1e-8:
                        continue
                    z = aa * a[2] + bb * b[2] + cc * c[2]
                    idx = y * 128 + x
                    if z > depth[idx]:
                        depth[idx] = z
                        shades[idx] = aa * a[3] + bb * b[3] + cc * c[3]
                        labels[idx] = key
    return labels, shades


COLORS = {
    "concrete": (172, 172, 159),
    "concrete_top": (116, 110, 98),
    "rust": (66, 53, 37),
    "rust_upper": (100, 92, 79),
    "rim": (95, 87, 69),
    "inside": (12, 10, 7),
}


def materials(images, src, m):
    if PREFIX + "field_concrete" in images:
        return
    labels, shades = raster(m)
    for kind, base in COLORS.items():
        images[PREFIX + "plain_" + kind] = Image.new("RGBA", (2, 2), base + (255,))
        seeds = {}
        queue = deque()
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            x, y = idx % 128, idx // 128
            c = src.getpixel((x, y))
            if c[3] < 220:
                continue
            if kind == "concrete_top" and 60 <= x <= 67 and y <= 168:
                continue
            # Inner darkness must come from finite bore depth, never a black mark on a wall.
            if kind == "rust" and y < 35:
                continue
            if kind == "rust_upper" and 29 <= y <= 34:
                continue
            if kind == "inside" and max(c[:3]) > 35:
                continue
            seeds[x, y] = tuple(min(255, round(v / shades[idx])) for v in c[:3]) + (
                255,
            )
            queue.append((x, y))
        original = list(seeds)
        if not seeds:
            images[PREFIX + "field_" + kind] = Image.new("RGBA", (1, 1), base + (255,))
            images[PREFIX + "field_" + kind].info.update(fallback=True, source_seeds=[])
            continue
        xs = [x for x, y in seeds]
        ys = [y for x, y in seeds]
        rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = x + dx, y + dy
                if (
                    rect[0] <= p[0] < rect[2]
                    and rect[1] <= p[1] < rect[3]
                    and p not in seeds
                ):
                    seeds[p] = seeds[x, y]
                    queue.append(p)
        tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
        tex.putdata(
            [
                seeds[x, y]
                for y in range(rect[1], rect[3])
                for x in range(rect[0], rect[2])
            ]
        )
        tex.info.update(rect=rect, source_seeds=original, fallback=False)
        images[PREFIX + "field_" + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    src = Image.new("RGBA", (128, 256))
    src.paste(image, (values[4], values[5]))
    m = geometry()
    materials(images, src, m)
    out = Mesh()
    for fi, (ps, kind, uv) in enumerate(m.faces):
        key = PREFIX + "field_" + kind
        sample = ps
        if dot(normal(ps), CAM) <= 0 and kind == "concrete":
            sample = [(2 * CX - x, 2 * CY - y, z) for x, y, z in ps]
        elif dot(normal(ps), CAM) <= 0 and kind in {"rust", "rust_upper"}:
            if fi < m.parts["trunk"][1]:
                a = (PC, PC, TOP - 0.055)
                b = JOINT
            else:
                part = next(
                    v for v in m.parts["arms"] if v["faces"][0] <= fi < v["faces"][1]
                )
                a = part["start"]
                b = part["tip"]
            axis = unit(sub(b, a))
            sample = []
            for p in ps:
                t = dot(sub(p, a), axis)
                center = tuple(a[j] + t * axis[j] for j in range(3))
                sample.append(tuple(2 * center[j] - p[j] for j in range(3)))
        if (
            kind in {"concrete", "rust", "rust_upper"} or dot(normal(ps), CAM) > 0
        ) and not images[key].info.get("fallback"):
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1))),
                )
                for p in sample
            ]
        else:
            key = PREFIX + "plain_" + kind
            uv = [(0.5, 0.5)] * len(ps)
        out.face(ps, key, uv, m.face_normals.get(fi, [normal(ps)] * len(ps)))
    return (
        out,
        "Rusted forked hollow-tip metal security pillar embedded in source-weathered tapered concrete footing; no adjacent panels",
    )
