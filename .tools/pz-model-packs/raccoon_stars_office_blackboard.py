"""Source-fitted two-cell Stars office notice board."""

import math

from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon


OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd5_{index}" for index in range(122, 126)}
PREFIX = "stars_office_blackboard_"
K = 78.383666
SOUTH_Y = -0.47
BACK_Y = -0.50
FRONT_DEPTH = -0.47
_CACHE = {}


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("Board source mask does not form a surface")
    lower = []
    for point in points:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def _offset_hull(points, distance=0.5):
    shifted = []
    for index, point in enumerate(points):
        before = points[index - 1]
        after = points[(index + 1) % len(points)]
        incoming = (point[0] - before[0], point[1] - before[1])
        outgoing = (after[0] - point[0], after[1] - point[1])
        in_length = math.hypot(*incoming)
        out_length = math.hypot(*outgoing)
        n1 = (incoming[1] / in_length, -incoming[0] / in_length)
        n2 = (outgoing[1] / out_length, -outgoing[0] / out_length)
        p1 = (point[0] + distance * n1[0], point[1] + distance * n1[1])
        p2 = (point[0] + distance * n2[0], point[1] + distance * n2[1])
        den = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
        if abs(den) < 1e-9:
            shifted.append((point[0] + distance * n1[0], point[1] + distance * n1[1]))
            continue
        delta = (p2[0] - p1[0], p2[1] - p1[1])
        t = (delta[0] * outgoing[1] - delta[1] * outgoing[0]) / den
        shifted.append((p1[0] + t * incoming[0], p1[1] + t * incoming[1]))
    return shifted


def _source_sheet(source_art, facing):
    ids = (
        ("shisan_rpd5_122", "shisan_rpd5_123")
        if facing == "S"
        else (
            "shisan_rpd5_125",
            "shisan_rpd5_124",
        )
    )
    sheet = Image.new("RGBA", (280, 310), (0, 0, 0, 0))
    for name in ids:
        values, image = source_art[name]
        gx, gy = map(int, _PROPERTIES[name]["SpriteGridPos"].split(","))
        sheet.alpha_composite(
            image,
            (80 + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy)),
        )
    bbox = sheet.getbbox()
    if not bbox:
        raise ValueError(f"{facing} facing has no visible source artwork")
    padding = 2
    crop_box = (
        max(0, bbox[0] - padding),
        max(0, bbox[1] - padding),
        min(sheet.width, bbox[2] + padding),
        min(sheet.height, bbox[3] + padding),
    )
    crop = sheet.crop(crop_box)
    light = 0.79 if facing == "S" else 0.755
    # Compensate for the fixed offline renderer's face light so the source art
    # keeps its observed colors in the serialized-front comparison.
    pixels = crop.load()
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = pixels[x, y]
            if a:
                pixels[x, y] = (
                    min(255, round(r / light)),
                    min(255, round(g / light)),
                    min(255, round(b / light)),
                    a,
                )
    return sheet, crop, crop_box


_PROPERTIES = {}


