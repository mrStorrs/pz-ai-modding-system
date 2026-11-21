"""Source-fitted Ro-Miku three-tier two-cell steel display rack."""

import math

from PIL import Image

from model_geometry import Mesh
from mesh_clip import clean_polygon, clip_polygon
from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal


OWNER = "Estate 39"
NAMES = {f"robin_furniture03_{i}" for i in (16, 18, 20, 22)}
PREFIX = "estate_furniture03_16_"
LABELS = ((-0.10, "red"), (0.53, "teal"), (1.17, "gold"))
LEVELS = (0.10, 0.80, 1.50)
SEAM = 0.64


def _solid(rgb, size=(16, 16)):
    return Image.new("RGBA", size, tuple(rgb) + (255,))


def _sample_patch(image, box, size=(16, 16)):
    patch = image.crop(box).convert("RGBA")
    if patch.size != size:
        patch = patch.resize(size, Image.Resampling.NEAREST)
    return patch


def _projected_plate_texture(source_art, z):
    source = Image.new("RGBA", (192, 288), (0, 0, 0, 0))
    for name in ("robin_furniture03_20", "robin_furniture03_22"):
        values, image = source_art[name]
        gx, gy = (0, 0) if name.endswith("20") else (1, 0)
        source.alpha_composite(
            image.convert("RGBA"),
            (values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy)),
        )
    pixels = source.load()
    samples = []
    for j in range(32):
        row = []
        for i in range(128):
            x = -0.375 + (i + 0.5) / 128 * 1.875
            y = -0.25 + (j + 0.5) / 32 * 0.5
            sx = int(64 + 64 * (x - y))
            sy = int(224 + 32 * (x + y) - 78.383666 * z)
            candidates = []
            # Ignore printed tags/posts; the sheet's own gray surface is the finish source.
            for radius in range(0, 5):
                for dy in range(-radius, radius + 1):
                    for dx in range(-radius, radius + 1):
                        if radius and max(abs(dx), abs(dy)) != radius:
                            continue
                        xx, yy = sx + dx, sy + dy
                        if 0 <= xx < source.width and 0 <= yy < source.height:
                            rgba = pixels[xx, yy]
                            if rgba[3] >= 200 and max(rgba[:3]) - min(rgba[:3]) <= 10:
                                candidates.append((dx * dx + dy * dy, rgba))
                if candidates:
                    row.append(min(candidates, key=lambda item: item[0])[1])
                    break
            if len(row) < i + 1:
                row.append((94, 94, 96, 255))
        samples.append(row)
    texture = Image.new("RGBA", (128, 32))
    for y, row in enumerate(samples):
        for x, rgba in enumerate(row):
            texture.putpixel((x, y), rgba)
    return texture


def _materials(images, source_art):
    keys = {
        key: PREFIX + key
        for key in (
            "plate_0",
            "plate_1",
            "plate_2",
            "frame",
            "dark",
            "white",
            "red",
            "teal",
            "gold",
        )
    }
    if all(key in images for key in keys.values()):
        return keys
    src_values, src_pixels = source_art["robin_furniture03_20"]
    src = src_pixels.convert("RGBA")
    ox, oy = src_values[4:6]
    for index, level in enumerate(LEVELS):
        images[keys[f"plate_{index}"]] = _projected_plate_texture(
            source_art, level + 0.035
        )
    # These are sampled from the opaque post pixels rather than the shadow or empty bay.
    opaque = [
        src.getpixel((x, y))[:3]
        for y in range(132 - oy, 150 - oy)
        for x in range(25 - ox, 33 - ox)
        if src.getpixel((x, y))[3] > 200
    ]
    mean = tuple(round(sum(c[i] for c in opaque) / len(opaque)) for i in range(3))
    images[keys["frame"]] = _solid(tuple(min(255, round(c * 1.24)) for c in mean))
    images[keys["dark"]] = _solid((56, 55, 55))
    images[keys["white"]] = _solid((255, 228, 240))
    images[keys["red"]] = _solid((224, 27, 94))
    images[keys["teal"]] = _solid((16, 128, 123))
    images[keys["gold"]] = _solid((143, 86, 0))
    return keys


