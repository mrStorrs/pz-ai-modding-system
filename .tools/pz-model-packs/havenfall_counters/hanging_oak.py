"""High-mounted HavenFall cabinet sections with source-matched door fronts."""

import math

from PIL import Image

from model_geometry import Mesh  # noqa: E402


SLUG = "havenfall_conuters01_40"
CAMERA_XY = (0.6123724357, 0.6123724357)
CAMERA_Z_SCALE = 78.383666
BASE_COLOR = (54, 38, 27)
NAMES = {
    "HavenFall-conuters-01_40",
    "HavenFall-conuters-01_41",
    "HavenFall-conuters-01_42",
}


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), BASE_COLOR + (255,))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = pixels[x, y]
            if a < 255:
                pixels[x, y] = tuple(
                    (c * a + base * (255 - a) + 127) // 255
                    for c, base in zip((r, g, b), BASE_COLOR)
                ) + (255,)
    return canvas


def _lit_source_canvas(values, image, normal):
    shade = 0.65 + 0.35 * max(
        0, normal[0] * 0.3 + normal[1] * 0.4 + normal[2] * 0.8660254
    )
    canvas = _source_canvas(values, image)
    pixels = canvas.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (
                min(255, round(r / shade)),
                min(255, round(g / shade)),
                min(255, round(b / shade)),
                255,
            )
    return canvas


def _source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - CAMERA_Z_SCALE * z
    return min(127, max(0, u)) / 127, min(255, max(0, v)) / 255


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
    if _polygon_area(points) < 0:
        remaining.reverse()
    triangles = []
    while len(remaining) > 3:
        for i, current in enumerate(remaining):
            previous, following = remaining[i - 1], remaining[(i + 1) % len(remaining)]
            a, b, c = points[previous], points[current], points[following]
            turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if turn > 1e-10:
                triangles.append((previous, current, following))
                remaining.pop(i)
                break
        else:
            raise ValueError("Cabinet outline cannot be triangulated")
    triangles.append(tuple(remaining))
    return triangles


def _knob_on_y(mesh, x, y, z, knob_material):
    mesh.ellipsoid(
        x, y + 0.006, z, 0.018, 0.018, 0.018, knob_material, sides=8, rings=4
    )


def _knob_on_x(mesh, x, y, z, knob_material):
    mesh.ellipsoid(
        x + 0.006, y, z, 0.018, 0.018, 0.018, knob_material, sides=8, rings=4
    )


def _projected_knob(px, py, plane, value):
    if plane == "y":
        x, y = value + (px - 64) / 64, value
    else:
        x, y = value, value - (px - 64) / 64
    z = (224 + 32 * (x + y) - py) / CAMERA_Z_SCALE
    return x, y, z


def _visible_source_bounds(values, image):
    alpha = image.convert("RGBA").getchannel("A")
    mask = alpha.point(lambda value: 255 if value >= 128 else 0)
    bounds = mask.getbbox()
    if bounds is None:
        raise ValueError("The facing source has no visible pixels")
    return (
        values[4] + bounds[0],
        values[4] + bounds[2],
        values[5] + bounds[1],
        values[5] + bounds[3],
    )


def _cabinet_spec(name, values, image):
    x0, x1, y0, y1 = _visible_source_bounds(values, image)
    projected_span = (x1 - x0) / 64
    center_difference = ((x0 + x1) / 2 - 64) / 64
    if name.endswith("_40"):
        dx = 1.0
        dy = projected_span - dx
        y_min = -0.5
        y_center = y_min + dy / 2
        x_center = center_difference + y_center
        x_min = x_center - dx / 2
        x_max, y_max = x_min + dx, y_min + dy
        outline = [(x_min, y_min), (x_max, y_min), (x_max, y_max), (x_min, y_max)]
        knobs = [
            ("y", _projected_knob(49, 55, "y", y_max)),
            ("y", _projected_knob(66, 55, "y", y_max)),
        ]
    elif name.endswith("_41"):
        dx = projected_span - 1.0
        dy = 1.0
        x_min = -0.5
        x_center = x_min + dx / 2
        y_center = x_center - center_difference
        y_min = y_center - dy / 2
        x_max, y_max = x_min + dx, y_min + dy
        outline = [(x_min, y_min), (x_max, y_min), (x_max, y_max), (x_min, y_max)]
        knobs = [
            ("x", _projected_knob(75, 55, "x", x_max)),
            ("x", _projected_knob(91, 55, "x", x_max)),
        ]
    else:
        dx = projected_span / 2 + center_difference
        dy = projected_span / 2 - center_difference
        x_min = y_min = -0.5
        x_max, y_max = x_min + dx, y_min + dy
        x_mid, y_mid = (x_min + x_max) / 2, (y_min + y_max) / 2
        outline = [
            (x_min, y_min),
            (x_max, y_min),
            (x_max, y_mid),
            (x_mid, y_mid),
            (x_mid, y_max),
            (x_min, y_max),
        ]
        knobs = [
            ("y", _projected_knob(72, 55, "y", y_mid)),
            ("x", _projected_knob(55, 55, "x", x_mid)),
        ]
    return outline, knobs


