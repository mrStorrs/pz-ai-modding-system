"""Individually source-mapped books on the Estate RF-BE02 shelving."""

import math
from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(index, values, image, images):
    if index not in (49, 51, 55):
        raise ValueError(index)
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    if index == 55:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            src.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 2),
            Image.Resampling.NEAREST,
        )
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
    if index == 55:
        groups = (
            (
                0.1379,
                26,
                224,
                [
                    (4, 14, 19, 0),
                    (3.5, 14, 19, 0),
                    (4, 14, 21, 0),
                    (5, 15, 32, 0),
                    (4, 15, 32, 0),
                    (5, 15, 29, 0),
                    (4, 15, 30, 0),
                    (5, 14, 29, 0),
                    (5, 14, 31, 0),
                ],
            ),
            (
                0.8877,
                47,
                154,
                [
                    (4, 14, 27, 0),
                    (4, 14, 27, 0),
                    (5, 14, 28, 0),
                    (4, 14, 29, 0),
                    (4, 14, 22, 0),
                ],
            ),
            (
                1.6005,
                50,
                98,
                [
                    (5, 14, 25, 0),
                    (5, 14, 24, 0),
                    (5, 14, 24, 0),
                    (6, 14, 25, 0),
                    (4, 14, 32, 0),
                    (6, 14, 32, 0),
                ],
            ),
        )
        exposed = (0, 9, 14)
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
    if index == 55:

        def center(s, t, z):
            x = (s - 64) / 128 + (t - 224 + K * z) / 64
            return x, x - (s - 64) / 64

        def finish(label, region):
            key = f"estate_rf_55_{label}"
            patch = src.crop(region)
            valid = [p for p in patch.getdata() if p[3] >= 128]
            if not valid:
                raise ValueError(label)
            patch.putdata(
                [
                    (*p[:3], 255) if p[3] >= 128 else (*valid[0][:3], 255)
                    for p in patch.getdata()
                ]
            )
            images[key] = patch
            return key

        def carton(label, s, t, z, w, d, h):
            x, y = center(s, t, z)
            a, b, c, e = (x - d, y - w, z), (x, y - w, z), (x, y, z), (x - d, y, z)
            f, g, k, l = [(xx, yy, zz + h) for xx, yy, zz in (a, b, c, e)]
            default = finish(
                label + "_rear",
                (
                    round(s) - 2,
                    round(t - h * K * 0.5) - 2,
                    round(s) + 1,
                    round(t - h * K * 0.5) + 1,
                ),
            )
            for j, quad in enumerate(
                (
                    (a, e, c, b),
                    (f, g, k, l),
                    (a, b, g, f),
                    (e, l, k, c),
                    (a, f, l, e),
                    (b, c, k, g),
                )
            ):
                key = default
                if j in (1, 3, 5):
                    tl, tr, br, bl = map(project, quad)
                    sw = max(2, round(math.dist(tl, tr)))
                    sh = max(2, round(math.dist(tl, bl)))
                    im = src.transform(
                        (sw, sh),
                        Image.Transform.QUAD,
                        (*tl, *bl, *br, *tr),
                        Image.Resampling.NEAREST,
                    )
                    bg = images[default].getpixel((0, 0))
                    im.putdata(
                        [(*p[:3], 255) if p[3] > 128 else bg for p in im.getdata()]
                    )
                    key = f"estate_rf_55_{label}_{j}"
                    images[key] = im
                mesh.face(quad, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
            return x - d / 2, y - w / 2

        carton("parcel", 67, 206, 0.1379, 0.25, 0.25, 0.31)
        carton("keepsake_case", 28, 108, 1.6005, 0.304, 0.251, 0.132)
        base = 0.8877
        for j in range(4):
            z = base + j * 0.053
            cx, cy = carton(
                f"paperback_{j}", 26, 165 - j * 0.053 * K, z, 0.275, 0.217, 0.053
            )

        def oval(cx, cy, cz, rx, ry, rz, material):
            rings = []
            for lat in range(1, 8):
                a = math.pi * (lat / 8 - 0.5)
                rings.append(
                    [
                        (
                            cx + rx * math.cos(a) * math.cos(k * math.tau / 12),
                            cy + ry * math.cos(a) * math.sin(k * math.tau / 12),
                            cz + rz * math.sin(a),
                        )
                        for k in range(12)
                    ]
                )
            for k in range(12):
                n = (k + 1) % 12
                mesh.face([(cx, cy, cz - rz), rings[0][n], rings[0][k]], material)
                mesh.face([rings[-1][k], rings[-1][n], (cx, cy, cz + rz)], material)
            for low, high in zip(rings, rings[1:]):
                for k in range(12):
                    n = (k + 1) % 12
                    mesh.face([low[k], low[n], high[n], high[k]], material)

        wool = finish("wool", (23, 134, 28, 138))
        face = finish("face", (18, 131, 20, 134))
        z = base + 4 * 0.053
        for dx in (-0.046, 0.046):
            for dy in (-0.03, 0.03):
                mesh.segment(
                    (cx + dx, cy + dy, z), (cx + dx, cy + dy, z + 0.059), 0.014, face, 7
                )
        oval(cx, cy, z + 0.089, 0.093, 0.055, 0.058, wool)
        oval(cx - 0.062, cy + 0.044, z + 0.133, 0.049, 0.037, 0.044, wool)
        oval(cx - 0.071, cy + 0.068, z + 0.125, 0.030, 0.027, 0.029, face)
        oval(cx + 0.085, cy - 0.012, z + 0.122, 0.023, 0.018, 0.024, wool)
        cx, cy = center(74, 141, base)
        pot = finish("ceramic", (71, 132, 74, 138))
        soil = finish("soil", (72, 120, 75, 122))
        plant = finish("cactus", (71, 108, 76, 116))
        mesh.frustum(cx, cy, base, 0.052, 0.073, 0.218, pot, 12)
        mesh.frustum(cx, cy, base + 0.218, 0.067, 0.067, 0.005, soil, 12)
        z = base + 0.223
        for dx, dy, dz, rx, ry, rz in [
            (0, 0, 0.08, 0.045, 0.034, 0.093),
            (0.016, 0.024, 0.202, 0.035, 0.023, 0.067),
            (-0.013, 0.053, 0.122, 0.034, 0.025, 0.065),
            (0.032, -0.038, 0.133, 0.032, 0.023, 0.064),
        ]:
            oval(cx + dx, cy + dy, z + dz, rx, ry, rz, plant)
        reflected = Mesh()
        for pts, key, uv in mesh.faces:
            reflected.face(
                [(y + 0.0078125, x + 0.0546875, z) for x, y, z in pts[::-1]],
                key,
                uv[::-1],
            )
        mesh = reflected
    return (
        mesh,
        "Three rows of individually source-textured volumes on the stocked bookcase.",
    )
