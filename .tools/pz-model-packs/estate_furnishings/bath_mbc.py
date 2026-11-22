"""Source-shaped four-facing bathroom tray and accessories."""

import math
import random

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_bath_mbc_"


def add_material(images, key, rgb, size=(32, 32), grain=False):
    name = PREFIX + key
    if name not in images:
        image = Image.new("RGBA", size)
        rng = random.Random(name)
        for y in range(size[1]):
            for x in range(size[0]):
                variation = rng.randrange(-5, 6) if grain else rng.randrange(-2, 3)
                image.putpixel(
                    (x, y),
                    tuple(max(0, min(255, channel + variation)) for channel in rgb)
                    + (255,),
                )
        images[name] = image
    return name


def ring(cx, cy, rx, ry, z, count=16, chamfer=0.0):
    if count == 8:
        points = [
            (-rx + chamfer, -ry),
            (rx - chamfer, -ry),
            (rx, -ry + chamfer),
            (rx, ry - chamfer),
            (rx - chamfer, ry),
            (-rx + chamfer, ry),
            (-rx, ry - chamfer),
            (-rx, -ry + chamfer),
        ]
        return [(cx + x, cy + y, z) for x, y in points]
    return [
        (
            cx + rx * math.cos(i * math.tau / count),
            cy + ry * math.sin(i * math.tau / count),
            z,
        )
        for i in range(count)
    ]


def connect(mesh, lower, upper, material_key, reverse=False):
    count = len(lower)
    for i in range(count):
        j = (i + 1) % count
        quad = [lower[i], lower[j], upper[j], upper[i]]
        mesh.face(quad[::-1] if reverse else quad, material_key)


def hollow_roll(mesh, x, y, z, radius, height, paper, core):
    n = 16
    outer_low = ring(x, y, radius, radius, z, n)
    outer_high = ring(x, y, radius, radius, z + height, n)
    inner_high = ring(x, y, radius * 0.40, radius * 0.40, z + height, n)
    inner_floor = ring(x, y, radius * 0.40, radius * 0.40, z + height - 0.10, n)
    connect(mesh, outer_low, outer_high, paper)
    connect(mesh, outer_high, inner_high, paper)
    connect(mesh, inner_high, inner_floor, core)
    mesh.face(outer_low[::-1], paper)
    mesh.face(inner_floor, core)


def hollow_pot(mesh, x, y, z, teal, dark):
    outer_low = ring(x, y, 0.062, 0.060, z, 8, 0.018)
    outer_high = ring(x, y, 0.073, 0.069, z + 0.105, 8, 0.020)
    inner_high = ring(x, y, 0.052, 0.048, z + 0.105, 8, 0.018)
    inner_floor = ring(x, y, 0.047, 0.043, z + 0.045, 8, 0.016)
    connect(mesh, outer_low, outer_high, teal)
    connect(mesh, outer_high, inner_high, teal)
    connect(mesh, inner_high, inner_floor, dark)
    mesh.face(outer_low[::-1], teal)
    mesh.face(inner_floor, dark)


def pump_bottle(mesh, x, y, z, dark, gold, porcelain):
    reservoir = [
        ring(x, y, 0.062, 0.055, z, 8, 0.011),
        ring(x, y, 0.069, 0.061, z + 0.013, 8, 0.013),
        ring(x, y, 0.063, 0.055, z + 0.037, 8, 0.011),
        ring(x, y, 0.065, 0.057, z + 0.115, 8, 0.013),
        ring(x, y, 0.056, 0.052, z + 0.145, 8, 0.011),
        ring(x, y, 0.027, 0.025, z + 0.158, 8, 0.005),
    ]
    mesh.face(reservoir[0][::-1], gold)
    for a, b, coating in zip(reservoir, reservoir[1:], (gold, gold, dark, dark, gold)):
        connect(mesh, a, b, coating)
    mesh.face(reservoir[-1], gold)
    mesh.segment((x, y, z + 0.155), (x, y, z + 0.224), 0.012, porcelain, 10)
    mesh.segment(
        (x - 0.005, y, z + 0.221), (x + 0.047, y, z + 0.234), 0.010, porcelain, 8
    )
    mesh.segment(
        (x + 0.045, y, z + 0.234), (x + 0.048, y, z + 0.220), 0.008, porcelain, 7
    )


