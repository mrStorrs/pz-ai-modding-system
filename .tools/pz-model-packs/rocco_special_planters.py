"""The grill planter, open military flower chests and discarded rose can."""

import math
import random
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, handle
from rocco_bathroom import connect
from rocco_special_props import hollow_drum, tilt
from source_foliage import make as foliage
from authored_models import project_front


def ring(radius, z, count=20):
    return [
        (
            radius * math.cos(j * math.tau / count),
            radius * math.sin(j * math.tau / count),
            z,
        )
        for j in range(count)
    ]


def blossom(mesh, x, y, z, color, r=0.042):
    mesh.ellipsoid(x, y, z, r, r, r * 0.8, color, 8, 3)
    for j in range(5):
        a = j * math.tau / 5
        mesh.ellipsoid(
            x + r * 0.7 * math.cos(a),
            y + r * 0.7 * math.sin(a),
            z,
            r * 0.55,
            r * 0.55,
            r * 0.45,
            color,
            6,
            2,
        )


def make(owner, name, props, values, image, images):
    if owner != "Roccos_Tiles" or not name.startswith("Roccos_Tiles_Plants_02_"):
        return None
    i = int(name.rsplit("_", 1)[1])
    if i not in (39, 40, 41, 42):
        return None
    m = Mesh()
    steel = material(images, "discarded_planter_steel", (163, 167, 158))
    dark = material(images, "discarded_planter_black", (48, 49, 42))
    rust = material(images, "discarded_planter_rust", (112, 75, 48))
    if i == 39:
        lower = ring(0.10, 0.31)
        middle = ring(0.22, 0.43)
        top = ring(0.26, 0.60)
        inner = ring(0.237, 0.60)
        floor = ring(0.19, 0.51)
        connect(m, lower, middle, rust)
        connect(m, middle, top, dark)
        connect(m, top, inner, steel)
        connect(m, floor, inner, dark, False)
        m.face(lower[::-1], dark)
        m.face(floor, "soil")
        for a in (0, math.tau / 3, math.tau * 2 / 3):
            m.segment(
                (0.15 * math.cos(a), 0.15 * math.sin(a), 0.37),
                (0.24 * math.cos(a), 0.24 * math.sin(a), 0.02),
                0.012,
                steel,
                8,
            )
        m.torus(0, 0, 0.14, 0.18, 0.008, steel, 16, 4)
        for sign in (-1, 1):
            for y in (-0.06, 0.06):
                m.segment(
                    (sign * 0.25, y, 0.54), (sign * 0.33, y, 0.57), 0.009, steel, 6
                )
            m.segment(
                (sign * 0.33, -0.06, 0.57), (sign * 0.33, 0.06, 0.57), 0.009, steel, 6
            )
        m = project_front(m, name, values, image)
        herb = material(images, "grill_herb_stems", (96, 107, 49))
        rng = random.Random(39)
        for j in range(110):
            a = rng.random() * math.tau
            r = 0.19 * math.sqrt(rng.random())
            x, y = r * math.cos(a), r * math.sin(a)
            top = 0.67 + rng.random() * 0.28
            end = (x + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.05, 0.05), top)
            m.segment((x, y, 0.51), end, 0.0025, herb, 4)
            for dz in (0.05, 0.11):
                m.segment(
                    (end[0], end[1], top - dz),
                    (
                        end[0] + rng.uniform(-0.04, 0.04),
                        end[1] + rng.uniform(-0.04, 0.04),
                        top - dz + 0.035,
                    ),
                    0.002,
                    herb,
                    4,
                )
        m.add(
            foliage(
                name,
                values,
                image,
                images,
                0.51,
                flowers=False,
                roots=(),
                spacing=12,
                plant_axis="y",
            )
        )
        return m, "Rocco reference rusted grill herb planter"
    if i in (40, 41):
        green = material(images, "flower_chest_olive", (70, 78, 54))
        inside = material(images, "flower_chest_inside", (47, 53, 37))
        edge = material(images, "flower_chest_edge", (89, 96, 70))
        m.box(-0.40, 0.40, -0.25, 0.25, 0.015, 0.045, green)
        for y in (-0.25, 0.25):
            m.box(-0.40, 0.40, y - 0.015, y + 0.015, 0.025, 0.35, green)
        for x in (-0.40, 0.40):
            m.box(x - 0.015, x + 0.015, -0.235, 0.235, 0.025, 0.35, green)
        m.box(-0.36, 0.36, -0.21, 0.21, 0.30, 0.31, "soil")
        lid = Mesh()
        lid.box(-0.415, 0.415, -0.275, -0.245, 0.35, 0.78, green)
        lid.box(-0.38, 0.38, -0.244, -0.239, 0.38, 0.75, inside)
        for x in (-0.27, 0, 0.27):
            lid.box(x - 0.035, x + 0.035, -0.279, -0.238, 0.73, 0.79, steel)
        m.add(tilt(lid, 8, -0.25, 0.35))
        for x in (-0.39, 0.39):
            for y in (-0.24, 0.24):
                m.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.02, 0.36, edge)
        handle(m, -0.075, 0.075, 0.267, 0.18, steel)
        for sign in (-1, 1):
            part = Mesh()
            handle(part, -0.075, 0.075, 0, 0.18, steel)
            m.add(part.transformed(-sign * 90, dx=sign * 0.417))
        leaves = material(images, "chest_flower_leaves", (66, 109, 56))
        palette = (
            (190, 144, 47),
            (155, 64, 51),
            (105, 151, 180),
            (157, 107, 149),
            (187, 187, 158),
            (114, 99, 156),
        )
        colors = [
            material(images, "chest_flower_" + str(j), rgb)
            for j, rgb in enumerate(palette)
        ]
        center = material(images, "chest_flower_center", (107, 90, 43))
        rng = random.Random(40)
        for row in range(4):
            for col in range(7):
                x = -0.31 + col * 0.103 + rng.uniform(-0.012, 0.012)
                y = -0.16 + row * 0.105 + rng.uniform(-0.012, 0.012)
                z = 0.39 + rng.random() * 0.12 + (0.07 if row == 0 else 0)
                m.segment((x, y, 0.31), (x, y, z), 0.0027, leaves, 5)
                for leaf_row in range(2):
                    for side in (-1, 1):
                        level = 0.35 + leaf_row * 0.035
                        ps = [
                            (x, y, level),
                            (x + side * 0.045, y - 0.027, level + 0.012),
                            (x + side * 0.073, y, level + 0.018),
                            (x + side * 0.045, y + 0.027, level + 0.012),
                        ]
                        m.face(ps, leaves)
                        m.face(ps[::-1], leaves)
                color = colors[(col + row * 2) % len(colors)]
                radius = 0.040 + rng.random() * 0.009
                for petal in range(6):
                    angle = petal * math.tau / 6
                    dx, dy = math.cos(angle), math.sin(angle)
                    ps = [
                        (x, y, z + 0.003),
                        (
                            x + dx * radius * 0.6 - dy * 0.018,
                            y + dy * radius * 0.6 + dx * 0.018,
                            z,
                        ),
                        (x + dx * radius, y + dy * radius, z - 0.004),
                        (
                            x + dx * radius * 0.6 + dy * 0.018,
                            y + dy * radius * 0.6 - dx * 0.018,
                            z,
                        ),
                    ]
                    ps = [
                        (px, y + (py - y) * 0.6, pz - (py - y) * 0.8)
                        for px, py, pz in ps
                    ]
                    m.face(ps, color)
                    m.face(ps[::-1], color)
                m.ellipsoid(x, y, z + 0.005, 0.011, 0.008, 0.009, center, 6, 3)
        m = orient(m.transformed(dx=-0.06, dy=-0.15), props)
        return m, "Rocco reference open military flower chest"
    weathered = "rocco_discarded_rose_can_surface"
    texture = Image.new("RGBA", (128, 128))
    rng = random.Random(42)
    for y in range(128):
        for x in range(128):
            streak = math.sin(x * 0.31 + math.sin(y * 0.025))
            rusted = streak > 0.78 and y > 25 + 30 * math.sin(x * 0.07)
            rgb = (119, 101, 78) if rusted else (149, 153, 145)
            shade = rng.randrange(-8, 9) - (12 if x % 8 < 2 else 0)
            texture.putpixel((x, y), tuple(max(0, c + shade) for c in rgb) + (255,))
    images[weathered] = texture
    m = hollow_drum(0.23, 0.62, weathered)
    for j, (ps, mat, uv) in enumerate(m.faces):
        if mat != weathered:
            continue
        if max(p[2] for p in ps) - min(p[2] for p in ps) < 0.001:
            uv = [(x / 0.5 + 0.5, y / 0.5 + 0.5) for x, y, z in ps]
        else:
            angles = [(math.atan2(y, x) / math.tau) % 1 for x, y, z in ps]
            if max(angles) - min(angles) > 0.5:
                angles = [u + 1 if u < 0.5 else u for u in angles]
            uv = [(min(1, u), 1 - z / 0.62) for u, (x, y, z) in zip(angles, ps)]
        m.faces[j] = ps, mat, uv
    for j in range(16):
        a = j * math.tau / 16
        x, y = 0.231 * math.cos(a), 0.231 * math.sin(a)
        m.segment((x, y, 0.055), (x, y, 0.59), 0.005, steel, 6)
    for sign in (-1, 1):
        m.segment(
            (sign * 0.23, -0.045, 0.48), (sign * 0.29, -0.045, 0.48), 0.007, steel, 6
        )
        m.segment(
            (sign * 0.29, -0.045, 0.48), (sign * 0.29, 0.045, 0.48), 0.007, steel, 6
        )
        m.segment(
            (sign * 0.29, 0.045, 0.48), (sign * 0.23, 0.045, 0.48), 0.007, steel, 6
        )
    lid = Mesh()
    lid.frustum(0, 0, 0, 0.245, 0.245, 0.012, steel, 24)
    for j in range(8):
        a = j * math.tau / 8
        lid.segment(
            (0.05 * math.cos(a), 0.05 * math.sin(a), 0.015),
            (0.22 * math.cos(a), 0.22 * math.sin(a), 0.015),
            0.004,
            steel,
            5,
        )
    lid.box(-0.035, 0.035, -0.012, 0.012, 0.016, 0.038, dark)
    m.add(tilt(lid, -65).transformed(-40, dx=-0.22, dy=0.13, dz=0.18))
    petal = material(images, "discarded_rose_petals", (132, 85, 48))
    stem = material(images, "discarded_rose_stems", (107, 87, 52))
    for x, y, z in (
        (-0.10, 0.02, 0.86),
        (0.06, -0.04, 0.93),
        (0.12, 0.09, 0.80),
        (-0.04, -0.07, 0.75),
    ):
        m.segment((x * 0.2, y * 0.2, 0.10), (x, y, z), 0.005, stem, 6)
        blossom(m, x, y, z, petal)
    for j in range(7):
        a = j * 2.4
        x, y = 0.36 * math.cos(a), 0.37 * math.sin(a)
        m.segment((x * 0.4, y * 0.4, 0.012), (x, y, 0.012), 0.003, stem, 4)
        blossom(m, x, y, 0.023, petal, 0.015)
    return m, "Rocco reference open ribbed can with discarded roses and lid"
