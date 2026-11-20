"""Source-finished, closed Ro-MG AC-01 steel crate sections."""

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
PREFIX = "estate_furniture04_00_"
NAMES = {"robin_furniture04_0", "robin_furniture04_1", "robin_furniture04_2"}
LIGHT = (0.3, 0.4, 0.8660254)
LEVELS = {
    "robin_furniture04_0": 0.0,
    "robin_furniture04_1": 0.78885,
    "robin_furniture04_2": 1.5777,
}
HALF_X = 0.4314
HALF_Y = 0.4285
HEIGHT = 0.8769
TRANSLATE_X = -0.0154
TRANSLATE_Y = -0.0154
TRANSLATE_Z = 0.0


def _source_canvas(values, crop):
    image = Image.new("RGBA", (values[6], values[7]), (22, 24, 23, 255))
    image.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return image


def _exposed_source(image, values, normal):
    shade = 0.65 + 0.35 * max(0.0, sum(a * b for a, b in zip(normal, LIGHT)))
    pixels = []
    for r, g, b, _ in image.getdata():
        pixels.append(
            (
                min(255, round(r / shade)),
                min(255, round(g / shade)),
                min(255, round(b / shade)),
                255,
            )
        )
    result = Image.new("RGBA", image.size)
    result.putdata(pixels)
    x, y = values[4], values[5]
    return result.crop((x - 4, y - 4, x + values[2] + 4, y + values[3] + 4))


def _source_material(image, key, values, normal, images):
    material = PREFIX + key
    if material not in images:
        images[material] = _exposed_source(image, values, normal)
    return material


def _sample(image, predicate, fallback):
    samples = [p[:3] for p in image.getdata() if p[3] >= 180 and predicate(*p[:3])]
    if not samples:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*samples))


def _flat(images, key, color):
    name = PREFIX + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return name


def _projection_uv(point, values):
    x, y, z = point
    sx = 64.0 + 64.0 * (x - y)
    sy = 224.0 + 32.0 * (x + y) - 78.383666 * z
    return (
        (sx - values[4] + 4 - 0.5) / (values[2] + 7),
        (sy - values[5] + 4 - 0.5) / (values[3] + 7),
    )


def _face(mesh, points, material, values, uv=None):
    mesh.face(
        points,
        material,
        uv if uv is not None else [_projection_uv(p, values) for p in points],
    )


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    if not (x0 < x1 and y0 < y1 and z0 < z1):
        raise ValueError("Degenerate crate component")
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], (0, 0, -1)),
        ([e, f, g, h], (0, 0, 1)),
        ([a, b, f, e], (0, -1, 0)),
        ([d, h, g, c], (0, 1, 0)),
        ([a, e, h, d], (-1, 0, 0)),
        ([b, c, g, f], (1, 0, 0)),
    ]
    for points, _ in faces:
        mesh.face(points, material)


def _body(mesh, zbase, dark, top_material, y_material, x_material, values):
    x0, x1 = -HALF_X + TRANSLATE_X, HALF_X + TRANSLATE_X
    y0, y1 = -HALF_Y + TRANSLATE_Y, HALF_Y + TRANSLATE_Y
    z0, z1 = zbase + TRANSLATE_Z, zbase + HEIGHT + TRANSLATE_Z
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], (0, 0, -1), dark),
        ([e, f, g, h], (0, 0, 1), top_material),
        ([a, b, f, e], (0, -1, 0), dark),
        ([d, h, g, c], (0, 1, 0), y_material),
        ([a, e, h, d], (-1, 0, 0), dark),
        ([b, c, g, f], (1, 0, 0), x_material),
    ]
    for points, normal, material in faces:
        if material in (top_material, y_material, x_material):
            _face(mesh, points, material, values)
        else:
            mesh.face(points, material)