def make_tray(mesh, base_z, wood_top, wood_side, inner):
    base_top, wall_top = base_z + 0.055, base_z + 0.100
    outer_bottom = ring(0, 0, 0.46, 0.30, base_z, 8, 0.025)
    outer_top = ring(0, 0, 0.46, 0.30, wall_top, 8, 0.025)
    inner_top = ring(0, 0, 0.415, 0.255, wall_top, 8, 0.020)
    inner_floor = ring(0, 0, 0.415, 0.255, base_top, 8, 0.020)
    connect(mesh, outer_bottom, outer_top, wood_side)
    connect(mesh, outer_top, inner_top, wood_top)
    connect(mesh, inner_top, inner_floor, wood_side)
    mesh.face(inner_floor, inner)
    mesh.face(outer_bottom[::-1], wood_side)
    return base_top


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {
        f"robin_furniture02_{i}" for i in range(8, 12)
    }:
        return None

    wood_top = add_material(images, "tray_top", (175, 138, 90), grain=True)
    wood_side = add_material(images, "tray_side", (139, 104, 63), grain=True)
    inner = add_material(images, "tray_inner", (115, 104, 85), grain=True)
    paper = add_material(images, "paper_roll", (220, 214, 210))
    core = add_material(images, "paper_core", (66, 59, 53))
    bottle_dark = add_material(images, "soap_dark", (78, 72, 65))
    gold = add_material(images, "soap_trim", (165, 125, 74))
    porcelain = add_material(images, "soap_pump", (202, 196, 191))
    teal = add_material(images, "pot_teal", (60, 127, 119))
    soil = add_material(images, "pot_soil", (54, 48, 41))
    reed = add_material(images, "reed_brown", (80, 38, 29))
    reed_tip = add_material(images, "reed_tip", (250, 220, 90))

    mesh = Mesh()
    # Surface=34 is the measured native tabletop placement height.
    base_z = float(props.get("Surface", 34)) / 96.0 * 2.4494896
    tray_top = make_tray(mesh, base_z, wood_top, wood_side, inner)

    index = int(name.rsplit("_", 1)[1])
    facing = props.get("Facing")
    turn = {"S": 0, "N": 0, "E": 270, "W": 270}.get(facing, 0)
    dx, dy = {
        8: (-0.148, 0.023),
        9: (0.008, -0.133),
        10: (0.141, -0.016),
        11: (-0.023, 0.148),
    }[index]
    scaled = Mesh()
    for points, key, uv in mesh.faces:
        scaled.face([(x * 0.80, y * 0.80, z) for x, y, z in points], key, uv)
    fitted = scaled.transformed(turn, dx=dx, dy=dy)

    layouts = {
        8: (
            ((52, 124), (64, 119), (74, 125)),
            ((45, 139), (54, 131)),
            (34, 134),
            ((39, 103), (44, 112)),
        ),
        9: (
            ((42, 125), (52, 119), (64, 124)),
            ((61, 131), (73, 140)),
            (79, 134),
            ((74, 103), (69, 111)),
        ),
        10: (
            ((89, 141), (91, 130), (102, 136)),
            ((41, 142), (53, 134)),
            (65, 154),
            ((70, 122), (64, 128)),
        ),
        11: (
            ((32, 136), (42, 130), (44, 142)),
            ((65, 134), (75, 142)),
            (59, 154),
            ((54, 123), (59, 129)),
        ),
    }
    rolls, pumps, pot, reeds = layouts[index]

    def place(uv, wanted, radius):
        u, v = uv
        diff = (u - 64) / 64
        depth = (v - 224 + 78.383666 * (tray_top + wanted)) / 32
        x, y = (depth + diff) / 2, (depth - diff) / 2
        half_x, half_y = (0.33, 0.204) if turn == 0 else (0.204, 0.33)
        low = max(dx - half_x + radius - x, dy - half_y + radius - y)
        high = min(dx + half_x - radius - x, dy + half_y - radius - y)
        if low <= high:
            shift = min(max(0, low), high)
            x, y, wanted = x + shift, y + shift, wanted + 64 * shift / 78.383666
        else:
            x = min(max(x, dx - half_x + radius), dx + half_x - radius)
            y = min(max(y, dy - half_y + radius), dy + half_y - radius)
            wanted = (224 + 32 * (x + y) - v) / 78.383666 - tray_top
        return x, y, max(wanted, 0.075)

    round_stock = {
        9: ((-0.229, 0.001), (-0.224, -0.155), (-0.066, -0.088)),
        10: ((0.247, -0.077), (0.133, -0.197), (0.275, -0.268)),
    }
    for i, (u, v) in enumerate(rolls):
        x, y, height = place((u, v), 0.287, 0.069)
        if index in round_stock:
            x, y = round_stock[index][i]
            height = (224 + 32 * (x + y) - v) / 78.383666 - tray_top
        hollow_roll(fitted, x, y, tray_top, 0.069, max(0.175, height), paper, core)
    for uv in pumps:
        x, y, _ = place(uv, 0.223, 0.062)
        pump_bottle(fitted, x, y, tray_top, bottle_dark, gold, porcelain)
    x, y, _ = place(pot, 0.105, 0.056)
    hollow_pot(fitted, x, y, tray_top, teal, soil)
    for i, (u, v) in enumerate(reeds):
        shift = 0.07 * (1 if i == 0 else -1)
        difference = (u - 64) / 64
        summation = x + y + shift
        tip = (
            (summation + difference) / 2,
            (summation - difference) / 2,
            (224 + 32 * summation - v) / 78.383666,
        )
        root = (x + i * 0.018, y - 0.008 * i, tray_top + 0.050)
        stem = (
            root[0] * 0.28 + tip[0] * 0.72,
            root[1] * 0.28 + tip[1] * 0.72,
            root[2] * 0.21 + tip[2] * 0.79,
        )
        fitted.segment(root, stem, 0.0067, reed, 7)
        fitted.segment(stem, tip, 0.0059, reed, 7)
        fitted.ellipsoid(*tip, 0.012, 0.010, 0.017, reed_tip, 7, 3)

    return (
        fitted,
        "Open wood organizer with three hollow rolls, two pump dispensers and supported leaning reeds; the facing-specific XY anchor is measured from the original source canvas and keeps the base on its tabletop surface.",
    )
