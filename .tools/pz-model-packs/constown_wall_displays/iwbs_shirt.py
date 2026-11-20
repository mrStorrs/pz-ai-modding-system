"""Build the two original wall-facing IWBS shirt displays."""

import hashlib
import math

from PIL import Image
from model_geometry import Mesh


NAMES = {"pineville_artworks_22", "pineville_artworks_23"}
PREFIX = "iwbs_shirt_"
WIDTH = 0.78
HEIGHT = 1.12
FRAME_INSET = 0.055
FRAME_DEPTH = -0.436
MAT_DEPTH = -0.444
PANEL_BASE_DEPTH = -0.444
PANEL_EDGE_DEPTH = -0.439


def _material(images, key, image):
    if key not in images:
        images[key] = image.convert("RGBA")
    elif images[key].tobytes() != image.convert("RGBA").tobytes():
        raise ValueError("source-specific texture cache key collision: " + key)
    return key


def _sample(image, predicate, fallback):
    pixels = [
        p[:3]
        for p in image.convert("RGBA").getdata()
        if p[3] >= 220 and predicate(p[:3])
    ]
    if not pixels:
        pixels = [fallback]
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))


def _solid_material(images, key, rgb):
    image = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return _material(images, key, image)


def _bilinear(image, x, y):
    pixels = image.load()
    x -= 0.5
    y -= 0.5
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    samples = [
        pixels[max(0, min(image.width - 1, xx)), max(0, min(image.height - 1, yy))]
        for xx, yy in ((x0, y0), (x0 + 1, y0), (x0, y0 + 1), (x0 + 1, y0 + 1))
    ]
    return tuple(
        round(
            samples[0][c] * (1 - fx) * (1 - fy)
            + samples[1][c] * fx * (1 - fy)
            + samples[2][c] * (1 - fx) * fy
            + samples[3][c] * fx * fy
        )
        for c in range(4)
    )


def _rectify_art(image, values, facing, cx, z0):
    width = max(1, round(WIDTH * 64))
    height = max(1, round(HEIGHT * 78.383666))
    crop_x, crop_y = values[4:6]
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    px = out.load()
    for j in range(height):
        z = z0 + HEIGHT * (1 - (j + 0.5) / height)
        for i in range(width):
            x = cx - WIDTH / 2 + WIDTH * (i + 0.5) / width
            if facing == "S":
                wx, wy = x, -0.44
            else:
                wx, wy = -0.44, -x
            screen_x = 64 + 64 * (wx - wy)
            screen_y = 224 + 32 * (wx + wy) - 78.383666 * z
            px[i, j] = _bilinear(image, screen_x - crop_x, screen_y - crop_y)
    return out


def _loop(x0, x1, z0, z1, y):
    return [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]


def _uv(point, x0, z0):
    return ((point[0] - x0) / WIDTH, 1 - (point[2] - z0) / HEIGHT)


def _ring(mesh, outer, inner, material, x0, z0):
    for i in range(4):
        j = (i + 1) % 4
        points = [outer[i], outer[j], inner[j], inner[i]]
        mesh.face(points, material, [_uv(point, x0, z0) for point in points])


def _step_wall(mesh, high, low, material, reverse=False):
    for i in range(4):
        j = (i + 1) % 4
        points = (
            [high[i], high[j], low[j], low[i]]
            if reverse
            else [high[i], low[i], low[j], high[j]]
        )
        mesh.face(points, material)


def _panel_grid(mesh, x0, z0, u0, u1, v0, v1, material):
    panel = _loop(
        x0 + WIDTH * u0,
        x0 + WIDTH * u1,
        z0 + HEIGHT * (1 - v1),
        z0 + HEIGHT * (1 - v0),
        PANEL_EDGE_DEPTH,
    )
    center = (
        (panel[0][0] + panel[1][0]) / 2,
        PANEL_EDGE_DEPTH + 0.004,
        (panel[0][2] + panel[2][2]) / 2,
    )
    center_uv = ((u0 + u1) / 2, 1 - (v0 + v1) / 2)
    for i in range(4):
        j = (i + 1) % 4
        points = [panel[i], panel[j], center]
        mesh.face(
            points, material, [_uv(point, x0, z0) for point in points[:2]] + [center_uv]
        )
    return panel


