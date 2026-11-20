"""Melos tipped containers, fallen chair, collapsed fence and framed floor print."""

from math import cos, sin, tau
from statistics import median

from PIL import Image
from estate_tabletop.light_jukebox_m1t1 import project_front
from havenfall_paintings.geometry import add_panel
from havenfall_wall_foliage.geometry import connected_edges
from havenfall_windows.geometry import store
from melos_climbing_ivy.vines import add_relief
from mesh_clip import partition
from model_geometry import Mesh


def can_shell(mesh, width, length, z, material, interior):
    sides = 14
    profile = [(-length * 0.5, width * 0.84)]
    for i in range(9):
        y = (-0.435 + i * 0.098) * length
        radius = width * (0.857 + 0.017 * i)
        profile.extend(
            ((y - 0.006, radius), (y, radius + 0.008), (y + 0.007, radius + 0.002))
        )
    profile.extend(
        (
            (length * 0.46, width),
            (length * 0.50, width * 1.02),
            (length * 0.50, width * 0.89),
            (length * 0.39, width * 0.87),
            (-length * 0.40, width * 0.72),
        )
    )
    rings = [
        [
            (r * cos(tau * i / sides), y, z + r * sin(tau * i / sides))
            for i in range(sides)
        ]
        for y, r in profile
    ]
    mesh.face(rings[0], material)
    mesh.face(rings[-1][::-1], interior)
    for level, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face(
                [a[j], a[i], b[i], b[j]],
                material if level < len(rings) - 3 else interior,
            )


def litter(mesh, x, y, colors):
    for i, (sx, sy) in enumerate(
        (
            (-0.21, 0.06),
            (-0.14, -0.09),
            (-0.045, 0.059),
            (0.038, -0.032),
            (0.101, 0.107),
            (0.19, -0.038),
            (0.226, 0.093),
            (-0.264, 0.120),
            (0.083, 0.192),
        )
    ):
        radius = 0.043 + 0.009 * (i % 3)
        mesh.box(
            x + sx - radius * 0.60,
            x + sx + radius * 0.65,
            y + sy - radius * 0.72,
            y + sy + radius * 0.70,
            0,
            0.035,
            colors[(i + 2) % len(colors)],
        )
        mesh.ellipsoid(
            x + sx,
            y + sy,
            0.029,
            0.075,
            0.060,
            0.036 + 0.012 * (i % 3),
            colors[i % len(colors)],
            7,
            3,
        )


def trash(mesh, name, props, m):
    i = int(name.rsplit("_", 1)[1])
    litter_colors = [m[k] for k in ("paper", "green", "dust", "red", "yellow")]
    if i == 0:
        can_shell(mesh, 0.292, 0.685, 0.303, m["steel"], m["dark"])
        mesh.box(-0.085, 0.084, -0.292, 0.232, 0, 0.041, m["steel"])
        litter(mesh, 0, 0.310, litter_colors)
        description = "Tipped galvanized bin with an open barrel, raised ridges and supported spilled rubbish."
    elif i == 1:
        litter(mesh, -0.027, 0.036, litter_colors)
        mesh.frustum(0.135, 0.097, 0, 0.262, 0.238, 0.049, m["steel"], 14)
        mesh.frustum(0.135, 0.097, 0.043, 0.235, 0.101, 0.063, m["steel"], 14)
        mesh.segment((0.091, 0.099, 0.097), (0.177, 0.099, 0.097), 0.016, m["dark"], 7)
        description = (
            "Detached round metal bin lid lying over individually modeled litter."
        )
    elif i == 2:
        litter(mesh, -0.016, 0.056, litter_colors)
        mesh.box(-0.418, -0.368, -0.261, 0.212, 0.012, 0.357, m["green"])
        mesh.box(-0.395, -0.358, -0.049, 0.009, 0, 0.074, m["dark"])
        description = "Detached green bin panel with a separate spread of discarded bottles and cartons."
    else:
        mesh.box(-0.320, 0.318, -0.331, 0.290, 0, 0.063, m["green"])
        mesh.box(-0.317, -0.249, -0.325, 0.293, 0.038, 0.541, m["green"])
        mesh.box(0.251, 0.322, -0.325, 0.296, 0.041, 0.535, m["green"])
        mesh.box(-0.292, 0.294, -0.318, 0.306, 0.496, 0.564, m["green"])
        mesh.box(-0.276, 0.274, -0.330, -0.259, 0.051, 0.534, m["green"])
        for x in (-0.225, 0.226):
            mesh.frustum(x, -0.254, 0.551, 0.058, 0.051, 0.061, m["dark"], 9)
        litter(mesh, -0.022, 0.281, litter_colors)
        description = "Green tipped plastic bin with a real opening, projecting wheels and separated spill debris."
    if i <= 1:
        mesh = mesh.transformed(-90)
    return mesh, description


