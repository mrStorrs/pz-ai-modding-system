"""Ivory drum-shade table lamp with fluted rod stem and a small circular foot."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_livingroom_14", "shisan_livingroom_15"}


def textures(images, art):
    if "luxury_table_lamp1_shade_outer" in images:
        return
    values, pixels = art["shisan_livingroom_14"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(pixels, (values[4], values[5]))
    for key, rect, size, gain, offset in (
        ("shade_outer", (72, 148, 88, 160), (24, 16), 1.05, 8),
        ("base", (72, 222, 80, 225), (8, 4), 1, 0),
        ("stem", (76, 177, 80, 209), (4, 32), 1.08, 4),
    ):
        p = c.crop(rect)
        if min(p.getchannel("A").getdata()) < 240:
            raise ValueError("Lamp " + key + " finish crosses source silhouette")
        p = p.point(lambda q: min(255, round(q * gain + offset)))
        p.putalpha(255)
        images["luxury_table_lamp1_" + key] = p.resize(size, Image.Resampling.BICUBIC)
    images["luxury_table_lamp1_shade_inner"] = images[
        "luxury_table_lamp1_shade_outer"
    ].point(lambda q: round(q * 0.94))
    images["luxury_table_lamp1_shade_inner"].putalpha(255)
    images["luxury_table_lamp1_rim"] = Image.new("RGBA", (8, 8), (116, 119, 107, 255))
    images["luxury_table_lamp1_diffuser"] = images["luxury_table_lamp1_shade_outer"]
    images["luxury_table_lamp1_base_side"] = images["luxury_table_lamp1_base"]


def shell(m, r, ri, z0, z1, out, inside, rim, n=32):
    outer0 = [
        (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z0)
        for i in range(n)
    ]
    outer1 = [(x, y, z1) for x, y, z in outer0]
    inner0 = [
        (ri * math.cos(i * math.tau / n), ri * math.sin(i * math.tau / n), z0)
        for i in range(n)
    ]
    inner1 = [(x, y, z1) for x, y, z in inner0]
    for i in range(n):
        j = (i + 1) % n
        m.face(
            [outer0[i], outer0[j], outer1[j], outer1[i]],
            out,
            [(i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0), (i / n, 0)],
        )
        m.face(
            [inner0[i], inner1[i], inner1[j], inner0[j]],
            inside,
            [(i / n, 1), (i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1)],
        )
        m.face(
            [outer1[i], outer1[j], inner1[j], inner1[i]],
            rim,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        m.face(
            [outer0[j], outer0[i], inner0[i], inner0[j]],
            rim,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def lathe(m, profile, side, cap, n=24):
    rows = [
        [
            (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    m.face(rows[0][::-1], cap)
    m.face(rows[-1], cap)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face(
                [a[i], a[j], b[j], b[i]],
                side,
                [(i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0), (i / n, 0)],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Luxury lamp needs original shade, stem and base finishes")
    textures(images, source_art)
    m = Mesh()
    out = "luxury_table_lamp1_shade_outer"
    inside = "luxury_table_lamp1_shade_inner"
    rim = "luxury_table_lamp1_rim"
    stem = "luxury_table_lamp1_stem"
    base = "luxury_table_lamp1_base"
    base_side = "luxury_table_lamp1_base_side"
    lathe(
        m,
        [(0.106, 0), (0.116, 0.010), (0.116, 0.035), (0.100, 0.060), (0.060, 0.063)],
        base_side,
        base,
        24,
    )
    m.frustum(0, 0, 0.060, 0.033, 0.033, 0.858, stem, 12)
    for z in (0.063, 0.897):
        m.frustum(0, 0, z, 0.086, 0.086, 0.018, stem, 16)
    for i in range(12):
        a = i * math.tau / 12
        x = 0.073 * math.cos(a)
        y = 0.073 * math.sin(a)
        p = Mesh()
        p.frustum(x, y, 0.080, 0.0075, 0.0075, 0.824, stem, 8)
        for index, (ps, k, uv) in enumerate(p.faces):
            if index >= 2:
                j = index - 2
                uv = [(j / 8, 1), ((j + 1) / 8, 1), ((j + 1) / 8, 0), (j / 8, 0)]
            m.face(ps, k, uv)
    shell(m, 0.370, 0.355, 0.900, 1.245, out, inside, rim, 32)
    # The uniformly pale source top supports a thin inset diffuser.
    m.frustum(0, 0, 1.236, 0.355, 0.355, 0.005, "luxury_table_lamp1_diffuser", 32)
    # A small concealed spider joins the stem to the shade rather than leaving it floating.
    for i in range(3):
        a = i * math.tau / 3
        m.segment(
            (0, 0, 0.917),
            (0.355 * math.cos(a), 0.355 * math.sin(a), 0.917),
            0.0025,
            rim,
            5,
        )
    m.smooth([out, inside, base_side, stem])
    m = m.transformed(dx=0.100, dy=-0.100)
    return (
        m.transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Ivory cylindrical drum-shade tabletop lamp with finite inner wall/rims, pale inset top diffuser, supported fluted multi-rod stem and beveled round foot",
    )
