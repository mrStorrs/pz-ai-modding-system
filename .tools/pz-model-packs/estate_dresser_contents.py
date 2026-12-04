"""Tabletop accessories for both handed layouts of the teal dresser."""

import math
from PIL import Image
from model_geometry import Mesh

TOP = 0.830
K = 78.383666


def make(index, values, image, images):
    if index not in (9, 11, 13, 15):
        raise ValueError(index)
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    mirror = index in (13, 15)
    if mirror:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            src.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST,
        )
    mesh = Mesh()

    def finish(name, bounds):
        key = f"estate_mfd_{index}_{name}"
        if index == 15:
            offsets = {
                "planter": (19, -9),
                "flowers": (19, -9),
                "mug": (-17, 12),
                "inside": (-17, 12),
                "holder": (-18, 12),
                "wood": (-18, 12),
            }
            dx, dy = offsets[name]
            bounds = (bounds[0] + dx, bounds[1] + dy, bounds[2] + dx, bounds[3] + dy)
        crop = src.crop(bounds)
        valid = [
            (x, y)
            for y in range(crop.height)
            for x in range(crop.width)
            if crop.getpixel((x, y))[3] >= 200
        ]
        if not valid:
            raise ValueError((name, bounds))
        for y in range(crop.height):
            for x in range(crop.width):
                if crop.getpixel((x, y))[3] < 200:
                    crop.putpixel(
                        (x, y),
                        crop.getpixel(min(valid, key=lambda pt: math.dist(pt, (x, y)))),
                    )
        images[key] = crop
        return key

    def center(s, t):
        x = (s - 64) / 128 + (t - 224 + K * TOP) / 64
        return x, x - (s - 64) / 64

    def block(s, t, dx, dy, h, mat, *, base=0, lean=0):
        x, y = center(s, t)
        local = Mesh()
        local.box(-dx / 2, dx / 2, -dy / 2, dy / 2, 0, h, mat)
        for pts, key, uv in local.faces:
            mesh.face(
                [(x + a + lean * c, y + b, TOP + base + c) for a, b, c in pts], key, uv
            )

    def vessel(s, t, r, h, wall, inside):
        x, y = center(s, t)

        def ring(radius, z):
            return [
                (
                    x + radius * math.cos(j * math.tau / 12),
                    y + radius * math.sin(j * math.tau / 12),
                    TOP + z,
                )
                for j in range(12)
            ]

        bottom, lip, inner, floor = (
            ring(r * 0.91, 0),
            ring(r, h),
            ring(r * 0.78, h),
            ring(r * 0.71, h * 0.26),
        )
        for j in range(12):
            k = (j + 1) % 12
            for quad, key in [
                ([bottom[j], bottom[k], lip[k], lip[j]], wall),
                ([lip[j], lip[k], inner[k], inner[j]], wall),
                ([inner[j], inner[k], floor[k], floor[j]], inside),
            ]:
                if index == 9 and wall == cup and key == wall and j in (1, 2, 3):
                    # The violet mark follows the curved outside of the pen holder.
                    key = f"estate_mfd_9_holder_mark_{j}"
                    area = (50 + (3 - j), 135, 53 + (3 - j), 146)
                    images[key] = src.crop(area).transpose(
                        Image.Transpose.FLIP_TOP_BOTTOM
                    )
                mesh.face(quad, key)
        for j in range(1, 11):
            mesh.face([floor[0], floor[j], floor[j + 1]], inside)
            mesh.face([bottom[0], bottom[j + 1], bottom[j]], wall)

    if index in (9, 15):
        wood = finish("planter", (32, 153, 39, 158))
        bloom = finish("flowers", (33, 139, 41, 144))
        ceramic = finish("mug", (65, 144, 71, 151))
        shadow = finish("inside", (65, 139, 70, 141))
        cup = finish("holder", (55, 138, 59, 143))
        pencil = finish("wood", (49, 117, 52, 121))
        ps, pt = (60, 151) if index == 15 else (41, 160)
        hs, ht = (37, 163) if index == 15 else (55, 151)
        ms, mt = (51, 166) if index == 15 else (68, 154)
        block(ps, pt, 0.215, 0.218, 0.155, wood)
        for j, (a, b, h) in enumerate(
            [
                (-0.055, -0.054, 0.075),
                (0.054, -0.05, 0.057),
                (-0.05, 0.05, 0.063),
                (0.048, 0.052, 0.092),
                (0, 0, 0.11),
            ]
        ):
            x, y = center(ps, pt)
            x, y = x + a, y + b
            tip = (x, y, TOP + 0.155 + h)
            root = (x, y, TOP + 0.154)
            petals = []
            for k in range(8):
                angle = k * math.pi / 4 + j
                radius = 0.061 if k % 2 == 0 else 0.035
                petals.append(
                    (
                        x + radius * math.cos(angle),
                        y + radius * math.sin(angle),
                        tip[2] - (0.015 if k % 2 == 0 else 0.032),
                    )
                )
            for k, point in enumerate(petals):
                nxt = petals[(k + 1) % len(petals)]
                mesh.face([point, nxt, tip], bloom)
                mesh.face([nxt, point, root], bloom)
        vessel(hs, ht, 0.077, 0.215, cup, shadow)
        block(hs, ht, 0.040, 0.034, 0.40, pencil, base=0.065, lean=-0.29)
        block(hs + 1, ht, 0.015, 0.015, 0.279, shadow, base=0.064, lean=0.30)
        vessel(ms, mt, 0.076, 0.178, ceramic, shadow)
        x, y = center(ms, mt)
        for lo, hi, z0, z1 in [
            (0, 0.070, 0.040, 0.062),
            (0.052, 0.070, 0.055, 0.127),
            (0, 0.070, 0.121, 0.144),
        ]:
            if index == 15:
                mesh.box(
                    x - 0.011,
                    x + 0.011,
                    y + 0.062 + lo,
                    y + 0.062 + hi,
                    TOP + z0,
                    TOP + z1,
                    ceramic,
                )
                continue
            mesh.box(
                x + 0.062 + lo,
                x + 0.062 + hi,
                y - 0.011,
                y + 0.011,
                TOP + z0,
                TOP + z1,
                ceramic,
            )
    else:
        paper = finish("page_edges", (62, 113, 65, 115))
        ink = finish("dark_frames", (76, 165, 79, 170))
        brass = finish("pen_band", (45, 154, 46, 155))
        for j, (s, t, w, d, h, lean, color) in enumerate(
            [
                (56, 147, 0.242, 0.069, 0.351, 0, (52, 130, 55, 141)),
                (61, 149, 0.221, 0.057, 0.245, 0, (59, 135, 61, 143)),
                (65, 151, 0.218, 0.055, 0.248, 0, (63, 137, 65, 144)),
                (70, 154, 0.213, 0.064, 0.274, 0, (66, 140, 69, 144)),
                (74, 156, 0.214, 0.055, 0.308, 0, (72, 139, 74, 147)),
                (78, 159, 0.246, 0.064, 0.354, 0, (75, 140, 77, 149)),
                (90, 162, 0.242, 0.049, 0.275, -0.146, (85, 139, 90, 144)),
            ]
        ):
            cover = finish(f"book_{j}", color)
            x, y = center(s, t)
            for offset in (0, -d):
                dx = offset - 0.004
                block(
                    s + 64 * dx + w * 32,
                    t + 32 * dx - w * 16,
                    0.008,
                    w,
                    h,
                    cover,
                    lean=lean / h,
                )
            block(
                s - 32 * d + 32 * w,
                t - 16 * d - 16 * w,
                d - 0.008,
                w - 0.011,
                h - 0.010,
                paper,
                lean=lean / h,
            )
            block(s - 32 * d, t - 16 * d, d, 0.013, h, cover, lean=lean / h)
            if j == 6:
                quad = [
                    (x + lean, y, TOP + h),
                    (x + lean, y - w, TOP + h),
                    (x, y - w, TOP),
                    (x, y, TOP),
                ]
                quad = [(a + 0.001, b, c) for a, b, c in quad]
                key = "estate_mfd_11_teal_book_print"
                images[key] = src.transform(
                    (19, 29),
                    Image.Transform.QUAD,
                    (79, 137, 89, 161, 105, 153, 95, 129),
                    Image.Resampling.NEAREST,
                )
                mesh.face(quad, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
            if j == 0:
                # The outward cover retains the printed title or emblem from this facing.
                u, v, span, drop = (57, 124, 12, 4)
                patch = src.transform(
                    (span, drop),
                    Image.Transform.QUAD,
                    (
                        u,
                        v,
                        u,
                        v + drop,
                        u + span,
                        v + drop - span / 2,
                        u + span,
                        v - span / 2,
                    ),
                    Image.Resampling.NEAREST,
                )
                key = f"estate_mfd_11_cover_print_{j}"
                images[key] = patch

                def point(screen_x, screen_y):
                    z = (224 + 64 * x - 0.5 * (screen_x - 64) - screen_y - K * TOP) / (
                        K - 64 * lean / h
                    )
                    xx = x + lean * z / h + 0.001
                    return xx, xx - (screen_x - 64) / 64, TOP + z

                corners = [
                    (u, v),
                    (u + span, v - span / 2),
                    (u + span, v + drop - span / 2),
                    (u, v + drop),
                ]
                mesh.face(
                    [point(a, b) for a, b in corners],
                    key,
                    [(0, 0), (1, 0), (1, 1), (0, 1)],
                )
        # A pocket notebook, pen and folded glasses occupy the front edge.
        block(63, 159, 0.108, 0.135, 0.018, paper)
        block(51, 155, 0.205, 0.023, 0.023, ink)
        block(48, 153.5, 0.024, 0.025, 0.025, brass)
        for s, t in [(72, 162), (77, 168)]:
            x, y = center(s, t)

            def loop(a, r):
                return (
                    x + 0.041 * r * math.cos(a),
                    y + 0.026 * r * math.sin(a),
                    TOP + 0.012,
                )

            for k in range(10):
                a, b = k * math.tau / 10, (k + 1) * math.tau / 10
                quad = [loop(a, 1), loop(b, 1), loop(b, 0.60), loop(a, 0.60)]
                mesh.face(quad, ink)
                base = [(x, y, z - 0.008) for x, y, z in quad]
                mesh.face(base[::-1], ink)
                for lo, hi in ((0, 1), (2, 3)):
                    mesh.face([base[lo], base[hi], quad[hi], quad[lo]], ink)
            block(s + 3, t - 1.5, 0.014, 0.104, 0.013, ink)
        block(74.5, 165, 0.062, 0.016, 0.013, ink)
    if mirror:
        reflected = Mesh()
        for points, key, uv in mesh.faces:
            reflected.face(
                [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in reversed(points)],
                key,
                uv[::-1],
            )
        mesh = reflected
    return (
        mesh,
        "Source-fitted dresser tabletop objects selected by the container overlay.",
    )
