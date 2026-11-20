"""Finite two-panel Liquor Market wall sign from Constown's original grid art."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = ("pineville_signs_03_56", "pineville_signs_03_57")
GRID = {"pineville_signs_03_56": (0, 1), "pineville_signs_03_57": (0, 0)}
PREFIX = "constown_liquor_market_sign_"
FRONT_X = -0.47
BACK_X = -0.50
K = 78.383666
SEAM_CLEARANCE = 0.00025


def _restore(values, image):
    if tuple(image.size) == (128, 256):
        return image.convert("RGBA")
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _uv(point):
    u, v = _project(point)
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _sample(pixels):
    channels = [[] for _ in range(3)]
    for r, g, b, alpha in pixels:
        if alpha >= 128:
            for values, value in zip(channels, (r, g, b)):
                values.append(value)
    if not channels[0]:
        raise ValueError("empty source finish sample")
    return tuple(round(statistics.median(values)) for values in channels)


def _make_materials(name, values, image, images, source_art):
    suffix = name.rsplit("_", 1)[1]
    art_key = PREFIX + suffix + "_print"
    full = _restore(values, image)
    backing_key = PREFIX + "backing"
    frame_key = PREFIX + "frame"
    if backing_key not in images or frame_key not in images:
        source_images = [
            _restore(source_values, source_image)
            for source_values, source_image in source_art.values()
        ]
        opaque_pixels = [
            pixel
            for source_image in source_images
            for pixel in source_image.getdata()
            if pixel[3] >= 128
        ]
        outline_pixels = []
        for source_image in source_images:
            alpha = source_image.getchannel("A")
            for y in range(1, source_image.height - 1):
                for x in range(1, source_image.width - 1):
                    if alpha.getpixel((x, y)) < 128:
                        continue
                    if any(
                        alpha.getpixel((nx, ny)) < 128
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    ):
                        outline_pixels.append(source_image.getpixel((x, y)))
        paper = _sample(
            pixel
            for pixel in opaque_pixels
            if min(pixel[:3]) > 120 and max(pixel[:3]) - min(pixel[:3]) < 90
        )
        edge = _sample(
            pixel
            for pixel in outline_pixels
            if max(pixel[:3]) - min(pixel[:3]) < 55 and 25 < max(pixel[:3]) < 150
        )
        for key, color in (
            (backing_key, tuple(round(c * 0.70) for c in paper)),
            (frame_key, edge),
        ):
            images.setdefault(key, Image.new("RGBA", (8, 8), color + (255,)))

    paper = _sample(
        pixel
        for pixel in full.getdata()
        if pixel[3] >= 128
        and min(pixel[:3]) > 120
        and max(pixel[:3]) - min(pixel[:3]) < 90
    )
    matte = Image.new("RGBA", full.size, paper + (255,))
    matte.alpha_composite(full)
    matte.putalpha(255)
    previous = images.setdefault(art_key, matte)
    if previous.tobytes() != matte.tobytes():
        raise ValueError("source print cache collision: " + name)

    return art_key, backing_key, frame_key, full


def _face(mesh, points, material, expected, uv=None):
    points = list(points)
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(value * value for value in normal))
    if length < 1e-10:
        raise ValueError("degenerate liquor-market sign face")
    normal = tuple(value / length for value in normal)
    if sum(normal[i] * expected[i] for i in range(3)) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
        normal = tuple(-value for value in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _panel(
    mesh, x0, x1, y0, y1, z0, z_y0, z_y1, side_material, front_material, back_material
):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z_y0), (x1, y0, z_y0), (x1, y1, z_y1), (x0, y1, z_y1)
    _face(mesh, [a, d, c, b], side_material, (0, 0, -1))
    _face(mesh, [e, f, g, h], side_material, (0, 0, 1))
    _face(mesh, [a, b, f, e], side_material, (0, -1, 0))
    _face(mesh, [d, h, g, c], side_material, (0, 1, 0))
    _face(mesh, [a, e, h, d], back_material, (-1, 0, 0))
    _face(mesh, [b, c, g, f], front_material, (1, 0, 0), [_uv(p) for p in (b, c, g, f)])


def _source_bounds(values, full):
    mask = full.getchannel("A")
    bbox = mask.getbbox()
    if bbox is None:
        raise ValueError("liquor-market sign section has no source pixels")
    u0, v0, u1, v1 = bbox
    u1 -= 1
    v1 -= 1
    y0 = 1 + FRONT_X - (u1 + 1) / 64
    y1 = 1 + FRONT_X - u0 / 64

    v_top_left = next(y for y in range(256) if mask.getpixel((u0, y)) >= 128)
    v_top_right = next(y for y in range(256) if mask.getpixel((u1, y)) >= 128)
    z_top_y1 = (224 + 32 * (FRONT_X + y1) - v_top_left) / K
    z_top_y0 = (224 + 32 * (FRONT_X + y0) - v_top_right) / K
    return y0, y1, 0.0, z_top_y0, z_top_y1, bbox


def _section(name, images, art, values, image):
    art_key, backing_key, frame_key, full = _make_materials(
        name, values, image, images, art
    )
    y0, y1, z0, z_top_y0, z_top_y1, bbox = _source_bounds(values, full)
    gx, gy = GRID[name]
    if gy == 0:
        y1 -= SEAM_CLEARANCE
    elif gy == 1:
        y0 += SEAM_CLEARANCE
    z_top_y0 = min(1.12, z_top_y0)
    z_top_y1 = min(1.12, z_top_y1)
    mesh = Mesh()

    # The original pixels contain the complete metal border; one plate keeps its rim
    # flush with that artwork while presenting a real wall-contacting reverse.
    _panel(
        mesh,
        BACK_X,
        FRONT_X,
        y0,
        y1,
        z0,
        z_top_y0,
        z_top_y1,
        frame_key,
        art_key,
        backing_key,
    )

    if mesh.triangles() > 5000:
        raise ValueError("liquor-market sign section exceeds 5,000 triangles: " + name)
    return (
        mesh,
        art_key,
        {
            "source_bbox": list(bbox),
            "wall_plane_x": BACK_X,
            "front_plane_x": FRONT_X,
            "local_y_bounds": [y0, y1],
            "z_bounds": [z0, z_top_y0, z_top_y1],
            "grid": [gx, gy],
        },
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("both liquor-market sign grid sections are required")
    expected_grid = GRID[name]
    actual_grid = tuple(map(int, props.get("SpriteGridPos", "-9,-9").split(",")))
    if (
        props.get("Facing") != "E"
        or props.get("MoveType") != "WallObject"
        or actual_grid != expected_grid
    ):
        raise ValueError("unexpected liquor-market sign placement: " + name)
    if props.get("CustomName") != "Sign" or props.get("GroupName") != "Liquor market":
        raise ValueError("unexpected liquor-market sign identity: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected liquor-market sign source canvas: " + name)

    mesh, _art_key, measures = _section(name, images, source_art, values, image)
    return mesh, (
        "Exclusive closed wall-mounted liquor-market sign section with original printed face, "
        "finite sloped metal frame/body, opaque reverse, subpixel panel seam and X=-0.5 wall contact; "
        f"grid={expected_grid}, bounds={measures['local_y_bounds']}"
    )
