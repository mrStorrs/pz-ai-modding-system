"""Melos planters, branching garden props, ground pottery and hand tools."""

from math import cos, sin, tau
from statistics import median

from PIL import Image

from estate_tabletop.light_jukebox_m1t1 import project_front
from havenfall_paintings.geometry import add_panel
from havenfall_wall_foliage.geometry import connected_edges
from havenfall_windows.geometry import store
from melos_climbing_ivy.vines import add_relief
from melos_potted_plants.potted import leaf
from model_geometry import Mesh


OWNER = "melos_tiles_for_miles_pack"


def trough(mesh, x, y, z, half, depth, height, shell, inner):
    rims = [
        (half * 0.89, depth * 0.84, z),
        (half, depth, z + height),
        (half - 0.032, depth - 0.027, z + height),
        (half * 0.87 - 0.031, depth * 0.81 - 0.027, z + 0.027),
    ]
    points = [
        [
            (x - a, y - b, low),
            (x + a, y - b, low),
            (x + a, y + b, low),
            (x - a, y + b, low),
        ]
        for a, b, low in rims
    ]
    mesh.face(points[0][::-1], shell)
    mesh.face(points[-1], inner)
    for level, (a, b) in enumerate(zip(points, points[1:])):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([a[i], a[j], b[j], b[i]], inner if level == 2 else shell)


def plant_box(mesh, name, props, values, image, m):
    facing = "E" if "attachedW" in props else "S"
    number = int(name.rsplit("_", 1)[1])
    flowering = number >= 20
    samples = [
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 170
    ]
    tail = max(y for x, y in samples)
    u = median(x for x, y in samples if y >= tail - 9) + values[4]
    across = (u - 64) / 64
    depth = -0.324
    x = across + depth
    if facing == "E":
        x = across - depth
    center_sum = (x + depth) if facing == "S" else (depth - x)
    z = (224 + 32 * center_sum - tail - values[5]) / 78.383666
    trough(mesh, x, depth, z + 0.052, 0.403, 0.148, 0.220, m["white"], m["earth"])
    mesh.box(x - 0.342, x + 0.346, -0.480, -0.207, z + 0.073, z + 0.240, m["earth"])
    for center in (x - 0.280, x + 0.281):
        mesh.box(
            center - 0.032,
            center + 0.033,
            -0.5,
            -0.430,
            z + 0.070,
            z + 0.202,
            m["white"],
        )
    if flowering:
        for i in range(8):
            center = x - 0.301 + i * 0.086
            base = (center, depth + 0.018 * (-1) ** i, z + 0.224)
            h = 0.258 + 0.076 * (i % 3)
            top = (center + 0.025 * (-1) ** i, depth + 0.027 * (i % 3 - 1), base[2] + h)
            mesh.segment(base, top, 0.010, m["stem"], 6)
            for k, direction in enumerate((-1, 1, -1)):
                t = 0.28 + k * 0.21
                pos = tuple(a + (b - a) * t for a, b in zip(base, top))
                tip = (
                    pos[0] + 0.097 * direction,
                    pos[1] + 0.061 * (-1) ** k,
                    pos[2] + 0.057,
                )
                leaf(mesh, pos, tip, 0.042, m["green"], m["stem"])
            mesh.ellipsoid(*top, 0.041, 0.041, 0.020, m["flower"], 7, 3)
            mesh.ellipsoid(
                top[0], top[1], top[2] + 0.017, 0.020, 0.020, 0.012, m["earth"], 6, 2
            )
    return mesh.transformed(-90) if facing == "E" else mesh


def wooden_stack(mesh, facing, m):
    tiers = 4
    for row, cx in enumerate((-0.213, 0.210)):
        for level in range(tiers - (row if facing == "N" else 0)):
            py = -0.250 + level * 0.137
            floor = level * 0.168
            # Offsets and ascending stands create the visible stair-stepped stack.
            support_x = cx + 0.004 * level
            if level:
                mesh.box(
                    support_x - 0.174,
                    support_x + 0.173,
                    py - 0.215,
                    py + 0.198,
                    floor - 0.170,
                    floor + 0.018,
                    m["brown"],
                )
            trough(
                mesh, support_x, py, floor, 0.190, 0.270, 0.195, m["brown"], m["earth"]
            )
    return mesh.transformed({"S": 0, "E": -90, "W": 90, "N": 180}[facing])


