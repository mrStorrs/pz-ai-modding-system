"""Closed, wall-supported scorpion poster for Cathaya's two wall facings."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_02_22", "cathaya_furniture_02_23"}
PREFIX = "cathaya_poster6_"
K = 78.383666


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    if length < 1e-10:
        raise ValueError("Poster panel has a degenerate face")
    return tuple(q / length for q in n)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _face(mesh, points, material, uv, outward):
    normal = _normal(points)
    if _dot(normal, outward) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
        normal = tuple(-q for q in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _paper_color(image):
    colors = []
    for r, g, b, a in image.convert("RGBA").getdata():
        if a >= 128 and r > g * 1.35 and r > b * 1.25:
            colors.append((r, g, b))
    if not colors:
        raise ValueError("Poster source has no measurable red paper pixels")
    return tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))


def _solid(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _print_finish(image, facing):
    light = 0.65 + 0.35 * ({"E": 0.3, "S": 0.4}[facing])
    gain = 1 / light
    src = image.convert("RGBA")
    original = list(src.getdata())
    clipped = 0
    adjusted = []
    for r, g, b, a in original:
        values = [round(channel * gain) for channel in (r, g, b)]
        clipped += sum(value > 255 for value in values)
        adjusted.append(tuple(min(255, value) for value in values) + (a,))
    result = Image.new("RGBA", src.size)
    result.putdata(adjusted)
    return result, gain, clipped, sum(a >= 128 for _, _, _, a in original)


def _panel(values, facing):
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    u0, u1 = ox, ox + width
    v0, v1 = oy, oy + height
    backing = -0.5
    front = -0.499

    def point(u, v, depth):
        if facing == "S":
            y = depth
            x = (u - 64 * (1 - y)) / 64
        else:
            x = depth
            y = (64 * (1 + x) - u) / 64
        z = (224 + 32 * (x + y) - v) / K
        return x, y, z

    outline = (
        [(35, 0), (35, 72), (0, 88), (0, 17)]
        if facing == "E"
        else [(0, 0), (35, 17), (35, 88), (0, 72)]
    )
    corners = [point(ox + x, oy + y, front) for x, y in outline]
    back = [
        (backing, y, z) if facing == "E" else (x, backing, z) for x, y, z in corners
    ]
    uv = [(x / width, y / height) for x, y in outline]
    if canvas_w != 128 or canvas_h != 256:
        raise ValueError("Poster source canvas scale changed")
    return corners, back, uv


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_22") else "S"
    attached = "attachedW" if facing == "E" else "attachedN"
    expected = {
        "CustomName": "Poster6",
        "Facing": facing,
        "ForceSingleItem": "",
        "GroupName": "Cathaya",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        attached: "",
    }
    if {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    } != expected:
        raise ValueError(f"Unexpected metadata for {name}: {props}")
    if image.size != (values[2], values[3]) or image.size != (35, 88):
        raise ValueError("Poster source packing changed")
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("Poster original canvas scale changed")

    image_key = PREFIX + name + "_print"
    back_key = PREFIX + name + "_paper_back"
    edge_key = PREFIX + name + "_paper_edge"
    finished, gain, clipped, opaque = _print_finish(image, facing)
    images.setdefault(image_key, finished)
    red = _paper_color(image)
    back_color = tuple(round(channel * 0.72) for channel in red)
    edge_color = tuple(round(channel * 0.56) for channel in red)
    _solid(images, back_key, back_color)
    _solid(images, edge_key, edge_color)

    front, back, print_uv = _panel(values, facing)
    center = tuple(
        sum(p[i] for p in front + back) / (len(front + back)) for i in range(3)
    )
    mesh = Mesh()
    axis = (1, 0, 0) if facing == "E" else (0, 1, 0)
    _face(mesh, front, image_key, print_uv, axis)

    back_points = list(reversed(back))
    back_uv = [(0.5, 0.5)] * len(back_points)
    _face(mesh, back_points, back_key, back_uv, tuple(-q for q in axis))

    for i in range(len(front)):
        j = (i + 1) % len(front)
        points = [front[i], front[j], back[j], back[i]]
        midpoint = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        outward = tuple(midpoint[k] - center[k] for k in range(3))
        _face(mesh, points, edge_key, [(0, 0), (1, 0), (1, 1), (0, 1)], outward)

    if mesh.triangles() != 12:
        raise ValueError("Poster shell triangle count changed")
    return mesh, (
        f"Flat red scorpion poster sheet, {facing} facing, front at -0.499 and backing at -0.500; "
        f"12 triangles, print gain {gain:.4f}, clipped source channels {clipped}/{opaque * 3}"
    )