def _box(mesh, bounds, material, uv=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    if uv is not None:
        for index in (start + 1,):
            points, key, old = mesh.faces[index]
            mesh.faces[index] = (points, key, list(uv))


def _tilted_box(bounds, material, angle):
    part = Mesh()
    _box(part, bounds, material)
    _, _, yc, zc = (
        bounds[0],
        bounds[1],
        (bounds[2] + bounds[3]) / 2,
        (bounds[4] + bounds[5]) / 2,
    )
    c, s = math.cos(angle), math.sin(angle)
    for index, (points, key, uv) in enumerate(part.faces):
        part.faces[index] = (
            [
                (x, yc + (y - yc) * c - (z - zc) * s, zc + (y - yc) * s + (z - zc) * c)
                for x, y, z in points
            ],
            key,
            uv,
        )
    return part


def _whole(images, source_art):
    k = _materials(images, source_art)
    m = Mesh()
    x0, x1 = -0.375, 1.50
    y0, y1 = -0.25, 0.25
    # The folded uprights on the source are visibly wider at the shelf ends.
    post = 0.043
    for x in (x0, x1):
        for y in (y0 + post / 2, y1 - post / 2):
            _box(
                m,
                (x - post / 2, x + post / 2, y - post / 2, y + post / 2, 0, 1.535),
                k["frame"],
            )
    _box(m, (0.47, 0.53, y0, y0 + post, 0, 1.535), k["frame"])
    # Thin solid metal plates with folded front and rear returns; the returns meet the posts.
    for level in LEVELS:
        top = level + 0.035
        _box(
            m,
            (x0, x1, y0, y1, level, top),
            k[f"plate_{LEVELS.index(level)}"],
            ((0, 0), (1, 0), (1, 1), (0, 1)),
        )
        lip = 0.022
        _box(m, (x0, x1, y1 - lip, y1, level - lip, level + 0.002), k["frame"])
        _box(m, (x0, x1, y0, y0 + lip, level - lip, level + 0.002), k["frame"])
    # Small dark fastener heads are attached to each visible post at the shelf rails.
    for x in (x0, x1 - post):
        for z in LEVELS:
            for y in (y1,):
                _box(
                    m,
                    (x + 0.007, x + 0.018, y - 0.004, y + 0.002, z + 0.006, z + 0.017),
                    k["dark"],
                )
    # White-edged color tags are separate finite plates fixed to the near shelf returns.
    for level in LEVELS:
        for x, color in LABELS:
            width, height = 0.188, 0.070
            zc = level + 0.025
            backing = (
                x - width / 2,
                x + width / 2,
                y1 - 0.001,
                y1 + 0.010,
                zc - height / 2,
                zc + height / 2,
            )
            fill = (
                x - width / 2 + 0.012,
                x + width / 2 - 0.012,
                y1 + 0.008,
                y1 + 0.011,
                zc - height / 2 + 0.010,
                zc + height / 2 - 0.010,
            )
            m.add(_tilted_box(backing, k["white"], 0.17))
            m.add(_tilted_box(fill, k[color], 0.17))
    return m


def _partition_local(mesh, axis, cell, seam):
    result = Mesh()
    labels = {PREFIX + key for key in ("white", "red", "teal", "gold")}
    for points, material, uv in mesh.faces:
        boundary = 0.5 if material in labels else seam
        vertices = list(zip(points, uv))
        if cell == 0:
            direction, limit = 1.0, boundary
        else:
            direction, limit = -1.0, 1.0 - boundary
        nx, ny = (direction, 0.0) if axis == 0 else (0.0, direction)
        clipped = clean_polygon(clip_polygon(vertices, nx, ny, limit))
        if len(clipped) >= 3:
            result.face(
                [point for point, _ in clipped],
                material,
                [coord for _, coord in clipped],
            )
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("The source art is required for sampled steel finishes")
    full = _whole(images, source_art)
    facing = props["Facing"]
    world = _reflect_diagonal(full) if facing == "E" else full
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    local_world = world.transformed(dx=-gx, dy=-gy)
    section = _partition_local(local_world, 1 if facing == "E" else 0, gx + gy, SEAM)
    return (
        section,
        "Open three-tier steel rack with corner uprights, rear center support and flush shelf tags",
    )
