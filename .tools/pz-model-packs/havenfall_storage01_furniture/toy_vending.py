"""Finite toy vending cabinet with stocked display, glass and side controls."""

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh
from .paint import paint_observed_faces

OWNER = "HavenFall"
NAMES = ("HavenFall-Storage-01_64", "HavenFall-Storage-01_66")
PREFIX = "havenfall_storage01_64_"
EXPECTED = {
    "HavenFall-Storage-01_64": {
        "hash": "f4275b25124a4c83c7f97917c019b778a3d093033ccac9209d0c6b8a8f770913",
        "values": (367, 240, 115, 212, 8, 34, 128, 256),
        "facing": "E",
    },
    "HavenFall-Storage-01_66": {
        "hash": "d23f81ffd4ec06ddbd0b2d1f847f920dd5d01cebccff5c0606034e414cc04af1",
        "values": (250, 226, 115, 246, 6, 0, 128, 256),
        "facing": "S",
    },
}
PROPERTIES = {
    "BlocksPlacement": "",
    "ContainerCapacity": "100",
    "CustomName": "Shelves",
    "GroupName": "ESHF_toy machine01",
    "IsMoveAble": "",
    "Material": "Wood",
    "Material2": "Screws",
    "MaterialType": "Wood",
    "PickUpWeight": "30",
    "ScrapSize": "Large",
    "container": "shelves",
    "solidtrans": "",
}
K = 78.383666
X0, X1 = -0.44, 0.44
Y0, Y1 = -0.285, 0.285
Z0, ROOF = 0.06, 2.10


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def source_canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def chip(images, name, canvas, point, alpha=255):
    key = PREFIX + name
    if key not in images:
        color = canvas.getpixel(point)
        if color[3] < 240:
            raise ValueError(
                f"Material sample is not an opaque source pixel: {name} {point}"
            )
        images[key] = Image.new("RGBA", (8, 8), (*color[:3], alpha))
    return key


def box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    if min(x1 - x0, y1 - y0, z1 - z0) <= 0:
        raise ValueError(f"Degenerate cabinet part: {bounds}")
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def torus_x(
    mesh, center_x, center_y, center_z, radius, tube, material, sides=16, rings=6
):
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        row = []
        for j in range(rings):
            phi = j * math.tau / rings
            row.append(
                (
                    center_x + tube * math.sin(phi),
                    center_y + (radius + tube * math.cos(phi)) * math.cos(theta),
                    center_z + (radius + tube * math.cos(phi)) * math.sin(theta),
                )
            )
        rows.append(row)
    for i in range(sides):
        next_i = (i + 1) % sides
        for j in range(rings):
            next_j = (j + 1) % rings
            mesh.face(
                [rows[i][j], rows[next_i][j], rows[next_i][next_j], rows[i][next_j]],
                material,
            )


def side_controls(mesh, side, mats):
    inner_x = X1 - 0.015 if side > 0 else X0 + 0.015
    outer_x = X1 + 0.01 if side > 0 else X0 - 0.01
    circle_x = X1 + 0.035 if side > 0 else X0 - 0.035
    raised_x0, raised_x1 = (
        (outer_x, circle_x + 0.025) if side > 0 else (circle_x - 0.025, outer_x)
    )
    box(mesh, (inner_x, outer_x, -0.205, 0.205, 1.22, 1.80), mats["cream"])
    mesh.ellipsoid(circle_x, -0.01, 1.61, 0.035, 0.13, 0.13, mats["dial"], 12, 6)
    torus_x(mesh, circle_x + side * 0.008, -0.01, 1.61, 0.115, 0.012, mats["metal"])
    glyph_x = circle_x + side * 0.031
    glyph_x1 = circle_x + side * 0.039
    gx0, gx1 = sorted((glyph_x, glyph_x1))
    for y0, y1, z0, z1 in (
        (-0.014, 0.014, 1.568, 1.65),
        (-0.040, 0.040, 1.637, 1.651),
        (-0.047, 0.047, 1.608, 1.622),
        (-0.031, 0.031, 1.579, 1.593),
    ):
        box(mesh, (gx0, gx1, y0, y1, z0, z1), mats["ivory"])
    box(mesh, (inner_x, outer_x, -0.145, 0.135, 0.74, 1.08), mats["cream"])
    stem_x = X1 + 0.055 if side > 0 else X0 - 0.055
    knob_x = X1 + 0.115 if side > 0 else X0 - 0.115
    mesh.ellipsoid(stem_x, 0.005, 0.91, 0.074, 0.095, 0.095, mats["red"], 12, 6)
    mesh.ellipsoid(knob_x, 0.005, 0.91, 0.10, 0.116, 0.116, mats["red_light"], 12, 6)
    box(mesh, (inner_x, outer_x, -0.13, 0.13, 0.22, 0.43), mats["cream"])
    slot_x = X1 + 0.024 if side > 0 else X0 - 0.024
    box(
        mesh,
        (min(inner_x, slot_x), max(outer_x, slot_x), -0.095, 0.095, 0.315, 0.335),
        mats["dark"],
    )
    box(mesh, (inner_x, outer_x, -0.09, 0.09, 0.49, 0.64), mats["red"])
    box(mesh, (inner_x, outer_x, -0.06, 0.06, 0.545, 0.58), mats["ivory"])


