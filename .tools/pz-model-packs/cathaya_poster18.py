"""Build the two four-cell, printed Cathaya Poster18 wall sheets."""

import statistics

from PIL import Image

from model_geometry import Mesh


OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {
    "cathaya_furniture_02_64": "E",
    "cathaya_furniture_02_65": "E",
    "cathaya_furniture_02_66": "E",
    "cathaya_furniture_02_67": "E",
    "cathaya_furniture_02_68": "S",
    "cathaya_furniture_02_69": "S",
    "cathaya_furniture_02_70": "S",
    "cathaya_furniture_02_71": "S",
}
GRID = {
    "cathaya_furniture_02_64": (0, 3),
    "cathaya_furniture_02_65": (0, 2),
    "cathaya_furniture_02_66": (0, 1),
    "cathaya_furniture_02_67": (0, 0),
    "cathaya_furniture_02_68": (0, 0),
    "cathaya_furniture_02_69": (1, 0),
    "cathaya_furniture_02_70": (2, 0),
    "cathaya_furniture_02_71": (3, 0),
}
K = 78.383666
THICKNESS = 0.0025


def _fullcanvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _grid_offset(name):
    gx, gy = GRID[name]
    return 64 * (gx - gy), 32 * (gx + gy)


def _compose(facing, source_art):
    names = [name for name, side in NAMES.items() if side == facing]
    offsets = {name: _grid_offset(name) for name in names}
    origin = (
        min(value[0] for value in offsets.values()),
        min(value[1] for value in offsets.values()),
    )
    canvas = Image.new("RGBA", (320, 352), (0, 0, 0, 0))
    for name in sorted(names, key=lambda n: sum(GRID[n])):
        values, art = source_art[name]
        tile = _fullcanvas(values, art)
        dx, dy = offsets[name]
        canvas.alpha_composite(tile, (dx - origin[0], dy - origin[1]))
    return canvas, origin, offsets


def _corners(image, facing):
    pixels = image.load()
    sign = 1 if facing == "E" else -1
    xs, qs = [], []
    for y in range(image.height):
        for x in range(image.width):
            if pixels[x, y][3] < 128:
                continue
            cx, cy = x + 0.5, y + 0.5
            xs.append(cx)
            qs.append(cx + sign * 2 * cy)
    if not xs:
        raise ValueError("Poster source has no opaque pixels")
    xmin, xmax = min(xs) - 0.5, max(xs) + 0.5
    qmin, qmax = min(qs), max(qs)
    if facing == "E":
        corners = [
            (xmin, (qmin - xmin) / 2),
            (xmax, (qmin - xmax) / 2),
            (xmax, (qmax - xmax) / 2),
            (xmin, (qmax - xmin) / 2),
        ]
    else:
        corners = [
            (xmin, (xmin - qmax) / 2),
            (xmax, (xmax - qmax) / 2),
            (xmax, (xmax - qmin) / 2),
            (xmin, (xmin - qmin) / 2),
        ]
    return corners


def _source_bounds(name, source_art):
    values, art = source_art[name]
    full = _fullcanvas(values, art)
    bbox = full.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    if bbox is None:
        raise ValueError(f"{name} has no opaque source pixels")
    return bbox


def _ordered(facing):
    return sorted(
        (name for name, side in NAMES.items() if side == facing),
        key=lambda name: _grid_offset(name)[0],
    )


def _seams(facing, source_art):
    ordered = _ordered(facing)
    offsets = {name: _grid_offset(name) for name in ordered}
    seams = []
    for left, right in zip(ordered, ordered[1:]):
        lb = _source_bounds(left, source_art)
        rb = _source_bounds(right, source_art)
        left_edge = lb[2] + offsets[left][0]
        right_edge = rb[0] + offsets[right][0]
        seam = (left_edge + right_edge) / 2
        seams.append(seam)
    return ordered, seams


def _expose(image, facing):
    factor = 0.65 + 0.35 * (0.3 if facing == "E" else 0.4)
    result = image.copy()
    pixels = result.load()
    clipped = channels = 0
    for y in range(result.height):
        for x in range(result.width):
            r, g, b, alpha = pixels[x, y]
            if alpha < 128:
                continue
            rgb = (r, g, b)
            adjusted = tuple(min(255, round(value / factor)) for value in rgb)
            clipped += sum(value / factor > 255 for value in rgb)
            channels += 3
            pixels[x, y] = adjusted + (alpha,)
    return result, factor, clipped / max(1, channels)


def _edge_finish(image):
    samples = []
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, alpha = image.getpixel((x, y))
            if (
                alpha >= 128
                and min(x, image.width - 1 - x, y, image.height - 1 - y) <= 2
            ):
                samples.append((r, g, b))
    if not samples:
        return (72, 91, 53), Image.new("RGBA", (8, 8), (72, 91, 53, 255))
    color = tuple(round(statistics.median(rgb[i] for rgb in samples)) for i in range(3))
    texture = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8):
            delta = ((x * 5 + y * 3) % 5) - 2
            texture.putpixel(
                (x, y), tuple(max(0, min(255, c + delta)) for c in color) + (255,)
            )
    return color, texture


