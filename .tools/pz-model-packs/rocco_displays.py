"""Solid retail fixtures, open tray carts, pipe barriers and a wound cable reel."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient, wheel
from rocco_bathroom import connect, superellipse
from rocco_counter_geometry import (
    COUNTER_BACK,
    COUNTER_FRONT,
    COUNTER_TOP,
    TOP_THICKNESS,
    corner_slab,
    fit_straight_counter,
)
import random
from authored_models import project_front
from source_foliage import make as foliage


def timber(images, key, rgb):
    texture = Image.new("RGBA", (64, 64))
    rng = random.Random(301)
    for y in range(64):
        for x in range(64):
            n = 3 * math.sin(y * 1.8 + math.sin(x * 0.08)) + rng.uniform(-2, 2)
            texture.putpixel(
                (x, y), tuple(max(0, min(255, round(c + n))) for c in rgb) + (255,)
            )
    images[key] = texture


def tray(mesh, x, y, z, metal):
    outer0 = superellipse(0.275, 0.165, z, cx=x, cy=y, power=0.23)
    outer1 = superellipse(0.30, 0.19, z + 0.115, cx=x, cy=y, power=0.23)
    inner = superellipse(0.278, 0.168, z + 0.115, cx=x, cy=y, power=0.23)
    floor = superellipse(0.268, 0.158, z + 0.025, cx=x, cy=y, power=0.23)
    connect(mesh, outer0, outer1, metal)
    connect(mesh, outer1, inner, metal)
    connect(mesh, floor, inner, metal, False)
    mesh.face(outer0[::-1], metal)
    mesh.face(floor, metal)


def board(mesh, x0, x1, y0, y1, z, thickness, color):
    mesh.box(x0, x1, y0, y1, z, z + thickness, color)
    for i in range(len(mesh.faces) - 6, len(mesh.faces)):
        ps, mat, uv = mesh.faces[i]
        mesh.faces[i] = (
            ps,
            mat,
            [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y, h in ps],
        )


def make(owner, name, props, values, image, images):
    if owner != "Roccos_Tiles":
        return None
    prefixes = (
        "Roccos_Tiles_Shelf_01_",
        "Roccos_Tiles_Store_01_",
        "Roccos_Tiles_StoreCounters_01_",
        "Roccos_Tiles_Fencing_02_",
    )
    if not name.startswith(prefixes) and name != "Roccos_Tiles_Construction_01_10":
        return None
    group = props.get("GroupName", "")
    custom = props.get("CustomName", "")
    i = int(name.rsplit("_", 1)[1])
    m = Mesh()
    metal = material(images, "display_steel", (154, 157, 148))
    shelf = material(images, "rack_shelf", (80, 82, 80))
    dark = material(images, "display_shadow", (48, 51, 47))
    wood = material(images, "retail_wood", (132, 94, 49))
    timber(images, wood, (132, 102, 62))
    if name.startswith("Roccos_Tiles_Shelf_01_"):
        large = group.startswith("Large")
        x0, x1 = (-0.44, 1.44) if large else (-0.44, 0.44)
        height = 1.98
        trim = material(
            images,
            "rack_rail_" + group.split()[-1],
            {
                "Blue": (66, 136, 187),
                "Green": (141, 172, 22),
                "Red": (176, 51, 56),
                "White": (179, 180, 168),
                "Yellow": (177, 128, 36),
            }[group.split()[-1]],
        )
        post = name.rsplit("_", 1)[0] + "_post"
        tex = Image.new("RGBA", (16, 128), (59, 63, 107, 255))
        draw = ImageDraw.Draw(tex)
        for y in range(6, 128, 10):
            draw.ellipse((6, y, 9, y + 3), fill=(18, 21, 34, 255))
        images[post] = tex
        for x in (x0, x1):
            for y in (-0.32, 0.32):
                part = Mesh()
                part.box(x - 0.028, x + 0.028, y - 0.028, y + 0.028, 0, height, post)
                part.faces = [
                    (
                        ps,
                        mat,
                        [
                            (
                                (
                                    (a - x + 0.028) / 0.056
                                    if max(p[0] for p in ps) > min(p[0] for p in ps)
                                    else (b - y + 0.028) / 0.056
                                ),
                                1 - z / height,
                            )
                            for a, b, z in ps
                        ],
                    )
                    for ps, mat, uv in part.faces
                ]
                m.add(part)
        for z in (0.04, 0.65, 1.26, 1.87) if large else (0.04, 0.95, 1.87):
            m.box(x0 + 0.015, x1 - 0.015, -0.305, 0.305, z, z + 0.028, shelf)
            for y in (-0.32, 0.32):
                m.box(x0, x1, y - 0.015, y + 0.015, z - 0.022, z + 0.015, trim)
            for x in (x0, x1):
                m.box(x - 0.015, x + 0.015, -0.32, 0.32, z - 0.022, z + 0.015, trim)
        return orient(m, props), "Rocco reference " + group + " open storage rack"
    if name.startswith("Roccos_Tiles_StoreCounters_01_"):
        finish = group.split()[1]
        wood = material(images, "retail_counter_wood_" + finish, (132, 102, 62))
        timber(
            images,
            wood,
            {
                "Raw": (148, 111, 63),
                "Blue": (142, 110, 74),
                "Green": (160, 117, 54),
                "White": (160, 117, 54),
            }[finish],
        )
        paint = material(
            images,
            "retail_panel_" + group.split()[1],
            {
                "Raw": (130, 93, 50),
                "White": (186, 184, 161),
                "Green": (104, 116, 76),
                "Blue": (101, 124, 132),
            }[group.split()[1]],
        )
        corner = "Corner" in group
        if corner:
            back, front, end = COUNTER_BACK + 0.018, COUNTER_FRONT - 0.02, 0.475
            for z in (0.048, 0.412):
                corner_slab(m, end, back, front, z, z + 0.035, wood)
            for x0, x1, y0, y1 in (
                (back, end, back, back + 0.023),
                (back, back + 0.023, back + 0.023, end),
                (end - 0.019, end, back + 0.023, front),
                (back + 0.023, front, end - 0.019, end),
            ):
                m.box(x0, x1, y0, y1, 0.045, COUNTER_TOP - TOP_THICKNESS, paint)
            for x, y in (
                (back + 0.014, back + 0.014),
                (end - 0.013, back + 0.014),
                (end - 0.013, front - 0.012),
                (front - 0.012, front - 0.012),
                (front - 0.012, end - 0.013),
                (back + 0.014, end - 0.013),
            ):
                m.box(
                    x - 0.016,
                    x + 0.016,
                    y - 0.016,
                    y + 0.016,
                    0.024,
                    COUNTER_TOP - TOP_THICKNESS,
                    wood,
                )
            corner_slab(
                m,
                0.5,
                COUNTER_BACK,
                COUNTER_FRONT,
                COUNTER_TOP - TOP_THICKNESS,
                COUNTER_TOP,
                wood,
            )
        else:
            for z in (0.055, 0.43, 0.82):
                board(m, -0.47, 0.47, -0.33, 0.33, z, 0.035, wood)
            m.box(-0.47, 0.47, -0.34, -0.315, 0.065, 0.82, paint)
            for x in (-0.46, 0.46):
                for j in range(4):
                    m.box(
                        x - 0.012,
                        x + 0.012,
                        -0.31 + j * 0.156,
                        -0.31 + j * 0.156 + 0.153,
                        0.065,
                        0.82,
                        paint,
                    )
                for y in (-0.32, 0.32):
                    m.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.035, 0.85, wood)
            board(m, -0.5, 0.5, -0.36, 0.36, 0.84, 0.055, wood)
            fit_straight_counter(m, 0.36, 0.895)
        return orient(m, props), "Rocco reference " + group + " open shop counter"
    if name.startswith("Roccos_Tiles_Store_01_"):
        if custom == "Little Metal Shelves":
            for z in (0.10, 1.0) if group.startswith("2") else (0.10, 0.55, 1.0):
                tray(m, 0, 0, z, metal)
            for x in (-0.27, 0.27):
                for y in (-0.145, 0.145):
                    m.segment((x, y, 0.05), (x, y, 1.08), 0.012, metal, 8)
            loop = superellipse(0.29, 0.21, 0.04, power=0.40)
            for a, b in zip(loop, loop[1:] + loop[:1]):
                m.segment(a, b, 0.012, metal, 6)
            for x in (-0.27, 0.27):
                wheel(m, x, -0.15, 0.035, 0.035, dark, metal)
            return orient(m, props), "Rocco reference " + group + " open tray cart"
        if custom == "Wooden Shelves":
            for x in (-0.31, 0.31):
                m.box(x - 0.025, x + 0.025, -0.25, -0.20, 0.025, 1.19, wood)
                m.box(x - 0.06, x + 0.06, -0.37, 0.37, 0, 0.04, wood)
            for z in (0.13, 0.50, 0.87):
                lower = [
                    (-0.34, -0.27, z + 0.108),
                    (0.34, -0.27, z + 0.108),
                    (0.34, 0.27, z - 0.108),
                    (-0.34, 0.27, z - 0.108),
                ]
                upper = [(x, y, h + 0.15) for x, y, h in lower]
                inside = [(x * 0.92, y * 0.90, h + 0.15) for x, y, h in lower]
                floor = [(x * 0.92, y * 0.90, h + 0.025) for x, y, h in lower]
                connect(m, lower, upper, wood)
                connect(m, upper, inside, wood)
                connect(m, floor, inside, wood, False)
                m.face(lower[::-1], wood)
                m.face(floor, wood)
            return orient(m, props), "Rocco reference three tilted produce bins"
        trim = material(
            images,
            "retail_shelf_trim_" + group,
            (115, 143, 64) if "Green" in group else (182, 82, 46),
        )
        body = material(images, "retail_gondola", (146, 145, 127))
        peg = "retail_pegboard_pattern"
        tex = Image.new("RGBA", (64, 128), (181, 181, 164, 255))
        draw = ImageDraw.Draw(tex)
        for y in range(4, 128, 8):
            for x in range(4, 64, 8):
                draw.rectangle((x, y, x + 1, y + 1), fill=(116, 120, 106, 255))
        images[peg] = tex
        m.box(-0.47, 0.47, -0.49, -0.46, 0.06, 1.61, body)
        m.face(
            [
                (-0.45, -0.459, 0.10),
                (-0.45, -0.459, 1.59),
                (0.45, -0.459, 1.59),
                (0.45, -0.459, 0.10),
            ],
            peg,
            [(0, 1), (0, 0), (1, 0), (1, 1)],
        )
        m.box(-0.49, 0.49, -0.51, 0.055, 0.015, 0.085, body)
        for z in (0.09, 0.48, 0.87, 1.26):
            m.box(-0.46, 0.46, -0.46, 0.02, z, z + 0.022, body)
            m.box(-0.47, 0.47, 0.02, 0.04, z - 0.025, z + 0.018, trim)
            for x in (-0.29, 0, 0.29):
                m.box(x - 0.032, x + 0.032, 0.041, 0.043, z - 0.013, z + 0.006, "paper")
        return orient(m, props), "Rocco reference " + group + " pegboard gondola"
    if name == "Roccos_Tiles_Construction_01_10":
        for z in (0.015, 0.56):
            m.frustum(0, 0, z, 0.39, 0.39, 0.04, wood, 24)
        m.frustum(0, 0, 0.055, 0.225, 0.225, 0.505, dark, 24)
        for y in (-0.22, -0.07, 0.09, 0.24):
            extent = math.sqrt(0.39**2 - y * y)
            m.box(-extent, extent, y - 0.002, y + 0.002, 0.600, 0.602, dark)
        m.box(-0.085, 0.085, -0.085, 0.085, 0.602, 0.608, metal)
        for x, y in (
            (-0.05, -0.05),
            (0.05, -0.05),
            (-0.05, 0.05),
            (0.05, 0.05),
            (0, 0),
        ):
            m.frustum(x, y, 0.609, 0.008, 0.008, 0.004, dark, 8)
        m = project_front(m, name, values, image, images)
        for j in range(12):
            m.torus(0, 0, 0.075 + j * 0.04, 0.231, 0.017, dark, 20, 4)
        return m, "Rocco reference flanged wooden cable reel"
    panel = Mesh()
    panel.box(-0.42, 1.42, -0.091, -0.069, 0.27, 0.82, shelf)
    panel = project_front(orient(panel, props), name, values, image, images)
    for x in (-0.45, 1.45):
        m.segment((x, -0.08, 0.07), (x, -0.08, 0.93), 0.012, metal, 8)
        path = [
            (
                x,
                -0.08 + 0.25 * math.cos(j * math.pi / 8),
                0.015 + 0.10 * math.sin(j * math.pi / 8),
            )
            for j in range(9)
        ]
        for a, b in zip(path, path[1:]):
            m.segment(a, b, 0.012, metal, 6)
    m.segment((-0.38, -0.08, 1.0), (1.38, -0.08, 1.0), 0.012, metal, 8)
    for x, sign in ((-0.38, -1), (1.38, 1)):
        path = [
            (
                x + sign * 0.07 * math.cos(j * math.pi / 8),
                -0.08,
                0.93 + 0.07 * math.sin(j * math.pi / 8),
            )
            for j in range(5)
        ]
        for a, b in zip(path, path[1:]):
            m.segment(a, b, 0.012, metal, 6)
    m.segment((-0.45, -0.08, 0.23), (1.45, -0.08, 0.23), 0.012, metal, 8)
    panel.add(orient(m, props))
    if group == "Grass":
        leaves = image.copy()
        for y in range(leaves.height):
            for x in range(leaves.width):
                r, g, b, a = leaves.getpixel((x, y))
                if not (r > g * 0.99 and b < g * 0.90):
                    leaves.putpixel((x, y), (0, 0, 0, 0))
        panel.add(
            foliage(
                name,
                values,
                leaves,
                images,
                -0.1,
                roots=(),
                dry=True,
                plant_axis="y" if props.get("Facing") in ("S", "N") else "x",
                plant_plane=-0.08,
            )
        )
    return panel, "Rocco reference " + group + " portable pipe barrier"
