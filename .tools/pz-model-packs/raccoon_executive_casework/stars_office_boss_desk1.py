"""Two-cell source-matched Stars office executive desk."""

import math
import random

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

NAMES = {f"shisan_rpd5_{index}" for index in range(72, 76)}
GRID_CELLS = {
    "S": ((0, 0), (1, 0)),
    "E": ((0, 0), (0, 1)),
}
PREFIX = "stars_boss_desk1_"
SOURCE_BY_FACING = {
    "S": ("shisan_rpd5_72", "shisan_rpd5_73"),
    "E": ("shisan_rpd5_74", "shisan_rpd5_75"),
}


def _solid(images, name, color):
    key = PREFIX + name
    if key not in images:
        rng = random.Random(key)
        image = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                delta = rng.randrange(-2, 3)
                image.putpixel(
                    (x, y),
                    tuple(max(0, min(255, channel + delta)) for channel in color)
                    + (255,),
                )
        images[key] = image
    return key


def _source_canvas(source_art, facing):
    canvas = Image.new("RGBA", (512, 320))
    entries = []
    for name in SOURCE_BY_FACING[facing]:
        values, image = source_art[name]
        index = int(name.rsplit("_", 1)[1])
        grid_x, grid_y = (
            ((0, 0), (1, 0))[index - 72]
            if facing == "S"
            else (((0, 1), (0, 0))[index - 74])
        )
        entries.append((grid_x + grid_y, grid_x, grid_y, values, image))
    for _, grid_x, grid_y, values, image in sorted(entries):
        canvas.alpha_composite(
            image,
            (
                128 + values[4] + 64 * (grid_x - grid_y),
                values[5] + 32 * (grid_x + grid_y),
            ),
        )
    return canvas


def _sample_texture(
    images,
    key,
    canvas,
    width,
    height,
    point,
    wood_filter=None,
    valid_surface=None,
    alternate=None,
    repeat_patch=None,
):
    if key in images:
        return key
    pixels = canvas.load()
    tex = Image.new("RGBA", (width, height))
    valid = [[False] * width for _ in range(height)]
    valid_colors = []
    for py in range(height):
        for px in range(width):
            u = (px + 0.5) / width
            v = (py + 0.5) / height
            sx, sy = point(u, v)
            ix, iy = round(sx - 0.5), round(sy - 0.5)
            allowed = valid_surface is None or valid_surface(u, v)
            color = (
                pixels[ix, iy]
                if 0 <= ix < canvas.width and 0 <= iy < canvas.height
                else (0, 0, 0, 0)
            )
            valid_color = color[3] >= 245 and (
                wood_filter is None or wood_filter(color)
            )
            if allowed and not valid_color and alternate is not None:
                other_canvas, other_point = alternate
                other_x, other_y = other_point(u, v)
                ox, oy = round(other_x - 0.5), round(other_y - 0.5)
                other = (
                    other_canvas.getpixel((ox, oy))
                    if 0 <= ox < other_canvas.width and 0 <= oy < other_canvas.height
                    else (0, 0, 0, 0)
                )
                if other[3] >= 245 and (wood_filter is None or wood_filter(other)):
                    color, valid_color = other, True
            if allowed and valid_color:
                valid[py][px] = True
                valid_colors.append(color)
                tex.putpixel((px, py), color[:3] + (255,))
    if not valid_colors:
        raise ValueError(f"{key}: source has no usable finish pixels")
    if repeat_patch is not None:
        x, y, patch_width, patch_height = repeat_patch
        patch = tex.crop((x, y, x + patch_width, y + patch_height))
        for py in range(height):
            for px in range(width):
                if valid[py][px]:
                    continue
                tile_x, tile_y = px // patch_width, py // patch_height
                local_x, local_y = px % patch_width, py % patch_height
                if tile_x % 2:
                    local_x = patch_width - 1 - local_x
                if tile_y % 2:
                    local_y = patch_height - 1 - local_y
                tex.putpixel((px, py), patch.getpixel((local_x, local_y)))
        images[key] = tex
        return key
    fallback = tuple(
        sum(color[channel] for color in valid_colors) // len(valid_colors)
        for channel in range(3)
    ) + (255,)
    for py in range(height):
        for px in range(width):
            if valid[py][px]:
                continue
            nearest = None
            for radius in range(1, max(width, height)):
                for dy in range(-radius, radius + 1):
                    for dx in (-radius, radius):
                        nx, ny = px + dx, py + dy
                        if 0 <= nx < width and 0 <= ny < height and valid[ny][nx]:
                            nearest = tex.getpixel((nx, ny))
                            break
                    if nearest:
                        break
                if nearest:
                    break
                for dx in range(-radius + 1, radius):
                    for dy in (-radius, radius):
                        nx, ny = px + dx, py + dy
                        if 0 <= nx < width and 0 <= ny < height and valid[ny][nx]:
                            nearest = tex.getpixel((nx, ny))
                            break
                    if nearest:
                        break
                if nearest:
                    break
            tex.putpixel((px, py), nearest or fallback)
    images[key] = tex
    return key


