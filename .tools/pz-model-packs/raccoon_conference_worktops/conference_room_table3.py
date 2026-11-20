"""Source-fitted two-cell Conference Room Table3 assembly."""

import math
import random
from collections import deque

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

NAMES = {f"shisan_rpd6_{index}" for index in range(72, 76)}
PREFIX = "conference_room_table3_"
GRID = {
    "shisan_rpd6_72": (0, 0),
    "shisan_rpd6_73": (1, 0),
    "shisan_rpd6_74": (0, 1),
    "shisan_rpd6_75": (0, 0),
}
FACING = {
    "shisan_rpd6_72": "S",
    "shisan_rpd6_73": "S",
    "shisan_rpd6_74": "E",
    "shisan_rpd6_75": "E",
}
CELLS = {"S": ((0, 0), (1, 0)), "E": ((0, 0), (0, 1))}
SOURCE_BASE_X = {"S": 0, "E": 64}


def _solid(images, name, color):
    key = PREFIX + name
    if key not in images:
        rng = random.Random(key)
        texture = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                delta = rng.randrange(-2, 3)
                texture.putpixel(
                    (x, y),
                    tuple(max(0, min(255, channel + delta)) for channel in color)
                    + (255,),
                )
        images[key] = texture
    return key


def _source_assembly(source_art, facing):
    canvas = Image.new("RGBA", (256, 320))
    names = [name for name in NAMES if FACING[name] == facing and source_art[name][0]]
    names.sort(key=lambda name: (sum(GRID[name]), GRID[name], name))
    for name in names:
        values, image = source_art[name]
        gx, gy = GRID[name]
        canvas.alpha_composite(
            image,
            (
                SOURCE_BASE_X[facing] + values[4] + (gx - gy) * 64,
                values[5] + (gx + gy) * 32,
            ),
        )
    return canvas


def _world_point(facing, x, y, z):
    if facing == "E":
        return y, 1 - x, z
    return x, y, z


def _source_project(facing, x, y, z):
    wx, wy, wz = _world_point(facing, x, y, z)
    return (
        SOURCE_BASE_X[facing] + 64 * (wx - wy) + 64,
        224 + 32 * (wx + wy) - 78.383666 * wz,
    )


