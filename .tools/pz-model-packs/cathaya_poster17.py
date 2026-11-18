"""Finite four-cell, flat paper-poster assembly from the original tile artwork."""

import colorsys
import random

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_poster17_"
SPRITES = tuple(f"cathaya_furniture_02_{i}" for i in range(56, 64))
EXPECTED = {
    f"cathaya_furniture_02_{i}": {
        "CustomName": "Poster17",
        "GroupName": "Cathaya",
        "Facing": "E",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "SpriteGridPos": f"0,{59-i}",
        "WallOverlay": "",
        "attachedW": "",
    }
    for i in range(56, 60)
}
EXPECTED.update(
    {
        f"cathaya_furniture_02_{i}": {
            "CustomName": "Poster17",
            "GroupName": "Cathaya",
            "Facing": "S",
            "IsMoveAble": "",
            "MoveType": "WallObject",
            "PickUpWeight": "20",
            "SpriteGridPos": f"{i-60},0",
            "WallOverlay": "",
            "attachedN": "",
        }
        for i in range(60, 64)
    }
)
S_NAMES = tuple(f"cathaya_furniture_02_{i}" for i in range(60, 64))
E_NAMES = tuple(f"cathaya_furniture_02_{i}" for i in range(56, 60))
SHEET_THICKNESS = 0.002
SHEET_BOUNDS = {
    "S": {"z0": -0.064, "z1": 2.385},
    "E": {"z0": -0.045, "z1": 2.410},
}


def _poster_texture(facing, source_art, images):
    key = PREFIX + "print_" + facing.lower()
    if key in images:
        return key
    names = S_NAMES if facing == "S" else E_NAMES
    cells = []
    for name in names:
        if name not in source_art:
            raise ValueError(f"Missing original poster section: {name}")
        values, image = source_art[name]
        gx, gy = map(int, EXPECTED[name]["SpriteGridPos"].split(","))
        cells.append((gx + gy, gx, gy, values, image.convert("RGBA")))
    min_x = min(64 * (gx - gy) for _, gx, gy, _, _ in cells)
    min_y = min(32 * (gx + gy) for _, gx, gy, _, _ in cells)
    max_x = max(64 * (gx - gy) + values[6] for _, gx, gy, values, _ in cells)
    max_y = max(32 * (gx + gy) + values[7] for _, gx, gy, values, _ in cells)
    result = Image.new("RGBA", (max_x - min_x, max_y - min_y))
    for _, gx, gy, values, image in sorted(cells):
        canvas = Image.new("RGBA", (values[6], values[7]))
        canvas.alpha_composite(image, (values[4], values[5]))
        result.alpha_composite(
            canvas,
            (64 * (gx - gy) - min_x, 32 * (gx + gy) - min_y),
        )
    images[key] = result
    return key


