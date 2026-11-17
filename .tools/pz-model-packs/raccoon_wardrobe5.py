"""Open six-bay wardrobe with whole content variants partitioned into cells."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition
from grid_layout import canonical_grid
from rocco_bathroom import connect, superellipse

PREFIX = "raccoon_wardrobe5_"


def solid(images, key, rgb):
    key = PREFIX + key
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        m.faces[i] = (ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def cloth_shell(m, cx, bottom, top, key):
    rings = []
    for t, ww, dd in (
        (0, 0.025, 0.14),
        (0.15, 0.030, 0.155),
        (0.65, 0.025, 0.165),
        (0.9, 0.032, 0.18),
        (1, 0.012, 0.075),
    ):
        zz = bottom + (top - bottom) * t
        rings.append(
            [
                (
                    cx + ww * math.cos(i * math.tau / 12),
                    -0.015 + dd * math.sin(i * math.tau / 12),
                    zz,
                )
                for i in range(12)
            ]
        )
    m.face(rings[0][::-1], key)
    for lo, hi in zip(rings, rings[1:]):
        connect(m, lo, hi, key)
    m.face(rings[-1], key)


def clothes(m, images, x, z, length, colors):
    metal = solid(images, "brass", (153, 119, 42))
    m.segment(
        (x - 0.17, -0.025, z + 0.035), (x + 0.17, -0.025, z + 0.035), 0.009, metal, 6
    )
    for i, c in enumerate(colors):
        cx = x - 0.15 + i * 0.30 / max(1, len(colors) - 1)
        key = solid(images, "cloth_" + str(c), c)
        bottom = z - length * (0.87 + 0.045 * (i % 3))
        top = z - 0.07
        w = 0.044
        cloth_shell(m, cx, bottom, top, key)
        for sign in (-1, 1):
            m.segment(
                (cx, sign * 0.16, top - 0.03),
                (cx, sign * 0.205, bottom + 0.18),
                0.027,
                key,
                6,
            )
        m.segment((cx, -0.13, z - 0.08), (cx, 0, z), 0.008, metal, 5)
        m.segment((cx, 0, z), (cx, 0.13, z - 0.08), 0.008, metal, 5)
        box(
            m,
            cx - w / 2,
            cx + w / 2,
            0.151,
            0.155,
            bottom + 0.025,
            bottom + 0.032,
            solid(images, "seams", (115, 109, 94)),
        )


def folded(m, images, x, z, colors):
    for i, c in enumerate(colors):
        key = solid(images, "cloth_" + str(c), c)
        rings = [
            superellipse(
                0.17 * f,
                0.2175 * f,
                z + i * 0.043 + height,
                cx=x,
                cy=0.0175,
                power=0.35,
                count=8,
            )
            for f, height in ((0.94, 0), (1, 0.008), (1, 0.035), (0.94, 0.043))
        ]
        m.face(rings[0][::-1], key)
        for lo, hi in zip(rings, rings[1:]):
            connect(m, lo, hi, key)
        m.face(rings[-1], key)


def storage(m, images, x, z, color):
    body = solid(images, "box_" + str(color), color)
    lid = solid(images, "box_lid", (213, 211, 190))
    box(m, x - 0.175, x + 0.175, -0.19, 0.20, z, z + 0.23, body)
    box(m, x - 0.185, x + 0.185, -0.2, 0.21, z + 0.23, z + 0.255, lid)
    box(m, x - 0.055, x + 0.055, 0.201, 0.205, z + 0.125, z + 0.16, lid)


def whole(images, image, values, variant):
    wood = PREFIX + "source_walnut"
    if wood not in images:
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(image, (values[4], values[5]))
        # Unobstructed top veneer, rectified away from brass and garments.
        images[wood] = canvas.transform(
            (64, 64),
            Image.Transform.QUAD,
            (66, 10, 35, 32, 88, 58, 122, 40),
            Image.Resampling.BICUBIC,
        )
        images[wood].putalpha(255)
    inside = solid(images, "interior", (91, 75, 47))
    edge = solid(images, "brass", (163, 126, 41))
    dark = solid(images, "plinth", (30, 23, 18))
    m = Mesh()
    left = -0.28
    right = 2.58
    back = -0.30
    front = 0.28
    h = 2.57
    box(m, left, right, back, front, 0, 0.085, dark)
    box(m, left, right, back, front, 0.085, 0.115, wood)
    box(m, left, right, back, front, h - 0.045, h, wood)
    box(m, left, right, back, back + 0.035, 0.115, h - 0.045, wood)
    points, _, uv = m.faces[-3]
    m.faces[-3] = (points, inside, uv)
    for x in (left, right - 0.035):
        box(m, x, x + 0.035, back + 0.035, front, 0.115, h - 0.045, wood)
    bay = (right - left) / 6
    for b in range(1, 6):
        x = left + b * bay
        box(m, x - 0.012, x + 0.012, back + 0.035, front, 0.115, h - 0.045, inside)
    for b in range(7):
        x = left + b * bay
        box(
            m,
            x - 0.008,
            x + 0.008,
            front - 0.009,
            front + 0.009,
            0.085,
            h - 0.035,
            edge,
        )
    for z in (0.095, h - 0.04):
        box(m, left, right, front - 0.01, front + 0.012, z, z + 0.014, edge)
    cream = (216, 213, 184)
    white = (220, 220, 204)
    pink = (183, 143, 164)
    blue = (135, 160, 174)
    purple = (133, 99, 153)
    green = (145, 155, 117)
    for b in range(6):
        x = left + (b + 0.5) * bay
        x0 = left + b * bay + 0.016
        x1 = left + (b + 1) * bay - 0.016
        shelves = (
            (0.52, 0.97, 1.47, 2.12) if b % 2 == 0 and b < 4 else (0.4, 0.98, 2.12)
        )
        if b >= 4:
            shelves = (0.48, 0.88, 2.12)
        for z in shelves:
            box(m, x0, x1, back + 0.035, front, z, z + 0.026, inside)
        if b in (0, 2):
            if variant == "E" and b == 2:
                storage(m, images, x, 2.15, pink)
                clothes(m, images, x, 2.08, 1.02, (cream, green, white, cream))
            else:
                storage(m, images, x, 2.15, (172, 155, 77))
                folded(m, images, x, 1.5, (blue, white, pink))
                storage(m, images, x, 1.0, (128, 64, 36))
                storage(m, images, x, 0.55, (145, 65, 34))
                folded(m, images, x, 0.13, (white, white, cream, white))
        elif b in (1, 3):
            storage(m, images, x, 2.15, (156, 153, 163) if b == 1 else (162, 143, 157))
            clothes(m, images, x, 2.08, 1.10, (cream, white, green, pink, purple))
            for dz in range(3):
                z = 0.43 + dz * 0.18
                box(
                    m,
                    x - 0.06,
                    x + 0.06,
                    front + 0.013,
                    front + 0.031,
                    z + 0.10,
                    z + 0.118,
                    edge,
                )
                box(m, x0, x1, -0.21, front + 0.003, z, z + 0.174, wood)
                box(m, x0, x1, front + 0.004, front + 0.012, z + 0.168, z + 0.176, edge)
            storage(m, images, x, 0.13, (181, 179, 152))
        elif b == 4:
            storage(m, images, x, 2.15, (151, 149, 132))
            clothes(m, images, x, 2.08, 1.15, (cream, cream, purple, white))
            folded(m, images, x, 0.91, (pink, blue, white))
            folded(m, images, x, 0.13, (white, white, blue, white))
            clothes(
                m,
                images,
                x,
                0.82,
                0.33,
                ((112, 119, 124), (98, 109, 121), (139, 149, 151)),
            )
        else:
            clothes(m, images, x, 2.08, 1.22, (pink, cream, (154, 93, 141), purple))
            folded(m, images, x, 0.91, (pink, white, blue))
            folded(m, images, x, 0.52, (white, cream, white))
            folded(m, images, x, 0.13, (cream, white))
            storage(m, images, x, 2.15, (102, 62, 61))
            # Two visible small handbags on the upper shelf.
            for dx, col in ((-0.10, (154, 58, 124)), (0.10, (201, 110, 79))):
                k = solid(images, "bag_" + str(col), col)
                box(m, x + dx - 0.065, x + dx + 0.065, 0.03, 0.20, 2.17, 2.28, k)
                m.segment(
                    (x + dx - 0.04, 0.11, 2.28),
                    (x + dx - 0.04, 0.11, 2.34),
                    0.011,
                    k,
                    6,
                )
                m.segment(
                    (x + dx + 0.04, 0.11, 2.28),
                    (x + dx + 0.04, 0.11, 2.34),
                    0.011,
                    k,
                    6,
                )
                m.segment(
                    (x + dx - 0.04, 0.11, 2.34),
                    (x + dx + 0.04, 0.11, 2.34),
                    0.011,
                    k,
                    6,
                )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furniture_1_{i}" for i in range(112, 118)
    }:
        return None
    variant = props["Facing"]
    (gx, gy), cells = canonical_grid(props)
    nx, ny = gx - min(p[0] for p in cells), gy - min(p[1] for p in cells)
    # Select one stable source top for all slices when caller supplies full art.
    if source_art and "shisan_furniture_1_112" in source_art:
        values, image = source_art["shisan_furniture_1_112"]
    m = (
        whole(images, image, values, variant)
        .transformed(dx=-nx, dy=-ny)
        .transformed(0 if variant == "S" else 270)
    )
    return (
        partition(m, props),
        "Open six-bay walnut wardrobe with brass edges, shelves, drawers and volumetric contents",
    )
