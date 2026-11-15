"""Static workshop equipment profiles checked against the LiuDing artwork."""

import math
from model_geometry import Mesh
from grid_layout import canonical_grid
from mesh_clip import partition
from furniture_templates import sampled_material
from authored_models import project_front, planar


def section(mesh, props):
    (gx, gy), cells = canonical_grid(props)
    nx, ny = gx - min(x for x, y in cells), gy - min(y for x, y in cells)
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    return partition(mesh.transformed(dx=-nx, dy=-ny).transformed(degrees), props)


def make(owner, name, props, values, image, solid):
    if owner != "LiuDing_Tiles":
        return None
    group = props.get("GroupName", "").lower()
    if name.startswith("LiuDing_Tiles_signs_"):
        return planar(name, props, values), "wall shop sign"
    if name.startswith("LiuDing_Tiles_windows_"):
        return planar(name, props, values), "broken window surround"
    kinds = {
        "engine_crane": "engine crane",
        "pallet_jack": "pallet jack",
        "platform": "platform cart",
        "car jack": "car jack",
        "scissor lift": "scissor lift",
        "barbed wire barrier": "wire barrier",
    }
    kind = kinds.get(group)
    if group.startswith("charcoal grill") or group == "grill":
        kind = "grill"
    if kind is None:
        return None
    m = Mesh()
    body = sampled_material(image, solid)
    frame = sampled_material(image, solid, 0.55)
    if kind == "engine crane":
        for x in (-0.35, 0.35):
            m.segment((x, -0.35, 0.10), (x, 1.35, 0.10), 0.045, body)
            for y in (-0.25, 1.25):
                m.ellipsoid(x, y, 0.05, 0.065, 0.065, 0.05, "black", 8, 3)
        m.segment((-0.35, -0.28, 0.15), (0.35, -0.28, 0.15), 0.04, body)
        m.segment((0, -0.3, 0.14), (0, -0.3, 1.70), 0.05, body)
        m.segment((0, -0.3, 1.70), (0, 1.05, 1.45), 0.045, body)
        m.segment((0, -0.27, 0.44), (0, 0.40, 1.55), 0.025, frame)
        m.segment((0, 1.04, 1.45), (0, 1.04, 1.13), 0.009, "darkmetal", 5)
        m.torus(0, 1.04, 1.10, 0.033, 0.008, "darkmetal", 8, 4)
        m.box(-0.25, 0.25, 0.81, 1.25, 0.73, 1.04, "metal")
        m.box(-0.25, 0.25, 0.81, 1.25, 1.04, 1.08, "red")
        for x in (-0.28, 0.28):
            for y in (0.86, 1.02, 1.18):
                m.segment((x, y, 0.79), (x * 1.1, y, 0.96), 0.035, "metal", 8)
    elif kind == "pallet jack":
        for x in (-0.27, 0.27):
            m.box(x - 0.075, x + 0.075, -0.25, 1.30, 0.06, 0.14, body)
            m.ellipsoid(x, 1.15, 0.06, 0.045, 0.07, 0.05, "black", 8, 3)
        m.box(-0.36, 0.36, -0.4, -0.22, 0.08, 0.30, body)
        m.segment((0, -0.32, 0.2), (0, -0.42, 1.03), 0.02, frame)
        for x in (-0.15, 0.15):
            m.segment((0, -0.42, 0.95), (x, -0.42, 1.16), 0.018, frame)
        m.segment((-0.15, -0.42, 1.16), (0.15, -0.42, 1.16), 0.018, frame)
    elif kind == "platform cart":
        for x in (-0.30, 0.30):
            m.segment((x, -0.32, 0.18), (x, -0.32, 1.10), 0.018, "blue")
            for y in (-0.28, 1.18):
                wheel = Mesh()
                wheel.torus(0, 0, 0, 0.08, 0.025, "black", 10, 4)
                wheel.faces = [
                    ([(z + x, a + y, b + 0.105) for a, b, z in ps], mat, uv)
                    for ps, mat, uv in wheel.faces
                ]
                m.add(wheel)
        for z in (0.2, 0.55, 1.1):
            m.segment((-0.30, -0.32, z), (0.30, -0.32, z), 0.018, "blue")
        m.box(-0.37, 0.37, -0.4, 1.35, 0.18, 0.23, "blue")
        m.box(-0.33, 0.33, -0.24, 0.36, 0.23, 0.65, "tan")
        m.box(-0.33, 0.33, 0.38, 1.27, 0.23, 0.65, "tan")
        m.box(-0.30, 0.30, -0.22, 0.35, 0.65, 1.02, "tan")
    elif kind == "car jack":
        m.box(-0.15, 0.15, -0.35, 0.40, 0.05, 0.13, body)
        for x in (-0.14, 0.14):
            for y in (-0.3, 0.32):
                m.ellipsoid(x, y, 0.055, 0.055, 0.055, 0.055, "black", 8, 3)
        m.segment((0, -0.25, 0.12), (0, 0.12, 0.35), 0.045, body)
        m.frustum(0, 0.12, 0.35, 0.09, 0.09, 0.025, frame, 10)
        m.segment((0, -0.32, 0.14), (0, -0.62, 1.0), 0.015, "black")
    elif kind == "scissor lift":
        m.box(-0.43, 0.43, -0.40, 1.35, 0.1, 0.42, body)
        for x in (-0.43, 0.43):
            for y in (-0.25, 1.17):
                m.ellipsoid(x, y, 0.15, 0.09, 0.15, 0.15, "black", 10, 4)
            for level in range(3):
                a, b = 0.43 + level * 0.22, 0.65 + level * 0.22
                m.segment((x, -0.28, a), (x, 1.25, b), 0.025, frame)
                m.segment((x, 1.25, a), (x, -0.28, b), 0.025, frame)
        m.box(-0.46, 0.46, -0.43, 1.38, 1.10, 1.17, frame)
        for x in (-0.44, 0.44):
            for y in (-0.4, 1.35):
                m.segment((x, y, 1.17), (x, y, 2.0), 0.016, frame)
            for z in (1.58, 2.0):
                m.segment((x, -0.4, z), (x, 1.35, z), 0.016, frame)
        for y in (-0.4, 1.35):
            m.segment((-0.44, y, 2.0), (0.44, y, 2.0), 0.016, frame)
        m = m.transformed(-90)
    elif kind == "wire barrier":
        for x in (-0.35, 1.35):
            m.segment((x, -0.27, 0), (x, 0.27, 0.9), 0.035, "wood")
            m.segment((x, 0.27, 0), (x, -0.27, 0.9), 0.035, "wood")
        for z in (0.25, 0.48, 0.7):
            m.segment((-0.45, 0, z), (1.45, 0, z), 0.005, "metal", 5)
            for i in range(12):
                x = -0.4 + i * 0.16
                m.segment(
                    (x - 0.04, 0, z - 0.04), (x + 0.04, 0, z + 0.04), 0.004, "metal", 4
                )
    elif kind == "grill":
        if group == "grill":
            m.ellipsoid(0, 0, 0.63, 0.31, 0.31, 0.14, "black", 12, 4)
            m.frustum(0, 0, 0.69, 0.30, 0.26, 0.025, frame, 12)
            for x, y in ((-0.23, -0.22), (0.23, -0.22), (0, 0.26)):
                m.segment((x, y, 0), (x * 0.8, y * 0.8, 0.59), 0.018, frame)
        else:
            m.box(-0.40, 0.40, -0.26, 0.26, 0.70, 0.88, frame)
            for x in (-0.33, 0.33):
                for y in (-0.22, 0.22):
                    m.segment((x, y, 0), (x, y, 0.72), 0.018, frame)
            for i in range(11):
                x = -0.37 + i * 0.074
                m.segment((x, -0.26, 0.89), (x, 0.26, 0.89), 0.007, "black", 5)
    return (
        project_front(section(m, props), name, values, image, solid),
        kind + " section",
    )
