"""Open precast concrete casing with rounded lip and four embedded lifting eyes."""

import math
from PIL import Image, ImageFilter
from model_geometry import Mesh

PREFIX = "industrial_concrete_casing_"
NAME = "shisan_furniture_5_112"


def assets(images, image, values, offset):
    outer = PREFIX + "concrete"
    inner = PREFIX + "inner"
    rust = PREFIX + "rust"
    if outer not in images:
        median = tuple(
            sorted(p[j] for p in image.crop((30, 55, 65, 84)).getdata())[35 * 29 // 2]
            for j in range(3)
        )
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(image, (values[4], values[5]))
        for key, radius, start, z0, z1, height in (
            (outer, 0.55, 0, 0.04, 0.72, 64),
            (inner, 0.455, math.pi, 0.35, 0.72, 40),
        ):
            patch = Image.new("RGBA", (80, height), median + (255,))
            valid = 0
            for y in range(height):
                z = z1 - (z1 - z0) * y / (height - 1)
                for x in range(80):
                    angle = start + math.pi / 2 * x / 79
                    wx, wy = radius * math.cos(angle), radius * math.sin(angle)
                    sx = round(64 * (wx - wy) + 64 + offset[0])
                    sy = round(224 + 32 * (wx + wy) - 78.383666 * z + offset[1])
                    color = canvas.getpixel((sx, sy))
                    if color[3] >= 240 and max(color[:3]) - min(color[:3]) < 60:
                        patch.putpixel((x, y), color)
                        valid += 1
            if valid < patch.width * patch.height * 0.90:
                raise ValueError("Concrete surface projection misses original paint")
            blur = patch.filter(ImageFilter.GaussianBlur(7))
            for y in range(height):
                for x in range(80):
                    color = patch.getpixel((x, y))
                    low = blur.getpixel((x, y))
                    patch.putpixel(
                        (x, y),
                        tuple(
                            min(
                                255,
                                max(
                                    0,
                                    round(
                                        (
                                            median[j]
                                            + 0.85 * (color[j] - low[j])
                                            + 0.20 * (low[j] - median[j])
                                        )
                                        * 1.10
                                    ),
                                ),
                            )
                            for j in range(3)
                        )
                        + (255,),
                    )
            if key == inner:
                tiled = Image.new("RGBA", (80, height * 2))
                tiled.paste(patch, (0, 0))
                tiled.paste(patch, (0, height))
                patch = tiled
            images[key] = patch
        sample = image.crop((14, 37, 19, 40))
        pixels = [
            p
            for p in sample.getdata()
            if p[3] > 245 and p[0] > p[1] * 1.2 and p[0] > p[2] * 1.2
        ]
        if not pixels:
            raise ValueError("Source lifting-eye rust sample is missing")
        rgb = tuple(sorted(p[j] for p in pixels)[len(pixels) // 2] for j in range(3))
        images[rust] = Image.new("RGBA", (8, 8), rgb + (255,))
    return outer, inner, rust


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    outer, inner, rust = (PREFIX + "concrete", PREFIX + "inner", PREFIX + "rust")
    m = Mesh()
    sides = 40
    # Clockwise radius/Z section closes the wall without capping the central bore.
    profile = [
        (0.54, 0),
        (0.465, 0),
        (0.455, 0.02),
        (0.455, 0.74),
        (0.47, 0.77),
        (0.54, 0.77),
        (0.55, 0.735),
        (0.55, 0.02),
    ]
    for k, (r, z) in enumerate(profile):
        rr, zz = profile[(k + 1) % len(profile)]
        key = inner if k in (1, 2, 3) else outer
        for i in range(sides):
            a = i * math.tau / sides
            b = (i + 1) * math.tau / sides
            points = [
                (r * math.cos(a), r * math.sin(a), z),
                (rr * math.cos(a), rr * math.sin(a), zz),
                (rr * math.cos(b), rr * math.sin(b), zz),
                (r * math.cos(b), r * math.sin(b), z),
            ]
            u = (i % (sides // 4)) / (sides // 4)
            v = (i % (sides // 4) + 1) / (sides // 4)
            uv = [
                (u, 1 - z / 0.77),
                (u, 1 - zz / 0.77),
                (v, 1 - zz / 0.77),
                (v, 1 - z / 0.77),
            ]
            if abs(z - zz) < 1e-9:
                uv = [((x + 0.55) / 1.1, (y + 0.55) / 1.1) for x, y, z in points]
            m.face(points, key, uv)
    # Four tangential U-shaped lifting loops are embedded into the top annulus.
    path = [
        (-0.04, 0.752),
        (-0.04, 0.788),
        (-0.025, 0.807),
        (0.025, 0.807),
        (0.04, 0.788),
        (0.04, 0.752),
    ]
    for i in range(4):
        a = i * math.tau / 4
        cx, cy = 0.505 * math.cos(a), 0.505 * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        points = [(cx + u * tx, cy + u * ty, z) for u, z in path]
        for p, q in zip(points, points[1:]):
            m.segment(p, q, 0.007, rust, 8)
    m.smooth((outer, inner))
    # Preserve the single source sprite's tile anchor without moving the floor.
    pixels = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for ps, _, _ in m.faces
        for x, y, z in ps
    ]
    bounds = [min(p[j] for p in pixels) for j in (0, 1)] + [
        max(p[j] for p in pixels) for j in (0, 1)
    ]
    a = (values[4] + values[2] / 2 - (bounds[0] + bounds[2]) / 2) / 64
    b = (values[5] + values[3] / 2 - (bounds[1] + bounds[3]) / 2) / 32
    assets(images, image, values, (a * 64, b * 32))
    return (
        m.transformed(dx=(a + b) / 2, dy=(b - a) / 2),
        "Open thick-walled precast concrete ring with beveled rim, rough source finish and four rusty U-shaped lifting eyes",
    )
