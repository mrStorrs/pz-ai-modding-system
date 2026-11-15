"""Additional bounded furniture profiles for inspected source objects."""

import math
from model_geometry import Mesh
from furniture_templates import sampled_material
from authored_models import project_front


def hood(m, width, depth, bottom, radius, material):
    left = [
        (
            -width / 2,
            -depth / 2 + radius * math.cos(i * math.pi / 8),
            bottom + radius * math.sin(i * math.pi / 8),
        )
        for i in range(9)
    ]
    right = [(width / 2, y, z) for x, y, z in left]
    m.face(left[::-1], material)
    m.face(right, material)
    for i in range(8):
        m.face([left[i], left[i + 1], right[i + 1], right[i]], material)


def make(owner, name, props, values, image, solid):
    label = (props.get("GroupName", "") + " " + props.get("CustomName", "")).lower()
    kind = None
    if owner == "Constown42" and "stacked hay" in label:
        kind = "hay crate"
    elif "whiteboard" in label:
        kind = "whiteboard"
    elif "radiator" in label:
        kind = "radiator"
    elif "casino slots" in label or "slot machine" in label:
        kind = "slots"
    elif "mail box" in label or "mailbox" in label:
        kind = "mailbox"
    elif "homeless dumpster" in label:
        kind = "tent dumpster"
    elif "barrier school bench" in label or "stack school bench" in label:
        kind = "stacked chair"
    elif "microscope" in label:
        kind = "microscope"
    elif "telescop" in label:
        kind = "telescope"
    elif "computer" in label:
        kind = "computer"
    elif "photocopier" in label or "electronic device" in label:
        kind = "photocopier"
    elif "recording tower" in label or "electronic screens" in label:
        kind = "console"
    elif "vinyl player" in label:
        kind = "record player"
    elif "coffee machine" in label:
        kind = "coffee machine"
    elif "trash can rose" in label:
        kind = "trashcan rose"
    elif owner == "Roccos_Tiles" and label == "rat dead body":
        kind = "rat effigy"
    elif "canopy" in label:
        kind = "canopy"
    elif "wheelchair" in label:
        kind = "wheelchair"
    elif "shoping cart" in label or "shopping cart" in label:
        kind = "shopping cart"
    elif (
        "guitar" in label
        and "amplifier" not in label
        or owner == "Constown42"
        and props.get("GroupName") == "Ananez"
    ):
        kind = "guitar"
    elif "mdl-13h" in label or "amplifier" in label:
        kind = "amplifier"
    elif "strip stand" in label:
        kind = "stage"
    elif "antenna" in label:
        kind = "antenna"
    elif "handcuffs" in label:
        kind = "handcuffs"
    elif owner == "Constown42" and label == "purple snake":
        kind = "snake"
    elif owner == "Constown42" and name == "pineville_industry_40":
        kind = "electric column"
    elif "vhs camera" in label:
        kind = "video camera"
    elif owner == "Constown42" and props.get("GroupName") == "Colt Python":
        kind = "display revolver"
    if kind is None:
        return None
    m = Mesh()
    body = sampled_material(image, solid)
    frame = sampled_material(image, solid, 0.55)
    if kind == "hay crate":
        m.box(-0.29, 0.29, -0.29, 0.29, 0, 0.05, "wood")
        for x in (-0.29, 0.25):
            m.box(x, x + 0.04, -0.29, 0.29, 0.04, 0.44, "wood")
        for y in (-0.29, 0.25):
            m.box(-0.29, 0.29, y, y + 0.04, 0.04, 0.44, "wood")
        m.ellipsoid(0, 0, 0.39, 0.26, 0.26, 0.11, "yellow", 12, 3)
        for i in range(12):
            x = -0.24 + i * 0.043
            m.segment((x, -0.21, 0.46), (x + 0.02, 0.21, 0.47), 0.006, "wood", 4)
    elif kind == "whiteboard":
        m.box(-0.48, 0.48, -0.035, 0.035, 0.58, 1.65, body)
        for x in (-0.43, 0.43):
            m.segment((x, 0, 0.05), (x, 0, 1.68), 0.018, frame)
            m.segment((x, -0.23, 0.06), (x, 0.23, 0.06), 0.018, frame)
    elif kind == "radiator":
        for i in range(10):
            x = -0.4 + i * 0.09
            m.segment((x, 0, 0.1), (x, 0, 0.8), 0.035, body, 8)
        for z in (0.15, 0.72):
            m.segment((-0.43, 0, z), (0.43, 0, z), 0.023, body)
        for x in (-0.34, 0.34):
            m.box(x - 0.025, x + 0.025, -0.1, 0.1, 0, 0.12, frame)
    elif kind == "slots":
        m.box(-0.31, 0.31, -0.31, 0.31, 0, 0.15, frame)
        m.box(-0.28, 0.28, -0.28, 0.15, 0.15, 1.15, body)
        m.box(-0.28, 0.28, 0.15, 0.32, 0.2, 0.46, body)
        hood(m, 0.56, 0.05, 1.15, 0.28, body)
        m.box(-0.25, 0.25, 0.15, 0.22, 0.55, 0.95, frame)
    elif kind == "mailbox":
        m.box(-0.025, 0.025, -0.025, 0.025, 0, 1.0, frame)
        m.box(-0.16, 0.16, -0.32, 0.32, 0.95, 1.15, body)
        # A rounded roof runs along the mailbox depth.
        rings = []
        for y in (-0.32, 0.32):
            rings.append(
                [
                    (
                        0.16 * math.cos(i * math.pi / 8),
                        y,
                        1.15 + 0.16 * math.sin(i * math.pi / 8),
                    )
                    for i in range(9)
                ]
            )
        m.face(rings[0], body)
        m.face(rings[1][::-1], body)
        for i in range(8):
            m.face([rings[0][i], rings[1][i], rings[1][i + 1], rings[0][i + 1]], body)
    elif kind == "tent dumpster":
        m.box(-0.46, 0.46, -0.4, 0.4, 0, 0.55, body)
        m.box(-0.42, 0.42, -0.36, 0.36, 0.55, 0.58, frame)
        canvas = sampled_material(
            image.crop((0, 0, image.width, max(1, image.height // 2))), solid
        )
        ps = [
            (-0.46, -0.4, 1.25),
            (0.46, -0.4, 1.25),
            (0.46, 0.4, 0.60),
            (-0.46, 0.4, 0.60),
        ]
        m.face(ps, canvas)
        m.face(ps[::-1], canvas)
        for x in (-0.46, 0.46):
            m.segment((x, -0.4, 0.55), (x, -0.4, 1.25), 0.02, frame)
    elif kind == "stacked chair":
        m.box(-0.43, 0.43, -0.4, 0.4, 0.36, 0.43, body)
        for x in (-0.36, 0.36):
            for y in (-0.34, 0.34):
                m.segment((x, y, 0), (x, y, 0.4), 0.025, frame)
        m.box(-0.35, 0.35, -0.32, 0.32, 0.6, 0.66, body)
        for x in (-0.30, 0.30):
            for y in (-0.27, 0.27):
                m.segment((x, y, 0.65), (x, y, 1.05), 0.021, frame)
    elif kind == "microscope":
        m.box(-0.12, 0.12, -0.16, 0.16, 0, 0.035, body)
        m.segment((0, -0.1, 0.03), (0, -0.1, 0.38), 0.028, frame)
        m.box(-0.1, 0.1, -0.11, 0.09, 0.19, 0.22, body)
        m.segment((0, -0.1, 0.37), (0, 0.07, 0.30), 0.033, body)
        m.segment((0, 0.07, 0.30), (0, 0.07, 0.24), 0.022, frame)
        m.segment((-0.045, -0.1, 0.26), (0.045, -0.1, 0.26), 0.035, body)
    elif kind == "telescope":
        for angle in (0, math.tau / 3, 2 * math.tau / 3):
            m.segment(
                (math.cos(angle) * 0.30, math.sin(angle) * 0.30, 0),
                (0, 0, 0.7),
                0.015,
                frame,
            )
        m.segment((0, -0.4, 0.79), (0, 0.32, 0.92), 0.065, body, 12)
        m.segment((0, 0.31, 0.92), (0, 0.36, 0.93), 0.07, frame, 12)
    elif kind == "computer":
        if owner == "RaccoonCityB42" and "luxury" in label:
            m.box(-0.26, 0.26, -0.025, 0.025, 0.14, 0.48, body)
            m.box(-0.23, 0.23, 0.025, 0.035, 0.17, 0.45, "black")
            m.box(-0.025, 0.025, -0.02, 0.02, 0.025, 0.14, frame)
        else:
            m.box(-0.25, 0.25, -0.16, 0.15, 0.08, 0.47, body)
            m.box(-0.20, 0.20, 0.15, 0.17, 0.14, 0.42, frame)
        m.box(-0.23, 0.23, -0.12, 0.17, 0, 0.06, body)
        m.box(-0.27, 0.21, 0.18, 0.40, 0, 0.035, body)
    elif kind == "photocopier":
        m.box(-0.4, 0.4, -0.35, 0.35, 0, 0.75, body)
        m.box(-0.42, 0.42, -0.37, 0.37, 0.75, 0.80, frame)
        m.box(-0.2, 0.2, -0.37, -0.32, 0.8, 1.04, body)
    elif kind == "console":
        m.box(-0.26, 0.26, -0.24, 0.24, 0, 1.32, body)
        m.box(-0.23, 0.23, 0.24, 0.26, 0.55, 1.15, frame)
    elif kind == "record player":
        m.box(-0.25, 0.25, -0.23, 0.23, 0, 0.12, body)
        m.frustum(-0.03, 0.02, 0.12, 0.17, 0.17, 0.015, frame, 16)
        m.box(-0.25, 0.25, -0.25, -0.22, 0.11, 0.53, body)
        m.segment((0.18, -0.14, 0.15), (0.14, 0.12, 0.15), 0.009, frame, 6)
    elif kind == "coffee machine":
        m.box(-0.26, 0.26, -0.17, 0.15, 0, 0.36, body)
        m.box(-0.26, 0.26, 0.15, 0.31, 0, 0.045, frame)
        m.box(-0.26, -0.21, 0.15, 0.31, 0.04, 0.32, body)
        m.box(0.21, 0.26, 0.15, 0.31, 0.04, 0.32, body)
        m.box(-0.26, 0.26, 0.15, 0.31, 0.28, 0.36, body)
        for x in (-0.1, 0.1):
            m.segment((x, 0.24, 0.28), (x, 0.24, 0.21), 0.015, frame, 6)
    elif kind == "trashcan rose":
        m.frustum(0, 0, 0, 0.23, 0.27, 0.65, body, 12)
        m.torus(0, 0, 0.65, 0.26, 0.018, frame, 12, 4)
        lid = [
            (
                0.27 * math.cos(i * math.tau / 12),
                -0.29 + 0.09 * math.sin(i * math.tau / 12),
                0.30 + 0.25 * math.sin(i * math.tau / 12),
            )
            for i in range(12)
        ]
        m.face(lid, body)
        m.face(lid[::-1], body)
        for x, y in ((-0.12, -0.08), (0.10, 0.04), (0, 0.14)):
            m.segment((x, y, 0.6), (x + 0.06, y, 1.0), 0.009, "wood", 5)
            m.ellipsoid(x + 0.06, y, 1.0, 0.045, 0.045, 0.05, "rust", 6, 2)
    elif kind == "rat effigy":
        m.segment((0, -0.09, 0), (0, -0.09, 1.4), 0.025, "wood", 6)
        m.box(-0.15, 0.15, -0.09, 0.1, 0.85, 1.30, body)
        m.ellipsoid(0, 0, 1.48, 0.10, 0.10, 0.13, frame, 8, 3)
        for x in (-0.085, 0.085):
            m.ellipsoid(x, 0, 1.58, 0.05, 0.035, 0.06, body, 6, 2)
        m.ellipsoid(0, 0.12, 1.46, 0.055, 0.11, 0.05, frame, 6, 2)
        for a, b in [
            ((-0.12, 0, 1.25), (-0.35, 0, 1.65)),
            ((-0.35, 0, 1.65), (-0.46, 0.02, 1.74)),
            ((0.12, 0, 1.25), (0.39, 0.02, 1.35)),
            ((0.39, 0.02, 1.35), (0.45, 0.08, 1.15)),
            ((-0.08, 0, 0.88), (-0.15, 0.02, 0.52)),
            ((-0.15, 0.02, 0.52), (-0.22, 0.08, 0.29)),
            ((0.08, 0, 0.88), (0.18, 0.04, 0.55)),
            ((0.18, 0.04, 0.55), (0.12, 0.08, 0.34)),
        ]:
            m.segment(a, b, 0.045, body, 6)
    elif kind == "canopy":
        ps = [
            (-0.5, -0.45, 2.10),
            (0.5, -0.45, 2.10),
            (0.5, 0.50, 1.85),
            (-0.5, 0.50, 1.85),
        ]
        m.face(ps, body)
        m.face(ps[::-1], body)
        for x in (-0.47, 0.47):
            m.segment((x, -0.45, 1.55), (x, 0.50, 1.85), 0.013, frame, 6)
    elif kind == "wheelchair":
        m.box(-0.25, 0.25, -0.24, 0.24, 0.44, 0.49, body)
        m.box(-0.25, 0.25, -0.27, -0.23, 0.49, 0.93, body)
        for x in (-0.32, 0.32):
            wheel = Mesh()
            wheel.torus(0, 0, 0, 0.29, 0.025, frame, 16, 4)
            for ps, mat, uv in wheel.faces:
                m.face([(x + z, y, 0.32 - px) for px, y, z in ps], mat, uv)
            for i in range(8):
                angle = i * math.tau / 8
                m.segment(
                    (x, 0, 0.32),
                    (x, math.cos(angle) * 0.28, 0.32 + math.sin(angle) * 0.28),
                    0.004,
                    frame,
                    5,
                )
            m.segment((x, -0.27, 0.25), (x, 0.36, 0.24), 0.017, frame)
            m.segment((x, -0.26, 0.45), (x, -0.26, 0.98), 0.017, frame)
            m.segment((x, -0.26, 0.70), (x, 0.26, 0.70), 0.018, frame)
            m.ellipsoid(x, 0.38, 0.075, 0.055, 0.055, 0.075, frame, 8, 3)
        m.box(-0.23, 0.23, 0.39, 0.62, 0.08, 0.11, body)
    elif kind == "shopping cart":
        for x in (-0.25, 0.25):
            m.segment((x, -0.3, 0.13), (x, 0.35, 0.13), 0.015, frame)
            m.segment((x, -0.30, 0.13), (x, -0.30, 0.72), 0.015, frame)
            for y in (-0.3, 0.35):
                m.ellipsoid(x, y, 0.06, 0.045, 0.045, 0.06, frame, 8, 3)
        for z, width in ((0.35, 0.21), (0.72, 0.3)):
            m.segment((-width, -0.28, z), (width, -0.28, z), 0.012, frame)
            m.segment((-width, 0.36, z), (width, 0.36, z), 0.012, frame)
            for x in (-width, width):
                m.segment((x, -0.28, z), (x, 0.36, z), 0.012, frame)
        for i in range(7):
            x = -0.21 + i * 0.07
            m.segment((x, -0.28, 0.35), (x / 0.21 * 0.3, -0.28, 0.72), 0.005, frame, 5)
            m.segment((x, 0.36, 0.35), (x / 0.21 * 0.3, 0.36, 0.72), 0.005, frame, 5)
        for i in range(8):
            y = -0.28 + i * 0.64 / 7
            for sign in (-1, 1):
                m.segment(
                    (sign * 0.21, y, 0.35), (sign * 0.3, y, 0.72), 0.005, frame, 5
                )
        m.segment((-0.3, -0.40, 0.82), (0.3, -0.40, 0.82), 0.022, body)
        for x in (-0.3, 0.3):
            m.segment((x, -0.28, 0.72), (x, -0.40, 0.82), 0.013, frame)
    elif kind == "guitar":
        m.ellipsoid(0, 0, 0.30, 0.19, 0.065, 0.20, body, 12, 4)
        m.ellipsoid(0, 0, 0.51, 0.14, 0.055, 0.15, body, 12, 4)
        m.box(-0.027, 0.027, -0.025, 0.025, 0.55, 1.21, frame)
        m.box(-0.05, 0.05, -0.025, 0.025, 1.21, 1.38, body)
        for x in (-0.015, -0.005, 0.005, 0.015):
            m.segment((x, 0.069, 0.22), (x, 0.027, 1.30), 0.0014, frame, 4)
        m.box(-0.07, 0.07, 0.065, 0.075, 0.25, 0.29, frame)
        for x in (-0.18, 0.18):
            m.segment((0, -0.05, 0.12), (x, 0.18, 0), 0.012, frame, 6)
    elif kind == "amplifier":
        m.box(-0.26, 0.26, -0.18, 0.18, 0, 0.58, body)
        m.box(-0.27, 0.27, -0.19, 0.19, 0.58, 0.75, body)
        m.segment((0, 0.18, 0.29), (0, 0.195, 0.29), 0.19, frame, 16)
        m.segment((-0.12, 0, 0.80), (0.12, 0, 0.80), 0.015, frame)
    elif kind == "stage":
        m.box(-0.5, 0.5, -0.5, 0.5, 0, 0.43, frame)
        m.box(-0.5, 0.5, -0.5, 0.5, 0.43, 0.48, body)
        if "stairs" in label:
            m.box(-0.38, 0.38, 0.5, 0.70, 0, 0.30, body)
            m.box(-0.38, 0.38, 0.70, 0.88, 0, 0.15, body)
    elif kind == "antenna":
        m.segment((0, 0, 0), (0, 0, 1.6), 0.012, frame)
        for y in (-0.24, 0.24):
            m.segment((0, y, 1.27), (0, y, 1.56), 0.007, frame, 5)
            m.segment((0, y, 1.5), (0.40, y, 1.5), 0.007, frame, 5)
            m.segment((0, y, 1.5), (-0.40, y, 1.5), 0.007, frame, 5)
        for x in (-0.35, -0.18, 0, 0.18, 0.35):
            m.segment((x, -0.45, 1.5), (x, 0.45, 1.5), 0.005, body, 5)
    elif kind == "handcuffs":
        for x in (-0.095, 0.095):
            m.torus(x, 0, 0.02, 0.055, 0.008, body, 12, 4)
        m.segment((-0.035, 0, 0.02), (0.035, 0, 0.02), 0.007, frame, 5)
    elif kind == "snake":
        points = [
            (-0.24, -0.04, 0.025),
            (-0.15, 0.04, 0.025),
            (-0.05, 0.05, 0.025),
            (0.05, -0.04, 0.025),
            (0.17, -0.05, 0.03),
            (0.24, 0, 0.045),
        ]
        for a, b in zip(points, points[1:]):
            m.segment(a, b, 0.015, body, 6)
        m.ellipsoid(0.24, 0, 0.045, 0.035, 0.023, 0.018, body, 8, 3)
    elif kind == "electric column":
        for x in (-0.05, 0.05):
            m.segment((x, 0, 0), (x, 0, 1.05), 0.025, frame)
        m.box(-0.095, 0.095, -0.06, 0.06, 1.0, 1.24, body)
    elif kind == "video camera":
        m.box(-0.13, 0.13, -0.08, 0.08, 0, 0.13, body)
        m.segment((0, 0.08, 0.06), (0, 0.15, 0.06), 0.042, frame, 12)
        m.segment((-0.10, -0.03, 0.17), (0.10, -0.03, 0.17), 0.012, frame, 6)
    elif kind == "display revolver":
        m.box(-0.22, 0.22, -0.12, 0.12, 0, 0.025, "wood")
        for x in (-0.12, 0.12):
            m.segment((x, 0, 0.025), (x, 0, 0.10), 0.007, frame, 5)
        m.segment((-0.03, 0, 0.13), (0.19, 0, 0.13), 0.017, body, 8)
        m.segment((-0.045, -0.025, 0.13), (-0.045, 0.025, 0.13), 0.034, body, 8)
        m.box(-0.11, -0.055, -0.02, 0.02, 0.04, 0.12, frame)
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    return (
        project_front(m.transformed(degrees), name, values, image, solid),
        kind + " profile",
    )
