"""Estate 39 ASD command desk with separate displays and operator controls."""

import math
from itertools import pairwise

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from model_geometry import Mesh
from PIL import Image, ImageDraw
from raccoon_reception_room_sundries import tube

NAMES = {f"robin_furniture_light01_{i}" for i in range(16, 22)}
DECK = 0.92
PALETTE = {
    "frame": (69, 71, 68),
    "paint": (192, 190, 170),
    "drawer": (202, 213, 207),
    "teal": (51, 134, 126),
    "bezel": (43, 49, 49),
    "panel": (141, 135, 107),
    "light_panel": (176, 170, 132),
    "graphite": (81, 85, 89),
    "key": (197, 190, 157),
    "amber": (220, 154, 58),
    "red": (173, 78, 57),
    "blue": (87, 126, 178),
    "cyan": (82, 184, 180),
    "green": (113, 161, 91),
    "white": (216, 211, 187),
    "case": (107, 111, 72),
    "strap": (174, 154, 97),
    "cable": (43, 49, 44),
}

# Rectify only the visible display glass and the printed map. Hardware and
# occluding objects lie outside these crops.
PRINTS = {
    "tactical": ((83, 84), (116, 92), (113, 114), (81, 105)),
    "radar": ((130, 100), (151, 111), (146, 134), (124, 123)),
    "left_crt": ((76, 120), (88, 125), (83, 138), (69, 132)),
    "right_crt": ((184, 176), (201, 184), (194, 196), (178, 188)),
    "map": ((90, 165), (149, 194), (117, 208), (60, 181)),
}


def materials(images, artwork):
    mats = {
        label: "estate_asd_" + label
        for label in PALETTE.keys() | PRINTS.keys() | {"notes", "service"}
    }
    if mats["map"] in images:
        return mats
    for name, color in PALETTE.items():
        images[mats[name]] = Image.new("RGBA", (2, 2), (*color, 255))
    source = Image.new("RGBA", (256, 320), (40, 48, 46, 255))
    for i in range(3):
        data, tile = artwork[f"robin_furniture_light01_{19 + i}"]
        source.alpha_composite(tile, (data[4] + 64 * i, data[5] + 32 * i))
    surfaces = {
        "case": ((188, 261), (200, 267), (200, 279), (188, 273)),
        "service": ((60, 210), (84, 198), (84, 222), (60, 234)),
        "drawer": ((141, 248), (166, 260), (166, 266), (141, 254)),
        "paint": ((25, 164), (48, 175), (48, 179), (25, 168)),
    }
    images[mats["frame"]] = source.crop((61, 207, 74, 217))
    for label, (tl, tr, br, bl) in surfaces.items():
        images[mats[label]] = source.transform(
            (32, 24),
            Image.Transform.QUAD,
            (*tl, *bl, *br, *tr),
            Image.Resampling.BILINEAR,
        )
    for label, (tl, tr, br, bl) in PRINTS.items():
        size = (96, 48) if label == "map" else (48, 40)
        images[mats[label]] = source.transform(
            size, Image.Transform.QUAD, (*tl, *bl, *br, *tr), Image.Resampling.BILINEAR
        )
    paper = Image.new("RGBA", (40, 28), (222, 216, 190, 255))
    draw = ImageDraw.Draw(paper)
    draw.rectangle((4, 4, 23, 5), fill=(139, 68, 64))
    for row in (9, 12, 15, 18, 22):
        draw.line((5, row, 33 - row % 7, row), fill=(151, 145, 131))
    images[mats["notes"]] = paper
    return mats


def textured_top(mesh, x0, x1, y0, y1, z0, z1, body, print_face):
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, body)
    points, _, _ = mesh.faces[start + 1]
    mesh.faces[start + 1] = points, print_face, [(0, 0), (1, 0), (1, 1), (0, 1)]


def drawers(mesh, x0, x1, m, service=False):
    mesh.box(x0, x1, -0.389, 0.418, 0, 0.912, m["frame"])
    if service:
        points, _, uv = mesh.faces[-1]
        mesh.faces[-1] = points, m["service"], uv
    mesh.box(x0 + 0.035, x1 - 0.028, -0.364, 0.388, 0.002, 0.056, m["bezel"])
    for row in range(4):
        z = 0.067 + row * 0.197
        mesh.box(x0 + 0.017, x1 - 0.015, 0.411, 0.441, z, z + 0.181, m["teal"])
        mesh.box(
            x0 + 0.033, x1 - 0.031, 0.439, 0.453, z + 0.015, z + 0.164, m["drawer"]
        )
        cx = (x0 + x1) / 2
        for x in (cx - 0.066, cx + 0.050):
            mesh.box(x, x + 0.018, 0.451, 0.479, z + 0.093, z + 0.111, m["teal"])
        mesh.box(cx - 0.064, cx + 0.066, 0.470, 0.488, z + 0.096, z + 0.112, m["teal"])