def _wall_point(facing, u, v, depth):
    if facing == "E":
        x = -0.5 + depth
        y = x - (u - 64) / 64
    else:
        y = -0.5 + depth
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(x, y, image):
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


def _face(mesh, points, material, uv, target):
    points, uv = list(points), list(uv)
    normal = _cross(points[0], points[1], points[2])
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        points.reverse()
        uv.reverse()
    mesh.face(points, material, uv)


def _clip(poly, boundary, keep_greater):
    if not poly:
        return []
    result = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ina = a[0] >= boundary - 1e-8 if keep_greater else a[0] <= boundary + 1e-8
        inb = b[0] >= boundary - 1e-8 if keep_greater else b[0] <= boundary + 1e-8
        if ina:
            result.append(a)
        if ina != inb:
            t = (boundary - a[0]) / (b[0] - a[0])
            result.append((boundary, a[1] + (b[1] - a[1]) * t))
    return result


def _world_point(facing, global_uv, root_offset, front):
    local_u = global_uv[0] - root_offset[0]
    local_v = global_uv[1] - root_offset[1]
    point = _wall_point(facing, local_u, local_v, THICKNESS)
    if front:
        return point
    if facing == "E":
        return (-0.5, point[1], point[2])
    return (point[0], -0.5, point[2])


def _build(name, source_art, images):
    facing = NAMES[name]
    print_key = f"cathaya_poster18_print_{facing}"
    edge_key = f"cathaya_poster18_edge_{facing}"
    source, origin, _offsets = _compose(facing, source_art)
    exposed, factor, clipped = _expose(source, facing)
    if print_key not in images:
        images[print_key] = exposed
    if edge_key not in images:
        _, images[edge_key] = _edge_finish(source)

    whole_corners = _corners(source, facing)
    ordered, seams = _seams(facing, source_art)
    index = ordered.index(name)
    lo = (
        min(p[0] for p in whole_corners) + origin[0] if index == 0 else seams[index - 1]
    )
    hi = (
        max(p[0] for p in whole_corners) + origin[0]
        if index == len(ordered) - 1
        else seams[index]
    )
    global_corners = [(x + origin[0], y + origin[1]) for x, y in whole_corners]
    poly = _clip(_clip(global_corners, lo, True), hi, False)
    if len(poly) < 3:
        raise ValueError(f"{name} received an empty source-plane slice")
    offset = _grid_offset(name)
    mesh = Mesh()
    front = [_world_point(facing, p, offset, True) for p in poly]
    rear = [_world_point(facing, p, offset, False) for p in poly]
    face_uv = [_uv(p[0] - origin[0], p[1] - origin[1], source) for p in poly]
    front_target = (1, 0, 0) if facing == "E" else (0, 1, 0)
    back_target = tuple(-x for x in front_target)
    _face(mesh, front, print_key, face_uv, front_target)
    _face(mesh, list(reversed(rear)), edge_key, [(0.5, 0.5)] * len(rear), back_target)

    center = tuple(sum(p[i] for p in front) / len(front) for i in range(3))
    for j, (a, b) in enumerate(zip(poly, poly[1:] + poly[:1])):
        on_left_cut = abs(a[0] - lo) < 1e-6 and abs(b[0] - lo) < 1e-6
        on_right_cut = abs(a[0] - hi) < 1e-6 and abs(b[0] - hi) < 1e-6
        if on_left_cut and index != 0:
            continue
        if on_right_cut and index != len(ordered) - 1:
            continue
        quad = [
            front[j],
            front[(j + 1) % len(front)],
            rear[(j + 1) % len(rear)],
            rear[j],
        ]
        mid = tuple((quad[0][i] + quad[1][i]) / 2 for i in range(3))
        target = tuple(mid[i] - center[i] for i in range(3))
        _face(mesh, quad, edge_key, [(0.5, 0.5)] * 4, target)

    wall_axis = 0 if facing == "E" else 1
    if min(point[wall_axis] for point in rear) != -0.5:
        raise ValueError(f"{name} backing does not touch the local wall plane")
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} uses {mesh.triangles()} triangles")
    return mesh, (
        f"Section of a four-cell flat printed coupon, fitted from its whole-facing "
        f"alpha contour. Shared-sheet U slice [{lo:.3f}, {hi:.3f}], front clearance "
        f"{THICKNESS:.4f}, rear on wall -0.5. Front light factor {factor:.3f}; "
        f"inverse exposure clipping {clipped:.1%} of sampled opaque channels. "
        "Internal section seams are uncapped; the complete facing shell closes across them."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("Exact source art for all eight facing sections is required")
    facing = NAMES[name]
    gx, gy = GRID[name]
    if props.get("MoveType") != "WallObject" or props.get("Facing") != facing:
        raise ValueError(f"Unexpected object type or facing for {name}")
    if tuple(map(int, props.get("SpriteGridPos", "").split(","))) != (gx, gy):
        raise ValueError(f"Unexpected grid location for {name}")
    expected = "attachedW" if facing == "E" else "attachedN"
    if expected not in props:
        raise ValueError(f"Unexpected wall attachment for {name}")
    actual_values, actual_image = source_art[name]
    if tuple(actual_values) != tuple(values) or actual_image.size != image.size:
        raise ValueError("Source art/value mismatch")
    mesh, description = _build(name, source_art, images)
    return mesh, description
