"""Closed plated shelves built from the source frame and tray landmarks."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

from .source import verify_crop

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_steel_shelves_"

GOODS = ("cathaya_furniture_01_", 0, 6, "goods", 0)
GUN = tuple(("cathaya_furniture_01_", i, 4, "frame", 80) for i in (80, 84, 96, 100))
STORAGE = tuple(
    ("cathaya_furniture_04_", i, 4, plan, canonical)
    for i, plan, canonical in (
        (0, "three", 0),
        (4, "three", 4),
        (16, "two", 16),
        (20, "three", 4),
        (32, "two", 32),
        (36, "three", 4),
    )
)
TILES = {
    prefix + str(start + index): (prefix, start, count, plan, canonical, index)
    for prefix, start, count, plan, canonical in (GOODS, *GUN, *STORAGE)
    for index in range(count)
}
NAMES = tuple(TILES)


def plate(m, x, y, height):
    """Slotted upright with continuous side rails and solid hole walls."""
    key = PREFIX + "post"
    xcuts = (x - 0.052, x - 0.027, x + 0.018, x + 0.042)
    y0, y1 = y - 0.013, y + 0.013
    slots = [(height - 0.15 - 0.179 * i, height - 0.069 - 0.179 * i) for i in range(11)]
    slots = [(z0, z1) for z0, z1 in slots if z0 > 0.040]
    zs = sorted([0, height, *(z for pair in slots for z in pair)])
    cells = {
        (i, j)
        for i in range(3)
        for j in range(len(zs) - 1)
        if i != 1 or (zs[j], zs[j + 1]) not in slots
    }
    for i, j in sorted(cells):
        a, b = xcuts[i : i + 2]
        lo, hi = zs[j : j + 2]
        p = (
            (a, y0, lo),
            (b, y0, lo),
            (b, y1, lo),
            (a, y1, lo),
            (a, y0, hi),
            (b, y0, hi),
            (b, y1, hi),
            (a, y1, hi),
        )
        for neighbor, vertices in (
            ((i, j - 1), (3, 2, 1, 0)),
            ((i, j + 1), (4, 5, 6, 7)),
            (None, (0, 1, 5, 4)),
            (None, (3, 7, 6, 2)),
            ((i - 1, j), (0, 4, 7, 3)),
            ((i + 1, j), (1, 2, 6, 5)),
        ):
            if neighbor not in cells:
                m.face([p[k] for k in vertices], key)


def rack(plan):
    m = Mesh()
    left, right, rear, front = -0.447, 1.323, -0.272, 0.371
    tiers = (0.071, 0.827, 1.600)
    height = 2.009
    if plan == "goods":
        left, right, rear, front = -0.348, 2.299, -0.305, 0.335
    elif plan == "frame":
        left, right, rear, front = -0.364, 1.428, -0.308, 0.338
        tiers = (0.077, 1.405)
    elif plan == "two":
        tiers = (tiers[0], tiers[-1])
    for x in (left, right):
        short_end = x == left
        for y in (rear, front):
            post_x = x + (0.059 if short_end else (0.006 if y == rear else -0.021))
            post_height = height + (0.026 if y == rear else -0.010)
            plate(m, post_x, y, post_height)
        if plan == "frame":
            spans = [(tiers[0], tiers[-1])]
        elif plan == "two":
            spans = [(tiers[0], 0.827), (0.827, tiers[-1])]
        else:
            spans = list(zip(tiers, tiers[1:]))
        for bottom, top in spans:
            m.segment(
                (x + (0.052 if short_end else -0.012), front - 0.008, bottom - 0.018),
                (x + (0.056 if short_end else 0.010), rear + 0.008, top - 0.026),
                0.024 if plan == "frame" else 0.021,
                PREFIX + "brace",
                5,
            )
    for index, z in enumerate(tiers):
        if plan != "frame" or index == 0:
            m.box(
                left - 0.025,
                right + 0.032,
                rear - 0.017,
                front + 0.018,
                z - 0.043,
                z,
                PREFIX + "tray",
            )
        else:
            m.box(
                left - 0.018,
                right + 0.031,
                rear - 0.018,
                rear + 0.037,
                z - 0.061,
                z,
                PREFIX + "rail",
            )
        for x in (left + 0.042, right - 0.003):
            m.box(
                x - 0.023,
                x + 0.023,
                rear - 0.006,
                front + 0.006,
                z - 0.057,
                z - 0.013,
                PREFIX + "rail",
            )
    return m


def flipped(mesh, dx, dy):
    result = Mesh()
    for points, key, uv in mesh.faces:
        result.face([(y + dx, x + dy, z) for x, y, z in points[::-1]], key, uv[::-1])
    return result


def canvas_for(source_art, members, facing, gx, gy):
    result = Image.new("RGBA", (128, 256))
    for cell, name in enumerate(members):
        if name not in source_art:
            raise ValueError(f"Exact Cathaya shelf section is required: {name}")
        values, image = source_art[name]
        verify_crop(name, values, image)
        x, y = (cell - gx, -gy) if facing == "S" else (-gx, cell - gy)
        result.alpha_composite(
            image, (values[4] + 64 * (x - y), values[5] + 32 * (x + y))
        )
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in TILES:
        return None
    prefix, start, count, plan, canonical, index = TILES[name]
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    m = rack(plan)
    if facing == "E":
        dx, dy = (-0.029, 0.026) if plan in {"three", "two"} else (0.008, -0.008)
        m = flipped(m, dx, dy)
    length = count // 2
    if facing == "S":
        members = [prefix + str(start + length + i) for i in range(length)]
        cells = [(i, 0) for i in range(length)]
    else:
        members = [prefix + str(start + i) for i in reversed(range(length))]
        cells = [(0, i) for i in range(length)]
    m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
    for key, rgb in (
        ("post", (57, 55, 60)),
        ("brace", (56, 55, 57)),
        ("rail", (66, 63, 69)),
        ("tray", (88, 88, 102)),
    ):
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    field = canvas_for(source_art, members, facing, gx, gy)
    paint_observed_faces(
        m,
        prefix + str(canonical + index),
        (0, 0, 128, 256, 0, 0, 128, 256),
        field,
        images,
    )
    if plan == "frame":
        label = "Full-width perforated steel display frame with open upper rails and a formed bottom shelf"
    else:
        label = "Joined formed steel trays on perforated posts with open slots and grounded end braces"
    return m, label
