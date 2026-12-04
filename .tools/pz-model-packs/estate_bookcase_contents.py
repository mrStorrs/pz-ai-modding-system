"""Individually source-mapped books on the Estate RF-BE02 shelving."""

import math
from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(index, values, image, images):
    if index != 51:
        raise ValueError(index)
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    mesh = Mesh()

    def project(point):
        x, y, z = point
        return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z

    def book(j, s, t, span, length, height, z, lean):
        # (s,t) is the lower corner where the spine meets the outward cover.
        reserved = min(abs(lean), span * 0.45)
        lean = math.copysign(reserved, lean)
        shift = max(0, -lean)
        s += shift
        t -= shift / 2
        span -= reserved + 0.05
        x = (s - 64) / 128 + (t - 224 + K * z) / 64
        y = x - (s - 64) / 64
        w = span / 64
        d = min(length / 64, x + 0.3931)
        h = height / K
        a, b, c, e = (x - d, y - w, z), (x, y - w, z), (x, y, z), (x - d, y, z)
        f, g, k, l = [(xx, yy - lean / 64, zz + h) for xx, yy, zz in (a, b, c, e)]
        faces = (
            (a, e, c, b),
            (f, g, k, l),
            (a, b, g, f),
            (e, l, k, c),
            (a, f, l, e),
            (b, c, k, g),
        )
        spine_color = None
        for side in (5, 1, 3, 0, 2, 4):
            quad = faces[side]
            corners = [project(p) for p in quad]
            key = f"estate_rf_{index}_book_{j}_{side}"
            if side in (0, 2, 4) or (side == 3 and j not in (0, 10, 21)):
                images[key] = Image.new("RGBA", (2, 2), spine_color)
            else:
                tl, tr, br, bl = corners
                sw = max(2, round(math.dist(tl, tr)))
                sh = max(2, round(math.dist(tl, bl)))
                tex = src.transform(
                    (sw, sh),
                    Image.Transform.QUAD,
                    (*tl, *bl, *br, *tr),
                    Image.Resampling.NEAREST,
                )
                pixels = [p for p in tex.getdata() if p[3] >= 160]
                if not pixels:
                    raise ValueError((index, j, side))
                rgb = tuple(
                    sorted(p[k] for p in pixels)[len(pixels) // 2] for k in range(3)
                ) + (255,)
                if side == 5:
                    spine_color = rgb
                for iy in range(sh):
                    for ix in range(sw):
                        p = tex.getpixel((ix, iy))
                        tex.putpixel((ix, iy), (*p[:3], 255) if p[3] >= 160 else rgb)
                images[key] = tex
            mesh.face(quad, key, [(0, 0), (1, 0), (1, 1), (0, 1)])

    # Each entry records the visible spine span, cover depth, height and lean in source pixels.
    groups = (
        (
            0.1379,
            28,
            224,
            [
                (5, 15, 26, 0),
                (5, 15, 27, 0),
                (5, 15, 26, 0),
                (7, 15, 26, 0),
                (5, 15, 24, 0),
                (5, 15, 32, 0),
                (5, 15, 32, 0),
                (5, 15, 32, 0),
                (6, 15, 32, 0),
                (6, 15, 32, 0),
            ],
        ),
        (
            0.8877,
            28,
            161,
            [
                (5, 14, 28, 0),
                (5, 14, 27, 4),
                (5, 14, 29, 0),
                (4, 14, 29, 0),
                (4, 14, 24, 0),
                (5, 14, 23, 0),
                (6, 14, 29, 0),
                (5, 14, 29, 0),
                (5, 14, 30, 0),
                (5, 14, 29, 0),
                (6, 14, 26, 0),
            ],
        ),
        (
            1.6005,
            28,
            107,
            [
                (5, 14, 23, 0),
                (4, 14, 28, 0),
                (4, 14, 28, 0),
                (5, 14, 28, 0),
                (8, 17, 32, 0),
                (6, 14, 24, -5),
                (6, 14, 25, 0),
                (6, 14, 26, 0),
                (5, 14, 26, 0),
                (5, 14, 26, 0),
            ],
        ),
    )
    j = 0
    for z, s, t, specs in groups:
        for span, depth, height, lean in specs:
            book(j, s, t, span, depth, height, z, lean)
            s += span
            t -= span / 2
            j += 1
    return (
        mesh,
        "Three rows of individually source-textured volumes on the stocked bookcase.",
    )
