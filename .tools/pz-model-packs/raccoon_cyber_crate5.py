"""Raccoon City armored cyberpunk cargo case, exact inspected family."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_110", "shisan_furniture_2_111"}
PREFIX = "cyber_crate5_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def color(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, x0, x1, y0, y1, z0, z1, key):
    i = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    m.faces[i:] = [(ps, mat, UV) for ps, mat, _ in m.faces[i:]]


def bevel_box(m, x0, x1, y0, y1, z0, z1, e, key, shoulder=None):
    rows = []
    for z, inset in ((z0, e / 2), (z0 + e, 0), (z1 - e, 0), (z1, e / 2)):
        a, b, c, d = x0 + inset, x1 - inset, y0 + inset, y1 - inset
        rows.append(
            [
                (a + e, c, z),
                (b - e, c, z),
                (b, c + e, z),
                (b, d - e, z),
                (b - e, d, z),
                (a + e, d, z),
                (a, d - e, z),
                (a, c + e, z),
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], shoulder or key)
    for level, (a, b) in enumerate(zip(rows, rows[1:])):
        finish = shoulder if shoulder and level == 2 else key
        for i in range(8):
            j = (i + 1) % 8
            m.face([a[i], a[j], b[j], b[i]], finish, UV)


def source_projection(p, values, turn=0):
    x, y, z = p
    x += 0.016
    y -= 0.18
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    x, y = x * c - y * s, x * s + y * c
    return 64 * (x - y) + 64 - values[4], 224 + 32 * (x + y) - 78.383666 * z - values[5]


def graphic(images, key, art, points, turn=0, size=(128, 64)):
    key = PREFIX + key
    if key not in images:
        values, image = art
        # points are lower-left, upper-left, upper-right, lower-right.
        ul, ll, lr, ur = [
            source_projection(points[i], values, turn) for i in (1, 0, 3, 2)
        ]
        patch = image.transform(
            size,
            Image.Transform.QUAD,
            tuple(v for p in (ul, ll, lr, ur) for v in p),
            Image.Resampling.BICUBIC,
        ).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError(
                "source graphic crop crossed the sprite silhouette: " + key
            )
        patch.putalpha(255)
        images[key] = patch
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Armored case requires both original end views")
    a = source_art["shisan_furniture_2_110"]
    b = source_art["shisan_furniture_2_111"]
    cap = color(images, "caps", (136, 139, 118))
    edge = color(images, "edge", (61, 66, 61))
    band = color(images, "bands", (30, 35, 33))
    rib = color(images, "ribs", (101, 106, 88))
    door = color(images, "doors", (94, 98, 82))
    dark = color(images, "recess", (30, 36, 31))
    steel = color(images, "steel", (123, 133, 129))
    shell = graphic(
        images,
        "sampled_paint",
        a,
        [
            (-0.10, 0.23, 0.40),
            (-0.10, 0.23, 0.46),
            (0.10, 0.23, 0.46),
            (0.10, 0.23, 0.40),
        ],
        size=(32, 16),
    )
    shoulder = color(images, "cap_shoulders", (178, 179, 158))
    rib_light = color(images, "rib_upper_edges", (155, 161, 142))
    m = Mesh()
    bevel_box(m, -0.50, 0.50, -0.23, 0.23, 0, 0.52, 0.025, shell)
    # Pale end armor has real finite faces and chamfered shoulders.
    for x0, x1 in ((-0.505, -0.31), (0.31, 0.505)):
        bevel_box(m, x0, x1, -0.235, 0.235, 0.006, 0.529, 0.02, cap, shoulder)
        for y in (-0.237, 0.228):
            for z in (0.10, 0.16, 0.36, 0.42):
                box(m, x0 + 0.012, x1 - 0.012, y, y + 0.009, z, z + 0.014, rib)
                ps, _, uv = m.faces[-5]
                m.faces[-5] = (ps, rib_light, uv)
        for y in (-0.20, -0.15, -0.10, -0.05, 0, 0.05, 0.10, 0.15, 0.20):
            box(
                m, x0 + 0.008, x1 - 0.008, y - 0.004, y + 0.004, 0.529, 0.535, rib_light
            )
    # Two dark structural bands wrap top, walls and underside.
    for x in (-0.305, 0.305):
        box(m, x - 0.015, x + 0.015, -0.242, 0.242, 0.520, 0.545, band)
        box(m, x - 0.015, x + 0.015, -0.249, -0.230, 0.014, 0.528, band)
        box(m, x - 0.015, x + 0.015, 0.230, 0.249, 0.014, 0.528, band)
        box(m, x - 0.015, x + 0.015, -0.238, 0.238, 0, 0.018, band)
        for y in (-0.249, 0.249):
            box(m, x - 0.012, x + 0.012, y - 0.004, y + 0.004, 0.04, 0.09, steel)
    # Broad side stripe and graphics are mounted onto a real armored hull.
    for y0, y1 in ((0.231, 0.236), (-0.236, -0.231)):
        box(m, -0.286, 0.286, y0, y1, 0.17, 0.34, dark)
    ps = [
        (-0.265, 0.237, 0.181),
        (-0.265, 0.237, 0.327),
        (0.265, 0.237, 0.327),
        (0.265, 0.237, 0.181),
    ]
    k = graphic(images, "side_label", a, ps)
    m.face(ps, k, [(0, 1), (0, 0), (1, 0), (1, 1)])
    rear = [(x, -0.237, z) for x, y, z in ps][::-1]
    m.face(rear, k, [(1, 1), (1, 0), (0, 0), (0, 1)])
    ps = [
        (-0.265, -0.197, 0.521),
        (-0.265, 0.197, 0.521),
        (0.265, 0.197, 0.521),
        (0.265, -0.197, 0.521),
    ]
    k = graphic(images, "top_label", a, ps)
    m.face(ps[::-1], k, [(1, 1), (1, 0), (0, 0), (0, 1)])
    # Positive end has two separate inset door panels and a central split.
    for y0, y1 in ((-0.202, -0.008), (0.008, 0.202)):
        box(m, 0.504, 0.514, y0, y1, 0.037, 0.489, door)
        for y in (y0, y1 - 0.010):
            box(m, 0.514, 0.525, y, y + 0.010, 0.034, 0.494, steel)
        for z in (0.04, 0.484):
            box(m, 0.514, 0.525, y0, y1, z, z + 0.010, edge)
        ps = [
            (0.5142, y0 + 0.015, 0.058),
            (0.5142, y1 - 0.015, 0.058),
            (0.5142, y1 - 0.015, 0.468),
            (0.5142, y0 + 0.015, 0.468),
        ]
        # Reorder to the common lower-left / upper-left texture convention.
        texps = [ps[1], ps[2], ps[3], ps[0]]
        k = graphic(
            images,
            "door_" + str(y0),
            a,
            [(0.47, y, z + 0.015) for x, y, z in texps],
            size=(64, 128),
        )
        m.face(texps, k, [(0, 1), (0, 0), (1, 0), (1, 1)])
    for y in (-0.018, 0.018):
        box(m, 0.513, 0.541, y - 0.006, y + 0.006, 0.235, 0.291, band)
    # Opposite end is a recessed ribbed panel rather than duplicate doors.
    box(m, -0.517, -0.504, -0.20, 0.20, 0.035, 0.49, dark)
    box(m, -0.521, -0.516, -0.177, 0.177, 0.064, 0.463, door)
    for z in (0.07, 0.11, 0.39, 0.44):
        box(m, -0.526, -0.521, -0.174, 0.174, z, z + 0.014, rib)
    for y in (-0.209, 0.199):
        box(m, -0.535, -0.516, y, y + 0.010, 0.026, 0.498, edge)
    for z in (0.025, 0.489):
        box(m, -0.535, -0.516, -0.209, 0.209, z, z + 0.010, edge)
    ps = [
        (-0.5212, -0.16, 0.145),
        (-0.5212, -0.16, 0.365),
        (-0.5212, 0.16, 0.365),
        (-0.5212, 0.16, 0.145),
    ]
    k = graphic(images, "plain_end_label", b, ps, 270, size=(128, 64))
    m.face(ps, k, [(0, 1), (0, 0), (1, 0), (1, 1)])
    return (
        m.transformed(dx=0.016, dy=-0.18).transformed(
            {"S": 0, "E": 270}[props["Facing"]]
        ),
        "Closed armored olive cargo case with pale ribbed caps, wrap bands, split doors and distinct opposite end panel",
    )
