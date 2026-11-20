"""Individually built Begonia furniture with opaque materials on every side."""

import math
import random
from PIL import Image
from model_geometry import Mesh
from grid_layout import canonical_grid
from mesh_clip import partition


def material(images, name, rgb):
    key = "begonia_" + name
    if key not in images:
        image = Image.new("RGBA", (16, 16))
        rng = random.Random(name)
        for y in range(16):
            for x in range(16):
                noise = rng.randrange(-2, 3)
                image.putpixel(
                    (x, y), tuple(max(0, min(255, c + noise)) for c in rgb) + (255,)
                )
        images[key] = image
    return key


def chamfer(mesh, x0, x1, y0, y1, z0, z1, edge, color):
    ring = [
        (x0 + edge, y0),
        (x1 - edge, y0),
        (x1, y0 + edge),
        (x1, y1 - edge),
        (x1 - edge, y1),
        (x0 + edge, y1),
        (x0, y1 - edge),
        (x0, y0 + edge),
    ]
    mesh.face([(x, y, z0) for x, y in reversed(ring)], color)
    mesh.face([(x, y, z1) for x, y in ring], color)
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        mesh.face([(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], color)


def extrude_yz(mesh, x0, x1, ring, color):
    mesh.face([(x0, y, z) for y, z in reversed(ring)], color)
    mesh.face([(x1, y, z) for y, z in ring], color)
    for i, (y, z) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        mesh.face([(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)], color)


def wheel(mesh, x, y, z, radius, rubber, metal):
    part = Mesh()
    part.frustum(0, 0, 0, radius, radius, 0.045, rubber, 12)
    part.frustum(0, 0, -0.003, radius * 0.43, radius * 0.43, 0.051, metal, 8)
    part.faces = [
        ([(a + x, c + y - 0.0225, b + z) for a, b, c in ps], mat, uv)
        for ps, mat, uv in part.faces
    ]
    # Swapping Y/Z reverses handedness.
    part.faces = [(ps[::-1], mat, uv[::-1]) for ps, mat, uv in part.faces]
    mesh.add(part)


def handle(mesh, x0, x1, y, z, metal):
    for x in (x0, x1):
        mesh.box(x - 0.014, x + 0.014, y, y + 0.035, z - 0.018, z + 0.018, metal)
    mesh.box(x0 - 0.014, x1 + 0.014, y + 0.025, y + 0.052, z - 0.012, z + 0.012, metal)


def orient(mesh, props):
    (gx, gy), cells = canonical_grid(props)
    nx, ny = gx - min(x for x, y in cells), gy - min(y for x, y in cells)
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    return partition(mesh.transformed(dx=-nx, dy=-ny).transformed(rotation), props)


def make(owner, name, props, values, image, solid):
    if owner not in ("LiuDing_Tiles", "Roccos_Tiles"):
        return None
    index = int(name.rsplit("_", 1)[1])
    group = props.get("GroupName", "").lower()
    kind = None
    if owner == "Roccos_Tiles":
        if name.startswith("Roccos_Tiles_Appliances_01_"):
            kind = (
                "dispenser"
                if index < 16
                else (
                    "ibc"
                    if index < 20
                    else "barrel" if index < 24 or index >= 40 else "stove"
                )
            )
        elif name.startswith("Roccos_Tiles_Case_01_"):
            kind = "flight case"
        elif name.startswith("Roccos_Tiles_Television_01_"):
            kind = "portable television"
    else:
        if name.startswith("LiuDing_Tiles_aircraft_"):
            kind = {
                "scissor lift": "scissor lift",
                "car jack": "car jack",
                "engine_crane": "engine crane",
                "pallet_jack": "pallet jack",
                "ladder01": "stepladder",
                "ladder02": "step stool",
            }.get(group)
        elif name.startswith("LiuDing_Tiles_coffee_02_") and group == "coffee chari":
            kind = "cafe chair"
        elif name.startswith("LiuDing_Tiles_coffee_") and group == "long bench":
            kind = "wood bench"
        elif name.startswith("LiuDing_Tiles_express_") and group == "platform":
            kind = "parcel cart"
    if kind is None:
        return None
    metal = material(solid, "brushed_metal", (145, 151, 149))
    dark = material(solid, "dark_steel", (53, 59, 58))
    rubber = material(solid, "rubber", (26, 29, 28))
    white = material(solid, "ivory", (188, 189, 170))
    black = material(solid, "case_black", (47, 48, 44))
    red = material(solid, "enamel_red", (139, 48, 33))
    blue = material(solid, "case_blue", (61, 83, 100))
    green = material(solid, "case_green", (73, 83, 56))
    tan = material(solid, "cardboard", (153, 121, 80))
    wood = material(solid, "wood", (117, 78, 42))
    woodlight = material(solid, "wood_edge", (157, 113, 64))
    m = Mesh()
    if kind == "portable television":
        body = material(
            solid,
            "tv_white" if index < 4 else "tv_dark",
            (160, 158, 139) if index < 4 else (58, 60, 56),
        )
        bezel = material(solid, "tv_bezel", (76, 80, 72))
        glass = material(
            solid,
            "tv_blue_glass" if index < 4 else "tv_brown_glass",
            (68, 102, 114) if index < 4 else (99, 56, 41),
        )
        chamfer(m, -0.34, 0.34, -0.27, 0.27, 0.035, 0.37, 0.025, body)
        for x in (-0.27, 0.27):
            for y in (-0.21, 0.21):
                m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.008, 0.039, rubber)
        m.box(-0.30, 0.13, 0.272, 0.282, 0.065, 0.337, bezel)
        m.box(-0.275, 0.105, 0.283, 0.288, 0.087, 0.315, rubber)
        # Opaque curved-screen approximation; knobs and bezel remain separate geometry.
        m.box(-0.263, 0.093, 0.289, 0.298, 0.098, 0.303, glass)
        for x in (-0.15, 0.15):
            m.box(x - 0.018, x + 0.018, -0.035, 0.035, 0.37, 0.415, body)
        m.box(-0.168, 0.168, -0.025, 0.025, 0.407, 0.438, body)
        for z in (0.265, 0.16):
            wheel(m, 0.235, 0.285, z, 0.027, rubber, metal)
        for x in (0.175, 0.23, 0.285):
            m.box(x - 0.01, x + 0.01, 0.274, 0.288, 0.085, 0.10, dark)
        for x in (-0.344, 0.344):
            for y in (
                -0.20,
                -0.16,
                -0.12,
                -0.08,
                -0.04,
                0,
                0.04,
                0.08,
                0.12,
                0.16,
                0.20,
            ):
                m.box(x - 0.003, x + 0.003, y - 0.006, y + 0.006, 0.09, 0.29, dark)
        for x in (
            -0.25,
            -0.21,
            -0.17,
            -0.13,
            -0.09,
            -0.05,
            0.05,
            0.09,
            0.13,
            0.17,
            0.21,
            0.25,
        ):
            m.box(x - 0.006, x + 0.006, -0.20, -0.09, 0.3705, 0.374, dark)
        m.box(-0.22, 0.22, -0.276, -0.272, 0.10, 0.27, bezel)
        for x in (-0.15, 0, 0.15):
            m.box(x - 0.025, x + 0.025, -0.284, -0.276, 0.15, 0.17, metal)
        for x in (-0.29, 0.29):
            for z in (0.08, 0.32):
                m.box(x - 0.006, x + 0.006, -0.276, -0.272, z - 0.006, z + 0.006, dark)
    elif kind == "dispenser":
        body = material(
            solid,
            "dispenser_old" if index >= 8 else "dispenser_new",
            (170, 157, 112) if index >= 8 else (181, 182, 166),
        )
        trim = material(solid, "dispenser_trim", (134, 135, 120))
        chamfer(m, -0.27, 0.27, -0.24, 0.24, 0.045, 1.10, 0.025, body)
        m.box(-0.265, 0.265, -0.235, 0.235, 0.015, 0.065, dark)
        chamfer(m, -0.285, 0.285, -0.255, 0.255, 1.08, 1.145, 0.025, white)
        # Recess stays solid behind the taps instead of depending on sprite alpha.
        m.box(-0.205, 0.205, 0.242, 0.249, 0.65, 0.97, dark)
        m.box(-0.215, -0.178, 0.242, 0.29, 0.64, 0.98, body)
        m.box(0.178, 0.215, 0.242, 0.29, 0.64, 0.98, body)
        m.box(-0.215, 0.215, 0.242, 0.29, 0.95, 1.005, body)
        m.box(-0.21, 0.21, 0.242, 0.34, 0.625, 0.665, trim)
        for x, col in ((-0.105, blue), (0.105, red)):
            m.box(x - 0.027, x + 0.027, 0.25, 0.32, 0.885, 0.925, col)
            m.box(x - 0.014, x + 0.014, 0.30, 0.345, 0.84, 0.89, metal)
        m.box(-0.215, 0.215, 0.242, 0.254, 0.12, 0.575, body)
        for z in (0.175, 0.205, 0.235):
            m.box(-0.17, 0.17, 0.255, 0.259, z, z + 0.008, trim)
        for z in (0.19, 0.24, 0.29, 0.34):
            m.box(-0.274, -0.27, -0.12, 0.12, z, z + 0.012, dark)
        for x in (-0.18, 0.18):
            m.box(x - 0.012, x + 0.012, -0.248, -0.241, 0.17, 0.89, trim)
        if 4 <= index < 8 or 12 <= index < 16:
            water = material(solid, "water_bottle", (66, 128, 151))
            rim = material(solid, "water_ridge", (91, 150, 167))
            m.frustum(0, 0, 1.145, 0.085, 0.085, 0.10, water, 16)
            m.frustum(0, 0, 1.245, 0.085, 0.175, 0.10, water, 16)
            m.frustum(0, 0, 1.345, 0.175, 0.175, 0.33, water, 16)
            m.frustum(0, 0, 1.675, 0.175, 0.145, 0.055, water, 16)
            for z in (1.36, 1.43, 1.59, 1.66):
                m.torus(0, 0, z, 0.174, 0.009, rim, 16, 4)
        else:
            m.frustum(0, 0, 1.145, 0.087, 0.087, 0.008, trim, 16)
    elif kind == "ibc":
        tank = white if index < 18 else green
        m.box(-0.43, 0.43, -0.39, 0.39, 0.09, 0.16, dark)
        for x in (-0.35, 0, 0.35):
            m.box(x - 0.045, x + 0.045, -0.4, 0.4, 0, 0.10, dark)
        chamfer(m, -0.38, 0.38, -0.35, 0.35, 0.16, 1.05, 0.075, tank)
        for x in (-0.4, -0.2, 0, 0.2, 0.4):
            for y in (-0.37, 0.37):
                m.segment((x, y, 0.16), (x, y, 1.06), 0.012, metal, 6)
        for y in (-0.37, -0.185, 0, 0.185, 0.37):
            for x in (-0.4, 0.4):
                m.segment((x, y, 0.16), (x, y, 1.06), 0.012, metal, 6)
        for z in (0.2, 0.43, 0.67, 0.91, 1.065):
            for x in (-0.4, 0.4):
                m.segment((x, -0.37, z), (x, 0.37, z), 0.012, metal, 6)
            for y in (-0.37, 0.37):
                m.segment((-0.4, y, z), (0.4, y, z), 0.012, metal, 6)
        m.frustum(0, 0, 1.05, 0.083, 0.083, 0.035, dark, 12)
        m.box(-0.07, 0.07, 0.35, 0.40, 0.19, 0.26, dark)
        m.box(-0.05, 0.05, 0.40, 0.46, 0.19, 0.23, blue)
    elif kind == "barrel":
        colors = (
            [blue, material(solid, "orange_barrel", (155, 104, 64)), green, white]
            if index < 24
            else [red, tan, blue, green]
        )
        body = colors[(index - 20) % 4 if index < 24 else (index - 40) % 4]
        m.frustum(0, 0, 0.025, 0.265, 0.29, 0.06, body, 20)
        m.frustum(0, 0, 0.085, 0.29, 0.29, 0.85, body, 20)
        m.frustum(0, 0, 0.935, 0.29, 0.265, 0.05, body, 20)
        for z in (0.05, 0.32, 0.68, 0.96):
            m.torus(0, 0, z, 0.287, 0.012, body, 20, 4)
        if index >= 40:
            m.frustum(0, 0, 0.42, 0.291, 0.291, 0.16, white, 20)
        m.frustum(0, 0, 0.985, 0.257, 0.257, 0.012, body if index >= 40 else rubber, 20)
        m.torus(0, 0, 0.997, 0.265, 0.012, body, 20, 4)
        if index >= 40:
            for x, y, r in ((-0.12, 0.1, 0.035), (0.14, -0.07, 0.022)):
                m.frustum(x, y, 1.0, r, r, 0.012, dark, 10)
        else:
            # A small stencil belongs on the shell; avoid projecting the whole sprite.
            for angle in (0, 120, 240):
                theta = math.radians(angle)
                for points in (
                    [(-0.055, 0.72), (0.025, 0.72), (0.025, 0.76), (-0.055, 0.76)],
                    [(0.025, 0.70), (0.065, 0.74), (0.025, 0.78)],
                ):
                    rotated = [
                        (
                            x * math.cos(theta) - (z - 0.74) * math.sin(theta),
                            x * math.sin(theta) + (z - 0.74) * math.cos(theta) + 0.74,
                        )
                        for x, z in points
                    ]
                    m.face([(x, 0.294, z) for x, z in reversed(rotated)], white)
    elif kind == "stove":
        body = green if index in range(24, 28) or index in range(32, 36) else red
        m.box(-0.32, 0.32, -0.21, 0.21, 0.025, 0.095, body)
        m.box(-0.31, 0.10, -0.20, 0.20, 0.095, 0.12, dark)
        m.frustum(-0.10, 0, 0.12, 0.11, 0.11, 0.014, rubber, 16)
        m.frustum(-0.10, 0, 0.134, 0.052, 0.052, 0.015, metal, 12)
        for x in (-0.24, 0.035):
            m.box(x - 0.009, x + 0.009, -0.145, 0.145, 0.15, 0.185, dark)
        for y in (-0.14, 0.14):
            m.box(-0.24, 0.045, y - 0.009, y + 0.009, 0.15, 0.185, dark)
        m.box(0.115, 0.135, -0.21, 0.21, 0.095, 0.155, body)
        m.box(0.30, 0.32, -0.21, 0.21, 0.095, 0.155, body)
        for y in (-0.205, 0.205):
            m.box(0.135, 0.30, y - 0.007, y + 0.007, 0.095, 0.155, body)
        wheel(m, 0.22, 0.23, 0.072, 0.027, rubber, metal)
        if index < 32:
            # Full means a gas cartridge in the open side bay, not cookware.
            cartridge = Mesh()
            cartridge.frustum(0, 0, 0, 0.046, 0.046, 0.31, metal, 12)
            cartridge.faces = [
                (
                    [(a + 0.218, c - 0.155, b + 0.133) for a, b, c in ps][::-1],
                    mat,
                    uv[::-1],
                )
                for ps, mat, uv in cartridge.faces
            ]
            m.add(cartridge)
    elif kind == "flight case":
        body = [black, blue, green, material(solid, "case_red", (91, 53, 47))][
            index // 4 % 4
        ]
        height = 0.82 if index < 16 else 1.17 if index < 32 else 1.55
        bottom = 0.11
        top = height
        lid = top - 0.17
        chamfer(m, -0.40, 0.40, -0.32, 0.32, bottom, top, 0.025, body)
        for x in (-0.397, 0.397):
            for y in (-0.317, 0.317):
                m.box(x - 0.014, x + 0.014, y - 0.014, y + 0.014, bottom, top, metal)
        for z in (bottom, lid, top) if index < 32 else (bottom, top):
            m.box(-0.41, 0.41, -0.334, -0.312, z - 0.012, z + 0.012, metal)
            m.box(-0.41, 0.41, 0.312, 0.334, z - 0.012, z + 0.012, metal)
            m.box(-0.413, -0.39, -0.32, 0.32, z - 0.012, z + 0.012, metal)
            m.box(0.39, 0.413, -0.32, 0.32, z - 0.012, z + 0.012, metal)
        if index < 32:
            for x in (-0.24, 0.24):
                m.box(x - 0.035, x + 0.035, 0.335, 0.349, lid - 0.07, lid + 0.05, metal)
                m.box(x - 0.018, x + 0.018, 0.35, 0.368, lid - 0.045, lid + 0.025, dark)
                m.box(
                    x - 0.035, x + 0.035, -0.35, -0.334, lid - 0.055, lid + 0.04, metal
                )
            for y in (-0.337, 0.337):
                m.box(
                    -0.105,
                    0.105,
                    y - 0.004,
                    y + 0.004,
                    bottom + 0.29,
                    bottom + 0.43,
                    dark,
                )
            handle(m, -0.085, 0.085, 0.343, bottom + 0.355, metal)
            handle(m, -0.085, 0.085, -0.39, bottom + 0.355, metal)
        else:
            # Tall cases have a vertical door and side hinges, not a chest lid.
            m.box(-0.35, 0.35, 0.322, 0.334, bottom + 0.05, top - 0.05, dark)
            m.box(-0.335, 0.335, 0.335, 0.342, bottom + 0.065, top - 0.065, body)
            for z in (bottom + 0.32, top - 0.32):
                m.box(-0.39, -0.30, 0.344, 0.362, z - 0.05, z + 0.05, metal)
                m.box(-0.36, -0.345, 0.363, 0.375, z - 0.032, z + 0.032, dark)
            m.box(-0.10, 0.10, 0.344, 0.352, top - 0.33, top - 0.20, dark)
            handle(m, -0.075, 0.075, 0.352, top - 0.265, metal)
        for sign in (-1, 1):
            side = Mesh()
            side.box(-0.095, 0.095, 0.414, 0.418, bottom + 0.27, bottom + 0.41, metal)
            for z in (bottom + 0.30, bottom + 0.33, bottom + 0.36):
                side.box(-0.065, 0.065, 0.419, 0.422, z, z + 0.008, dark)
            m.add(side.transformed(sign * 90))
        if index < 32:
            m.box(0.22, 0.33, 0.335, 0.34, bottom + 0.06, bottom + 0.10, white)
            m.box(0.23, 0.32, 0.341, 0.344, bottom + 0.07, bottom + 0.083, body)
        for x in (-0.397, 0.397):
            for y in (-0.317, 0.317):
                for z in (bottom + 0.03, top - 0.03):
                    m.box(
                        x - 0.025,
                        x + 0.025,
                        y - 0.025,
                        y + 0.025,
                        z - 0.03,
                        z + 0.03,
                        metal,
                    )
        for x in (-0.31, 0.31):
            for y in (-0.245, 0.245):
                m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.07, 0.13, metal)
                wheel(m, x, y, 0.055, 0.055, rubber, metal)
    elif kind == "cafe chair":
        cloth = material(solid, "burgundy_cloth", (126, 45, 42))
        seam = material(solid, "burgundy_piping", (156, 63, 53))
        for x in (-0.245, 0.245):
            for y in (-0.23, 0.23):
                m.segment((x * 1.10, y * 1.12, 0.02), (x, y, 0.58), 0.023, dark, 6)
            m.segment((x, -0.23, 0.53), (x, -0.28, 1.24), 0.025, dark, 6)
        m.box(-0.26, 0.26, -0.25, 0.25, 0.49, 0.535, dark)
        chamfer(m, -0.28, 0.28, -0.27, 0.28, 0.535, 0.615, 0.035, cloth)
        for x in (-0.26, 0.26):
            m.segment((x, -0.24, 0.615), (x, 0.25, 0.615), 0.006, seam, 5)
        # The rounded arch is actual upholstery and frame geometry on both sides.
        ring = [
            (-0.25, 0.69),
            (0.25, 0.69),
            (0.25, 1.15),
            (0.21, 1.23),
            (0.12, 1.27),
            (-0.12, 1.27),
            (-0.21, 1.23),
            (-0.25, 1.15),
        ]
        for y, points in ((-0.30, ring), (-0.245, ring[::-1])):
            m.face([(x, y, z) for x, z in points], cloth)
        for i, (x, z) in enumerate(ring):
            a, b = ring[(i + 1) % len(ring)]
            m.face([(x, -0.245, z), (a, -0.245, b), (a, -0.3, b), (x, -0.3, z)], cloth)
            m.segment((x, -0.242, z), (a, -0.242, b), 0.007, seam, 5)
        m.segment((-0.235, -0.29, 0.27), (0.235, -0.29, 0.27), 0.016, dark, 6)
    elif kind == "wood bench":
        (_, _), cells = canonical_grid(props)
        length = max(x for x, y in cells) - min(x for x, y in cells) + 1
        depth = max(y for x, y in cells) - min(y for x, y in cells) + 1
        # Source bench runs along the long axis after undoing its facing.
        width = max(length, depth)
        x0 = -0.38
        x1 = width - 0.62
        for x in (x0 + 0.13, x1 - 0.13):
            for y in (-0.27, 0.27):
                m.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.015, 0.53, wood)
            m.segment((x, -0.29, 0.5), (x, -0.41, 1.10), 0.025, wood, 6)
            m.segment((x, 0.25, 0.53), (x, 0.25, 0.76), 0.025, wood, 6)
            m.box(x - 0.05, x + 0.05, -0.40, 0.30, 0.75, 0.80, woodlight)
        for i in range(5):
            y = -0.27 + i * 0.12
            m.box(x0, x1, y, y + 0.10, 0.48, 0.53, woodlight)
        for z in (0.67, 0.86, 1.055):
            m.box(x0, x1, -0.42, -0.38, z, z + 0.055, woodlight)
        for i in range(max(6, width * 5)):
            x = x0 + 0.08 + (x1 - x0 - 0.16) * i / max(1, width * 5 - 1)
            m.segment((x, -0.32, 0.57), (x - 0.045, -0.40, 1.065), 0.014, wood, 5)
        if depth > length:
            m = m.transformed(90, dx=0, dy=width - 1)
    elif kind == "step stool":
        paint = material(solid, "ladder_yellow", (184, 139, 33))
        for x in (-0.29, 0.29):
            m.segment((x, 0.38, 0.025), (x, 0.08, 1.12), 0.022, paint, 8)
            m.segment((x, -0.36, 0.025), (x, -0.04, 0.91), 0.022, paint, 8)
            m.segment((x, -0.25, 0.36), (x, 0.27, 0.36), 0.014, paint, 6)
            path = [
                (x, 0.08, 1.12),
                (x, 0.065, 1.20),
                (x, 0.015, 1.235),
                (x, -0.035, 1.20),
                (x, -0.04, 0.91),
            ]
            for a, b in zip(path, path[1:]):
                m.segment(a, b, 0.022, paint, 8)
            for y in (-0.36, 0.38):
                m.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, 0.055, rubber)
        for z, y, depth in (
            (0.28, 0.26, 0.14),
            (0.56, 0.18, 0.16),
            (0.85, -0.015, 0.27),
        ):
            m.box(-0.31, 0.31, y - depth / 2, y + depth / 2, z, z + 0.035, paint)
            for i in range(5):
                x = -0.25 + i * 0.125
                m.box(
                    x - 0.005,
                    x + 0.005,
                    y - depth * 0.4,
                    y + depth * 0.4,
                    z + 0.035,
                    z + 0.038,
                    dark,
                )
        m.segment((-0.28, -0.30, 0.19), (0.28, -0.12, 0.72), 0.011, metal, 6)
        m.segment((0.28, -0.30, 0.19), (-0.28, -0.12, 0.72), 0.011, metal, 6)
    elif kind == "stepladder":
        paint = material(solid, "ladder_yellow", (184, 139, 33))
        h = 1.92
        for x in (-0.29, 0.29):
            m.segment((x, 0.40, 0.025), (x, -0.04, h), 0.024, paint, 6)
            m.segment((x, -0.38, 0.025), (x, -0.04, h), 0.021, dark, 6)
            for y in (-0.38, 0.40):
                m.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, 0.055, rubber)
            m.segment((x, -0.22, h * 0.5), (x, 0.18, h * 0.5), 0.013, metal, 6)
        steps = 5
        for i in range(steps):
            z = 0.27 + i * (h - 0.54) / max(1, steps - 1)
            y = 0.4 - (0.44 * z / h)
            m.box(-0.31, 0.31, y - 0.07, y + 0.065, z, z + 0.035, paint)
            for x in (-0.24, 0, 0.24):
                m.box(
                    x - 0.008,
                    x + 0.008,
                    y - 0.055,
                    y + 0.05,
                    z + 0.035,
                    z + 0.039,
                    dark,
                )
        m.box(-0.33, 0.33, -0.14, 0.05, h - 0.05, h, paint)
    elif kind == "engine crane":
        for x in (-0.33, 0.33):
            m.box(x - 0.04, x + 0.04, -0.38, 1.20, 0.10, 0.18, red)
            for y in (-0.26, 1.10):
                wheel(m, x, y, 0.07, 0.065, rubber, metal)
        m.box(-0.37, 0.37, -0.4, -0.3, 0.14, 0.21, red)
        m.box(-0.055, 0.055, -0.355, -0.245, 0.19, 1.62, red)
        m.segment((0, -0.30, 1.61), (0, 0.95, 1.40), 0.045, red, 6)
        m.segment((0, -0.24, 0.37), (0, 0.44, 1.47), 0.033, metal, 8)
        m.segment((0, -0.24, 0.37), (0, 0.18, 1.06), 0.045, red, 8)
        m.segment((0.09, -0.31, 0.35), (0.09, -0.44, 0.90), 0.012, rubber, 6)
        for x in (-0.30, 0.30):
            m.segment((x, -0.35, 0.22), (0, -0.3, 0.9), 0.019, red, 6)
        m.segment((0, 0.95, 1.40), (0, 0.95, 1.19), 0.007, dark, 6)
        m.torus(0, 0.95, 1.15, 0.035, 0.009, metal, 10, 4)
        # Source variant includes an engine suspended between the forks.
        m.box(-0.21, 0.21, 0.65, 1.02, 0.49, 0.78, metal)
        wheel(m, 0, 1.04, 0.63, 0.105, dark, metal)
        for x in (-0.18, 0.18):
            m.box(x - 0.075, x + 0.075, 0.65, 1.02, 0.77, 0.85, red)
            for y in (0.70, 0.80, 0.90):
                m.segment((x, y, 0.68), (x * 1.28, y, 0.83), 0.022, metal, 6)
        m.segment((-0.15, 0.74, 0.84), (0, 0.95, 1.13), 0.005, dark, 5)
        m.segment((0.15, 0.94, 0.84), (0, 0.95, 1.13), 0.005, dark, 5)
    elif kind == "pallet jack":
        for x in (-0.23, 0.23):
            m.box(x - 0.075, x + 0.075, -0.1, 1.24, 0.07, 0.15, red)
            wheel(m, x, 1.12, 0.065, 0.055, rubber, metal)
        extrude_yz(
            m,
            -0.25,
            0.25,
            [(-0.34, 0.13), (0.05, 0.13), (0.05, 0.23), (-0.14, 0.45), (-0.29, 0.45)],
            red,
        )
        m.frustum(0, -0.22, 0.26, 0.055, 0.055, 0.20, dark, 10)
        for x in (-0.23, 0.23):
            m.box(x - 0.045, x + 0.045, 0.86, 1.08, 0.151, 0.157, dark)
        for x in (-0.11, 0.11):
            wheel(m, x, -0.27, 0.075, 0.075, rubber, metal)
        m.segment((0, -0.22, 0.3), (0, -0.48, 1.12), 0.018, dark, 8)
        for x in (-0.14, 0.14):
            m.segment((0, -0.48, 1.02), (x, -0.49, 1.25), 0.016, dark, 6)
        m.segment((-0.14, -0.49, 1.25), (0.14, -0.49, 1.25), 0.018, dark, 6)
    elif kind == "car jack":
        m.box(-0.14, 0.14, -0.40, 0.35, 0.09, 0.15, red)
        for x in (-0.14, 0.14):
            for y in (-0.31, 0.25):
                wheel(m, x, y, 0.065, 0.065, rubber, metal)
        m.segment((0, -0.25, 0.16), (0, 0.15, 0.30), 0.047, red, 6)
        m.frustum(0, 0.15, 0.30, 0.085, 0.085, 0.035, dark, 12)
        m.segment((0, -0.32, 0.15), (0, -0.60, 1.02), 0.012, metal, 6)
        m.segment((0, -0.56, 0.88), (0, -0.60, 1.02), 0.018, rubber, 6)
    elif kind == "parcel cart":
        m.box(-0.38, 0.38, -0.38, 1.3, 0.16, 0.21, blue)
        for x in (-0.31, 0.31):
            for y in (-0.28, 1.18):
                wheel(m, x, y, 0.09, 0.075, rubber, metal)
            m.segment((x, -0.32, 0.21), (x, -0.32, 1.10), 0.017, blue, 8)
        m.segment((-0.31, -0.32, 1.10), (0.31, -0.32, 1.10), 0.021, dark, 8)
        for i in range(7):
            x = -0.27 + i * 0.09
            m.segment((x, -0.32, 0.23), (x, -0.32, 1.05), 0.0035, blue, 4)
        for i in range(9):
            z = 0.26 + i * 0.09
            m.segment((-0.29, -0.32, z), (0.29, -0.32, z), 0.0035, blue, 4)
        for y, z, h in ((-0.22, 0.21, 0.46), (0.46, 0.21, 0.46), (-0.20, 0.67, 0.37)):
            m.box(-0.31, 0.31, y, y + 0.55, z, z + h, tan)
            m.box(-0.018, 0.018, y, y + 0.55, z + h + 0.001, z + h + 0.004, woodlight)
            for x in (-0.29, 0.29):
                m.box(
                    x - 0.015,
                    x + 0.015,
                    y + 0.01,
                    y + 0.54,
                    z + h + 0.001,
                    z + h + 0.004,
                    woodlight,
                )
            m.box(-0.1, 0.07, y + 0.551, y + 0.553, z + 0.18, z + 0.28, white)
    elif kind == "scissor lift":
        orange = material(solid, "lift_orange", (160, 75, 32))
        frame = material(solid, "lift_frame", (87, 96, 98))
        m.box(-0.4, 0.4, -0.36, 1.24, 0.14, 0.40, orange)
        for x in (-0.405, 0.405):
            m.box(x - 0.006, x + 0.006, -0.16, 1.04, 0.20, 0.35, dark)
            m.box(x - 0.009, x + 0.009, -0.12, 1.00, 0.225, 0.335, orange)
            for y in (-0.03, 0.22, 0.47, 0.72):
                m.box(x - 0.011, x + 0.011, y, y + 0.12, 0.27, 0.282, metal)
        for x in (-0.41, 0.41):
            for y in (-0.23, 1.1):
                wheel(m, x, y, 0.14, 0.13, rubber, metal)
            for level in range(3):
                lo = 0.43 + level * 0.21
                hi = lo + 0.21
                m.segment((x, -0.25, lo), (x, 1.15, hi), 0.019, frame, 6)
                m.segment((x, 1.15, lo), (x, -0.25, hi), 0.019, frame, 6)
            for y in (-0.35, 1.23):
                m.segment((x, y, 1.12), (x, y, 1.94), 0.014, frame, 6)
            for z in (1.48, 1.92):
                m.segment((x, -0.35, z), (x, 1.23, z), 0.014, frame, 6)
        m.box(-0.44, 0.44, -0.4, 1.28, 1.06, 1.12, dark)
        for y in (-0.35, 1.23):
            for z in (1.48, 1.92):
                m.segment((-0.41, y, z), (0.41, y, z), 0.014, frame, 6)
        m.box(0.30, 0.40, 1.14, 1.25, 1.52, 1.66, dark)
        m.box(0.30, 0.40, 1.14, 1.25, 1.66, 1.69, orange)
        for x in (-0.2, 0, 0.2):
            m.box(x - 0.035, x + 0.035, 0.99, 1.12, 0.42, 0.455, metal)
        m = m.transformed(-90)
    if kind == "portable television" and {"IsTableTop", "IsSurfaceOffset"} <= props.keys():
        # Zomboid subtracts the TV's own Surface from the floor or supporting table.
        m = m.transformed(dz=int(props["Surface"]) * math.sqrt(6) / 96)
    return orient(m, props), "Begonia detailed " + kind
