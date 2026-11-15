"""Small static display and prop geometry checked against Cathaya source art."""

import math
from model_geometry import Mesh
from authored_models import project_front
from workshop_furniture import section
from furniture_templates import sampled_material


def figure(skeleton=False, color="yellow", hazmat=True):
    m = Mesh()
    m.ellipsoid(0, 0, 1.54, 0.105, 0.10, 0.14, "beard" if skeleton else color, 10, 4)
    if skeleton:
        m.segment((0, 0, 0.77), (0, 0, 1.35), 0.014, "beard", 6)
        for z in (1.0, 1.09, 1.18, 1.27):
            m.torus(0, 0, z, 0.12, 0.009, "beard", 10, 4)
        m.torus(0, 0, 0.83, 0.09, 0.018, "beard", 10, 4)
    else:
        m.frustum(0, 0, 0.83, 0.15, 0.19, 0.52, color, 10)
        if hazmat:
            m.box(-0.07, 0.07, 0.07, 0.12, 1.46, 1.60, "black")
            m.box(-0.14, 0.14, -0.15, -0.10, 0.9, 1.3, "darkmetal")
    for side in (-1, 1):
        radius = 0.012 if skeleton else 0.05
        for a, b in [
            ((side * 0.075, 0, 0.85), (side * 0.10, 0, 0.49)),
            ((side * 0.10, 0, 0.49), (side * 0.13, 0.04, 0.10)),
            ((side * 0.17, 0, 1.28), (side * 0.24, 0.02, 1.03)),
            ((side * 0.24, 0.02, 1.03), (side * 0.26, 0.10, 0.83)),
        ]:
            m.segment(a, b, radius, "beard" if skeleton else color, 6)
        m.ellipsoid(
            side * 0.13,
            0.08,
            0.06,
            0.045,
            0.10,
            0.04,
            "beard" if skeleton else "black",
            8,
            3,
        )
        m.ellipsoid(
            side * 0.26,
            0.10,
            0.80,
            0.025,
            0.025,
            0.055,
            "beard" if skeleton else "black",
            6,
            2,
        )
    return m


def skull(mesh, x, y, z, scale=1):
    mesh.ellipsoid(
        x,
        y,
        z + 0.10 * scale,
        0.10 * scale,
        0.085 * scale,
        0.12 * scale,
        "beard",
        10,
        4,
    )
    mesh.box(
        x - 0.06 * scale,
        x + 0.06 * scale,
        y - 0.04 * scale,
        y + 0.06 * scale,
        z - 0.02 * scale,
        z + 0.045 * scale,
        "beard",
    )
    for side in (-1, 1):
        mesh.ellipsoid(
            x + side * 0.038 * scale,
            y + 0.078 * scale,
            z + 0.13 * scale,
            0.024 * scale,
            0.018 * scale,
            0.028 * scale,
            "black",
            8,
            3,
        )


