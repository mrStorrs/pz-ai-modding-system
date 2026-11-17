"""Tabletop wooden square-rigged ship with lofted hull, billowing sails and rigging."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_furniture_4_27", "shisan_furniture_4_28"}


def mat(images, name, rgb):
    key = "model_ship1_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def texture(images, art):
    if "model_ship1_source_wood" in images:
        return
    v, im = art["shisan_furniture_4_27"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    # Tiny opaque finish samples avoid baking masts, rigging or hull silhouette into surfaces.
    for kind, area in (("wood", (45, 213, 99, 240)), ("linen", (44, 171, 86, 214))):
        options = []
        for y in range(area[1], area[3] - 3):
            for x in range(area[0], area[2] - 3):
                ps = [
                    c.getpixel((x + dx, y + dy)) for dy in range(3) for dx in range(3)
                ]
                if min(p[3] for p in ps) < 240:
                    continue
                if kind == "wood":
                    valid = all(
                        70 < p[0] < 225 and p[0] > p[1] * 1.06 and p[1] > p[2] * 1.10
                        for p in ps
                    )
                else:
                    valid = all(
                        125 < p[0] < 235 and abs(p[0] - p[1]) < 25 and p[1] >= p[2]
                        for p in ps
                    )
                if not valid:
                    continue
                mean = [sum(p[i] for p in ps) / len(ps) for i in range(3)]
                variance = sum(sum((p[i] - mean[i]) ** 2 for i in range(3)) for p in ps)
                options.append((variance, x, y))
        if not options:
            raise ValueError("No opaque source " + kind + " finish")
        _, x, y = min(options)
        p = c.crop((x, y, x + 3, y + 3)).resize((48, 48), Image.Resampling.BICUBIC)
        p.putalpha(255)
        if kind == "linen":
            p = p.point(lambda q: min(255, round(q * 1.15 + 18)))
            p.putalpha(255)
            d = ImageDraw.Draw(p)
            for xx in (12, 24, 36):
                d.line((xx, 0, xx, 47), fill=(180, 181, 161, 255), width=1)
        images["model_ship1_source_" + kind] = p


def sail(m, y, top, width, height, key):
    fronts = []
    backs = []
    nx, nz = 6, 4
    for j in range(nz + 1):
        v = j / nz
        row = []
        back = []
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * width * (1 - 0.12 * v)
            yy = y + 0.105 * math.sin(math.pi * u) * math.sin(math.pi * v)
            z = top - height * v - 0.035 * math.sin(math.pi * u) * v
            row.append((x, yy + 0.0015, z))
            back.append((x, yy - 0.0015, z))
        fronts.append(row)
        backs.append(back)
    for j in range(nz):
        for i in range(nx):
            uv = [
                (i / nx, j / nz),
                ((i + 1) / nx, j / nz),
                ((i + 1) / nx, (j + 1) / nz),
                (i / nx, (j + 1) / nz),
            ]
            # Left-to-right then downward gives the cloth's +Y side.
            m.face(
                [
                    fronts[j][i],
                    fronts[j][i + 1],
                    fronts[j + 1][i + 1],
                    fronts[j + 1][i],
                ],
                key,
                uv,
            )
            m.face(
                [backs[j + 1][i], backs[j + 1][i + 1], backs[j][i + 1], backs[j][i]],
                key,
                uv[::-1],
            )
    perimeter = (
        [(0, i) for i in range(nx + 1)]
        + [(j, nx) for j in range(1, nz + 1)]
        + [(nz, i) for i in range(nx - 1, -1, -1)]
        + [(j, 0) for j in range(nz - 1, 0, -1)]
    )
    for n, (j, i) in enumerate(perimeter):
        jj, ii = perimeter[(n + 1) % len(perimeter)]
        m.face(
            [fronts[j][i], backs[j][i], backs[jj][ii], fronts[jj][ii]],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def triangle_sail(m, x0, x1, points, key):
    # Y/Z polygon runs counterclockwise when viewed from +X.
    a = [(x0, y, z) for y, z in points]
    b = [(x1, y, z) for y, z in points]
    m.face(a[::-1], key, [(0, 1), (1, 1), (0.5, 0)])
    m.face(b, key, [(0.5, 0), (1, 1), (0, 1)])
    for i in range(3):
        j = (i + 1) % 3
        m.face([a[i], a[j], b[j], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Model ship needs original wood and linen finishes")
    texture(images, source_art)
    m = Mesh()
    wood = "model_ship1_source_wood"
    linen = "model_ship1_source_linen"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "spar": (127, 92, 45),
            "gold": (152, 124, 68),
            "wale": (109, 118, 111),
            "rope": (113, 104, 79),
            "dark": (61, 45, 25),
            "lantern": (221, 207, 69),
        }.items()
    }
    sections = [
        (-0.50, 0.115, 0.12, 0.34),
        (-0.38, 0.175, 0.040, 0.29),
        (-0.15, 0.200, 0, 0.26),
        (0.15, 0.190, 0, 0.25),
        (0.43, 0.130, 0.090, 0.26),
        (0.64, 0.012, 0.18, 0.29),
    ]
    rings = []
    for y, w, low, top in sections:
        ring = [
            (-w, y, top),
            (-w * 0.65, y, low + 0.032),
            (0, y, low),
            (w * 0.65, y, low + 0.032),
            (w, y, top),
        ]
        rings.append(ring[::-1])
    m.face(rings[0][::-1], wood)
    m.face(rings[-1], wood)
    for a, b in zip(rings, rings[1:]):
        for i in range(5):
            j = (i + 1) % 5
            m.face([a[i], a[j], b[j], b[i]], wood, [(0, 1), (1, 1), (1, 0), (0, 0)])
    # Two visible wales and an upper rail follow both actual hull sides.
    for sign in (-1, 1):
        for inset, key in ((0.050, c["gold"]), (0.090, c["wale"])):

            def width(section):
                y, w, low, top = section
                z = top - inset
                return (
                    w * (0.65 + 0.35 * (z - low - 0.032) / (top - low - 0.032))
                    if z >= low + 0.032
                    else w * 0.65 * (z - low) / 0.032
                )

            radius = 0.005 if key == c["gold"] else 0.012
            for a, b in zip(sections, sections[1:]):
                m.segment(
                    (sign * width(a), a[0], a[3] - inset),
                    (sign * width(b), b[0], b[3] - inset),
                    radius,
                    key,
                    4,
                )
        for a, b in zip(sections, sections[1:]):
            m.segment(
                (sign * a[1], a[0], a[3] + 0.025),
                (sign * b[1], b[0], b[3] + 0.025),
                0.004,
                c["gold"],
                4,
            )
        for y, w, low, top in sections[:-1]:
            m.segment(
                (sign * w, y, top), (sign * w, y, top + 0.025), 0.003, c["spar"], 4
            )
    box(m, -0.108, 0.108, -0.47, -0.32, 0.294, 0.405, wood)
    box(m, -0.097, 0.097, -0.48, -0.35, 0.405, 0.457, wood)
    for z in (0.346, 0.401, 0.452):
        w = 0.11 if z < 0.405 else 0.099
        rear = -0.473 if z < 0.405 else -0.483
        front = -0.32 if z < 0.405 else -0.35
        m.segment((-w, rear, z), (w, rear, z), 0.004, c["gold"], 4)
        for sign in (-1, 1):
            m.segment((sign * w, rear, z), (sign * w, front, z), 0.004, c["gold"], 4)
    for x in (-0.065, 0, 0.065):
        box(m, x - 0.020, x + 0.020, -0.481, -0.478, 0.414, 0.443, c["dark"])
    for sign in (-1, 1):
        for y in (-0.435, -0.375):
            box(
                m,
                sign * 0.109 - 0.001,
                sign * 0.109 + 0.001,
                y - 0.017,
                y + 0.017,
                0.360,
                0.390,
                c["dark"],
            )
    box(m, -0.055, 0.055, -0.20, -0.08, 0.260, 0.289, c["dark"])
    box(m, -0.045, 0.045, 0.02, 0.13, 0.253, 0.280, wood)
    # Main and fore masts with three square canvas courses each.
    for y, h, levels in (
        (-0.11, 1.13, ((1.02, 0.30, 0.18), (0.82, 0.41, 0.20), (0.59, 0.47, 0.22))),
        (0.25, 0.99, ((0.90, 0.27, 0.16), (0.71, 0.37, 0.18), (0.50, 0.43, 0.20))),
    ):
        m.frustum(0, y, 0.25, 0.009, 0.004, h - 0.25, c["spar"], 6)
        for z, w, hh in levels:
            sail(m, y, z, w, hh, linen)
            m.segment((-w * 0.53, y, z), (w * 0.53, y, z), 0.004, c["spar"], 5)
        for sign in (-1, 1):
            for offset in (-0.06, 0.06):
                m.segment(
                    (sign * 0.18, y + offset, 0.27),
                    (0, y, h - 0.07),
                    0.0015,
                    c["rope"],
                    3,
                )
        for sign in (-1, 1):
            for level in range(1, 7):
                f = level / 8
                x = sign * 0.18 * (1 - f)
                z = 0.27 + (h - 0.34) * f
                m.segment(
                    (x, y - 0.06 * (1 - f), z),
                    (x, y + 0.06 * (1 - f), z),
                    0.0013,
                    c["rope"],
                    3,
                )
        m.segment((0, y, h), (0, 0.64, 0.29), 0.0014, c["rope"], 3)
        # Small cream pennant streams aft.
        triangle_sail(
            m,
            -0.001,
            0.001,
            [(y, h - 0.015), (y - 0.16, h + 0.012), (y - 0.04, h - 0.050)],
            linen,
        )
    # Aft pole and lateen canvas, plus two fine triangular bow sails.
    m.frustum(0, -0.40, 0.34, 0.007, 0.003, 0.67, c["spar"], 5)
    m.segment((0, -0.40, 0.99), (0, -0.66, 0.78), 0.0035, c["spar"], 4)
    triangle_sail(
        m, -0.003, 0.003, [(-0.64, 0.77), (-0.40, 0.52), (-0.40, 0.96)], linen
    )
    m.segment((0, 0.48, 0.26), (0, 0.88, 0.30), 0.006, c["spar"], 5)
    triangle_sail(m, -0.006, 0.001, [(0.31, 0.73), (0.80, 0.30), (0.67, 0.31)], linen)
    triangle_sail(m, 0.012, 0.018, [(0.40, 0.67), (0.77, 0.32), (0.63, 0.33)], linen)
    m.segment((0, 0.88, 0.30), (0, 0.25, 0.97), 0.0016, c["rope"], 3)
    for a, b in (
        ((0, 0.25, 0.99), (0, 0.31, 0.73)),
        ((0, 0.67, 0.28), (0, 0.67, 0.31)),
        ((0, 0.25, 0.95), (0, 0.40, 0.67)),
        ((0, 0.63, 0.275), (0, 0.63, 0.33)),
    ):
        m.segment(a, b, 0.0014, c["rope"], 3)
    m.segment((0, -0.11, 1.12), (0, -0.58, 0.35), 0.0015, c["rope"], 3)
    # Tiny source yellow lanterns remain attached to their spars.
    m.segment((0, -0.59, 0.84), (0, -0.59, 0.71), 0.002, c["rope"], 3)
    m.frustum(0, -0.59, 0.68, 0.010, 0.010, 0.032, c["lantern"], 6)
    m.segment((0, 0.78, 0.295), (0, 0.78, 0.245), 0.002, c["rope"], 3)
    m.frustum(0, 0.78, 0.22, 0.009, 0.009, 0.025, c["lantern"], 6)
    rotation = {"S": 0, "E": 270}[props["Facing"]]
    m = m.transformed(rotation)
    left, top, right, bottom = image.getbbox()
    left += values[4]
    right += values[4] - 1
    top += values[5]
    bottom += values[5] - 1
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    radial = (right - left) / (max(xs) - min(xs))
    lo, hi = 0.5, 1.5
    for _ in range(24):
        vertical = (lo + hi) / 2
        ys = [
            224 + 32 * (x + y) * radial - 78.383666 * z * vertical for x, y, z in points
        ]
        if max(ys) - min(ys) < bottom - top:
            lo = vertical
        else:
            hi = vertical
    vertical = (lo + hi) / 2
    m.faces = [
        ([(x * radial, y * radial, z * vertical) for x, y, z in ps], k, u)
        for ps, k, u in m.faces
    ]
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    ys = [224 + 32 * (x + y) - 78.383666 * z for x, y, z in points]
    difference = ((left + right) - (min(xs) + max(xs))) / 128
    total = (bottom - max(ys)) / 32
    m = m.transformed(dx=(total + difference) / 2, dy=(total - difference) / 2)
    return (
        m,
        "Tabletop wooden square-rigged model ship with shaped planked hull, raised stern, six billowing square sails, lateen/jibs, masts, rigging, bowsprit and lanterns",
    )