def ladder(mesh, number, m):
    full = number == 6
    height = 1.86 if full else 1.13
    y = -0.309 if full else -0.317
    for x in (-0.202, 0.207):
        mesh.box(x - 0.028, x + 0.027, y - 0.034, y + 0.035, 0, height, m["brown"])
    for i in range(7 if full else 3):
        h = 0.204 + (0.230 if full else 0.264) * i
        mesh.box(-0.198, 0.212, y - 0.024, y + 0.029, h - 0.028, h + 0.028, m["brown"])
    if full:
        centers = tuple(
            (-0.175 + 0.072 * (i % 6), 0.173 + i * 0.063) for i in range(27)
        )
    else:
        centers = tuple(
            (0.176 + 0.047 * (i % 5), 0.032 + 0.021 * (i % 6)) for i in range(8)
        )
    for index, (cx, h) in enumerate(centers):
        side = (-1) ** index
        if full:
            rung = min(6, max(0, round((h - 0.204) / 0.23)))
            origin = (max(-0.193, min(cx, 0.204)), y, 0.204 + rung * 0.23)
        else:
            origin = (0.207, y, 0.034 + index * 0.015)
        petiole = (cx, y + 0.057 + 0.011 * (index % 3), h)
        mesh.segment(origin, petiole, 0.010, m["stem"], 5)
        for j in range(4 if full else 2):
            reach = (0.121 + 0.012 * (j % 2)) if full else 0.079
            end = (
                cx + reach * side,
                petiole[1] + 0.026 + 0.017 * j,
                h + 0.091 - 0.044 * j + 0.010 * (index % 3),
            )
            leaf(mesh, petiole, end, 0.043 if full else 0.032, m["green"], m["stem"])
            side *= -1
    return mesh


def garden_fork(mesh, facing, m):
    for x in (-0.115, -0.039, 0.038, 0.114):
        mesh.box(x - 0.010, x + 0.010, 0.215, 0.237, 0, 0.052, m["iron"])
        mesh.segment((x, 0.226, 0.037), (x, 0.206, 0.304), 0.010, m["iron"], 6)
    mesh.box(-0.136, 0.137, 0.185, 0.221, 0.279, 0.337, m["iron"])
    mesh.segment((0, 0.202, 0.310), (0, -0.163, 1.611), 0.026, m["brown"], 9)
    mesh.segment((0, 0.211, 0.291), (0, 0.161, 0.467), 0.032, m["iron"], 8)
    path = [
        (0, -0.157, 1.586),
        (-0.076, -0.172, 1.679),
        (-0.062, -0.186, 1.757),
        (0.063, -0.192, 1.757),
        (0.074, -0.180, 1.679),
        (0, -0.159, 1.600),
    ]
    for a, b in zip(path, path[1:]):
        mesh.segment(a, b, 0.016, m["iron"], 7)
    return mesh.transformed(-90 if facing == "E" else 0)


def jar(radius, height, m):
    mesh = Mesh()
    sides = 13
    rings = [
        [
            (
                radius * r * cos(tau * i / sides),
                radius * r * sin(tau * i / sides),
                height * z,
            )
            for i in range(sides)
        ]
        for z, r in (
            (0, 0.72),
            (0.10, 0.77),
            (0.84, 0.97),
            (0.94, 1.05),
            (1.0, 1.05),
            (1.0, 0.92),
            (0.83, 0.85),
            (0.14, 0.56),
        )
    ]
    mesh.face(rings[0][::-1], m["brown"])
    mesh.face(rings[-1], m["earth"])
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        color = m["brown"] if index <= 1 else m["rim"] if index <= 4 else m["earth"]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], color)
    return mesh