def _is_wood(color):
    r, g, b, _ = color
    return r > 60 and r > b * 1.12 and g > b * 1.08 and r >= g


def _clear_table(x, y):
    object_boxes = (
        (-0.50, 0.26, 0.10, 0.52),
        (0.05, 0.50, -0.18, 0.22),
        (0.55, 1.48, -0.50, 0.34),
    )
    return not any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in object_boxes)


def _textures(images, source_art):
    keys = tuple(
        PREFIX + suffix
        for suffix in (
            "tabletop_source",
            "front_source",
            "side_source",
            "opposite_side_source",
        )
    )
    if all(key in images for key in keys):
        return keys
    south = _source_canvas(source_art, "S")
    east = _source_canvas(source_art, "E")
    top = _sample_texture(
        images,
        PREFIX + "tabletop_source",
        south,
        256,
        144,
        lambda u, v: (
            128 + 64 * (-0.5 + 2 * u - (-0.5 + 1.1 * v)) + 64,
            224 + 32 * (-0.5 + 2 * u - 0.5 + 1.1 * v) - 78.383666 * 0.84,
        ),
        _is_wood,
        lambda u, v: _clear_table(-0.5 + 2 * u, -0.5 + 1.1 * v),
        repeat_patch=(100, 108, 48, 32),
    )
    front = _sample_texture(
        images,
        PREFIX + "front_source",
        south,
        256,
        128,
        lambda u, v: (
            128 + 64 * (-0.5 + 2 * u - 0.48) + 64,
            224 + 32 * (-0.5 + 2 * u + 0.48) - 78.383666 * (0.10 + 0.66 * (1 - v)),
        ),
        _is_wood,
    )
    side = _sample_texture(
        images,
        PREFIX + "side_source",
        south,
        128,
        128,
        lambda u, v: (
            128 + 64 * (1.45 - (-0.5 + u)) + 64,
            224 + 32 * (1.45 + (-0.5 + u)) - 78.383666 * (0.10 + 0.66 * (1 - v)),
        ),
        _is_wood,
    )
    opposite_side = _sample_texture(
        images,
        PREFIX + "opposite_side_source",
        east,
        128,
        128,
        lambda u, v: (
            128 + 64 * ((-0.5 + u) - (1 - (-0.45))) + 64,
            224
            + 32 * ((-0.5 + u) + (1 - (-0.45)))
            - 78.383666 * (0.10 + 0.66 * (1 - v)),
        ),
        _is_wood,
    )
    return top, front, side, opposite_side