def _nearest_fill(texture, valid):
    width, height = texture.size
    pixels = texture.load()
    queue = deque()
    owner = [[None] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if valid[y][x]:
                owner[y][x] = (x, y)
                queue.append((x, y))
    if not queue:
        raise ValueError("No source pixels found for projected material")
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height and owner[ny][nx] is None:
                owner[ny][nx] = owner[y][x]
                pixels[nx, ny] = pixels[x, y]
                queue.append((nx, ny))


def _sample_texture(images, key, source, width, height, map_point, keep=None):
    if key in images:
        return key
    source_pixels = source.load()
    texture = Image.new("RGBA", (width, height))
    pixels = texture.load()
    valid = [[False] * width for _ in range(height)]
    for py in range(height):
        for px in range(width):
            u, v = (px + 0.5) / width, (py + 0.5) / height
            sx, sy = map_point(u, v)
            ix, iy = round(sx - 0.5), round(sy - 0.5)
            color = (
                source_pixels[ix, iy]
                if 0 <= ix < source.width and 0 <= iy < source.height
                else (0, 0, 0, 0)
            )
            if color[3] and (keep is None or keep(color)):
                pixels[px, py] = color
                valid[py][px] = True
    _nearest_fill(texture, valid)
    images[key] = texture
    return key


def _wood(color):
    r, g, b, alpha = color
    return alpha >= 245 and 24 <= r <= 180 and r > g * 1.10 and g >= b * 0.9


def _materials(images, source_art, facing):
    source = _source_assembly(source_art, facing)
    top = _sample_texture(
        images,
        PREFIX + facing + "_tabletop",
        source,
        256,
        128,
        lambda u, v: _source_project(facing, -0.48 + 1.96 * u, 0.48 - 0.96 * v, 0.82),
        _wood,
    )

    def panel(name, bounds, size=(96, 96), fallback=(160, 160, 150)):
        x0, x1, z0, z1 = bounds
        width, height = size
        key = PREFIX + facing + "_" + name
        try:
            return _sample_texture(
                images,
                key,
                source,
                width,
                height,
                lambda u, v: _source_project(
                    facing, x0 + (x1 - x0) * u, -0.54, z1 - (z1 - z0) * v
                ),
            )
        except ValueError:
            if key not in images:
                images[key] = Image.new("RGBA", (width, height), fallback + (255,))
            return key

    boards = {
        "screen": panel("screen", (-0.28, 0.25, 1.22, 1.78), (96, 96)),
        "photo": panel("photo", (-0.52, -0.27, 1.24, 1.56), (48, 64), (65, 83, 105)),
        "right_panel": panel("right_panel", (0.49, 0.91, 1.241, 1.77), (72, 88)),
        "notice": panel("notice", (1.08, 1.37, 1.24, 1.55), (64, 64), (177, 157, 51)),
    }
    return source, top, boards


def _textured_box(mesh, x0, x1, y0, y1, z0, z1, material, overrides=None):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    for index, points in enumerate(faces):
        override = (overrides or {}).get(index)
        mesh.face(
            points,
            override[0] if override else material,
            override[1] if override else None,
        )


def _open_box(mesh, x0, x1, y0, y1, z0, z1, color, interior):
    wall = 0.018

    def outline(a, b, c, d, height):
        return [(a, c, height), (b, c, height), (b, d, height), (a, d, height)]

    bottom = outline(x0, x1, y0, y1, z0)
    rim = outline(x0, x1, y0, y1, z1)
    inner = outline(x0 + wall, x1 - wall, y0 + wall, y1 - wall, z1)
    floor = outline(x0 + wall, x1 - wall, y0 + wall, y1 - wall, z0 + 0.027)
    mesh.face(bottom[::-1], color)
    mesh.face(floor, interior)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([bottom[i], bottom[j], rim[j], rim[i]], color)
        mesh.face([rim[i], rim[j], inner[j], inner[i]], color)
        mesh.face([inner[i], inner[j], floor[j], floor[i]], interior)


def _cup(mesh, x, y, z, white, inside, sides=12):
    outer_bottom = 0.030
    outer_top = 0.044
    inner_bottom = 0.025
    inner_top = 0.039
    height = 0.075
    rings = []
    for radius, level in (
        (outer_bottom, z),
        (outer_top, z + height),
        (inner_top, z + height - 0.006),
        (inner_bottom, z + 0.010),
    ):
        rings.append(
            [
                (
                    x + radius * math.cos(i * math.tau / sides),
                    y + radius * math.sin(i * math.tau / sides),
                    level,
                )
                for i in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], white)
    for a, b in zip(rings[:1], rings[1:2]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], white)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([rings[1][i], rings[1][j], rings[2][j], rings[2][i]], white)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([rings[2][i], rings[2][j], rings[3][j], rings[3][i]], inside)
    mesh.face(rings[3], inside)


def _carafe(mesh, x, y, z, white, dark, metal):
    mesh.frustum(x, y, z, 0.105, 0.105, 0.06, dark, 16)
    mesh.frustum(x, y, z + 0.055, 0.10, 0.092, 0.22, white, 16)
    mesh.frustum(x, y, z + 0.265, 0.095, 0.080, 0.045, metal, 16)
    mesh.frustum(x, y, z + 0.305, 0.075, 0.073, 0.025, white, 16)
    for left, right in ((-0.095, -0.064), (0.064, 0.095)):
        mesh.segment((x + left, y, z + 0.09), (x + right, y, z + 0.09), 0.009, metal, 8)
        mesh.segment(
            (x + right, y, z + 0.09), (x + right, y, z + 0.24), 0.009, metal, 8
        )
        mesh.segment((x + right, y, z + 0.24), (x + left, y, z + 0.24), 0.009, metal, 8)


