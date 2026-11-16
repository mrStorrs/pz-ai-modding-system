"""Source-sized bedroom electronics, padded chair and book accessories."""

import math
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import soft_box
from rocco_bathroom import connect


def palette(images):
    return {
        name: material(images, "raccoon_bedroom_prop_" + name, color)
        for name, color in {
            "white": (228, 226, 217),
            "silver": (184, 187, 183),
            "edge": (125, 128, 123),
            "black": (29, 30, 28),
            "screen": (48, 49, 46),
            "gold": (141, 136, 105),
            "ivory": (198, 193, 180),
            "wood": (66, 62, 56),
            "pages": (182, 181, 169),
        }.items()
    }


def keyboard(mesh, x, y, z, width, depth, colors, dark=True):
    mesh.box(
        x - width / 2,
        x + width / 2,
        y - depth / 2,
        y + depth / 2,
        z,
        z + 0.008,
        colors["white"],
    )
    for row in range(4):
        for col in range(10):
            xx = x - width * 0.46 + col * width * 0.094
            yy = y - depth * 0.42 + row * depth * 0.265
            mesh.box(
                xx,
                xx + width * 0.075,
                yy,
                yy + depth * 0.19,
                z + 0.008,
                z + 0.0095,
                colors["black" if dark else "silver"],
            )


def computer(props, colors):
    mesh = Mesh()
    mesh.box(-0.11, 0.11, -0.25, -0.08, 0.003, 0.017, colors["silver"])
    mesh.box(-0.027, 0.027, -0.207, -0.188, 0.017, 0.34, colors["silver"])
    soft_box(mesh, 0, -0.17, 0.70, 0.037, 0.30, 0.51, colors["silver"], 0.14)
    mesh.box(-0.339, 0.339, -0.149, -0.145, 0.381, 0.798, colors["black"])
    mesh.box(-0.323, 0.323, -0.144, -0.142, 0.393, 0.785, colors["screen"])
    mesh.ellipsoid(0, -0.141, 0.343, 0.010, 0.002, 0.010, colors["black"], 12, 4)
    keyboard(mesh, 0, 0.12, 0.003, 0.42, 0.12, colors, False)
    mesh.ellipsoid(0.32, 0.15, 0.017, 0.035, 0.055, 0.014, colors["white"], 16, 6)
    mesh.box(0.317, 0.323, 0.139, 0.158, 0.030, 0.032, colors["silver"])
    return orient(mesh, props)


def laptop(props, colors, rear):
    mesh = Mesh()
    soft_box(mesh, 0, 0, 0.46, 0.31, 0.003, 0.023, colors["silver"], 0.16)
    keyboard(mesh, 0, -0.045, 0.026, 0.405, 0.14, colors)
    mesh.box(-0.064, 0.064, 0.055, 0.126, 0.027, 0.028, colors["edge"])
    mesh.box(-0.061, 0.061, 0.058, 0.123, 0.028, 0.029, colors["silver"])
    lid = Mesh()
    soft_box(lid, 0, 0, 0.46, 0.012, 0, 0.31, colors["silver"], 0.16)
    lid.box(-0.215, 0.215, 0.0065, 0.008, 0.019, 0.294, colors["white"])
    lid.ellipsoid(0, 0.008, 0.301, 0.002, 0.001, 0.002, colors["black"], 8, 4)
    lid.ellipsoid(-0.007, -0.0067, 0.165, 0.014, 0.001, 0.019, colors["white"], 12, 6)
    lid.ellipsoid(0.010, -0.0067, 0.165, 0.013, 0.001, 0.018, colors["white"], 12, 6)
    lid.ellipsoid(0.007, -0.0067, 0.190, 0.007, 0.001, 0.004, colors["white"], 8, 4)
    angle = math.radians(11)
    for ps, mat, uv in lid.faces:
        mesh.face(
            [
                (
                    x,
                    -0.148 + y * math.cos(angle) - z * math.sin(angle),
                    0.034 + y * math.sin(angle) + z * math.cos(angle),
                )
                for x, y, z in ps
            ],
            mat,
            uv,
        )
    pose = dict(props)
    if rear:
        pose["Facing"] = {"S": "N", "E": "W"}[props.get("Facing", "S")]
    return orient(mesh, pose)


