"""Source-fitted electronic appliance cabinets for the two observed facings."""

import math
from PIL import Image
from cathaya_radioactive_barrel import padded, field_uv, expose
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"DylansRandomFurniture02_34", "DylansRandomFurniture02_35"}
PREFIX = "community_electronic_devices_"
K = 78.383666


def _canvas(values, image):
    result = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _tile(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _art(images, name, canvas):
    key = PREFIX + "source_" + name
    if key not in images:
        images[key] = canvas
    return key


def _box(mesh, bounds, key, art=None, art_faces=()):
    start = len(mesh.faces)
    mesh.box(*bounds, key)
    for face_index in art_faces:
        points, _, uv = mesh.faces[start + face_index]
        mesh.faces[start + face_index] = (points, art, uv)


def _finish(mesh, canvas, values, art, images):
    ox, oy, width, height = values[4], values[5], values[2], values[3]
    observed = canvas.crop((ox, oy, ox + width, oy + height))
    opaque = Image.new("RGBA", observed.size)
    pixels = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if observed.getpixel((x, y))[3] >= 128
    ]
    for y in range(height):
        for x in range(width):
            p = observed.getpixel((x, y))
            if p[3] < 255:
                near = min(pixels, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
                rgb = observed.getpixel(near)[:3]
                p = (*rgb, 255)
            opaque.putpixel((x, y), p)
    out = []
    for points, material, uv in mesh.faces:
        a = [points[1][i] - points[0][i] for i in range(3)]
        b = [points[2][i] - points[0][i] for i in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(x * x for x in n))
        normal = tuple(x / length for x in n)
        key = material + "_lit_" + "_".join(f"{x:.7f}" for x in normal)
        if key not in images:
            field = opaque if material == art else images[material]
            adjusted = Image.new("RGBA", field.size)
            adjusted.putdata([expose(p[:3], normal) for p in field.getdata()])
            images[key] = padded(adjusted)
        if material == art:
            uv = [
                field_uv((u - ox) / width, (v - oy) / height, width, height)
                for u, v in map(_project, points)
            ]
        else:
            field = images[material]
            uv = [field_uv(u, v, field.width, field.height) for u, v in uv]
        out.append((points, key, uv))
    mesh.faces = out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_34") else "S"
    if props.get("Facing") != facing or tuple(values[6:]) != (128, 256):
        raise ValueError("Electronic appliance source facing or canvas changed")
    canvas = _canvas(values, image)
    art = _art(images, name, canvas)
    side = (0, 0.42, 0.45) if facing == "E" else (0.42, 0, 0.45)
    u, v = _project(side)
    pixels = [
        canvas.getpixel((round(u) + dx, round(v) + dy))
        for dx in range(-2, 3)
        for dy in range(-2, 3)
    ]
    if any(p[3] < 128 for p in pixels):
        raise ValueError("Appliance side finish sample crosses the silhouette")
    rgb = tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))
    body = _tile(images, PREFIX + name + "_body", rgb)

    mesh = Mesh()
    _box(mesh, (-0.42, 0.42, -0.42, 0.42, 0.0, 0.915), body, art, (3, 5))
    _box(mesh, (-0.42, 0.42, -0.42, 0.42, 0.91, 0.933), body, art, (1, 3, 5))
    if facing == "E":
        _box(mesh, (0.417, 0.425, -0.405, 0.405, 0.018, 0.865), body, art, (5,))
        _box(mesh, (0.417, 0.425, -0.395, 0.395, 0.87, 0.917), body, art, (5,))
    else:
        _box(mesh, (-0.405, 0.405, 0.417, 0.425, 0.018, 0.865), body, art, (3,))
        _box(mesh, (-0.395, 0.395, 0.417, 0.425, 0.87, 0.917), body, art, (3,))
    _finish(mesh, canvas, values, art, images)
    return (
        mesh,
        "Source-fitted electronic appliance cabinet with a separate top cover, lower front access panel and raised control fascia.",
    )
