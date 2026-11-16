"""Rocco counters, filing drawers and lockers rebuilt from their reference layouts."""

from model_geometry import Mesh
from begonia_furniture import material, chamfer, handle, orient


PALETTES = {
    "Raw": ((129, 83, 39), (161, 107, 55)),
    "Brown": ((119, 79, 43), (165, 124, 80)),
    "Blue": ((61, 83, 98), (155, 88, 53)),
    "Coffee": ((100, 79, 68), (132, 112, 98)),
    "Red": ((149, 57, 57), (172, 79, 80)),
    "Green": ((117, 128, 87), (165, 167, 129)),
    "White": ((205, 192, 172), (187, 166, 139)),
    "Yellow": ((173, 160, 111), (181, 170, 125)),
    "Silvery": ((137, 143, 144), (153, 158, 156)),
    "Black": ((44, 48, 46), (66, 70, 64)),
}


def panel_door(m, x0, x1, y, z0, z1, body, trim, metal, hinge="left"):
    m.box(x0, x1, y, y + 0.022, z0, z1, trim)
    m.box(x0 + 0.024, x1 - 0.024, y + 0.022, y + 0.028, z0 + 0.026, z1 - 0.026, body)
    hx = x1 - 0.055 if hinge == "left" else x0 + 0.055
    m.box(
        hx - 0.011,
        hx + 0.011,
        y + 0.029,
        y + 0.052,
        (z0 + z1) / 2 - 0.014,
        (z0 + z1) / 2 + 0.014,
        metal,
    )
    for z in (z0 + 0.055, z1 - 0.055):
        x = x0 + 0.012 if hinge == "left" else x1 - 0.012
        m.box(x - 0.01, x + 0.01, y + 0.022, y + 0.03, z - 0.017, z + 0.017, trim)


def drawer(m, x0, x1, y, z0, z1, body, trim, metal, paper, vent=False, label=True):
    m.box(x0, x1, y, y + 0.022, z0, z1, trim)
    m.box(x0 + 0.017, x1 - 0.017, y + 0.022, y + 0.027, z0 + 0.018, z1 - 0.018, body)
    cx = (x0 + x1) / 2
    half = min(0.055, (x1 - x0) * 0.16)
    handle(m, cx - half, cx + half, y + 0.028, (z0 + z1) / 2, metal)
    if vent:
        for z in (z0 + 0.045, z0 + 0.066, z0 + 0.087):
            m.box(x0 + 0.04, x1 - 0.04, y + 0.029, y + 0.031, z, z + 0.006, metal)
    elif label:
        m.box(
            cx - 0.065, cx + 0.065, y + 0.028, y + 0.031, z1 - 0.05, z1 - 0.025, paper
        )


def carcass(m, x0, x1, y0, y1, z0, z1, body, inside):
    m.box(x0, x1, y0, y1, z0, z0 + 0.035, body)
    m.box(x0, x0 + 0.025, y0, y1, z0, z1, body)
    m.box(x1 - 0.025, x1, y0, y1, z0, z1, body)
    m.box(x0 + 0.025, x1 - 0.025, y0, y0 + 0.025, z0, z1, body)
    a, b = x0 + 0.026, x1 - 0.026
    c = y0 + 0.026
    f = z0 + 0.036
    m.face([(a, c, f), (a, c, z1), (b, c, z1), (b, c, f)], inside)
    m.face([(a, c, f), (a, y1, f), (a, y1, z1), (a, c, z1)], inside)
    m.face([(b, c, z1), (b, y1, z1), (b, y1, f), (b, c, f)], inside)
    m.face([(a, c, f), (b, c, f), (b, y1, f), (a, y1, f)], inside)