def _raised_face_panel(
    mesh, orientation, zbase, material, source_material, dark, values
):
    x0, x1 = -HALF_X + TRANSLATE_X, HALF_X + TRANSLATE_X
    y0, y1 = -HALF_Y + TRANSLATE_Y, HALF_Y + TRANSLATE_Y
    z0, z1 = zbase + 0.095 + TRANSLATE_Z, zbase + 0.782 + TRANSLATE_Z
    edge = 0.055
    if orientation == "+y":
        y = y1 + 0.004
        points = [
            (x0 + edge, y, z0),
            (x0 + edge, y, z1),
            (x1 - edge, y, z1),
            (x1 - edge, y, z0),
        ]
        normal = (0, 1, 0)
    else:
        x = x1 + 0.004
        points = [
            (x, y0 + edge, z0),
            (x, y1 - edge, z0),
            (x, y1 - edge, z1),
            (x, y0 + edge, z1),
        ]
        normal = (1, 0, 0)
    back = [
        (px - normal[0] * 0.012, py - normal[1] * 0.012, pz) for px, py, pz in points
    ]
    _face(mesh, points, source_material, values)
    mesh.face(list(reversed(back)), dark)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([points[i], back[i], back[j], points[j]], material)


def _rails(mesh, zbase, steel, dark):
    x0, x1 = -HALF_X + TRANSLATE_X, HALF_X + TRANSLATE_X
    y0, y1 = -HALF_Y + TRANSLATE_Y, HALF_Y + TRANSLATE_Y
    z0, z1 = zbase + TRANSLATE_Z, zbase + HEIGHT + TRANSLATE_Z
    x0, x1, y0, y1 = x0 - 0.004, x1 + 0.004, y0 - 0.004, y1 + 0.004
    w = 0.047
    # Four full-height edge uprights physically meet the base and lid rails.
    for x in (x0, x1 - w):
        for y in (y0, y1 - w):
            _box(mesh, x, x + w, y, y + w, z0 + 0.003, z1 - 0.003, steel)
    # Perimeter straps frame the lidded top and reinforce the floor edge.
    for zlo, zhi in ((z0, z0 + 0.045), (z1 - 0.060, z1)):
        for y in (y0, y1 - w):
            _box(
                mesh,
                x0 + w - 0.003,
                x1 - w + 0.003,
                y + 0.002,
                y + w - 0.002,
                zlo,
                zhi,
                steel,
            )
        for x in (x0, x1 - w):
            _box(
                mesh,
                x + 0.002,
                x + w - 0.002,
                y0 + w - 0.003,
                y1 - w + 0.003,
                zlo + 0.002,
                zhi - 0.002,
                steel,
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("Expected the verified 128x256 source canvas")
    if source_art is None or name not in source_art:
        raise ValueError("All exact source art is required")
    if props.get("GroupName") != "Ro-MG AC-01" or props.get("CustomName") != "Crate":
        raise ValueError("AC-01 source properties changed")

    full = _source_canvas(values, image)
    dark_rgb = _sample(
        full, lambda r, g, b: max(r, g, b) < 55 and abs(r - g) < 24, (21, 24, 23)
    )
    steel_rgb = _sample(
        full,
        lambda r, g, b: (
            min(r, g, b) > 85
            and max(r, g, b) < 235
            and max(r, g, b) - min(r, g, b) < 28
        ),
        (139, 143, 143),
    )
    dark = _flat(images, "dark_metal", dark_rgb)
    steel = _flat(images, "steel_rails", steel_rgb)
    source_material_top = _source_material(
        full, name + "_top", values, (0, 0, 1), images
    )
    source_material_y = _source_material(full, name + "_y", values, (0, 1, 0), images)
    source_material_x = _source_material(full, name + "_x", values, (1, 0, 0), images)

    mesh = Mesh()
    zbase = LEVELS[name]
    _body(
        mesh,
        zbase,
        dark,
        source_material_top,
        source_material_y,
        source_material_x,
        values,
    )
    _raised_face_panel(mesh, "+y", zbase, steel, source_material_y, dark, values)
    _raised_face_panel(mesh, "+x", zbase, steel, source_material_x, dark, values)
    _rails(mesh, zbase, steel, dark)

    bounds = [p for points, _, _ in mesh.faces for p in points]
    if abs(min(p[2] for p in bounds) - (zbase + TRANSLATE_Z)) > 1e-8:
        raise ValueError("Crate base geometry lost its stack support plane")
    return mesh, (
        f"closed lidded steel crate, {name[-1]} stack level; corrugated painted panels, "
        + "source-mapped skull/rifle/top artwork, raised steel corner posts and rim straps"
    )
