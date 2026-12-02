"""Pallet cargo and the crane sections placed in Cathaya's junkyard."""

import math
import random
from itertools import pairwise
from pathlib import Path
from statistics import median

from community_industrial_crate import make as closed_crate
from model_geometry import Mesh
from PIL import Image, ImageDraw
from raccoon_reception_room_sundries import tube
from source_assets import tiledefs

OWNER = "UnofficialMappersCommunityTilePack"
CARGO = {
    **{
        f"industry_ddd_01_{i}": i for i in (0, 1, 4, 5, 6, 7, 8, 10, 52, 53, 54, 55, 57)
    },
    "industry_ddd_02_40": 40,
}
CRANE = {f"rus_industry_crane_ddd_01_{i}": i for i in (12, 13, 16, 17, 18, 19, 24, 25)}
NAMES = CARGO.keys() | CRANE.keys()
CRATE_BASE = "industry_ddd_01_9"
LEVEL = math.sqrt(6)
PREFIX = "community_cathaya_industrial_"


def catalogue_entries(report, owner):
    if owner != OWNER:
        return {}
    entries = {}
    for entry in report["tilefiles"]:
        if entry["mod"] != owner:
            continue
        source = Path(entry["path"])
        for name, props in tiledefs(source).items():
            if name in NAMES:
                entries[name] = {
                    "owner": owner,
                    "properties": props,
                    "tiledef": str(source),
                }
    if entries.keys() != NAMES:
        raise ValueError(
            f"Missing Cathaya industrial definitions: {NAMES - entries.keys()}"
        )
    return entries


def finish(images, label, color, grain=0):
    key = PREFIX + label
    if key not in images:
        rng = random.Random(key)
        tex = Image.new("RGBA", (32, 16) if grain else (4, 4))
        variation = [rng.randrange(-grain, grain + 1) for _ in range(tex.height)]
        tex.putdata(
            [
                tuple(
                    max(0, min(255, c + variation[y] + rng.randrange(-2, 3)))
                    for c in color
                )
                + (255,)
                for y in range(tex.height)
                for x in range(tex.width)
            ]
        )
        images[key] = tex
    return key


def source_color(image, x0, y0, x1, y1, fallback):
    w, h = image.size
    crop = image.convert("RGBA").crop(
        (round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h))
    )
    pixels = [p[:3] for p in crop.getdata() if p[3] >= 192]
    if not pixels:
        return fallback
    return tuple(round(median(channel)) for channel in zip(*pixels))


