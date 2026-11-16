"""Stainless service cart with a three-carafe brewer, cups, tins and open storage."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_place_settings import vessel
from raccoon_bedroom import planar_uv


def palette(images, source_art):
    colors = {
        key: material(images, "raccoon_coffee_" + key, value)
        for key, value in {
            "top": (194, 197, 185),
            "steel": (153, 158, 148),
            "black": (26, 26, 23),
            "glass": (158, 155, 143),
            "glass_fill": (124, 117, 97),
            "coffee": (67, 49, 32),
            "red": (158, 43, 34),
            "blue": (44, 87, 117),
            "rim": (57, 99, 134),
            "tub": (30, 55, 83),
            "white": (227, 225, 210),
            "cream": (201, 194, 163),
            "wire": (150, 156, 146),
            "wheel": (40, 44, 42),
        }.items()
    }
    images[colors["glass"]].putalpha(190)
    images[colors["glass_fill"]].putalpha(190)
    source = source_art["shisan_furnace_13"][1]
    steel = "raccoon_coffee_brushed_steel"
    if steel not in images:
        images[steel] = source.crop((22, 78, 46, 90)).resize(
            (64, 32), Image.Resampling.BICUBIC
        )
    label = "raccoon_coffee_tin_label"
    if label not in images:
        images[label] = source.crop((7, 70, 15, 78)).resize(
            (16, 16), Image.Resampling.BICUBIC
        )
    colors["sheet"] = steel
    colors["label"] = label
    return colors


def cup(mesh, x, y, z, c):
    vessel(
        mesh,
        x,
        y,
        (
            (0.022, z),
            (0.030, z + 0.055),
            (0.033, z + 0.058),
            (0.027, z + 0.058),
            (0.023, z + 0.009),
        ),
        c["white"],
        8,
    )


def tin(mesh, x, y, z, c):
    mesh.frustum(x, y, z, 0.037, 0.037, 0.135, c["blue"], 12)
    mesh.frustum(x, y, z + 0.135, 0.040, 0.040, 0.012, c["red"], 12)
    for i in range(4):
        a = i * math.pi / 4
        b = (i + 1) * math.pi / 4
        points = [
            (x + 0.0374 * math.cos(a), y + 0.0374 * math.sin(a), z + 0.012),
            (x + 0.0374 * math.cos(b), y + 0.0374 * math.sin(b), z + 0.012),
            (x + 0.0374 * math.cos(b), y + 0.0374 * math.sin(b), z + 0.124),
            (x + 0.0374 * math.cos(a), y + 0.0374 * math.sin(a), z + 0.124),
        ]
        mesh.face(
            points,
            c["label"],
            [(i / 4, 1), ((i + 1) / 4, 1), ((i + 1) / 4, 0), (i / 4, 0)],
        )


def carafe(mesh, x, y, z, c):
    start = len(mesh.faces)
    vessel(
        mesh,
        x,
        y,
        (
            (0.046, z),
            (0.063, z + 0.012),
            (0.075, z + 0.047),
            (0.074, z + 0.102),
            (0.057, z + 0.155),
            (0.035, z + 0.183),
            (0.031, z + 0.183),
            (0.052, z + 0.151),
            (0.069, z + 0.100),
            (0.069, z + 0.049),
            (0.056, z + 0.019),
            (0.042, z + 0.009),
        ),
        c["glass"],
        10,
    )
    for i in range(start, len(mesh.faces)):
        points, mat, uv = mesh.faces[i]
        if sum(p[2] for p in points) / len(points) < z + 0.08:
            mesh.faces[i] = (points, c["glass_fill"], uv)
    mesh.frustum(x, y, z + 0.012, 0.056, 0.063, 0.065, c["coffee"], 12)
    mesh.frustum(x, y, z + 0.183, 0.039, 0.038, 0.012, c["black"], 12)
    mesh.ellipsoid(x, y, z + 0.201, 0.011, 0.011, 0.010, c["black"], 8, 4)
    handle = [
        (x + 0.053, y, z + 0.164),
        (x + 0.093, y, z + 0.171),
        (x + 0.108, y, z + 0.140),
        (x + 0.108, y, z + 0.080),
        (x + 0.086, y, z + 0.050),
        (x + 0.065, y, z + 0.063),
    ]
    for a, b in zip(handle, handle[1:]):
        mesh.segment(a, b, 0.009, c["black"], 6)
    spout = [
        (x - 0.019, y + 0.025, z + 0.170),
        (x + 0.019, y + 0.025, z + 0.170),
        (x + 0.018, y + 0.061, z + 0.185),
        (x - 0.018, y + 0.061, z + 0.185),
    ]
    mesh.face(spout, c["glass"])
    mesh.face(spout[::-1], c["glass"])


def caster(mesh, x, y, c):
    mesh.segment((x - 0.013, y, 0.034), (x + 0.013, y, 0.034), 0.034, c["wheel"], 10)
    for side in (-1, 1):
        xx = x + side * 0.017
        mesh.box(xx - 0.004, xx + 0.004, y - 0.022, y + 0.022, 0.037, 0.076, c["red"])
    mesh.box(x - 0.025, x + 0.025, y - 0.026, y + 0.026, 0.075, 0.089, c["steel"])


def frame(mesh, c):
    for x in (-0.39, 0.39):
        for y in (-0.29, 0.29):
            caster(mesh, x, y, c)
            mesh.segment((x, y, 0.085), (x, y, 0.885), 0.012, c["steel"], 8)
    mesh.box(-0.405, 0.405, -0.305, 0.305, 0.882, 0.904, c["top"])
    for y in (-0.285, 0.285):
        mesh.box(-0.39, 0.39, y - 0.009, y + 0.009, 0.190, 0.205, c["steel"])
    for x in (-0.39, 0.39):
        mesh.box(x - 0.009, x + 0.009, -0.285, 0.285, 0.190, 0.205, c["steel"])
    for i in range(18):
        x = -0.37 + i * 0.74 / 17
        mesh.segment((x, -0.275, 0.201), (x, 0.275, 0.201), 0.0018, c["wire"], 4)
    for i in range(14):
        y = -0.27 + i * 0.54 / 13
        mesh.segment((-0.375, y, 0.204), (0.375, y, 0.204), 0.0018, c["wire"], 4)
    mesh.box(-0.39, 0.39, -0.295, -0.281, 0.43, 0.882, c["sheet"])
    mesh.box(-0.391, -0.377, -0.281, 0.281, 0.43, 0.882, c["sheet"])
    mesh.box(0.377, 0.391, -0.281, 0.281, 0.43, 0.882, c["sheet"])
    mesh.box(-0.15, 0.377, 0.281, 0.295, 0.43, 0.882, c["sheet"])
    mesh.box(-0.377, 0.377, -0.281, 0.281, 0.425, 0.435, c["steel"])
    planar_uv(mesh, c["sheet"], 0.4)
    mesh.box(0.392, 0.394, -0.05, 0.17, 0.56, 0.80, c["white"])
    for x in (-0.10, 0.33):
        mesh.segment((x, 0.296, 0.77), (x, 0.300, 0.77), 0.009, c["steel"], 8)
    tin(mesh, -0.27, 0.21, 0.435, c)
    mesh.box(-0.04, 0.33, -0.17, 0.20, 0.208, 0.222, c["tub"])
    for x in (-0.045, 0.32):
        mesh.box(x, x + 0.012, -0.18, 0.21, 0.222, 0.315, c["tub"])
    for y in (-0.18, 0.20):
        mesh.box(-0.045, 0.332, y, y + 0.012, 0.222, 0.315, c["tub"])
    for y in (-0.184, 0.208):
        mesh.box(-0.05, 0.338, y, y + 0.008, 0.308, 0.320, c["rim"])
    for x in (-0.05, 0.330):
        mesh.box(x, x + 0.008, -0.184, 0.216, 0.308, 0.320, c["rim"])


def brewer(mesh, c):
    mesh.box(-0.365, 0.045, -0.225, 0.205, 0.905, 0.923, c["black"])
    mesh.box(-0.356, 0.036, -0.215, 0.195, 0.923, 0.929, c["steel"])
    for x, y, z in (
        (-0.26, 0.105, 0.935),
        (-0.075, 0.105, 0.935),
        (0.035, -0.16, 1.015),
    ):
        mesh.frustum(x, y, z - 0.006, 0.075, 0.075, 0.006, c["black"], 12)
        if z > 1:
            mesh.box(
                x - 0.08, x + 0.08, y - 0.08, y + 0.08, 0.923, z - 0.006, c["steel"]
            )
        carafe(mesh, x, y, z, c)
    mesh.box(-0.365, -0.045, -0.225, 0.155, 1.175, 1.295, c["black"])
    mesh.box(-0.363, -0.341, -0.220, -0.190, 0.929, 1.175, c["black"])
    mesh.box(-0.363, -0.341, 0.125, 0.155, 0.929, 1.175, c["black"])
    mesh.box(-0.341, -0.049, -0.225, -0.205, 0.929, 1.175, c["black"])
    mesh.box(-0.351, -0.059, -0.209, 0.139, 1.295, 1.308, c["steel"])
    mesh.frustum(-0.235, -0.035, 1.308, 0.064, 0.064, 0.011, c["black"], 16)
    mesh.frustum(-0.235, -0.035, 1.319, 0.052, 0.052, 0.006, c["steel"], 16)
    mesh.box(-0.355, -0.115, 0.156, 0.159, 1.209, 1.215, c["red"])
    mesh.box(-0.174, -0.130, 0.160, 0.162, 1.224, 1.265, c["cream"])
    mesh.box(-0.366, -0.364, 0.105, 0.135, 1.231, 1.271, c["red"])
    wire = [
        (-0.34, -0.205, 0.96),
        (-0.408, -0.225, 0.93),
        (-0.415, -0.225, 0.72),
        (-0.42, -0.14, 0.66),
    ]
    for a, b in zip(wire, wire[1:]):
        mesh.segment(a, b, 0.0028, c["white"], 5)


def supplies(mesh, c):
    tin(mesh, 0.22, -0.175, 0.905, c)
    tin(mesh, 0.305, -0.055, 0.905, c)
    vessel(
        mesh,
        0.155,
        0.015,
        (
            (0.047, 0.905),
            (0.056, 0.917),
            (0.058, 1.020),
            (0.053, 1.035),
            (0.046, 1.035),
            (0.049, 0.920),
            (0.039, 0.914),
        ),
        c["cream"],
        12,
    )
    mesh.frustum(0.155, 0.015, 0.918, 0.047, 0.047, 0.102, c["coffee"], 12)
    for i in range(10):
        a = i * math.pi / 10
        b = (i + 1) * math.pi / 10
        mesh.segment(
            (0.155 + 0.065 * math.cos(a), 0.015, 1.025 + 0.065 * math.sin(a)),
            (0.155 + 0.065 * math.cos(b), 0.015, 1.025 + 0.065 * math.sin(b)),
            0.0022,
            c["steel"],
            4,
        )
    for x, y, count in ((0.14, 0.205, 3), (0.285, 0.205, 3)):
        for i in range(count):
            cup(mesh, x, y, 0.905 + i * 0.027, c)
    cup(mesh, 0.30, 0.09, 0.905, c)
    loose = Mesh()
    cup(loose, 0, 0, 0, c)
    for points, mat, uv in loose.faces:
        mesh.face([(0.04 + x, 0.205 + z, 0.938 - y) for x, y, z in points], mat, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in (
        "shisan_furnace_13",
        "shisan_furnace_14",
    ):
        return None
    if source_art is None:
        raise ValueError("The coffee cart requires its source labels and metal finish")
    mesh = Mesh()
    c = palette(images, source_art)
    frame(mesh, c)
    brewer(mesh, c)
    supplies(mesh, c)
    mesh = mesh.transformed(dx=0.04, dy=-0.124)
    result = orient(mesh, props)
    if props.get("Facing") == "E":
        result = result.transformed(dx=-0.09, dy=0.03)
    return (
        result,
        "Raccoon reference coffee service cart with three carafes brewer cup stacks tins and open wire shelf",
    )
