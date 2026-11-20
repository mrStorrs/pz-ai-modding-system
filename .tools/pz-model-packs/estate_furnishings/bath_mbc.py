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
    # Square soap reservoirs sit on a thin brass-colored tray foot.
    mesh.box(x - 0.071, x + 0.071, y - 0.061, y + 0.061, z, z + 0.014, gold)
    mesh.box(x - 0.063, x + 0.063, y - 0.055, y + 0.055, z + 0.014, z + 0.115, dark)
    mesh.box(x - 0.067, x + 0.067, y - 0.059, y + 0.059, z + 0.110, z + 0.120, gold)
    mesh.box(
        x - 0.020, x + 0.020, y - 0.018, y + 0.018, z + 0.120, z + 0.205, porcelain
    )
    mesh.segment(
        (x + 0.005, y, z + 0.198), (x + 0.050, y, z + 0.198), 0.008, porcelain, 8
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

    # Three individually hollow paper rolls occupy the rear half of the tray.
    for x, y, height in (
        (-0.245, 0.045, 0.275),
        (-0.045, 0.105, 0.330),
        (0.155, 0.045, 0.275),
    ):
        hollow_roll(mesh, x, y, tray_top, 0.092, height, paper, core)

    # The two square dispensers are in front of the paper cluster.
    pump_bottle(mesh, -0.225, 0.145, tray_top, bottle_dark, gold, porcelain)
    pump_bottle(mesh, 0.085, 0.145, tray_top, bottle_dark, gold, porcelain)

    # A glazed turquoise reed pot occupies the free right corner.
    pot_x, pot_y = 0.100, -0.240
    hollow_pot(mesh, pot_x, pot_y, tray_top, teal, soil)
    stems = (
        (
            (pot_x - 0.020, pot_y + 0.020, tray_top + 0.045),
            (pot_x + 0.045, pot_y + 0.115, tray_top + 0.62),
            (pot_x + 0.080, pot_y + 0.200, tray_top + 0.66),
        ),
        (
            (pot_x + 0.030, pot_y - 0.030, tray_top + 0.045),
            (pot_x - 0.045, pot_y + 0.080, tray_top + 0.48),
            (pot_x - 0.080, pot_y + 0.120, tray_top + 0.52),
        ),
    )
    for start, bend, tip in stems:
        mesh.segment(start, bend, 0.007, reed, 7)
        mesh.segment(bend, tip, 0.006, reed, 7)
        mesh.ellipsoid(*tip, 0.012, 0.010, 0.018, reed_tip, 8, 4)

    # The four source sprites are two repeated views; their painted Facings do
    # not follow the usual cardinal turn table for this family.
    turns = {"S": 0, "N": 0, "E": 270, "W": 270}
    turn = turns.get(props.get("Facing"), 0)
    scaled = Mesh()
    for points, key, uv in mesh.faces:
        scaled.face([(x * 0.80, y * 0.80, z) for x, y, z in points], key, uv)
    fitted = scaled.transformed(turn)
    pixel_anchor = {
        "robin_furniture02_8": (-0.148, 0.023),
        "robin_furniture02_9": (0.008, -0.133),
        "robin_furniture02_10": (0.141, -0.016),
        "robin_furniture02_11": (-0.023, 0.148),
    }
    dx, dy = pixel_anchor[name]
    fitted = fitted.transformed(dx=dx, dy=dy)
    return (
        fitted,
        "Open wood organizer with three hollow rolls, two pump dispensers and supported leaning reeds; the facing-specific XY anchor is measured from the original source canvas and keeps the base on its tabletop surface.",
    )