def board(mesh, x0, x1, y0, y1, z0, z1, material):
    """Align wood grain along the longest horizontal axis."""
    first = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, material)
    long_axis = 0 if x1 - x0 > y1 - y0 else 1
    for i in range(first, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        spans = [
            (min(p[j] for p in points), max(p[j] for p in points)) for j in range(3)
        ]
        active = [j for j, (a, b) in enumerate(spans) if a != b]
        if long_axis in active:
            active.remove(long_axis)
            active.insert(0, long_axis)
        mesh.faces[i] = (
            points,
            key,
            [
                tuple(
                    (p[j] - spans[j][0]) / (spans[j][1] - spans[j][0]) for j in active
                )
                for p in points
            ],
        )


def pallet(mesh, z, height, material, dark):
    half, front, back = 0.474, -0.487, 0.476
    plank = height * 0.27
    for y in (-0.353, 0, 0.353):
        board(
            mesh,
            -half + 0.014,
            half - 0.012,
            y - 0.054,
            y + 0.054,
            z,
            z + height - plank + 0.003,
            dark,
        )
    for row in range(5):
        x = -half + row * (2 * half / 5)
        board(mesh, x, x + 0.177, front, back, z + height - plank, z + height, material)


def drum(mesh, index, image, images, wood, dark):
    base = 0.151
    pallet(mesh, 0, base, wood, dark)
    tint = source_color(image, 0.43, 0.37, 0.66, 0.62, (111, 96, 66))
    cap = source_color(image, 0.44, 0.04, 0.68, 0.24, (115, 117, 110))
    albedo = tuple(min(255, round(c * 1.16)) for c in tint)
    if index == 4:
        albedo = (129, 83, 45)
    body = finish(images, f"drum{index}", albedo, 7)
    if index == 4:
        draw = ImageDraw.Draw(images[body])
        for x in range(0, 32, 5):
            draw.line((x, 0, x, 15), fill=(93, 60, 33, 255))

    top = finish(images, f"drum_top{index}", cap, 4)
    band = finish(
        images,
        f"drum_rim{index}",
        (55, 61, 58) if index == 4 else tuple(round(v * 0.74) for v in tint),
    )
    height = 0.812 if index == 4 else 0.783
    r = 0.323
    cx, cy = -0.005, -0.008
    # One lathed shell owns the rolled rings and cap so they cannot Z-fight.
    profile = [
        (0, 0.960, band),
        (0.025, 1.015, body),
        (0.34, 0.994, band),
        (0.36, 1.025, band),
        (0.41, 1.025, body),
        (0.43, 1.0, body),
        (0.71, 0.981, band),
        (0.73, 1.015, band),
        (0.78, 1.015, body),
        (0.81, 0.985, body),
        (0.959, 0.985, band),
        (0.973, 1.021, band),
        (1, 1.018, band),
        (1, 0.927, band),
        (0.982, 0.914, top),
    ]
    sides = 20
    rings = [
        [
            (
                cx + r * m * math.cos(j * math.tau / sides),
                cy + r * m * math.sin(j * math.tau / sides),
                base - 0.004 + z * height,
            )
            for j in range(sides)
        ]
        for z, m, _ in profile
    ]
    mesh.face(rings[0][::-1], band)
    for level, (a, b) in enumerate(pairwise(rings)):
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face(
                [a[j], a[k], b[k], b[j]],
                profile[level][2],
                [(j / sides, 1), (k / sides, 1), (k / sides, 0), (j / sides, 0)],
            )
    mesh.face(rings[-1], top)
    z = base - 0.004 + 0.982 * height
    mesh.frustum(cx + 0.16, cy + 0.106, z - 0.003, 0.029, 0.027, 0.016, band, 10)
    if index == 4:
        for x in (-0.12, 0.095):
            board(mesh, x, x + 0.007, -0.227, 0.258, z - 0.003, z + 0.002, dark)


def open_bin(mesh, x, y, z, width, height, body, rim):
    r, wall = width / 2, 0.025
    foot = r - 0.022
    mesh.box(x - foot, x + foot, y - foot, y + foot, z, z + 0.044, body)
    for sign in (-1, 1):
        a, b = sorted((sign * (r - wall), sign * r))
        mesh.box(x + a, x + b, y - r + 0.001, y + r - 0.001, z + 0.04, z + height, body)
        mesh.box(
            x - r + wall - 0.003,
            x + r - wall + 0.003,
            y + a,
            y + b,
            z + 0.039,
            z + height - 0.001,
            body,
        )
        a, b = sorted((sign * (r - 0.041), sign * (r + 0.006)))
        mesh.box(
            x + a,
            x + b,
            y - r - 0.004,
            y + r + 0.004,
            z + height - 0.027,
            z + height + 0.006,
            rim,
        )
        mesh.box(
            x - r + 0.029,
            x + r - 0.029,
            y + a,
            y + b,
            z + height - 0.028,
            z + height + 0.005,
            rim,
        )


def bins(mesh, index, images, wood, dark):
    levels = {
        40: ((0, 0, ("brown", "brown")),),
        52: (
            (0.308, -0.196, ("red", "green", "red", "brown")),
            (0.26, 0.207, ("blue", "blue")),
            (-0.116, 0.219, ("green", "blue")),
        ),
        57: (
            (-0.20, 0.215, ("green", "green", "green")),
            (0.21, -0.200, ("brown", "brown")),
            (0.21, 0.215, ("brown",)),
            (-0.20, -0.200, ("brown",)),
        ),
    }
    base, width, h = {
        40: (0, 0.837, 0.539),
        52: (0, 0.337, 0.362),
        57: (0.151, 0.371, 0.348),
    }[index]
    if base:
        pallet(mesh, 0, base, wood, dark)
    colors = {
        "brown": (114, 79, 52),
        "green": (75, 98, 62),
        "red": (127, 85, 78),
        "blue": (70, 97, 111),
    }
    for x, y, layers in levels[index]:
        for layer, color in enumerate(layers):
            material = finish(
                images, f"bin_{index}_{color}", colors[color], 8 if index == 40 else 3
            )
            rim = finish(
                images, f"bin_{color}_rim", tuple(v + 13 for v in colors[color])
            )
            bottom = base + layer * (h + 0.001) - 0.001 * bool(base)
            open_bin(mesh, x, y, bottom, width, h, material, rim)
            r = width / 2
            for sign in (-1, 1):
                x0, x1 = sorted((x + sign * (r - 0.003), x + sign * (r + 0.004)))
                y0, y1 = sorted((y + sign * (r - 0.003), y + sign * (r + 0.004)))
                for offset in (-0.26 * width, 0.26 * width):
                    mesh.box(
                        x0,
                        x1,
                        y + offset - 0.012,
                        y + offset + 0.012,
                        bottom + 0.042,
                        bottom + h - 0.019,
                        rim,
                    )
                    mesh.box(
                        x + offset - 0.012,
                        x + offset + 0.012,
                        y0,
                        y1,
                        bottom + 0.042,
                        bottom + h - 0.019,
                        rim,
                    )


def cartons(mesh, index, image, images, wood, dark):
    z = 0.149
    pallet(mesh, 0, z, wood, dark)
    kraft = finish(
        images,
        f"carton{index}",
        source_color(image, 0.41, 0.38, 0.65, 0.62, (159, 144, 112)),
        3,
    )
    tape = finish(images, "tape", (173, 153, 111))
    label = finish(images, "paper_label", (185, 183, 169))
    grid = {
        53: (
            (0, 0, 1),
            (1, 0, 1),
            (2, 0, 1),
            (0, 1, 2),
            (1, 1, 1),
            (2, 1, 1),
            (0, 2, 1),
            (1, 2, 1),
        ),
        54: (
            (0, 0, 1),
            (1, 0, 1),
            (2, 0, 1),
            (0, 1, 2),
            (1, 1, 1),
            (2, 1, 1),
            (0, 2, 1),
            (1, 2, 1),
            (2, 2, 1),
        ),
        55: tuple((x, y, 3) for x in range(3) for y in range(3)),
    }
    h = 0.222 if index == 55 else (0.264 if index == 53 else 0.205)
    for col, row, count in grid[index]:
        x, y = -0.433 + col * 0.294, -0.439 + row * 0.294
        for floor in range(count):
            low = z - 0.003 + floor * h
            top = low + h + 0.001
            mesh.box(x, x + 0.278, y, y + 0.278, low, top, kraft)
            mesh.box(
                x + 0.129,
                x + 0.160,
                y + 0.003,
                y + 0.274,
                top - 0.002,
                top + 0.003,
                tape,
            )
            mesh.box(
                x + 0.084,
                x + 0.235,
                y + 0.277,
                y + 0.281,
                low + 0.055,
                low + 0.119,
                label,
            )
            mesh.box(
                x + 0.277,
                x + 0.281,
                y + 0.086,
                y + 0.241,
                low + 0.056,
                low + 0.118,
                label,
            )


def lifted_crate(props, images, source_art):
    if props.get("StackReplaceTileOffset") != "-1":
        raise ValueError("Upper crate no longer resolves to the base crate")
    values, art = source_art[CRATE_BASE]
    base = {"Surface": "32", "IsTable": ""}
    mesh, _ = closed_crate(OWNER, CRATE_BASE, base, values, art, images, source_art)
    return mesh


def steel_beam(mesh, x, y, end, z, steel, edge):
    lo, hi = sorted((x, end))
    mesh.box(lo, hi, y - 0.063, y + 0.063, z - 0.026, z + 0.03, steel)
    for low, high in ((z - 0.05, z - 0.025), (z + 0.029, z + 0.048)):
        mesh.box(lo + 0.001, hi - 0.001, y - 0.112, y + 0.112, low, high, edge)


def crane_column(mesh, index, steel, edge, dark):
    x = 0.454 if index in (16, 18) else -0.318
    y = 0.445 if index in (16, 17) else -0.318
    mesh.box(x - 0.112, x + 0.112, y - 0.085, y + 0.085, 0, LEVEL, steel)
    for side in (-1, 1):
        a, b = sorted((side * 0.077, side * 0.096))
        mesh.box(x - 0.146, x + 0.146, y + a, y + b, 0.003, LEVEL - 0.003, edge)
    for z in (0.26, 2.144):
        steel_beam(mesh, x, y, -0.5 if x > 0 else 0.5, z, steel, edge)
        mesh.box(
            x - 0.141, x + 0.144, y - 0.098, y + 0.099, z - 0.085, z + 0.090, steel
        )
        for offset in (-0.08, 0, 0.08):
            mesh.box(
                x + offset - 0.009,
                x + offset + 0.009,
                y + 0.098,
                y + 0.105,
                z + 0.047,
                z + 0.063,
                dark,
            )
    braces = {
        16: [
            ((x, y - 0.030, 0.29), (x, -0.502, 1.335)),
            ((-0.501, y, 1.274), (x - 0.02, y, 0.28)),
        ],
        17: [
            ((x + 0.018, y, 2.14), (0.502, y, 1.274)),
            ((x, -0.502, 1.124), (x, y - 0.03, 2.14)),
        ],
        18: [((x, 0.502, 1.335), (x, y + 0.030, 2.15))],
        19: [((x, 0.502, 1.124), (x, y + 0.045, 0.29))],
    }
    for start, end in braces[index]:
        mesh.segment(start, end, 0.078 if index in (16, 19) else 0.077, steel, 4)
        lip = 0.057
        mesh.segment(
            (start[0] - lip, *start[1:]), (end[0] - lip, *end[1:]), 0.024, edge, 4
        )


def ladder(mesh, index, steel, edge):
    x = -0.425
    rear, front = -0.46, 0.026
    for y in (rear, front):
        mesh.box(x - 0.016, x + 0.016, y - 0.019, y + 0.019, 0, LEVEL, steel)
    for row in range(6):
        z = 0.13 + row * LEVEL / 6
        mesh.segment((x, rear - 0.006, z), (x, front + 0.006, z), 0.015, steel, 8)
    cx, cy, rad = -0.250, -0.160, 0.398
    angles = [math.radians(-120 + i * 20) for i in range(13)]
    heights = (1.14, 1.94) if index == 24 else (0.36, 1.14, 1.94)
    for z in heights:
        points = [(cx + rad * math.cos(a), cy + rad * math.sin(a), z) for a in angles]
        tube(mesh, points, 0.020, edge, 8)
        mesh.segment((x, rear, z), points[0], 0.017, edge, 6)
        mesh.segment((x, front, z), points[-1], 0.017, edge, 6)
    for angle in angles[1:-1:3]:
        px, py = cx + rad * math.cos(angle), cy + rad * math.sin(angle)
        mesh.box(
            px - 0.015, px + 0.015, py - 0.014, py + 0.014, 0.003, LEVEL - 0.003, steel
        )


def suspended_hook(mesh, index, dark, steel, images):
    x, y = -0.236, 0.235
    low = 0.238 if index == 12 else 0.737
    for offset in (-0.042, 0, 0.042):
        mesh.segment(
            (x + offset, y, LEVEL + 0.179), (x + offset, y, low), 0.013, dark, 8
        )
    if index == 12:
        return
    face = Image.new("RGBA", (48, 32))
    face.putdata(
        [
            (195, 143, 40, 255) if (x + y) % 12 < 5 else (43, 42, 38, 255)
            for y in range(32)
            for x in range(48)
        ]
    )
    key = PREFIX + "hazard_stripes"
    images[key] = face
    first = len(mesh.faces)
    mesh.box(x - 0.113, x + 0.113, y - 0.053, y + 0.056, 0.576, 0.772, dark)
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    for i in (first + 2, first + 3):
        points, _, _ = mesh.faces[i]
        mesh.faces[i] = (points, key, uv)
    mesh.segment((x, y, 0.583), (x, y, 0.476), 0.039, steel, 10)
    path = [
        (x + 0.008 + 0.081 * math.cos(a), y, 0.410 + 0.086 * math.sin(a))
        for a in [math.radians(75 + j * 35) for j in range(9)]
    ]
    tube(mesh, path, 0.024, steel, 8)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    mesh = Mesh()
    if name in CRANE:
        index = CRANE[name]
        steel = finish(images, "crane_steel", (114, 91, 61), 4)
        edge = finish(images, "crane_edges", (159, 127, 77), 3)
        dark = finish(images, "crane_cables", (32, 32, 28))
        if index in (12, 13):
            suspended_hook(mesh, index, dark, steel, images)
            return mesh, "Suspended crane ropes and physical hook block"
        if index in (24, 25):
            ladder(mesh, index, steel, edge)
            return (
                mesh,
                "Climbable crane ladder section with individual rungs and open cage",
            )
        crane_column(mesh, index, steel, edge, dark)
        return (
            mesh,
            "Floor-height crane column with steel flanges, beam connections and diagonal bracing",
        )

    index = CARGO[name]
    if index == 10:
        return lifted_crate(
            props, images, source_art
        ), "Wooden crate for the original stack replacement sprite"
    wood = finish(images, "pallet_planks", (126, 96, 61), 9)
    dark = finish(images, "pallet_runners", (91, 69, 45), 6)
    if index in (0, 1, 8):
        count = {0: 14, 1: 5, 8: 9}[index]
        pitch = {0: 2.092 / 14, 1: 0.788 / 5, 8: 1.348 / 9}[index]
        for row in range(count):
            pallet(mesh, row * pitch, pitch, wood, dark)
        return mesh, f"Stack of {count} slatted wooden pallets with open forklift slots"
    if index in (4, 5, 6, 7):
        drum(mesh, index, image, images, wood, dark)
        return mesh, "Palletized lathed drum with rolled bands, lid and bung"
    if index in (40, 52, 57):
        bins(mesh, index, images, wood, dark)
        return (
            mesh,
            "Stacked crates with individual hollow compartments and reinforced rims",
        )
    cartons(mesh, index, image, images, wood, dark)
    return (
        mesh,
        "Palletized cardboard boxes with separate carton seams, tape and labels",
    )