def _paper_texture(facing, source_art, images):
    key = PREFIX + "paper_" + facing.lower()
    if key in images:
        return key
    names = S_NAMES if facing == "S" else E_NAMES
    samples = []
    for name in names:
        _, image = source_art[name]
        for r, g, b, a in image.convert("RGBA").getdata():
            if a < 200:
                continue
            h, sat, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if val > 0.70 and sat < 0.22:
                samples.append((r, g, b))
    if not samples:
        raise ValueError("Could not sample the poster's pale paper from source")
    paper = tuple(
        sorted(rgb[i] for rgb in samples)[len(samples) // 2] for i in range(3)
    )
    rng = random.Random(PREFIX + facing + str(paper))
    image = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            offset = rng.randrange(-1, 2)
            image.putpixel(
                (x, y), tuple(max(0, min(255, c + offset)) for c in paper) + (255,)
            )
    images[key] = image
    return key


def _uv(image_key, u_px, v_px, dimensions):
    width, height = dimensions
    if image_key.startswith(PREFIX + "print_"):
        u_px -= 0.5
        v_px -= 0.5
    return image_key, (
        min(width - 1, max(0, u_px)) / (width - 1),
        min(height - 1, max(0, v_px)) / (height - 1),
    )


def _face(mesh, points, material, coords, dimensions):
    mesh.face(points, material, [_uv(material, u, v, dimensions)[1] for u, v in coords])


def _south_section(gx, print_key, back_key, paper_key, dimensions, interval):
    mesh = Mesh()
    y_back = -0.5
    y_front = y_back + SHEET_THICKNESS
    x0, x1 = (
        (-0.578125, 0.5) if gx == 0 else ((-0.5, 0.40625) if gx == 3 else (-0.5, 0.5))
    )
    low, high = interval
    if low is not None:
        x0 = (low - 64) / 64 + y_front - gx
    if high is not None:
        x1 = (high - 64) / 64 + y_front - gx
    z0, z1 = SHEET_BOUNDS["S"]["z0"], SHEET_BOUNDS["S"]["z1"]

    def uv(x, z):
        x_world = gx + x
        return (
            96 - 64 * SHEET_THICKNESS + 64 * x_world,
            208 + 32 * SHEET_THICKNESS + 32 * x_world - 78.383666 * z,
        )

    front = [(x0, y_front, z0), (x0, y_front, z1), (x1, y_front, z1), (x1, y_front, z0)]
    front_uv = [uv(x0, z0), uv(x0, z1), uv(x1, z1), uv(x1, z0)]
    _face(mesh, front, print_key, front_uv, dimensions)
    back = [(x0, y_back, z0), (x1, y_back, z0), (x1, y_back, z1), (x0, y_back, z1)]
    _face(
        mesh,
        back,
        back_key,
        [uv(x0, z0), uv(x1, z0), uv(x1, z1), uv(x0, z1)],
        dimensions,
    )
    # Each grid section owns one strip of the continuous top and bottom edge.
    _face(
        mesh,
        [(x0, y_front, z0), (x1, y_front, z0), (x1, y_back, z0), (x0, y_back, z0)],
        paper_key,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        (2, 2),
    )
    _face(
        mesh,
        [(x0, y_back, z1), (x1, y_back, z1), (x1, y_front, z1), (x0, y_front, z1)],
        paper_key,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        (2, 2),
    )
    if gx == 0:
        _face(
            mesh,
            [(x0, y_back, z0), (x0, y_back, z1), (x0, y_front, z1), (x0, y_front, z0)],
            paper_key,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
            (2, 2),
        )
    if gx == 3:
        _face(
            mesh,
            [(x1, y_back, z0), (x1, y_front, z0), (x1, y_front, z1), (x1, y_back, z1)],
            paper_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
            (2, 2),
        )
    return mesh


def _east_section(gy, print_key, back_key, paper_key, dimensions, interval):
    mesh = Mesh()
    x_back = -0.5
    x_front = x_back + SHEET_THICKNESS
    y0 = -0.53125 if gy == 0 else -0.5
    y1 = 0.4375 if gy == 3 else 0.5
    low, high = interval
    if low is not None:
        y1 = x_front - (low - 64) / 64 - gy
    if high is not None:
        y0 = x_front - (high - 64) / 64 - gy
    z0, z1 = SHEET_BOUNDS["E"]["z0"], SHEET_BOUNDS["E"]["z1"]

    def uv(y, z):
        y_world = gy + y
        return (
            224 + 64 * SHEET_THICKNESS - 64 * y_world,
            208 + 32 * SHEET_THICKNESS + 32 * y_world - 78.383666 * z,
        )

    front = [(x_front, y0, z0), (x_front, y1, z0), (x_front, y1, z1), (x_front, y0, z1)]
    front_uv = [uv(y0, z0), uv(y1, z0), uv(y1, z1), uv(y0, z1)]
    _face(mesh, front, print_key, front_uv, dimensions)
    back = [(x_back, y0, z0), (x_back, y0, z1), (x_back, y1, z1), (x_back, y1, z0)]
    _face(
        mesh,
        back,
        back_key,
        [uv(y0, z0), uv(y0, z1), uv(y1, z1), uv(y1, z0)],
        dimensions,
    )
    _face(
        mesh,
        [(x_front, y0, z0), (x_back, y0, z0), (x_back, y1, z0), (x_front, y1, z0)],
        paper_key,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        (2, 2),
    )
    _face(
        mesh,
        [(x_back, y0, z1), (x_front, y0, z1), (x_front, y1, z1), (x_back, y1, z1)],
        paper_key,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        (2, 2),
    )
    if gy == 0:
        _face(
            mesh,
            [(x_back, y0, z0), (x_front, y0, z0), (x_front, y0, z1), (x_back, y0, z1)],
            paper_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
            (2, 2),
        )
    if gy == 3:
        _face(
            mesh,
            [(x_back, y1, z0), (x_back, y1, z1), (x_front, y1, z1), (x_front, y1, z0)],
            paper_key,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
            (2, 2),
        )
    return mesh


def _source_interval(name, source_art, cells):
    ordered = sorted(cells, key=lambda n: 64 * (cells[n][0] - cells[n][1]))
    bounds = []
    for n in ordered:
        values, art = source_art[n]
        gx, gy = cells[n]
        box = art.getchannel("A").getbbox()
        if box is None:
            raise ValueError("Missing source section silhouette")
        offset = values[4] + 64 * (gx - gy)
        bounds.append((offset + box[0], offset + box[2]))
    seams = [(left[1] + right[0]) / 2 for left, right in zip(bounds, bounds[1:])]
    if seams != sorted(set(seams)):
        raise ValueError("Source seams are not ordered")
    index = ordered.index(name)
    return (
        None if index == 0 else seams[index - 1],
        None if index == len(ordered) - 1 else seams[index],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    if {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    } != EXPECTED[name]:
        raise ValueError(f"Audited Poster17 metadata changed for {name}: {props}")
    if source_art is None:
        raise ValueError("Poster source art is required to build the continuous print")
    facing = props["Facing"]
    print_key = _poster_texture(facing, source_art, images)
    paper_key = _paper_texture(facing, source_art, images)
    back_key = paper_key
    atlas_dimensions = images[print_key].size
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = {
        n: tuple(map(int, EXPECTED[n]["SpriteGridPos"].split(",")))
        for n in SPRITES
        if EXPECTED[n]["Facing"] == facing
    }
    interval = _source_interval(name, source_art, cells)
    mesh = (
        _south_section(gx, print_key, back_key, paper_key, atlas_dimensions, interval)
        if facing == "S"
        else _east_section(
            gy, print_key, back_key, paper_key, atlas_dimensions, interval
        )
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        f"flat printed four-cell retro collage section; facing={facing}, grid={gx},{gy}; {mesh.triangles()} triangles",
    )
