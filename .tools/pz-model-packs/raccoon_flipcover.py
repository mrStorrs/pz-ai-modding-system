"""Open domestic oven with an upright hob cover and exposed rear service chassis."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv
from raccoon_place_settings import vessel


def palette(images, art):
    c = {
        key: material(images, "raccoon_flipcover_" + key, rgb)
        for key, rgb in {
            "steel": (139, 145, 137),
            "edge": (180, 187, 176),
            "inside": (65, 70, 63),
            "dark": (36, 40, 34),
            "knob": (52, 57, 49),
            "wire": (30, 33, 28),
            "foot": (97, 76, 51),
            "glass": (76, 81, 69),
            "grate": (91, 84, 69),
        }.items()
    }
    key = "raccoon_flipcover_source_finish"
    if key not in images:
        images[key] = (
            ImageEnhance.Brightness(
                art["shisan_furnace_32"][1].crop((90, 102, 99, 125))
            )
            .enhance(1.08)
            .resize((20, 48), Image.Resampling.BICUBIC)
        )
    c["finish"] = key
    return c


def body(mesh, c):
    for x in (-0.335, 0.315):
        for y in (-0.295, 0.275):
            mesh.box(x, x + 0.020, y, y + 0.020, 0, 0.045, c["foot"])
    for x in (-0.36, 0.335):
        mesh.box(x, x + 0.025, -0.32, 0.32, 0.04, 1.045, c["finish"])
    mesh.box(-0.335, 0.335, -0.32, 0.32, 0.04, 0.17, c["finish"])
    mesh.box(-0.335, 0.335, -0.32, 0.32, 0.97, 1.045, c["steel"])
    # The oven box is closed independently of the exposed rear chassis.
    mesh.box(-0.30, 0.30, -0.245, 0.285, 0.18, 0.205, c["inside"])
    mesh.box(-0.30, 0.30, -0.245, -0.225, 0.205, 0.91, c["inside"])
    for x in (-0.30, 0.28):
        mesh.box(x, x + 0.02, -0.225, 0.285, 0.205, 0.91, c["inside"])
    mesh.box(-0.30, 0.30, -0.245, 0.285, 0.91, 0.93, c["inside"])
    for x in (-0.335, 0.295):
        mesh.box(x, x + 0.04, 0.285, 0.33, 0.17, 0.94, c["edge"])
    mesh.box(-0.295, 0.295, 0.285, 0.33, 0.17, 0.215, c["edge"])
    mesh.box(-0.335, 0.335, 0.285, 0.33, 0.89, 1.045, c["steel"])
    for i in range(5):
        x = -0.265 + i * 0.132
        mesh.segment((x, 0.331, 0.987), (x, 0.352, 0.987), 0.024, c["knob"], 10)
        mesh.box(x - 0.003, x + 0.003, 0.353, 0.355, 0.979, 0.995, c["edge"])
    for z in (0.32, 0.43, 0.54, 0.65, 0.76):
        for x in (-0.281, 0.272):
            mesh.box(x, x + 0.009, -0.21, 0.26, z, z + 0.010, c["edge"])
    for x in (-0.27, 0.27):
        mesh.segment((x, -0.20, 0.328), (x, 0.25, 0.328), 0.007, c["edge"], 6)
    for i in range(9):
        y = -0.20 + i * 0.055
        mesh.segment((-0.27, y, 0.328), (0.27, y, 0.328), 0.005, c["edge"], 6)
    planar_uv(mesh, c["finish"], 0.5)


def hob(mesh, c):
    mesh.box(-0.35, 0.35, -0.31, 0.30, 1.045, 1.065, c["edge"])
    for x in (-0.17, 0.17):
        for y in (-0.155, 0.145):
            mesh.box(
                x - 0.155, x + 0.155, y - 0.135, y + 0.135, 1.065, 1.074, c["steel"]
            )
            for r in (0.046, 0.080):
                vessel(
                    mesh,
                    x,
                    y,
                    ((r, 1.075), (r, 1.082), (r - 0.007, 1.082), (r - 0.007, 1.075)),
                    c["dark"],
                    12,
                )
            mesh.frustum(x, y, 1.074, 0.037, 0.037, 0.016, c["edge"], 12)
            for dx in (-0.14, 0.14):
                mesh.box(
                    x + dx - 0.005,
                    x + dx + 0.005,
                    y - 0.135,
                    y + 0.135,
                    1.074,
                    1.084,
                    c["grate"],
                )
            for dy in (-0.135, 0.135):
                mesh.box(
                    x - 0.145,
                    x + 0.145,
                    y + dy - 0.005,
                    y + dy + 0.005,
                    1.074,
                    1.084,
                    c["grate"],
                )
    mesh.box(-0.35, 0.35, -0.335, -0.31, 1.08, 1.79, c["finish"])
    for x in (-0.35, 0.34):
        mesh.box(x, x + 0.01, -0.34, -0.305, 1.08, 1.80, c["edge"])
    for z in (1.08, 1.79):
        mesh.box(-0.34, 0.34, -0.34, -0.305, z, z + 0.01, c["edge"])
    for x in (-0.29, 0.23):
        mesh.segment((x, -0.30, 1.075), (x + 0.06, -0.30, 1.075), 0.018, c["edge"], 8)
    planar_uv(mesh, c["finish"], 0.5)


def door(mesh, c):
    panel = Mesh()
    panel.box(-0.31, 0.31, 0, 0.58, 0, 0.025, c["steel"])
    panel.box(-0.245, 0.245, 0.075, 0.50, 0.025, 0.032, c["glass"])
    for x in (-0.31, 0.295):
        panel.box(x, x + 0.015, 0, 0.58, 0.025, 0.048, c["edge"])
    for y in (0, 0.565):
        panel.box(-0.295, 0.295, y, y + 0.015, 0.025, 0.048, c["edge"])
    for x in (-0.23, 0.23):
        panel.box(x - 0.010, x + 0.010, 0.535, 0.555, -0.045, 0, c["edge"])
    panel.segment((-0.23, 0.545, -0.045), (0.23, 0.545, -0.045), 0.014, c["edge"], 8)
    angle = math.radians(24)
    for points, color, uv in panel.faces:
        mesh.face(
            [
                (
                    x,
                    0.33 + y * math.cos(angle) - z * math.sin(angle),
                    0.205 + y * math.sin(angle) + z * math.cos(angle),
                )
                for x, y, z in points
            ],
            color,
            uv,
        )
    for x in (-0.30, 0.30):
        mesh.segment((x, 0.30, 0.22), (x, 0.49, 0.29), 0.014, c["edge"], 8)
        mesh.segment((x, 0.30, 0.22), (x, 0.30, 0.40), 0.010, c["edge"], 6)


def rear(mesh, c):
    mesh.box(-0.335, 0.335, -0.34, -0.32, 0.04, 0.30, c["finish"])
    for x in (-0.335, 0.31):
        mesh.box(x, x + 0.025, -0.34, -0.32, 0.30, 1.045, c["edge"])
    mesh.box(-0.31, 0.31, -0.34, -0.32, 1.00, 1.045, c["edge"])
    mesh.box(-0.12, 0.12, -0.355, -0.265, 0.66, 0.97, c["finish"])
    path = [
        (-0.14, -0.345, 0.98),
        (-0.24, -0.35, 0.84),
        (-0.26, -0.35, 0.54),
        (-0.22, -0.35, 0.36),
        (-0.08, -0.35, 0.33),
        (0.08, -0.35, 0.40),
        (0.13, -0.35, 0.56),
        (0.06, -0.35, 0.69),
    ]
    for a, b in zip(path, path[1:]):
        mesh.segment(a, b, 0.008, c["wire"], 6)
    path = [
        (0.14, -0.347, 0.93),
        (0.23, -0.35, 0.81),
        (0.24, -0.35, 0.53),
        (0.17, -0.35, 0.35),
        (-0.04, -0.35, 0.38),
        (-0.09, -0.35, 0.56),
        (-0.06, -0.35, 0.70),
    ]
    for a, b in zip(path, path[1:]):
        mesh.segment(a, b, 0.006, c["wire"], 6)
    for x in (-0.28, 0.28):
        for z in (0.32, 0.98):
            mesh.segment((x, -0.341, z), (x, -0.349, z), 0.010, c["dark"], 8)
    planar_uv(mesh, c["finish"], 0.5)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furnace_{i}" for i in (32, 33, 38, 39)
    }:
        return None
    if source_art is None:
        raise ValueError("Flip-cover oven requires its source finish")
    c = palette(images, source_art)
    mesh = Mesh()
    body(mesh, c)
    hob(mesh, c)
    door(mesh, c)
    rear(mesh, c)
    return (
        orient(mesh, props),
        "Raccoon reference open flip-cover oven with wire rack and exposed rear service chassis",
    )