def upright_monitor(x, y, bottom, width, height, turn, graphics, m):
    panel = Mesh()
    panel.box(-width / 2, width / 2, -0.070, 0.019, 0, height, m["panel"])
    panel.box(
        -width / 2 + 0.011,
        width / 2 - 0.011,
        0.016,
        0.027,
        0.013,
        height - 0.013,
        m["bezel"],
    )
    start = len(panel.faces)
    panel.box(
        -width / 2 + 0.037,
        width / 2 - 0.037,
        0.025,
        0.033,
        0.038,
        height - 0.038,
        m["bezel"],
    )
    points, _, _ = panel.faces[start + 3]
    panel.faces[start + 3] = points, graphics, [(1, 1), (0, 1), (0, 0), (1, 0)]
    panel.box(-0.039, 0.039, -0.062, -0.011, -0.137, 0.034, m["frame"])
    panel.box(-0.12, 0.12, -0.105, 0.047, -0.149, -0.118, m["panel"])
    panel.box(
        -width * 0.34, width * 0.34, -0.105, -0.066, 0.026, height - 0.033, m["frame"]
    )
    for row in range(4):
        z = height * 0.42 + row * 0.023
        panel.box(-width * 0.24, width * 0.24, -0.108, -0.103, z, z + 0.007, m["bezel"])
    return panel.transformed(turn, dx=x, dy=y, dz=bottom)


def add_mesh(mesh, part):
    for points, material, uv in part.faces:
        mesh.face(points, material, uv)


def operator_module(mesh, x0, x1, kind, m):
    """Housing and components share the same inclined panel coordinates."""
    rear, front = -0.286, 0.125
    high = 1.434 if kind != "dials" else 1.404
    low = 1.041
    lower = [
        (x0, rear, DECK - 0.004),
        (x1, rear, DECK - 0.004),
        (x1, front, DECK - 0.004),
        (x0, front, DECK - 0.004),
    ]
    upper = [(x0, rear, high), (x1, rear, high), (x1, front, low), (x0, front, low)]
    mesh.face(lower[::-1], m["frame"])
    mesh.face(upper, m["teal"])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([lower[i], lower[j], upper[j], upper[i]], m["frame"])

    def component(u0, u1, v0, v1, low_offset, high_offset, material, top=None):
        def corners(offset):
            return [
                (
                    x0 + (x1 - x0) * u,
                    rear + (front - rear) * v,
                    high + (low - high) * v + offset,
                )
                for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
            ]

        base, cap = corners(low_offset), corners(high_offset)
        mesh.face(base[::-1], material)
        mesh.face(cap, top or material, [(0, 0), (1, 0), (1, 1), (0, 1)])
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([base[i], base[j], cap[j], cap[i]], material)

    component(
        0.038,
        0.962,
        0.043,
        0.96,
        -0.005,
        0.015,
        m["graphite" if kind == "dials" else "light_panel"],
    )
    if kind in ("left_crt", "right_crt"):
        component(0.10, 0.81, 0.10, 0.59, 0.012, 0.028, m["bezel"])
        component(0.15, 0.76, 0.15, 0.54, 0.025, 0.033, m["bezel"], m[kind])
        for row in range(2):
            for col in range(5):
                u, v = 0.14 + col * 0.138, 0.65 + row * 0.113
                key = ("cyan", "key", "red", "key", "blue")[col]
                component(u, u + 0.085, v, v + 0.066, 0.012, 0.035, m[key])
    elif kind == "dials":
        component(0.08, 0.92, 0.09, 0.91, 0.010, 0.027, m["bezel"])
        for x in (0.235, 0.50, 0.765):
            for color, radius, lift in (
                ("frame", 0.081, 0.041),
                ("blue", 0.062, 0.049),
            ):
                px = x0 + (x1 - x0) * x
                py = rear + (front - rear) * 0.34
                pz = high + (low - high) * 0.34
                # The axis follows the panel normal so every knob sits flush.
                mesh.segment(
                    (px, py + 0.015, pz + 0.015),
                    (px, py + lift, pz + lift),
                    radius,
                    m[color],
                    12,
                )
        for col in range(5):
            u = 0.14 + col * 0.15
            component(
                u,
                u + 0.077,
                0.65,
                0.75,
                0.023,
                0.044,
                m["green" if col % 2 else "blue"],
            )
            component(
                u, u + 0.105, 0.80, 0.86, 0.023, 0.039, m["red" if col < 4 else "amber"]
            )
    else:
        component(0.12, 0.43, 0.15, 0.36, 0.012, 0.031, m["bezel"])
        component(0.16, 0.39, 0.19, 0.32, 0.028, 0.041, m["cyan"])
        for row in range(3):
            v = 0.25 + row * 0.17
            component(0.58, 0.82, v, v + 0.09, 0.012, 0.030, m["key"])
        component(0.15, 0.39, 0.66, 0.88, 0.011, 0.036, m["green"])
        component(0.58, 0.86, 0.77, 0.90, 0.011, 0.035, m["blue"])
        component(0.80, 0.88, 0.12, 0.19, 0.010, 0.038, m["red"])