def chair(props, colors):
    mesh = Mesh()
    for x in (-1, 1):
        for y in (-1, 1):
            a = (x * 0.33, y * 0.32, 0)
            b = (x * 0.275, y * 0.255, 0.46)
            rings = [
                [
                    (p[0] + dx * r, p[1] + dy * r, p[2])
                    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                ]
                for p, r in ((a, 0.019), (b, 0.032))
            ]
            connect(mesh, *rings, colors["wood"])
            mesh.face(rings[0][::-1], colors["wood"])
            mesh.face(rings[1], colors["wood"])
    soft_box(mesh, 0, 0, 0.66, 0.64, 0.425, 0.040, colors["wood"], 0.24)
    soft_box(mesh, 0, 0, 0.65, 0.63, 0.465, 0.065, colors["ivory"], 0.38)
    back = Mesh()
    soft_box(back, 0, 0, 0.61, 0.58, -0.029, 0.058, colors["ivory"], 0.38)
    for ps, mat, uv in back.faces:
        mesh.face(
            [
                (x * (1 - 0.12 * (y / 0.58 + 0.5)), -0.32 + z - 0.32 * y, 0.75 + y)
                for x, y, z in ps[::-1]
            ],
            mat,
            uv[::-1],
        )
    return orient(mesh, props)


def cup(mesh, x, y, z, colors):
    rings = []
    for radius, height in ((0.034, 0), (0.048, 0.054), (0.039, 0.054), (0.027, 0.009)):
        rings.append(
            [
                (
                    x + radius * math.cos(i * math.tau / 16),
                    y + radius * math.sin(i * math.tau / 16),
                    z + height,
                )
                for i in range(16)
            ]
        )
    mesh.face(rings[0][::-1], colors["white"])
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, colors["white"])
    mesh.face(rings[-1], colors["white"])
    handle = Mesh()
    handle.torus(0, 0, 0, 0.021, 0.006, colors["white"], 12, 4)
    for ps, mat, uv in handle.faces:
        mesh.face(
            [(x + 0.052 + px, y + pz, z + 0.030 + py) for px, py, pz in ps[::-1]],
            mat,
            uv[::-1],
        )


def books(props, colors, tea):
    mesh = Mesh()
    width, depth = (0.48, 0.34) if tea else (0.34, 0.30)
    for j in range(2 if tea else 3):
        z = j * 0.020
        mesh.box(
            -width / 2,
            width / 2,
            -0.18 - depth / 2,
            -0.18 + depth / 2,
            z,
            z + 0.019,
            colors["white"],
        )
        mesh.box(
            -width / 2 + 0.005,
            width / 2,
            -0.18 - depth / 2 - 0.001,
            -0.18 + depth / 2 + 0.001,
            z + 0.004,
            z + 0.014,
            colors["pages"],
        )
    if tea:
        mesh.box(-0.11, 0.18, -0.18, -0.115, 0.040, 0.044, colors["black"])
        mesh.frustum(0.27, -0.135, 0, 0.083, 0.083, 0.105, colors["silver"], 24)
        mesh.frustum(0.27, -0.135, 0.106, 0.087, 0.087, 0.012, colors["white"], 24)
        mesh.segment(
            (-0.07, -0.155, 0.20), (-0.07, -0.135, 0.20), 0.097, colors["gold"], 32
        )
        mesh.segment(
            (-0.07, -0.134, 0.20), (-0.07, -0.131, 0.20), 0.083, colors["white"], 32
        )
        mesh.box(-0.087, -0.053, -0.15, -0.132, 0.044, 0.12, colors["gold"])
        ring = Mesh()
        ring.torus(0, 0, 0, 0.017, 0.005, colors["gold"], 12, 4)
        for ps, mat, uv in ring.faces:
            mesh.face(
                [(-0.07 + x, -0.145 + z, 0.313 + y) for x, y, z in ps[::-1]],
                mat,
                uv[::-1],
            )
    else:
        mesh.frustum(-0.055, -0.133, 0.060, 0.065, 0.065, 0.006, colors["white"], 24)
        cup(mesh, -0.055, -0.133, 0.066, colors)
        mesh.ellipsoid(
            0.065, -0.2475, 0.077, 0.045, 0.036, 0.018, colors["black"], 16, 6
        )
    return orient(mesh, props)


def make(owner, name, props, values, image, images):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_bedroom_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if index not in (12, 13, 14, 15, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31):
        return None
    colors = palette(images)
    if index in (12, 13, 14, 15):
        return (
            books(props, colors, index < 14),
            "Raccoon reference books and distinct small accessories",
        )
    if index in (22, 23):
        return (
            computer(props, colors),
            "Raccoon reference thin all-in-one with separate keyboard and mouse",
        )
    if 24 <= index <= 27:
        return chair(props, colors), "Raccoon reference padded closed-back dining chair"
    return (
        laptop(props, colors, index >= 30),
        "Raccoon reference slim laptop front and rear lid views",
    )
