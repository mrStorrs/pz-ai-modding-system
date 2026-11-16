"""Source-shaped mobile boards, office desks, step stools and cast radiators."""

import math
from model_geometry import Mesh
from begonia_furniture import material, orient, wheel, handle
from rocco_cabinets import carcass, drawer
from extra_furniture import make as existing_prop


def make(owner, name, props, values, image, images):
    if owner != "Roccos_Tiles":
        return None
    custom = props.get("CustomName", "")
    group = props.get("GroupName", "")
    if custom not in (
        "Office Whiteboard",
        "Folding Step Ladder",
        "Radiator",
        "Casino Slots",
        "Desk",
    ):
        return None
    if custom == "Desk" and not name.startswith("Roccos_Tiles_Desk_01_"):
        return None
    steel = material(images, "fixture_steel", (146, 148, 137))
    dark = material(images, "fixture_black", (45, 47, 41))
    m = Mesh()
    if custom == "Office Whiteboard":
        board = material(images, "whiteboard_surface", (199, 198, 186))
        edge = material(images, "whiteboard_frame", (132, 132, 123))
        m.box(-0.43, 1.43, -0.025, 0.025, 0.61, 1.79, board)
        for x in (-0.46, 1.46):
            m.box(x - 0.02, x + 0.02, -0.035, 0.035, 0.59, 1.82, edge)
            m.segment((x, 0, 0.075), (x, 0, 1.65), 0.018, steel, 8)
            m.segment((x, -0.25, 0.075), (x, 0.25, 0.075), 0.020, steel, 8)
            for y in (-0.22, 0.22):
                wheel(m, x, y, 0.035, 0.035, dark, steel)
        for z in (0.59, 1.80):
            m.box(-0.46, 1.46, -0.035, 0.035, z, z + 0.025, edge)
        m.box(-0.46, 1.46, 0.035, 0.095, 0.56, 0.58, steel)
        m.segment((-0.46, 0, 0.27), (1.46, 0, 0.27), 0.017, steel, 8)
        return orient(m, props), "Rocco reference rolling whiteboard"
    if custom == "Desk":
        wood = material(images, "office_desktop", (126, 84, 54))
        cab = material(images, "office_drawer_paint", (131, 130, 109))
        trim = material(images, "office_drawer_trim", (148, 147, 124))
        m.box(-0.49, 1.49, -0.39, 0.39, 0.82, 0.875, wood)
        m.box(-0.43, 0.81, -0.33, 0.33, 0.70, 0.80, cab)
        handle(m, 0.06, 0.20, 0.334, 0.75, dark)
        carcass(m, 0.83, 1.42, -0.33, 0.33, 0.04, 0.82, steel, cab)
        for z0, z1 in ((0.58, 0.79), (0.36, 0.57), (0.065, 0.35)):
            drawer(m, 0.86, 1.39, 0.331, z0, z1, cab, trim, dark, cab, label=False)
        for y in (-0.32, 0.32):
            m.segment((-0.42, y, 0.04), (-0.42, y, 0.82), 0.025, steel, 4)
        m.segment((-0.42, -0.32, 0.04), (-0.42, 0.32, 0.04), 0.025, steel, 4)
        m.box(-0.41, 0.85, -0.33, -0.305, 0.39, 0.79, steel)
        m.faces = [
            (
                [
                    (0.5 + (x - 0.5) * 0.883 - 0.0625, y * 0.883 + 0.0625, z)
                    for x, y, z in ps
                ],
                mat,
                uv,
            )
            for ps, mat, uv in m.faces
        ]
        return orient(m, props), "Rocco reference steel office desk"
    if custom == "Folding Step Ladder":
        paint = material(
            images,
            "step_ladder_new" if group == "New" else "step_ladder_old",
            (157, 165, 159) if group == "New" else (177, 175, 149),
        )
        step = material(images, "step_ladder_tread", (89, 94, 89))
        for x in (-0.26, 0.26):
            m.segment((x, 0.37, 0.025), (x, -0.08, 1.18), 0.014, paint, 8)
            m.segment((x, -0.38, 0.025), (x, -0.055, 0.86), 0.012, paint, 8)
            m.segment((x, -0.08, 1.18), (x, -0.13, 1.23), 0.014, paint, 8)
            m.box(x - 0.025, x + 0.025, 0.34, 0.40, 0, 0.055, dark)
            m.box(x - 0.022, x + 0.022, -0.40, -0.36, 0, 0.045, dark)
            m.segment((x, -0.27, 0.30), (x, 0.23, 0.30), 0.007, steel, 6)
        m.segment((-0.26, -0.13, 1.23), (0.26, -0.13, 1.23), 0.014, paint, 8)
        for z, y in ((0.32, 0.18), (0.65, 0.045)):
            for j in range(5):
                m.box(
                    -0.245,
                    0.245,
                    y - 0.13 + j * 0.052,
                    y - 0.13 + j * 0.052 + 0.047,
                    z,
                    z + 0.023,
                    step,
                )
        m.segment((-0.26, -0.13, 0.67), (0.26, -0.13, 0.67), 0.010, paint, 6)
        return orient(m, props), "Rocco reference two-platform folding steps"
    if custom == "Radiator":
        paint = material(
            images,
            "radiator_ivory" if group == "White" else "radiator_silver",
            (199, 196, 179) if group == "White" else (166, 170, 166),
        )
        for i in range(12):
            x = -0.341 + i * 0.062
            for y in (-0.052, 0.052):
                m.segment((x, y, 0.12), (x, y, 0.81), 0.018, paint, 6)
            for top in (False, True):
                path = [
                    (
                        x,
                        0.052 * math.cos(j * math.pi / 6),
                        (0.81 if top else 0.12)
                        + (0.052 if top else -0.052) * math.sin(j * math.pi / 6),
                    )
                    for j in range(7)
                ]
                for a, b in zip(path, path[1:]):
                    m.segment(a, b, 0.018, paint, 6)
        for z in (0.13, 0.79):
            m.segment((-0.38, 0, z), (0.38, 0, z), 0.018, paint, 8)
        for x in (-0.31, 0.31):
            m.segment((x, 0, 0.13), (x, 0.03, 0.015), 0.014, paint, 6)
            m.segment((x, 0.03, 0.015), (x, 0.10, 0.015), 0.014, paint, 6)
        m.segment((0.37, 0, 0.79), (0.41, 0, 0.79), 0.023, steel, 8)
        return (
            orient(m.transformed(dy=-0.31), props),
            "Rocco reference twelve-loop cast radiator",
        )
    m, label = existing_prop(owner, name, props, values, image, images)
    hardware = Mesh()
    hardware.segment((0.30, -0.04, 1.03), (0.35, 0.13, 0.85), 0.014, steel, 8)
    hardware.ellipsoid(0.35, 0.13, 0.85, 0.035, 0.035, 0.035, steel, 10, 4)
    hardware.box(-0.20, 0.20, 0.315, 0.40, 0.17, 0.185, steel)
    for x in (-0.20, 0.20):
        hardware.box(x - 0.01, x + 0.01, 0.315, 0.40, 0.17, 0.23, steel)
    for x in (-0.16, -0.07, 0.02, 0.11):
        hardware.ellipsoid(x, 0.327, 0.48, 0.017, 0.007, 0.017, "black", 8, 3)
    m.add(orient(hardware, props))
    return m, "Rocco reference " + group + " slot machine with hardware"