def _rounded_outline(x0, x1, y0, y1, radius, count=7):
    points = []
    points.extend(
        (x0 + radius + (x1 - x0 - 2 * radius) * i / 12, y0) for i in range(13)
    )
    for i in range(count + 1):
        angle = math.radians(270 + 90 * i / count)
        points.append(
            (
                x1 - radius + radius * math.cos(angle),
                y0 + radius + radius * math.sin(angle),
            )
        )
    points.extend(
        (x1, y0 + radius + (y1 - y0 - 2 * radius) * i / 8) for i in range(1, 9)
    )
    for i in range(count + 1):
        angle = math.radians(90 * i / count)
        points.append(
            (
                x1 - radius + radius * math.cos(angle),
                y1 - radius + radius * math.sin(angle),
            )
        )
    for i in range(1, 21):
        x = x1 - radius - (x1 - x0 - 2 * radius) * i / 20
        y = y1 + 0.075 * math.sin(math.pi * (x - x0) / (x1 - x0))
        points.append((x, y))
    for i in range(count + 1):
        angle = math.radians(90 + 90 * i / count)
        points.append(
            (
                x0 + radius + radius * math.cos(angle),
                y1 - radius + radius * math.sin(angle),
            )
        )
    points.extend(
        (x0, y1 - radius - (y1 - y0 - 2 * radius) * i / 8) for i in range(1, 9)
    )
    for i in range(count + 1):
        angle = math.radians(180 + 90 * i / count)
        points.append(
            (
                x0 + radius + radius * math.cos(angle),
                y0 + radius + radius * math.sin(angle),
            )
        )
    clean = []
    for point in points:
        if not clean or math.dist(clean[-1], point) > 1e-7:
            clean.append(point)
    if math.dist(clean[0], clean[-1]) <= 1e-7:
        clean.pop()
    return clean


def _extruded_outline(mesh, outline, z0, z1, key, top_key=None):
    low = [(x, y, z0) for x, y in outline]
    high = [(x, y, z1) for x, y in outline]
    center = (
        sum(x for x, _ in outline) / len(outline),
        sum(y for _, y in outline) / len(outline),
    )
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([(center[0], center[1], z0), low[j], low[i]], key)
        mesh.face(
            [(center[0], center[1], z1), high[i], high[j]],
            top_key or key,
            [
                ((center[0] + 0.5) / 2.0, (center[1] + 0.5) / 1.1),
                ((outline[i][0] + 0.5) / 2.0, (outline[i][1] + 0.5) / 1.1),
                ((outline[j][0] + 0.5) / 2.0, (outline[j][1] + 0.5) / 1.1),
            ],
        )
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([low[i], low[j], high[j], high[i]], key)


def _rim(mesh, outer, inner, bottom, top, material):
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        a, b, c, d = outer[i], outer[j], inner[j], inner[i]
        mesh.face([(*a, top), (*b, top), (*c, top), (*d, top)], material)
        mesh.face([(*d, bottom), (*c, bottom), (*b, bottom), (*a, bottom)], material)
        mesh.face([(*a, bottom), (*b, bottom), (*b, top), (*a, top)], material)
        mesh.face([(*d, bottom), (*d, top), (*c, top), (*c, bottom)], material)


def _body_front(x):
    return 0.375 + 0.075 * math.sin(math.pi * (x + 0.45) / 1.9)