def antenna_dish(mesh, x, z, m):
    y = -0.278
    mesh.box(x - 0.107, x + 0.107, y - 0.078, y + 0.098, 1.407, 1.479, m["panel"])
    mesh.segment((x, y - 0.066, 1.466), (x, y - 0.129, z), 0.027, m["frame"], 8)
    # A thin bowl has a concave front, raised rim, and tapered back.
    count = 20
    profile = (
        (0.15, -0.136),
        (0.71, -0.101),
        (1, 0.041),
        (0.963, 0.050),
        (0.62, -0.038),
        (0.15, -0.079),
    )
    rings = [
        [
            (
                x + 0.213 * r * math.cos(a * math.tau / count),
                y + d,
                z + 0.246 * r * math.sin(a * math.tau / count),
            )
            for a in range(count)
        ]
        for r, d in profile
    ]
    mesh.face(rings[0], m["frame"])
    mesh.face(rings[-1][::-1], m["paint"])
    for i, (a, b) in enumerate(pairwise(rings)):
        for j in range(count):
            k = (j + 1) % count
            mesh.face([a[k], a[j], b[j], b[k]], m["paint"] if i >= 2 else m["panel"])
    focus = (x, y + 0.207, z + 0.016)
    for j, dx in ((2, 0.009), (8, -0.008), (15, 0)):
        mesh.segment(rings[3][j], (focus[0] + dx, *focus[1:]), 0.007, m["frame"], 6)
    mesh.segment(
        (x, y + 0.176, z + 0.015), (x, y + 0.233, z + 0.019), 0.022, m["case"], 8
    )


def stacked_cases(mesh, m):
    for index, z in enumerate((0, 0.334)):
        x0, x1 = 2.159 + 0.006 * index, 2.651 + 0.003 * index
        y0, y1 = 0.185, 0.670
        mesh.box(x0, x1, y0, y1, z, z + 0.344, m["case"])
        mesh.box(
            x0 - 0.006,
            x1 + 0.006,
            y0 - 0.006,
            y1 + 0.006,
            z + 0.273,
            z + 0.327,
            m["strap"],
        )
        for x in (x0 + 0.055, x1 - 0.089):
            mesh.box(
                x, x + 0.028, y0 - 0.009, y1 + 0.009, z + 0.012, z + 0.309, m["strap"]
            )
        for x in (x0 + 0.11, x1 - 0.135):
            mesh.box(
                x, x + 0.036, y1 - 0.002, y1 + 0.013, z + 0.241, z + 0.293, m["frame"]
            )
        mesh.box(
            x0 + 0.140,
            x1 - 0.128,
            y1 - 0.002,
            y1 + 0.009,
            z + 0.127,
            z + 0.187,
            m["frame"],
        )
        for x in (x0 + 0.148, x1 - 0.145):
            mesh.box(
                x, x + 0.018, y1 + 0.004, y1 + 0.035, z + 0.139, z + 0.167, m["bezel"]
            )
        mesh.box(
            x0 + 0.154,
            x1 - 0.134,
            y1 + 0.023,
            y1 + 0.041,
            z + 0.145,
            z + 0.164,
            m["bezel"],
        )
    mesh.box(2.279, 2.480, 0.321, 0.514, 0.666, 0.719, m["frame"])
    mesh.segment((2.386, 0.416, 0.707), (2.386, 0.416, 1.37), 0.009, m["panel"], 8)


