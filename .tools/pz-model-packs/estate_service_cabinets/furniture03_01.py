"""Source-projected finite Ro-Miku SGT-CM counter geometry."""

import math
from PIL import Image
from model_geometry import Mesh


NAMES = {
    "robin_furniture03_1",
    "robin_furniture03_3",
    "robin_furniture03_5",
    "robin_furniture03_7",
}


def _restore(values, image):
    canvas = Image.new("RGBA", (int(values[6]), int(values[7])))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _uv(point):
    x, y, z = point
    u = (64 + 64 * (x - y)) / 128
    v = (224 + 32 * (x + y) - 78.383666 * z) / 256
    return (u, v)


def _face(mesh, points, material, uv=None):
    mesh.face(points, material, [_uv(p) for p in points] if uv is None else uv)


def _box(mesh, x0, x1, y0, y1, z0, z1, materials):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    if isinstance(materials, str):
        materials = (materials,) * 6
    for points, material in zip(faces, materials):
        _face(mesh, points, material)


def _slab(mesh, x0, x1, y0, y1, z0, z1, chamfer, material, edge_material):
    outer = [
        (x0 + chamfer, y0),
        (x1 - chamfer, y0),
        (x1, y0 + chamfer),
        (x1, y1 - chamfer),
        (x1 - chamfer, y1),
        (x0 + chamfer, y1),
        (x0, y1 - chamfer),
        (x0, y0 + chamfer),
    ]
    # The lower and upper broad faces are convex octagons; side bands close the rim.
    _face(mesh, [(x, y, z0) for x, y in reversed(outer)], edge_material)
    _face(
        mesh,
        [(x, y, z1) for x, y in outer],
        material,
        [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in outer],
    )
    for i, (x, y) in enumerate(outer):
        j = (i + 1) % len(outer)
        xx, yy = outer[j]
        _face(mesh, [(x, y, z0), (xx, yy, z0), (xx, yy, z1), (x, y, z1)], edge_material)


def _swatch(images, prefix, image, predicate):
    key = "estate_furniture03_01_" + prefix
    if key not in images:
        pixels = [p[:3] for p in image.getdata() if p[3] > 200 and predicate(p[:3])]
        if not pixels:
            pixels = [p[:3] for p in image.getdata() if p[3] > 200]
        rgb = tuple(round(sum(p[i] for p in pixels) / len(pixels)) for i in range(3))
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def _worktop(images, image):
    key = "estate_furniture03_01_worktop"
    if key not in images:
        images[key] = image.crop((42, 140, 64, 160)).resize(
            (32, 32), Image.Resampling.BILINEAR
        )
        images[key].putalpha(Image.new("L", images[key].size, 255))
    return key


def _rotate(mesh, facing):
    degrees = {"E": 0, "S": 90, "N": -90, "W": 180}[facing]
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    result = Mesh()
    for points, material, uv in mesh.faces:
        rotated = [
            (round(x * c - y * s, 8), round(x * s + y * c, 8), z) for x, y, z in points
        ]
        # Each directional source is its own rendered view, so resample after rotation.
        result.face(rotated, material, uv)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    full = _restore(values, image)
    palette = full
    if source_art and "robin_furniture03_3" in source_art:
        palette_values, palette_crop = source_art["robin_furniture03_3"]
        palette = _restore(palette_values, palette_crop)
    dark = _swatch(
        images, "charcoal", palette, lambda p: max(p) < 100 and max(p) - min(p) < 35
    )
    teal = _swatch(
        images, "teal", palette, lambda p: p[1] > 60 and p[2] > 50 and p[0] < 75
    )
    rail = _swatch(
        images, "stone_rail", palette, lambda p: min(p) > 205 and max(p) - min(p) < 50
    )
    gold = _swatch(
        images,
        "gold_pull",
        palette,
        lambda p: p[0] > 130 and 60 < p[1] < 170 and p[2] < 100,
    )
    top = _worktop(images, palette)
    edge = _swatch(
        images,
        "worktop_edge",
        palette,
        lambda p: 100 < min(p) < 200 and max(p) - min(p) < 50,
    )
    # The east-facing source exposes an uninterrupted charcoal panel and teal drawer paint.
    images[dark] = palette.crop((13,187,25,207)).convert("RGB").convert("RGBA")
    images[teal] = palette.crop((69,213,77,219)).convert("RGB").convert("RGBA")
    mesh = Mesh()

    # The source footprint is shifted: it spans x=-.46..+.12 and y=-.52..+.50.
    # The dark carcass and lower plinth are finite, closed, and meet the floor.
    _box(mesh, -0.4596, 0.1036, -0.5216, 0.4922, 0.043, 0.7807, dark)
    _box(mesh, -0.4596, 0.1036, -0.5193, 0.5007, 0, 0.0488, dark)

    # Four drawer rails and offset pulls project from the single x-positive drawer face.
    _box(
        mesh,
        0.1006,
        0.1219,
        -0.472,
        0.443,
        0.095,
        0.758,
        (dark, teal, dark, dark, dark, teal),
    )
    pull_range = (-0.350,-0.270) if props["Facing"] == "S" else (0.235,0.315)
    for z in (0.280, 0.420, 0.560, 0.700):
        _box(mesh, 0.120, 0.138, -0.440, 0.430, z, z + 0.035, rail)
        _box(mesh, 0.119, 0.148, *pull_range, z - 0.061, z - 0.035, gold)

    # Thin stone worktop with source-measured footprint and softened rim corners.
    slab_bounds = (-0.491625,0.098325,-0.508375,0.508375) if props["Facing"] == "W" else (-0.4581,0.1219,-0.5193,0.5007)
    _slab(mesh, *slab_bounds, 0.777, 35 * 2.4494896 / 96, 0.018, top, edge)

    facing = props.get("Facing", "S")
    mesh = _rotate(mesh, facing)
    if facing == "S":
        mesh = mesh.transformed(dx=-0.02, dy=0.02)
    return (
        mesh,
        "Source-measured 0.58x1.02 floor-supported charcoal counter; single directional drawer face with four raised rails and offset pulls; source-projected stone worktop and own-surface finish.",
    )
