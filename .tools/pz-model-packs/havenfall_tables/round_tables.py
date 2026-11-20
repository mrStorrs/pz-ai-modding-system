"""Round wooden HavenFall pedestal tables with source-shaped break edges."""

import math

from PIL import Image

from cathaya_emoji_panic import polygon_area, triangulate
from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {f"HavenFall-tables-01_{i}" for i in (0, 8, 11, 12)}
TOP = "havenfall_round_table_planks"
FRAME = "havenfall_round_table_frame"
HEIGHT = 0.712
CENTER = (-0.019, 0.015)
K = 78.383666


def ring(radius, points=40):
    return [
        (
            CENTER[0] + radius * math.cos(i * math.tau / points),
            CENTER[1] + radius * math.sin(i * math.tau / points),
        )
        for i in range(points)
    ]


def screen(point):
    x, y = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * HEIGHT


def world(u, v):
    delta = (u - 64) / 64
    total = (v - 224 + K * HEIGHT) / 32
    return (total + delta) / 2, (total - delta) / 2


def insert_break(outline, trace):
    pixels = [screen(point) for point in outline]
    start, end = [
        min(range(len(pixels)), key=lambda i: math.dist(pixels[i], p))
        for p in (trace[0], trace[-1])
    ]
    rotated = outline[start:] + outline[:start]
    cut = (end - start) % len(outline)
    if not 0 < cut < len(outline) / 2:
        raise ValueError("Broken tabletop edge selected the wrong side of the circle")
    return [rotated[0], *[world(*p) for p in trace[1:-1]], *rotated[cut:]]


BREAKS = {
    8: ((107, 173), (99, 176), (90, 175), (79, 174), (90, 178), (102, 181), (106, 183)),
    11: (
        (62, 197),
        (61, 191),
        (58, 185),
        (62, 182),
        (54, 177),
        (48, 173),
        (40, 169),
        (29, 172),
        (23, 168),
        (18, 161),
    ),
    12: ((20, 180), (28, 181), (38, 177), (49, 173), (37, 174), (26, 176), (20, 174)),
}


def slab(mesh, outline, height, thickness, material, grade=lambda x, y: 0):
    if polygon_area(outline) < 0:
        outline.reverse()
    triangles = triangulate(outline)
    bottom = [(x, y, height - thickness + grade(x, y)) for x, y in outline]
    top = [(x, y, height + grade(x, y)) for x, y in outline]
    for ids in triangles:
        mesh.face([top[i] for i in ids], material)
        mesh.face([bottom[i] for i in reversed(ids)], material)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def foot(mesh, degrees, stretch):
    theta = math.radians(degrees)
    c, s = math.cos(theta), math.sin(theta)
    outline = [
        (-0.035, -0.031),
        (0.211, -0.030),
        (0.286, -0.020),
        (0.295, 0.016),
        (0.272, 0.029),
        (0.063, 0.033),
        (-0.035, 0.031),
    ]
    world_points = [
        (CENTER[0] + stretch * x * c - y * s, CENTER[1] + stretch * x * s + y * c)
        for x, y in outline
    ]
    slab(mesh, world_points, 0.057, 0.057, FRAME)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    number = int(name.rsplit("_", 1)[1])
    mesh = Mesh()
    outline = ring(0.519)
    if number in BREAKS:
        outline = insert_break(outline, BREAKS[number])
    slab(mesh, outline, HEIGHT, 0.060, TOP)
    stem_radius = 0.051
    mesh.frustum(*CENTER, 0.021, stem_radius, 0.046, HEIGHT - 0.060, FRAME, 12)
    stance = (
        ((9, 0.94), (118, 0.76), (254, 0.86))
        if number != 12
        else (
            (73, 0.76),
            (173, 0.94),
            (278, 0.86),
        )
    )
    for angle, length in stance:
        foot(mesh, angle, length)
    if number == 11:
        # Recover the fallen plank's actual outline on a slightly raked plane.
        contour = (
            (18, 209),
            (27, 209),
            (35, 203),
            (47, 201),
            (56, 203),
            (68, 207),
            (64, 214),
            (54, 223),
            (44, 229),
            (35, 230),
            (24, 225),
            (19, 219),
        )
        height, pitch, roll = 0.14, 0.12, -0.06
        fragment = []
        for u, v in contour:
            difference = (u - 64) / 64
            total = (v - 224 + K * (height + (pitch - roll) * difference / 2)) / (
                32 - K * (pitch + roll) / 2
            )
            fragment.append(((total + difference) / 2, (total - difference) / 2))
        slab(mesh, fragment, height, 0.043, TOP, lambda x, y: pitch * x + roll * y)

    images[TOP] = Image.new("RGBA", (1, 1), (66, 53, 45, 255))
    images[FRAME] = Image.new("RGBA", (1, 1), (53, 41, 31, 255))
    paint_observed_faces(mesh, name, values, image, images)
    return (
        mesh,
        "Grounded three-foot wooden pedestal table with an exact source-specific finite plank edge",
    )
