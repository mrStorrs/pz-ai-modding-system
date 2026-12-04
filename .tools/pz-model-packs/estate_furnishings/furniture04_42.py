"""Source-fitted low wood bed and plain mattress for Ro-Miku SPA-MB."""

import math

from PIL import Image

from estate_straight_bookcases import opaque_nearest_fill
from model_geometry import Mesh
from mesh_clip import partition


OWNER = "Estate 39"
NAMES = {f"robin_furniture04_{i}" for i in (42, 43, 44, 45)}
PREFIX = "estate_furniture04_42_"
K = 78.383666
X0, X1 = -0.352, 0.528
Y0, Y1 = -0.282, 1.418
Z_FABRIC, Z_BOTTOM = 0.661, 0.428
FRAME_X0, FRAME_X1 = X0 - 0.026, X1 + 0.026
FRAME_Y0, FRAME_Y1 = Y0 - 0.026, Y1 + 0.026
FRAME_Z0, FRAME_Z1 = 0.276, 0.434


def _whole_source(source_art, facing):
    names = (
        ("robin_furniture04_43", "robin_furniture04_42")
        if facing == "S"
        else (
            "robin_furniture04_44",
            "robin_furniture04_45",
        )
    )
    if facing == "S":
        positions = {names[0]: (0, 0), names[1]: (0, 1)}
    else:
        positions = {names[0]: (0, 0), names[1]: (1, 0)}
    offsets = {
        name: (64 * (g[0] - g[1]), 32 * (g[0] + g[1])) for name, g in positions.items()
    }
    left = min(x for x, _ in offsets.values())
    top = min(y for _, y in offsets.values())
    right = max(x + 128 for x, _ in offsets.values())
    bottom = max(y + 256 for _, y in offsets.values())
    canvas = Image.new("RGBA", (right - left, bottom - top))
    for name in names:
        values, image = source_art[name]
        dx, dy = offsets[name]
        canvas.alpha_composite(
            image.convert("RGBA"), (values[4] + dx - left, values[5] + dy - top)
        )
    return canvas


def _top_finish(source, facing):
    width, height = 64, 128
    texture = Image.new("RGBA", (width, height), (231, 229, 218, 255))
    src = source.load()
    for j in range(height):
        v = (j + 0.5) / height
        for i in range(width):
            u = (i + 0.5) / width
            x = X0 + u * (X1 - X0)
            y = Y0 + v * (Y1 - Y0)
            if facing == "E":
                world_x, world_y = y, -x + (X0 + X1)
                screen_x = 64 + 64 * (world_x - world_y)
            else:
                world_x, world_y = x, y
                screen_x = 128 + 64 * (world_x - world_y)
            screen_y = 224 + 32 * (world_x + world_y) - K * Z_FABRIC
            sx, sy = int(screen_x), int(screen_y)
            found = None
            for radius in range(0, 5):
                candidates = []
                for dy in range(-radius, radius + 1):
                    for dx in range(-radius, radius + 1):
                        if radius and max(abs(dx), abs(dy)) != radius:
                            continue
                        px, py = sx + dx, sy + dy
                        if 0 <= px < source.width and 0 <= py < source.height:
                            rgba = src[px, py]
                            if (
                                rgba[3] >= 128
                                and min(rgba[:3]) > 165
                                and max(rgba[:3]) - min(rgba[:3]) < 85
                            ):
                                candidates.append((dx * dx + dy * dy, rgba))
                if candidates:
                    found = min(candidates, key=lambda item: item[0])[1]
                    break
            if found:
                texture.putpixel((i, j), found)
    return texture


