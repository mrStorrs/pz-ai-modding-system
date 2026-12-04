"""Finite three-head Track Light W fixtures for Estate 39."""

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = ("robin_light_38", "robin_light_39")
HASHES = {
    "robin_light_38": "2499b6fc6c7a22b54b81b55a4b25f2fe620b7d4c11fb0e5491892849d51f127e",
    "robin_light_39": "17bdeeb35cd7df7e06fbc8f3b04d00c4df6510bdf0d9e752a11f4916cd373e80",
}
VALUES = {
    "robin_light_38": (597, 974, 61, 40, 7, 9, 128, 256),
    "robin_light_39": (663, 897, 61, 40, 58, 10, 128, 256),
}
PROPERTIES = {
    "robin_light_38": {
        "CustomName": "Wall Lamp",
        "Facing": "E",
        "ForceSingleItem": "",
        "GroupName": "Track Light W",
        "IsHigh": "",
        "IsMoveAble": "",
        "LightRadius": "3",
        "MoveType": "WallObject",
        "PickUpWeight": "10",
        "attachedW": "",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "lightswitch": "",
    },
    "robin_light_39": {
        "CustomName": "Wall Lamp",
        "Facing": "S",
        "ForceSingleItem": "",
        "GroupName": "Track Light W",
        "IsHigh": "",
        "IsMoveAble": "",
        "LightRadius": "3",
        "MoveType": "WallObject",
        "PickUpWeight": "10",
        "attachedN": "",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "lightswitch": "",
    },
}
WALL_Z = -0.5
TOP_Z = 2.34
SIDES = 10


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), (*color, 255))
    return key


def box(mesh, bounds, top, side, bottom):
    x0, x1, y0, y1, z0, z1 = bounds
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    faces = (
        ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], bottom),
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top),
        ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], side),
        ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side),
        ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], side),
        ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], side),
    )
    for points, key in faces:
        mesh.face(points, key, uv)


