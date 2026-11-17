"""Compact black amplifier head on a slant-front speaker cabinet with real side recesses."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_cyber_crate5 import bevel_box
from raccoon_the_ring import fit_reference

NAMES = {"shisan_furniture_5_70", "shisan_furniture_5_71"}


def mat(images, name, rgb):
    key = "guitar_amplifier_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args, rounded=False):
    start = len(m.faces)
    if rounded:
        bevel_box(m, *args[:-1], 0.008, args[-1])
    else:
        m.box(*args)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        axis = max(range(3), key=lambda j: abs(n[j]))
        axes = [j for j in range(3) if j != axis]
        bounds = [min(p[j] for p in ps) for j in axes]
        sizes = [max(p[j] for p in ps) - low for j, low in zip(axes, bounds)]
        m.faces[i] = (
            ps,
            k,
            [
                tuple((p[j] - low) / size for j, low, size in zip(axes, bounds, sizes))
                for p in ps
            ],
        )


def front_y(z):
    return -0.020 - 0.110 * z / 0.640


def rectify(c, w, h, points):
    tl, tr, br, bl = points
    p = Image.new("RGBA", (w, h))
    for j in range(h):
        v = j / (h - 1)
        for i in range(w):
            u = i / (w - 1)
            x = (1 - v) * (tl[0] * (1 - u) + tr[0] * u) + v * (
                bl[0] * (1 - u) + br[0] * u
            )
            y = (1 - v) * (tl[1] * (1 - u) + tr[1] * u) + v * (
                bl[1] * (1 - u) + br[1] * u
            )
            p.putpixel((i, j), c.getpixel((round(x), round(y))))
    return p


def textures(images, art):
    if "guitar_amplifier_vinyl" in images:
        return
    values, pixels = art["shisan_furniture_5_70"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(pixels, (values[4], values[5]))
    for key, rect in (("vinyl", (103, 204, 108, 212)), ("cloth", (61, 192, 75, 202))):
        p = c.crop(rect)
        if min(p.getchannel("A").getdata()) < 240:
            raise ValueError("Amp " + key + " source crop crosses silhouette")
        p = p.point(lambda q: min(255, round(q * 1.15 + 3)))
        p.putalpha(255)
        images["guitar_amplifier_" + key] = p.resize((48, 48), Image.Resampling.BICUBIC)
    for key, pts in (
        ("head_logo", ((59, 135), (90, 151), (90, 161), (59, 145))),
        ("cab_logo", ((57, 163), (91, 180), (91, 193), (57, 176))),
    ):
        p = rectify(c, 128, 40, pts)
        for y in range(p.height):
            for x in range(p.width):
                r, g, b, a = p.getpixel((x, y))
                lum = (r + g + b) / 3
                if lum < 65 or max(r, g, b) - min(r, g, b) > 38:
                    p.putpixel((x, y), (0, 0, 0, 0))
        bbox = p.getbbox()
        if not bbox:
            raise ValueError("Missing original amplifier script")
        images["guitar_amplifier_" + key] = p.crop(bbox)
    options = []
    for yy in range(130, 143):
        for xx in range(70, 100):
            crop = c.crop((xx, yy, xx + 3, yy + 3))
            ps = list(crop.getdata())
            if min(q[3] for q in ps) > 240 and all(
                q[2] >= q[0] + 2 and q[1] >= q[0] for q in ps
            ):
                options.append((sum(sum(q[:3]) for q in ps), xx, yy))
    if not options:
        raise ValueError("Missing opaque blue-black amplifier roof finish")
    _, xx, yy = max(options)
    roof = c.crop((xx, yy, xx + 3, yy + 3))
    roof = roof.point(lambda q: min(255, round(q * 1.15 + 4)))
    roof.putalpha(255)
    images["guitar_amplifier_roof"] = roof.resize((32, 32), Image.Resampling.BICUBIC)
    gold = rectify(c, 80, 16, ((55, 143), (91, 161), (91, 166), (55, 148)))
    bright = [
        p
        for p in gold.getdata()
        if p[0] > 80 and p[0] > p[2] * 1.35 and p[1] > p[2] * 1.2
    ]
    if not bright:
        raise ValueError("Missing source gold amplifier control finish")
    rgb = tuple(round(sum(p[i] for p in bright) / len(bright)) for i in range(3))
    # Photographed knobs are removed before geometry supplies the controls.
    for y in range(gold.height):
        for x in range(gold.width):
            p = gold.getpixel((x, y))
            if sum(p[:3]) / 3 < 65 or p[3] < 240:
                gold.putpixel((x, y), rgb + (255,))
            else:
                gold.putpixel((x, y), p[:3] + (255,))
    images["guitar_amplifier_gold"] = gold


def side(m, sign, key, dark):
    x = 0.290 * sign

    def face(ring):
        p = [(x, y, z) for y, z in ring]
        if sign < 0:
            p.reverse()
        m.face(p, key, [(0, 1), (1, 1), (1, 0), (0, 0)])

    face([(-0.510, 0), (-0.340, 0), (-0.340, 0.640), (-0.510, 0.640)])
    face([(-0.180, 0), (front_y(0), 0), (front_y(0.640), 0.640), (-0.180, 0.640)])
    face([(-0.340, 0), (-0.180, 0), (-0.180, 0.300), (-0.340, 0.300)])
    face([(-0.340, 0.490), (-0.180, 0.490), (-0.180, 0.640), (-0.340, 0.640)])
    outer = [
        (x, -0.340, 0.300),
        (x, -0.180, 0.300),
        (x, -0.180, 0.490),
        (x, -0.340, 0.490),
    ]
    inner = [(sign * 0.265, y, z) for a, y, z in outer]
    if sign < 0:
        outer.reverse()
        inner.reverse()
    m.face(inner, dark, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [outer[i], outer[j], inner[j], inner[i]],
            dark,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    # Recessed carry grip has real clearance above and below it.
    for y in (-0.326, -0.194):
        box(
            m,
            min(sign * 0.265, sign * 0.286),
            max(sign * 0.265, sign * 0.286),
            y - 0.010,
            y + 0.010,
            0.375,
            0.412,
            dark,
        )
    box(
        m,
        min(sign * 0.277, sign * 0.292),
        max(sign * 0.277, sign * 0.292),
        -0.336,
        -0.184,
        0.375,
        0.412,
        dark,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Amplifier requires original source finishes and script logos")
    textures(images, source_art)
    m = Mesh()
    vinyl = "guitar_amplifier_vinyl"
    cloth = "guitar_amplifier_cloth"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "black": (8, 11, 12),
            "trim": (58, 65, 64),
            "silver": (119, 128, 122),
            "knob": (30, 30, 23),
            "red": (120, 47, 25),
        }.items()
    }
    # Five outer cabinet faces plus recess-cut sides make a finite solid enclosure.
    m.face(
        [
            (-0.29, -0.510, 0),
            (0.29, -0.510, 0),
            (0.29, front_y(0), 0),
            (-0.29, front_y(0), 0),
        ][::-1],
        vinyl,
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    m.face(
        [
            (-0.29, -0.510, 0.640),
            (0.29, -0.510, 0.640),
            (0.29, front_y(0.640), 0.640),
            (-0.29, front_y(0.640), 0.640),
        ],
        vinyl,
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    m.face(
        [
            (-0.29, -0.510, 0),
            (-0.29, -0.510, 0.640),
            (0.29, -0.510, 0.640),
            (0.29, -0.510, 0),
        ][::-1],
        vinyl,
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    m.face(
        [
            (0.29, front_y(0), 0),
            (0.29, front_y(0.640), 0.640),
            (-0.29, front_y(0.640), 0.640),
            (-0.29, front_y(0), 0),
        ][::-1],
        vinyl,
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    side(m, 1, vinyl, c["black"])
    side(m, -1, vinyl, c["black"])
    ps = [
        (0.264, front_y(0.030) + 0.001, 0.030),
        (-0.264, front_y(0.030) + 0.001, 0.030),
        (-0.264, front_y(0.610) + 0.001, 0.610),
        (0.264, front_y(0.610) + 0.001, 0.610),
    ]
    m.face(ps, cloth, [(1, 1), (0, 1), (0, 0), (1, 0)])
    for x in (-0.271, 0.271):
        m.segment(
            (x, front_y(0.025) + 0.003, 0.025),
            (x, front_y(0.615) + 0.003, 0.615),
            0.004,
            c["trim"],
            4,
        )
    for z in (0.025, 0.615):
        m.segment(
            (-0.271, front_y(z) + 0.003, z),
            (0.271, front_y(z) + 0.003, z),
            0.004,
            c["trim"],
            4,
        )
    m.face(
        [
            (0.17, front_y(0.440) + 0.002, 0.440),
            (-0.17, front_y(0.440) + 0.002, 0.440),
            (-0.17, front_y(0.540) + 0.002, 0.540),
            (0.17, front_y(0.540) + 0.002, 0.540),
        ],
        "guitar_amplifier_cab_logo",
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )
    # Separate compact head stands directly on the source cabinet top.
    head_start = len(m.faces)
    box(m, -0.270, 0.270, -0.480, -0.200, 0.640, 0.950, vinyl, rounded=True)
    m.frustum(-0.245, -0.455, 0.948, 0.006, 0.006, 0.018, c["black"], 8)
    ps, k, uv = m.faces[head_start + 1]
    m.faces[head_start + 1] = (ps, "guitar_amplifier_roof", uv)
    box(m, -0.253, 0.253, -0.198, -0.194, 0.702, 0.805, c["black"])
    m.face(
        [
            (0.249, -0.193, 0.711),
            (-0.249, -0.193, 0.711),
            (-0.249, -0.193, 0.796),
            (0.249, -0.193, 0.796),
        ],
        "guitar_amplifier_gold",
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )
    for i in range(9):
        x = -0.215 + i * 0.047
        p = Mesh()
        p.frustum(0, 0, 0, 0.009, 0.009, 0.010, c["knob"], 6)
        for ps, k, uv in p.faces:
            m.face(
                [(a + x, -0.193 + b, 0.754 + z) for a, z, b in ps[::-1]], k, uv[::-1]
            )
    for x in (0.202, 0.226):
        box(m, x - 0.007, x + 0.007, -0.193, -0.183, 0.727, 0.741, c["silver"])
        box(m, x - 0.003, x + 0.003, -0.1829, -0.182, 0.731, 0.737, c["black"])
    m.face(
        [
            (0.160, -0.198, 0.830),
            (-0.160, -0.198, 0.830),
            (-0.160, -0.198, 0.920),
            (0.160, -0.198, 0.920),
        ],
        "guitar_amplifier_head_logo",
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )
    return (
        fit_reference(
            m.transformed({"S": 0, "E": 270}[props["Facing"]]), values, image
        ),
        "Compact black amp head on slant-front grille cabinet with original white script logos, cleaned gold strip, real controls and recessed side carry grips",
    )