def _sample_color(sheet, predicate, fallback):
    chosen = []
    pixels = sheet.load()
    for y in range(sheet.height):
        for x in range(sheet.width):
            color = pixels[x, y]
            if color[3] > 200 and predicate(color):
                chosen.append(color[:3])
    if not chosen:
        return fallback
    return tuple(
        sorted(color[channel] for color in chosen)[len(chosen) // 2]
        for channel in range(3)
    )


def _prepare(images, source_art, props_by_name):
    required = {
        PREFIX + "S_print",
        PREFIX + "E_print",
        PREFIX + "back",
        PREFIX + "edge",
    }
    if required <= set(images) and "outlines" in _CACHE:
        return
    if source_art is None or not NAMES <= set(source_art):
        raise ValueError("All four original blackboard source sections are required")
    _PROPERTIES.update(props_by_name)
    sheets = {}
    crops = {}
    boxes = {}
    for facing in ("S", "E"):
        sheet, crop, box = _source_sheet(source_art, facing)
        sheets[facing] = sheet
        crops[facing] = crop
        boxes[facing] = box
        images[PREFIX + facing + "_print"] = crop

    wood = _sample_color(
        sheets["S"],
        lambda c: c[0] > 45 and c[0] > c[1] * 1.2 and c[1] > c[2] * 1.1,
        (91, 48, 28),
    )
    metal = _sample_color(
        sheets["S"],
        lambda c: max(c[:3]) - min(c[:3]) < 28 and min(c[:3]) > 65,
        (132, 137, 132),
    )
    images[PREFIX + "back"] = Image.new("RGBA", (16, 16), wood + (255,))
    images[PREFIX + "edge"] = Image.new("RGBA", (16, 16), metal + (255,))

    outlines = {}
    for facing, sheet in sheets.items():
        points = [
            (x + 0.5, y + 0.5)
            for y in range(sheet.height)
            for x in range(sheet.width)
            if sheet.getpixel((x, y))[3] > 0
        ]
        hull = _offset_hull(_convex_hull(points))
        outline = []
        for sx, sy in hull:
            if facing == "S":
                x = (sx - 144) / 64 + SOUTH_Y
                z = (224 + 32 * (x + SOUTH_Y) - sy) / K
            else:
                x = (sx - 49.92) / 64
                z = (240.96 - 32 * x - sy) / K
            outline.append((x, z))
        area = sum(
            outline[i][0] * outline[(i + 1) % len(outline)][1]
            - outline[(i + 1) % len(outline)][0] * outline[i][1]
            for i in range(len(outline))
        )
        if area < 0:
            outline.reverse()
        outlines[facing] = outline
    _CACHE["outlines"] = outlines
    splits = {}
    for facing, left_name, right_name, invert in (
        ("S", "shisan_rpd5_122", "shisan_rpd5_123", False),
        ("E", "shisan_rpd5_124", "shisan_rpd5_125", True),
    ):
        left_values, left_image = source_art[left_name]
        right_values, _ = source_art[right_name]
        left_grid = tuple(
            map(int, props_by_name[left_name]["SpriteGridPos"].split(","))
        )
        right_grid = tuple(
            map(int, props_by_name[right_name]["SpriteGridPos"].split(","))
        )
        left_start = 80 + left_values[4] + 64 * (left_grid[0] - left_grid[1])
        left_end = left_start + left_image.width
        right_start = 80 + right_values[4] + 64 * (right_grid[0] - right_grid[1])
        if left_end != right_start:
            raise ValueError(
                f"{facing} source sections have a gap or overlap at their join"
            )
        canonical_x = (left_end - (49.92 if facing == "E" else 144)) / 64
        splits[facing] = 1 - canonical_x if invert else canonical_x + SOUTH_Y
    _CACHE["splits"] = splits
    _CACHE["sheets"] = sheets
    _CACHE["crops"] = crops
    _CACHE["boxes"] = boxes
    _CACHE["colors"] = {"back": wood, "edge": metal}


def _project(point, facing):
    x, y, z = point
    return 80 + 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def _uv(point, facing):
    px, py = _project(point, facing)
    left, top, right, bottom = _CACHE["boxes"][facing]
    return (
        (px - left - 0.5) / max(right - left - 1, 1),
        (py - top - 0.5) / max(bottom - top - 1, 1),
    )


def _orient(point, facing):
    x, z = point
    if facing == "S":
        return (x, FRONT_DEPTH, z)
    # Rotate the south wall plane 90 degrees clockwise around the assembly
    # center; grid order reverses in E-facing world coordinates.
    return (FRONT_DEPTH, 1 - x, z)


def _whole_mesh(facing):
    outline = _CACHE["outlines"][facing]
    front = [_orient(point, facing) for point in outline]
    if facing == "S":
        back = [(p[0], BACK_Y, p[2]) for p in front]
    else:
        back = [(BACK_Y, p[1], p[2]) for p in front]
    mesh = Mesh()
    front_key = PREFIX + facing + "_print"
    mesh.face(front[::-1], front_key, [_uv(p, facing) for p in front[::-1]])
    mesh.face(back, PREFIX + "back")
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face(
            [front[i], front[j], back[j], back[i]],
            PREFIX + "edge",
        )
    return mesh


def _clip(mesh, facing, low):
    result = Mesh()
    split = _CACHE["splits"][facing]
    for points, material, uvs in mesh.faces:
        vertices = list(zip(points, uvs))
        if facing == "S":
            clipped = clip_polygon(vertices, 1, 0, split) if low else []
            if not low:
                clipped = clip_polygon(vertices, -1, 0, -split)
        else:
            if low:
                clipped = clip_polygon(vertices, 0, 1, split)
            else:
                clipped = clip_polygon(vertices, 0, -1, -split)
        clipped = clean_polygon(clipped)
        if len(clipped) >= 3:
            result.face([p for p, uv in clipped], material, [uv for p, uv in clipped])
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if name not in _PROPERTIES:
        # The exact audited pair locations are stable and checked in coverage.
        _PROPERTIES.update(
            {
                "shisan_rpd5_122": {"SpriteGridPos": "0,0"},
                "shisan_rpd5_123": {"SpriteGridPos": "1,0"},
                "shisan_rpd5_124": {"SpriteGridPos": "0,1"},
                "shisan_rpd5_125": {"SpriteGridPos": "0,0"},
            }
        )
    _prepare(images, source_art, _PROPERTIES)
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    # Source E grid positions are world-oriented: its first canonical half is
    # shisan_rpd5_124 at gy=1 and its second is shisan_rpd5_125 at gy=0.
    low = (gx == 0) if facing == "S" else (gy == 0)
    whole = _whole_mesh(facing)
    part = _clip(whole, facing, low)
    local = Mesh()
    local.faces = [
        ([(p[0] - gx, p[1] - gy, p[2]) for p in points], material, uv)
        for points, material, uv in part.faces
    ]
    return (
        local,
        "Two-cell wall-mounted Stars office notice board with a source-fitted printed face, closed thin backing shell and exclusive cell sections.",
    )
