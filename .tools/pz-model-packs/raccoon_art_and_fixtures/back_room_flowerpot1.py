"""Fluted floor planter with an open soil bed and curved, supported leaves."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAME = "shisan_rpd7_70"
PREFIX = "back_room_flowerpot1_"
VALUES = (784, 453, 34, 102, 74, 137, 128, 256)
PROPS = {
    "CustomName": "flowerpot1",
    "GroupName": "back room",
    "IsMoveAble": "",
    "PickUpWeight": "50",
}
K = 78.383666
CENTER = (0.422, 0.0)
SIDES = 24

LEAVES = (
    {
        "name": "outer_left",
        "path": (
            (15, 42, 0.76),
            (11, 35, 0.87),
            (7, 27, 0.98),
            (3, 19, 1.08),
            (1, 14, 1.13),
        ),
        "widths": (1.2, 3.0, 3.8, 3.0, 0.7),
    },
    {
        "name": "inner_left",
        "path": (
            (16, 42, 0.76),
            (14, 34, 0.87),
            (12, 25, 1.00),
            (10, 17, 1.12),
            (8, 10, 1.22),
        ),
        "widths": (1.5, 3.5, 4.5, 3.0, 0.8),
    },
    {
        "name": "tall_center",
        "path": (
            (17, 42, 0.76),
            (19, 33, 0.88),
            (22, 24, 1.02),
            (24, 14, 1.16),
            (26, 5, 1.28),
            (27, 1, 1.31),
        ),
        "widths": (1.3, 3.0, 4.0, 3.0, 1.8, 0.5),
    },
    {
        "name": "inner_right",
        "path": (
            (18, 42, 0.76),
            (20, 34, 0.88),
            (23, 26, 1.01),
            (25, 17, 1.14),
            (27, 8, 1.23),
        ),
        "widths": (1.5, 3.5, 4.5, 3.2, 0.8),
    },
    {
        "name": "outer_right",
        "path": (
            (19, 42, 0.76),
            (23, 35, 0.86),
            (27, 28, 0.97),
            (30, 21, 1.08),
            (32, 15, 1.14),
        ),
        "widths": (1.2, 3.2, 4.2, 3.2, 0.7),
    },
)


def _rgb(image, x, y):
    return image.getpixel(
        (max(0, min(image.width - 1, x)), max(0, min(image.height - 1, y)))
    )


def finish_material(source, images):
    key = PREFIX + "sampled_fluted_brown_finish"
    if key not in images:
        crop = source.crop((3, 49, 31, 86)).convert("RGBA")
        matte = Image.new("RGBA", crop.size, (45, 24, 14, 255))
        matte.alpha_composite(crop)
        images[key] = matte.resize((32, 64), Image.Resampling.BICUBIC)
    return key


def edge_material(source, images):
    key = PREFIX + "sampled_base_and_rim_edges"
    if key not in images:
        samples = [
            _rgb(source, x, y)[:3]
            for y in range(36, 101)
            for x in range(2, 32)
            if _rgb(source, x, y)[3] >= 210
            and _rgb(source, x, y)[0] > _rgb(source, x, y)[1] * 1.15
        ]
        rgb = tuple(round(median([p[i] for p in samples])) for i in range(3))
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def soil_material(source, images):
    key = PREFIX + "sampled_visible_soil"
    if key not in images:
        crop = source.crop((8, 39, 26, 47)).convert("RGBA")
        base = Image.new("RGBA", crop.size, (43, 37, 25, 255))
        base.alpha_composite(crop)
        images[key] = base.resize((32, 16), Image.Resampling.BICUBIC)
    return key


def leaf_back_material(source, images):
    key = PREFIX + "sampled_leaf_back"
    if key not in images:
        samples = [
            _rgb(source, x, y)[:3]
            for y in range(source.height)
            for x in range(source.width)
            if _rgb(source, x, y)[3] >= 100
            and _rgb(source, x, y)[1] > _rgb(source, x, y)[0] * 1.10
        ]
        rgb = tuple(round(median([p[i] for p in samples])) for i in range(3))
        images[key] = Image.new("RGBA", (16, 32), rgb + (255,))
    return key


def uv_source(px, py, size):
    return (
        min(1.0, max(0.0, (px - 0.5) / max(1, size[0] - 1))),
        min(1.0, max(0.0, (py - 0.5) / max(1, size[1] - 1))),
    )


def screen_uv(point, values, size):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return uv_source(u - values[4], v - values[5], size)


def world_from_source(px, py, z, values, depth=0.0):
    u = values[4] + px
    v = values[5] + py
    a = (u - 64) / 64
    b = (v - 224 + K * z) / 32
    x = (a + b) * 0.5
    y = (b - a) * 0.5
    # Depth follows the original viewing ray and keeps the observed pixel fixed.
    return (x + depth, y + depth, z + 0.817 * depth)


def ring_points(radius, z, flute=0.0, phase=0.0, sides=SIDES):
    pts = []
    for i in range(sides):
        theta = math.tau * i / sides
        r = radius + flute * math.cos(10 * theta + phase)
        pts.append(
            (CENTER[0] + r * math.cos(theta), CENTER[1] + r * math.sin(theta), z)
        )
    return pts


def face_area_normal(points):
    a, b, c = points[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    if length < 1e-12:
        raise ValueError("degenerate planter face")
    return tuple(q / length for q in n)


def lathe_face(mesh, points, material, uv, source_mat, source, values):
    tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    face_area_normal(points)
    if material == source_mat:
        mesh.face(points, material, [screen_uv(p, values, source.size) for p in points])
    else:
        mesh.face(points, material, uv)


def add_outer_planter(mesh, source, values, source_mat, wood, edge):
    # The foot, fluted shaft, neck and lip are one continuous closed outer shell.
    profiles = (
        (0.00, 0.060, 0.0),
        (0.025, 0.120, 0.0),
        (0.060, 0.175, 0.0),
        (0.085, 0.190, 0.0),
        (0.125, 0.160, 0.0),
        (0.160, 0.151, 0.002),
        (0.180, 0.145, 0.008),
        (0.670, 0.142, 0.008),
        (0.715, 0.157, 0.005),
        (0.742, 0.178, 0.0),
        (0.775, 0.193, 0.0),
        (0.810, 0.188, 0.0),
    )
    rings = [ring_points(radius, z, flute) for z, radius, flute in profiles]
    for ri in range(len(rings) - 1):
        zmid = (profiles[ri][0] + profiles[ri + 1][0]) * 0.5
        for i in range(SIDES):
            j = (i + 1) % SIDES
            points = [rings[ri][i], rings[ri][j], rings[ri + 1][j], rings[ri + 1][i]]
            normal = face_area_normal(points)
            source_visible = (
                normal[1] > 0.30
                and 35
                < (224 + 32 * (CENTER[0] + CENTER[1]) - K * zmid - values[5])
                < 101
            )
            material = (
                source_mat
                if source_visible
                else (edge if zmid < 0.14 or zmid > 0.70 else wood)
            )
            uv = [
                (i / SIDES, ri / (len(rings) - 1)),
                ((i + 1) / SIDES, ri / (len(rings) - 1)),
                ((i + 1) / SIDES, (ri + 1) / (len(rings) - 1)),
                (i / SIDES, (ri + 1) / (len(rings) - 1)),
            ]
            lathe_face(mesh, points, material, uv, source_mat, source, values)
    bottom = rings[0]
    mesh.face(
        list(reversed(bottom)), edge, [(i / SIDES, 0) for i in reversed(range(SIDES))]
    )

    # The raised rim surrounds a real aperture. Its inner wall descends to the
    # planter floor instead of closing the opening with a painted top panel.
    outer = rings[-1]
    inner_top = ring_points(0.126, 0.810)
    inner_bottom = ring_points(0.118, 0.720)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        top = [outer[i], outer[j], inner_top[j], inner_top[i]]
        mesh.face(top, source_mat, [screen_uv(p, values, source.size) for p in top])
        wall = [inner_top[i], inner_top[j], inner_bottom[j], inner_bottom[i]]
        mesh.face(
            wall, edge, [(i / SIDES, 1), (j / SIDES, 1), (j / SIDES, 0), (i / SIDES, 0)]
        )
    mesh.face(inner_bottom, edge, [(i / SIDES, 0.5) for i in range(SIDES)])


def add_soil(mesh, source, values, soil):
    bottom = ring_points(0.121, 0.714)
    top = ring_points(0.116, 0.752)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        quad = [bottom[i], bottom[j], top[j], top[i]]
        mesh.face(
            quad, soil, [(i / SIDES, 0), (j / SIDES, 0), (j / SIDES, 1), (i / SIDES, 1)]
        )
    mesh.face(top, soil, [screen_uv(p, values, source.size) for p in top])
    mesh.face(
        list(reversed(bottom)), soil, [(i / SIDES, 0) for i in reversed(range(SIDES))]
    )


def add_foliage(mesh, source, values, source_mat, leaf_mat):
    for index, leaf in enumerate(LEAVES):
        rows = []
        for i, ((px, py, z), width) in enumerate(zip(leaf["path"], leaf["widths"])):
            if i == 0:
                center = (
                    CENTER[0] + (index - 2) * 0.017,
                    (index % 2) * 0.022,
                    0.738 + index * 0.0006,
                )
            else:
                center = world_from_source(px, py, z, values, 0.012 * math.sin(i * 0.8))
            x, y, z = center
            w = width / (2 * 128)
            rows.append(
                [
                    (x + w, y - w, z),
                    (x + 0.005, y + 0.005, z + 0.002),
                    (x - w, y + w, z),
                    (x - 0.004, y - 0.004, z - 0.002),
                ]
            )
        mesh.face(rows[0][::-1], leaf_mat)
        for lo, hi in zip(rows, rows[1:]):
            for i in range(4):
                j = (i + 1) % 4
                points = [lo[i], lo[j], hi[j], hi[i]]
                uv = [screen_uv(p, values, source.size) for p in points]
                mesh.face(points, source_mat if i < 2 else leaf_mat, uv)
        mesh.face(rows[-1], leaf_mat)


def build(source, values, images):
    source_mat = PREFIX + NAME + "_original_front"
    if source_mat not in images:
        image = Image.new("RGBA", source.size, (82, 90, 55, 255))
        image.alpha_composite(source)
        images[source_mat] = image
    wood = finish_material(source, images)
    edge = edge_material(source, images)
    soil = soil_material(source, images)
    leaf_back = leaf_back_material(source, images)
    mesh = Mesh()
    add_outer_planter(mesh, source, values, source_mat, wood, edge)
    add_soil(mesh, source, values, soil)
    add_foliage(mesh, source, values, source_mat, leaf_back)
    mesh.smooth([wood, source_mat])
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    art = source_art or {NAME: (values, image)}
    source_values, source = art[NAME]
    if tuple(values) != VALUES or source_values != values or props != PROPS:
        raise ValueError("Flowerpot source properties, values or offsets changed")
    return build(
        source.convert("RGBA"), values, images
    ), "fluted brown planter with open soil bed and five curved planted leaves"