def fence(mesh, props, m):
    x0, x1, y0, y1 = -0.381, 1.380, -0.419, 1.424
    for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        mesh.box(x - 0.060, x + 0.058, y - 0.066, y + 0.062, 0, 0.122, m["dust"])
    for y in (y0, y1):
        mesh.box(x0 - 0.027, x1 + 0.025, y - 0.027, y + 0.027, 0.076, 0.151, m["steel"])
    for x in (x0, x1):
        mesh.box(x - 0.027, x + 0.028, y0 - 0.011, y1 + 0.010, 0.088, 0.149, m["steel"])
    for n in range(23):
        x = x0 + 0.039 + (x1 - x0 - 0.064) * n / 22
        mesh.segment(
            (x, y0 + 0.011, 0.118), (x, y1 - 0.010, 0.118), 0.0075, m["steel"], 5
        )
    for n in range(12):
        y = y0 + 0.042 + (y1 - y0 - 0.078) * n / 11
        mesh.segment(
            (x0 + 0.010, y, 0.115), (x1 - 0.009, y, 0.115), 0.008, m["steel"], 5
        )
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    grid = ((0, 0), (0, 1), (1, 0), (1, 1))
    return partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=grid))


def chair(mesh, m):
    plastic = m["paper"]
    for x in (-0.226, 0.230):
        mesh.segment((x, -0.207, 0), (x, -0.176, 0.633), 0.034, plastic, 8)
        mesh.segment((x, 0.229, 0), (x, 0.200, 0.534), 0.037, plastic, 8)
        mesh.segment((x, 0.205, 0.493), (x, 0.187, 0.721), 0.028, plastic, 8)
        mesh.segment((x, 0.187, 0.707), (x, -0.213, 0.754), 0.035, plastic, 8)
        mesh.segment((x, -0.192, 0.574), (x, -0.259, 1.084), 0.044, plastic, 8)
    mesh.box(-0.255, 0.259, -0.200, 0.244, 0.425, 0.558, plastic)
    for n in range(5):
        z = 0.634 + 0.092 * n
        mesh.box(
            -0.241, 0.251, -0.237 - 0.018 * n, -0.182 - 0.018 * n, z, z + 0.037, plastic
        )
    mesh.segment((-0.229, -0.262, 1.074), (0.229, -0.262, 1.074), 0.044, plastic, 8)
    leaned = Mesh()
    for pts, k, uv in mesh.faces:
        turned = [(0.438 * x + 0.899 * z, y, -0.899 * x + 0.438 * z) for x, y, z in pts]
        leaned.face(turned, k, uv)
    base = min(z for ps, _, _ in leaned.faces for _, _, z in ps)
    moved = leaned.transformed(dx=-0.432, dz=-base + 0.003)
    low = min((p for pts, _, _ in moved.faces for p in pts), key=lambda p: p[2])
    moved.box(
        low[0] - 0.050,
        low[0] + 0.058,
        low[1] - 0.051,
        low[1] + 0.040,
        0,
        0.035,
        plastic,
    )
    return moved


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "melos_tiles_for_miles_pack" or not name.startswith(
        "melos_tiles_junk_01_"
    ):
        return None
    color = {
        "steel": (123, 132, 129),
        "dark": (50, 52, 41),
        "dust": (127, 111, 84),
        "paper": (191, 193, 177),
        "green": (58, 95, 51),
        "red": (151, 74, 50),
        "yellow": (168, 140, 67),
    }
    m = {
        k: store(images, "melos_debris_" + k, Image.new("RGBA", (1, 1), (*p, 255)))
        for k, p in color.items()
    }
    mesh = Mesh()
    label = props["CustomName"]
    if "Trash Bin" in label:
        mesh, description = trash(mesh, name, props, m)
    elif "Fence" in label:
        mesh = fence(mesh, props, m)
        description = "Collapsed construction fence with real intersecting lattice and grounded mounting blocks."
    elif "Chair" in label:
        mesh = chair(mesh, m)
        description = "Fallen molded patio chair with open slats, bent arms and actual floor contact."
    else:
        paint = store(images, "melos_fallen_frame_ink", image)
        for group in connected_edges(image):
            add_panel(
                mesh,
                [group],
                name,
                values,
                "S",
                -0.449,
                -0.5,
                paint,
                m["dust"],
                image.size,
            )
        return (
            add_relief(mesh, "S", True),
            "Framed portrait on the floor with fitted depth and the original image and stains.",
        )
    if "Fence" not in label:
        px = [c[:3] for c in image.getdata() if c[3] > 160]
        tint = tuple(round(median(c[j] for c in px)) for j in range(3))
        art = Image.new("RGBA", (128, 256), (*tint, 255))
        art.alpha_composite(image, (values[4], values[5]))
        texture = store(images, "melos_debris_source", art)
        mesh = project_front(
            mesh, texture, {m["dark"], m["red"], m["green"], m["paper"], m["yellow"]}
        )
    return mesh, description
