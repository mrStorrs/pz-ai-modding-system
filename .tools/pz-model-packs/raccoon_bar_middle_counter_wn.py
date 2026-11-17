"""Source-fitted finite WN corner counter with diagonal mat and original worn finish."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

P = "bar_middle_counter_wn_"
NAME = "shisan_bar_13"
TOP = 87 / 78.383666
UNDER = 81 / 78.383666


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def rounded(x0, x1, y0, y1, radii, steps=4):
    points = []
    for x, y, r, a in [
        (x1 - radii[0], y1 - radii[0], radii[0], 0),
        (x0 + radii[1], y1 - radii[1], radii[1], 90),
        (x0 + radii[2], y0 + radii[2], radii[2], 180),
        (x1 - radii[3], y0 + radii[3], radii[3], 270),
    ]:
        for j in range(steps + 1):
            t = math.radians(a + j * 90 / steps)
            points.append((x + r * math.cos(t), y + r * math.sin(t)))
    return points


def chamfer(x0, x1, y0, y1, c):
    return [
        (x1, y1 - c),
        (x1 - c, y1),
        (x0 + c * 0.4, y1),
        (x0, y1 - c * 0.4),
        (x0, y0 + 0.025),
        (x0 + 0.025, y0),
        (x1 - 0.025, y0),
        (x1, y0 + 0.025),
    ]


def face(mesh, ps, key, uv=None):
    mesh.face(ps, P + key, uv if uv is not None else [(0, 0)] * len(ps))


def prism(mesh, points, z0, z1, key):
    face(mesh, [(x, y, z0) for x, y in points][::-1], key)
    face(
        mesh,
        [(x, y, z1) for x, y in points],
        key + "_top" if key in ("footedge", "mat") else key,
    )
    for i, (x, y) in enumerate(points):
        xx, yy = points[(i + 1) % len(points)]
        face(
            mesh,
            [(x, y, z0), (xx, yy, z0), (xx, yy, z1), (x, y, z1)],
            key + "_" + str(i) if key == "footedge" else key,
            [(0, 1), (1, 1), (1, 0), (0, 0)] if key == "rim" else None,
        )


def structure():
    mesh = Mesh()
    outline = []
    for px, py in [
        (57, 134),
        (70, 134),
        (101, 150),
        (101, 152),
        (74, 164),
        (54, 164),
        (25, 154),
        (25, 150),
    ]:
        a = (px - 64) / 64
        b = (py - 137) / 32
        outline.append(((a + b) / 2, (b - a) / 2))
    prism(mesh, outline, UNDER, TOP - 0.008, "rim")
    cx = sum(x for x, y in outline) / 8
    cy = sum(y for x, y in outline) / 8
    top = [(cx + (x - cx) * 0.992, cy + (y - cy) * 0.992) for x, y in outline]
    prism(mesh, top, TOP - 0.010, TOP, "woodedge")
    # The upper chamfer closes towards the lower corner instead of making a broad flat pillar.
    rings = []
    for z, bounds, c in [
        (0, (0.078125, 0.296875, 0.09375, 0.28125), 0.02),
        (0.12, (0.078125, 0.296875, 0.09375, 0.28125), 0.02),
        (0.71, (0.03, 0.415, 0.04, 0.42), 0.001),
        (UNDER + 0.002, (0, 0.5, 0.015625, 0.5), 0.15625),
    ]:
        rings.append([(x, y, z) for x, y in chamfer(*bounds, c)])
    face(mesh, rings[0][::-1], "bodybottom")
    face(mesh, rings[-1], "bodytop")
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(8):
            k = (i + 1) % 8
            face(mesh, [a[i], a[k], b[k], b[i]], "body_" + str(j) + "_" + str(i))
    foot = [
        (0.375, 0.12),
        (0.105, 0.39),
        (0.04, 0.39),
        (0.015, 0.365),
        (0.015, 0.055),
        (0.04, 0.03),
        (0.35, 0.03),
        (0.375, 0.055),
    ]
    prism(mesh, foot, 14 / 78.383666 - 0.023, 14 / 78.383666, "footedge")
    for i in range(15):
        x = 0.027 + i * 0.024
        # Ribs stop inside the rounded edge and pass through the counter where hidden.
        y1 = min(0.37, 0.495 - x - 0.008)
        if y1 > 0.05:
            prism(
                mesh,
                [(x, 0.05), (x + 0.008, 0.05), (x + 0.008, y1), (x, y1)],
                14 / 78.383666 - 0.001,
                14 / 78.383666 + 0.004,
                "rib",
            )
    mat = [(0.04, 0.367), (0.367, 0.133), (0.445, 0.242), (0.125, 0.469)]
    prism(mesh, mat, TOP - 0.001, TOP + 0.006, "mat")
    return mesh, top


def inside(p, polygon):
    x, y = p
    result = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            result = not result
    return result


def finish(images, image, values):
    if P + "wood" in images:
        return
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(image, (values[4], values[5]))
    mesh, top = structure()
    seeds = {
        "rim": (140, 141, 129),
        "woodedge": (151, 113, 74),
        "footedge": (111, 106, 86),
        "rib": (163, 171, 173),
        "mat": (30, 34, 37),
        "bodybottom": (34, 17, 46),
        "bodytop": (47, 21, 62),
    }
    for key, rgb in seeds.items():
        images[P + key] = Image.new("RGBA", (4, 4), rgb + (255,))
    rim = source.crop((62, 165, 65, 170))
    rim.putalpha(255)
    images[P + "rim"] = rim.resize((6, 10))
    for ps, key, uv in mesh.faces:
        short = key[len(P) :]
        if (
            not (short.startswith("body_") or short.startswith("footedge_"))
            or key in images
        ):
            continue
        a = [ps[1][i] - ps[0][i] for i in range(3)]
        b = [ps[2][i] - ps[0][i] for i in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        visible = sum(n * c for n, c in zip(normal, (0.612372, 0.612372, 0.5))) > 0
        poly = [project(p) for p in ps]
        xs, ys = zip(*poly)
        bbox = (
            math.floor(min(xs)),
            math.floor(min(ys)),
            math.ceil(max(xs)) + 1,
            math.ceil(max(ys)) + 1,
        )
        patch = Image.new(
            "RGBA",
            (bbox[2] - bbox[0], bbox[3] - bbox[1]),
            ((46, 21, 65, 255) if short.startswith("body_") else (137, 142, 140, 255)),
        )
        samples = []
        for y in range(patch.height):
            for x in range(patch.width):
                px, py = x + bbox[0], y + bbox[1]
                c = (
                    source.getpixel((px, py))
                    if 0 <= px < 128 and 0 <= py < 256
                    else (0, 0, 0, 0)
                )
                is_purple = c[2] > c[0] * 1.15 and c[2] > c[1] * 1.4
                if (
                    visible
                    and inside((px + 0.5, py + 0.5), poly)
                    and c[3] > 128
                    and (
                        is_purple
                        if short.startswith("body_")
                        else not is_purple and max(c[:3]) > 55
                    )
                ):
                    samples.append((x, y, c[:3] + (255,)))
        if samples:
            for y in range(patch.height):
                for x in range(patch.width):
                    _, _, c = min(
                        samples, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2
                    )
                    patch.putpixel((x, y), c)
        images[key] = patch
    # Rectify only the physical wood footprint. The mat is a separate finite raised volume.
    mat = [(0.04, 0.367), (0.367, 0.133), (0.445, 0.242), (0.125, 0.469)]
    wood = Image.new("RGBA", (96, 96))
    valid = []
    for v in range(96):
        for u in range(96):
            x = -0.15 + (u + 0.5) * 0.75 / 96
            y = -0.15 + (v + 0.5) * 0.75 / 96
            if inside((x, y), top) and not inside(
                (x, y),
                [
                    (0.24425 + (a - 0.24425) * 1.2, 0.30275 + (b - 0.30275) * 1.2)
                    for a, b in mat
                ],
            ):
                px, py = map(round, project((x, y, TOP)))
                c = source.getpixel((px, py))
                if c[3] > 128 and c[0] > 65 and c[1] > 45 and c[0] > c[2] * 1.04:
                    valid.append((u, v, c[:3] + (255,)))
    for v in range(96):
        for u in range(96):
            _, _, c = min(valid, key=lambda q: (q[0] - u) ** 2 + (q[1] - v) ** 2)
            wood.putpixel((u, v), c)
    images[P + "wood"] = wood
    dark = []
    for py in range(148, 161):
        for px in range(40, 82):
            c = source.getpixel((px, py))
            if (
                inside((px + 0.5, py + 0.5), [project((x, y, TOP)) for x, y in mat])
                and c[3] > 128
                and max(c[:3]) < 90
                and c[2] >= c[0] * 0.95
                and c[1] >= c[0] * 0.95
            ):
                dark.append((px, py, c[:3] + (255,)))
    texture = Image.new("RGBA", (64, 16))
    for v in range(16):
        for u in range(64):
            a, b = (u + 0.5) / 64, (v + 0.5) / 16
            x = (
                mat[0][0] * (1 - a) * (1 - b)
                + mat[1][0] * a * (1 - b)
                + mat[2][0] * a * b
                + mat[3][0] * (1 - a) * b
            )
            y = (
                mat[0][1] * (1 - a) * (1 - b)
                + mat[1][1] * a * (1 - b)
                + mat[2][1] * a * b
                + mat[3][1] * (1 - a) * b
            )
            px, py = project((x, y, TOP))
            _, _, c = min(dark, key=lambda q: (q[0] - px) ** 2 + (q[1] - py) ** 2)
            texture.putpixel((u, v), c)
    images[P + "mat_top"] = texture


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    finish(images, image, values)
    mesh, top = structure()
    out = Mesh()
    for ps, key, uv in mesh.faces:
        if key == P + "woodedge" and all(abs(z - TOP) < 1e-9 for x, y, z in ps):
            key = P + "wood"
            uv = [((x + 0.15) / 0.75, (y + 0.15) / 0.75) for x, y, z in ps]
        elif key == P + "mat_top":
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        elif key.startswith(P + "body_") or key.startswith(P + "footedge_"):
            poly = [project(p) for p in ps]
            xs, ys = zip(*poly)
            x0, y0 = math.floor(min(xs)), math.floor(min(ys))
            w = math.ceil(max(xs)) + 1 - x0
            h = math.ceil(max(ys)) + 1 - y0
            uv = [((x - x0) / w, (y - y0) / h) for x, y in poly]
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    return (
        out,
        "Source-fitted WN corner counter: rounded printed wood cap, finite gray rim, tapered purple cabinet with closing upper chamfer, attached ribbed footplate and diagonal black mat",
    )
