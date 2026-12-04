"""Optional filled-state contents of the two Estate 39 GL-DD lockers."""

import math
from PIL import Image
from model_geometry import Mesh

INDICES = (25, 27, 29, 31)
K = 78.383666


def _world(s, t, x):
    y = x - (s - 64) / 64
    return (x, y, (224 + 32 * (x + y) - t) / K)


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def make(index, values, image, images):
    mirrored = index in (27, 31)
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, (values[4], values[5]))
    if mirrored:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            src.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST,
        )
    mesh = Mesh()

    def emit(points, key, uv):
        if mirrored:
            points = [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in reversed(points)]
            uv = uv[::-1]
        mesh.face(points, key, uv)

    def cargo(label, bounds, support, thickness, mask=lambda x, y: True):
        x0, y0, x1, y1 = bounds
        pix = {
            (x, y)
            for y in range(y0, y1 + 1)
            for x in range(x0, x1 + 1)
            if src.getpixel((x, y))[3] >= 64 and mask(x, y)
        }
        if not pix:
            raise ValueError(f"Missing locker contents: {label}")
        # Work in horizontal rows relative to the supporting shelf.
        rows = {}
        for x, y in pix:
            q = y + 0.5 * (x - 64)
            rows.setdefault(math.floor(q / 4), []).append((x, q))
        sections = []
        for row, points in sorted(rows.items()):
            sections.append(
                (
                    sum(q for _, q in points) / len(points),
                    min(x for x, _ in points),
                    max(x for x, _ in points) + 1,
                )
            )
        qmin = min(y + 0.5 * (x - 64) for x, y in pix)
        qmax = max(y + 0.5 * (x - 64) for x, y in pix) + 1
        sections = [(qmin, *sections[0][1:]), *sections, (qmax, *sections[-1][1:])]
        # Source alpha retains gaps between the packed supplies.
        w, h = x1 - x0 + 3, y1 - y0 + 3
        cut = Image.new("RGBA", (w, h))
        for x, y in pix:
            cut.putpixel((x - x0 + 1, y - y0 + 1), src.getpixel((x, y)))
        key = f"estate_gl_{index}_{label}"
        images[key] = cut
        edge = key + "_edge"
        # Edge finishes come from the outer painted pixels of this item.
        samples = [
            src.getpixel(p)
            for p in sorted(pix)
            if (p[0] - 1, p[1]) not in pix and src.getpixel(p)[3] > 160
        ]
        strip = Image.new("RGBA", (len(samples), 1))
        strip.putdata([(*p[:3], 255) for p in samples])
        images[edge] = strip
        depth = (qmax - 224 + K * support) / 64
        rings = []
        coords = []
        for q, left, right in sections:
            # The packed bundles lean into the bay; their lower ends rest on the shelf.
            inset = 0.045 * (qmax - q) / (qmax - qmin)

            def vertex(s):
                t = q - 0.5 * (s - 64)
                x, y, z = _world(s, t, depth - inset)
                if label == "upper_bundle":
                    y = -0.225 + (y + 0.225) * 0.85
                return (x, y, z)

            lo, hi = vertex(left), vertex(right)
            rings.append(
                (
                    lo,
                    hi,
                    (hi[0] - thickness, hi[1], hi[2]),
                    (lo[0] - thickness, lo[1], lo[2]),
                )
            )
            coords.append(
                [
                    (
                        (s - x0 + 0.5) / (w - 1),
                        (q - 0.5 * (s - 64) - y0 + 0.5) / (h - 1),
                    )
                    for s in (left, right)
                ]
            )
        edge_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        emit(rings[0][::-1], edge, edge_uv)
        emit(rings[-1], edge, edge_uv)
        for i, (upper, lower) in enumerate(zip(rings, rings[1:])):
            uv = [coords[i][0], coords[i][1], coords[i + 1][1], coords[i + 1][0]]
            emit([upper[0], upper[1], lower[1], lower[0]], key, uv)
            emit(
                [upper[2], upper[3], lower[3], lower[2]],
                key,
                [uv[1], uv[0], uv[3], uv[2]],
            )
            for j, k in ((1, 2), (3, 0)):
                emit([upper[j], upper[k], lower[k], lower[j]], edge, edge_uv)

    def box(label, corner, width, depth, height, support):
        s, t = corner
        x = (s - 64) / 128 + (t - 224 + K * support) / 64
        y = x - (s - 64) / 64
        a, b, c, d = (
            (x - depth, y - width, support),
            (x, y - width, support),
            (x, y, support),
            (x - depth, y, support),
        )
        e, f, g, h = [(xx, yy, z + height) for xx, yy, z in (a, b, c, d)]
        for side, quad in enumerate(
            (
                (h, e, f, g),
                (g, f, b, c),
                (h, g, c, d),
                (e, h, d, a),
                (f, e, a, b),
                (a, d, c, b),
            )
        ):
            donor = (
                quad if side < 3 else ((g, f, b, c) if side in (3, 5) else (h, g, c, d))
            )
            corners = [_project(p) for p in donor]
            tl, tr, br, bl = corners
            sw = max(3, round(math.dist(tl, tr)))
            sh = max(3, round(math.dist(tl, bl)))
            patch = src.transform(
                (sw, sh),
                Image.Transform.QUAD,
                (*tl, *bl, *br, *tr),
                Image.Resampling.NEAREST,
            )
            valid = [
                (xx, yy)
                for yy in range(sh)
                for xx in range(sw)
                if patch.getpixel((xx, yy))[3] > 128
            ]
            if not valid:
                raise ValueError(f"Box outside overlay art: {label} {side}")
            for yy in range(sh):
                for xx in range(sw):
                    pixel = patch.getpixel((xx, yy))
                    if pixel[3] < 200:
                        pixel = patch.getpixel(
                            min(valid, key=lambda p: math.dist(p, (xx, yy)))
                        )
                    patch.putpixel((xx, yy), (*pixel[:3], 255))
            key = f"estate_gl_{index}_{label}_{side}"
            images[key] = patch
            emit(quad, key, [(0, 0), (1, 0), (1, 1), (0, 1)])

    if index in (25, 27):
        cargo("tall_bundle", (45, 112, 67, 221), 0.172, 0.056)
        cargo(
            "upper_bundle",
            (72, 102, 98, 156),
            0.865,
            0.055,
            lambda x, y: y < 191 - 0.5 * x,
        )
        box("purple_case", (74, 179), 0.310, 0.075, 0.156, 0.535)
        for j in range(3):
            box(
                f"paper_stack_{j}",
                (75, 207 - j * 5),
                0.30,
                0.048,
                0.064,
                0.19 + 0.064 * j,
            )
    else:
        cargo(
            "lower_bundle",
            (45, 144, 75, 223),
            0.172,
            0.062,
            lambda x, y: x < 57 or y > 157 + 0.5 * (x - 57),
        )
        box("green_case", (76, 163), 0.285, 0.282, 0.15, 0.768)
        box("wrapped_carton", (76, 148.5), 0.247, 0.205, 0.070, 0.918)
        for j, (s, t, width, h) in enumerate(
            (
                (49, 139, 0.209, 0.095),
                (66, 129.7, 0.20, 0.136),
                (84, 119.2, 0.18, 0.109),
            )
        ):
            box(f"top_carton_{j}", (s, t), width, 0.065, h, 1.244)
    return (
        mesh,
        "Separate source-textured GL-DD contents, selected only when the corresponding container overlay is present.",
    )
