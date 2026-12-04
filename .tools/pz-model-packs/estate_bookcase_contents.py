"""Individually source-mapped books on the Estate RF-BE02 shelving."""

import math
from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(index, values, image, images):
    if index not in (49, 51):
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
            if side in (0, 2, 4) or (side == 3 and j not in exposed):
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
    exposed = (0, 10, 21)
    if index == 49:
        groups = (
            (
                0.1379,
                30,
                225,
                [
                    (4, 17, 27, 0),
                    (4, 17, 27, 0),
                    (6, 17, 29, 0),
                    (5, 17, 29, 0),
                    (5, 17, 29, 0),
                ],
            ),
            (
                0.8877,
                41,
                156,
                [
                    (6, 15, 25, 3),
                    (5, 15, 29, 0),
                    (4, 15, 28, 0),
                    (5, 15, 29, 0),
                    (6, 14, 31, 0),
                    (5, 15, 34, 0),
                    (5, 15, 34, 0),
                    (5, 16, 25, 0),
                ],
            ),
            (
                1.6005,
                25,
                108,
                [
                    (4, 15, 26, 0),
                    (5, 15, 25, 0),
                    (6, 15, 25, 0),
                    (3, 15, 25, 0),
                    (4, 16, 32, 0),
                    (4, 16, 32, 0),
                    (4, 16, 32, 0),
                    (4, 16, 32, 0),
                    (4, 16, 32, 0),
                    (5, 16, 32, 0),
                    (6, 16, 28, -3),
                ],
            ),
        )
        exposed = (0, 5, 13)
    j = 0
    for z, s, t, specs in groups:
        for span, depth, height, lean in specs:
            book(j, s, t, span, depth, height, z, lean)
            s += span
            t -= span / 2
            j += 1
    if index == 49:

        def center(s, t, z):
            x = (s - 64) / 128 + (t - 224 + K * z) / 64
            return x, x - (s - 64) / 64

        def finish(label, bounds):
            key = f"estate_rf_{index}_{label}"
            images[key] = src.crop(bounds).convert("RGB").convert("RGBA")
            return key

        metal = finish("globe_stand", (24, 157, 28, 160))
        base = 0.8877
        cx, cy = center(26, 160, base)
        mesh.frustum(cx, cy, base, 0.098, 0.094, 0.017, metal, 12)
        mesh.frustum(cx, cy, base + 0.017, 0.060, 0.027, 0.040, metal, 12)
        mesh.segment((cx, cy, base + 0.057), (cx, cy, base + 0.260), 0.014, metal, 9)
        radius = 0.158
        cz = base + 0.389
        globe = finish("world_map", (11, 114, 43, 147))
        rings = []
        for lat in range(1, 10):
            a = math.pi * (lat / 10 - 0.5)
            rings.append(
                [
                    (
                        cx + radius * math.cos(a) * math.cos(k * math.tau / 18),
                        cy + radius * math.cos(a) * math.sin(k * math.tau / 18),
                        cz + radius * math.sin(a),
                    )
                    for k in range(18)
                ]
            )

        def mapped(points):
            uv = []
            for x, y, z in points:
                s, t = project((x, y, z))
                u = (s - 11) / 31
                v = (t - 114) / 32
                du, dv = u - 0.5, v - 0.5
                limit = max(1, math.hypot(du, dv) / 0.437)
                uv.append((0.5 + du / limit, 0.5 + dv / limit))
            mesh.face(points, globe, uv)

        for k in range(18):
            n = (k + 1) % 18
            mapped([(cx, cy, cz - radius), rings[0][n], rings[0][k]])
            mapped([rings[-1][k], rings[-1][n], (cx, cy, cz + radius)])
        for low, high in zip(rings, rings[1:]):
            for k in range(18):
                n = (k + 1) % 18
                mapped([low[k], low[n], high[n], high[k]])
        arc = []
        for k in range(15):
            a = -math.pi * 0.47 + k * math.pi / 14
            off = -(radius + 0.023) * math.cos(a) / math.sqrt(2)
            arc.append((cx + off, cy - off, cz + (radius + 0.023) * math.sin(a)))
        for a, b in zip(arc, arc[1:]):
            mesh.segment(a, b, 0.009, metal, 7)
        # The magazine file holds separate printed issues standing on its base.
        x, y = center(60, 210, 0.1379)
        d = 0.25
        w = 0.39
        th = 0.014
        file = finish("magazine_file", (67, 197, 74, 200))
        mesh.box(x - d, x, y - w, y, 0.1379, 0.154, file)
        for xx in (x - d, x - th):
            mesh.box(xx, xx + th, y - w, y, 0.154, 0.30, file)
        for yy in (y - w, y - th):
            mesh.box(x - d + th, x - th, yy, yy + th, 0.154, 0.30, file)
        front = (x - 0.021, y - 0.030, 0.154)
        s, t = project(front)
        for k in range(4):
            book(100 + k, s + k * 5.1, t - k * 2.55, 4.3, 13.4, 27 + k % 2, 0.154, 0)
    return (
        mesh,
        "Three rows of individually source-textured volumes on the stocked bookcase.",
    )
