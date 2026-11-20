"""Source-projected L-corner counter for HavenFall ESHF_messy corner02."""

import math

from PIL import Image

from model_geometry import Mesh  # noqa: E402


SLUG = "havenfall_conuters01_16"
FACING_ANGLE = {"N": 0, "E": 90, "S": 180, "W": 270}
BASE_COLOR = (48, 34, 26)


def _source_canvas(values, image):
    width, height = values[6], values[7]
    canvas = Image.new("RGBA", (width, height), BASE_COLOR + (255,))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a != 255:
                pixels[x, y] = (
                    (r * a + BASE_COLOR[0] * (255 - a) + 127) // 255,
                    (g * a + BASE_COLOR[1] * (255 - a) + 127) // 255,
                    (b * a + BASE_COLOR[2] * (255 - a) + 127) // 255,
                    255,
                )
    return canvas


def _rotate(point, angle):
    x, y = point
    c, s = round(math.cos(math.radians(angle))), round(math.sin(math.radians(angle)))
    return (x * c - y * s, x * s + y * c)


def _source_uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - 78.383666 * z
    return min(127, max(0, px)) / 127, min(255, max(0, py)) / 255


def _panel_uv(point, a, b, height):
    x, y, z = point
    dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dx) > abs(dy):
        along = (x - min(a[0], b[0])) / abs(dx)
    else:
        along = (y - min(a[1], b[1])) / abs(dy)
    return along, 1 - z / height


def _polygon_area(points):
    return (
        sum(
            points[i][0] * points[(i + 1) % len(points)][1]
            - points[(i + 1) % len(points)][0] * points[i][1]
            for i in range(len(points))
        )
        / 2
    )


def _triangulate(points):
    remaining = list(range(len(points)))
    area = _polygon_area(points)
    if area < 0:
        remaining.reverse()
    result = []
    while len(remaining) > 3:
        for k, current in enumerate(remaining):
            prev = remaining[k - 1]
            nxt = remaining[(k + 1) % len(remaining)]
            a, b, c = points[prev], points[current], points[nxt]
            turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if turn <= 1e-10:
                continue
            result.append((prev, current, nxt))
            remaining.pop(k)
            break
        else:
            raise ValueError("Could not triangulate L-shaped counter footprint")
    result.append(tuple(remaining))
    return result


def _face(mesh, points, material):
    mesh.face(points, material, [_source_uv(point) for point in points])


def _counter_mesh(material, panel_material, facing):
    # Missing rear corner leaves a real open inside corner on this counter run.
    outline = [
        (-0.5, 0.0),
        (0.0, 0.0),
        (0.0, -0.5),
        (0.5, -0.5),
        (0.5, 0.5),
        (-0.5, 0.5),
    ]
    angle = FACING_ANGLE[facing]
    outline = [_rotate(point, angle) for point in outline]
    if _polygon_area(outline) < 0:
        outline.reverse()
    height = 34 * math.sqrt(6) / 96
    base_band, top_band = 0.055, 0.075
    mesh = Mesh()
    top = [(x, y, height) for x, y in outline]
    bottom = [(x, y, 0.0) for x, y in outline]
    for a, b, c in _triangulate(outline):
        _face(mesh, [top[a], top[b], top[c]], material)
        _face(mesh, [bottom[c], bottom[b], bottom[a]], material)
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        z_sections = [0.0, base_band, height - top_band, height]
        for low, high in zip(z_sections, z_sections[1:]):
            points = [
                (a[0], a[1], low),
                (b[0], b[1], low),
                (b[0], b[1], high),
                (a[0], a[1], high),
            ]
            normal_xy = (b[1] - a[1], a[0] - b[0])
            facing_dot = normal_xy[0] * 0.6123724357 + normal_xy[1] * 0.6123724357
            if facing_dot > 0:
                _face(mesh, points, material)
            else:
                mesh.face(
                    points,
                    panel_material,
                    [_panel_uv(point, a, b, height) for point in points],
                )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in {
        "HavenFall-conuters-01_16",
        "HavenFall-conuters-01_18",
        "HavenFall-conuters-01_20",
        "HavenFall-conuters-01_22",
    }:
        return None
    facing = props.get("Facing")
    if facing not in FACING_ANGLE or props.get("Surface") != "34":
        raise ValueError(f"Unexpected authored counter metadata on {name}")
    material = f"{SLUG}_{name}"
    panel_material = f"{SLUG}_{name}_panel"
    if material not in images:
        if source_art is None or name not in source_art:
            raise ValueError("Exact facing source art is required for projection")
        source_values, source_image = source_art[name]
        images[material] = _source_canvas(source_values, source_image)
    if panel_material not in images:
        source_values, source_image = source_art[name]
        crop = source_image.convert("RGBA").crop((15, 64, 50, 112))
        if crop.size != (35, 48):
            raise ValueError(f"Counter source is too small for side finish: {name}")
        base = Image.new("RGBA", crop.size, BASE_COLOR + (255,))
        base.alpha_composite(crop)
        images[panel_material] = base
    return (
        _counter_mesh(material, panel_material, facing),
        "L-shaped corner counter; open inside corner, source-projected visible wood and source-sampled unseen side panels, Surface=34 support plane",
    )