def _body(mesh, wood, front_texture, side_texture, opposite_texture):
    x0, x1, yback = -0.45, 1.45, -0.38
    count = 24
    front_x = [x0 + (x1 - x0) * i / count for i in range(count + 1)]
    outline = [(x0, yback), (x1, yback)]
    outline += [(x, _body_front(x)) for x in reversed(front_x)]
    z0, z1 = 0.13, 0.775
    low = [(x, y, z0) for x, y in outline]
    high = [(x, y, z1) for x, y in outline]
    # The bowed body uses a triangle fan so its rounded front does not fold on export.
    center_y = 0.02
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([(0.50, center_y, z0), low[j], low[i]], wood)
        mesh.face([(0.50, center_y, z1), high[i], high[j]], wood)
    for i in range(2, count + 2):
        j = i + 1
        ps = [low[i], low[j], high[j], high[i]]
        mesh.face(
            ps,
            front_texture,
            [((p[0] + 0.5) / 2.0, 1 - (p[2] - z0) / (z1 - z0)) for p in ps],
        )
    mesh.face(
        [low[1], low[2], high[2], high[1]],
        side_texture,
        [
            ((p[1] + 0.5), 1 - (p[2] - z0) / (z1 - z0))
            for p in (low[1], low[2], high[2], high[1])
        ],
    )
    mesh.face([low[0], low[1], high[1], high[0]], wood)
    mesh.face(
        [low[-1], low[0], high[0], high[-1]],
        opposite_texture,
        [
            ((p[1] + 0.5), 1 - (p[2] - z0) / (z1 - z0))
            for p in (low[-1], low[0], high[0], high[-1])
        ],
    )


def _panel_arch(mesh, cx, key, width=0.70, bottom=0.20, shoulder=0.48, rise=0.17):
    left, right = cx - width / 2, cx + width / 2
    xz = [(left, bottom), (right, bottom), (right, shoulder)]
    for i in range(1, 12):
        angle = math.pi * i / 12
        xz.append((cx + width / 2 * math.cos(angle), shoulder + rise * math.sin(angle)))
    xz.append((left, shoulder))
    points = [(x, _body_front(x) + 0.007, z) for x, z in xz]
    for a, b in zip(points, points[1:]):
        mesh.segment(a, b, 0.009, key, 6)


def _side_arch(mesh, cy, x, key, width=0.60, bottom=0.20, shoulder=0.47, rise=0.17):
    low, high = cy - width / 2, cy + width / 2
    points = [(x, low, bottom), (x, high, bottom), (x, high, shoulder)]
    for i in range(1, 12):
        angle = math.pi * i / 12
        points.append(
            (x, cy + width / 2 * math.cos(angle), shoulder + rise * math.sin(angle))
        )
    points += [(x, low, shoulder)]
    for a, b in zip(points, points[1:]):
        mesh.segment(a, b, 0.009, key, 6)


def _paper_stack(mesh, center, z, width, depth, heights, colors, pages):
    x, y = center
    for i, height in enumerate(heights):
        inset = 0.007 * (i % 2)
        x0, x1 = x - width / 2 + inset, x + width / 2 - inset
        y0, y1 = y - depth / 2 + inset, y + depth / 2 - inset
        mesh.box(x0, x1, y0, y1, z, z + height, pages)
        mesh.box(
            x0,
            x1,
            y0 - 0.002,
            y0 + 0.004,
            z + 0.003,
            z + height - 0.003,
            colors[i % len(colors)],
        )
        z += height - 0.003


def _lamp(mesh, x, y, z, bronze, dark, shade):
    mesh.frustum(x, y, z, 0.105, 0.09, 0.035, dark, 12)
    mesh.frustum(x, y, z + 0.035, 0.082, 0.06, 0.018, bronze, 12)
    base = (x, y, z + 0.053)
    elbow = (x + 0.08, y + 0.035, z + 0.205)
    head = (x + 0.19, y + 0.055, z + 0.265)
    mesh.segment(base, elbow, 0.016, bronze, 8)
    mesh.segment(elbow, head, 0.013, bronze, 8)
    mesh.ellipsoid(*elbow, 0.025, 0.025, 0.025, dark, 10, 4)
    mesh.frustum(head[0], head[1], head[2] - 0.06, 0.11, 0.07, 0.07, shade, 12)
    mesh.frustum(head[0], head[1], head[2] - 0.065, 0.112, 0.106, 0.009, bronze, 12)
    mesh.frustum(head[0], head[1], head[2] - 0.069, 0.048, 0.046, 0.012, dark, 12)


