"""Reference-shaped wooden easel, framed horror artwork and attached paper note."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_livingroom_58", "shisan_livingroom_59"}
PREFIX = "resident_evil_easel_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    n = math.sqrt(sum(x * x for x in a))
    return tuple(x / n for x in a)


def beam(m, a, b, w, d, key):
    axis = unit(tuple(b[j] - a[j] for j in range(3)))
    u = unit(cross(axis, (0, 1, 0)))
    v = cross(axis, u)
    # Eight corners soften the narrow source timber edges without cylindrical rails.
    ring = [
        (-w / 2 + 0.004, -d / 2),
        (w / 2 - 0.004, -d / 2),
        (w / 2, -d / 2 + 0.004),
        (w / 2, d / 2 - 0.004),
        (w / 2 - 0.004, d / 2),
        (-w / 2 + 0.004, d / 2),
        (-w / 2, d / 2 - 0.004),
        (-w / 2, -d / 2 + 0.004),
    ]
    rows = [
        [(p[j] + x * u[j] + y * v[j]) for j in range(3)]
        for p in (a, b)
        for x, y in ring
    ]
    rows = [rows[:8], rows[8:]]
    m.face(rows[0][::-1], key)
    m.face(rows[1], key)
    for i in range(8):
        j = (i + 1) % 8
        m.face(
            [rows[0][i], rows[0][j], rows[1][j], rows[1][i]],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def slab(m, front, depth, key, back, edge):
    rear = [(x, y - depth, z) for x, y, z in front]
    m.face(front[::-1], key, UV[::-1])
    m.face(rear, back, UV)
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [front[j], rear[j], rear[i], front[i]],
            edge,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
        )


def rectify(im, quad, size):
    # Pillow QUAD takes top-left, bottom-left, bottom-right, top-right.
    tl, tr, br, bl = quad
    out = im.transform(
        size, Image.Transform.QUAD, (*tl, *bl, *br, *tr), Image.Resampling.BICUBIC
    )
    out.putalpha(255)
    return out


def materials(images, art):
    if PREFIX + "wood" in images:
        return
    im = art["shisan_livingroom_58"][1]
    wood = im.crop((61, 49, 66, 66)).resize((12, 48))
    wood = wood.point(lambda v: min(255, round(v * 1.28)))
    wood.putalpha(255)
    images[PREFIX + "wood"] = wood
    for label, rgb in (
        ("back", (83, 64, 43)),
        ("edge", (118, 118, 108)),
        ("iron", (50, 45, 35)),
        ("paperedge", (186, 169, 120)),
    ):
        images[PREFIX + label] = Image.new("RGBA", (8, 8), rgb + (255,))
    for n in sorted(NAMES):
        image = art[n][1]
        face = "S" if n.endswith("58") else "E"
        quad = (
            ((28, 69), (84, 95), (73, 201), (13, 175))
            if face == "S"
            else ((43, 95), (100, 69), (115, 175), (54, 201))
        )
        painting = rectify(image, quad, (64, 128))
        # The note obscures only the fog field. Recover that small hidden area from the exposed opposite field.
        for y in range(0, 48):
            for x in range(38, 64):
                painting.putpixel((x, y), painting.getpixel((63 - x, y)))
        images[PREFIX + "painting_" + face] = painting.point(
            lambda v: min(255, round(v * 1.18))
        )
        note = (
            ((67, 95), (84, 102), (72, 134), (55, 126))
            if face == "S"
            else ((88, 77), (106, 72), (112, 105), (94, 112))
        )
        images[PREFIX + "note_" + face] = rectify(image, note, (24, 48)).point(
            lambda v: min(255, round(v * 1.18))
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Easel requires both original views")
    materials(images, source_art)
    face = props["Facing"]
    m = Mesh()
    wood = PREFIX + "wood"
    for sign, foot in ((-1, -0.477), (1, 0.430)):
        beam(m, (foot, 0.383, 0.022), (sign * 0.12, 0.025, 2.13), 0.052, 0.048, wood)
    beam(m, (0, -0.445, 0.023), (0, 0.018, 1.94), 0.048, 0.045, wood)
    beam(m, (0, 0.315, 0.26), (0, -0.002, 2.30), 0.055, 0.048, wood)
    beam(m, (-0.42, 0.35, 0.25), (0.42, 0.35, 0.25), 0.048, 0.045, wood)
    beam(m, (-0.465, 0.388, 0.56), (0.465, 0.388, 0.56), 0.055, 0.085, wood)
    # Canvas corners in front-facing outward order: bottom-left, bottom-right, top-right, top-left.
    front = [
        (-0.45, 0.362, 0.59),
        (0.45, 0.362, 0.59),
        (0.45, 0.112, 1.84),
        (-0.45, 0.112, 1.84),
    ]
    slab(m, front, 0.028, PREFIX + "painting_" + face, PREFIX + "back", PREFIX + "edge")
    # Narrow physical metal edging; the image's distressed finish remains at source resolution.
    for a, b in ((front[0], front[3]), (front[1], front[2]), (front[2], front[3])):
        beam(m, a, b, 0.012, 0.028, PREFIX + "edge")
    points = (
        ((55, 126), (72, 134), (84, 102), (67, 95))
        if face == "S"
        else ((94, 112), (112, 105), (106, 72), (88, 77))
    )
    note = []
    for px, py in points:
        off = 0.040
        z = (
            (222.72 + 0.5 * px if face == "S" else 286.72 - 0.5 * px) + 64 * off - py
        ) / 91.183666
        y = 0.48 - 0.2 * z + off
        x = px / 64 - 1 + y if face == "S" else px / 64 - 1 - y
        note.append((x, y, z))
    slab(
        m,
        note,
        0.003,
        PREFIX + "note_" + face,
        PREFIX + "paperedge",
        PREFIX + "paperedge",
    )
    beam(
        m,
        (note[2][0] - 0.018, note[2][1] + 0.005, note[2][2] + 0.012),
        (note[2][0] + 0.030, note[2][1] + 0.005, note[2][2] + 0.012),
        0.015,
        0.018,
        PREFIX + "iron",
    )
    # Small embedded hinge barrel and visible pin use finite closed timber/metal solids.
    beam(m, (-0.055, 0.015, 1.90), (0.055, 0.015, 1.90), 0.035, 0.035, PREFIX + "iron")
    m = m.transformed(0 if face == "S" else 270)
    # Place foot bottoms on the floor; angled timber end cuts otherwise project below it.
    bottom = min(p[2] for ps, _, _ in m.faces for p in ps)
    m = m.transformed(dz=-bottom)
    # Flat end cuts ground all three feet, preserving the fitted upper frame.
    m.faces = [
        ([(x, y, 0 if z < 0.025 else z) for x, y, z in ps], mat, uv)
        for ps, mat, uv in m.faces
    ]
    return (
        m,
        "Wooden three-legged easel with leaning finite framed artwork, attached printed note, shelf, spreader, mast and hinge",
    )
