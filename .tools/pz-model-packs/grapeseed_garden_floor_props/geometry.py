"""Measured Grapeseed stones, hoses, balls, sheet metal and discarded materials."""

import math

import numpy as np
from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from .ball_finish import ball_texture
from .hose import coiled_hose
from .brick_piles import brick_pile
from .offcuts import offcuts

OWNER = "42Grapeseed"
YARD = "location_garden_goods_01_"
GARDEN = "location_garden_goods_02_"
NAMES = (
    *(YARD + str(n) for n in range(56, 64)),
    *(GARDEN + str(n) for n in (36, 37, *range(40, 53))),
)
PREFIX = "grapeseed_garden_floor_"
K = 78.383666
FITS = {
    "location_garden_goods_01_56": (0.967, 1.115, 1.165, 0.0, 0.0, -0.05175, 0.05175),
    "location_garden_goods_01_57": (1.115, 0.992, 1.0, 0.0, 0.0, 0.02925, 0.01485),
    "location_garden_goods_01_58": (1.008, 1.05, 1.23, 0.0, 0.0, -0.03735, 0.0),
    "location_garden_goods_01_59": (1.18, 1.0, 1.23, 0.0, 0.0, 0.00675, 0.0225),
    "location_garden_goods_01_60": (1.197, 0.885, 1.115, 0.0, 0.0, 0.0, 0.0),
    "location_garden_goods_01_61": (1.115, 1.0, 1.0, 0.0, 0.016, 0.05175, 0.06615),
    "location_garden_goods_01_62": (
        1.008,
        1.115,
        1.065,
        0.008,
        0.008,
        -0.03735,
        0.1035,
    ),
    "location_garden_goods_01_63": (1.115, 1.0, 1.0, 0.0, 0.0, -0.02925, 0.0),

}
COLORS = {
    "stone": (146, 136, 118),
    "stone_dark": (115, 107, 100),
    "white": (194, 183, 160),
    "charcoal": (61, 58, 55),
    "rust": (136, 83, 66),
    "steel": (139, 137, 128),
    "copper": (146, 91, 59),
    "seam": (62, 49, 35),
    "wood": (151, 103, 63),
    "brick": (111, 76, 70),
    "green": (75, 99, 62),
    "black": (53, 54, 51),
}


def position(u, v, z=0):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def bounds(values, image):
    x0, y0, x1, y1 = (
        image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    )
    return (x0 + values[4], y0 + values[5], x1 + values[4], y1 + values[5])


def ring_shell(m, rows, keys):
    m.face(rows[0][::-1], PREFIX + keys[0])
    for row, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j]], PREFIX + keys[row])
            m.face([a[i], b[j], b[i]], PREFIX + keys[row])
    m.face(rows[-1], PREFIX + keys[-1])


def stone(n, box):
    u0, v0, u1, v1 = box
    r = (u1 - u0) / 188
    h = max(0.05, (v1 - v0 - r * 72) / K)
    x, y, _ = position((u0 + u1) / 2, v1 - r * 36)
    m = Mesh()
    rows = []
    for row, (height, rx, ry) in enumerate(
        ((0, 0.76, 0.78), (0.20, 1, 0.92), (0.64, 0.91, 0.82), (1.0, 0.46, 0.55))
    ):
        vertices = []
        for i in range(8):
            angle = (i * math.tau / 8) + 0.21 * (n % 4)
            bulge = 1 + 0.11 * math.sin(i * 3.29 + n * 0.64)
            offset = 0.09 * math.sin(i * 1.7 + n * 2.1) if row == 3 else 0
            vertices.append(
                (
                    x + r * rx * math.cos(angle) * bulge + row * 0.014 * math.sin(n),
                    y + r * ry * math.sin(angle) * bulge - row * 0.004,
                    h * (height + offset),
                )
            )
        rows.append(vertices)
    # Triangulate the irregular crown with a single supported peak.
    peak = (x + 3 * 0.014 * math.sin(n), y - 0.012, h * 1.047)
    ring_shell(m, rows[:-1], ("stone_dark", "stone", "stone"))
    m.faces.pop()
    a, b = rows[-2:]
    for i in range(8):
        j = (i + 1) % 8
        m.face([a[i], a[j], b[j]], PREFIX + "stone")
        m.face([a[i], b[j], b[i]], PREFIX + "stone")
        m.face([b[i], b[j], peak], PREFIX + "stone")
    return m


def finish_stone_reverse(mesh, name, values, image, images):
    box = image.getchannel("A").point(lambda alpha: 255 * (alpha >= 200)).getbbox()
    crop = image.crop(box)
    samples = [
        (x, y) for y in range(crop.height) for x in range(crop.width)
        if crop.getpixel((x, y))[3] >= 200
    ]
    field = Image.new("RGBA", crop.size)
    field.putdata([
        (*crop.getpixel(point)[:3], 255)
        for point in nearest_pixels(samples, *crop.size)
    ])
    key = name + "_mineral"
    images[key] = field
    depths = [x + y for points, _, _ in mesh.faces for x, y, _ in points]
    middle = (min(depths) + max(depths)) / 2
    for i, (points, material, _) in enumerate(mesh.faces):
        if material not in (PREFIX + "stone", PREFIX + "stone_dark"):
            if name != YARD + "63":
                continue
            # The back bevel stretches one cream pixel into bars across the pink rock.
            a, b, c = np.asarray(points[:3])
            normal = np.cross(b - a, c - a)
            if normal[0] + normal[1] >= 0 or normal @ (0.6124, 0.6124, 0.5) > 0.43 * np.linalg.norm(normal):
                continue
        uv = []
        for x, y, z in points:
            u = 64 + 64 * (x - y) - values[4] - box[0]
            v = 224 + 32 * (middle + abs(x + y - middle)) - K * z - values[5] - box[1]
            uv.append((min(1, max(0, (u - 0.5) / (crop.width - 1))),
                       min(1, max(0, (v - 0.5) / (crop.height - 1)))))
        mesh.faces[i] = points, key, uv


