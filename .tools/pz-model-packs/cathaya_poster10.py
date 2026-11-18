"""Build the two flat, thin wall-mounted Cathaya Poster10 prints."""

import statistics

from PIL import Image

from model_geometry import Mesh


OWNER = "Cathaya Valley 2.0 B42 version"
POSTERS = {
    "cathaya_furniture_02_30": "E",
    "cathaya_furniture_02_31": "S",
}
K = 78.383666
THICKNESS = 0.0025


def _fullcanvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _corners(image, facing):
    pixels = image.load()
    sign = 1 if facing == "E" else -1
    xs, qs = [], []
    for y in range(image.height):
        for x in range(image.width):
            if pixels[x, y][3] < 128:
                continue
            xs.append(x + 0.5)
            qs.append(x + 0.5 + sign * 2 * (y + 0.5))
    if not xs:
        raise ValueError("Poster source has no opaque pixels")
    xmin, xmax = min(xs) - 0.5, max(xs) + 0.5
    qmin, qmax = min(qs), max(qs)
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


def _sample_back(image):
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
        raise ValueError("Poster edge finish could not be sampled")
    color = tuple(round(statistics.median(rgb[i] for rgb in samples)) for i in range(3))
    texture = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8):
            variation = ((x * 5 + y * 3) % 5) - 2
            texture.putpixel(
                (x, y), tuple(max(0, min(255, c + variation)) for c in color) + (255,)
            )
    return color, texture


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


def _wall_point(facing, u, v, depth):
    if facing == "E":
        x = -0.5 + depth
        y = x - (u - 64) / 64
    else:
        y = -0.5 + depth
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _uv(u, v, image):
    return (
        max(0.0, min(1.0, (u - 0.5) / (image.width - 1))),
        max(0.0, min(1.0, (v - 0.5) / (image.height - 1))),
    )


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _add_face(mesh, points, material, uv, target):
    points, uv = list(points), list(uv)
    normal = _cross(points[0], points[1], points[2])
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        points.reverse()
        uv.reverse()
    mesh.face(points, material, uv)


def _build(name, props, values, source, images):
    facing = POSTERS[name]
    face_key = f"cathaya_poster10_print_{facing}"
    back_key = f"cathaya_poster10_sampled_edge_{facing}"
    full = _fullcanvas(values, source)
    corners = _corners(full, facing)
    lit, factor, clipped = _expose(full, facing)
    if face_key not in images:
        images[face_key] = lit
    if back_key not in images:
        _, images[back_key] = _sample_back(source)
    mesh = Mesh()
    front_target = (1, 0, 0) if facing == "E" else (0, 1, 0)
    back_target = tuple(-v for v in front_target)
    center = (sum(p[0] for p in corners) / 4, sum(p[1] for p in corners) / 4)
    front = [_wall_point(facing, u, v, THICKNESS) for u, v in corners]
    rear = [
        ((-0.5, point[1], point[2]) if facing == "E" else (point[0], -0.5, point[2]))
        for point in front
    ]
    face_uv = [_uv(u, v, full) for u, v in corners]
    _add_face(mesh, front, face_key, face_uv.copy(), front_target)
    _add_face(mesh, list(reversed(rear)), back_key, [(0.5, 0.5)] * 4, back_target)
    for index in range(4):
        following = (index + 1) % 4
        edge = [front[index], front[following], rear[following], rear[index]]
        midpoint = tuple((front[index][i] + front[following][i]) / 2 for i in range(3))
        middle = _wall_point(facing, center[0], center[1], THICKNESS)
        outward = tuple(midpoint[i] - middle[i] for i in range(3))
        _add_face(mesh, edge, back_key, [(0.5, 0.5)] * 4, outward)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} uses {mesh.triangles()} triangles")
    wall_axis = 0 if facing == "E" else 1
    if min(point[wall_axis] for point in rear) != -0.5:
        raise ValueError(f"{name} rear does not reach the wall plane")
    return mesh, (
        f"Flat, thin printed poster fitted to four source-alpha corners; "
        f"front clearance {THICKNESS:.4f}, rear contacts wall -0.5, "
        f"print lighting factor {factor:.3f}, clipped {clipped:.1%} of opaque channels."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in POSTERS:
        return None
    facing = POSTERS[name]
    if props.get("MoveType") != "WallObject" or props.get("Facing") != facing:
        raise ValueError(f"Unexpected poster facing for {name}")
    expected = "attachedW" if facing == "E" else "attachedN"
    if expected not in props:
        raise ValueError(f"Unexpected poster attachment for {name}")
    if source_art is None or name not in source_art:
        raise ValueError("Exact source art is required")
    actual_values, actual_image = source_art[name]
    if tuple(actual_values) != tuple(values) or actual_image.size != image.size:
        raise ValueError("Source art/value mismatch")
    return _build(name, props, values, actual_image, images)