def side_pot(mesh, width, height, x, y, m):
    body = jar(width, height, m)
    extent = min(pt[1] for pts, _, _ in body.faces for pt in pts)
    for pts, color, uv in body.faces:
        moved = [(x + px, y - z + height / 2, py - extent + 0.004) for px, py, z in pts]
        mesh.face(moved, color, uv)
    mesh.box(x - 0.069, x + 0.064, y - 0.158, y + 0.146, 0, 0.025, m["brown"])


def fragments(mesh, name, values, image, images, m):
    front = store(images, "melos_pottery_fragments", image)
    backing = m["earth"]
    for group in connected_edges(image):
        width = max(x for x, y in group) - min(x for x, y in group)
        depth = -0.5 + 0.023 + min(0.074, 0.0018 * width)
        add_panel(
            mesh, [group], name, values, "S", depth, -0.5, front, backing, image.size
        )
    return add_relief(mesh, "S", True)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER:
        return None
    number = int(name.rsplit("_", 1)[1])
    custom = props["CustomName"]
    main = tuple(
        round(median(pixel[c] for pixel in image.getdata() if pixel[3] >= 176))
        for c in range(3)
    )
    earth = (90, 71, 48)
    color = {
        "white": (204, 200, 187),
        "earth": earth,
        "brown": main,
        "rim": tuple(min(255, c + 32) for c in main),
        "green": (114, 138, 66),
        "stem": (76, 87, 44),
        "flower": (212, 183, 65),
        "iron": (57, 57, 54),
    }
    if custom == "Garden Tools":
        color["brown"] = (170, 141, 91) if number == 10 else (64, 114, 72)
    m = {
        label: store(
            images, "melos_garden_" + label, Image.new("RGBA", (1, 1), (*rgb, 255))
        )
        for label, rgb in color.items()
    }
    mesh = Mesh()
    if custom in {"Planter", "White Planter"}:
        return (
            plant_box(mesh, name, props, values, image, m),
            "Wall-seated porcelain window box with an open tray and separate stems on the flowering variants.",
        )
    if custom == "Pile of Planters":
        return (
            wooden_stack(mesh, props["Facing"], m),
            "Stacked hollow nursery trays arranged in the source's staggered wooden tiers.",
        )
    if custom == "Overgrown Ladder":
        return (
            ladder(mesh, number, m),
            "Grounded wooden ladder with projecting rungs and supported branches of climbing foliage.",
        )
    if custom == "Garden Tools":
        return garden_fork(
            mesh, props["Facing"], m
        ), "Long garden fork with four spaced tines, fitted shaft and an open D-handle."
    if props.get("MoveType") == "FloorRug":
        return (
            fragments(mesh, name, values, image, images, m),
            "Broken pottery shards and soil with irregular supported relief and the original ceramic finish.",
        )
    if number == 40:
        mesh.add(jar(0.218, 0.365, m).transformed(dx=0.141, dy=0.114))
        side_pot(mesh, 0.173, 0.352, -0.168, -0.142, m)
    else:
        side_pot(mesh, 0.207, 0.420, -0.076, 0.015, m)
        mesh = mesh.transformed(90 if props["Facing"] == "W" else 0)
        if number == 41:
            for i in range(7):
                a = tau * i / 7
                mesh.ellipsoid(
                    0.010 + 0.099 * cos(a),
                    0.258 + 0.110 * sin(a),
                    0.024,
                    0.081,
                    0.073,
                    0.028 + 0.006 * (i % 2),
                    m["earth"],
                    7,
                    2,
                )
    fill = Image.new("RGBA", (128, 256), (*main, 255))
    fill.alpha_composite(image, (values[4], values[5]))
    paint = store(images, "melos_original_pottery", fill)
    mesh = project_front(mesh, paint, {m["earth"]})
    return (
        mesh,
        "Hollow terracotta pottery with a projecting lip and individual upright or tipped forms.",
    )
