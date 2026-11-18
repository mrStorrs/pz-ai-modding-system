"""Build Cathaya's two-facing, two-cell Baihe calligraphy plaque."""

import statistics

from PIL import Image

from model_geometry import Mesh


OWNER = "Cathaya Valley 2.0 B42 version"
FACING = {
    "cathaya_furniture_02_4": ("E", (0, 1)),
    "cathaya_furniture_02_5": ("E", (0, 0)),
    "cathaya_furniture_02_6": ("S", (0, 0)),
    "cathaya_furniture_02_7": ("S", (1, 0)),
}
K = 78.383666
BACK_DEPTH = 0.0
FRAME_DEPTH = 0.025
TRIM_DEPTH = 0.030
PRINT_DEPTH = 0.028


def _source_composite(facing, source_art):
    entries = []
    for name, (face, grid) in FACING.items():
        if face != facing:
            continue
        values, crop = source_art[name]
        ox, oy, width, height = values[4:8]
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
        gx, gy = grid
        entries.append((grid, canvas, (64 * (gx - gy), 32 * (gx + gy))))
    left = min(offset[0] for _, _, offset in entries)
    top = min(offset[1] for _, _, offset in entries)
    right = max(offset[0] + canvas.width for _, canvas, offset in entries)
    bottom = max(offset[1] + canvas.height for _, canvas, offset in entries)
    composite = Image.new("RGBA", (right - left, bottom - top), (0, 0, 0, 0))
    for _, canvas, (x, y) in sorted(entries, key=lambda item: sum(item[0])):
        composite.alpha_composite(canvas, (x - left, y - top))
    return composite, (left, top)


def _frontmost_seam(facing, source_art):
    name = "cathaya_furniture_02_4" if facing == "E" else "cathaya_furniture_02_7"
    values, crop = source_art[name]
    gx, gy = FACING[name][1]
    offset_u = 64 * (gx - gy)
    left, _, right, _ = crop.getchannel("A").getbbox()
    if facing == "E":
        return right + values[4] + offset_u
    return left + values[4] + offset_u


def _plane_bounds(image, origin, facing, bright=False):
    pixels = image.load()
    x_values, q_values = [], []
    sign = 1 if facing == "E" else -1
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, alpha = pixels[x, y]
            selected = alpha >= 128
            if bright:
                selected = selected and min(r, g, b) >= 160
            if not selected:
                continue
            u, v = x + origin[0] + 0.5, y + origin[1] + 0.5
            x_values.append(u)
            q_values.append(u + sign * 2 * v)
    if not x_values:
        raise ValueError(f"No {'bright ' if bright else ''}source pixels for {facing}")
    return (
        min(x_values) - 0.5,
        max(x_values) + 0.5,
        min(q_values) - 1.5,
        max(q_values) + 1.5,
    )


def _quad(bounds, facing):
    xmin, xmax, qmin, qmax = bounds
    if facing == "E":
        return [
            (xmin, (qmin - xmin) / 2),
            (xmax, (qmin - xmax) / 2),
            (xmax, (qmax - xmax) / 2),
            (xmin, (qmax - xmin) / 2),
        ]
    return [
        (xmin, (xmin - qmax) / 2),
        (xmax, (xmax - qmax) / 2),
        (xmax, (xmax - qmin) / 2),
        (xmin, (xmin - qmin) / 2),
    ]


def _inset(bounds, x_inset, q_inset):
    xmin, xmax, qmin, qmax = bounds
    return xmin + x_inset, xmax - x_inset, qmin + q_inset, qmax - q_inset


def _wood_finish(image):
    samples = []
    for r, g, b, alpha in image.getdata():
        if alpha >= 128 and r > g * 1.22 and g > b * 1.12 and r < 190:
            samples.append((r, g, b))
    if not samples:
        raise ValueError("Could not recover the source wood frame color")
    color = tuple(
        round(statistics.median(sample[i] for sample in samples)) for i in range(3)
    )
    texture = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8):
            variation = ((x * 7 + y * 3) % 5) - 2
            texture.putpixel(
                (x, y), tuple(max(0, min(255, c + variation)) for c in color) + (255,)
            )
    return color, texture


