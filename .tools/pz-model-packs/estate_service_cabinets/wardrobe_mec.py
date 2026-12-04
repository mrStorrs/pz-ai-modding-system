"""Source-fitted shoe cubbies and adjacent open umbrella stand."""

import math
from PIL import Image
from model_geometry import Mesh

K = 78.383666


def project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def ground(s, t):
    x = (s - 64) / 128 + (t - 224) / 64
    return x, x - (s - 64) / 64


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in (
        "robin_furniture01_42",
        "robin_furniture01_44",
    ):
        return None
    mirror = name.endswith("_44")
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

    def finish(label, box):
        key = name + "_" + label
        images[key] = src.crop(box).convert("RGB").convert("RGBA")
        return key

    trim = finish("teal_frame", (69, 171, 70, 184))
    inside = finish("shelf_inside", (78, 169, 81, 175))
    dark = finish("slat_edge", (65, 173, 66, 188))
    wood = finish("shaft", (30, 129, 32, 138))
    cloth = [
        finish("canopy_" + str(i), area)
        for i, area in enumerate(
            [
                (27, 152, 29, 155),
                (39, 157, 42, 160),
                (38, 166, 41, 168),
                (30, 160, 32, 163),
            ]
        )
    ]

    def box(xa, xb, ya, yb, za, zb, key):
        mesh.box(xa, xb, ya, yb, za, zb, key)

    x, y = ground(65, 230)
    x0 = x - 0.55
    y0 = y - 0.548
    h = 0.785
    t = 0.032
    # The three shoe cubbies face along positive X.
    box(x0, x, y0, y, 0, t, trim)
    box(x0, x, y0, y, h - t, h, dark)
    top_key = name + "_striped_top"
    images[top_key] = src.transform(
        (48, 46),
        Image.Transform.QUAD,
        (64, 132, 31, 149, 65, 167, 99, 150),
        Image.Resampling.NEAREST,
    )
    roof = images[top_key]
    for column in range(roof.width):
        for row in range(roof.height):
            pixel = roof.getpixel((column, row))
            if pixel[3] < 220 or max(pixel[:3]) - min(pixel[:3]) > 14:
                row_samples = [roof.getpixel((i, row)) for i in range(roof.width)]
                grey = next(
                    (
                        c
                        for c in row_samples[20:]
                        if c[3] > 220 and max(c[:3]) - min(c[:3]) < 12
                    ),
                    (52, 51, 49, 255),
                )
                roof.putpixel((column, row), grey)
    pts, _, _ = mesh.faces[-5]
    mesh.faces[-5] = (pts, top_key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for lo, hi in ((y0, y0 + t), (y - t, y)):
        box(x0, x, lo, hi, t, h - t, trim)
        # The back and side sheets keep the dark worn finish around the teal opening.
        face = -4 if lo == y0 else -3
        pts, _, uv = mesh.faces[face]
        mesh.faces[face] = (pts, dark, uv)
    box(x0, x0 + t, y0 + t, y - t, t, h - t, inside)
    for shelf in (0.270, 0.523):
        box(x0 + t, x - 0.012, y0 + t, y - t, shelf - t, shelf, inside)
    xx, yy = ground(41, 240)
    xx0 = xx - 0.478
    yy0 = yy - 0.337
    hh = 0.727
    box(xx0, xx, yy0, yy, 0, 0.040, trim)
    for a in (xx0, xx - t):
        for b in (yy0, yy - t):
            box(a, a + t, b, b + t, 0.04, hh, trim)
    for a in (xx0, xx - t):
        box(a, a + t, yy0 + t, yy - t, hh - t, hh, trim)
    for b in (yy0, yy - t):
        box(xx0 + t, xx - t, b, b + t, hh - t, hh, trim)
    box(xx0 + 0.002, xx0 + 0.020, yy0 + t, yy - t, 0.042, hh - t, inside)
    box(xx0 + t, xx - t, yy0 + 0.002, yy0 + 0.020, 0.042, hh - t, inside)
    for a in (-.237, -.060):
        box(a - 0.005, a + 0.005, yy0 + t, yy - t, hh - 0.020, hh, dark)
    for j in range(11):
        z = 0.071 + j * 0.059
        box(xx - 0.023, xx, yy0 + t, yy - t, z, z + 0.036, dark)
    for j, (s, base_t) in enumerate(((30, 221), (41, 225))):
        cx, cy = ground(s, base_t)
        bottom = (cx, cy, 0.040)
        top = (cx + 0.025, cy, 0.99 + j * 0.012)
        mesh.segment(bottom, top, 0.013, wood, 8)
        mesh.segment(top, (cx + 0.033 + j * 0.010, cy, 1.25 - j * 0.03), 0.019, wood, 8)
        # Folded panels gather to the pointed tip at the bottom.
        rings = []
        for z, radius in (
            (0.07, 0.009),
            (0.42, 0.062),
            (0.69, 0.047),
            (0.78, 0.073),
            (0.92, 0.057),
        ):
            ring = []
            for k in range(12):
                angle = k * math.tau / 12
                radius_k = radius * (1 if k % 2 else 0.75)
                ring.append(
                    (
                        cx + radius_k * math.cos(angle),
                        cy + radius_k * math.sin(angle),
                        z,
                    )
                )
            rings.append(ring)
        fabric_key = f"{name}_umbrella_{j}"
        bounds = (s - 6, 143, s + 7, 220)
        fabric = src.crop(bounds)
        # Edge-on folds can project into the holder or its turquoise rails.
        for row in range(fabric.height):
            for column in range(fabric.width):
                color = fabric.getpixel((column, row))
                if color[3] < 200 or (
                    color[1] > color[0] * 1.8 and color[2] > color[0] * 1.7
                ):
                    fabric.putpixel(
                        (column, row),
                        images[cloth[(column // 3 + j) % 4]].getpixel((0, 0)),
                    )
        images[fabric_key] = fabric
        for band, (low, high) in enumerate(zip(rings, rings[1:])):
            for k in range(12):
                n = (k + 1) % 12
                pts = [low[k], low[n], high[n], high[k]]
                angle = (k + 0.5) * math.tau / 12
                if math.cos(angle) + math.sin(angle) > 0.4:
                    uv = [
                        (
                            max(0, min(1, (a - bounds[0]) / (fabric.width - 1))),
                            max(0, min(1, (b - bounds[1]) / (fabric.height - 1))),
                        )
                        for a, b in map(project, pts)
                    ]
                    mesh.face(pts, fabric_key, uv)
                else:
                    mesh.face(pts, cloth[(k // 2 + band + j) % 4])
        for k in range(1, 11):
            mesh.face([rings[-1][0], rings[-1][k], rings[-1][k + 1]], cloth[j])
            mesh.face([rings[0][0], rings[0][k + 1], rings[0][k]], cloth[j])
    if mirror:
        other = Mesh()
        for pts, key, uv in mesh.faces:
            other.face(
                [(b - 1.5 / 64, a + 1.5 / 64, z) for a, b, z in pts[::-1]],
                key,
                uv[::-1],
            )
        mesh = other
    return (
        mesh,
        "Three shoe cubbies beside an open slatted stand holding two folded umbrellas.",
    )