def prism(m, ring, z0, z1, body):
    m.face([(x, y, z0) for x, y in reversed(ring)], body)
    m.face([(x, y, z1) for x, y in ring], body)
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face([(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], body)


def make(owner, name, props, values, image, solid):
    if owner != "Roccos_Tiles":
        return None
    counter = name.startswith("Roccos_Tiles_Counters_")
    locker = name.startswith("Roccos_Tiles_Locker_01_")
    office = (
        name.startswith("Roccos_Tiles_Office_01_")
        and props.get("CustomName") == "Filing Cabinet"
    )
    if not (counter or locker or office):
        return None
    group = props.get("GroupName", "")
    custom = props.get("CustomName", "")
    words = group.split()
    letter = words[0] if words else ""
    color = next((w for w in words if w in PALETTES), "Silvery")
    rgb, toprgb = PALETTES[color]
    paint = color.lower()
    if locker and custom == "Military Small Locker" and color == "Green":
        rgb = (96, 99, 66)
        paint += "military"
    if not counter:
        if color == "Blue":
            rgb = (69, 100, 153)
        if office:
            rgb = {
                "Blue": (155, 167, 174),
                "Red": (174, 135, 132),
                "Yellow": (181, 175, 135),
                "Silvery": (170, 171, 167),
            }.get(color, rgb)
            paint += "filing"
        if locker:
            base = int(name.rsplit("_", 1)[1]) // 4 * 4
            # Several upstream color labels disagree with their actual pixels.
            rgb = {
                0: (96, 99, 66),
                4: (72, 89, 102),
                8: (112, 94, 77),
                12: (73, 74, 66),
                32: (157, 159, 151),
                36: (108, 90, 74),
                40: (130, 92, 92),
                44: (72, 94, 108),
                48: (171, 160, 105),
                52: (70, 106, 169),
                56: (174, 174, 157),
                60: (166, 167, 160),
                120: (157, 159, 151),
                124: (157, 159, 151),
            }[base]
            paint = "locker_" + str(base)
        toprgb = tuple(min(255, c + 14) for c in rgb)
    body = material(solid, "rocco_" + paint, rgb)
    top = material(
        solid,
        ("rocco_counter_top_" if counter else "rocco_painted_top_") + paint,
        toprgb,
    )
    trim = material(solid, "rocco_trim_" + paint, tuple(min(255, c + 12) for c in rgb))
    inside = material(solid, "rocco_inner_" + paint, tuple(max(0, c - 22) for c in rgb))
    metal = material(solid, "rocco_hardware", (116, 120, 116))
    dark = material(solid, "rocco_recess", (38, 42, 38))
    paper = material(solid, "rocco_label", (187, 183, 155))
    m = Mesh()
    if counter:
        wall = custom == "Wall Counter"
        corner = "Corner" in group
        if wall:
            z0, z1 = 1.35, 1.98
            if corner:
                m.box(-0.48, 0.48, -0.50, -0.18, z0, z1, body)
                m.box(-0.48, -0.16, -0.18, 0.45, z0, z1, body)
                panel_door(
                    m, -0.13, 0.45, -0.178, z0 + 0.035, z1 - 0.035, body, trim, metal
                )
                part = Mesh()
                panel_door(
                    part, -0.27, 0.27, 0, z0 + 0.035, z1 - 0.035, body, trim, metal
                )
                m.add(part.transformed(-90, dx=-0.158, dy=0.135))
            else:
                carcass(m, -0.48, 0.48, -0.50, -0.18, z0, z1, body, inside)
                m.box(-0.48, 0.48, -0.50, -0.18, z1 - 0.03, z1, body)
                if letter == "D":
                    m.box(
                        -0.45,
                        0.45,
                        -0.47,
                        -0.19,
                        (z0 + z1) / 2,
                        (z0 + z1) / 2 + 0.025,
                        body,
                    )
                else:
                    for i, (a, b) in enumerate(((-0.45, -0.008), (0.008, 0.45))):
                        hinge = (
                            ("left" if i == 0 else "right")
                            if letter == "A"
                            else "right" if letter == "B" else "left"
                        )
                        panel_door(
                            m,
                            a,
                            b,
                            -0.178,
                            z0 + 0.035,
                            z1 - 0.035,
                            body,
                            trim,
                            metal,
                            hinge,
                        )
            world = orient(m, props)
            if values is not None:
                # Packed trim offsets retain the source's mounting height.
                pts = [p for ps, mat, uv in world.faces for p in ps]
                target = values[5] + image.getchannel("A").getbbox()[1]
                shift = (
                    min(224 + 32 * (x + y) - 78.383666 * z for x, y, z in pts) - target
                ) / 78.383666
                world = world.transformed(dz=shift)
            return world, "Rocco reference " + group + " wall cabinet"
        if letter == "Surface":
            m.box(-0.49, 0.49, -0.38, 0.38, 0.88, 0.935, top)
            return orient(m, props), "Rocco reference countertop slab"
        if corner:
            if letter in ("A", "B"):
                m.box(-0.47, 0.47, -0.36, -0.015, 0.04, 0.88, body)
                m.box(-0.47, -0.015, -0.015, 0.44, 0.04, 0.88, body)
                m.box(-0.49, 0.49, -0.38, 0.005, 0.88, 0.935, top)
                m.box(-0.49, 0.005, 0.005, 0.46, 0.88, 0.935, top)
                m.box(-0.45, 0.47, -0.36, -0.31, 0.01, 0.04, inside)
                m.box(-0.47, -0.42, -0.31, 0.43, 0.01, 0.04, inside)
            else:
                ring = [
                    (-0.47, -0.36),
                    (0.47, -0.36),
                    (0.47, 0.04),
                    (0.06, 0.44),
                    (-0.47, 0.44),
                ]
                prism(m, ring, 0.04, 0.88, body)
                prism(m, [(x * 1.035, y * 1.045) for x, y in ring], 0.88, 0.935, top)
                part = Mesh()
                panel_door(part, -0.265, -0.006, 0, 0.10, 0.81, body, trim, metal)
                panel_door(
                    part, 0.006, 0.265, 0, 0.10, 0.81, body, trim, metal, "right"
                )
                m.add(part.transformed(-44.3, dx=0.266, dy=0.242))
            return orient(m, props), "Rocco reference " + group + " corner cabinet"
        if letter == "E":
            m.box(-0.47, 0.47, -0.36, 0.36, 0.70, 0.88, body)
            m.box(-0.44, 0.44, 0.361, 0.383, 0.72, 0.855, trim)
            m.box(-0.39, 0.39, 0.384, 0.389, 0.76, 0.81, inside)
            for z in (0.765, 0.785, 0.805):
                m.box(-0.37, 0.37, 0.389, 0.392, z, z + 0.006, body)
        else:
            carcass(m, -0.47, 0.47, -0.36, 0.36, 0.04, 0.88, body, inside)
            m.box(-0.44, 0.44, -0.33, 0.33, 0.01, 0.04, inside)
            m.box(-0.012, 0.012, -0.33, 0.34, 0.075, 0.88, body)
            if letter in ("A", "B"):
                open_left = letter == "A"
                a, b = (-0.44, -0.015) if open_left else (0.015, 0.44)
                m.box(a, b, -0.33, 0.345, 0.44, 0.465, body)
                a, b = (0.015, 0.44) if open_left else (-0.44, -0.015)
                panel_door(
                    m,
                    a,
                    b,
                    0.361,
                    0.085,
                    0.85,
                    body,
                    trim,
                    metal,
                    "left" if open_left else "right",
                )
            elif letter == "C":
                for i, (a, b) in enumerate(((-0.44, -0.012), (0.012, 0.44))):
                    panel_door(
                        m,
                        a,
                        b,
                        0.361,
                        0.085,
                        0.645,
                        body,
                        trim,
                        metal,
                        "left" if i == 0 else "right",
                    )
                    drawer(
                        m, a, b, 0.361, 0.66, 0.85, body, trim, dark, paper, label=False
                    )
            else:
                panel_door(m, -0.44, -0.012, 0.361, 0.085, 0.85, body, trim, metal)
                panel_door(
                    m, 0.012, 0.44, 0.361, 0.085, 0.85, body, trim, metal, "right"
                )
        m.box(-0.49, 0.49, -0.38, 0.38, 0.88, 0.935, top)
        if letter == "F":
            for x in (-0.33, 0.33):
                m.box(x - 0.02, x + 0.02, -0.32, -0.04, 0.935, 1.92, body)
            m.box(-0.31, 0.31, -0.32, -0.295, 0.935, 1.92, inside)
            for z in (1.24, 1.57):
                m.box(-0.31, 0.31, -0.295, -0.025, z, z + 0.028, body)
            m.box(-0.36, 0.36, -0.35, -0.01, 1.92, 1.97, top)
        return orient(m, props), "Rocco reference " + group + " counter"
    if office:
        h = 0.94
        carcass(m, -0.29, 0.29, -0.28, 0.28, 0.035, h, body, inside)
        chamfer(m, -0.30, 0.30, -0.29, 0.29, h - 0.035, h + 0.015, 0.015, top)
        if letter == "A":
            for z0, z1 in ((0.69, 0.89), (0.48, 0.68), (0.07, 0.47)):
                drawer(
                    m,
                    -0.265,
                    0.265,
                    0.281,
                    z0,
                    z1,
                    body,
                    trim,
                    metal,
                    paper,
                    label=False,
                )
            m.box(-0.11, 0.11, 0.311, 0.314, 0.35, 0.40, trim)
            m.box(-0.095, 0.095, 0.314, 0.315, 0.36, 0.39, body)
        elif letter == "B":
            drawer(m, -0.265, 0.265, 0.281, 0.49, 0.89, body, trim, metal, paper, True)
            drawer(m, -0.265, 0.265, 0.281, 0.07, 0.47, body, trim, metal, paper, True)
        else:
            panel_door(m, -0.265, 0.265, 0.281, 0.07, 0.89, body, trim, metal)
            m.box(-0.095, 0.095, 0.311, 0.314, 0.78, 0.82, paper)
        return (
            orient(m.transformed(scale=1.4), props),
            "Rocco reference " + group + " filing cabinet",
        )
    if custom == "Military Small Locker":
        z0, h = 0.04, 1.38
        carcass(m, -0.44, 0.44, -0.26, 0.26, z0, h, body, dark)
        m.box(-0.45, 0.45, -0.27, 0.27, h - 0.03, h + 0.02, top)
        for row in range(2):
            for col in range(2):
                x0 = -0.41 + col * 0.42
                x1 = x0 + 0.40
                a = 0.09 + row * 0.62
                b = a + 0.59
                for x in (x0, x1):
                    m.box(x - 0.015, x + 0.015, 0.261, 0.284, a, b, trim)
                for z in (a, b):
                    m.box(x0, x1, 0.261, 0.284, z - 0.015, z + 0.015, trim)
                for i in range(8):
                    x = x0 + 0.035 + i * (x1 - x0 - 0.07) / 7
                    m.box(
                        x - 0.002, x + 0.002, 0.273, 0.277, a + 0.025, b - 0.025, metal
                    )
                for i in range(12):
                    z = a + 0.035 + i * (b - a - 0.07) / 11
                    m.box(
                        x0 + 0.025,
                        x1 - 0.025,
                        0.274,
                        0.278,
                        z - 0.002,
                        z + 0.002,
                        metal,
                    )
                m.box(
                    x1 - 0.05,
                    x1 - 0.035,
                    0.285,
                    0.305,
                    (a + b) / 2 - 0.02,
                    (a + b) / 2 + 0.02,
                    metal,
                )
    else:
        rows, cols, h = (
            (4, 3, 1.65)
            if custom == "Bank Locker"
            else (
                (8, 2, 1.65)
                if custom == "Mail Locker"
                else (2, 2, 1.84) if "4 Doors" in custom else (1, 2, 1.84)
            )
        )
        carcass(m, -0.43, 0.43, -0.27, 0.27, 0.04, h, body, inside)
        m.box(-0.44, 0.44, -0.28, 0.28, h - 0.025, h + 0.025, top)
        for row in range(rows):
            for col in range(cols):
                x0 = -0.40 + col * 0.80 / cols
                x1 = x0 + 0.80 / cols - 0.015
                z0 = 0.08 + row * (h - 0.12) / rows
                z1 = z0 + (h - 0.12) / rows - 0.02
                if custom in ("Bank Locker", "Mail Locker"):
                    drawer(m, x0, x1, 0.271, z0, z1, body, trim, metal, paper)
                else:
                    panel_door(
                        m,
                        x0,
                        x1,
                        0.271,
                        z0,
                        z1,
                        body,
                        trim,
                        metal,
                        "left" if col == 0 else "right",
                    )
                    levels = (
                        (z1 - 0.12,)
                        if custom == "Industry Locker"
                        else (z0 + 0.09, z1 - 0.12)
                    )
                    for level in levels:
                        for j in range(3):
                            m.box(
                                x0 + 0.04,
                                x1 - 0.04,
                                0.301,
                                0.305,
                                level + j * 0.028,
                                level + j * 0.028 + 0.008,
                                dark,
                            )
                    hx = x1 - 0.055 if col == 0 else x0 + 0.055
                    m.box(
                        hx - 0.009,
                        hx + 0.009,
                        0.302,
                        0.326,
                        (z0 + z1) / 2 - 0.04,
                        (z0 + z1) / 2 + 0.04,
                        metal,
                    )
        if custom == "Industry Locker":
            m.box(0.10, 0.22, 0.304, 0.307, 1.29, 1.40, paper)
            for z in (1.315, 1.345, 1.375):
                m.box(0.12, 0.20, 0.308, 0.310, z, z + 0.008, dark)
    return orient(m, props), "Rocco reference " + group + " " + custom