def _light_print(image, facing):
    normal_light = 0.3 if facing == "E" else 0.4
    factor = 0.65 + 0.35 * normal_light
    result = image.copy()
    clipped = opaque_channels = 0
    values = result.load()
    for y in range(result.height):
        for x in range(result.width):
            r, g, b, alpha = values[x, y]
            if alpha < 128:
                continue
            channels = (r, g, b)
            adjusted = tuple(min(255, round(channel / factor)) for channel in channels)
            clipped += sum(channel / factor > 255 for channel in channels)
            opaque_channels += 3
            values[x, y] = adjusted + (alpha,)
    return result, factor, clipped / max(1, opaque_channels)


def _clip_u(polygon, boundary, keep_greater):
    result = []
    for start, end in zip(polygon, polygon[1:] + polygon[:1]):
        start_in = (
            start[0] >= boundary - 1e-9 if keep_greater else start[0] <= boundary + 1e-9
        )
        end_in = (
            end[0] >= boundary - 1e-9 if keep_greater else end[0] <= boundary + 1e-9
        )
        if start_in != end_in:
            t = (boundary - start[0]) / (end[0] - start[0])
            result.append(tuple(start[i] + t * (end[i] - start[i]) for i in range(3)))
        if end_in:
            result.append(end)
    return result


def _clip_cell(polygon, low, high):
    if len(polygon) < 3:
        return []
    clipped = _clip_u(polygon, low, True)
    if len(clipped) < 3:
        return []
    clipped = _clip_u(clipped, high, False)
    return clipped if len(clipped) >= 3 else []


def _wall_point(facing, grid, point):
    u, v, depth = point
    gx, gy = grid
    if facing == "E":
        local_u = u + 64 * gy
        x = -0.5 + depth
        y = 0.5 + depth - local_u / 64
    else:
        local_u = u - 64 * gx
        y = -0.5 + depth
        x = local_u / 64 - 1.5 + depth
    local_v = v - 32 * (gx + gy)
    z = (224 + 32 * (x + y) - local_v) / K
    return x, y, z


def _local_uv(point, image, origin):
    u, v, _ = point
    x, y = u - origin[0], v - origin[1]
    return (
        max(0.0, min(1.0, (x - 0.5) / (image.width - 1))),
        max(0.0, min(1.0, (y - 0.5) / (image.height - 1))),
    )


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _add_face(mesh, facing, grid, polygon, material, image, origin, target, seam):
    clipped = _clip_cell(polygon, *_cell_u_bounds(facing, grid, seam))
    if len(clipped) < 3:
        return
    points = [_wall_point(facing, grid, point) for point in clipped]
    normal = _cross(points[0], points[1], points[2])
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        clipped.reverse()
        points.reverse()
    mesh.face(
        points,
        material,
        [_local_uv(point, image, origin) for point in clipped],
    )


def _cell_u_bounds(facing, grid, seam):
    gx, gy = grid
    if facing == "E":
        return (-64 * gy, seam) if gy == 1 else (seam, 64)
    return (64, seam) if gx == 0 else (seam, 192)


