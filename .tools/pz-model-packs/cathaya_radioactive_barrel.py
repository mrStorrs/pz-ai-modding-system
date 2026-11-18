"""Source-fitted steel drums with periodic paint and a real recessed bung."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_seafood_sign1 import triangulate

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_01_54": "S", "cathaya_furniture_01_55": "E"}
K = 78.383666
SIDES = 32
SEAM = -3 * math.pi / 4


def project(x, y, z):
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def sample(canvas, u, v):
    x, y = u - 0.5, v - 0.5
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    weight = 0.0
    rgb = [0.0, 0.0, 0.0]
    for dx, dy, w in [
        (0, 0, (1 - fx) * (1 - fy)),
        (1, 0, fx * (1 - fy)),
        (0, 1, (1 - fx) * fy),
        (1, 1, fx * fy),
    ]:
        if not (0 <= ix + dx < canvas.width and 0 <= iy + dy < canvas.height):
            continue
        p = canvas.getpixel((ix + dx, iy + dy))
        w *= p[3] / 255
        weight += w
        for c in range(3):
            rgb[c] += p[c] * w
    return (tuple(c / weight for c in rgb) if weight else None), weight


def median(pixels):
    return tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))


def expose(rgb, normal):
    factor = 0.65 + 0.35 * max(
        0, 0.3 * normal[0] + 0.4 * normal[1] + 0.8660254 * normal[2]
    )
    return tuple(min(255, max(0, round(c / factor))) for c in rgb) + (255,)


def padded(field, periodic=False):
    w, h = field.size
    out = Image.new("RGBA", (w + 2, h + 2))
    out.paste(field, (1, 1))
    out.paste(
        field.crop((w - 1 if periodic else 0, 0, w if periodic else 1, h)), (0, 1)
    )
    out.paste(
        field.crop((0 if periodic else w - 1, 0, 1 if periodic else w, h)), (w + 1, 1)
    )
    out.paste(out.crop((0, 1, w + 2, 2)), (0, 0))
    out.paste(out.crop((0, h, w + 2, h + 1)), (0, h + 1))
    return out


def field_uv(u, v, w, h):
    return ((u * w + 0.5) / (w + 1), (v * h + 0.5) / (h + 1))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("Facing") != NAMES[name]
        or props.get("GroupName") != "Radioactive"
        or props.get("CustomName") != "Barrel"
    ):
        raise ValueError("Drum source identity changed")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Drum original canvas changed")
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    mask = canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    left, top, right, bottom = mask.getbbox()
    radius = (right - left) / (128 * math.sqrt(2))
    uc = (left + right) / 2
    vf = bottom - 32 * math.sqrt(2) * radius
    total = (vf - 224) / 32
    diff = (uc - 64) / 64
    cx, cy = (total + diff) / 2, (total - diff) / 2
    height = (bottom - top - 64 * math.sqrt(2) * radius) / K
    cap_z = height - 0.004
    if not 0.2 < radius < 0.5 or not 0.5 < height < 1.2:
        raise ValueError("Unexpected physical drum proportions")
    greens = [
        p[:3]
        for y in range(35, image.height)
        for x in range(image.width)
        if (p := image.getpixel((x, y)))[3] >= 128
        and 8 < p[0] < 90
        and 12 < p[1] < 110
        and p[1] > p[0] * 1.1
        and p[1] >= p[2] * 0.9
    ]
    base = median(greens)
    cap_pixels = [
        p[:3]
        for y in range(5, 27)
        for x in range(12, 56)
        if (p := image.getpixel((x, y)))[3] >= 128
        and max(p[:3]) - min(p[:3]) < 30
        and min(p[:3]) > 65
    ]
    gray = median(cap_pixels)
    dark = [
        (x + 0.5, y + 0.5, image.getpixel((x, y))[:3])
        for y in range(10, 29)
        for x in range(8, 29)
        if ((x - 34) / 34) ** 2 + ((y - 18) / 17) ** 2 < 0.7
        and image.getpixel((x, y))[3] >= 128
        and max(image.getpixel((x, y))[:3]) < 80
    ]
    if not dark:
        raise ValueError("Observed bung is missing")
    bu = sum(x for x, y, c in dark) / len(dark) + values[4]
    bv = sum(y for x, y, c in dark) / len(dark) + values[5]
    bd = (bu - 64) / 64
    bs = (bv - 224 + K * cap_z) / 32
    bx, by = (bs + bd) / 2, (bs - bd) / 2
    br = min(0.028, max(0.014, math.sqrt(len(dark) / (4096 * math.pi))))
    bung = median([c for x, y, c in dark])
    prefix = "cathaya_source_drum_" + name
    body_key = prefix + "_body"
    cap_key = prefix + "_cap"
    bottom_key = prefix + "_bottom"
    bung_key = prefix + "_bung"
    if body_key not in images:
        field = Image.new("RGBA", (256, 128))
        for y in range(field.height):
            z = height * (1 - (y + 0.5) / field.height)
            for x in range(field.width):
                theta = SEAM + math.tau * (x + 0.5) / field.width
                n = (math.cos(theta), math.sin(theta), 0)
                p = (cx + radius * n[0], cy + radius * n[1], z)
                rgb, alpha = sample(canvas, *project(*p))
                visible = (n[0] + n[1]) > 0 and alpha >= 0.5
                field.putpixel(
                    (x, y),
                    (
                        expose(rgb, n)
                        if visible
                        else tuple(min(255, round(c / 0.80)) for c in base) + (255,)
                    ),
                )
        images[body_key] = padded(field, True)
    if cap_key not in images:
        field = Image.new("RGBA", (128, 128))
        for y in range(field.height):
            py = cy - radius + 2 * radius * (y + 0.5) / field.height
            for x in range(field.width):
                px = cx - radius + 2 * radius * (x + 0.5) / field.width
                rgb, alpha = sample(canvas, *project(px, py, cap_z))
                field.putpixel((x, y), expose(rgb if alpha >= 0.5 else gray, (0, 0, 1)))
        images[cap_key] = padded(field)
    images.setdefault(bottom_key, Image.new("RGBA", (8, 8), expose(base, (0, 0, 1))))
    images.setdefault(bung_key, Image.new("RGBA", (8, 8), expose(bung, (0, 0, 1))))

    def ring(r, z):
        return [
            (
                cx + r * math.cos(SEAM + math.tau * j / SIDES),
                cy + r * math.sin(SEAM + math.tau * j / SIDES),
                z,
            )
            for j in range(SIDES)
        ]

    profile = [
        (radius - 0.003, 0),
        (radius, 0.005),
        (radius, height - 0.005),
        (radius, height),
        (radius - 0.012, height),
        (radius - 0.016, cap_z),
    ]
    rings = [ring(r, z) for r, z in profile]
    mesh = Mesh()

    def cap_uv(p):
        return field_uv(
            (p[0] - cx + radius) / (2 * radius),
            (p[1] - cy + radius) / (2 * radius),
            128,
            128,
        )

    mesh.face(rings[0][::-1], bottom_key)
    for row, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for j in range(SIDES):
            nxt = (j + 1) % SIDES
            points = [lower[j], lower[nxt], upper[nxt], upper[j]]
            if row < 2:
                uv = [
                    (j / SIDES, 1 - lower[j][2] / height),
                    ((j + 1) / SIDES, 1 - lower[nxt][2] / height),
                    ((j + 1) / SIDES, 1 - upper[nxt][2] / height),
                    (j / SIDES, 1 - upper[j][2] / height),
                ]
                normals = (
                    [
                        (
                            math.cos(SEAM + math.tau * k / SIDES),
                            math.sin(SEAM + math.tau * k / SIDES),
                            0,
                        )
                        for k in [j, j + 1, j + 1, j]
                    ]
                    if row == 1
                    else None
                )
                mesh.face(
                    points, body_key, [field_uv(u, v, 256, 128) for u, v in uv], normals
                )
            else:
                mesh.face(points, cap_key, [cap_uv(p) for p in points])
    outer = [p[:2] for p in rings[-1]]
    hole = [
        (bx + br * math.cos(-math.tau * j / 8), by + br * math.sin(-math.tau * j / 8))
        for j in range(8)
    ]
    poly, tris = triangulate(outer, [hole])
    for ids in tris:
        points = [(*poly[i], cap_z) for i in ids]
        mesh.face(points, cap_key, [cap_uv(p) for p in points])
    for a, b in zip(hole, hole[1:] + hole[:1]):
        mesh.face(
            [(*b, cap_z), (*a, cap_z), (*a, cap_z - 0.009), (*b, cap_z - 0.009)],
            bung_key,
        )
    mesh.face([(*p, cap_z - 0.009) for p in hole[::-1]], bung_key)
    return (
        mesh,
        "Source-fitted cylindrical steel drum with thin rolled rims, original paint/seam/radiation symbol on periodic body field, plain inferred hidden paint and a real closed bung recess; finite floor cap",
    )
