"""Finite two-facing jukebox cabinet with a glazed record-selector dome."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh
from match_semantics import art_hash

OWNER = "Estate 39"
NAMES = ("robin_furniture_light01_8", "robin_furniture_light01_9")
PREFIX = "estate_light_jukebox_m1t1_"
K = 78.383666
CAMERA = np.array((0.6123724357, 0.6123724357, 0.5))
EXPECTED = {
    "robin_furniture_light01_8": (
        "2b6cb2b52ef66d2607d0b572ba2f375fd8492c549e6cb10f8e96d565232a654d",
        (844, 383, 94, 164, 7, 79, 128, 256),
    ),
    "robin_furniture_light01_9": (
        "a021d007381dc16409cc4c472ddf55c720d40c723d8660843efad08141bad9d6",
        (523, 764, 94, 164, 25, 79, 128, 256),
    ),
}
EXPECTED_PROPERTIES = {
    "robin_furniture_light01_8": {
        "BlocksPlacement": "",
        "CustomName": "Jukebox",
        "Facing": "E",
        "GroupName": "Miku M1-T1",
        "IsLow": "",
        "IsMoveAble": "",
        "ItemHeight": "40",
        "LightRadius": "1",
        "MaterialType": "Plastic",
        "PickUpWeight": "100",
        "ScrapSize": "Large",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "solidtrans": "",
    },
    "robin_furniture_light01_9": {
        "BlocksPlacement": "",
        "CustomName": "Jukebox",
        "Facing": "S",
        "GroupName": "Miku M1-T1",
        "IsLow": "",
        "IsMoveAble": "",
        "ItemHeight": "40",
        "LightRadius": "1",
        "MaterialType": "Plastic",
        "PickUpWeight": "100",
        "ScrapSize": "Large",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "solidtrans": "",
    },
}
BOUNDS = (-0.434, 0.147, -0.447, 0.441, 0.0, 1.517)


def material(images, name, rgb, alpha=255, size=(8, 8)):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", size, tuple(rgb) + (alpha,))
    return key


def face_oriented(mesh, points, key, target):
    a = np.asarray(points[1]) - points[0]
    b = np.asarray(points[2]) - points[0]
    if float(np.cross(a, b) @ np.asarray(target)) < 0:
        points = list(reversed(points))
    mesh.face(points, key)


def box(mesh, bounds, key):
    mesh.box(*bounds, key)


def rounded_prism(mesh, x0, x1, y0, y1, z0, z1, chamfer, key):
    ring = [
        (x0 + chamfer, y0),
        (x1 - chamfer, y0),
        (x1, y0 + chamfer),
        (x1, y1 - chamfer),
        (x1 - chamfer, y1),
        (x0 + chamfer, y1),
        (x0, y1 - chamfer),
        (x0, y0 + chamfer),
    ]
    low = [(x, y, z0) for x, y in ring]
    high = [(x, y, z1) for x, y in ring]
    mesh.face(low[::-1], key)
    mesh.face(high, key)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([low[i], low[j], high[j], high[i]], key)


def arch_profile(width, base, center_z, rise, steps=10):
    points = [(-width, base), (-width, center_z)]
    points += [
        (
            width * math.cos(math.pi - i * math.pi / steps),
            center_z + rise * math.sin(math.pi - i * math.pi / steps),
        )
        for i in range(1, steps)
    ]
    points += [(width, center_z), (width, base)]
    return points


def arch_frame(mesh, x0, x1, outer, inner, key, timber, side_glass=None):
    of = [(x1, y, z) for y, z in outer]
    ob = [(x0, y, z) for y, z in outer]
    inf = [(x1, y, z) for y, z in inner]
    inb = [(x0, y, z) for y, z in inner]
    count = len(outer)
    for i in range(count):
        j = (i + 1) % count
        radial = (0, outer[i][0], outer[i][1] - 0.82)
        inner_radial = (0, -inner[i][0], 1.165 - inner[i][1])
        side = side_glass if side_glass and i in (0, count - 2) else timber
        face_oriented(mesh, [of[i], of[j], inf[j], inf[i]], key, (1, 0, 0))
        face_oriented(mesh, [ob[i], inb[i], inb[j], ob[j]], timber, (-1, 0, 0))
        face_oriented(mesh, [of[i], ob[i], ob[j], of[j]], side, radial)
        face_oriented(mesh, [inf[i], inf[j], inb[j], inb[i]], side, inner_radial)


def arch_pane(mesh, x0, x1, profile, key):
    front = [(x1, y, z) for y, z in profile]
    back = [(x0, y, z) for y, z in profile]
    a = np.asarray(front[1]) - front[0]
    b = np.asarray(front[2]) - front[0]
    profile_reversed = float(np.cross(a, b)[0]) < 0
    face_oriented(mesh, front, key, (1, 0, 0))
    face_oriented(mesh, back[::-1], key, (-1, 0, 0))
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        if profile_reversed:
            mesh.face([front[i], front[j], back[j], back[i]], key)
        else:
            mesh.face([front[j], front[i], back[i], back[j]], key)


def record(mesh, x, y, z, radius, thickness, outer_key, rim_key, sides=12):
    outer_f = [
        (
            x + thickness / 2,
            y + radius * math.cos(i * math.tau / sides),
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    outer_b = [(x - thickness / 2, p[1], p[2]) for p in outer_f]
    inner_f = [
        (
            x + thickness / 2,
            y + 0.022 * math.cos(i * math.tau / sides),
            z + 0.022 * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    inner_b = [(x - thickness / 2, p[1], p[2]) for p in inner_f]
    for i in range(sides):
        j = (i + 1) % sides
        face_oriented(
            mesh, [outer_f[i], outer_f[j], inner_f[j], inner_f[i]], outer_key, (1, 0, 0)
        )
        face_oriented(
            mesh,
            [outer_b[i], inner_b[i], inner_b[j], outer_b[j]],
            outer_key,
            (-1, 0, 0),
        )
        radial = (0, outer_f[i][1] - y, outer_f[i][2] - z)
        face_oriented(
            mesh, [outer_f[i], outer_b[i], outer_b[j], outer_f[j]], rim_key, radial
        )
        face_oriented(
            mesh,
            [inner_f[i], inner_f[j], inner_b[j], inner_b[i]],
            rim_key,
            (0, -inner_f[i][1] + y, -inner_f[i][2] + z),
        )


def spindle(mesh, x0, x1, y, z, radius, key, sides=8):
    start = [
        (
            x0,
            y + radius * math.cos(i * math.tau / sides),
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    end = [(x1, p[1], p[2]) for p in start]
    face_oriented(mesh, start, key, (-1, 0, 0))
    face_oriented(mesh, end, key, (1, 0, 0))
    for i in range(sides):
        j = (i + 1) % sides
        face_oriented(
            mesh,
            [start[i], start[j], end[j], end[i]],
            key,
            (
                0,
                math.cos((i + 0.5) * math.tau / sides),
                math.sin((i + 0.5) * math.tau / sides),
            ),
        )


def source_texture(name, values, image, images):
    key = PREFIX + "print_" + name.rsplit("_", 1)[1]
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (39, 34, 31, 255))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    images[key] = canvas
    return key


def project_front(mesh, key, skip_materials, height_limit=None):
    out = Mesh()
    for points, mat, uv in mesh.faces:
        a = np.asarray(points[1]) - points[0]
        b = np.asarray(points[2]) - points[0]
        normal = np.cross(a, b)
        length = float(np.linalg.norm(normal))
        if length < 1e-10:
            raise ValueError("degenerate jukebox surface")
        normal /= length
        within_panel = height_limit is None or max(p[2] for p in points) < height_limit
        if within_panel and mat not in skip_materials and float(normal @ CAMERA) > 0.04:
            projected = []
            for x, y, z in points:
                px = 64 + 64 * (x - y)
                py = 224 + 32 * (x + y) - K * z
                projected.append(
                    (max(0, min(127, px - 0.5)) / 127, max(0, min(255, py - 0.5)) / 255)
                )
            out.face(points, key, projected)
        else:
            out.face(points, mat, uv)
    return out


def scale_height(mesh, factor):
    out = Mesh()
    for index, (points, mat, uv) in enumerate(mesh.faces):
        scaled = [(x, y, z * factor) for x, y, z in points]
        out.face(scaled, mat, uv, mesh.face_normals.get(index))
    return out


def build_e(images, glass_key, solid_sides=False):
    case = material(images, "plastic", (40, 37, 35))
    wood = material(images, "wood", (54, 40, 30))
    black = material(images, "dark", (19, 20, 21))
    trim = material(images, "brass", (131, 94, 48))
    cyan = material(images, "cyan", (23, 123, 122))
    pink = material(images, "magenta", (194, 39, 120))
    vinyl = material(images, "vinyl", (18, 41, 46))
    record_rim = material(images, "record_rim", (74, 126, 128))
    purple = material(images, "record_purple", (119, 91, 141))
    sage = material(images, "record_sage", (117, 144, 99))
    rear = material(images, "rear", (53, 48, 42))
    cabinet = material(images, "curved_wood", (76, 60, 48))
    if images[cabinet].size == (8, 8):
        pixels = Image.new("RGBA", (32, 32))
        for v in range(32):
            for u in range(32):
                variation = round(
                    4 * math.sin(v * 1.19) + 3 * math.sin(v * 0.45 + u * 0.1)
                )
                pixels.putpixel(
                    (u, v), (76 + variation, 60 + variation, 48 + variation, 255)
                )
        images[cabinet] = pixels
    m = Mesh()
    x0, x1, y0, y1, z0, zmax = BOUNDS
    rounded_prism(m, x0, x1, y0, y1, 0.07, 0.825, 0.025, case)
    box(m, (x0 - 0.008, x1 + 0.008, y0 - 0.008, y1 + 0.008, 0, 0.11), wood)
    if solid_sides:
        # Real arched casing leaves a separate window aperture for the selector mechanism.
        outer = arch_profile(0.40, 0.79, 1.165, 0.352, 10)
        inner = arch_profile(0.345, 0.835, 1.165, 0.295, 10)
        arch_frame(
            m,
            -0.405,
            0.125,
            outer,
            inner,
            cyan if solid_sides else trim,
            cabinet,
            None if solid_sides else glass_key,
        )
        pane = arch_profile(0.349, 0.832, 1.165, 0.298, 10)
        arch_pane(m, 0.109, 0.115, pane, glass_key)
        arch_pane(m, -0.408, -0.398, inner, rear)

    else:
        # The canopy rolls forward across the records, with a flat timber strip behind it.
        hood=[(x0,0.815),(x0,1.495),(-0.25,1.495)]
        for i in range(1,13):
            angle=i*math.pi/24
            hood.append((-0.25+0.386*math.sin(angle),1.104+0.391*math.cos(angle)))
        hood.extend([(0.136,0.815)])
        rail=material(images,"hood_rail",(48,39,33))
        for i,((ax,az),(bx,bz)) in enumerate(zip(hood,hood[1:])):
            surface=cabinet if i<2 else glass_key
            target=(-(bz-az),0,bx-ax)
            face_oriented(m,[(ax,-0.422,az),(bx,-0.422,bz),(bx,0.422,bz),(ax,0.422,az)],surface,
                          target)
            for y in (-0.422,0.422):
                m.segment((ax,y,az),(bx,y,bz),0.011,rail,6)
        for y in (-0.419,0.419):
            face_oriented(m,[(px,y,pz) for px,pz in hood],glass_key,(0,y,0))

    # Record edges face the window while the common spindle runs across the cabinet.
    rack = Mesh()
    spindle(rack, -0.31, 0.31, 0.118, 1.155, 0.026, record_rim, 8)
    for position, color in zip(
        (-0.245, -0.165, -0.082, 0, 0.082, 0.165, 0.245),
        (purple, record_rim, sage, record_rim, purple, record_rim, sage),
    ):
        record(rack, position, 0.118, 1.155, 0.171, 0.015, vinyl, color, 12)
    m.add(rack.transformed(90))
    box(m, (-0.32, 0.067, -0.315, 0.315, 0.859 if solid_sides else 0.825, 0.927), cyan)
    for y in (-0.31, 0.29):
        box(m, (-0.163, -0.069, y, y + 0.028, 0.925, 1.171), record_rim)
    if solid_sides:
        box(m, (-0.415, -0.403, -0.281, 0.281, 0.27, 0.67), rear)
        for index in range(6):
            z = 0.39 + index * 0.032
            box(m, (-0.418, -0.414, -0.21, 0.21, z, z + 0.009), black)

    else:
        box(m, (x0-0.008, x0+0.002, -0.291, 0.291, 0.25, 0.69), rear)
        for index in range(6):
            z = 0.39 + index * 0.032
            box(m, (x0-0.014, x0-0.007, -0.21, 0.21, z, z + 0.009), black)

    # Front selector display, hardware strip, title plaque and lower wood grille.
    box(m, (0.135, 0.153, -0.09, 0.13, 0.735, 0.80), black)
    box(m, (0.153, 0.157, -0.065, 0.075, 0.747, 0.787), cyan)
    for i in range(6):
        y = -0.048 + i * 0.020
        box(
            m,
            (0.157, 0.160, y, y + 0.009, 0.751, 0.779),
            pink if i % 2 == 0 else record_rim,
        )
    box(m, (0.139, 0.154, -0.32, 0.31, 0.666, 0.719), black)
    for i, color in enumerate((trim, pink, cyan, trim)):
        y = -0.29 + i * 0.18
        box(m, (0.153, 0.159, y, y + 0.12, 0.687, 0.700), color)
    box(m, (0.14, 0.155, -0.315, 0.305, 0.485, 0.645), black)
    box(m, (0.151, 0.158, -0.29, 0.28, 0.505, 0.624), case)
    # The source's wood lower door is a separate finite panel with shallow routed grooves.
    box(m, (0.138, 0.154, -0.325, 0.325, 0.115, 0.455), wood)
    for z in (0.16, 0.205, 0.25, 0.295, 0.34, 0.385, 0.43):
        box(m, (0.153, 0.158, -0.305, 0.305, z, z + 0.008), case)
    # Raised side equalizer on +Y and recessed speaker grille on -Y.
    box(m, (x0 + 0.03, x1 - 0.03, y1 - 0.006, y1 + 0.004, 0.40, 0.69), black)
    for col in range(4):
        xc = x0 + 0.10 + col * 0.077
        for row in range(4):
            z = 0.43 + row * 0.047
            h = 0.032 if row < 2 + (col % 3) else 0.012
            box(
                m,
                (xc, xc + 0.045, y1 + 0.004, y1 + 0.010, z, z + h),
                pink if row > 2 + (col % 2) else cyan,
            )
    box(m, (x0 + 0.07, x1 - 0.04, y0 - 0.01, y0 + 0.006, 0.53, 0.73), black)
    for row in range(7):
        z = 0.55 + row * 0.023
        box(m, (x0 + 0.09, x1 - 0.06, y0 - 0.016, y0 - 0.008, z, z + 0.008), record_rim)
    # Small bottom feet are integral with the source-visible cabinet base.
    for y in (-0.35, 0.35):
        box(m, (x0 + 0.04, x1 - 0.04, y - 0.055, y + 0.055, 0, 0.075), case)
    return m


def mechanism_finishes():
    return {
        PREFIX + suffix
        for suffix in (
            "curved_wood",
            "rear",
            "vinyl",
            "record_rim",
            "record_purple",
            "record_sage",
        )
    }


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both exact jukebox facings are required")
    if props != EXPECTED_PROPERTIES[name]:
        raise ValueError("Source properties changed: " + name)
    digest, expected_values = EXPECTED[name]
    if tuple(values) != expected_values or art_hash(values, image) != digest:
        raise ValueError("Approved jukebox source changed: " + name)
    source_key = source_texture(name, values, image, images)
    glass_key = material(images, "glass", (42, 126, 124), 51, (4, 4))
    mesh = build_e(images, glass_key)
    if props["Facing"] == "S":
        mesh = mesh.transformed(90)
    mesh = scale_height(mesh, 1.076)
    mesh = project_front(mesh, source_key, {glass_key, PREFIX+"hood_rail"} | mechanism_finishes(), height_limit=0.905)
    if mesh.triangles() > 5000:
        raise ValueError("Triangle budget exceeded: " + name)
    return (
        mesh,
        "Rounded dark plastic jukebox with arched tinted selector window, seven spindle-mounted records, front selector display and buttons, lower wooden grille/title panels, side equalizer and opposite speaker grille.",
    )
