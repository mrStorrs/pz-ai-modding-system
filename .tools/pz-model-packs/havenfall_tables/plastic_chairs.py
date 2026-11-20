"""Molded HavenFall chairs with vented backs, shaped seats, and bent steel legs."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "HavenFall"
SUFFIXES = tuple(range(24, 44)) + tuple(range(48, 52))
NAMES = {f"HavenFall-tables-01_{number}" for number in SUFFIXES}
TURN = {"S": 0, "E": 270, "N": 180, "W": 90}
PREFIX = "havenfall_molded_chair_"
BACK_MATERIAL = PREFIX + "plastic"
LEG_MATERIAL = PREFIX + "steel"
FEET_MATERIAL = PREFIX + "feet"
ANGLES = tuple(i * math.tau / 20 for i in range(20))


def signed_power(value, power):
    return math.copysign(abs(value) ** power, value)


def band(mesh, bottom, top, material):
    for i in range(len(bottom)):
        j = (i + 1) % len(bottom)
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def seat(mesh):
    def loop(width, depth, height):
        return [
            (
                width * signed_power(math.cos(angle), 0.68),
                depth * signed_power(math.sin(angle), 0.72),
                height,
            )
            for angle in ANGLES
        ]

    lower = loop(0.252, 0.228, 0.477)
    rim = loop(0.297, 0.274, 0.524)
    edge = loop(0.283, 0.261, 0.554)
    inside = loop(0.215, 0.195, 0.536)
    mesh.face(list(reversed(lower)), BACK_MATERIAL)
    band(mesh, lower, rim, BACK_MATERIAL)
    band(mesh, rim, edge, BACK_MATERIAL)
    band(mesh, edge, inside, BACK_MATERIAL)
    mesh.face(inside, BACK_MATERIAL)


def backrest(mesh):
    def outline(width, height, center, depth):
        result = []
        for angle in ANGLES:
            x = width * signed_power(math.cos(angle), 0.72)
            z = center + height * signed_power(math.sin(angle), 0.79)
            y = -0.210 - 0.24 * (z - 0.5) + 0.24 * x * x + depth
            result.append((x, y, z))
        return result

    front = outline(0.278, 0.259, 0.751, 0)
    back = outline(0.273, 0.254, 0.751, -0.037)
    vent_front = outline(0.116, 0.075, 0.685, 0)
    vent_back = outline(0.116, 0.075, 0.685, -0.037)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[i], vent_front[i], vent_front[j], front[j]], BACK_MATERIAL)
        mesh.face([back[i], back[j], vent_back[j], vent_back[i]], BACK_MATERIAL)
        mesh.face([front[i], front[j], back[j], back[i]], BACK_MATERIAL)
        mesh.face(
            [vent_front[j], vent_front[i], vent_back[i], vent_back[j]], BACK_MATERIAL
        )


def leg(mesh, xsign, ysign):
    steps = (
        (0.267, 0.250, 0, 0.015),
        (0.267, 0.250, 0.018, 0.016),
        (0.263, 0.245, 0.115, 0.013),
        (0.250, 0.231, 0.290, 0.014),
        (0.218, 0.204, 0.433, 0.016),
        (0.187, 0.169, 0.503, 0.018),
    )
    rings = [
        [
            (
                xsign * x + radius * math.cos(j * math.tau / 8),
                ysign * y + radius * math.sin(j * math.tau / 8),
                z,
            )
            for j in range(8)
        ]
        for x, y, z, radius in steps
    ]
    mesh.face(list(reversed(rings[0])), FEET_MATERIAL)
    band(mesh, rings[0], rings[1], FEET_MATERIAL)
    for bottom, top in zip(rings[1:], rings[2:]):
        band(mesh, bottom, top, LEG_MATERIAL)
    mesh.face(rings[-1], LEG_MATERIAL)


def swatch(image, values, point, fallback):
    x, y = point[0] - values[4], point[1] - values[5]
    if 0 <= x < image.width and 0 <= y < image.height:
        pixel = image.getpixel((x, y))
        if pixel[3] >= 128:
            return tuple(min(255, round(value * 1.27)) for value in pixel[:3])
    return fallback


PLASTIC_COLORS = {
    "green": (62, 122, 55),
    "red": (134, 58, 45),
    "yellow": (144, 118, 69),
    "blue": (47, 90, 153),
    "purple": (82, 55, 164),
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    group = props["GroupName"]
    color_name = next(color for color in PLASTIC_COLORS if color in group)
    mesh = Mesh()
    seat(mesh)
    seat_faces = len(mesh.faces)
    backrest(mesh)
    back_faces = len(mesh.faces)
    for xsign in (-1, 1):
        for ysign in (-1, 1):
            leg(mesh, xsign, ysign)
    adjusted = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        fitted = []
        for x, y, z in points:
            height = 0.63 * min(0.55, z) + 0.91 * max(0, z - 0.55)
            if index < seat_faces:
                position = (0.944 * x, 0.956 * y, height + 0.030)
            elif index < back_faces:
                position = (0.857 * x, 0.660 * y + 0.036, height + 0.015)
            else:
                position = (0.79 * x, 0.79 * y, height + 0.030 * min(1, z / 0.503))
            fitted.append(position)
        adjusted.face(fitted, material, uv)
    mesh = adjusted.transformed(TURN[props["Facing"]], dx=0.022, dy=0.022)

    colors = {
        BACK_MATERIAL: swatch(image, values, (60, 187), PLASTIC_COLORS[color_name]),
        LEG_MATERIAL: (44, 45, 38),
        FEET_MATERIAL: (30, 31, 29),
    }
    replacement = {
        key: f"{key}_{name}" if key == BACK_MATERIAL else key for key in colors
    }
    for key, color in colors.items():
        images[replacement[key]] = Image.new("RGBA", (1, 1), (*color, 255))
    mesh.faces = [
        (points, replacement[material], uv) for points, material, uv in mesh.faces
    ]
    paint_observed_faces(
        mesh, name, values, image, images, {replacement[BACK_MATERIAL]}
    )
    return (
        mesh,
        "Rounded molded plastic chair with a pierced backrest, dished seat, and four bent steel legs",
    )
