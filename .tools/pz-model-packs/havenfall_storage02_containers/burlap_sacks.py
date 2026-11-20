"""Finite HavenFall gunny-sack stack with facing-specific source finishes."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {"HavenFall-Storage-02_37", "HavenFall-Storage-02_38"}
PREFIX = "havenfall_storage02_37_"
K = 78.383666
EXPOSURE = 1.14


def _rounded_rect(cx, cy, half_x, half_y, radius, per_corner=5):
    points = []
    corners = (
        (cx + half_x - radius, cy - half_y + radius, -90, 0),
        (cx + half_x - radius, cy + half_y - radius, 0, 90),
        (cx - half_x + radius, cy + half_y - radius, 90, 180),
        (cx - half_x + radius, cy - half_y + radius, 180, 270),
    )
    for x, y, start, stop in corners:
        for step in range(per_corner):
            angle = math.radians(start + (stop - start) * step / (per_corner - 1))
            points.append((x + radius * math.cos(angle), y + radius * math.sin(angle)))
    return points


def _bag(mesh, cx, cy, z0, z1, half_x, half_y, mat):
    height = z1 - z0
    if height <= 0 or half_x <= 0 or half_y <= 0:
        raise ValueError("invalid gunny sack bounds")
    profiles = (
        (0.00, 0.74, 0.74, 0.50),
        (0.07, 0.91, 0.90, 0.68),
        (0.24, 1.00, 0.98, 0.46),
        (0.58, 1.04, 1.01, 0.50),
        (0.80, 1.00, 0.98, 0.54),
        (0.93, 0.90, 0.89, 0.51),
        (0.98, 0.72, 0.72, 0.48),
        (1.00, 0.42, 0.42, 0.40),
    )
    rings = []
    for t, sx, sy, corner in profiles:
        ring = _rounded_rect(
            cx, cy, half_x * sx, half_y * sy, min(half_x * sx, half_y * sy) * corner
        )
        z = z0 + height * t
        rings.append([(x, y, z) for x, y in ring])
    count = len(rings[0])
    bottom_center = (cx, cy, z0)
    top_center = (cx, cy, z1)
    for i in range(count):
        j = (i + 1) % count
        mesh.face([bottom_center, rings[0][j], rings[0][i]], mat)
        for lower, upper in zip(rings, rings[1:]):
            mesh.face([lower[i], lower[j], upper[j], upper[i]], mat)
        mesh.face([rings[-1][i], rings[-1][j], top_center], mat)


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _pallet(mesh):
    for x in (-0.30, 0.0, 0.30):
        _box(mesh, (x - 0.05, x + 0.05, -0.37, 0.37, 0.00, 0.09), "wood")
    for y in (-0.29, 0.0, 0.29):
        _box(mesh, (-0.44, 0.44, y - 0.075, y + 0.075, 0.08, 0.13), "wood")


def _expose(image, factor):
    channels = image.split()
    rgb = [
        Image.eval(channel, lambda value: min(255, round(value * factor)))
        for channel in channels[:3]
    ]
    return Image.merge("RGBA", (*rgb, channels[3]))


def _canvas(values, image, fabric):
    canvas = Image.new("RGBA", (values[6], values[7]), (162, 126, 78, 255))
    for y in range(0, canvas.height, fabric.height):
        for x in range(0, canvas.width, fabric.width):
            canvas.alpha_composite(
                fabric.crop(
                    (
                        0,
                        0,
                        min(fabric.width, canvas.width - x),
                        min(fabric.height, canvas.height - y),
                    )
                ),
                (x, y),
            )
    canvas.alpha_composite(image, (values[4], values[5]))
    canvas.putalpha(255)
    return _expose(canvas, EXPOSURE)


def _swatch(image, values, center, fallback, expose=True):
    x, y = center
    half = 8
    bounds = (
        max(0, x - half - values[4]),
        max(0, y - half - values[5]),
        min(image.width, x + half - values[4]),
        min(image.height, y + half - values[5]),
    )
    crop = image.crop(bounds).convert("RGBA")
    pixels = [p[:3] for p in crop.getdata() if p[3] > 160]
    if not pixels:
        rgb = fallback
    else:
        rgb = tuple(
            min(
                255,
                round(
                    sum(p[c] for p in pixels)
                    / len(pixels)
                    * (EXPOSURE if expose else 1.0)
                ),
            )
            for c in range(3)
        )
    background = Image.new("RGBA", crop.size, (*rgb, 255))
    background.alpha_composite(_expose(crop, EXPOSURE) if expose else crop)
    return background.resize((32, 32), Image.Resampling.NEAREST)


def _transform(mesh, facing):
    if facing == "E":
        return mesh.transformed(degrees=-90, dx=0.19, dy=0.05)
    return mesh.transformed(dx=-0.0155, dy=0.0155)


def _assign_uv(mesh, source_key, fabric_key, wood_key, alpha):
    camera = (0.6123724357, 0.6123724357, 0.5)
    for index, (points, material, _uv) in enumerate(mesh.faces):
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(v * v for v in normal))
        visible = sum(normal[j] / length * camera[j] for j in range(3)) > 0.08
        u = sum(64.0 + 64.0 * (x - y) for x, y, _ in points) / len(points)
        v = sum(224.0 + 32.0 * (x + y) - K * z for x, y, z in points) / len(points)
        px, py = round(u - 0.5), round(v - 0.5)
        painted = (
            0 <= px < alpha.width
            and 0 <= py < alpha.height
            and alpha.getpixel((px, py)) > 0
        )
        if material == "wood":
            key = source_key if visible and painted else wood_key
        else:
            key = source_key if visible and painted else fabric_key
        if key != source_key:
            uv = (
                [(0.5, 0.5)] * len(points)
                if material == "wood"
                else [
                    (
                        min(1.0, max(0.0, 0.5 + 0.45 * (x + y))),
                        min(1.0, max(0.0, z / 0.95)),
                    )
                    for x, y, z in points
                ]
            )
            mesh.faces[index] = (points, key, uv)
            continue
        uv = []
        for x, y, z in points:
            tex_u = 64.0 + 64.0 * (x - y)
            tex_v = 224.0 + 32.0 * (x + y) - K * z
            uv.append(
                (
                    max(0.0, min(1.0, (tex_u - 0.5) / 127.0)),
                    max(0.0, min(1.0, (tex_v - 0.5) / 255.0)),
                )
            )
        mesh.faces[index] = (points, key, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in {"S", "E"}:
        raise ValueError("unexpected gunny-bag facing")
    source_key = PREFIX + name.rsplit("_", 1)[1] + "_source"
    fabric_key = source_key + "_burlap"
    wood_key = source_key + "_wood"
    source_alpha = Image.new("L", (values[6], values[7]), 0)
    source_alpha.paste(image.getchannel("A"), (values[4], values[5]))
    fabric_base = _swatch(image, values, (64, 165), (169, 136, 91), expose=False)
    canvas = _canvas(values, image, fabric_base)
    images.setdefault(source_key, canvas)
    if fabric_key not in images:
        colored = [
            p[:3]
            for p in image.getdata()
            if p[3] >= 220 and p[0] > p[1] > p[2] and p[0] > 65
        ]
        colored.sort(key=sum)
        base = colored[len(colored) * 3 // 5] if colored else (169, 136, 91)
        fabric = Image.new("RGBA", (32, 32))
        fabric.putdata(
            [
                tuple(
                    min(255, round(c * (0.88 + 0.028 * ((x * 7 + y * 3 + x * y) % 12))))
                    for c in base
                )
                + (255,)
                for y in range(32)
                for x in range(32)
            ]
        )
        images[fabric_key] = fabric
    images.setdefault(wood_key, _swatch(image, values, (56, 238), (119, 79, 43)))
    mesh = Mesh()
    if facing == "S":
        _pallet(mesh)
        _bag(mesh, -0.15, 0.13, 0.11, 0.36, 0.33, 0.31, "bag")
        _bag(mesh, 0.15, -0.13, 0.11, 0.36, 0.33, 0.31, "bag")
        _bag(mesh, -0.15, -0.13, 0.30, 0.55, 0.33, 0.31, "bag")
        _bag(mesh, 0.15, 0.13, 0.30, 0.55, 0.33, 0.31, "bag")
        _bag(mesh, -0.15, -0.15, 0.49, 0.73, 0.41, 0.31, "bag")
        mesh = _transform(mesh, facing)
    else:
        _bag(mesh, -0.09, 0.08, 0.00, 0.37, 0.41, 0.38, "bag")
        _bag(mesh, -0.025, 0.033, 0.31, 0.68, 0.41, 0.38, "bag")
        _bag(mesh, -0.07, -0.035, 0.62, 0.87, 0.41, 0.38, "bag")
        mesh = _transform(mesh, facing)
    mesh.smooth({"bag"})
    _assign_uv(mesh, source_key, fabric_key, wood_key, source_alpha)
    description = (
        "S-facing five-sack staggered sandbag pile with rounded closed burlap volumes; "
        "three-runner wooden pallet support"
        if facing == "S"
        else "E-facing three-sack staggered pile with rounded closed burlap volumes; sack base directly grounded"
    ) + f"; Surface/other source properties preserved; {mesh.triangles()} triangles"
    return mesh, description