def _palette_texture(source, predicate, fallback, size=(16, 16), scale=1.0):
    pixels = [p for p in source.getdata() if p[3] >= 128 and predicate(p[:3])]
    if not pixels:
        return Image.new("RGBA", size, tuple(fallback) + (255,))
    median = tuple(sorted(p[k] for p in pixels)[len(pixels) // 2] for k in range(3))
    result = Image.new("RGBA", size)
    data = []
    for y in range(size[1]):
        for x in range(size[0]):
            grain = round(2.0 * math.sin(math.tau * y / max(1, size[1])))
            grain += round(1.0 * math.sin(math.tau * x / max(1, size[0])))
            data.append(
                tuple(
                    max(0, min(255, round(median[k] * scale) + grain)) for k in range(3)
                )
                + (255,)
            )
    result.putdata(data)
    return result


def _textures(images, source_art):
    for facing in ("S", "E"):
        top_key = PREFIX + "fabric_top_" + facing.lower()
        if top_key not in images:
            images[top_key] = _top_finish(_whole_source(source_art, facing), facing)
    side_key, wood_key, wood_top_key = (
        PREFIX + "fabric_side",
        PREFIX + "wood",
        PREFIX + "wood_top",
    )
    if side_key not in images or wood_key not in images or wood_top_key not in images:
        south = _whole_source(source_art, "S")
        east = _whole_source(source_art, "E")
        combined = Image.new(
            "RGBA", (south.width + east.width, max(south.height, east.height))
        )
        combined.alpha_composite(south, (0, 0))
        combined.alpha_composite(east, (south.width, 0))
        if side_key not in images:
            images[side_key] = _palette_texture(
                combined,
                lambda c: min(c) > 175 and max(c) - min(c) < 60,
                (211, 210, 202),
            )
        if wood_key not in images:
            images[wood_key] = _palette_texture(
                combined,
                lambda c: (
                    c[0] > 65
                    and c[0] > c[1] * 1.2
                    and c[1] > c[2] * 1.15
                    and c[2] < 110
                ),
                (121, 84, 48),
                (64, 16),
                1.22,
            )
        if wood_top_key not in images:
            images[wood_top_key] = _palette_texture(
                combined,
                lambda c: (
                    c[0] > 65
                    and c[0] > c[1] * 1.2
                    and c[1] > c[2] * 1.15
                    and c[2] < 110
                ),
                (121, 84, 48),
                (64, 16),
                1.34,
            )
    return {
        "top_s": PREFIX + "fabric_top_s",
        "top_e": PREFIX + "fabric_top_e",
        "side": side_key,
        "wood": wood_key,
        "wood_top": wood_top_key,
    }


def _face_uv(points, bounds):
    x0, x1, y0, y1, z0, z1 = bounds
    spans = (x1 - x0, y1 - y0, z1 - z0)
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    axis = max(range(3), key=lambda i: abs(normal[i]))
    axes = [i for i in range(3) if i != axis]
    return [
        (
            min(
                1,
                max(
                    0, (p[axes[0]] - (x0, y0, z0)[axes[0]]) / max(spans[axes[0]], 1e-8)
                ),
            ),
            min(
                1,
                max(
                    0, (p[axes[1]] - (x0, y0, z0)[axes[1]]) / max(spans[axes[1]], 1e-8)
                ),
            ),
        )
        for p in points
    ]


def _box(mesh, bounds, material, top_material=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for index in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[index]
        a = [points[1][i] - points[0][i] for i in range(3)]
        b = [points[2][i] - points[0][i] for i in range(3)]
        normal_z = a[0] * b[1] - a[1] * b[0]
        use = top_material if top_material and normal_z > 0.9 else key
        mesh.faces[index] = (points, use, _face_uv(points, bounds))


def _rounded_rect(x0, x1, y0, y1, radius):
    return [
        (x0 + radius, y0),
        (x1 - radius, y0),
        (x1, y0 + radius),
        (x1, y1 - radius),
        (x1 - radius, y1),
        (x0 + radius, y1),
        (x0, y1 - radius),
        (x0, y0 + radius),
    ]


def _mattress(mesh, top_key, side_key):
    bottom = _rounded_rect(X0, X1, Y0, Y1, 0.035)
    upper = _rounded_rect(X0 + 0.012, X1 - 0.012, Y0 + 0.012, Y1 - 0.012, 0.030)
    low_ring = [(x, y, Z_BOTTOM) for x, y in bottom]
    shoulder = [(x, y, Z_FABRIC - 0.024) for x, y in bottom]
    crown = [(x, y, Z_FABRIC) for x, y in upper]
    mesh.face(low_ring[::-1], side_key, [(0, 0)] * len(low_ring))
    for lower, upper_ring, key in (
        (low_ring, shoulder, side_key),
        (shoulder, crown, side_key),
    ):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            points = [lower[i], lower[j], upper_ring[j], upper_ring[i]]
            bounds = (X0, X1, Y0, Y1, Z_BOTTOM, Z_FABRIC)
            mesh.face(points, key, _face_uv(points, bounds))
    uv = [((x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0)) for x, y, z in crown]
    mesh.face(crown, top_key, uv)


def _leg(mesh, xc, yc, wood):
    z0, z1 = 0.0, FRAME_Z0 + 0.018
    wb, wt = 0.050, 0.062
    bottom = [
        (xc - wb / 2, yc - wb / 2, z0),
        (xc + wb / 2, yc - wb / 2, z0),
        (xc + wb / 2, yc + wb / 2, z0),
        (xc - wb / 2, yc + wb / 2, z0),
    ]
    top = [
        (xc - wt / 2, yc - wt / 2, z1),
        (xc + wt / 2, yc - wt / 2, z1),
        (xc + wt / 2, yc + wt / 2, z1),
        (xc - wt / 2, yc + wt / 2, z1),
    ]
    mesh.face(bottom[::-1], wood, [(0, 0), (0, 1), (1, 1), (1, 0)])
    mesh.face(top, wood, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        j = (i + 1) % 4
        points = [bottom[i], bottom[j], top[j], top[i]]
        bounds = (xc - wt / 2, xc + wt / 2, yc - wt / 2, yc + wt / 2, z0, z1)
        mesh.face(points, wood, _face_uv(points, bounds))


def _source_sides(mesh, images, source, facing):
    bounds = (
        ((FRAME_X0, FRAME_X1), (FRAME_Y0, FRAME_Y1))
        if facing == "S"
        else ((FRAME_Y0, FRAME_Y1), (X0 + X1 - FRAME_X1, X0 + X1 - FRAME_X0))
    )
    for index, (points, material, _) in enumerate(mesh.faces):
        heights = [p[2] for p in points]
        if max(heights) - min(heights) < 0.04:
            continue
        fabric = material.endswith("fabric_side")
        leg = max(heights) < FRAME_Z0 + 0.03
        region = "fabric" if fabric else "leg" if leg else "rail"
        axis = min(
            (0, 1), key=lambda a: max(p[a] for p in points) - min(p[a] for p in points)
        )
        along = 1 - axis
        low, high = bounds[along]
        inset = 0.026 if fabric else 0.0
        low += inset
        high -= inset
        near = bounds[axis][1] - inset
        if leg:
            near -= 0.01
        bottom, top = (
            (Z_BOTTOM, Z_FABRIC - 0.024)
            if fabric
            else (0, FRAME_Z0 + 0.018)
            if leg
            else (FRAME_Z0, FRAME_Z1)
        )
        key = PREFIX + f"{facing}_{region}_{axis}"
        if key not in images:
            width, height = (
                (8 if leg else round((high - low) * 72)),
                max(4, round((top - bottom) * 78)),
            )
            tile = Image.new("RGBA", (width, height))
            for row in range(height):
                margin = 0.035 if fabric else 0.026
                z = top - margin - (row + 0.5) / height * (top - bottom - 2 * margin)
                for col in range(width):
                    t = (col + 0.5) / width
                    distance = (
                        low + t * (high - low) if not leg else high - 0.062 + 0.055 * t
                    )
                    x, y = (near, distance) if axis == 0 else (distance, near)
                    sx = int((128 if facing == "S" else 64) + 64 * (x - y))
                    sy = int(224 + 32 * (x + y) - K * z)
                    red, green, blue, alpha = source.getpixel((sx, sy))
                    matches = (
                        max(red, green, blue) - min(red, green, blue) < 35
                        and min(red, green, blue) > 75
                        if fabric
                        else red > green + 8 and green > blue + 7
                    )
                    if alpha > 180 and matches:
                        tile.putpixel((col, row), (red, green, blue, 255))
            if not tile.getbbox():
                continue
            images[key] = opaque_nearest_fill(tile)
        if leg:
            low, high = min(p[along] for p in points), max(p[along] for p in points)
        uv = [
            (
                min(1, max(0, (p[along] - low) / (high - low))),
                min(1, max(0, (top - p[2]) / (top - bottom))),
            )
            for p in points
        ]
        mesh.faces[index] = (points, key, uv)


def _whole(images, source_art, facing):
    keys = _textures(images, source_art)
    m = Mesh()
    _mattress(m, keys["top_s"] if facing == "S" else keys["top_e"], keys["side"])
    rail = 0.072
    _box(
        m,
        (FRAME_X0, FRAME_X1, FRAME_Y0, FRAME_Y1, FRAME_Z0, FRAME_Z1),
        keys["wood"],
        keys["wood_top"],
    )
    for xc in (FRAME_X0 + rail / 2, FRAME_X1 - rail / 2):
        for yc in (FRAME_Y0 + rail / 2, FRAME_Y1 - rail / 2):
            _leg(m, xc, yc, keys["wood"])
    if facing == "E":
        m = m.transformed(degrees=-90, dy=X0 + X1)
    _source_sides(m, images, _whole_source(source_art, facing), facing)
    return m


def _close_section(section, facing, cell):
    axis = 1 if facing == "S" else 0
    cut = 0.5 - cell
    edges = {}
    for points, _, _ in section.faces:
        for start, end in zip(points, points[1:] + points[:1]):
            if start[axis] == end[axis] == cut:
                edges[end] = start
    while edges:
        start = next(iter(edges))
        profile = [start]
        point = edges.pop(start)
        while point != start:
            profile.append(point)
            point = edges.pop(point)
        region = "fabric" if max(p[2] for p in profile) > Z_BOTTOM + 0.05 else "rail"
        along = 1 - axis
        left, right = min(p[along] for p in profile), max(p[along] for p in profile)
        bottom, top = min(p[2] for p in profile), max(p[2] for p in profile)
        uv = [
            ((p[along] - left) / (right - left), (top - p[2]) / (top - bottom))
            for p in profile
        ]
        section.face(profile, PREFIX + f"{facing}_{region}_{axis}", uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("source art is required for fitted mattress/wood finishes")
    facing = props["Facing"]
    world = _whole(images, source_art, facing)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    local = world.transformed(dx=-gx, dy=-gy)
    cells = ((0, 0), (0, 1)) if facing == "S" else ((0, 0), (1, 0))
    section = partition(local, dict(props, _GridCells=cells))
    _close_section(section, facing, gx + gy)
    return (
        section,
        "Low four-leg wood bed platform with a plain rounded white mattress; no visible headboard or pillow",
    )
