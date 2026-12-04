"""Finite tabletop bottles and potted flowers from the Ro-Miku MD-LD art."""

import itertools
import math
from bisect import bisect_left

import numpy as np
from model_geometry import Mesh
from PIL import Image

PREFIX = "estate_mdld_recordbox"
SURFACE_Z = 34 / 96 * 2.4494896
SIDES = 12


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n) if length else (0, 0, 0)


def _loft(mesh, center, rings, material, sides=16, exponent=4):
    cx, cy = center
    rows = []
    for z, rx, ry in rings:
        row = []
        for i in range(sides):
            angle = math.tau * i / sides
            ca, sa = math.cos(angle), math.sin(angle)
            row.append(
                (
                    cx + rx * math.copysign(abs(ca) ** (2 / exponent), ca),
                    cy + ry * math.copysign(abs(sa) ** (2 / exponent), sa),
                    z,
                )
            )
        rows.append(row)
    mesh.face(rows[0][::-1], material)
    mesh.face(rows[-1], material)
    for lower, upper in itertools.pairwise(rows):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _vase(mesh, center, z0, material, sides=16):
    x, y = center
    z1 = z0 + 0.225
    zfloor = z0 + 0.035
    outer0 = [
        (
            x + 0.119 * math.cos(math.tau * i / sides),
            y + 0.119 * math.sin(math.tau * i / sides),
            z0,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x + 0.132 * math.cos(math.tau * i / sides),
            y + 0.132 * math.sin(math.tau * i / sides),
            z1,
        )
        for i in range(sides)
    ]
    outer_rim = [
        (
            x + 0.138 * math.cos(math.tau * i / sides),
            y + 0.138 * math.sin(math.tau * i / sides),
            z1 - 0.006,
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            x + 0.108 * math.cos(math.tau * i / sides),
            y + 0.089 * math.sin(math.tau * i / sides),
            z1,
        )
        for i in range(sides)
    ]
    inner0 = [
        (
            x + 0.080 * math.cos(math.tau * i / sides),
            y + 0.068 * math.sin(math.tau * i / sides),
            zfloor,
        )
        for i in range(sides)
    ]
    mesh.face(outer0[::-1], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], material)
        mesh.face([outer1[i], outer1[j], outer_rim[j], outer_rim[i]], material)
        mesh.face([outer_rim[i], outer_rim[j], inner1[j], inner1[i]], material)
        mesh.face([inner1[i], inner1[j], inner0[j], inner0[i]], material)
    mesh.face(inner0, material)


def _flower(mesh, center, material, center_material, petals=4):
    x, y, z = center
    phase = (round((x * 997 + y * 433) * 10) % 12) * math.tau / 12
    for i in range(petals):
        angle = phase + math.tau * i / petals
        px = x + 0.020 * math.cos(angle)
        py = y + 0.020 * math.sin(angle)
        part = Mesh()
        part.ellipsoid(0, 0, 0, 0.026, 0.021, 0.021, material, sides=7, rings=3)
        mesh.add(
            part.transformed(
                degrees=math.degrees(angle),
                dx=px,
                dy=py,
                dz=z + 0.009 * math.sin(angle),
            )
        )
    mesh.ellipsoid(
        x, y, z + 0.004, 0.016, 0.015, 0.013, center_material, sides=7, rings=3
    )


def _leaf(mesh, start, end, material, width=0.025):
    a, b = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    delta = b - a
    angle = math.degrees(math.atan2(delta[1], delta[0]))
    midpoint = (a + b) / 2
    midpoint[2] = a[2] + 0.002
    length = float(np.linalg.norm(delta[:2]))
    leaf = Mesh()
    leaf.ellipsoid(0, 0, 0, length * 0.58, width, 0.012, material, sides=5, rings=2)
    mesh.add(
        leaf.transformed(degrees=angle, dx=midpoint[0], dy=midpoint[1], dz=midpoint[2])
    )


