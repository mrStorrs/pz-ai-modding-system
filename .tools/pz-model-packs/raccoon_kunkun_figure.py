"""Posed yellow basketball chick collectible figure from inspected source art."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_3_69", "shisan_furniture_3_70"}
PREFIX = "kunkun_garage_kit_"


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def line(m, points, r, key, sides=6):
    for a, b in zip(points, points[1:]):
        m.segment(a, b, r, key, sides)


def hair_shell(m, key):
    sides = 24
    rows = []
    inside = []
    for j in range(8):
        ring = []
        inner = []
        for i in range(sides):
            t = i * math.tau / sides
            start = -0.55 + 1.0 * max(0, math.sin(t)) ** 4
            phi = start + (1.35 - start) * j / 7
            ring.append(
                (
                    0.43 * math.cos(phi) * math.cos(t),
                    0.35 * math.cos(phi) * math.sin(t) - 0.018,
                    1.31 + 0.37 * math.sin(phi),
                )
            )
            inner.append(
                (
                    0.408 * math.cos(phi) * math.cos(t),
                    0.328 * math.cos(phi) * math.sin(t) - 0.018,
                    1.31 + 0.35 * math.sin(phi),
                )
            )
        rows.append(ring)
        inside.append(inner)
    for rings, reverse in ((rows, False), (inside, True)):
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                ps = [a[i], a[j], b[j], b[i]]
                m.face(ps[::-1] if reverse else ps, key)
        for i in range(sides):
            j = (i + 1) % sides
            ps = [
                rings[-1][i],
                rings[-1][j],
                (0, -0.018, 1.68 if not reverse else 1.66),
            ]
            m.face(ps[::-1] if reverse else ps, key)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([rows[0][j], rows[0][i], inside[0][i], inside[0][j]], key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    yellow = material(images, "skin", (216, 201, 9))
    orange = material(images, "beak", (222, 132, 30))
    ball = material(images, "basketball", (211, 69, 14))
    seam = material(images, "ball_seams", (127, 43, 16))
    black = material(images, "jacket", (20, 23, 22))
    boot = material(images, "boots", (13, 17, 16))
    grey = material(images, "trousers", (133, 134, 119))
    hair = material(images, "hair", (164, 168, 165))
    part = material(images, "hair_groove", (139, 145, 141))
    white = material(images, "white", (220, 223, 212))
    pupil = material(images, "pupils", (10, 13, 11))
    collar = material(images, "collar", (40, 43, 37))
    m = Mesh()
    # Solid short legs and grounded rounded shoes carry the statue's weight.
    for x in (-0.16, 0.16):
        m.ellipsoid(x, 0.035, 0.09, 0.108, 0.145, 0.09, boot, 12, 6)
        m.segment((x, -0.01, 0.12), (x, -0.015, 0.42), 0.085, grey, 10)
    m.ellipsoid(0, -0.015, 0.43, 0.255, 0.19, 0.18, grey, 16, 6)
    m.ellipsoid(0, 0, 0.74, 0.30, 0.240, 0.293, black, 16, 8)
    m.torus(0, 0, 0.988, 0.213, 0.025, collar, 16, 4)
    # Black sleeves pose the left arm over the ball, right arm at its side.
    m.segment((-0.233, 0.002, 0.91), (-0.319, 0.092, 0.77), 0.083, black, 10)
    m.ellipsoid(-0.324, 0.106, 0.755, 0.085, 0.080, 0.100, black, 10, 6)
    m.segment((0.233, 0.002, 0.91), (0.305, 0.048, 0.68), 0.075, black, 10)
    m.ellipsoid(0.305, 0.053, 0.658, 0.073, 0.073, 0.093, black, 10, 6)
    # White jacket piping follows the curved front instead of flat stripes.
    for side in (-1, 1):
        points = [
            (side * 0.155, 0.128, 0.954),
            (side * 0.191, 0.166, 0.914),
            (side * 0.205, 0.195, 0.852),
            (side * 0.201, 0.210, 0.77),
            (side * 0.182, 0.203, 0.668),
            (side * 0.163, 0.175, 0.580),
        ]
        line(m, points, 0.012, white, 6)
    line(
        m,
        [
            (-0.20, 0.150, 0.565),
            (-0.10, 0.202, 0.558),
            (0, 0.214, 0.556),
            (0.10, 0.202, 0.558),
            (0.20, 0.150, 0.565),
        ],
        0.011,
        white,
        6,
    )
    m.ellipsoid(0, 0.219, 0.849, 0.028, 0.012, 0.046, white, 8, 4)
    # Large yellow chick head with protruding eyes and an orange flattened beak.
    m.faces = [
        ([(x * 1.14, y * 1.12, z * 0.78) for x, y, z in ps], mat, uv)
        for ps, mat, uv in m.faces
    ]
    head_start = len(m.faces)
    m.ellipsoid(0, 0.017, 1.221, 0.352, 0.294, 0.315, yellow, 16, 8)
    for x in (-0.124, 0.124):
        m.ellipsoid(x, 0.319, 1.29, 0.114, 0.069, 0.166, white, 12, 6)
        m.ellipsoid(x * 0.9, 0.384, 1.251, 0.031, 0.014, 0.038, pupil, 10, 6)
    m.ellipsoid(0, 0.349, 1.10, 0.144, 0.110, 0.074, orange, 16, 6)
    hair_shell(m, hair)
    # Centre-parted front locks are finite curved volumes covering the temples.
    for side in (-1, 1):
        lock = Mesh()
        lock.ellipsoid(side * 0.23, 0.226, 1.384, 0.121, 0.083, 0.262, hair, 12, 8)
        lock.faces = [
            ([(x + side * 0.35 * (1.41 - z), y, z) for x, y, z in ps], mat, uv)
            for ps, mat, uv in lock.faces
        ]
        m.add(lock)
    line(m, [(0, 0.241, 1.615), (0, 0.281, 1.555), (0, 0.310, 1.494)], 0.007, part, 5)
    m.faces[head_start:] = [
        (
            [(x * 1.10, y * 1.10, 1.25 + (z - 1.25) * 1.10 - 0.235) for x, y, z in ps],
            mat,
            uv,
        )
        for ps, mat, uv in m.faces[head_start:]
    ]
    # Held basketball has a true spherical body and finite curved seam strips.
    center = (-0.438, 0.160, 0.480)
    radius = 0.165
    m.ellipsoid(*center, radius, radius, radius, ball, 16, 8)
    for axis in range(3):
        points = []
        for i in range(17):
            t = i * math.tau / 16
            p = [0, 0, 0]
            p[(axis + 1) % 3] = (radius + 0.0015) * math.cos(t)
            p[(axis + 2) % 3] = (radius + 0.0015) * math.sin(t)
            points.append(tuple(center[j] + p[j] for j in range(3)))
        line(m, points, 0.0035, seam, 4)
    # The hand and ball intersect so the held prop is physically attached.
    m.ellipsoid(-0.393, 0.171, 0.610, 0.065, 0.071, 0.047, black, 10, 6)
    rotation = {"S": 0, "E": 270}[props["Facing"]]
    return (
        m.transformed(rotation),
        "Yellow chick basketball collectible in grey centre-parted bob, black piped jacket, grey trousers and black shoes",
    )
