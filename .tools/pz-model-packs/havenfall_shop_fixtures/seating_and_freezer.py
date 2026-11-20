"""HavenFall upholstered seats and continuous glass freezer counter."""

from math import cos, pi, sin

import numpy as np

from PIL import Image

from begonia_furniture import chamfer, extrude_yz
from cathaya_radioactive_barrel import field_uv, padded
from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh
from nearest_pixels import nearest_pixels

OWNER = "HavenFall"
PREFIX = "havenfall_seating_freezer_"
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
SOURCE_FIT = {
    "chair": (
        (1.169, 0.961, 1.112),
        {
            "S": (-0.039, -0.018),
            "E": (-0.018, -0.039),
            "N": (-0.039, 0.008),
            "W": (-0.018, -0.008),
        },
    ),
    "couch": (
        (0.964, 0.961, 1.112),
        {
            "S": (-0.046, 0),
            "E": (-0.039, -0.057),
            "N": (-0.021, 0.055),
            "W": (0.036, 0),
        },
    ),
    "freezer": ((1.315, 1, 0.74), {"S": (0, 0), "E": (0, 0)}),
}
COLORS = {
    "frame": (82, 51, 42, 255),
    "fabric": (122, 125, 89, 255),
    "seat": (143, 145, 107, 255),
    "welt": (96, 98, 67, 255),
    "wood": (96, 82, 62, 255),
    "enamel": (195, 191, 163, 255),
    "glaze": (135, 154, 165, 131),
    "rubber": (56, 65, 63, 255),
    "rail": (131, 153, 158, 255),
    "interior": (118, 143, 148, 255),
    "lining": (169, 177, 161, 255),
}


def rounded_outline(x0, x1, y0, y1, radius):
    return [
        (
            x + radius * cos(angle + step * pi / 6),
            y + radius * sin(angle + step * pi / 6),
        )
        for x, y, angle in (
            (x1 - radius, y0 + radius, -pi / 2),
            (x1 - radius, y1 - radius, 0),
            (x0 + radius, y1 - radius, pi / 2),
            (x0 + radius, y0 + radius, pi),
        )
        for step in range(4)
    ]


def cushion(mesh, x0, x1, y0, y1, z0, z1, radius, key):
    edge = min(radius * 0.53, (z1 - z0) * 0.3)
    rings = [
        [
            (x, y, z)
            for x, y in rounded_outline(
                x0 + offset, x1 - offset, y0 + offset, y1 - offset, radius - offset
            )
        ]
        for z, offset in (
            (z0, edge),
            (z0 + edge * 0.3, edge * 0.32),
            (z0 + edge, 0),
            (z1 - edge, 0),
            (z1 - edge * 0.3, edge * 0.32),
            (z1, edge),
        )
    ]
    mesh.face(rings[0][::-1], key)
    for a, b in zip(rings, rings[1:]):
        for j in range(len(a)):
            k = (j + 1) % len(a)
            mesh.face([a[j], a[k], b[k], b[j]], key)
    mesh.face(rings[-1], key)


def upholstered(width, multiple):
    mesh = Mesh()
    ends = (-width / 2, width / 2)
    chamfer(
        mesh,
        ends[0] + 0.030,
        ends[1] - 0.030,
        -0.42,
        0.42,
        0,
        0.125,
        0.065,
        PREFIX + "frame",
    )
    cushion(mesh, *ends, -0.435, 0.433, 0.092, 0.403, 0.080, PREFIX + "fabric")
    # Both arms remain attached to the frame and receive individually rounded caps.
    for x in (ends[0] + 0.016, ends[1] - 0.183):
        cushion(
            mesh, x, x + 0.167, -0.362, 0.405, 0.21, 0.523, 0.073, PREFIX + "fabric"
        )
        cushion(
            mesh,
            x - 0.012,
            x + 0.179,
            -0.368,
            0.407,
            0.452,
            0.548,
            0.065,
            PREFIX + "seat",
        )
    cushion(
        mesh,
        ends[0] + 0.042,
        ends[1] - 0.042,
        -0.427,
        -0.202,
        0.298,
        0.719,
        0.087,
        PREFIX + "fabric",
    )
    for i in range(multiple):
        bounds = [ends[0] + 0.159, ends[1] - 0.159]
        if multiple == 2:
            bounds[1 if i == 0 else 0] = -0.010 if i == 0 else 0.010
        l, r = bounds
        cushion(mesh, l, r, -0.270, 0.337, 0.325, 0.473, 0.083, PREFIX + "seat")
        back_left = l - 0.046 if multiple == 1 or i == 0 else l
        back_right = r + 0.046 if multiple == 1 or i == 1 else r
        cushion(
            mesh,
            back_left,
            back_right,
            -0.415,
            -0.145,
            0.411,
            0.768,
            0.094,
            PREFIX + "seat",
        )
    return mesh


