"""Source-shaped four-facing bathroom tray and accessories."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_bath_mbc_"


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
        uv = [
            (i / count, 1),
            ((i + 1) / count, 1),
            ((i + 1) / count, 0),
            (i / count, 0),
        ]
        mesh.face(
            quad[::-1] if reverse else quad, material_key, uv[::-1] if reverse else uv
        )


def hollow_roll(mesh, x, y, z, radius, height, paper, core):
    n = 16
    outer_low = ring(x, y, radius, radius, z, n)
    outer_high = ring(x, y, radius, radius, z + height, n)
    inner_high = ring(x, y, radius * 0.40, radius * 0.40, z + height, n)
    inner_floor = ring(x, y, radius * 0.40, radius * 0.40, z, n)
    connect(mesh, outer_low, outer_high, paper)
    connect(mesh, outer_high, inner_high, paper)
    connect(mesh, inner_high, inner_floor, core)
    connect(mesh, inner_floor, outer_low, paper)


def hollow_pot(mesh, x, y, z, teal, dark):
    outer_low = ring(x, y, 0.062, 0.060, z, 8, 0.018)
    outer_high = ring(x, y, 0.073, 0.069, z + 0.105, 8, 0.020)
    inner_high = ring(x, y, 0.052, 0.048, z + 0.105, 8, 0.018)
    inner_floor = ring(x, y, 0.047, 0.043, z + 0.045, 8, 0.016)
    band = ring(x, y, 0.070, 0.066, z + 0.068, 8, 0.020)
    connect(mesh, outer_low, band, dark)
    connect(mesh, band, outer_high, teal)
    connect(mesh, outer_high, inner_high, teal)
    connect(mesh, inner_high, inner_floor, dark)
    mesh.face(outer_low[::-1], teal)
    mesh.face(inner_floor, dark)


def pump_bottle(mesh, x, y, z, dark, gold, porcelain, stem):
    reservoir = [
        ring(x, y, 0.062, 0.055, z, 8, 0.011),
        ring(x, y, 0.069, 0.061, z + 0.013, 8, 0.013),
        ring(x, y, 0.063, 0.055, z + 0.037, 8, 0.011),
        ring(x, y, 0.065, 0.057, z + 0.115, 8, 0.013),
        ring(x, y, 0.056, 0.052, z + 0.145, 8, 0.011),
        ring(x, y, 0.027, 0.025, z + 0.158, 8, 0.005),
    ]
    mesh.face(reservoir[0][::-1], gold)
    for a, b, coating in zip(
        reservoir, reservoir[1:], (porcelain, porcelain, porcelain, gold, dark)
    ):
        connect(mesh, a, b, coating)
    mesh.face(reservoir[-1], dark)
    mesh.segment((x, y, z + 0.155), (x, y, z + 0.224), 0.012, stem, 10)
    mesh.segment((x - 0.005, y, z + 0.221), (x + 0.047, y, z + 0.234), 0.010, stem, 8)
    mesh.segment((x + 0.045, y, z + 0.234), (x + 0.048, y, z + 0.220), 0.008, stem, 7)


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

    donor = Image.new("RGBA", (128, 256))
    coords, crop = source_art["robin_furniture02_9"]
    donor.alpha_composite(crop, tuple(coords[4:6]))

    def finish(label, box):
        key = PREFIX + label
        if key not in images:
            images[key] = donor.crop(box).convert("RGB").convert("RGBA")
        return key

    wood_top = finish("tray_top", (38, 141, 42, 143))
    wood_side = finish("tray_side", (42, 147, 47, 150))
    inner = finish("tray_inner", (40, 142, 44, 144))
    paper = finish("paper_roll", (47, 134, 54, 141))
    core = finish("paper_core", (49, 128, 54, 130))
    bottle_dark = finish("soap_dark", (64, 141, 68, 144))
    gold = finish("soap_trim", (78, 151, 82, 153))
    porcelain = finish("pump_steel", (64, 149, 68, 152))
    teal = finish("diffuser_band", (90, 142, 93, 144))
    soil = finish("diffuser_cap", (87, 136, 91, 139))
    reed = finish("reed", (90, 118, 91, 119))
    reed_tip = finish("reed_tip", (86, 105, 87, 106))

    mesh = Mesh()
    # Both placed organizers rest on the MB-CM counter at Surface=35.
    base_z = 70 / 78.383666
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

    # Coordinates fitted to the original four views with clearance between the containers.
    stock = {
        8: [
            (-0.2487, -0.0608),
            (-0.2326, -0.2318),
            (-0.061, -0.2158),
            (-0.0521, 0.2448),
            (-0.1074, 0.051),
            (-0.28, 0.126),
        ],
        9: [
            (-0.255, 0.004),
            (-0.255, -0.136),
            (-0.117, -0.1596),
            (-0.0524, -0.007),
            (0.1827, -0.007),
            (0.0117, -0.2264),
        ],
        10: [
            (0.278, -0.0846),
            (0.1382, -0.2709),
            (0.278, -0.2635),
            (0.015, 0.236),
            (0.015, 0.074),
            (0.2119, 0.1966),
        ],
        11: [
            (-0.2163, 0.2835),
            (-0.231, 0.111),
            (-0.0293, 0.2835),
            (0.0272, 0.022),
            (0.229, 0.0563),
            (0.1655, 0.2446),
        ],
    }[index]
    for x, y in stock[:3]:
        hollow_roll(fitted, x, y, tray_top, 0.067, 0.208, paper, core)
    for x, y in stock[3:5]:
        pump_bottle(
            fitted,
            x,
            y,
            tray_top,
            bottle_dark,
            gold,
            porcelain,
            finish("nozzle", (67, 134, 68, 136)),
        )
    x, y = stock[-1]
    hollow_pot(fitted, x, y, tray_top, teal, soil)
    reeds = {
        8: ((39, 103), (44, 112)),
        9: ((86, 104), (80, 112)),
        10: ((70, 122), (64, 128)),
        11: ((54, 123), (59, 129)),
    }[index]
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
