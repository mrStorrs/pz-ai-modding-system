"""Bounded faceted stone shaft with a carved capital, plinth and exposed rods."""

import math
from pathlib import Path

from PIL import Image

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
from model_geometry import Mesh

NAME = "shisan_wasteland_70"
PREFIX = "wasteland_stone_column_"
CAMERA = (0.612372436, 0.612372436, 0.5)
K = 78.383666


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return key


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _loft(mesh, levels, mat, sides=8, phase=math.pi / 8):
    rings = []
    for z, r in levels:
        rings.append(
            [
                (
                    r * math.cos(phase + i * math.tau / sides),
                    r * math.sin(phase + i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    mesh.face(list(reversed(rings[0])), mat)
    mesh.face(rings[-1], mat)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], mat)


def _rod(mesh, a, b, r, mat, sides=8):
    mesh.segment(a, b, r, mat, sides)


def _texture(source_art, values, images):
    key = PREFIX + "source_front"
    if key not in images:
        canvas = Image.new("RGBA", (values[6], values[7]), (117, 112, 98, 255))
        _, art = source_art[NAME]
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def _front_finish(mesh, key):
    for index, (points, mat, uv) in enumerate(mesh.faces):
        n = _normal(points)
        length = math.sqrt(_dot(n, n))
        if length < 1e-12:
            raise ValueError("Column has a degenerate face")
        if _dot(tuple(v / length for v in n), CAMERA) <= 0.04:
            continue
        coords = []
        for x, y, z in points:
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - K * z
            if not (0.5 <= sx <= 127.5 and 0.5 <= sy <= 255.5):
                break
            coords.append(((sx - 0.5) / 127, (sy - 0.5) / 255))
        if len(coords) == len(points):
            mesh.faces[index] = (points, key, coords)


def _column(images, source_art, values):
    stone = _mat(images, "weathered_limestone", (120, 115, 100))
    dark = _mat(images, "deep_weathering", (79, 72, 59))
    rusty = _mat(images, "iron_rebar", (56, 43, 34))
    m = Mesh()
    # A continuous 8-sided shaft, flared foot and compact stepped capital.
    _loft(
        m,
        [
            (0, 0.132),
            (0.035, 0.145),
            (0.085, 0.145),
            (0.13, 0.112),
            (0.18, 0.088),
            (0.24, 0.086),
            (1.11, 0.084),
            (1.16, 0.096),
            (1.21, 0.108),
        ],
        stone,
        8,
    )
    _loft(
        m,
        [
            (1.15, 0.102),
            (1.22, 0.117),
            (1.29, 0.139),
            (1.38, 0.143),
            (1.43, 0.127),
            (1.475, 0.104),
            (1.49, 0.095),
        ],
        stone,
        8,
    )
    # Subtle raised ribs repeat the shaft facets and meet both end collars.
    for i in range(8):
        a = math.pi / 8 + i * math.tau / 8
        x, y = 0.080 * math.cos(a), 0.080 * math.sin(a)
        _rod(m, (x, y, 0.20), (x, y, 1.17), 0.008, dark, 5)
    # Paired embedded stone volutes articulate the capital rather than a plain block.
    m.ellipsoid(-0.044, 0.025, 1.315, 0.035, 0.048, 0.047, stone, sides=10, rings=4)
    m.ellipsoid(0.028, 0.025, 1.345, 0.066, 0.055, 0.074, stone, sides=10, rings=4)
    _rod(m, (0.004, 0.078, 1.34), (0.052, 0.078, 1.34), 0.007, dark, 6)
    # Two source-visible dark iron/rebar prongs rise from within the capital.
    _rod(m, (-0.073, -0.020, 1.445), (-0.082, -0.025, 1.61), 0.010, rusty, 7)
    _rod(m, (0.020, -0.018, 1.445), (0.035, -0.020, 1.55), 0.009, rusty, 7)
    # Embedded foot bands and upper collar relief remain finite and joined.
    _loft(m, [(0.075, 0.146), (0.092, 0.151), (0.108, 0.145)], dark, 8)
    _loft(m, [(1.20, 0.111), (1.225, 0.121), (1.247, 0.124)], dark, 8)
    for i, (points, material, uv) in enumerate(m.faces):
        m.faces[i] = (
            [(x * 1.08, y * 1.08, z * 0.94) for x, y, z in points],
            material,
            uv,
        )
    _front_finish(m, _texture(source_art, values, images))
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("Stone column requires audited full source artwork")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError("Unexpected stone column canvas size")
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    _, art = source_art[NAME]
    full.alpha_composite(art, (values[4], values[5]))
    if full.getbbox() is None:
        raise ValueError("Stone column source canvas is empty")
    return (
        _column(images, source_art, values),
        "Single grounded faceted stone column with stepped base/capital, carved volutes and two embedded iron rods",
    )