def tray(mesh, x0, x1, y0, y1, z):
    def outline(a, b, c, d, h):
        return [(a, c, h), (b, c, h), (b, d, h), (a, d, h)]

    bottom = outline(x0 + 0.014, x1 - 0.014, y0 + 0.014, y1 - 0.014, z)
    outside = outline(x0, x1, y0, y1, z + 0.054)
    rim = outline(x0 + 0.010, x1 - 0.010, y0 + 0.010, y1 - 0.010, z + 0.054)
    inside = outline(x0 + 0.022, x1 - 0.022, y0 + 0.022, y1 - 0.022, z + 0.008)
    mesh.face(bottom[::-1], PREFIX + "interior")
    for lower, upper, color in (
        (bottom, outside, "interior"),
        (outside, rim, "rail"),
        (rim, inside, "rail"),
    ):
        for j in range(4):
            k = (j + 1) % 4
            mesh.face([lower[j], lower[k], upper[k], upper[j]], PREFIX + color)
    mesh.face(inside, PREFIX + "interior")


def freezer():
    mesh = Mesh()
    x0, x1 = -0.644, 0.644
    mesh.box(x0 + 0.024, x1 - 0.024, -0.414, 0.378, 0.034, 0.097, PREFIX + "rubber")
    for x in (x0 + 0.041, x1 - 0.087):
        for y in (-0.399, 0.341):
            mesh.box(x, x + 0.046, y, y + 0.038, 0, 0.116, PREFIX + "lining")
    chamfer(mesh, x0, x1, -0.440, 0.415, 0.071, 0.530, 0.024, PREFIX + "enamel")
    chamfer(
        mesh,
        x0 - 0.016,
        x1 + 0.016,
        -0.456,
        0.439,
        0.459,
        0.524,
        0.026,
        PREFIX + "lining",
    )
    mesh.box(x0 + 0.016, x1 - 0.016, -0.421, 0.405, 0.508, 0.563, PREFIX + "interior")
    # The front cants inward as it rises, with two visible shelves behind it.
    yz = ((-0.423, 0.526), (0.398, 0.527), (0.265, 1.235), (-0.422, 1.211))
    for x in (x0 + 0.012, x1 - 0.031):
        extrude_yz(mesh, x, x + 0.019, yz, PREFIX + "glaze")
    extrude_yz(
        mesh,
        x0 + 0.027,
        x1 - 0.023,
        ((0.388, 0.533), (0.405, 0.533), (0.276, 1.234), (0.259, 1.234)),
        PREFIX + "glaze",
    )
    mesh.box(x0 + 0.024, x1 - 0.024, -0.421, 0.266, 1.194, 1.222, PREFIX + "glaze")
    mesh.box(x0 + 0.024, x1 - 0.024, -0.433, -0.417, 0.555, 1.218, PREFIX + "glaze")
    for height, near, far in ((0.700, 0.351, -0.018), (0.876, -0.018, -0.378)):
        mesh.box(
            x0 + 0.014,
            x1 - 0.014,
            far,
            near,
            height - 0.023,
            height,
            PREFIX + "interior",
        )
        mesh.box(
            x0 + 0.011,
            x1 - 0.011,
            near - 0.024,
            near + 0.008,
            height - 0.025,
            height + 0.004,
            PREFIX + "rail",
        )
        mesh.box(
            x0 + 0.017,
            x1 - 0.017,
            far - 0.041,
            far + 0.006,
            height - 0.042,
            height + 0.003,
            PREFIX + "rail",
        )
        for i in range(6):
            span = (x1 - x0 - 0.070) / 6
            left = x0 + 0.035 + i * span
            tray(
                mesh,
                left,
                left + span - 0.012,
                far + 0.025,
                near - 0.019,
                height - 0.003,
            )
    for x in (x0 + 0.010, x1 - 0.010):
        for (y, z), (v, w) in zip(yz, yz[1:] + yz[:1]):
            mesh.segment((x, y, z), (x, v, w), 0.017, PREFIX + "rail", 6)
    for y, z in yz:
        mesh.segment((x0 + 0.004, y, z), (x1 - 0.004, y, z), 0.019, PREFIX + "rail", 6)
    return mesh


