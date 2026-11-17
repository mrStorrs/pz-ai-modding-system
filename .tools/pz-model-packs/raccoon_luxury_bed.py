"""Luxury storage platform bed, built as a whole assembly before cell partition."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv
from rocco_bathroom import superellipse, connect

NAMES = {f"shisan_furniture_1_{i}" for i in range(8)}


def finish(images, source_art):
    key = "raccoon_luxury_bed_source_oak"
    if key in images:
        return key
    if source_art:
        canvas = Image.new("RGBA", (512, 400))
        for n in sorted(NAMES):
            if int(n.rsplit("_", 1)[1]) < 4:
                continue
            values, im = source_art[n]
            gx, gy = {4: (0, 1), 5: (0, 0), 6: (1, 1), 7: (1, 0)}[
                int(n.rsplit("_", 1)[1])
            ]
            canvas.alpha_composite(
                im, (192 + 64 * (gx - gy) + values[4], 32 * (gx + gy) + values[5])
            )
        tex = canvas.transform(
            (192, 24),
            Image.Transform.QUAD,
            (258, 129, 258, 134, 377, 193, 377, 188),
            Image.Resampling.BICUBIC,
        )
        opaque = Image.new("RGBA", tex.size, (116, 92, 62, 255))
        opaque.alpha_composite(tex)
        tex = opaque
        images[key] = tex.transpose(Image.Transpose.ROTATE_90)
    else:
        key = material(images, "raccoon_luxury_bed_oak", (116, 92, 62))
    return key


def cushion(m, x, y, z, w, d, h, key, tilt=0):
    part = Mesh()
    rings = [
        superellipse(w * f / 2, d * f / 2, z + hz, cx=x, cy=y, power=0.34, count=20)
        for f, hz in (
            (0.10, 0),
            (0.70, h * 0.10),
            (0.98, h * 0.35),
            (1, h * 0.50),
            (0.90, h * 0.80),
            (0.55, h * 0.97),
            (0.08, h * 1.02),
        )
    ]
    part.face(rings[0][::-1], key)
    for a, b in zip(rings, rings[1:]):
        connect(part, a, b, key)
    part.face(rings[-1], key)
    if tilt:
        c, s = math.cos(tilt), math.sin(tilt)
        part.faces = [
            (
                [
                    (
                        px,
                        y + (py - y) * c - (pz - z) * s,
                        z + (py - y) * s + (pz - z) * c,
                    )
                    for px, py, pz in ps
                ],
                mat,
                uv,
            )
            for ps, mat, uv in part.faces
        ]
    m.add(part)


def pillow(m, x, y, z, w, d, h, key, tilt=0):
    if w > 1:
        return cushion(m, x, y, z, w, d, h, key, tilt)
    if key.endswith("_ivory"):
        key = "raccoon_luxury_bed_pillow_linen"

    def point(i, j, upper):
        u, v = i / 8 * 2 - 1, j / 8 * 2 - 1
        dome = (max(0, 1 - u * u) * max(0, 1 - v * v)) ** 0.55
        crease = (
            0.035
            * dome
            * math.sin((u - v) * 16)
            * math.exp(-(((abs(u + v) - 1.35) / 0.22) ** 2))
        )
        zz = h * (0.28 + (0.72 * dome + crease if upper else -0.25 * dome))
        px = x + u * w * 0.5
        py = y + v * d * 0.5
        pz = z + zz
        c, s = math.cos(tilt), math.sin(tilt)
        return (px, y + (py - y) * c - (pz - z) * s, z + (py - y) * s + (pz - z) * c)

    for upper in (False, True):
        for j in range(8):
            for i in range(8):
                ids = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if not upper:
                    ids.reverse()
                points = [point(a, b, upper) for a, b in ids]
                uv = [(a / 8, b / 8) for a, b in ids]
                m.face(points[:3], key, uv[:3])
                m.face([points[0], points[2], points[3]], key, [uv[0], uv[2], uv[3]])


def duvet(m, key):
    xs = [-0.48, -0.41, -0.20, 0.12, 0.48, 0.82, 1.15, 1.41, 1.48]
    ys = [-0.32, -0.18, 0.10, 0.40, 0.65, 0.92, 1.15, 1.37, 1.52]

    def vertex(i, j):
        x, y = xs[i], ys[j]
        drop = 0.21 if i in (0, len(xs) - 1) else 0.02 if i in (1, len(xs) - 2) else 0
        if j == len(ys) - 1:
            drop += 0.12
        wave = 0.012 * math.sin(i * 2.9 + j * 1.7) + 0.014 * math.sin(j * 3.4 + i * 0.8)
        return x, y, 0.635 - drop + wave

    top = [[vertex(i, j) for i in range(len(xs))] for j in range(len(ys))]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]
            m.face([a, b, c], key)
            m.face([a, c, d], key)
    ring = (
        top[0]
        + [r[-1] for r in top[1:]]
        + top[-1][-2::-1]
        + [r[0] for r in top[-2:0:-1]]
    )
    under = [(x, y, z - 0.022) for x, y, z in ring]
    connect(m, under, ring, key)
    m.face(under[::-1], key)
    return xs, ys, top


def whole(images, source_art):
    m = Mesh()
    wood = finish(images, source_art)
    pillow_key = "raccoon_luxury_bed_pillow_linen"
    if pillow_key not in images:
        canvas = Image.new("RGBA", (512, 400))
        for index, (gx, gy) in {4: (0, 1), 5: (0, 0), 6: (1, 1), 7: (1, 0)}.items():
            values, pixels = source_art[f"shisan_furniture_1_{index}"]
            canvas.alpha_composite(
                pixels, (192 + 64 * (gx - gy) + values[4], 32 * (gx + gy) + values[5])
            )
        images[pillow_key] = canvas.crop((258, 187, 275, 204)).resize(
            (64, 64), Image.Resampling.BICUBIC
        )
        images[pillow_key].putalpha(255)
    white = material(images, "raccoon_luxury_bed_ivory", (222, 223, 215))
    edge = material(images, "raccoon_luxury_bed_linen_edge", (193, 195, 185))
    dark = material(images, "raccoon_luxury_bed_runner", (48, 47, 40))
    paper = material(images, "raccoon_luxury_bed_book_pages", (193, 192, 177))
    shadow = material(images, "raccoon_luxury_bed_cubby_inside", (76, 61, 42))
    # The platform's open bays are bounded by real decks and dividers.
    m.box(-0.48, 1.48, -0.48, 1.48, 0, 0.055, wood)
    m.box(-0.48, 1.48, -0.48, 1.48, 0.285, 0.33, wood)
    m.box(-0.34, 1.34, -0.34, 1.34, 0.055, 0.285, shadow)
    for x in (-0.48, 1.435):
        for y in (-0.48, 0.02, 0.52, 1.02, 1.435):
            m.box(x, x + 0.045, y, y + 0.045, 0.055, 0.285, wood)
    for y in (-0.48, 1.435):
        for x in (-0.48, 0.02, 0.52, 1.02, 1.435):
            m.box(x, x + 0.045, y, y + 0.045, 0.055, 0.285, wood)
    for j in range(4):
        x = -0.21 + j * 0.49
        for k in range(2 + j % 2):
            m.box(
                x - 0.17,
                x + 0.17,
                1.345,
                1.465,
                0.068 + k * 0.043,
                0.104 + k * 0.043,
                white if k % 2 else paper,
            )
        y = -0.21 + j * 0.49
        for side in (-1, 1):
            cx = -0.39 if side < 0 else 1.39
            for k in range(2):
                m.box(
                    cx - 0.068,
                    cx + 0.068,
                    y - 0.17,
                    y + 0.17,
                    0.07 + k * 0.065,
                    0.119 + k * 0.065,
                    edge if k else white,
                )
    m.box(-0.48, 1.48, -0.49, -0.435, 0.06, 1.33, wood)
    cushion(m, 0.5, 0.50, 0.33, 1.89, 1.88, 0.22, white)
    xs, ys, top = duvet(m, white)
    # Runner follows the blanket crown and drops over each side.
    profile = [
        (-0.49, 0.445),
        (-0.42, 0.674),
        (-0.20, 0.685),
        (0.12, 0.682),
        (0.48, 0.683),
        (0.82, 0.681),
        (1.15, 0.685),
        (1.42, 0.67),
        (1.49, 0.44),
    ]
    rings = []
    for yy in (0.67, 1.04):
        rings.append([(x, yy, z) for x, z in profile])
    for i in range(len(profile) - 1):
        a, b = rings[0][i], rings[0][i + 1]
        c, d = rings[1][i + 1], rings[1][i]
        m.face([a, b, c], dark)
        m.face([a, c, d], dark)
        m.face([(px, py, pz - 0.012) for px, py, pz in [d, c, b, a]], dark)
    for a, b in zip(rings[0], rings[0][1:]):
        m.face([a, (a[0], a[1], a[2] - 0.012), (b[0], b[1], b[2] - 0.012), b], dark)
    for a, b in zip(rings[1], rings[1][1:]):
        m.face([b, (b[0], b[1], b[2] - 0.012), (a[0], a[1], a[2] - 0.012), a], dark)
    for i in (0, len(profile) - 1):
        a, b = rings[0][i], rings[1][i]
        ps = [a, b, (b[0], b[1], b[2] - 0.012), (a[0], a[1], a[2] - 0.012)]
        m.face(ps if i == 0 else ps[::-1], dark)
    # Layered pillow volumes retain the source's white edging and dark upright pair.
    for x in (-0.14, 1.14):
        pillow(m, x, -0.16, 0.64, 0.60, 0.40, 0.15, white)
        pillow(m, x, -0.19, 0.77, 0.57, 0.34, 0.14, white)
    for x in (0.18, 0.81):
        pillow(m, x, -0.27, 0.95, 0.64, 0.62, 0.17, white, -1.05)
        pillow(m, x, -0.253, 0.960, 0.59, 0.57, 0.18, dark, -1.05)
    for x in (0.24, 0.78):
        pillow(m, x, 0.04, 0.82, 0.60, 0.55, 0.16, white, -0.75)
    for key in (wood, white, edge, dark, paper, shadow):
        planar_uv(m, key, 0.3)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    local = dict(props)
    local["_GridCells"] = ((0, 0), (0, 1), (1, 0), (1, 1))
    source = whole(images, source_art)
    triangles = Mesh()
    for ps, mat, uv in source.faces:
        for j in range(1, len(ps) - 1):
            points = [ps[0], ps[j], ps[j + 1]]
            tex = [uv[0], uv[j], uv[j + 1]]
            a = [points[1][k] - points[0][k] for k in range(3)]
            b = [points[2][k] - points[0][k] for k in range(3)]
            cross = [
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            ]
            if sum(c * c for c in cross) > 1e-12:
                triangles.face(points, mat, tex)
    return (
        orient(triangles, local),
        "Luxury source storage platform bed: open bays, linens, layered cushions and draped runner",
    )