def _mesh(
    cx, z0, frame_texture, mat_texture, cloth_texture, edge_texture, rear_texture
):
    x0, x1 = cx - WIDTH / 2, cx + WIDTH / 2
    z1 = z0 + HEIGHT
    back = _loop(x0, x1, z0, z1, -0.5)
    outer = _loop(x0, x1, z0, z1, -0.44)
    inner_front = _loop(
        x0 + FRAME_INSET,
        x1 - FRAME_INSET,
        z0 + FRAME_INSET,
        z1 - FRAME_INSET,
        FRAME_DEPTH,
    )
    inner_mat = _loop(
        x0 + FRAME_INSET,
        x1 - FRAME_INSET,
        z0 + FRAME_INSET,
        z1 - FRAME_INSET,
        MAT_DEPTH,
    )
    panel_u0, panel_u1 = 0.08, 0.92
    panel_v0, panel_v1 = 0.19, 0.81
    panel_x0 = x0 + WIDTH * panel_u0
    panel_x1 = x0 + WIDTH * panel_u1
    panel_z0 = z0 + HEIGHT * (1 - panel_v1)
    panel_z1 = z0 + HEIGHT * (1 - panel_v0)
    panel_base = _loop(panel_x0, panel_x1, panel_z0, panel_z1, PANEL_BASE_DEPTH)
    m = Mesh()
    # One connected shell: rear plate, outer side walls, stepped frame, mat,
    # and the softly bowed central shirt panel share exact boundary edges.
    m.face(back[::-1], rear_texture)
    for i in range(4):
        j = (i + 1) % 4
        m.face([outer[i], back[i], back[j], outer[j]], edge_texture)
    # Beveled outer lip and the true front bezel surround.
    bevel = _loop(x0 + 0.006, x1 - 0.006, z0 + 0.006, z1 - 0.006, FRAME_DEPTH)
    _ring(m, outer, bevel, frame_texture, x0, z0)
    _ring(m, bevel, inner_front, frame_texture, x0, z0)
    # Recessed reveal around the mat creates the visible frame cavity edge.
    _step_wall(m, inner_front, inner_mat, edge_texture, reverse=True)
    # The tan backing remains source-textured around the supported cloth inset.
    _ring(m, inner_mat, panel_base, mat_texture, x0, z0)
    panel_front = _panel_grid(
        m, x0, z0, panel_u0, panel_u1, panel_v0, panel_v1, cloth_texture
    )
    _step_wall(m, panel_front, panel_base, edge_texture)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Both original IWBS shirt facings must be supplied")
    if props.get("CustomName") != "shirt" or props.get("MoveType") != "WallObject":
        raise ValueError("unexpected source properties for " + name)
    facing = props.get("Facing")
    if facing not in ("E", "S"):
        raise ValueError("unobserved wall facing: " + str(facing))

    original_values, original = source_art[name]
    if list(values) != list(original_values) or image.tobytes() != original.tobytes():
        raise ValueError("art input differs from the exact source-facing crop")
    if facing == "S":
        transverse_center, z0 = 0.006, 0.915
        canonical_cx = transverse_center
    else:
        transverse_center, z0 = 0.064, 0.896
        canonical_cx = transverse_center
    rectified = _rectify_art(original, original_values, facing, canonical_cx, z0)
    frame = _material(images, f"{PREFIX}{name}_frame", rectified)
    mat = _material(images, f"{PREFIX}{name}_mat", rectified)
    cloth = _material(images, f"{PREFIX}{name}_cloth", rectified)
    dark_rgb = _sample(original, lambda c: max(c) < 82, (42, 42, 42))
    # The source shows a dark outer edge on both wall views; the hidden rear
    # is inferred from that observed frame finish.
    edge = _solid_material(images, f"{PREFIX}{name}_edge", dark_rgb)
    rear = _solid_material(images, f"{PREFIX}{name}_rear", dark_rgb)

    # Fit the alpha hull in the fixed source camera, including the projected
    # width slope, instead of converting the cropped bitmap height directly.
    mesh = _mesh(transverse_center, z0, frame, mat, cloth, edge, rear)
    if facing == "E":
        mesh = mesh.transformed(270)
    if mesh.triangles() > 5000:
        raise ValueError("sprite triangle budget exceeded")
    mesh.source_fingerprint = hashlib.sha256(
        repr(tuple(original_values)).encode() + original.convert("RGBA").tobytes()
    ).hexdigest()
    mesh.wall_contact_axis = "x" if facing == "E" else "y"
    mesh.wall_contact_coordinate = -0.5
    mesh.facing = facing
    return (
        mesh,
        "Finite wall-mounted shirt/emblem display with a closed dark-edged backing and exact source-facing front graphic",
    )