def build(m, section):
    pieces = [Mesh() for _ in range(3)]
    mesh = pieces[0]

    def beam(x0, x1, *dimensions):
        for part, lo, hi in zip(pieces, (x0, 0.3261, 1.6086), (0.3259, 1.6084, x1)):
            part.box(lo, hi, *dimensions)

    drawers(mesh, -0.324, 0.160, m, service=True)
    drawers(pieces[2], 1.662, 2.236, m)
    beam(0.128, 1.707, -0.369, -0.207, 0.400, 0.916, m["frame"])
    mesh.box(0.165, 0.339, -0.249, -0.095, 0, 0.878, m["graphite"])
    for i in range(4):
        x = 0.191 + 0.028 * i
        mesh.box(
            x,
            x + 0.010,
            -0.099,
            -0.089,
            0.168,
            0.198,
            m["cyan"] if i < 3 else m["amber"],
        )
    beam(-0.359, 2.272, -0.398, 0.494, 0.856, DECK, m["paint"])

    modules = (
        (-0.28, 0.323, "left_crt"),
        (0.329, 1.112, "dials"),
        (1.120, 1.605, "utility"),
        (1.612, 2.225, "right_crt"),
    )
    for x0, x1, kind in modules:
        mesh = pieces[0 if kind == "left_crt" else 2 if kind == "right_crt" else 1]
        operator_module(mesh, x0, x1, kind, m)
        mesh.box(x0 + 0.062, x1 - 0.060, -0.294, -0.284, 1.093, 1.276, m["graphite"])
        for row in range(3):
            z = 1.205 + row * 0.013
            mesh.box(x0 + 0.095, x1 - 0.094, -0.297, -0.292, z, z + 0.006, m["bezel"])

    # A narrow service rail supports both monitor stands and the antenna bracket.
    beam(-0.243, 2.214, -0.361, -0.128, 1.387, 1.427, m["paint"])
    add_mesh(
        pieces[0],
        upright_monitor(0.281, -0.249, 1.545, 0.560, 0.343, -17, m["tactical"], m),
    )
    add_mesh(
        pieces[1], upright_monitor(0.927, -0.239, 1.475, 0.505, 0.395, 7, m["radar"], m)
    )
    antenna_dish(pieces[1], 1.563, 1.728, m)

    textured_top(
        pieces[1],
        0.305,
        1.502,
        0.141,
        0.468,
        DECK - 0.002,
        DECK + 0.006,
        m["white"],
        m["map"],
    )
    textured_top(
        pieces[0],
        -0.259,
        0.066,
        0.260,
        0.463,
        DECK - 0.003,
        DECK + 0.017,
        m["white"],
        m["notes"],
    )
    textured_top(
        mesh,
        1.778,
        2.127,
        0.259,
        0.460,
        DECK - 0.003,
        DECK + 0.017,
        m["white"],
        m["notes"],
    )
    mesh.box(1.528, 1.728, 0.264, 0.426, DECK - 0.002, DECK + 0.030, m["case"])
    pieces[0].frustum(0.155, 0.275, DECK - 0.002, 0.034, 0.043, 0.085, m["white"], 12)
    pieces[0].frustum(0.155, 0.275, DECK + 0.078, 0.042, 0.043, 0.015, m["teal"], 12)
    mesh.box(2.057, 2.153, -0.218, -0.112, 1.423, 1.557, m["case"])
    mesh.segment((2.109, -0.162, 1.553), (2.109, -0.162, 1.658), 0.006, m["bezel"], 6)
    stacked_cases(mesh, m)
    tube(
        mesh,
        [
            (2.387, 0.418, 0.711),
            (2.348, 0.424, 0.789),
            (2.272, 0.447, 0.915),
            (2.182, 0.436, 0.947),
            (2.216, 0.247, 0.954),
            (2.211, 0.124, 1.098),
        ],
        0.007,
        m["cable"],
    )
    tube(
        pieces[1],
        [
            (1.563, -0.279, 1.423),
            (1.493, -0.322, 1.369),
            (1.414, -0.332, 1.258),
            (1.368, -0.289, 1.184),
        ],
        0.008,
        m["cable"],
    )

    return pieces[section]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = build(materials(images, source_art), gx + gy)
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh)
    owned = mesh.transformed(dx=-gx, dy=-gy)
    return (
        owned,
        "Three-cell ASD command desk with separate framed screens, sloped control housings, physical controls, antenna dish, printed worktop map, and drawer stacks.",
    )
