"""Offline two-cell Luxury Wardrobe3 model; source-derived finishes."""

import math
from PIL import Image
from model_geometry import Mesh
from silhouette_volume import panel
from PIL import ImageFilter
from begonia_furniture import orient

NAMES = {f"shisan_furniture_1_{i}" for i in (38, 39, 46, 47)}
PREFIX = "raccoon_wardrobe3_"


def tex(images, key, rgb, source=None, crop=None):
    key = PREFIX + key
    if key not in images:
        images[key] = (
            source.crop(crop).resize((64, 128))
            if source is not None
            else Image.new("RGBA", (8, 8), rgb + (255,))
        )
        images[key].putalpha(255)
    return key


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        axis = max(range(3), key=lambda j: abs(normal[j]))
        uaxis, vaxis = (0, 1) if axis == 2 else (1, 2) if axis == 0 else (0, 2)
        lo = min(p[uaxis] for p in ps)
        span = max(p[uaxis] for p in ps) - lo
        bottom = min(p[vaxis] for p in ps)
        height = max(p[vaxis] for p in ps) - bottom
        m.faces[i] = (
            ps,
            k,
            [((p[uaxis] - lo) / span, 1 - (p[vaxis] - bottom) / height) for p in ps],
        )


def loft(m, rings, key, caps=True):
    if caps:
        for ring, reverse in [(rings[0], True), (rings[-1], False)]:
            center = tuple(sum(p[j] for p in ring) / len(ring) for j in range(3))
            for i, p in enumerate(ring):
                pts = [center, p, ring[(i + 1) % len(ring)]]
                m.face(pts[::-1] if reverse else pts, key)
    n = len(rings[0])
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            q = (i + 1) % n
            m.face(
                [a[i], a[q], b[q], b[i]],
                key,
                [
                    (i / n, 1 - j / (len(rings) - 1)),
                    (q / n, 1 - j / (len(rings) - 1)),
                    (q / n, 1 - (j + 1) / (len(rings) - 1)),
                    (i / n, 1 - (j + 1) / (len(rings) - 1)),
                ],
            )


def curtain(m, left, key, gold):
    # Vary the free edge from broad upper drape to a gathered waist and flared hem.
    specs = [
        (0.02, 0.32),
        (0.12, 0.27),
        (0.58, 0.15),
        (0.79, 0.13),
        (1.02, 0.32),
        (1.38, 0.44),
        (1.76, 0.49),
    ]
    rings = []
    for z, width in specs:
        x0 = -0.43 if left else 1.43 - width
        front = []
        for i in range(13):
            u = i / 12
            front.append(
                (x0 + u * width, 0.411 + 0.025 * math.cos(u * math.tau * 5), z)
            )
        rings.append(
            list(reversed(front + [(x, y - 0.025, z) for x, y, z in reversed(front)]))
        )
    loft(m, rings, key, False)
    for ring, reverse in [(rings[0], True), (rings[-1], False)]:
        for i in range(12):
            pts = [ring[i], ring[i + 1], ring[24 - i], ring[25 - i]]
            m.face(pts[::-1] if reverse else pts, key)
    x = -0.365 if left else 1.365
    m.segment((x - 0.075, 0.45, 0.79), (x + 0.075, 0.45, 0.79), 0.012, gold, 6)