def _telephone(mesh, x, y, z, body, trim, keys):
    mesh.box(x - 0.12, x + 0.12, y - 0.12, y + 0.12, z, z + 0.055, body)
    mesh.box(x - 0.10, x + 0.10, y - 0.10, y + 0.10, z + 0.055, z + 0.064, trim)
    mesh.box(x - 0.085, x + 0.085, y - 0.085, y + 0.085, z + 0.064, z + 0.073, body)
    for row in range(3):
        for col in range(3):
            px = x - 0.050 + col * 0.050
            py = y - 0.050 + row * 0.050
            mesh.frustum(px, py, z + 0.071, 0.012, 0.012, 0.007, keys, 8)
    mesh.segment(
        (x - 0.15, y + 0.08, z + 0.13), (x + 0.15, y + 0.08, z + 0.13), 0.022, body, 10
    )
    for dx in (-0.106, 0.106):
        mesh.box(
            x + dx - 0.022,
            x + dx + 0.022,
            y + 0.054,
            y + 0.104,
            z + 0.046,
            z + 0.120,
            body,
        )
    for dx in (-0.145, 0.145):
        mesh.ellipsoid(x + dx, y + 0.08, z + 0.125, 0.035, 0.03, 0.025, trim, 8, 4)
    mesh.segment(
        (x + 0.135, y + 0.095, z + 0.127),
        (x + 0.19, y + 0.18, z + 0.10),
        0.006,
        trim,
        6,
    )


def _book(mesh, x, y, z, width, depth, height, cover, pages, gilt):
    mesh.box(
        x - width / 2, x + width / 2, y - depth / 2, y + depth / 2, z, z + height, pages
    )
    mesh.box(
        x - width / 2 - 0.004,
        x - width / 2 + 0.003,
        y - depth / 2,
        y + depth / 2,
        z + 0.004,
        z + height - 0.004,
        cover,
    )
    mesh.box(
        x + width / 2 - 0.003,
        x + width / 2 + 0.004,
        y - depth / 2,
        y + depth / 2,
        z + 0.004,
        z + height - 0.004,
        cover,
    )
    mesh.box(
        x - width / 2,
        x + width / 2,
        y - depth / 2 - 0.006,
        y - depth / 2 + 0.003,
        z + 0.004,
        z + height - 0.004,
        cover,
    )
    mesh.box(
        x - width / 2,
        x + width / 2,
        y + depth / 2 - 0.004,
        y + depth / 2 + 0.004,
        z + 0.004,
        z + height - 0.004,
        gilt,
    )


