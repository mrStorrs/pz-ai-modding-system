"""Source-shaped steel arsenal shelves with an attached equipment cabinet."""

import hashlib
import json
import math

from PIL import Image

from estate_tabletop.light_jukebox_m1t1 import project_front
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = ("robin_furniture_light01_22", "robin_furniture_light01_23")
PREFIX = "estate_light_arsenal_shelves_"
EXPECTED = {
    "robin_furniture_light01_22": (
        "ed13713a917bd3ae8084e7bc4ef1eb41738531e48c9f0aba42ead05a13fb9ffe",
        (386, 355, 111, 142, 5, 100, 128, 256),
        "E",
    ),
    "robin_furniture_light01_23": (
        "855772c50963f3240195826b82ffef57960531fdcced71cbaf4c33cec18bd139",
        (753, 0, 111, 142, 10, 100, 128, 256),
        "S",
    ),
}
PROPERTIES = {
    name: {
        "BlocksPlacement": "",
        "CanBreak": "",
        "ContainerCapacity": "50",
        "CustomName": "Shelves",
        "Facing": facing,
        "GroupName": "Ro-MG ASS",
        "IsLow": "",
        "IsMoveAble": "",
        "ItemHeight": "42",
        "Material": "Steel",
        "PickUpWeight": "100",
        "container": "militarycrate",
        "solidtrans": "",
    }
    for name, (_, _, facing) in EXPECTED.items()
}
RGB = {
    "frame": (74, 74, 73),
    "dark": (48, 48, 50),
    "shadow": (89, 89, 92),
    "mid": (113, 113, 114),
    "steel": (149, 149, 149),
    "light": (191, 191, 191),
    "white": (200, 200, 201),
    "teal": (35, 153, 143),
    "brass": (156, 129, 96),
    "black": (60, 60, 62),
    "fascia": (94, 93, 92),
}


def add_box(mesh, bounds, material, top=None, front=None, side=None, back=None):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, color in (
        ([a, d, c, b], material),
        ([e, f, g, h], top or material),
        ([a, b, f, e], back or material),
        ([d, h, g, c], front or material),
        ([a, e, h, d], material),
        ([b, c, g, f], side or material),
    ):
        mesh.face(points, color)


def tube(mesh, start, end, radius, material, sides=8):
    mesh.segment(start, end, radius, material, sides)


def tube_path(mesh, points, radius, material, sides=8):
    for index, (start, end) in enumerate(zip(points, points[1:])):
        if index + 2 < len(points):
            direction = tuple(end[axis] - start[axis] for axis in range(3))
            length = math.sqrt(sum(value * value for value in direction))
            end = tuple(
                end[axis] + direction[axis] / length * 0.004 for axis in range(3)
            )
        tube(mesh, start, end, radius, material, sides)


def rifle(mesh, y, shelf_top, shift_x=0.0):
    """A compact firearm form stored along the rack's source-visible depth axis."""
    part = Mesh()
    z = shelf_top + 0.023
    add_box(
        part,
        (0.064, 0.152, y - 0.108, y - 0.043, z - 0.027, z + 0.046),
        "dark",
        top="shadow",
        side="black",
    )
    add_box(
        part,
        (0.055, 0.177, y - 0.047, y + 0.040, z + 0.008, z + 0.066),
        "frame",
        top="light",
        side="dark",
    )
    add_box(part, (0.135, 0.158, y + 0.023, y + 0.132, z + 0.031, z + 0.047), "dark")
    add_box(
        part,
        (0.049, 0.110, y - 0.010, y + 0.025, z - 0.031, z + 0.014),
        "dark",
        side="black",
    )
    mesh.add(part.transformed(dx=shift_x))


def slanted_teal_panel(mesh, y0, y1, z0, z1):
    """Closed shallow equipment panel; the upper edge leans into the rack."""
    xback, xfront = 0.125, 0.205
    lower_back = [
        (xback, y0, z0),
        (xback, y1, z0),
        (xback, y1, z1 - 0.018),
        (xback, y0, z1 - 0.018),
    ]
    upper_front = [
        (xfront, y0 + 0.032, z0 + 0.012),
        (xfront, y1 + 0.032, z0 + 0.012),
        (xfront, y1 - 0.014, z1),
        (xfront, y0 - 0.014, z1),
    ]
    mesh.face(list(reversed(lower_back)), "teal")
    mesh.face(upper_front, "teal")
    mesh.face([lower_back[0], lower_back[1], upper_front[1], upper_front[0]], "frame")
    mesh.face([lower_back[1], lower_back[2], upper_front[2], upper_front[1]], "brass")
    mesh.face([lower_back[2], lower_back[3], upper_front[3], upper_front[2]], "frame")
    mesh.face([lower_back[3], lower_back[0], upper_front[0], upper_front[3]], "dark")