def _build(name, props, values, source_art, images):
    facing, grid = FACING[name]
    print_key = f"cathaya_baihe_print_{facing}"
    wood_key = f"cathaya_baihe_sampled_wood_{facing}"
    composite, origin = _source_composite(facing, source_art)
    outer_bounds = _plane_bounds(composite, origin, facing)
    print_bounds = _plane_bounds(composite, origin, facing, bright=True)
    frame_inner_bounds = _inset(outer_bounds, 2, 4)
    if not (
        outer_bounds[0] < frame_inner_bounds[0] < print_bounds[0]
        and outer_bounds[2] < frame_inner_bounds[2] < print_bounds[2]
    ):
        raise ValueError(
            f"Frame layers are not nested for {facing}: {outer_bounds}, {frame_inner_bounds}, {print_bounds}"
        )
    _, wood_texture = _wood_finish(composite)
    lit_print, light_factor, clipped_fraction = _light_print(composite, facing)
    images[print_key] = lit_print
    if wood_key not in images:
        images[wood_key] = wood_texture
    data = {
        "composite": composite,
        "origin": origin,
        "outer": _quad(outer_bounds, facing),
        "frame_inner": _quad(frame_inner_bounds, facing),
        "print": _quad(print_bounds, facing),
        "light_factor": light_factor,
        "clipped_fraction": clipped_fraction,
        "seam_u": _frontmost_seam(facing, source_art),
    }
    composite, origin = data["composite"], data["origin"]
    mesh = Mesh()

    def add_face(*args):
        _add_face(*args, seam=data["seam_u"])

    center_u = sum(point[0] for point in data["outer"]) / 4
    center_v = sum(point[1] for point in data["outer"]) / 4
    center = (center_u, center_v, FRAME_DEPTH)
    front_target = (1, 0, 0) if facing == "E" else (0, 1, 0)
    back_target = tuple(-value for value in front_target)

    def uvface(coords, depth):
        return [(u, v, depth) for u, v in coords]

    outer = data["outer"]
    frame_inner = data["frame_inner"]
    print_quad = data["print"]
    add_face(
        mesh,
        facing,
        grid,
        uvface(list(reversed(outer)), BACK_DEPTH),
        wood_key,
        composite,
        origin,
        back_target,
    )

    for index in range(4):
        following = (index + 1) % 4
        outer_mid = (
            (outer[index][0] + outer[following][0]) / 2,
            (outer[index][1] + outer[following][1]) / 2,
            FRAME_DEPTH,
        )
        radial = _wall_point(facing, (0, 0), outer_mid)
        radial = tuple(
            radial[i] - _wall_point(facing, (0, 0), center)[i] for i in range(3)
        )
        add_face(
            mesh,
            facing,
            grid,
            [
                (*outer[index], FRAME_DEPTH),
                (*outer[following], FRAME_DEPTH),
                (*outer[following], BACK_DEPTH),
                (*outer[index], BACK_DEPTH),
            ],
            wood_key,
            composite,
            origin,
            radial,
        )
        add_face(
            mesh,
            facing,
            grid,
            [
                (*outer[index], FRAME_DEPTH),
                (*outer[following], FRAME_DEPTH),
                (*frame_inner[following], FRAME_DEPTH),
                (*frame_inner[index], FRAME_DEPTH),
            ],
            print_key,
            composite,
            origin,
            front_target,
        )
        add_face(
            mesh,
            facing,
            grid,
            [
                (*frame_inner[index], TRIM_DEPTH),
                (*frame_inner[following], TRIM_DEPTH),
                (*print_quad[following], TRIM_DEPTH),
                (*print_quad[index], TRIM_DEPTH),
            ],
            print_key,
            composite,
            origin,
            front_target,
        )
        for boundary, high_depth, low_depth, inward in (
            (frame_inner, TRIM_DEPTH, FRAME_DEPTH, False),
            (print_quad, TRIM_DEPTH, PRINT_DEPTH, True),
        ):
            a, b = boundary[index], boundary[following]
            midpoint = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, TRIM_DEPTH)
            radial = _wall_point(facing, (0, 0), midpoint)
            radial = tuple(
                radial[i] - _wall_point(facing, (0, 0), center)[i] for i in range(3)
            )
            if inward:
                radial = tuple(-value for value in radial)
            add_face(
                mesh,
                facing,
                grid,
                [(*a, high_depth), (*b, high_depth), (*b, low_depth), (*a, low_depth)],
                wood_key,
                composite,
                origin,
                radial,
            )
    add_face(
        mesh,
        facing,
        grid,
        uvface(print_quad, PRINT_DEPTH),
        print_key,
        composite,
        origin,
        front_target,
    )

    if mesh.triangles() > 5000:
        raise ValueError(f"{name} uses {mesh.triangles()} triangles")
    expected_wall = -0.5
    axis = 0 if facing == "E" else 1
    if not any(
        abs(point[axis] - expected_wall) < 1e-8
        for points, _, _ in mesh.faces
        for point in points
    ):
        raise ValueError(f"{name} has no rear wall contact at {expected_wall}")
    return mesh, (
        f"Cell-owned section of a flat, two-cell framed calligraphy plaque; "
        f"{mesh.triangles()} triangles, measured print light factor "
        f"{data['light_factor']:.3f}, clipped "
        f"{data['clipped_fraction']:.1%} of opaque source RGB channels; "
        f"rear backing reaches renderer wall plane {expected_wall}."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACING:
        return None
    facing, grid = FACING[name]
    if props.get("MoveType") != "WallObject" or props.get("Facing") != facing:
        raise ValueError(f"Unexpected wall-facing metadata for {name}")
    if tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))) != grid:
        raise ValueError(f"Unexpected source grid position for {name}")
    expected_attachment = "attachedW" if facing == "E" else "attachedN"
    if expected_attachment not in props:
        raise ValueError(f"Unexpected wall attachment for {name}")
    if source_art is None or any(key not in source_art for key in FACING):
        raise ValueError("All four exact source artworks are required")
    actual_values, source = source_art[name]
    if tuple(actual_values) != tuple(values) or source.size != image.size:
        raise ValueError("Source art/value mismatch")
    return _build(name, props, values, source_art, images)
