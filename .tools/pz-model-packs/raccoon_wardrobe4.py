"""Reference-shaped ivory wardrobe, generated offline with real open storage."""

import math
from model_geometry import Mesh
from begonia_furniture import orient
from PIL import Image

NAMES = {f"shisan_furniture_1_{i}" for i in range(104, 108)}


def box(m, bounds, mat):
    start = len(m.faces)
    m.box(*bounds, mat)
    for i in range(start, len(m.faces)):
        ps, k, _ = m.faces[i]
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


def solid(images, key, rgb):
    key = "raccoon_wardrobe4_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def textures(images, source_art):
    ivory = solid(images, "ivory", (216, 213, 199))
    marble = "raccoon_wardrobe4_marble"
    pattern = "raccoon_wardrobe4_pattern"
    if marble not in images:
        v, im = source_art["shisan_furniture_1_105"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(im, (v[4], v[5]))
        images[marble] = canvas.crop((88, 88, 104, 182)).resize((32, 128))
        images[marble].putalpha(255)
        images[pattern] = canvas.crop((21, 85, 29, 125)).resize((32, 96))
        images[pattern].putalpha(255)
        v, im = source_art["shisan_furniture_1_106"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        images["raccoon_wardrobe4_floral"] = canvas.crop((103, 64, 113, 123)).resize(
            (32, 128)
        )
        images["raccoon_wardrobe4_floral"].putalpha(255)
    return ivory, marble, pattern


def garment(m, x, width, top, bottom, col):
    start = len(m.faces)
    # A shallow closed, creased cloth shell preserves volume in side/rear views.
    rows = []
    for z, w, y in (
        (bottom, width * 0.92, 0.13),
        (bottom + 0.12, width, 0.12),
        (top - 0.17, width * 0.73, 0.12),
        (top, width * 0.20, 0.10),
    ):
        rows.append(
            [
                (x - w / 2, y - 0.034, z),
                (x + w / 2, y - 0.034, z),
                (x + w / 2, y + 0.034, z),
                (x - w / 2, y + 0.034, z),
            ]
        )
    m.face(rows[0][::-1], col, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.face(rows[-1], col, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for ri, (a, b) in enumerate(zip(rows, rows[1:])):
        for j in range(4):
            k = (j + 1) % 4
            m.face(
                (a[j], a[k], b[k], b[j]),
                col,
                [
                    (j % 2, 1 - (a[j][2] - bottom) / (top - bottom)),
                    (k % 2, 1 - (a[j][2] - bottom) / (top - bottom)),
                    (k % 2, 1 - (b[j][2] - bottom) / (top - bottom)),
                    (j % 2, 1 - (b[j][2] - bottom) / (top - bottom)),
                ],
            )
    for sign in (-1, 1):
        m.segment(
            (x + sign * width * 0.27, 0.115, top - 0.10),
            (x + sign * width * 0.67, 0.12, top - 0.47),
            width * 0.14,
            col,
            6,
        )

    depth = (
        0.18 if col.endswith("_pattern") else 0.13 if col.endswith("_floral") else 0.15
    )
    for i in range(start, len(m.faces)):
        points, key, uv = m.faces[i]
        m.faces[i] = ([(x, y + depth, z) for x, y, z in points], key, uv)


def whole(images, source_art, facing="S"):
    white, marble, pattern = textures(images, source_art)
    # Opposing source views expose different patterned garments.
    central_pattern = pattern if facing == "S" else "raccoon_wardrobe4_floral"
    side_pattern = "raccoon_wardrobe4_floral" if facing == "S" else pattern
    edge = solid(images, "edge", (183, 183, 173))
    gold = solid(images, "antique_gold", (151, 125, 65))
    linen = solid(images, "linen", (226, 218, 187))
    dark = solid(images, "interior_shadow", (138, 133, 111))
    brown = solid(images, "coat_brown", (91, 66, 41))
    cream = solid(images, "coat_cream", (224, 216, 186))
    blue = solid(images, "fold_blue", (65, 88, 87))
    purple = solid(images, "fold_purple", (125, 54, 91))
    steel = solid(images, "rail", (147, 143, 121))
    m = Mesh()
    x0, x1 = -0.44, 1.44
    y0, y1 = -0.43, 0.43
    for x in (x0 + 0.055, 0.20, 0.80, x1 - 0.055):
        for y in (y0 + 0.045, y1 - 0.045):
            m.frustum(x, y, 0, 0.022, 0.039, 0.23, white, 8)
            m.frustum(x, y, 0.20, 0.039, 0.05, 0.055, white, 8)
    box(m, (x0, x1, y0, y1, 0.245, 0.31), white)
    box(m, (x0 + 0.035, x1 - 0.035, y0, y0 + 0.047, 0.30, 2.55), linen)
    for a, b in ((x0, x0 + 0.065), (x1 - 0.065, x1)):
        box(m, (a, b, y0 + 0.047, y1, 0.31, 2.56), marble)
    box(m, (x0 + 0.05, x1 - 0.05, y0 + 0.04, y1 - 0.06, 0.64, 0.69), linen)
    box(m, (x0, x1, y0, y1, 2.51, 2.57), white)
    for z, w, d in ((2.57, 1.94, 0.91), (2.61, 1.90, 0.89), (2.65, 1.88, 0.86)):
        box(m, (0.5 - w / 2, 0.5 + w / 2, -d / 2, d / 2, z, z + 0.045), white)
    cap = [
        (-0.08, 2.71),
        (-0.04, 2.72),
        (0, 2.76),
        (0.04, 2.80),
        (0.10, 2.83),
        (0.90, 2.83),
        (0.96, 2.80),
        (1, 2.76),
        (1.04, 2.72),
        (1.08, 2.71),
    ]
    m.face(
        [
            (-0.08, y0 - 0.025, 2.675),
            (-0.08, y1 + 0.015, 2.675),
            (1.08, y1 + 0.015, 2.675),
            (1.08, y0 - 0.025, 2.675),
        ],
        white,
        [(0, 0), (0, 1), (1, 1), (1, 0)],
    )
    for (a, za), (b, zb) in zip(cap, cap[1:]):
        m.face(
            [
                (a, y0 - 0.025, za),
                (b, y0 - 0.025, zb),
                (b, y1 + 0.015, zb),
                (a, y1 + 0.015, za),
            ],
            white,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        m.face(
            [
                (b, y1 + 0.015, 2.675),
                (a, y1 + 0.015, 2.675),
                (a, y1 + 0.015, za),
                (b, y1 + 0.015, zb),
            ],
            marble,
            [(1, 1), (0, 1), (0, 0), (1, 0)],
        )
        m.face(
            [
                (a, y0 - 0.025, 2.675),
                (b, y0 - 0.025, 2.675),
                (b, y0 - 0.025, zb),
                (a, y0 - 0.025, za),
            ],
            white,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    for x, z, reverse in ((-0.08, 2.71, True), (1.08, 2.71, False)):
        ps = [
            (x, y0 - 0.025, 2.675),
            (x, y1 + 0.015, 2.675),
            (x, y1 + 0.015, z),
            (x, y0 - 0.025, z),
        ]
        m.face(ps[::-1] if reverse else ps, white)
    for x in (x0 + 0.035, 0.08, 0.92, x1 - 0.035):
        box(m, (x - 0.028, x + 0.028, 0.385, 0.46, 0.30, 2.53), white)
        for z in (0.315, 2.42, 2.49):
            box(m, (x - 0.045, x + 0.045, 0.375, 0.475, z, z + 0.04), white)
        box(m, (x - 0.009, x + 0.009, 0.46, 0.466, 0.53, 2.36), edge)
        m.segment((x, 0.476, 2.01), (x, 0.476, 2.40), 0.005, gold, 6)
        for i in range(6):
            z = 2.045 + i * 0.064
            m.ellipsoid(
                x + (0.012 if i % 2 else -0.012),
                0.478,
                z,
                0.016,
                0.008,
                0.026,
                gold,
                6,
                4,
            )
    # Central lower opening has the reference's rounded U-shaped frame.
    path = (
        [(0.10, 0.46, 2.52)]
        + [
            (
                0.5 + 0.4 * math.cos(math.pi + i * math.pi / 16),
                0.46,
                0.70 + 0.345 * math.sin(math.pi + i * math.pi / 16),
            )
            for i in range(17)
        ]
        + [(0.90, 0.46, 2.52)]
    )
    for a, b in zip(path, path[1:]):
        m.segment(a, b, 0.034, white, 8)
    for a, b in zip(path, path[1:]):
        m.segment((a[0], 0.497, a[2]), (b[0], 0.497, b[2]), 0.004, gold, 6)
    box(m, (0.10, 0.90, 0.405, 0.465, 2.48, 2.53), edge)
    # Small scrolled gold crest sits above the open central bay.
    for sign in (-1, 1):
        pts = [
            (0.50 + sign * 0.23, 0.46, 2.56),
            (0.50 + sign * 0.16, 0.46, 2.59),
            (0.50 + sign * 0.10, 0.46, 2.67),
            (0.50 + sign * 0.045, 0.46, 2.68),
        ]
        for a, b in zip(pts, pts[1:]):
            m.segment(a, b, 0.013, gold, 6)
    m.ellipsoid(0.5, 0.46, 2.69, 0.034, 0.018, 0.05, gold, 8, 4)
    m.segment((x0 + 0.09, 0.03, 2.40), (x1 - 0.09, 0.03, 2.40), 0.012, steel, 8)
    for x, width, top, bottom, col in (
        (-0.27, 0.20, 2.37, 0.96, cream),
        (-0.02, 0.22, 2.37, 1.04, cream),
        (0.24, 0.25, 2.37, 0.80, brown),
        (0.50, 0.32, 2.37, 1.02, central_pattern),
        (0.74, 0.30, 2.37, 0.95, side_pattern),
        (1.02, 0.22, 2.37, 0.94, brown),
        (1.25, 0.20, 2.37, 1.03, cream),
    ):
        m.segment((x, 0.03, 2.40), (x, 0.26, 2.35), 0.006, steel, 5)
        m.segment((x - width * 0.38, 0.26, 2.26), (x, 0.26, 2.35), 0.008, steel, 5)
        m.segment((x, 0.26, 2.35), (x + width * 0.38, 0.26, 2.26), 0.008, steel, 5)
        garment(m, x, width, top, bottom, col)
    for x, col, w in (
        (-0.23, blue, 0.26),
        (0.24, blue, 0.29),
        (0.63, dark, 0.25),
        (1.12, purple, 0.31),
    ):
        box(m, (x - w / 2, x + w / 2, -0.18, 0.29, 0.315, 0.48), col)
        box(
            m,
            (x - w * 0.47, x + w * 0.47, -0.16, 0.275, 0.48, 0.54),
            linen if col == dark else col,
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Wardrobe4 requires complete source_art")
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if p["Facing"] == "S" else ((0, 0), (0, 1))
    return (
        orient(whole(images, source_art, p["Facing"]), p),
        "Ivory/gold open wardrobe with molded cornice, curved frame, facing-specific fabrics and lower storage",
    )