def paint_glaze(mesh, name, values, original, images):
    width, height = original.size
    picked = {
        (x, y): pixel[:3]
        for y in range(height)
        for x in range(width)
        if (pixel := original.getpixel((x, y)))[3] >= 98
        and pixel[2] >= pixel[0] - 5
        and max(pixel[:3]) <= 187
    }
    closest = nearest_pixels(list(picked), width, height)
    field = Image.new("RGBA", original.size)
    field.putdata(
        [
            tuple(
                round(0.92 * c / 0.795 + 0.08 * default)
                for c, default in zip(picked[pt], (135, 154, 165))
            )
            + (131,)
            for pt in closest
        ]
    )
    key = PREFIX + name + "_glass"
    images[key] = padded(field)
    result = []
    origin_x, origin_y = values[4:6]
    for points, material, uv in mesh.faces:
        if material == PREFIX + "glaze":
            a, b, c = np.asarray(points[:3])
            normal = np.cross(b - a, c - a)
            if sum(n * c for n, c in zip(normal, (0.612, 0.612, 0.5))) > 1e-10:
                uv = [
                    field_uv(
                        min(1, max(0, (64 + 64 * (x - y) - origin_x) / width)),
                        min(
                            1,
                            max(
                                0,
                                (224 + 32 * (x + y) - 78.383666 * z - origin_y)
                                / height,
                            ),
                        ),
                        width,
                        height,
                    )
                    for x, y, z in points
                ]
                material = key
        result.append((points, material, uv))
    mesh.faces = result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER:
        return None
    group, tag = name.rsplit("_", 1)
    if group not in {"HavenFall-overlay-01", "HavenFall-refrigeration-01"}:
        return None
    number = int(tag)
    if group.endswith("overlay-01") and number not in {*range(40, 44), *range(48, 56)}:
        return None
    if group.endswith("refrigeration-01") and number not in (8, 9, 12, 13):
        return None
    is_cold = group.endswith("refrigeration-01")
    for key, rgba in COLORS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), rgba)
    facing = props["Facing"]
    rotation = ANGLES[facing]
    if is_cold:
        kind = "freezer"
        mesh = freezer()
        description = "Two-cell ivory display freezer with sloped glazing, metal frame and visible chilled shelves"
    elif number >= 48:
        kind = "couch"
        mesh = upholstered(1.79, 2)
        description = "Two-cell worn upholstered couch with separate rounded cushions, roll arms and low dark base"
    else:
        kind = "chair"
        mesh = upholstered(0.831, 1)
        description = "Worn upholstered chair with rounded fabric arms, separate seat and back cushion and low wood base"
    (sx, sy, sz), offsets = SOURCE_FIT[kind]
    dx, dy = offsets[facing]
    mesh.faces = [
        ([(sx * x, sy * y, sz * z) for x, y, z in points], key, uv)
        for points, key, uv in mesh.faces
    ]
    mesh = mesh.transformed(rotation, dx=dx, dy=dy)
    if "SpriteGridPos" in props:
        x, y = map(int, props["SpriteGridPos"].split(","))
        grid = ((0, 0), (1, 0)) if facing in ("N", "S") else ((0, 0), (0, 1))
        mesh = mesh.transformed(
            dx=0.5 - x if facing in ("N", "S") else 0,
            dy=0.5 - y if facing in ("E", "W") else 0,
        )
        mesh = partition(mesh, {**props, "_GridCells": grid})
    keys = {PREFIX + k for k in COLORS if not is_cold or k not in {"glaze"}}
    paint_observed_faces(mesh, name, values, image, images, keys)
    if is_cold:
        paint_glaze(mesh, name, values, image, images)
    return mesh, description