def make(owner, name, props, values, image, solid):
    if owner != "Cathaya Valley 2.0 B42 version":
        return None
    group = props.get("GroupName", "").lower()
    custom = props.get("CustomName", "").lower()
    body = sampled_material(image, solid)
    m = Mesh()
    whole = False
    if group == "small" and custom == "crate":
        m.box(-0.3, 0.3, -0.3, 0.3, 0, 0.045, "wood")
        for x in (-0.3, 0.26):
            m.box(x, x + 0.04, -0.3, 0.3, 0.04, 0.35, "wood")
        for y in (-0.3, 0.26):
            m.box(-0.3, 0.3, y, y + 0.04, 0.04, 0.35, "wood")
        m.box(-0.3, 0.3, -0.3, -0.27, 0.35, 0.79, "lightwood")
        for x in (-0.3, 0.26):
            m.box(x, x + 0.04, -0.3, 0.3, 0.35, 0.8, "wood")
    elif group == "body" and custom == "bag":
        m.ellipsoid(0, 0.5, 0.13, 0.34, 0.95, 0.13, body, 16, 5)
        whole = True
    elif group == "plastic":
        m = figure(custom == "model2")
    elif group == "skulls":
        skull(m, 0, 0, 0)
        if custom == "1":
            skull(m, -0.18, -0.08, 0)
            skull(m, 0.18, -0.08, 0)
        else:
            for side in (-1, 1):
                m.ellipsoid(side * 0.12, 0, 0.15, 0.04, 0.07, 0.08, "white", 8, 3)
            m.torus(0, 0, 0.22, 0.12, 0.015, "metal", 12, 4)
    elif group == "head":
        skull(m, 0, 0, 0)
    elif group == "corpse":
        if custom == "1":
            for dx, dy, angle in ((-0.18, -0.03, -20), (0.15, 0.1, 35)):
                part = figure(False, "blue")
                part.faces = [
                    ([(x, z * 0.44, y + 0.13) for x, y, z in ps], mat, uv)
                    for ps, mat, uv in part.faces
                ]
                m.add(part.transformed(angle, dx=dx, dy=dy))
        else:
            m = figure(False, "green" if custom == "2" else "blue")
            m.segment((0, -0.13, 0), (0, -0.13, 2.05), 0.025, "wood", 6)
            m.ellipsoid(0, 0, 1.72, 0.05, 0.05, 0.13, "red", 8, 3)
    elif group == "military" and custom == "goods":
        m.box(-0.34, 0.34, -0.30, 0.30, 0, 0.12, "wood")
        for x, y, h in ((-0.18, -0.13, 0.86), (0.17, -0.12, 0.66), (-0.18, 0.15, 0.45)):
            m.box(x - 0.13, x + 0.13, y - 0.13, y + 0.13, 0.12, h, "potgreen")
            m.box(x - 0.14, x + 0.14, y - 0.14, y + 0.14, h, h + 0.025, "darkleaf")
        m.box(0.04, 0.28, 0.08, 0.30, 0.12, 0.55, "paper")
    elif group == "helicopter":
        m.ellipsoid(0, 0.65, 0.48, 0.24, 0.43, 0.23, body, 12, 5)
        m.ellipsoid(0, 0.87, 0.53, 0.21, 0.26, 0.16, "darkmetal", 10, 4)
        m.segment((0, 0.30, 0.48), (0, -0.40, 0.67), 0.045, body, 8)
        m.segment((0, -0.40, 0.67), (0, -0.40, 0.90), 0.018, body, 6)
        m.segment((-0.20, -0.40, 0.68), (0.20, -0.40, 0.68), 0.015, "darkmetal", 6)
        for x in (-0.24, 0.24):
            m.segment((x, 0.26, 0.11), (x, 1.04, 0.11), 0.018, "darkmetal", 6)
            m.segment((x, 0.40, 0.11), (x * 0.6, 0.40, 0.36), 0.014, "darkmetal", 6)
        m.segment((0, 0.60, 0.60), (0, 0.60, 0.83), 0.018, "darkmetal", 6)
        m.box(-0.45, 0.45, 0.58, 0.62, 0.82, 0.835, "darkmetal")
        m.box(-0.02, 0.02, 0.0, 1.23, 0.82, 0.835, "darkmetal")
        whole = True
    elif group == "car obstruction":
        m.box(-0.48, 1.48, -0.25, 0.25, 0, 0.04, "yellow")
        for i in range(8):
            x = -0.38 + i * 0.245
            m.torus(x, 0, 0.09, 0.08, 0.009, "metal", 10, 4)
        whole = True
    elif group == "nail":
        for i in range(12):
            x = -0.30 + (i % 4) * 0.19
            y = -0.23 + (i // 4) * 0.22
            m.segment(
                (x - 0.06, y - 0.04, 0), (x + 0.05, y + 0.04, 0.15), 0.014, "metal", 5
            )
    elif group == "double":
        for sign in (-1, 1):
            m.segment((sign * 0.2, 0, 0.05), (-sign * 0.17, 0, 0.45), 0.009, "metal", 5)
            m.segment((sign * 0.2, 0, 0.05), (sign * 0.27, 0, -0.02), 0.018, "wood", 6)
        m = m.transformed(dz=0.04)
    elif group == "warning":
        for x in (-0.35, 0.35):
            for sign in (-1, 1):
                m.segment((x, sign * 0.28, 0), (x, 0, 0.9), 0.018, "metal", 6)
        m.box(-0.44, 0.44, -0.03, 0.03, 0.40, 0.85, "yellow")
    elif group == "radioactive" and custom == "sign":
        m.box(-0.22, 0.22, -0.025, 0.025, 0.80, 1.2, "yellow")
        m.segment((0, 0, 0), (0, 0, 0.8), 0.025, "darkmetal", 6)
    else:
        return None
    if whole:
        m = section(m, props)
    else:
        m = m.transformed(
            {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        )
    return (
        project_front(m, name, values, image, solid),
        "static " + group + " display profile",
    )
