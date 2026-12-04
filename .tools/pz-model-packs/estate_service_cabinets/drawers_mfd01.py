"""Finite source-fitted Ro-Miku side-table with individually supported drawers."""

import hashlib

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh


OWNER = "Estate 39"
FACING = {"robin_furniture01_8": "E", "robin_furniture01_10": "S"}
VALUES = {
    "robin_furniture01_8": (103, 789, 96, 115, 6, 130, 128, 256),
    "robin_furniture01_10": (212, 590, 96, 115, 24, 130, 128, 256),
}
HASHES = {
    "robin_furniture01_8": "9dc9c738d58251142840c17a5674b24958b157ad3bf88f8587736755b5da56db",
    "robin_furniture01_10": "c07db92e56b7e0e0ea0a99776619860b25afccd1266075b318544386b0eca102",
}
PREFIX = "estate_drawers_mfd01_"


def _canvas(values, image):
    result = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _median(source, predicate, fallback):
    colors = [
        pixel[:3]
        for pixel in source.getdata()
        if pixel[3] >= 180 and predicate(*pixel[:3])
    ]
    if not colors:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*colors))


def _materials(source, name, images):
    gray = lambda r, g, b: max(r, g, b) - min(r, g, b) <= 8
    palette = {
        "case": _median(
            source, lambda r, g, b: gray(r, g, b) and 34 <= r <= 68, (48, 47, 46)
        ),
        "case_light": _median(
            source, lambda r, g, b: gray(r, g, b) and r >= 65, (73, 71, 68)
        ),
        "front": _median(
            source, lambda r, g, b: 18 <= r <= 42 and g > 90 and b > 80, (28, 128, 123)
        ),
        "top": _median(
            source, lambda r, g, b: r > 40 and g > 135 and b > 125, (54, 169, 160)
        ),
        "edge": _median(
            source, lambda r, g, b: r > 45 and g > 145 and b > 135, (54, 169, 160)
        ),
        "handle": _median(
            source, lambda r, g, b: gray(r, g, b) and r < 35, (24, 23, 22)
        ),
        "pink": _median(
            source, lambda r, g, b: r > 90 and g < 80 and b > 75, (149, 46, 127)
        ),
        "pink_light": _median(
            source, lambda r, g, b: r > 120 and g < 70 and b > 105, (161, 37, 128)
        ),
    }
    keys = {}
    for label, color in palette.items():
        key = PREFIX + name + "_" + label
        if key not in images:
            images[key] = Image.new("RGBA", (8, 8), color + (255,))
        keys[label] = key
    return keys


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _drawer(mesh, bounds, front, backing):
    x0, x1, y0, y1, z0, z1 = bounds
    _box(
        mesh,
        x0 + 0.012,
        x1 - 0.012,
        y0 + 0.012,
        y1 - 0.008,
        z0 + 0.002,
        z1 - 0.010,
        backing,
    )
    _box(mesh, x0, x1, y1 - 0.008, y1 + 0.026, z0, z1, front)


def _pull(mesh, x, z, front_y, material, width=0.15):
    post_z0, post_z1 = z - 0.010, z + 0.010
    left, right = x - width / 2, x + width / 2
    for end in (left, right):
        mesh.segment(
            (end, front_y - 0.005, post_z0),
            (end, front_y + 0.047, post_z1),
            0.016,
            material,
            6,
        )
    mesh.segment(
        (left, front_y + 0.047, post_z1),
        (right, front_y + 0.047, post_z1),
        0.020,
        material,
        8,
    )


