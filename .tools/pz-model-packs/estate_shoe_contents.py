"""Stocked-state shoes for the Estate MEC cubbies."""

import math
from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(index, values, image, images):
    if index not in (43, 45):
        raise ValueError(index)
    mirror = index == 45
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    if mirror:
        canvas = canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            canvas.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST,
        )
    mesh = Mesh()
    for j, (base, height) in enumerate(
        ((0.523, 0.138), (0.270, 0.15), (0.032, 0.15))
    ):
        # In this oblique view each shelf runs along a line of constant y + x/2.
        low, high = ((204, 222), (224, 241), (243, 260))[j]
        points = [
            (x, y)
            for x in range(68, 98)
            for y in range(159, 223)
            if low <= y + x / 2 < high and canvas.getpixel((x, y))[3] >= 65
        ]
        if not points:
            raise ValueError((index, j))
        x0 = min(x for x, y in points)
        x1 = max(x for x, y in points)
        y0 = min(y for x, y in points)
        y1 = max(y for x, y in points)
        key = f"estate_mec_shoe_{index}_{j}"
        patch = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                p = min(points, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                patch.putpixel((x - x0, y - y0), (*canvas.getpixel(p)[:3], 255))
        images[key] = patch
        rings = []
        for u, width, top in (
            (0, 0.04, 0.29),
            (0.07, 0.082, 0.42),
            (0.29, 0.10, 0.46),
            (0.50, 0.096, 0.70),
            (0.76, 0.085, 1),
            (0.96, 0.061, 0.94),
            (1, 0.035, 0.81),
        ):
            cx = -0.014
            cy = -0.028 - 0.392 * u
            # Rounded toe, raised heel and narrow leather sole.
            ring = [
                (cx + w * width, cy, base + h * height)
                for w, h in (
                    (-0.68, 0),
                    (0.68, 0),
                    (1, 0.18),
                    (0.85, top * 0.80),
                    (0.36, top),
                    (-0.36, top),
                    (-0.85, top * 0.80),
                    (-1, 0.18),
                )
            ]
            rings.append(ring)

        def face(pts):
            uv = []
            for x, y, z in pts:
                s = 64 + 64 * (x - y)
                t = 224 + 32 * (x + y) - K * z
                uv.append(
                    (
                        max(0, min(1, (s - x0) / (x1 - x0))),
                        max(0, min(1, (t - y0) / (y1 - y0))),
                    )
                )
            if mirror:
                pts = [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in pts[::-1]]
                uv = uv[::-1]
            mesh.face(pts, key, uv)

        face(rings[0][::-1])
        face(rings[-1])
        for front, back in zip(rings, rings[1:]):
            for k in range(8):
                n = (k + 1) % 8
                face([front[k], front[n], back[n], back[k]])
    return (
        mesh,
        "Source-textured shoes on the three MEC shelves when the container is stocked.",
    )
