"""Clothing, shoes and bags visible inside a stocked VSW wardrobe."""

import math
from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(index, values, image, images):
    if index not in (17, 19):
        raise ValueError(index)
    mirror = index == 19
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    if mirror:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            src.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST,
        )
    mesh = Mesh()

    def cropped(label, bounds):
        x0, y0, x1, y1 = bounds
        im = src.crop(bounds)
        eligible = [
            (x, y)
            for y in range(im.height)
            for x in range(im.width)
            if im.getpixel((x, y))[3] > 100
        ]
        if not eligible:
            raise ValueError((index, label))
        for y in range(im.height):
            for x in range(im.width):
                p = (
                    (x, y)
                    if im.getpixel((x, y))[3] > 100
                    else min(eligible, key=lambda p: math.dist(p, (x, y)))
                )
                im.putpixel((x, y), (*im.getpixel(p)[:3], 255))
        key = f"vsw_{index}_{label}"
        images[key] = im
        return key

    def unproject(s, t, x):
        y = x - (s - 64) / 64
        return (x, y, (224 + 32 * (x + y) - t) / K)

    def face(pts, key, bounds):
        a, b, c, d = bounds
        uv = [
            (
                max(0, min(1, (64 + 64 * (x - y) - a) / (c - a - 1))),
                max(0, min(1, (224 + 32 * (x + y) - K * z - b) / (d - b - 1))),
            )
            for x, y, z in pts
        ]
        mesh.face(pts, key, uv)

    # Rounded horizontal sections follow the shoulders and folded hem of the coat.
    cloth_bounds = (49, 113, 74, 192)
    cloth = cropped("coat", cloth_bounds)
    rings = []
    for t, lo, hi, thick in (
        (118, 55, 60, 0.032),
        (122, 51, 66, 0.048),
        (132, 50, 71, 0.060),
        (143, 50, 73, 0.061),
        (159, 52, 71, 0.059),
        (177, 52, 70, 0.057),
        (188, 55, 68, 0.050),
    ):
        ring = []
        for u, depth in (
            (0, 0.3),
            (0.13, 0),
            (0.50, 0.04),
            (0.87, 0),
            (1, 0.3),
            (0.94, 0.82),
            (0.66, 1),
            (0.28, 0.95),
            (0.05, 0.80),
        ):
            s = lo + u * (hi - lo)
            p = unproject(s, t - (s - (lo + hi) / 2) * 0.22, 0.082)
            ring.append((p[0] - depth * thick, p[1], p[2]))
        rings.append(ring)
    face(rings[0][::-1], cloth, cloth_bounds)
    face(rings[-1], cloth, cloth_bounds)
    for top, bottom in zip(rings, rings[1:]):
        for k in range(len(top)):
            n = (k + 1) % len(top)
            face([top[k], top[n], bottom[n], bottom[k]], cloth, cloth_bounds)
    metal = cropped("hanger", (52, 116, 58, 125))
    cy = rings[0][2][1]
    rail_x = -0.14625
    mesh.segment((rail_x, cy, 1.53), (rail_x + 0.018, cy, 1.49), 0.008, metal, 7)
    mesh.segment((rail_x + 0.018, cy, 1.49), rings[0][2], 0.009, metal, 7)

    def bag(label, s0, s1, xfront, base, height, depth, bounds):
        key = cropped(label, bounds)
        y0 = xfront - (s1 - 64) / 64
        y1 = xfront - (s0 - 64) / 64
        rings = []
        for z, pinch in (
            (base, 0.013),
            (base + 0.016, 0),
            (base + height - 0.014, 0.008),
            (base + height, 0.016),
        ):
            ring = [
                (xfront + dx, y, z)
                for dx, y in (
                    (-depth + pinch, y0 + 0.020 + pinch),
                    (-depth + 0.022, y0 + pinch),
                    (-0.018, y0 + pinch),
                    (-pinch, y0 + 0.020 + pinch),
                    (-pinch, y1 - 0.020 - pinch),
                    (-0.018, y1 - pinch),
                    (-depth + 0.022, y1 - pinch),
                    (-depth + pinch, y1 - 0.020 - pinch),
                )
            ]
            rings.append(ring)
        face(rings[0][::-1], key, bounds)
        face(rings[-1], key, bounds)
        for lower, upper in zip(rings, rings[1:]):
            for k in range(8):
                n = (k + 1) % 8
                face([lower[k], lower[n], upper[n], upper[k]], key, bounds)
        return (xfront - depth * 0.52, (y0 + y1) / 2, base + height), key

    (x, y, z), bag_key = bag(
        "handbag", 79, 93, 0.044, 0.958, 0.175, 0.105, (78, 125, 93, 144)
    )
    arch = [
        (
            x,
            y + 0.069 * math.cos(i * math.pi / 8),
            z + 0.312 * math.sin(i * math.pi / 8),
        )
        for i in range(9)
    ]
    strap = cropped("strap", (82, 104, 86, 122))
    for a, b in zip(arch, arch[1:]):
        mesh.segment(a, b, 0.014, strap, 7)
    (x, y, z), case_key = bag(
        "case", 77, 93, 0.032, 0.065, 0.431, 0.143, (78, 178, 94, 209)
    )
    for d in (-0.071, 0.071):
        mesh.segment((x, y + d, z), (x, y + d, z + 0.291), 0.012, case_key, 7)
    mesh.segment(
        (x, y - 0.071, z + 0.291), (x, y + 0.071, z + 0.291), 0.012, case_key, 7
    )
    for j, (s, h) in enumerate(((55, 0.131), (64, 0.107))):
        bounds = (49 + j * 8, 198, 62 + j * 7, 224)
        key = cropped("shoe_" + str(j), bounds)
        cy = -0.041 - (s - 64) / 64
        rings = []
        for dx, rad, top in (
            (-0.16, 0.032, h),
            (-0.12, 0.048, h),
            (-0.054, 0.050, 0.067),
            (0.036, 0.052, 0.051),
            (0.08, 0.042, 0.045),
            (0.10, 0.017, 0.030),
        ):
            rings.append(
                [
                    (-0.045 + dx, cy + rad * a, 0.065 + top * b)
                    for a, b in (
                        (-0.65, 0),
                        (0.65, 0),
                        (1, 0.30),
                        (0.72, 0.80),
                        (0, 1),
                        (-0.72, 0.80),
                        (-1, 0.30),
                    )
                ]
            )
        face(rings[0][::-1], key, bounds)
        face(rings[-1], key, bounds)
        for low, high in zip(rings, rings[1:]):
            for k in range(7):
                n = (k + 1) % 7
                face([low[k], low[n], high[n], high[k]], key, bounds)
    if mirror:
        reflected = Mesh()
        for pts, key, uv in mesh.faces:
            reflected.face(
                [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in pts[::-1]],
                key,
                uv[::-1],
            )
        mesh = reflected
    return (
        mesh,
        "Hanging coat, handbag, handled case and shoes in the stocked wardrobe.",
    )