def _object(images, source_art):
    top, front, side, opposite_side = _textures(images, source_art)
    wood = _solid(images, "wood_dark", (88, 39, 24))
    dark_wood = _solid(images, "wood_shadow", (54, 28, 20))
    edge = _solid(images, "wood_edge", (137, 69, 39))
    gold = _solid(images, "brass", (148, 109, 57))
    aged_metal = _solid(images, "pilaster", (62, 64, 59))
    bronze = _solid(images, "lamp_brass", (135, 117, 72))
    dark = _solid(images, "dark_hardware", (32, 31, 28))
    shade = _solid(images, "lamp_shade", (160, 139, 78))
    phone = _solid(images, "telephone", (34, 32, 29))
    paper = _solid(images, "paper", (185, 175, 142))
    paper_edge = _solid(images, "paper_edge", (208, 195, 159))
    yellow_folder = _solid(images, "yellow_folder", (148, 112, 48))
    blue_folder = _solid(images, "blue_folder", (83, 105, 110))
    red_folder = _solid(images, "red_folder", (123, 57, 36))
    green_book = _solid(images, "green_book", (71, 76, 51))

    m = Mesh()
    _body(m, wood, front, side, opposite_side)

    # Rounded, bowed desktop with a distinct bevel and source-projected wood/inlay.
    outer = _rounded_outline(-0.50, 1.50, -0.50, 0.50, 0.085)
    inner = _rounded_outline(-0.47, 1.47, -0.47, 0.47, 0.065)
    _extruded_outline(m, outer, 0.765, 0.825, edge, top)
    inset = _rounded_outline(-0.485, 1.485, -0.485, 0.485, 0.076)
    _rim(m, inset, inner, 0.822, 0.831, gold)

    # Carved front arches are finite attached reliefs on the bowed face.
    trim = gold
    for center in (0.0, 1.0):
        _panel_arch(m, center, trim)
        m.ellipsoid(
            center, _body_front(center) + 0.008, 0.405, 0.035, 0.014, 0.052, gold, 10, 4
        )
    # The source has a narrow central crest between the two broad door panels.
    m.ellipsoid(
        0.50, _body_front(0.50) + 0.026, 0.455, 0.068, 0.018, 0.090, gold, 10, 5
    )
    m.ellipsoid(
        0.50, _body_front(0.50) + 0.036, 0.455, 0.030, 0.010, 0.050, green_book, 8, 4
    )
    _side_arch(m, 0.0, 1.454, dark_wood)
    _side_arch(m, 0.0, -0.454, dark_wood)

    # Articulated corner pilasters, plinth molding, and grounded bun feet.
    for x in (-0.43, 0.50, 1.43):
        y = _body_front(x)
        m.frustum(x, y + 0.008, 0.13, 0.048, 0.041, 0.045, gold, 10)
        m.frustum(x, y + 0.008, 0.175, 0.043, 0.037, 0.49, aged_metal, 10)
        m.frustum(x, y + 0.008, 0.665, 0.043, 0.047, 0.075, gold, 10)
        m.ellipsoid(x, y + 0.008, 0.73, 0.055, 0.050, 0.038, edge, 10, 4)
    for x in (-0.37, 1.37):
        for y in (-0.30, 0.30):
            m.frustum(x, y, 0, 0.053, 0.060, 0.018, edge, 10)
            m.ellipsoid(x, y, 0.064, 0.083, 0.068, 0.064, edge, 10, 4)
            m.frustum(x, y, 0.10, 0.068, 0.053, 0.055, gold, 10)

    # Source-visible desk accessories stand on the desktop as separate geometry.
    _paper_stack(
        m,
        (-0.27, 0.30),
        0.824,
        0.19,
        0.15,
        (0.018, 0.012, 0.014),
        (paper_edge, paper),
        paper,
    )
    m.box(-0.36, -0.18, 0.23, 0.37, 0.858, 0.879, yellow_folder)
    m.box(-0.18, 0.08, 0.19, 0.32, 0.824, 0.833, paper)
    m.box(-0.177, 0.083, 0.191, 0.317, 0.830, 0.838, blue_folder)
    _book(m, 0.27, 0.06, 0.824, 0.22, 0.15, 0.022, blue_folder, paper, gold)
    _telephone(m, 0.97, 0.02, 0.824, phone, bronze, gold)
    _paper_stack(
        m,
        (1.24, 0.08),
        0.824,
        0.21,
        0.16,
        (0.020, 0.013, 0.016),
        (paper, paper_edge),
        paper,
    )
    _book(m, 1.35, 0.10, 0.862, 0.13, 0.095, 0.16, green_book, paper, gold)
    _lamp(m, 0.73, -0.30, 0.824, bronze, dark, shade)
    m.box(0.53, 0.70, -0.42, -0.30, 0.824, 0.835, red_folder)
    m.segment((0.54, -0.39, 0.837), (0.69, -0.33, 0.837), 0.003, gold, 5)

    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= set(source_art):
        raise ValueError(
            "Boss desk requires all four source sprites to build its whole assembly"
        )
    mesh = _object(images, source_art)
    facing = props.get("Facing", "S")
    if facing not in GRID_CELLS:
        raise ValueError(f"Unsupported boss desk facing: {facing}")
    grid_props = dict(props, _GridCells=GRID_CELLS[facing])
    return (
        orient(mesh, grid_props),
        "Two-cell carved wood executive desk with source-matched accessories and cell-owned geometry",
    )