def add_rack(mesh):
    x0, x1 = -0.2251, 0.2169
    y0, y1 = -0.6587, 0.2751
    # The open steel rack is the source's taller/deeper assembly.
    # Four corner uprights and intermediate braces define the real open frame.
    for x in (x0 + 0.006, x1 - 0.024):
        for y in (y0 + 0.008, y1 - 0.024):
            add_box(
                mesh,
                (x, x + 0.018, y, y + 0.018, 0.012, 1.212),
                "frame",
                top="light",
                front="mid",
                side="dark",
            )
    for y in (y0 + 0.20, y0 + 0.48, y0 + 0.76):
        add_box(
            mesh,
            (x1 - 0.025, x1 - 0.003, y, y + 0.014, 0.02, 1.195),
            "brass",
            top="light",
            front="frame",
            side="dark",
        )
    shelf_z = (0.13, 0.42, 0.71, 1.00)
    for bottom in shelf_z:
        top = bottom + 0.034
        add_box(
            mesh,
            (x0 - 0.002, x1 + 0.002, y0 - 0.002, y1 + 0.002, bottom, top),
            "frame",
            top="shadow",
            front="dark",
            side="mid",
        )
        # A thin brass-colored retaining rail follows the visible +X shelf edge.
        add_box(
            mesh,
            (x1 - 0.003, x1 + 0.009, y0 + 0.014, y1 - 0.014, top - 0.002, top + 0.014),
            "brass",
            top="light",
            front="brass",
            side="dark",
        )
        for xa, xb in ((x0 - 0.005, x0 + 0.012), (x1 - 0.013, x1 + 0.004)):
            add_box(
                mesh,
                (xa, xb, y0 + 0.016, y1 - 0.016, bottom - 0.072, top + 0.046),
                "fascia",
                top="steel",
            )
        # Three observed repeated gear forms occupy each shelf level.
        for y in (-0.505, -0.245, 0.015):
            rifle(mesh, y, top + 0.002, 0.060)
        # One teal equipment face is repeated at the far end of each level.
        slanted_teal_panel(mesh, 0.105, 0.252, top - 0.002, top + 0.13)
        # Narrow compartment dividers leave actual open bays between gear.
        for y in (-0.37, -0.105):
            add_box(
                mesh,
                (x0 + 0.018, x1 - 0.025, y, y + 0.012, top - 0.003, top + 0.13),
                "frame",
                top="light",
                front="mid",
                side="dark",
            )
    # Only perimeter rails cross the top; the source has open air between them.
    for y in (y0 - 0.002, y1 - 0.016):
        add_box(
            mesh,
            (x0 - 0.002, x1 + 0.002, y, y + 0.018, 1.180, 1.204),
            "frame",
            top="light",
            front="dark",
            side="mid",
        )
    add_box(
        mesh,
        (x0 - 0.003, x1 + 0.003, y0 - 0.004, y1 + 0.004, 0.0, 0.045),
        "dark",
        top="frame",
        front="shadow",
        side="mid",
    )