def expand_footprint(mesh, factor=1.1):
    out = Mesh()
    vertical_factor = 0.98
    for index, (points, material, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        if normals is not None:
            normals = [
                (nx / factor, ny / factor, nz / vertical_factor)
                for nx, ny, nz in normals
            ]
        out.face(
            [(x * factor, y * factor, z * vertical_factor) for x, y, z in points],
            material,
            uv,
            normals,
        )
    return out


def build(images, source_art):
    art_values, art = source_art["HavenFall-Storage-01_66"]
    canvas = source_canvas(art_values, art)
    samples = {
        "shell": (90, 200),
        "roof": (57, 42),
        "cream": (30, 60),
        "red": (54, 144),
        "red_light": (104, 151),
        "back": (64, 124),
        "dark": (100, 170),
        "dial": (104, 94),
        "metal": (92, 62),
        "ivory": (52, 47),
        "orange": (48, 84),
        "gold": (38, 69),
        "rust": (33, 98),
        "pink": (54, 140),
        "toy_light": (62, 81),
        "toy_dark": (51, 100),
        "toy_blue": (30, 118),
        "glass": (65, 115),
    }
    mats = {
        name: chip(images, name, canvas, point, 80 if name == "glass" else 255)
        for name, point in samples.items()
    }
    m = Mesh()
    x0, x1, y0, y1 = X0, X1, Y0, Y1
    thickness = 0.045

    # Closed cabinet shell. The front remains open around the actual display and delivery recess.
    box(m, (x0, x1, y0, y0 + thickness, Z0, ROOF - 0.06), mats["shell"])
    box(
        m,
        (
            x0 + 0.002,
            x0 + thickness + 0.002,
            y0 + thickness - 0.002,
            y1,
            Z0,
            ROOF - 0.062,
        ),
        mats["shell"],
    )
    box(
        m,
        (
            x1 - thickness - 0.002,
            x1 - 0.002,
            y0 + thickness - 0.002,
            y1,
            Z0,
            ROOF - 0.062,
        ),
        mats["shell"],
    )
    box(
        m,
        (x0 + thickness, x1 - thickness, y0 + thickness, y1 - thickness, Z0, Z0 + 0.12),
        mats["shell"],
    )
    box(m, (x0, x1, y0, y1, ROOF - 0.062, ROOF), mats["roof"])

    # Four low feet and the lower enamel housing leave a real floor contact.
    for x in (x0 + 0.07, x1 - 0.07):
        for y in (y0 + 0.07, y1 - 0.07):
            box(
                m,
                (x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, Z0 + 0.03),
                mats["dark"],
            )
    front = y1 + 0.012
    lower_back = y0 + thickness
    rx0, rx1 = -0.19, 0.12
    rz0, rz1 = 0.24, 0.48
    box(m, (x0 + thickness, rx0, front - 0.02, front, 0.16, 0.68), mats["red"])
    box(m, (rx1, x1 - thickness, front - 0.02, front, 0.16, 0.68), mats["red"])
    box(m, (rx0 - 0.002, rx1 + 0.002, front - 0.02, front, 0.158, 0.242), mats["red"])
    box(m, (rx0 - 0.002, rx1 + 0.002, front - 0.02, front, 0.478, 0.682), mats["red"])
    box(
        m,
        (x0 + thickness, x1 - thickness, front - 0.026, front + 0.008, 0.62, 0.72),
        mats["red_light"],
    )
    box(
        m,
        (x0 + thickness, x1 - thickness, front - 0.022, front, 0.72, 0.735),
        mats["cream"],
    )
    box(
        m,
        (x0 + thickness, x1 - thickness, front - 0.022, front, 1.825, ROOF - 0.08),
        mats["cream"],
    )

    # Recessed display cavity with supported product shelves, solid products and a real pane.
    wx0, wx1 = x0 + 0.07, x1 - 0.07
    wz0, wz1 = 0.78, 1.78
    inner_y = y1 - 0.18
    shelf_back = lower_back + 0.016
    box(
        m,
        (wx0, wx1, lower_back - 0.002, lower_back + 0.018, wz0 - 0.025, wz1 + 0.02),
        mats["back"],
    )
    for x in (wx0, wx1 - 0.025):
        box(
            m,
            (x, x + 0.025, inner_y, y1 - 0.025, wz0 - 0.02, wz1 + 0.02),
            mats["cream"],
        )
    box(
        m,
        (wx0 - 0.02, wx1 + 0.02, front - 0.018, front + 0.012, wz1, wz1 + 0.045),
        mats["cream"],
    )
    box(
        m,
        (wx0 - 0.02, wx1 + 0.02, front - 0.018, front + 0.012, wz0 - 0.045, wz0),
        mats["cream"],
    )
    for z in (1.00, 1.40):
        box(
            m,
            (wx0 + 0.018, wx1 - 0.018, shelf_back, y1 - 0.045, z, z + 0.025),
            mats["cream"],
        )
        for x in (wx0 + 0.025, wx1 - 0.035):
            box(
                m,
                (x, x + 0.018, inner_y + 0.01, y1 - 0.05, z + 0.023, z + 0.09),
                mats["metal"],
            )

    # Small toy packages sit on the upper shelf; the source leaves a broad yellow center.
    upper_colors = (
        "orange",
        "gold",
        "rust",
        "toy_light",
        "toy_dark",
        "orange",
        "gold",
        "toy_blue",
    )
    spacing = (wx1 - wx0 - 0.07) / len(upper_colors)
    for i, material in enumerate(upper_colors):
        x = wx0 + 0.035 + i * spacing
        width = spacing * 0.72
        z = 1.423
        height = 0.155 if i % 2 else 0.13
        y = y1 - 0.15 + (0.018 if i % 2 else 0)
        box(m, (x, x + width, y, y + 0.075, z, z + height), mats[material])
        box(
            m,
            (
                x + 0.012,
                x + width - 0.012,
                y + 0.073,
                y + 0.081,
                z + height * 0.40,
                z + height * 0.58,
            ),
            mats["ivory"],
        )

    # A three-row mound of round prizes rests on the lower shelf.
    ball_radius = 0.046
    rows = (
        (7, y1 - 0.22, -0.31, 0.103),
        (6, y1 - 0.14, -0.258, 0.103),
        (7, y1 - 0.06, -0.31, 0.103),
    )
    ball_colors = ("pink", "red", "rust", "pink", "orange", "red", "pink")
    for row_index, (count, y, start_x, step) in enumerate(rows):
        for i in range(count):
            x = start_x + i * step
            color = ball_colors[(i + row_index * 2) % len(ball_colors)]
            m.ellipsoid(
                x,
                y,
                1.023 + ball_radius,
                ball_radius,
                ball_radius * 0.88,
                ball_radius,
                mats[color],
                8,
                4,
            )

    box(
        m,
        (
            wx0 - 0.025,
            wx1 + 0.025,
            front + 0.008,
            front + 0.014,
            wz0 - 0.025,
            wz1 + 0.025,
        ),
        mats["glass"],
    )

    # Small framed graphics sit on the source-visible left side of the glazing.
    sticker_y0, sticker_y1 = front + 0.012, front + 0.019
    for z, x0, color in ((1.13, -0.245, "rust"), (1.31, -0.245, "gold")):
        x1 = x0 + 0.16
        box(m, (x0, x1, sticker_y0, sticker_y1, z, z + 0.135), mats[color])
        box(
            m,
            (
                x0 + 0.014,
                x1 - 0.014,
                sticker_y1,
                sticker_y1 + 0.004,
                z + 0.014,
                z + 0.121,
            ),
            mats["cream"],
        )
        box(
            m,
            (
                x0 + 0.039,
                x1 - 0.039,
                sticker_y1 + 0.004,
                sticker_y1 + 0.008,
                z + 0.047,
                z + 0.092,
            ),
            mats["red"],
        )

    # Sparse raised maker marks and small indicator fields break up the broad red fascia.
    for x0, x1 in (
        (-0.34, -0.26),
        (-0.21, -0.13),
        (-0.08, 0.0),
        (0.12, 0.20),
        (0.26, 0.34),
    ):
        box(m, (x0, x1, front + 0.007, front + 0.014, 0.635, 0.655), mats["ivory"])
    for x0, x1 in ((-0.32, -0.23), (-0.15, -0.06), (0.06, 0.15), (0.23, 0.32)):
        box(m, (x0, x1, front + 0.007, front + 0.014, 0.665, 0.69), mats["gold"])
    m.ellipsoid(-0.015, front + 0.009, 0.555, 0.044, 0.012, 0.044, mats["gold"], 10, 5)

    # The lower red cabinet has a framed, empty retrieval recess and a projecting tray lip.
    box(m, (rx0, rx0 + 0.025, front - 0.008, front + 0.012, rz0, rz1), mats["cream"])
    box(m, (rx1 - 0.025, rx1, front - 0.008, front + 0.012, rz0, rz1), mats["cream"])
    box(m, (rx0, rx1, front - 0.09, front + 0.014, rz0, rz0 + 0.025), mats["metal"])
    box(m, (rx0, rx1, front - 0.10, front - 0.08, rz0 + 0.02, rz1), mats["dark"])
    box(
        m,
        (
            rx0 - 0.055,
            rx1 + 0.055,
            front - 0.035,
            front + 0.04,
            rz0 - 0.04,
            rz0 - 0.012,
        ),
        mats["ivory"],
    )
    m.ellipsoid(
        (rx0 + rx1) / 2, front + 0.035, 0.19, 0.20, 0.075, 0.045, mats["cream"], 12, 5
    )
    for x in (-0.31, 0.27):
        box(
            m,
            (x - 0.07, x + 0.07, front - 0.001, front + 0.01, 0.27, 0.50),
            mats["red_light"],
        )
        box(
            m,
            (x - 0.038, x + 0.038, front + 0.01, front + 0.017, 0.34, 0.43),
            mats["gold"],
        )

    # Side-mounted coin/control panels repeat on the opposite side because both source facings expose one.
    side_controls(m, 1, mats)
    side_controls(m, -1, mats)

    # Narrow guard rails wrap the four corners, as the alternate facing views reveal.
    for side in (-1, 1):
        for depth_side in (-1, 1):
            x, y = side * 0.60, depth_side * 0.20
            m.segment((x, y, 0.04), (x, y, 1.98), 0.008, mats["ivory"], 6)
            for z in (0.22, 0.62, 0.78, 1.74, 1.96):
                m.segment((side * 0.43, y, z), (x, y, z), 0.008, mats["ivory"], 6)

    # Fine upper rim and service screws are physical fittings rather than painted shadows.
    for x in (x0 + 0.065, x1 - 0.065):
        for y in (y0 + 0.055, y1 - 0.055):
            m.ellipsoid(x, y, ROOF - 0.012, 0.012, 0.012, 0.008, mats["metal"], 6, 3)

    if m.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {m.triangles()}")
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both exact toy-machine source facings are required")
    expected = EXPECTED[name]
    if tuple(values) != expected["values"]:
        raise ValueError(f"Source atlas packing changed for {name}")
    if source_hash(values, image) != expected["hash"]:
        raise ValueError(f"Approved source art changed for {name}")
    expected_properties = dict(PROPERTIES, Facing=expected["facing"])
    if props != expected_properties:
        raise ValueError(f"Source properties changed for {name}")
    mesh = build(images, source_art)
    mesh = expand_footprint(mesh)
    if props["Facing"] == "E":
        mesh = mesh.transformed(270)
    mesh = mesh.transformed(dx=-0.0185, dy=-0.0415)
    paint_observed_faces(
        mesh,
        name,
        values,
        image,
        images,
        {PREFIX + role for role in ("shell", "roof", "red", "red_light", "cream")},
    )
    return (
        mesh,
        "Tall cream-gray toy vending machine with glazed stocked display, upper toy packages, lower round prizes, side coin dial and red lever, and lower retrieval recess",
    )