def _trash_can(mesh, x, y, z, white, dark):
    mesh.frustum(x, y, z, 0.080, 0.078, 0.19, white, 16)
    mesh.frustum(x, y, z + 0.185, 0.082, 0.082, 0.028, dark, 16)
    mesh.ellipsoid(x, y, z + 0.211, 0.082, 0.082, 0.012, dark, 16, 6)


def _paper_stack(mesh, images, facing, source, paper, ink, green):
    x0, x1 = 0.92, 1.40
    y0, y1 = -0.26, 0.18
    z = 0.82
    page = _sample_texture(
        images,
        PREFIX + facing + "_meeting_paper",
        source,
        96,
        64,
        lambda u, v: _source_project(
            facing, x0 + (x1 - x0) * u, y1 - (y1 - y0) * v, z + 0.012
        ),
    )
    _textured_box(
        mesh,
        x0,
        x1,
        y0,
        y1,
        z - 0.005,
        z + 0.011,
        paper,
        {1: (page, [(0, 1), (1, 1), (1, 0), (0, 0)])},
    )
    mesh.box(1.43, 1.49, -0.18, 0.16, z, z + 0.029, green)
    for line in range(4):
        yy = -0.12 + line * 0.055
        mesh.box(1.445, 1.48, yy, yy + 0.004, z + 0.027, z + 0.029, ink)


def _screen_panel(mesh, bounds, material, frame, back, y=-0.54):
    x0, x1, z0, z1 = bounds
    _textured_box(mesh, x0, x1, y - 0.022, y + 0.018, z0, z1, back)
    _textured_box(
        mesh,
        x0 + 0.018,
        x1 - 0.018,
        y + 0.014,
        y + 0.021,
        z0 + 0.019,
        z1 - 0.019,
        back,
        {3: (material, [(0, 1), (0, 0), (1, 0), (1, 1)])},
    )
    for x in (x0, x1 - 0.018):
        mesh.box(x, x + 0.019, y + 0.014, y + 0.027, z0 + 0.001, z1 - 0.001, frame)
    for z in (z0, z1 - 0.018):
        mesh.box(x0 + 0.001, x1 - 0.001, y + 0.011, y + 0.028, z, z + 0.018, frame)


