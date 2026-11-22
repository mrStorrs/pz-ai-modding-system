"""Physical mouldings, planks and chipped concrete for inspected Rocco props."""

import math
import random
from PIL import Image, ImageDraw, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material, chamfer, orient
from authored_models import project_front


def fit_crate_stack(mesh, props, radii, bottom, top, width):
    # FixStackableObjects raises the next crate by Surface; Viewpoint renders that offset in world units.
    height = int(props["Surface"]) * math.sqrt(6) / 96
    for index, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[index] = (
            [
                (
                    x * width / (2 * radii[0]),
                    y * width / (2 * radii[1]),
                    (z - bottom) * height / (top - bottom),
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
    return orient(mesh, props)


def make(owner, name, props, values, image, solid):
    if owner != "Roccos_Tiles":
        return None
    index = int(name.rsplit("_", 1)[1])
    m = Mesh()
    metal = material(solid, "crate_steel", (134, 137, 127))
    dark = material(solid, "crate_recess", (44, 47, 38))
    if name.startswith("Roccos_Tiles_Case_02_"):
        if index < 4:
            white = index < 2
            body = material(
                solid,
                "shoe_ivory" if white else "shoe_cardboard",
                (167, 166, 148) if white else (157, 118, 66),
            )
            lid = material(
                solid,
                "shoe_lid_ivory" if white else "shoe_lid_cardboard",
                (183, 181, 162) if white else (172, 131, 79),
            )
            band = material(
                solid,
                "shoe_blue_band" if white else "shoe_brown_band",
                (68, 80, 104) if white else (84, 58, 29),
            )
            paper = material(solid, "shoe_label", (170, 170, 155))
            chamfer(m, -0.31, 0.31, -0.23, 0.23, 0.015, 0.30, 0.012, body)
            chamfer(m, -0.325, 0.325, -0.245, 0.245, 0.285, 0.325, 0.012, lid)
            for y in (-0.232, 0.232):
                m.box(-0.31, 0.31, y - 0.002, y + 0.002, 0.025, 0.064, band)
            for x in (-0.312, 0.312):
                m.box(x - 0.002, x + 0.002, -0.23, 0.23, 0.025, 0.064, band)
            m.box(-0.055, 0.055, 0.234, 0.237, 0.25, 0.28, dark)
            m.box(-0.25, -0.15, 0.234, 0.237, 0.07, 0.16, paper)
            return orient(m, props), "Rocco reference shoe box"
        if index < 16:
            wood = material(solid, "crate_wood", (112, 74, 32))
            edge = material(solid, "crate_wood_frame", (145, 101, 49))
            light = material(solid, "crate_plank", (128, 87, 40))
            m.box(-0.35, 0.35, -0.30, 0.30, 0.025, 0.06, wood)
            for z in (0.07, 0.22, 0.37):
                for y in (-0.31, 0.31):
                    m.box(-0.34, 0.34, y - 0.02, y + 0.02, z, z + 0.135, light)
                for x in (-0.35, 0.35):
                    m.box(x - 0.02, x + 0.02, -0.29, 0.29, z, z + 0.135, wood)
            for x in (-0.34, 0.34):
                for y in (-0.30, 0.30):
                    m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.03, 0.55, edge)
            for y in (-0.31, 0.31):
                for z in (0.035, 0.51):
                    m.box(-0.365, 0.365, y - 0.025, y + 0.025, z, z + 0.045, edge)
            for x in (-0.35, 0.35):
                for z in (0.035, 0.51):
                    m.box(x - 0.025, x + 0.025, -0.29, 0.29, z, z + 0.045, edge)
            for i in range(4):
                x = -0.30 + i * 0.15
                m.box(x, x + 0.143, -0.27, 0.27, 0.515, 0.545, light)
            for x in (-0.34, 0.34):
                for y in (-0.30, 0.30):
                    for z in (0.07, 0.52):
                        m.box(
                            x - 0.033,
                            x + 0.033,
                            y - 0.033,
                            y + 0.033,
                            z - 0.025,
                            z + 0.025,
                            metal,
                        )
            m.box(-0.035, 0.035, 0.338, 0.355, 0.36, 0.52, metal)
            m.box(-0.015, 0.015, 0.356, 0.37, 0.38, 0.43, dark)
            for x in (-0.20, 0.20):
                m.box(x - 0.04, x + 0.04, -0.345, -0.331, 0.475, 0.55, metal)
            return fit_crate_stack(
                m, props, (0.375, 0.335), 0.025, 0.555, 0.89
            ), "Rocco reference planked wooden crate"
        body = material(
            solid,
            "military_crate_green" if index < 24 else "military_crate_olive",
            (76, 97, 63) if index < 24 else (111, 110, 81),
        )
        trim = material(
            solid,
            "military_crate_edge_green" if index < 24 else "military_crate_edge_olive",
            (92, 111, 76) if index < 24 else (130, 128, 98),
        )
        chamfer(m, -0.36, 0.36, -0.30, 0.30, 0.02, 0.54, 0.04, body)
        chamfer(m, -0.38, 0.38, -0.32, 0.32, 0.52, 0.64, 0.045, trim)
        for x in (-0.33, 0.33):
            for y in (-0.27, 0.27):
                m.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.03, 0.61, trim)
                m.box(x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.48, 0.57, body)
                m.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.55, 0.65, trim)
                m.box(x - 0.025, x + 0.025, y - 0.046, y + 0.046, 0.515, 0.528, dark)
        for y in (-0.312, 0.312):
            m.box(-0.30, 0.30, y - 0.005, y + 0.005, 0.505, 0.518, dark)
        for x in (-0.365, 0.365):
            m.box(x - 0.005, x + 0.005, -0.25, 0.25, 0.505, 0.518, dark)
        for x in (-0.24, 0, 0.24):
            for y in (-0.305, 0.305):
                m.box(x - 0.018, x + 0.018, y - 0.01, y + 0.01, 0.06, 0.48, trim)
        for y in (-0.18, 0.0, 0.18):
            m.box(-0.29, 0.29, y - 0.014, y + 0.014, 0.64, 0.66, body)
        for y in (-0.325, 0.325):
            m.box(-0.13, 0.13, y - 0.003, y + 0.003, 0.525, 0.595, dark)
            m.box(-0.11, 0.11, y - 0.007, y + 0.007, 0.525, 0.54, body)
        return fit_crate_stack(
            m, props, (0.38, 0.32), 0.02, 0.66, 0.86
        ), "Rocco reference ribbed military crate"
    if name.startswith("Roccos_Tiles_Construction_01_") and index in (8, 9):
        stone = material(solid, "broken_concrete", (151, 151, 136))
        shade = material(solid, "broken_concrete_shadow", (123, 124, 110))
        pale = material(solid, "broken_concrete_pale", (170, 169, 153))
        rust = material(solid, "concrete_rebar", (100, 81, 54))
        rng = random.Random(392)
        patches = []
        for py in range(0, image.height - 12, 3):
            for px in range(0, image.width - 12, 3):
                patch = image.crop((px, py, px + 12, py + 12))
                colors = list(patch.getdata())
                if all(
                    a > 230 and max(r, g, b) - min(r, g, b) < 45 and min(r, g, b) > 65
                    for r, g, b, a in colors
                ):
                    brightness = [sum(c[:3]) / 3 for c in colors]
                    mean = sum(brightness) / len(brightness)
                    if 95 < mean < 175:
                        patches.append(
                            (sum((c - mean) ** 2 for c in brightness), patch)
                        )
        reference = (
            min(patches, key=lambda p: abs(p[0] / 144 - 55))[1].resize(
                (64, 64), Image.Resampling.BICUBIC
            )
            if patches
            else None
        )
        for key, rgb in (
            (stone, (151, 151, 136)),
            (shade, (123, 124, 110)),
            (pale, (170, 169, 153)),
        ):
            texture = Image.new("RGBA", (96, 96))
            for y in range(96):
                for x in range(96):
                    delta = rng.randrange(-19, 20)
                    texture.putpixel(
                        (x, y), tuple(max(0, min(255, c + delta)) for c in rgb) + (255,)
                    )
            draw = ImageDraw.Draw(texture)
            for j in range(35):
                x, y = rng.randrange(96), rng.randrange(96)
                draw.ellipse(
                    (x, y, x + rng.randrange(1, 5), y + rng.randrange(1, 4)),
                    fill=(113, 114, 103, 255),
                )
            solid[key] = texture
            if reference is not None:
                solid[key] = ImageEnhance.Brightness(reference).enhance(
                    1.12 if key == pale else 0.88 if key == shade else 1.0
                )
        ring = [
            (-0.27, -0.34),
            (0.27, -0.34),
            (0.34, -0.27),
            (0.34, 0.25),
            (0.25, 0.34),
            (-0.27, 0.34),
            (-0.34, 0.27),
            (-0.34, -0.27),
        ]
        heights = [0.64, 0.65, 0.63, 0.60, 0.34, 0.65, 0.62, 0.64]
        middle = [
            (x * 0.97, y * 0.97, 0.32 + rng.uniform(-0.025, 0.025)) for x, y in ring
        ]
        inner = [
            (x * 0.60, y * 0.60, 0.63 + rng.uniform(-0.015, 0.015)) for x, y in ring
        ]
        m.face([(x, y, 0.02) for x, y in reversed(ring)], shade)
        for i, (x, y) in enumerate(ring):
            j = (i + 1) % len(ring)
            a, b = ring[j]
            for points in (
                [(x, y, 0.02), (a, b, 0.02), middle[j], middle[i]],
                [middle[i], middle[j], (a, b, heights[j]), (x, y, heights[i])],
                [(x, y, heights[i]), (a, b, heights[j]), inner[j], inner[i]],
            ):
                m.face(points[:3], stone if i % 3 else shade)
                m.face([points[0], points[2], points[3]], stone if i % 3 else shade)
            m.face([inner[i], inner[j], (0, 0, 0.64)], pale)
        for i in range(7):
            x, y = rng.uniform(-0.43, 0.43), rng.uniform(-0.40, 0.40)
            if abs(x) < 0.25 and abs(y) < 0.25:
                continue
            m.ellipsoid(x, y, 0.025, 0.06, 0.045, 0.025, stone, 6, 2)
        for x, y, z in (
            (-0.13, -0.04, 0.66),
            (0.09, 0.12, 0.65),
            (0.19, -0.12, 0.66),
            (-0.19, 0.15, 0.64),
        ):
            m.ellipsoid(x, y, z, 0.07, 0.05, 0.035, pale, 7, 2)
        for j, (points, mat, uv) in enumerate(m.faces):
            a = [points[1][k] - points[0][k] for k in range(3)]
            b = [points[2][k] - points[0][k] for k in range(3)]
            normal = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            axis = max(range(3), key=lambda k: abs(normal[k]))
            axes = (1, 2) if axis == 0 else (0, 2) if axis == 1 else (0, 1)
            m.faces[j] = (
                points,
                mat,
                [
                    ((p[axes[0]] + 0.45) / 0.9, (p[axes[1]] + 0.45) / 1.2)
                    for p in points
                ],
            )
        m = project_front(m, name, values, image, solid)
        if index == 9:
            for x, z in ((-0.25, 0.26), (-0.10, 0.40), (0.15, 0.48)):
                m.segment((x, 0.29, z), (x - 0.08, 0.47, z + 0.05), 0.010, rust, 6)
                m.segment(
                    (x - 0.08, 0.47, z + 0.05),
                    (x - 0.02, 0.53, z + 0.03),
                    0.010,
                    rust,
                    6,
                )
            for y in (-0.08, 0.13):
                m.segment((0.3, y, 0.40), (0.49, y + 0.06, 0.46), 0.011, rust, 6)
        return orient(m, props), "Rocco reference chipped concrete" + (
            " and rebar" if index == 9 else ""
        )
    return None