def _jug(mesh, images, art, name, kind):
    purple = kind == "purple"
    facing_right = name.endswith("_23")
    vals, cropped = art[name]
    # The purple jug in the west view exposes the complete printed face.
    _, donor = art["robin_furniture04_23"]
    front = donor.crop((42, 6, 68, 55)).convert("RGBA")
    donor_pixels = list(front.getdata())
    plastic = [
        (r, g, b)
        for r, g, b, a in donor_pixels
        if a >= 200 and min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 29
    ]
    shade = tuple(int(np.median([p[i] for p in plastic])) for i in range(3))
    salmon = [
        (r, g, b)
        for r, g, b, a in cropped.getdata()
        if a >= 200 and 105 < g < 200 and r > g + 22 and g - 10 < b < g + 14
    ]
    lilac = [
        (r, g, b) for r, g, b, a in donor_pixels if a >= 200 and b > r + 8 and r > g + 5
    ]
    salmon.sort(key=sum)
    lilac_levels = sorted(map(sum, lilac))
    if not (salmon and lilac_levels):
        raise ValueError("Missing detergent label palette")
    body = Image.new("RGBA", (26, 49))
    back = Image.new("RGBA", (26, 49))
    for y in range(49):
        for x in range(26):
            r, g, b, a = front.getpixel((x, y))
            is_print = y > 19 and a >= 160 and b > r + 6 and r > g + 4
            valid = a >= 170 and min(r, g, b) > 145 and max(r, g, b) - min(r, g, b) < 36
            neutral = (r, g, b) if valid and max(r, g, b) - min(r, g, b) < 22 else shade
            color = neutral
            if purple and y > 18 and 3 < x < 16 and not is_print:
                near = [
                    donor_pixels[yy * 26 + xx]
                    for yy in range(max(0, y - 2), min(49, y + 3))
                    for xx in range(max(0, x - 2), min(26, x + 3))
                ]
                ink = [
                    p
                    for p in near
                    if p[3] >= 170 and p[2] > p[0] + 8 and p[0] > p[1] + 4
                ]
                if len(ink) > len(near) * 0.62:
                    r, g, b = ink[len(ink) // 2][:3]
                    is_print = True
            if is_print:
                pos = bisect_left(lilac_levels, r + g + b) / len(lilac_levels)
                color = (
                    (r, g, b)
                    if purple
                    else salmon[min(len(salmon) - 1, int(pos * len(salmon)))]
                )
            body.putpixel((x, y), (*color, 255))
            donor_rgb = plastic[(y * 3 + x // 5) % len(plastic)]
            rear_rgb = tuple(
                round(0.84 * s + 0.16 * d) for s, d in zip(shade, donor_rgb)
            )
            back.putpixel((x, y), (*rear_rgb, 255))
    key = f"{PREFIX}_{kind}_{name[-2:]}"
    images[key] = body
    images[key + "_rear"] = back
    grip = key + "_grip"
    cavity = [
        pixel[:3]
        for pixel in donor.crop((59, 24, 65, 35)).getdata()
        if pixel[3] > 170 and pixel[2] > pixel[0] + 6 and pixel[0] < 160
    ]
    if not cavity:
        raise ValueError("Missing source shadow inside laundry jug handle")
    grip_image = Image.new("RGBA", (4, 4))
    grip_image.putdata([(*cavity[i % len(cavity)], 255) for i in range(16)])
    images[grip] = grip_image
    cap = f"{PREFIX}_{'lavender' if purple else 'pink'}"
    left = (42 if purple else 30) if facing_right else (12 if purple else 0)
    top = 5 if purple else 0
    base_x = vals[4] + left
    base_y = vals[5] + top
    total = (base_y + 49 - 224 + 78.383666 * SURFACE_Z) / 32

    def point(x, y, depth):
        sx = base_x + (x if facing_right else 25 - x)
        taper = min(1, max(0.35, (y - 6) / 12), max(0.68, (53 - y) / 6))
        depth = (depth + 0.095) * taper * (
            1 - 0.54 * min(1, abs((x - 12.5) / 12.5)) ** 3
        ) - 0.095
        depth += direction * (x - 12.5) * 0.003
        delta = (sx - 64) / 64
        return (
            (total + depth + delta) / 2,
            (total + depth - delta) / 2,
            SURFACE_Z + (49 - y) / 78.383666,
        )

    def face(verts, material, normal):
        pts = [point(x, y, d) for x, y, d in verts]
        uv = [(max(0, min(1, x / 25)), max(0, min(1, y / 48))) for x, y, _ in verts]
        if np.dot(_normal(pts), normal) < 0:
            pts.reverse()
            uv.reverse()
        mesh.face(pts, material, uv)

    # Each row describes the shell silhouette and the two edges of the grip opening.
    sections = [
        (9, 7, 14, None),
        (12, 4, 19, None),
        (16, 2, 23, None),
        (16.5, 1.8, 23.2, (17.6, 21.4)),
        (18, 1.35, 23.8, (16.6, 22.4)),
        (21, 0.6, 24.8, (16.6, 22.4)),
        (27, 0.4, 25, (16.6, 22.4)),
        (30, 0.3, 25, (16.6, 22.4)),
        (31.5, 0.22, 25, (17.6, 21.4)),
        (32, 0.2, 25, None),
        (45, 0.2, 25, None),
        (48, 1, 24, None),
        (49, 3, 22, None),
    ]

    def bands(row):
        _y, l, r, h = row
        if h is None:
            mid = min(r - 0.1, max(l + 0.1, 19.5))
            return [(l, mid), (mid, r)]
        return [(l, h[0]), (h[1], r)]

    direction = 1 if facing_right else -1
    for upper, lower in itertools.pairwise(sections):
        y0, l0, r0, h0 = upper
        y1, l1, r1, h1 = lower
        for (a, b), (c, d) in zip(bands(upper), bands(lower)):
            for dep, mat, norm in [
                (0, key, (1, 1, 0)),
                (-0.21, key + "_rear", (-1, -1, 0)),
            ]:
                for j in range(3):
                    t0, t1 = j / 3, (j + 1) / 3
                    face(
                        [
                            (a + (b - a) * t0, y0, dep),
                            (a + (b - a) * t1, y0, dep),
                            (c + (d - c) * t1, y1, dep),
                            (c + (d - c) * t0, y1, dep),
                        ],
                        mat,
                        norm,
                    )
        edges = [(l0, l1, -1), (r0, r1, 1)]
        if h0 or h1:
            p = h0 or (19.5, 19.5)
            q = h1 or (19.5, 19.5)
            edges.extend([(p[0], q[0], 1), (p[1], q[1], -1)])
        for index, (a, b, side) in enumerate(edges):
            face(
                [(a, y0, 0), (b, y1, 0), (b, y1, -0.21), (a, y0, -0.21)],
                grip if index >= 2 else key + "_rear",
                (direction * side, -direction * side, 0),
            )
    for row, sign in [(sections[0], 1), (sections[-1], -1)]:
        y, _l, r, _ = row
        for a, b in bands(row):
            for j in range(3):
                x0 = a + (b - a) * j / 3
                x1 = a + (b - a) * (j + 1) / 3
                face(
                    [(x0, y, 0), (x1, y, 0), (x1, y, -0.21), (x0, y, -0.21)],
                    key + "_rear",
                    (0, 0, sign),
                )
    cx, cy, z = point(10.5, 9, -0.06)
    _loft(
        mesh,
        (cx, cy),
        [
            (z - 0.007, 0.056, 0.052),
            (z + 0.015, 0.058, 0.055),
            (z + 0.045, 0.047, 0.044),
            (z + 0.049, 0.040, 0.039),
            (z + 0.119, 0.041, 0.039),
        ],
        cap,
        sides=14,
        exponent=2,
    )


def _build(images, name, art):
    mesh = Mesh()
    values, _image = art[name]
    right = name.endswith("_23")
    u = 18 if right else 48
    v = 46 if right else 60
    total = (values[5] + v - 5 - 224 + 78.383666 * SURFACE_Z) / 32

    def world(x, y, depth):
        difference = (values[4] + x - 64) / 64
        return (
            (depth + difference) / 2,
            (depth - difference) / 2,
            (224 + 32 * depth - values[5] - y) / 78.383666,
        )

    pot = world(u, v - 5, total)[:2]
    _vase(mesh, pot, SURFACE_Z, PREFIX + "_ceramic")
    mesh.frustum(*pot, SURFACE_Z + 0.199, 0.105, 0.105, 0.008, PREFIX + "_stem", 14)
    blooms = [
        (-14, -23),
        (-9, -29),
        (-9, -19),
        (-6, -37),
        (-2, -32),
        (0, -22),
        (2, -28),
        (6, -36),
        (8, -20),
        (11, -30),
        (14, -24),
        (15, -18),
        (4, -17),
        (-5, -24),
    ]
    for i, (ox, oy) in enumerate(blooms):
        offset = (-ox if right else ox) * 1.04
        tip = world(u + offset, v + oy * 1.06, total + 0.105 * math.sin(2.4 * i))
        root = (*pot, SURFACE_Z + 0.196)
        mesh.segment(root, tip, 0.006, PREFIX + "_stem", 5)
        for j in range(5):
            t = 0.54 + 0.095 * j
            start = tuple(a + (b - a) * t for a, b in zip(root, tip))
            end = (
                start[0] + 0.080 * math.cos(i + j * 2),
                start[1] + 0.078 * math.sin(i + j * 2),
                start[2] + 0.046 + 0.03 * math.sin(i * j),
            )
            _leaf(mesh, start, end, PREFIX + "_leaf", 0.032)
        blossom = Mesh()
        _flower(
            blossom,
            (0, 0, 0),
            PREFIX + ("_rose" if i % 3 == 0 else "_pink_flower"),
            PREFIX + "_rose_center",
            petals=5,
        )
        tilt = 0.55 + 0.30 * math.sin(i * 2.1)
        turn = i * 2.4
        ct, st = math.cos(tilt), math.sin(tilt)
        co, si = math.cos(turn), math.sin(turn)
        for pts, mat, uv in blossom.faces:
            transformed = []
            for x, y, z in pts:
                yr = y * ct - z * st
                transformed.append(
                    (
                        tip[0] + x * co - yr * si,
                        tip[1] + x * si + yr * co,
                        tip[2] + y * st + z * ct,
                    )
                )
            mesh.face(transformed, mat, uv)
    for kind in ("pink", "purple"):
        _jug(mesh, images, art, name, kind)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {
        "robin_furniture04_22",
        "robin_furniture04_23",
    }:
        return None
    if not source_art or not {"robin_furniture04_22", "robin_furniture04_23"}.issubset(
        source_art
    ):
        raise ValueError("Both laundry arrangement source facings are required")
    palette = {
        "pink": (224, 158, 156),
        "lavender": (173, 143, 211),
        "ceramic": (221, 219, 207),
        "stem": (67, 95, 55),
        "leaf": (67, 115, 66),
        "rose": (184, 47, 86),
        "pink_flower": (226, 124, 151),
        "rose_center": (204, 150, 155),
    }
    for material, rgb in palette.items():
        atlas_key = f"{PREFIX}_{material}"
        if atlas_key not in images:
            pixels = np.asarray(source_art["robin_furniture04_23"][1], dtype=int)
            dist = np.square(pixels[:, :, :3] - rgb).sum(axis=2)
            dist[pixels[:, :, 3] < 200] = 1000000
            peak = np.unravel_index(np.argmin(dist), dist.shape)
            field = Image.new("RGBA", (8, 8))
            for y in range(8):
                for x in range(8):
                    row = min(max(peak[0] + y - 4, 0), pixels.shape[0] - 1)
                    col = min(max(peak[1] + x - 4, 0), pixels.shape[1] - 1)
                    sample = (
                        pixels[row, col, :3]
                        if dist[row, col] < 3600
                        else pixels[peak][:3]
                    )
                    mix = 0.4 if material in ("lavender", "pink", "ceramic") else 0.8
                    color = (1 - mix) * pixels[peak][:3] + mix * sample
                    field.putpixel((x, y), (*map(int, color), 255))
            images[atlas_key] = field
    mesh = _build(images, name, source_art)
    return (
        mesh,
        "two capped detergent jugs with through handles and printed labels plus an open ceramic vase with rooted stems, closed leaves and individual petal-volume flowers",
    )
