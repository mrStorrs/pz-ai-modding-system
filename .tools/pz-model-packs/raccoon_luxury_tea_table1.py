"""Three distinct circular coffee tables: marble/wire, inset/wire and fluted drum."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material

NAMES = {"shisan_livingroom_" + str(i) for i in (6, 7, 20)}
PREFIX = "luxury_tea_table1_"


def top_art(index, values, image, images, radius, z, base):
    key = PREFIX + "source_top_" + str(index)
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    texture = Image.new("RGBA", (96, 96), base + (255,))
    for v in range(96):
        y = -radius + 2 * radius * v / 95
        for u in range(96):
            x = -radius + 2 * radius * u / 95
            sample_scale = 0.985 if index == 6 else 0.87
            px, py = round(64 * (x - y) * sample_scale + 64), round(
                224 + 32 * (x + y) * sample_scale - 78.383666 * z
            )
            color = canvas.getpixel((max(0, min(127, px)), max(0, min(255, py))))
            if color[3] >= 240 and (
                (index == 6 and min(color[:3]) > 130)
                or (index != 6 and color[2] > color[0] + 5 and color[1] > color[0] + 2)
            ):
                a = color[3] / 255
                texture.putpixel(
                    (u, v),
                    tuple(round(color[j] * a + base[j] * (1 - a)) for j in range(3))
                    + (255,),
                )
    images[key] = texture
    return key


def disc(m, radius, z0, z1, side, top, sides=48):
    ring = [
        (
            radius * math.cos(i * math.tau / sides),
            radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    m.face([(x, y, z0) for x, y in ring[::-1]], side, [(0.5, 0.5)] * sides)
    m.face(
        [(x, y, z1) for x, y in ring],
        top,
        [(0.5 + x / (2 * radius), 0.5 + y / (2 * radius)) for x, y in ring],
    )
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % sides]
        m.face([(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], side, [(0.5, 0.5)] * 4)


def ring(m, inner, outer, z0, z1, key, sides=48):
    profile = ((inner, z0), (outer, z0), (outer, z1), (inner, z1))
    for j, (r, z) in enumerate(profile):
        rr, zz = profile[(j + 1) % 4]
        for i in range(sides):
            a = i * math.tau / sides
            b = (i + 1) * math.tau / sides
            m.face(
                [
                    (r * math.cos(a), r * math.sin(a), z),
                    (r * math.cos(b), r * math.sin(b), z),
                    (rr * math.cos(b), rr * math.sin(b), zz),
                    (rr * math.cos(a), rr * math.sin(a), zz),
                ],
                key,
                [(0.5, 0.5)] * 4,
            )


def wire_base(m, angles, width, height, radius, key):
    for degrees in angles:
        a = math.radians(degrees)
        x, y = width * math.cos(a), width * math.sin(a)
        p = (-x, -y, radius)
        q = (x, y, radius)
        pp = (-x, -y, height)
        qq = (x, y, height)
        for start, end in ((p, q), (pp, qq), (p, pp), (q, qq)):
            m.segment(start, end, radius, key, 8)


def fluted(m, key):
    count = 128
    points = [
        (
            (0.529 if i % 2 == 0 else 0.516) * math.cos(i * math.tau / count),
            (0.529 if i % 2 == 0 else 0.516) * math.sin(i * math.tau / count),
        )
        for i in range(count)
    ]
    for i, (x, y) in enumerate(points):
        a, b = points[(i + 1) % count]
        m.face(
            [(x, y, 0), (a, b, 0), (a, b, 0.451), (x, y, 0.451)], key, [(0.5, 0.5)] * 4
        )
        m.face([(0, 0, 0), (a, b, 0), (x, y, 0)], key, [(0.5, 0.5)] * 3)
        m.face([(0, 0, 0.451), (x, y, 0.451), (a, b, 0.451)], key, [(0.5, 0.5)] * 3)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    m = Mesh()
    black = material(images, PREFIX + "black_frame", (21, 24, 22))
    pale = material(images, PREFIX + "pale_frame", (171, 174, 163))
    ivory = material(images, PREFIX + "ivory_rim", (164, 169, 165))
    gray = material(images, PREFIX + "fluted_gray", (135, 139, 130))
    if index == 6:
        top = top_art(index, values, image, images, 0.50, 0.385, (221, 221, 217))
        disc(m, 0.50, 0.365, 0.385, black, top)
        wire_base(m, (0, 90), 0.46, 0.367, 0.006, black)
        description = "Low circular white marble coffee table with thin dark edge and two crossed black rectangular wire frames"
    elif index == 7:
        top = top_art(index, values, image, images, 0.468, 0.535, (130, 141, 165))
        disc(m, 0.468, 0.465, 0.535, ivory, top)
        ring(m, 0.468, 0.512, 0.465, 0.545, ivory)
        wire_base(m, (60, 150), 0.46, 0.467, 0.0065, pale)
        description = "Circular inset blue-gray top, thick pale rim and crossed pale rectangular wire-frame base"
    else:
        top = top_art(index, values, image, images, 0.491, 0.466, (130, 140, 161))
        fluted(m, gray)
        disc(m, 0.491, 0.448, 0.466, gray, top)
        ring(m, 0.491, 0.540, 0.451, 0.475, gray)
        description = "Low circular blue-gray inset table with a closed vertically fluted gray drum base"
    for i, (ps, key, uv) in enumerate(m.faces):
        if key != top:
            m.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    return m, description