def ball(name, box, values, image, images):
    u0, v0, u1, v1 = box
    radius = (u1 - u0) / (128 * math.sqrt(2))
    x, y, _ = position((u0 + u1) / 2, (v0 + v1) / 2, radius)
    # Use the painted leather inside the rim, excluding the floor shadow.
    crop = image.crop((u0 - values[4], v0 - values[5], u1 - values[4], v1 - values[5]))
    images[name] = ball_texture(crop, name == GARDEN + "36")
    mesh = Mesh()
    segments, bands = 16, 8

    def vertex(i, j):
        latitude = math.pi * (j / bands - 0.5)
        angle = i * math.tau / segments
        nx, ny, nz = (
            math.cos(latitude) * math.cos(angle),
            math.cos(latitude) * math.sin(angle),
            math.sin(latitude),
        )
        return (
            (x + radius * nx, y + radius * ny, radius * (1 + nz)),
            (i / segments, j / bands),
            (nx, ny, nz),
        )

    for j in range(bands):
        for i in range(segments):
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if j == 0:
                corners.pop(1)
            elif j == bands - 1:
                corners.pop(2)
            pts, uv, normals = zip(*(vertex(k, t) for k, t in corners))
            mesh.face(pts, name, uv, normals)
    return mesh


def corrugated(name, n, values, image, images):
    west = n % 2 == 0
    bottom_span, top_span = ((11, 51), (0, 47)) if west else ((1, 50), (10, 52))
    opaque = [
        (x, y)
        for x in range(image.width)
        for y in range(image.height)
        if image.getpixel((x, y))[3] >= 128
    ]
    columns = {}
    for x, y in opaque:
        columns.setdefault(x, []).append(y)
    field = image.copy()
    field.putdata(
        [image.getpixel(p)[:3] + (255,) for p in nearest_pixels(opaque, *image.size)]
    )
    images[name] = field

    def edge(span, fraction, extreme):
        x = round(span[0] + (span[1] - span[0]) * fraction)
        return x + 0.5, extreme(columns[x]) + 0.5

    sections = []
    segments = 20
    for index in range(segments + 1):
        fraction = index / segments
        xb, yb = edge(bottom_span, fraction, max)
        xt, yt = edge(top_span, fraction, min)
        if index == 0:
            yt = 17.5 if west else 1.5
        elif not west and index == segments:
            yt = 24.5
        section = []
        for level in (0, 0.55, 1):
            bend = (-2 if west else 3) * math.sin(level * math.pi) * fraction**3
            u = xb + (xt - xb) * level + bend
            v = yb + (yt - yb) * level
            relief = 0.022 * math.sin(9 * math.pi * fraction)
            depth_sum = (values[5] + yb - 224) / 32 + level * 0.075 + relief
            difference = (u + values[4] - 64) / 64
            z = (224 + 32 * depth_sum - v - values[5]) / K if level else 0
            point = ((depth_sum + difference) / 2, (depth_sum - difference) / 2, z)
            tex = ((u - 0.5) / (image.width - 1), (v - 0.5) / (image.height - 1))
            section.append((point, tex))
        sections.append(section)

    mesh = Mesh()
    for i, (left, right) in enumerate(zip(sections, sections[1:])):
        for row in range(2):
            corners = (left[row], right[row], right[row + 1], left[row + 1])
            front, uv = zip(*corners)
            back = [(x - 0.009, y - 0.009, z) for x, y, z in front]
            mesh.face(front[::-1], name, uv[::-1])
            mesh.face(back, name, uv)
            edges = [(0, 1)] if row == 0 else [(2, 3)]
            if i == 0:
                edges.append((3, 0))
            if i + 1 == segments:
                edges.append((1, 2))
            for a, b in edges:
                mesh.face(
                    [front[a], front[b], back[b], back[a]],
                    name,
                    [uv[a], uv[b], uv[b], uv[a]],
                )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    for key, rgb in COLORS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    n = int(name.rsplit("_", 1)[1])
    box = bounds(values, image)
    if name.startswith(YARD):
        m = stone(n, box)
        label = "Individually fitted solid rock with original dashes and varied exposed facets"
    elif n in (36, 37):
        m = ball(name, box, values, image, images)
        label = "Grounded round garden ball with a patterned curved surface and original colors"
    elif n < 44:
        return (
            coiled_hose(name, n % 2 == 1, box, image, images, position),
            "Continuous round hose with source-sampled worn rubber along every coil",
        )
    elif n < 48:
        return (
            corrugated(name, n, values, image, images),
            "Leaning corrugated sheet with bent corners and continuous worn metal on both sides",
        )
    elif n < 51:
        return offcuts(name, n, values, image, images, position), "Measured offcut with original wear on the broad faces and exposed edges"
    else:
        return brick_pile(name, n, values, image, images, position), "Individually placed perforated bricks with kiln-dark bores and worn clay on every side"
    if name in FITS:
        sx, sy, sz, dx, dy, lean_x, lean_y = FITS[name]
        m.faces = [
            (
                [
                    (x * sx + dx + z * lean_x, y * sy + dy + z * lean_y, z * sz)
                    for x, y, z in ps
                ],
                key,
                uv,
            )
            for ps, key, uv in m.faces
        ]
    if name not in (GARDEN + "36", GARDEN + "37"):
        paint_observed_faces(m, name, values, image, images)
    if name.startswith(YARD):
        finish_stone_reverse(m, name, values, image, images)
    return m, label
