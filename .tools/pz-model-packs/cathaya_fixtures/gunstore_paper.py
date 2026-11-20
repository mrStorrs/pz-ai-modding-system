"""Finite wall-mounted printed sheets reconstructed from two Gunstore facings."""

import math
import random

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
SPRITES = ("cathaya_furniture_01_74", "cathaya_furniture_01_75")
PREFIX = "cathaya_gunstore_paper_"
CAMERA_V = 78.383666
WALL = -0.5
# Source-canvas edge corners, ordered top-left, top-right, bottom-right, bottom-left.
PANEL = {
    "cathaya_furniture_01_74": ((7, 111), (49, 93), (49, 157), (7, 175)),
    "cathaya_furniture_01_75": ((79, 93), (119, 111), (119, 175), (79, 157)),
}
EXPECTED = {
    "cathaya_furniture_01_74": {
        "CustomName": "paper",
        "Facing": "E",
        "GroupName": "Gunstore",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "10",
        "WallOverlay": "",
        "attachedN": "",
    },
    "cathaya_furniture_01_75": {
        "CustomName": "paper",
        "Facing": "S",
        "GroupName": "Gunstore",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "10",
        "WallOverlay": "",
        "attachedN": "",
    },
}


def _source_canvas(values, crop):
    canvas = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _sample_piecewise(canvas, corners, width, height):
    tl, tr, br, bl = corners
    result = Image.new("RGBA", (width, height))
    px = result.load()
    source = canvas.load()
    for y in range(height):
        v = (y + 0.5) / height
        for x in range(width):
            u = (x + 0.5) / width
            if u >= v:
                sx = tl[0] + u * (tr[0] - tl[0]) + v * (br[0] - tr[0])
                sy = tl[1] + u * (tr[1] - tl[1]) + v * (br[1] - tr[1])
            else:
                sx = tl[0] + u * (br[0] - bl[0]) + v * (bl[0] - tl[0])
                sy = tl[1] + u * (br[1] - bl[1]) + v * (bl[1] - tl[1])
            ix = max(0, min(canvas.width - 1, int(math.floor(sx))))
            iy = max(0, min(canvas.height - 1, int(math.floor(sy))))
            px[x, y] = source[ix, iy]
    return result


def _paper_back(images, art):
    key = PREFIX + "paper_back"
    if key in images:
        return key
    whites = [p[:3] for p in art.getdata() if p[3] >= 220 and min(p[:3]) >= 210]
    if whites:
        base = tuple(sorted(c[i] for c in whites)[len(whites) // 2] for i in range(3))
    else:
        base = (239, 239, 233)
    tile = Image.new("RGBA", (16, 16))
    rng = random.Random("cathaya-gunstore-paper-back")
    for y in range(16):
        for x in range(16):
            d = rng.randrange(-1, 2)
            tile.putpixel((x, y), tuple(max(0, min(255, q + d)) for q in base) + (255,))
    images[key] = tile
    return key


def _world_corner(screen, facing, thickness):
    u, v = screen
    if facing == "E":
        x = WALL + thickness
        y = x + 1.0 - u / 64.0
    else:
        y = WALL + thickness
        x = y + (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / CAMERA_V
    return (x, y, z)


def _face(mesh, points, material, uv, center):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(q * q for q in normal))
    if length <= 1e-12:
        raise ValueError("Degenerate paper surface")
    normal = tuple(q / length for q in normal)
    midpoint = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    if sum(normal[i] * (midpoint[i] - center[i]) for i in range(3)) < 0:
        points, uv = list(reversed(points)), list(reversed(uv))
        normal = tuple(-q for q in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _make_sheet(mesh, points, facing, printed, backing, thickness):
    center = tuple(sum(p[i] for p in points) / 4 for i in range(3))
    back = []
    if facing == "E":
        back = [(WALL, p[1], p[2]) for p in points]
    else:
        back = [(p[0], WALL, p[2]) for p in points]
    rect_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    _face(mesh, points, printed, rect_uv, center)
    _face(mesh, back, backing, rect_uv, center)
    for i in range(4):
        j = (i + 1) % 4
        edge = [points[i], back[i], back[j], points[j]]
        edge_uv = rect_uv
        _face(mesh, edge, backing, edge_uv, center)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    if props != EXPECTED[name]:
        raise ValueError(f"Audited metadata changed for {name}: {props}")
    facing = props["Facing"]
    corners = PANEL[name]
    width = round(abs(corners[1][0] - corners[0][0]))
    height = round(
        max(abs(corners[3][1] - corners[0][1]), abs(corners[2][1] - corners[1][1]))
    )
    canvas = _source_canvas(values, image)
    print_key = PREFIX + name.rsplit("_", 1)[1] + "_print"
    if print_key not in images:
        images[print_key] = _sample_piecewise(canvas, corners, width, height)
    backing = _paper_back(images, canvas)
    printed = print_key
    thickness = 0.001
    front = [_world_corner(corner, facing, thickness) for corner in corners]
    mesh = Mesh()
    _make_sheet(mesh, front, facing, printed, backing, thickness)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return mesh, (
        f"finite {width}x{height}-pixel rectified print on a {thickness:.3f} m paper sheet; "
        f"{facing}-facing wall-plane contact; {mesh.triangles()} triangles"
    )
