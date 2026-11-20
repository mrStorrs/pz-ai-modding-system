"""HavenFall restaurant cart with open shelving, bottle rack and tableware."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {"HavenFall-tables-01_68", "HavenFall-tables-01_69"}
PREFIX = "havenfall_restaurant_cart_"
PALETTE = {
    "iron": (39, 42, 39),
    "wood": (83, 62, 44),
    "yellow": (191, 133, 47),
    "red": (151, 48, 31),
    "green": (38, 56, 39),
    "brown": (75, 48, 30),
    "cream": (205, 204, 184),
    "glass": (179, 181, 168),
    "label": (190, 173, 139),
    "blue": (128, 150, 147),
    "wheat": (172, 155, 119),
}


def box(mesh, bounds, material):
    mesh.box(*bounds, PREFIX + material)


def rod(mesh, a, b, radius, material, sides=6):
    mesh.segment(a, b, radius, PREFIX + material, sides=sides)


def vessel(mesh, x, y, profile, materials, sides=10):
    rings = [
        [
            (
                x + radius * math.cos(i * math.tau / sides),
                y + radius * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, radius in profile
    ]
    mesh.face(list(reversed(rings[0])), PREFIX + materials[0])
    for restart, (lower, upper) in enumerate(zip(rings, rings[1:])):
        key = PREFIX + materials[min(restart, len(materials) - 1)]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], key)
    mesh.face(rings[-1], PREFIX + materials[-1])


def bottle(mesh, x, y, base, radius, height, tint):
    rings = [
        (base, radius * 0.83),
        (base + 0.012, radius),
        (base + height * 0.25, radius),
        (base + height * 0.60, radius),
        (base + height * 0.73, radius * 0.48),
        (base + height * 0.95, radius * 0.39),
        (base + height * 0.95, radius * 0.46),
        (base + height, radius * 0.46),
    ]
    vessel(mesh, x, y, rings, [tint, tint, "label", tint, tint, "yellow", "yellow"], 6)


def plate_stack(mesh, x, y, height, radius, count):
    crown = height + count * 0.017
    levels = [
        (height - 0.004, radius * 0.76),
        (height + 0.009, radius),
        (crown - 0.006, radius),
        (crown, radius * 0.83),
        (crown - 0.009, radius * 0.72),
    ]
    vessel(mesh, x, y, levels, ["cream"], 10)


def build():
    m = Mesh()
    for x in (-0.45, 0.45):
        for y in (-0.23, 0.23):
            box(m, (x - 0.026, x + 0.026, y - 0.023, y + 0.023, 0, 1.117), "iron")
            box(m, (x - 0.034, x + 0.034, y - 0.030, y + 0.030, 0.003, 0.039), "iron")
    for z in (0.116, 0.612, 1.048):
        box(m, (-0.468, 0.468, -0.253, 0.253, z - 0.028, z), "wood")
        for y in (-0.232, 0.232):
            box(m, (-0.477, 0.477, y - 0.016, y + 0.016, z - 0.066, z - 0.022), "iron")
    for x in (-0.455, 0.455):
        for y in (-0.22, 0.22):
            box(m, (x - 0.015, x + 0.015, y - 0.017, y + 0.017, 1.106, 1.214), "iron")
        rod(m, (x, -0.22, 1.195), (x, 0.22, 1.195), 0.014, "iron")
    rod(m, (-0.455, -0.221, 1.142), (0.455, -0.221, 1.142), 0.014, "iron")

    # Each inclined bottle rests in its own pair of physical rack rails.
    for index in range(7):
        x = -0.381 + index * 0.126
        y0, y1 = -0.183, 0.142
        base = 0.229
        for xoff in (-0.042, 0.042):
            rod(
                m,
                (x + xoff, y0 - 0.05, base + 0.084),
                (x + xoff, y1 + 0.067, base - 0.012),
                0.019,
                "iron",
            )
        body_bottom = (x, y0, base + 0.095)
        body_top = (x, y1 - 0.061, base + 0.033)
        tint = ("green", "brown", "red", "green", "green", "brown", "green")[index]
        rod(m, body_bottom, body_top, 0.043, tint, 8)
        rod(m, body_top, (x, y1 + 0.028, base + 0.011), 0.019, tint, 8)
        rod(
            m,
            (x, y1 + 0.020, base + 0.013),
            (x, y1 + 0.045, base + 0.007),
            0.024,
            "yellow",
            8,
        )
    box(m, (-0.46, 0.46, -0.248, -0.225, 0.246, 0.314), "iron")
    box(m, (-0.46, 0.46, 0.190, 0.224, 0.187, 0.244), "iron")
    plate_stack(m, 0.19, 0.105, 0.113, 0.133, 5)
    plate_stack(m, -0.031, 0.112, 0.114, 0.080, 5)
    for x, y, rad in (
        (-0.347, 0.118, 0.043),
        (-0.252, 0.15, 0.034),
        (0.329, -0.164, 0.036),
    ):
        bottle(m, x, y, 0.112, rad, 0.125, "label")

    # Flatware and stacked dishes stay on the middle shelf.
    box(m, (-0.403, -0.033, -0.211, 0.198, 0.609, 0.624), "blue")
    plate_stack(m, -0.188, 0.055, 0.621, 0.142, 5)
    for x, y in (
        (-0.36, -0.137),
        (-0.03, -0.16),
        (0.097, -0.135),
        (0.210, -0.16),
        (0.321, -0.147),
        (0.332, 0.072),
    ):
        radius = 0.029
        vessel(
            m,
            x,
            y,
            [
                (0.609, 0.025),
                (0.620, 0.028),
                (0.644, 0.011),
                (0.704, 0.012),
                (0.722, radius),
                (0.759, radius),
                (0.761, radius - 0.006),
                (0.726, radius - 0.007),
                (0.719, 0.006),
            ],
            ["glass"],
            6,
        )
    plate_stack(m, 0.239, 0.089, 0.608, 0.091, 3)

    # The two visible rows on the upper serving deck use distinctly shaped bottles.
    for x, y, radius, height, tint in (
        (-0.365, 0.075, 0.050, 0.226, "green"),
        (-0.24, 0.091, 0.043, 0.251, "yellow"),
        (-0.114, 0.069, 0.044, 0.258, "brown"),
        (0.005, 0.081, 0.042, 0.267, "green"),
        (0.119, 0.075, 0.034, 0.229, "cream"),
        (0.318, -0.097, 0.035, 0.252, "green"),
        (0.397, -0.09, 0.033, 0.188, "green"),
        (0.22, -0.113, 0.042, 0.273, "brown"),
    ):
        bottle(m, x, y, 1.044, radius, height, tint)
    vessel(
        m,
        -0.045,
        -0.115,
        [
            (1.043, 0.042),
            (1.073, 0.049),
            (1.198, 0.045),
            (1.206, 0.044),
            (1.206, 0.033),
            (1.160, 0.029),
        ],
        ["cream"],
        10,
    )
    for index, (dx, dy) in enumerate(
        (
            (-0.067, -0.028),
            (-0.032, -0.055),
            (0.049, -0.033),
            (0.062, 0.040),
            (-0.035, 0.048),
            (0.02, 0.024),
            (-0.065, 0.067),
        )
    ):
        root = (-0.045 + dx * 0.20, -0.115 + dy * 0.20, 1.152)
        tip = (-0.045 + dx, -0.115 + dy, 1.419 + index * 0.015)
        rod(m, root, tip, 0.005, "wheat", 5)
        for t, handed in ((0.72, -1), (0.81, 1), (0.90, -1)):
            point = tuple(a + (b - a) * t for a, b in zip(root, tip))
            end = (point[0] + handed * 0.023, point[1] + 0.008, point[2] + 0.029)
            rod(m, point, end, 0.006, "cream", 5)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    for material, color in PALETTE.items():
        images[PREFIX + material] = Image.new("RGBA", (1, 1), (*color, 255))
    facing = props["Facing"]
    angle = 270 if facing == "E" else 0
    anchor = (-0.309, -0.012) if facing == "E" else (-0.018, -0.303)
    mesh = build()
    mesh.faces = [
        ([(0.94 * x, 0.94 * y, 0.885 * z) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    mesh = mesh.transformed(angle, *anchor)
    paint_observed_faces(mesh, name, values, image, images)
    return (
        mesh,
        "Open restaurant serving cart with three shelves, seven inclined wines, stacked plates, stemware and an upper bottle display",
    )
