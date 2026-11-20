"""Source-projected finite lightbox sign with two integrated floor supports."""

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAME = "pineville_signs_03_9"
SOURCE_HASH = "a927a88a2896d6653da35d4ff620d42c3b78f8bb013433ee240295df51d4902e"
PREFIX = "constown_o_sign_"
K = 78.383666
CANVAS = (128, 256)

X_MIN, X_MAX = -0.50, 0.47125
Y_FRONT, Y_BACK = 0.03, -0.31
Z_BOTTOM, Z_TOP = 0.138, 1.10
POST_Y = -0.11
POST_HALF_X, POST_HALF_Y = 0.025, 0.0125
POST_CENTERS_X = (-0.32, 0.32)


def _unit_normal(points):
    for start in range(1, len(points) - 1):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[start + 1][i] - points[0][i] for i in range(3))
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(value * value for value in n))
        if length > 1e-10:
            return tuple(value / length for value in n)
    raise ValueError("Degenerate O sign face")


def _face(mesh, points, material, uv, outward):
    points, uv = list(points), list(uv)
    for start in range(len(points)):
        candidate = points[start:] + points[:start]
        try:
            normal = _unit_normal(candidate)
        except ValueError:
            continue
        points, uv = candidate, uv[start:] + uv[:start]
        break
    normal = _unit_normal(points)
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points.reverse()
        uv.reverse()
        normal = tuple(-value for value in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _screen_uv(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _projected_uv(points):
    result = []
    for point in points:
        u, v = _screen_uv(point)
        result.append(((u - 0.5) / 127, (v - 0.5) / 255))
    return result


def _flat_uv(points):
    return [(0.5, 0.5)] * len(points)


def _rect(x0, x1, y0, y1, z):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def _median(colors):
    if not colors:
        raise ValueError("No O sign source finish samples")
    return tuple(
        sorted(color[channel] for color in colors)[len(colors) // 2]
        for channel in range(3)
    )


def _materials(images, values, image):
    source_key = PREFIX + "source_projected_finish"
    back_key = PREFIX + "hidden_metal"
    support_key = PREFIX + "support_metal"
    if source_key in images and back_key in images and support_key in images:
        return source_key, back_key, support_key
    if image.size != (values[2], values[3]) or tuple(values[-2:]) != CANVAS:
        raise ValueError("O sign source packing/canvas changed")

    rgba = image.convert("RGBA")
    expected_hash = hashlib.sha256(
        json.dumps(values[2:]).encode() + rgba.convert("RGBa").tobytes()
    ).hexdigest()
    if SOURCE_HASH and expected_hash != SOURCE_HASH:
        raise ValueError("O sign original artwork hash changed")

    side_pixels = [
        rgba.getpixel((x - values[4], y - values[5]))[:3]
        for y in range(145, 210)
        for x in range(96, 114)
        if values[4] <= x < values[4] + rgba.width
        and values[5] <= y < values[5] + rgba.height
        and rgba.getpixel((x - values[4], y - values[5]))[3] >= 200
        and max(rgba.getpixel((x - values[4], y - values[5]))[:3]) < 150
    ]
    support_pixels = [
        rgba.getpixel((x - values[4], y - values[5]))[:3]
        for x0, x1, y0, y1 in ((47, 54, 209, 216), (89, 97, 228, 237))
        for y in range(y0, y1)
        for x in range(x0, x1)
        if values[4] <= x < values[4] + rgba.width
        and values[5] <= y < values[5] + rgba.height
        and rgba.getpixel((x - values[4], y - values[5]))[3] >= 200
        and rgba.getpixel((x - values[4], y - values[5]))[2]
        > rgba.getpixel((x - values[4], y - values[5]))[0]
    ]
    hidden_color = _median(side_pixels)
    support_color = _median(support_pixels)

    source_canvas = Image.new("RGBA", CANVAS, hidden_color + (255,))
    source_canvas.alpha_composite(rgba, (values[4], values[5]))
    source_canvas.putalpha(255)
    images[source_key] = source_canvas
    images[back_key] = Image.new("RGBA", (8, 8), hidden_color + (255,))
    images[support_key] = Image.new("RGBA", (8, 8), support_color + (255,))
    return source_key, back_key, support_key


def _box_shell(mesh, source_key, hidden_key, support_key):
    x_cuts = [X_MIN]
    for center in POST_CENTERS_X:
        x_cuts.extend((center - POST_HALF_X, center + POST_HALF_X))
    x_cuts.append(X_MAX)
    x_cuts = sorted(x_cuts)
    y_cuts = [Y_BACK, POST_Y - POST_HALF_Y, POST_Y + POST_HALF_Y, Y_FRONT]

    for x0, x1 in zip(x_cuts, x_cuts[1:]):
        front = [
            (x0, Y_FRONT, Z_BOTTOM),
            (x1, Y_FRONT, Z_BOTTOM),
            (x1, Y_FRONT, Z_TOP),
            (x0, Y_FRONT, Z_TOP),
        ]
        back = [
            (x0, Y_BACK, Z_BOTTOM),
            (x1, Y_BACK, Z_BOTTOM),
            (x1, Y_BACK, Z_TOP),
            (x0, Y_BACK, Z_TOP),
        ]
        _face(mesh, front, source_key, _projected_uv(front), (0, 1, 0))
        _face(mesh, back, hidden_key, _flat_uv(back), (0, -1, 0))

    for y0, y1 in zip(y_cuts, y_cuts[1:]):
        left = [
            (X_MIN, y0, Z_BOTTOM),
            (X_MIN, y1, Z_BOTTOM),
            (X_MIN, y1, Z_TOP),
            (X_MIN, y0, Z_TOP),
        ]
        right = [
            (X_MAX, y0, Z_BOTTOM),
            (X_MAX, y1, Z_BOTTOM),
            (X_MAX, y1, Z_TOP),
            (X_MAX, y0, Z_TOP),
        ]
        _face(mesh, left, hidden_key, _flat_uv(left), (-1, 0, 0))
        _face(mesh, right, source_key, _projected_uv(right), (1, 0, 0))

    for x0, x1 in zip(x_cuts, x_cuts[1:]):
        for y0, y1 in zip(y_cuts, y_cuts[1:]):
            top = [
                (x0, y0, Z_TOP),
                (x1, y0, Z_TOP),
                (x1, y1, Z_TOP),
                (x0, y1, Z_TOP),
            ]
            _face(mesh, top, source_key, _projected_uv(top), (0, 0, 1))

    for x0, x1 in zip(x_cuts, x_cuts[1:]):
        for iy, (y0, y1) in enumerate(zip(y_cuts, y_cuts[1:])):
            if iy == 1 and any(
                abs((x0 + x1) / 2 - center) < POST_HALF_X for center in POST_CENTERS_X
            ):
                continue
            points = _rect(x0, x1, y0, y1, Z_BOTTOM)
            _face(mesh, points, hidden_key, _flat_uv(points), (0, 0, -1))

    for center in POST_CENTERS_X:
        x0, x1 = center - POST_HALF_X, center + POST_HALF_X
        y0, y1 = POST_Y - POST_HALF_Y, POST_Y + POST_HALF_Y
        corners = [
            (x0, y0, 0),
            (x1, y0, 0),
            (x1, y1, 0),
            (x0, y1, 0),
        ]
        _face(mesh, corners, support_key, _flat_uv(corners), (0, 0, -1))
        sides = (
            (
                [(x0, y0, 0), (x0, y1, 0), (x0, y1, Z_BOTTOM), (x0, y0, Z_BOTTOM)],
                (-1, 0, 0),
            ),
            (
                [(x1, y0, 0), (x1, y0, Z_BOTTOM), (x1, y1, Z_BOTTOM), (x1, y1, 0)],
                (1, 0, 0),
            ),
            (
                [(x0, y0, 0), (x0, y0, Z_BOTTOM), (x1, y0, Z_BOTTOM), (x1, y0, 0)],
                (0, -1, 0),
            ),
            (
                [(x0, y1, 0), (x1, y1, 0), (x1, y1, Z_BOTTOM), (x0, y1, Z_BOTTOM)],
                (0, 1, 0),
            ),
        )
        for points, normal in sides:
            _face(mesh, points, support_key, _flat_uv(points), normal)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    expected = {
        "CustomName": "Sign",
        "Facing": "S",
        "GroupName": "O",
        "IsLow": "",
        "IsMoveAble": "",
        "LightRadius": "2",
        "Material": "Electric",
        "Material2": "Glass",
        "Material3": "MetalScrap",
        "SpriteGridPos": "0,0",
    }
    if any(props.get(key) != value for key, value in expected.items()):
        raise ValueError("O sign moveable properties changed")
    if props.get("MoveType") is not None:
        raise ValueError("O sign should retain its default Object placement type")
    if tuple(values[-2:]) != CANVAS or tuple(values[2:4]) != image.size:
        raise ValueError("O sign canvas scale changed")
    source_key, hidden_key, support_key = _materials(images, values, image)
    mesh = Mesh()
    _box_shell(mesh, source_key, hidden_key, support_key)
    return mesh, (
        "Finite source-projected S-facing O lightbox, closed metal housing with a "
        "printed opaque glass face and two joined floor-bearing feet"
    )