def _whole(images, source_art, facing):
    source, top, boards = _materials(images, source_art, facing)
    wood_edge = _solid(images, "table_edge", (94, 48, 30))
    steel = _solid(images, "dark_steel", (76, 79, 77))
    steel_light = _solid(images, "steel_highlight", (127, 132, 126))
    cardboard = _solid(images, "archive_box", (157, 120, 73))
    cardboard_dark = _solid(images, "archive_interior", (65, 47, 31))
    white = _solid(images, "porcelain", (220, 216, 198))
    cup_interior = _solid(images, "coffee_inside", (65, 51, 39))
    cream = _solid(images, "carafe_body", (208, 204, 185))
    black = _solid(images, "black_trim", (34, 34, 31))
    brass = _solid(images, "carafe_metal", (157, 132, 87))
    paper = _solid(images, "paper", (219, 216, 198))
    ink = _solid(images, "print_ink", (56, 58, 54))
    green = _solid(images, "folder_green", (55, 71, 63))
    frame = _solid(images, "board_frame", (47, 57, 68))
    board_back = _solid(images, "board_back", (181, 179, 166))
    rail = _solid(images, "screen_rail", (180, 182, 175))

    mesh = Mesh()
    _textured_box(
        mesh,
        -0.48,
        1.48,
        -0.48,
        0.48,
        0.78,
        0.82,
        wood_edge,
        {1: (top, [(0, 1), (1, 1), (1, 0), (0, 0)])},
    )

    # Four grounded steel posts and a perimeter stretcher form an open support frame.
    leg_positions = ((-0.34, -0.34), (-0.34, 0.34), (1.34, -0.34), (1.34, 0.34))
    for x, y in leg_positions:
        _textured_box(
            mesh, x - 0.022, x + 0.022, y - 0.022, y + 0.022, 0.0, 0.785, steel
        )
        mesh.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.0, 0.025, steel_light)
    mesh.box(-0.35, 1.35, -0.36, -0.32, 0.66, 0.72, steel)
    mesh.box(-0.35, 1.35, 0.32, 0.36, 0.66, 0.72, steel)
    mesh.box(-0.36, -0.32, -0.34, 0.34, 0.66, 0.72, steel)
    mesh.box(1.32, 1.36, -0.34, 0.34, 0.66, 0.72, steel)
    mesh.box(0.42, 0.45, -0.32, 0.32, 0.68, 0.71, steel_light)

    # The open archive carton rests on the floor under the second table bay.
    _open_box(mesh, 0.64, 1.22, -0.25, 0.22, 0.0, 0.43, cardboard, cardboard_dark)
    mesh.box(0.66, 0.94, -0.255, -0.235, 0.41, 0.45, cardboard)
    mesh.box(0.98, 1.20, 0.205, 0.225, 0.40, 0.45, cardboard)
    mesh.box(0.72, 1.16, -0.252, -0.219, 0.07, 0.37, wood_edge)

    # Beverage service, cups and a small waste bin occupy the first table bay.
    _carafe(mesh, 0.13, 0.16, 0.82, cream, black, brass)
    for x, y in ((0.36, 0.25), (0.49, 0.14), (0.60, 0.24), (0.86, -0.02)):
        _cup(mesh, x, y, 0.82, white, cup_interior)
    _trash_can(mesh, 0.56, -0.22, 0.82, white, black)
    _paper_stack(mesh, images, facing, source, paper, ink, green)

    # Wall-like conference displays in the source are retained as mounted panels.
    # Narrow posts and a cross rail provide their inferred physical support.
    for x in (-0.43, 0.45, 1.05, 1.28):
        mesh.box(x - 0.012, x + 0.012, -0.508, -0.462, 0.808, 1.26, steel)
    mesh.box(-0.45, 1.30, -0.54, -0.497, 1.20, 1.26, steel)
    _screen_panel(mesh, (-0.28, 0.25, 1.22, 1.78), boards["screen"], frame, board_back)
    _screen_panel(
        mesh, (-0.52, -0.27, 1.24, 1.56), boards["photo"], frame, board_back, -0.51
    )
    _screen_panel(
        mesh, (0.49, 0.91, 1.241, 1.77), boards["right_panel"], rail, board_back
    )
    _screen_panel(
        mesh, (1.08, 1.37, 1.24, 1.55), boards["notice"], black, board_back, -0.51
    )
    mesh.box(0.902, 1.25, -0.525, -0.479, 1.544, 1.58, rail)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= set(source_art):
        raise ValueError("Conference Room Table3 requires all four source sections")
    facing = props.get("Facing")
    if facing not in CELLS:
        raise ValueError(f"Unsupported table facing: {facing}")
    expected = "S" if name in ("shisan_rpd6_72", "shisan_rpd6_73") else "E"
    if facing != expected:
        raise ValueError(f"Source facing mismatch for {name}: {facing}")
    grid = props.get("SpriteGridPos", "0,0")
    expected_grid = {"S": {"0,0", "1,0"}, "E": {"0,0", "0,1"}}[facing]
    if grid not in expected_grid:
        raise ValueError(f"Unexpected table grid position for {name}: {grid}")
    local = dict(props, _GridCells=CELLS[facing])
    mesh = orient(_whole(images, source_art, facing), local)
    return (
        mesh,
        "Two-cell conference table with a steel frame, coffee service, documents, archive carton, and mounted display panels",
    )