def _cabinet(material):
    mesh = Mesh()
    x0, x1, y0, y1 = -0.52, 0.48, -0.507, 0.193
    # Closed carcass walls, floor, rear and cap support the working drawers.
    _box(mesh, x0, x0 + 0.070, y0, y1, 0, 0.815, material["case"])
    _box(mesh, x1 - 0.070, x1, y0, y1, 0, 0.815, material["case"])
    _box(mesh, x0 + 0.066, x1 - 0.066, y0, y0 + 0.065, 0, 0.815, material["case"])
    _box(
        mesh, x0 + 0.065, x1 - 0.065, y0 + 0.060, y1 - 0.045, 0, 0.075, material["case"]
    )
    _box(
        mesh,
        x0 + 0.065,
        x1 - 0.065,
        y0 + 0.060,
        y1 - 0.045,
        0.752,
        0.815,
        material["case"],
    )

    # The front frame separates and supports two large drawers and a narrow pair.
    front_y0, front_y1 = y1 - 0.028, y1 + 0.016
    _box(
        mesh,
        x0 + 0.058,
        x0 + 0.103,
        front_y0,
        front_y1,
        0.055,
        0.785,
        material["case_light"],
    )
    _box(
        mesh,
        x1 - 0.103,
        x1 - 0.058,
        front_y0,
        front_y1,
        0.055,
        0.785,
        material["case_light"],
    )
    for z0, z1 in ((0.055, 0.094), (0.387, 0.412), (0.696, 0.738)):
        _box(
            mesh,
            x0 + 0.095,
            x1 - 0.095,
            front_y0,
            front_y1,
            z0,
            z1,
            material["case_light"],
        )

    # Drawer slides and center divider provide real load paths behind the fronts.
    for z in (0.107, 0.347, 0.364, 0.527, 0.700):
        _box(
            mesh,
            x0 + 0.060,
            x1 - 0.060,
            y0 + 0.095,
            y1 - 0.020,
            z - 0.014,
            z + 0.008,
            material["case_light"],
        )
    divider_x = 0.105
    _box(
        mesh,
        divider_x - 0.018,
        divider_x + 0.018,
        y0 + 0.075,
        y1 - 0.035,
        0.350,
        0.696,
        material["case"],
    )

    # Lower full-width drawer and upper main drawer are separate finite boxes.
    lower = (x0 + 0.105, x1 - 0.105, y0 + 0.115, y1 - 0.012, 0.095, 0.385)
    upper = (x0 + 0.105, divider_x - 0.018, y0 + 0.115, y1 - 0.012, 0.414, 0.694)
    _drawer(mesh, lower, material["front"], material["case"])
    _drawer(mesh, upper, material["front"], material["case"])

    left, right = divider_x + 0.016, x1 - 0.102
    center = (left + right) / 2
    for low, high, colors in (
        (0.414, 0.549, ("case", "pink")),
        (0.549, 0.688, ("pink_light", "case")),
    ):
        _drawer(
            mesh,
            (left, right, y0 + 0.115, y1 - 0.012, low, high),
            material["case"],
            material["case"],
        )
        for lo, hi, color in ((left, center, colors[0]), (center, right, colors[1])):
            _box(
                mesh,
                lo,
                hi,
                y1 + 0.013,
                y1 + 0.018,
                low + 0.001,
                high - 0.001,
                material[color],
            )

    # Raised turquoise edging follows the drawer-front perimeters.
    trim_y0, trim_y1 = y1 + 0.011, y1 + 0.024
    for left, right, bottom, top, trim_left, trim_right in (
        (x0 + 0.105, divider_x - 0.018, 0.414, 0.694, True, False),
        (x0 + 0.105, x1 - 0.105, 0.095, 0.385, True, False),
        (divider_x + 0.018, x1 - 0.105, 0.414, 0.549, True, True),
        (divider_x + 0.018, x1 - 0.105, 0.549, 0.688, True, True),
    ):
        _box(
            mesh,
            left,
            right,
            trim_y0,
            trim_y1,
            top - 0.006,
            top + 0.002,
            material["edge"],
        )
        if trim_left:
            _box(
                mesh,
                left - 0.002,
                left + 0.007,
                trim_y0,
                trim_y1,
                bottom + 0.004,
                top - 0.004,
                material["edge"],
            )
        if trim_right:
            _box(
                mesh,
                right - 0.007,
                right + 0.002,
                trim_y0,
                trim_y1,
                bottom + 0.004,
                top - 0.004,
                material["edge"],
            )

    _pull(
        mesh, (x0 + divider_x - 0.018) / 2, 0.556, y1 + 0.016, material["handle"], 0.238
    )
    _pull(mesh, (x0 + x1) / 2, 0.239, y1 + 0.016, material["handle"], 0.365)

    _box(
        mesh,
        x0 + 0.05,
        x1 - 0.05,
        y1 - 0.055,
        y1 + 0.016,
        0.695,
        0.812,
        material["case"],
    )
    for z0, z1, color in (
        (0.713, 0.732, "edge"),
        (0.758, 0.778, "edge"),
    ):
        _box(
            mesh,
            x0 + 0.055,
            x1 - 0.055,
            y1 + 0.010,
            y1 + 0.027,
            z0,
            z1,
            material[color],
        )

    # Dark rim and inset turquoise top surface match the broad source panel.
    _box(mesh, x0, x1, y0, y1, 0.805, 0.820, material["case"])
    _box(
        mesh,
        x0 + 0.083,
        x1 - 0.083,
        y0 + 0.008,
        y1 - 0.006,
        0.818,
        0.830,
        material["top"],
    )
    for side in (-1, 1):
        x = x0 - 0.003 if side < 0 else x1 + 0.003
        for i in range(4):
            y = y0 + 0.022 + i * 0.169
            _box(
                mesh, x - 0.004, x + 0.004, y, y + 0.148, 0.682, 0.745, material["edge"]
            )
    return mesh


def _fit_xy(mesh):
    center_x, center_y, scale = -0.020, -0.157, 0.86
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        transformed = [
            (
                center_x + scale * (x - center_x) + 0.0078125,
                center_y + scale * (y - center_y) + 0.0078125,
                z,
            )
            for x, y, z in points
        ]
        fitted.face(transformed, material, uv)
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACING:
        return None
    if (
        tuple(values) != VALUES[name]
        or props.get("Facing") != FACING[name]
        or props.get("CustomName") != "Drawers"
        or props.get("GroupName") != "Ro-Miku MF-D01"
    ):
        raise ValueError(f"Unexpected drawer metadata for {name}")
    source = _canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Source artwork hash changed for {name}")
    material = _materials(source, name, images)
    donor = source_art["robin_furniture01_10"][1]
    images[material["case"]] = (
        donor.crop((66, 63, 86, 87)).convert("RGB").convert("RGBA")
    )
    mesh = _fit_xy(_cabinet(material))
    mesh = orient(mesh, props)
    if mesh.triangles() > 5000:
        raise ValueError(f"Drawer model exceeds budget: {name} {mesh.triangles()}")
    return (
        mesh,
        "Low teal wood dresser with two full drawers, two small upper drawers and supported dark pulls",
    )