def whole(images, source_art):
    s39 = source_art["shisan_furniture_1_39"][1]
    s38 = source_art["shisan_furniture_1_38"][1]
    marble = tex(images, "ivory", (190, 185, 167), s39, (83, 88, 103, 158))
    roof = tex(images, "roof", (210, 210, 207), s39, (52, 29, 70, 42))
    cloth = tex(images, "damask", (192, 194, 187), s38, (27, 61, 39, 94))
    silk = tex(images, "silk", (159, 106, 131), s39, (12, 91, 27, 137))
    gold = tex(images, "gold", (167, 137, 61))
    dark = tex(images, "interior", (104, 92, 70))
    rose = tex(images, "lace", (219, 174, 194))
    ivory = tex(images, "edge", (207, 202, 184))
    m = Mesh()
    box(m, -0.43, 1.43, -0.31, -0.255, 0.02, 1.79, ivory)
    for x in (-0.43, 1.365):
        box(m, x, x + 0.065, -0.255, 0.40, 0.02, 1.79, marble)
    box(m, -0.43, 1.43, -0.255, 0.40, 0.015, 0.09, marble)
    box(m, -0.37, 1.37, -0.255, -0.24, 0.10, 1.76, dark)
    for x in (-0.4, 1.4):
        for y in (-0.27, 0.35):
            box(m, x - 0.028, x + 0.028, y - 0.028, y + 0.028, 0, 0.025, gold)
    m.segment((-0.36, 0.02, 1.65), (1.36, 0.02, 1.65), 0.012, gold, 8)
    # Dresses retain finite closed cross-sections instead of a flat clothing photograph.
    for x in (0.11, 0.48, 0.86):
        rings = []
        for z, w, d in [
            (0.10, 0.20, 0.12),
            (0.17, 0.19, 0.105),
            (0.76, 0.105, 0.07),
            (1.27, 0.115, 0.06),
            (1.39, 0.14, 0.055),
            (1.48, 0.105, 0.04),
        ]:
            rings.append(
                [
                    (
                        x
                        + w
                        * (1 + 0.08 * math.cos(i * math.tau * 5 / 20))
                        * math.cos(i * math.tau / 20),
                        0.08
                        + d
                        * (1 + 0.08 * math.cos(i * math.tau * 5 / 20))
                        * math.sin(i * math.tau / 20),
                        z,
                    )
                    for i in range(20)
                ]
            )
        loft(m, rings, silk)
        collar = Mesh()
        collar.torus(0, 0, 0, 0.105, 0.008, rose, 20, 4)
        for points, mat, uv in collar.faces:
            m.face(
                [(px + x, py * 0.4 + 0.08, pz + 1.475) for px, py, pz in points],
                mat,
                uv,
            )

        trim = []
        for z, w, d in [(0.095, 0.205, 0.125), (0.15, 0.196, 0.114)]:
            trim.append(
                [
                    (
                        x
                        + w
                        * (1 + 0.06 * math.cos(i * math.tau * 5 / 20))
                        * math.cos(i * math.tau / 20),
                        0.08 + d * math.sin(i * math.tau / 20),
                        z + 0.012 * math.sin(i * math.tau * 5 / 20),
                    )
                    for i in range(20)
                ]
            )
        loft(m, trim, rose)
        m.segment((x - 0.12, 0.08, 1.48), (x, 0.08, 1.59), 0.009, gold, 6)
        m.segment((x, 0.08, 1.59), (x + 0.12, 0.08, 1.48), 0.009, gold, 6)
        m.segment((x, 0.08, 1.59), (x, 0.02, 1.65), 0.008, gold, 6)
    curtain(m, True, cloth, gold)
    curtain(m, False, cloth, gold)
    box(m, -0.48, 1.48, -0.36, 0.44, 1.76, 1.81, gold)
    box(m, -0.47, 1.47, -0.35, 0.43, 1.81, 1.86, ivory)
    # The canopy rises gently toward a central ornate crest.
    for i in range(24):
        a = -0.49 + 1.98 * i / 24
        b = -0.49 + 1.98 * (i + 1) / 24
        za = 1.87 + 0.13 * math.sin(math.pi * i / 24) ** 2
        zb = 1.87 + 0.13 * math.sin(math.pi * (i + 1) / 24) ** 2
        ps = [(a, -0.37, za), (b, -0.37, zb), (b, 0.46, zb), (a, 0.46, za)]
        m.face(
            ps, roof, [(i / 24, 0), ((i + 1) / 24, 0), ((i + 1) / 24, 1), (i / 24, 1)]
        )
        m.face(
            [
                (a, -0.37, za - 0.04),
                (a, 0.46, za - 0.04),
                (b, 0.46, zb - 0.04),
                (b, -0.37, zb - 0.04),
            ],
            ivory,
        )
        for y, rev in [(-0.37, False), (0.46, True)]:
            fascia = [(a, y, 1.81), (b, y, 1.81), (b, y, zb - 0.04), (a, y, za - 0.04)]
            m.face(
                fascia[::-1] if rev else fascia, ivory, [(0, 1), (1, 1), (1, 0), (0, 0)]
            )
            p = [(a, y, za - 0.04), (b, y, zb - 0.04), (b, y, zb), (a, y, za)]
            m.face(p[::-1] if rev else p, gold)
    for x, z in [(-0.49, 1.87), (1.49, 1.87)]:
        box(m, x - 0.001, x + 0.001, -0.37, 0.46, z - 0.04, z, gold)
    crest_key = PREFIX + "source_crest"
    if crest_key not in images:
        art = Image.new("RGBA", (256, 320))
        for index, gx in ((38, 0), (39, 1)):
            values, pixels = source_art[f"shisan_furniture_1_{index}"]
            art.alpha_composite(pixels, (values[4] + 64 * gx, values[5] + 32 * gx))
        crest = Image.new("RGBA", art.size)
        mask = Image.new("L", art.size)
        for py in range(75, 150):
            for px in range(30, 140):
                x = (px - 64) / 64 + 0.475
                z = (224 + 32 * (x + 0.475) - py) / 78.383666
                r, g, b, a = art.getpixel((px, py))
                if (
                    0.05 < x < 1.15
                    and 1.83 < z < 2.2
                    and a > 150
                    and r > g * 1.06
                    and g > b * 1.25
                    and g > 80
                ):
                    mask.putpixel((px, py), 255)
        mask = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
        remaining = {
            (x, y)
            for y in range(mask.height)
            for x in range(mask.width)
            if mask.getpixel((x, y))
        }
        while remaining:
            seed = remaining.pop()
            group = {seed}
            stack = [seed]
            while stack:
                x, y = stack.pop()
                for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        group.add(neighbor)
                        stack.append(neighbor)
            if len(group) < 12:
                for point in group:
                    mask.putpixel(point, 0)

        crest.paste(art, (0, 0))
        crest.putalpha(mask)
        images[crest_key] = crest
    relief, _, _, _ = panel(
        crest_key,
        [0, 0, 256, 320, 0, 0, 128, 256],
        images[crest_key],
        tex(images, "crest_edge", (167, 137, 61)),
        0.018,
        (1, 0),
        0.475,
    )
    m.add(relief)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Wardrobe3 requires all four original source art records")
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    return (
        orient(whole(images, source_art), p),
        "Ornate ivory/gold open wardrobe with gathered damask curtains and three pink dresses",
    )