def cylinder(mesh, center, rings, side_keys, top_key, bottom_key, sides=SIDES):
    x, y = center
    ring_points = [
        [
            (
                x + radius * math.cos(i * math.tau / sides),
                y + radius * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, radius in rings
    ]
    mesh.face(list(reversed(ring_points[0])), bottom_key)
    mesh.face(ring_points[-1], top_key)
    for ring_index, key in enumerate(side_keys):
        lower, upper = ring_points[ring_index], ring_points[ring_index + 1]
        for i in range(sides):
            j = (i + 1) % sides
            # Wrap the sampled barrel grain continuously around the lens housing.
            left = (1 + math.cos(i * math.tau / sides)) / 2
            right = (1 + math.cos(j * math.tau / sides)) / 2
            mesh.face([lower[i], lower[j], upper[j], upper[i]], key,
                      [(left, 1), (right, 1), (right, 0), (left, 0)])


def build(images, name, source):
    p = "estate_" + name + "_"
    wood = material(images, p + "wood", (127, 91, 45))
    rail_top = material(images, p + "rail_highlight", (188, 146, 96))
    rail_dark = material(images, p + "rail_shadow", (113, 82, 38))
    amber = p + "lamp_body"
    metal = p + "mount_metal"
    dark_metal = material(images, p + "mount_shadow", (85, 85, 85))
    silver = p + "mount_edge"
    lens = p + "lens_band"
    black = p + "lamp_rim"

    donor = source if name == NAMES[0] else source.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    for key, bounds in (
        (amber, (16, 28, 25, 35)),
        (black, (18, 37, 23, 38)),
        (lens, (16, 35, 25, 37)),
        (metal, (18, 25, 24, 27)),
        (silver, (19, 24, 23, 25)),
    ):
        patch = donor.crop(bounds).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError(f"Track lamp material samples cross the sprite edge: {key}")
        images[key] = patch.convert("RGB").convert("RGBA")

    mesh = Mesh()
    if name == "robin_light_38":
        # E-facing fixture lies on X=-0.5 and runs down the source's Y axis.
        track = (-0.498, -0.445, -0.40, 0.39, 2.285, 2.33)
        stations = ((-0.50, 0.228), (-0.50, -0.053), (-0.50, -0.334))
        body_offset = (0.155, 0.0)
        plate_axis = "y"
        plate_half = 0.033
        facing_z = 0.0
    else:
        # S-facing fixture lies on Y=-0.5 and runs down the source's X axis.
        track = (-0.54, 0.34, -0.498, -0.445, 2.285, 2.33)
        stations = ((-0.381, -0.50), (-0.100, -0.50), (0.181, -0.50))
        body_offset = (0.0, 0.155)
        plate_axis = "x"
        plate_half = 0.032
        facing_z = -0.015

    box(mesh, track, wood, rail_top, rail_dark)
    x0, x1, y0, y1, _, _ = track
    if plate_axis == "y":
        trim = (x1 - 0.004, x1 + 0.002, y0 + 0.002, y1 - 0.002)
    else:
        trim = (x0 + 0.002, x1 - 0.002, y1 - 0.004, y1 + 0.002)
    inlay = material(images, p + "rail_inlay", donor.getpixel((12, 25))[:3])
    box(mesh, (*trim, 2.293, 2.305), inlay, inlay, rail_dark)
    for wall_x, wall_y in stations:
        bx = wall_x + body_offset[0]
        by = wall_y + body_offset[1]
        if plate_axis == "y":
            box(
                mesh,
                (
                    wall_x,
                    wall_x + 0.066,
                    wall_y - plate_half,
                    wall_y + plate_half,
                    2.25,
                    2.345,
                ),
                metal,
                dark_metal,
                dark_metal,
            )
            box(
                mesh,
                (
                    wall_x + 0.012,
                    bx + 0.010,
                    wall_y - 0.022,
                    wall_y + 0.022,
                    2.285,
                    TOP_Z - .012,
                ),
                silver,
                metal,
                dark_metal,
            )
            box(
                mesh,
                (
                    wall_x + 0.065,
                    wall_x + 0.070,
                    wall_y - 0.009,
                    wall_y + 0.009,
                    2.265,
                    2.335,
                ),
                silver,
                silver,
                metal,
            )
        else:
            box(
                mesh,
                (
                    wall_x - plate_half,
                    wall_x + plate_half,
                    wall_y,
                    wall_y + 0.066,
                    2.25,
                    2.345,
                ),
                metal,
                dark_metal,
                dark_metal,
            )
            box(
                mesh,
                (
                    wall_x - 0.022,
                    wall_x + 0.022,
                    wall_y + 0.012,
                    by + 0.010,
                    2.285,
                    TOP_Z - .012,
                ),
                silver,
                metal,
                dark_metal,
            )
            box(
                mesh,
                (
                    wall_x - 0.009,
                    wall_x + 0.009,
                    wall_y + 0.065,
                    wall_y + 0.070,
                    2.265,
                    2.335,
                ),
                silver,
                silver,
                metal,
            )

        rings = (
            (2.20, 0.044),
            (2.22, 0.048),
            (2.236, 0.05),
            (2.295, 0.055),
            (TOP_Z, 0.052),
        )
        cylinder(
            mesh,
            (bx, by),
            rings,
            (black, lens, amber, metal),
            metal,
            black,
        )
    if facing_z:
        mesh.faces = [
            ([(x, y, z + facing_z) for x, y, z in points], material_key, uv)
            for points, material_key, uv in mesh.faces
        ]
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both exact Track Light W source facings are required")
    if props != PROPERTIES[name] or tuple(values) != VALUES[name]:
        raise ValueError("Track Light W metadata or canvas packing changed")
    for sprite in NAMES:
        src_values, src_image = source_art[sprite]
        if (
            tuple(src_values) != VALUES[sprite]
            or source_hash(src_values, src_image) != HASHES[sprite]
        ):
            raise ValueError("Approved Track Light W source image changed: " + sprite)
    if source_hash(values, image) != HASHES[name]:
        raise ValueError("Approved Track Light W source image changed: " + name)
    mesh = build(images, name, image)
    if mesh.triangles() > 5000:
        raise ValueError("Triangle budget exceeded")
    return (
        mesh,
        "Three source-shaped down-facing barrel lamps on a horizontal brown track, with silver wall plates and projecting metal lamp arms. E and S versions contact their respective wall planes; hidden fasteners and reverse finishes are inferred.",
    )