def _make_mesh(
    name,
    values,
    image,
    facing,
    source_x,
    source_y,
    source_top,
    back_material,
    knob_material,
):
    outline, knobs = _cabinet_spec(name, values, image)
    if _polygon_area(outline) < 0:
        outline.reverse()
    min_sum = min(x + y for x, y in outline)
    max_sum = max(x + y for x, y in outline)
    _, _, source_min_y, source_max_y = _visible_source_bounds(values, image)
    top_z = (224 + 32 * min_sum - source_min_y) / CAMERA_Z_SCALE
    bottom_z = (224 + 32 * max_sum - source_max_y) / CAMERA_Z_SCALE
    if bottom_z <= 0 or top_z <= bottom_z:
        raise ValueError(f"Invalid high-cabinet anchor for {name}: {bottom_z}..{top_z}")
    cap_band, base_band = 0.052, 0.035
    mesh = Mesh()
    top = [(x, y, top_z) for x, y in outline]
    bottom = [(x, y, bottom_z) for x, y in outline]
    for a, b, c in _triangulate(outline):
        mesh.face(
            [top[a], top[b], top[c]],
            source_top,
            [_source_uv(p) for p in (top[a], top[b], top[c])],
        )
        mesh.face(
            [bottom[c], bottom[b], bottom[a]], back_material, [(0, 1), (0, 1), (0, 1)]
        )
    z_sections = [bottom_z, bottom_z + base_band, top_z - cap_band, top_z]
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        outward = (b[1] - a[1], a[0] - b[0])
        visible = outward[0] * CAMERA_XY[0] + outward[1] * CAMERA_XY[1] > 0
        material = (
            (source_x if outward[0] > 0 else source_y) if visible else back_material
        )
        for low, high in zip(z_sections, z_sections[1:]):
            points = [
                (a[0], a[1], low),
                (b[0], b[1], low),
                (b[0], b[1], high),
                (a[0], a[1], high),
            ]
            if visible:
                uv = [_source_uv(p) for p in points]
            else:
                dx, dy = b[0] - a[0], b[1] - a[1]
                uv = [
                    (
                        (p[0] - min(a[0], b[0])) / abs(dx)
                        if abs(dx) > abs(dy)
                        else (p[1] - min(a[1], b[1])) / abs(dy),
                        1 - (p[2] - bottom_z) / (top_z - bottom_z),
                    )
                    for p in points
                ]
            mesh.face(points, material, uv)
    for plane, (x, y, z) in knobs:
        if plane == "x":
            _knob_on_x(mesh, x, y, z, knob_material)
        else:
            _knob_on_y(mesh, x, y, z, knob_material)
    return mesh, bottom_z, top_z


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("GroupName") != "ESHF_messy hanging 03"
        or props.get("ItemHeight") != "80"
        or "IsHigh" not in props
    ):
        raise ValueError(f"Unexpected high counter metadata on {name}")
    facing = props.get("Facing")
    if facing not in {"S", "E", "N"}:
        raise ValueError(f"Unexpected facing for {name}: {facing}")
    if source_art is None or name not in source_art:
        raise ValueError("Exact facing source art is required")
    source_values, source_image = source_art[name]
    source_materials = {
        "x": f"{SLUG}_{name}_front_x",
        "y": f"{SLUG}_{name}_front_y",
        "top": f"{SLUG}_{name}_top",
    }
    back_material = f"{SLUG}_{name}_wood"
    knob_material = f"{SLUG}_{name}_knob"
    source_normals = {"x": (1, 0, 0), "y": (0, 1, 0), "top": (0, 0, 1)}
    for side, material in source_materials.items():
        if material not in images:
            images[material] = _lit_source_canvas(
                source_values, source_image, source_normals[side]
            )
    if back_material not in images:
        crop = source_image.convert("RGBA").crop(
            (20, 62, min(56, source_image.width), min(90, source_image.height))
        )
        if crop.width < 20 or crop.height < 20:
            raise ValueError(f"No usable sampled cabinet panel for {name}")
        panel = Image.new("RGBA", crop.size, BASE_COLOR + (255,))
        panel.alpha_composite(crop)
        images[back_material] = panel
    if knob_material not in images:
        images[knob_material] = Image.new("RGBA", (4, 4), (41, 29, 21, 255))
    mesh, bottom_z, top_z = _make_mesh(
        name,
        values,
        source_image,
        facing,
        source_materials["x"],
        source_materials["y"],
        source_materials["top"],
        back_material,
        knob_material,
    )
    description = f"High-mounted {'L-corner' if name.endswith('_42') else 'straight'} wood cabinet with paired doors and knobs; wall-contact back at local Z={bottom_z:.6f}, cap={top_z:.6f}"
    return mesh, description