def add_cabinet(mesh):
    x0, x1 = -0.1003, 0.3243
    y0, y1 = -0.0195, 0.5033
    ztop = 0.9240
    add_box(
        mesh,
        (x0, x1, y0, y1, 0.018, ztop),
        "shadow",
        top="light",
        front="white",
        side="frame",
        back="frame",
    )
    add_box(
        mesh,
        (x0 - 0.008, x1 + 0.008, y0 - 0.006, y1 + 0.008, 0.0, 0.064),
        "dark",
        top="frame",
        front="mid",
        side="dark",
    )
    # Two closed front doors retain the seam, raised borders, vents, and fittings.
    for z0, z1 in ((0.074, 0.474), (0.486, 0.860)):
        add_box(
            mesh,
            (x0 + 0.018, x1 - 0.018, y1 - 0.004, y1 + 0.008, z0, z1),
            "steel",
            top="light",
            front="white",
            side="frame",
        )
        for x in (x0 + 0.030, x1 - 0.030):
            add_box(
                mesh,
                (x, x + 0.010, y1 + 0.006, y1 + 0.013, z0 + 0.015, z1 - 0.015),
                "mid",
            )
    add_box(
        mesh, (x0 + 0.014, x1 - 0.014, y1 - 0.003, y1 + 0.015, 0.475, 0.486), "dark"
    )
    # The source has turquoise edge piping and a split vertical grab rail.
    tube(
        mesh,
        (x1 - 0.072, y1 + 0.019, 0.13),
        (x1 - 0.072, y1 + 0.019, 0.845),
        0.009,
        "teal",
        8,
    )
    for z in (0.16, 0.81):
        add_box(
            mesh,
            (x1 - 0.094, x1 - 0.050, y1 + 0.010, y1 + 0.025, z - 0.010, z + 0.010),
            "frame",
            top="light",
            front="brass",
        )
    for z in (0.30, 0.70):
        for offset in (0.0, 0.038, 0.076):
            add_box(
                mesh,
                (
                    x0 + 0.245,
                    x0 + 0.330,
                    y1 + 0.004,
                    y1 + 0.012,
                    z + offset,
                    z + offset + 0.006,
                ),
                "dark",
            )
        add_box(
            mesh,
            (x0 + 0.224, x0 + 0.239, y1 + 0.005, y1 + 0.014, z + 0.024, z + 0.064),
            "teal",
        )
    # Teal piping wraps over the cabinet's exposed +X side and down to the base.
    px = x1 + 0.001
    path = [
        (px, 0.442, 0.905),
        (px, 0.465, 0.875),
        (px, 0.465, 0.64),
        (px, 0.465, 0.49),
        (px, 0.465, 0.24),
        (px, 0.440, 0.16),
        (px, 0.345, 0.115),
        (px, 0.240, 0.115),
    ]
    tube_path(mesh, (path[0], path[1], path[4], *path[5:]), 0.008, "teal", 6)
    # A low steel outrigger is attached to the cabinet and carries the short teal line.
    add_box(
        mesh,
        (-0.332, x0 + 0.100, y1 - 0.018, y1 + 0.018, 0.195, 0.235),
        "frame",
        top="light",
        front="teal",
    )
    tube(
        mesh,
        (-0.322, y1 + 0.020, 0.219),
        (x0 + 0.090, y1 + 0.020, 0.219),
        0.006,
        "teal",
        8,
    )
    # Exposed cabinet-side bands and real mounting feet preserve its base contour.
    for z in (0.13, 0.235):
        add_box(
            mesh, (x1 - 0.002, x1 + 0.010, y0 + 0.03, y1 - 0.03, z, z + 0.009), "teal"
        )
    for y in (y0 + 0.04, y1 - 0.055):
        add_box(
            mesh,
            (x0 + 0.014, x0 + 0.060, y, y + 0.045, 0.0, 0.025),
            "frame",
            top="light",
        )


def materialize(mesh, materials):
    result = Mesh()
    for points, material, uv in mesh.faces:
        result.face(points, materials[material], uv)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both source orientations are required")
    expected_hash, expected_values, facing = EXPECTED[name]
    if tuple(values) != expected_values or props != PROPERTIES[name]:
        raise ValueError("Approved source metadata changed: " + name)
    source_values, crop = source_art[name]
    if tuple(source_values) != expected_values:
        raise ValueError("Approved source atlas coordinates changed: " + name)
    digest = hashlib.sha256(
        json.dumps(list(expected_values[2:])).encode() + crop.convert("RGBa").tobytes()
    ).hexdigest()
    if digest != expected_hash:
        raise ValueError("Approved source artwork changed: " + name)
    materials = {}
    for material, color in RGB.items():
        key = PREFIX + name.rsplit("_", 1)[1] + "_" + material
        materials[material] = key
        if key not in images:
            images[key] = Image.new("RGBA", (8, 8), color + (255,))
    if facing == "E":
        offset, angle = (0.0625, -0.0625), -90
    else:
        offset, angle = (-0.164, -0.164), 0
    rack = Mesh()
    add_rack(rack)
    cabinet = Mesh()
    add_cabinet(cabinet)
    cabinet = materialize(
        cabinet.transformed(dx=offset[0], dy=offset[1]).transformed(angle), materials
    )
    key = f"estate_rack_{name}_source"
    field = Image.new("RGBA", (128, 256), (63, 64, 60, 255))
    field.alpha_composite(image, (values[4], values[5]))
    images[key] = field
    rack = materialize(rack.transformed(angle), materials)
    mesh = project_front(rack, key, set(materials.values()) - {materials["fascia"]})
    mesh.add(project_front(cabinet, key, {materials["teal"], materials["black"]}))
    if mesh.triangles() > 1500:
        raise ValueError("Triangle budget exceeded: " + str(mesh.triangles()))
    return (
        mesh,
        "Four-tier open steel gear rack joined to a two-door teal-piped equipment cabinet, with repeated stored firearm-like gear and real shelf bays",
    )
