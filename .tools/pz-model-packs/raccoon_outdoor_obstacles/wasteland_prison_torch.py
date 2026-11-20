"""Build the prison wall torch as an open iron basket on a stone fixture."""

import math
from PIL import Image

from model_geometry import Mesh

NAMES = {f"shisan_wasteland_{i}" for i in range(112, 116)}
PREFIX = "wasteland_prison_torch_"
CAMERA = (0.612372436, 0.612372436, 0.5)
K = 78.383666
META = {
    "shisan_wasteland_112": ("S", "N"),
    "shisan_wasteland_113": ("E", "W"),
    "shisan_wasteland_114": ("N", "E"),
    "shisan_wasteland_115": ("W", "S"),
}
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return key


def _box(m, b, mat):
    x0, x1, y0, y1, z0, z1 = b
    m.box(x0, x1, y0, y1, z0, z1, mat)


def _rod(m, a, b, r, mat, sides=8):
    m.segment(a, b, r, mat, sides)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _normal(p):
    a = tuple(p[1][i] - p[0][i] for i in range(3))
    b = tuple(p[2][i] - p[0][i] for i in range(3))
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _ring(m, cx, cy, z, r, tube, mat, n=16):
    pts = [
        (cx + r * math.cos(i * math.tau / n), cy + r * math.sin(i * math.tau / n), z)
        for i in range(n)
    ]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        _rod(m, a, b, tube, mat, 6)


def _source_texture(images, source_art, name, values):
    key = PREFIX + "source_" + name
    if key not in images:
        canvas = Image.new("RGBA", (values[6], values[7]), (105, 100, 87, 255))
        _, art = source_art[name]
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def _source_finish(mesh, key):
    for i, (points, mat, uv) in enumerate(mesh.faces):
        n = _normal(points)
        length = math.sqrt(_dot(n, n))
        if length < 1e-12:
            raise ValueError("Degenerate prison torch surface")
        if _dot(tuple(x / length for x in n), CAMERA) <= 0.035:
            continue
        coords = []
        for x, y, z in points:
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - K * z
            if not (0.5 <= sx <= 127.5 and 0.5 <= sy <= 255.5):
                break
            coords.append(((sx - 0.5) / 127, (sy - 0.5) / 255))
        if len(coords) == len(points):
            mesh.faces[i] = (points, key, coords)


def _canonical(images):
    stone = _mat(images, "weathered_stone", (127, 121, 105))
    iron = _mat(images, "wrought_iron", (104, 99, 86))
    dark = _mat(images, "basket_shadow", (34, 31, 27))
    fuel = _mat(images, "charred_wood", (57, 43, 32))
    m = Mesh()
    # The masonry shield bears the two forks and keeps the rear flush to its wall.
    _box(m, (-0.084, 0.084, -0.50, -0.428, 1.61, 1.99), stone)
    _box(m, (-0.076, 0.076, -0.437, -0.416, 1.634, 1.97), stone)
    cy = -0.24
    for x in (-0.052, 0.052):
        _rod(m, (x, -0.437, 1.67), (x, cy, 1.825), 0.019, iron, 8)
        _rod(m, (x, -0.438, 1.89), (x, cy - 0.125, 1.92), 0.015, iron, 8)
    m.frustum(0, cy, 1.786, 0.095, 0.104, 0.052, dark, 16)
    for z, r in ((1.827, 0.098), (1.94, 0.124), (2.073, 0.133), (2.163, 0.133)):
        m.torus(0, cy, z, r, 0.014, iron, sides=24, rings=6)
    for i in range(8):
        a = i * math.tau / 8
        u, v = math.cos(a), math.sin(a)
        _rod(
            m,
            (0.094 * u, cy + 0.094 * v, 1.814),
            (0.133 * u, cy + 0.133 * v, 2.167),
            0.011,
            iron,
            8,
        )
        if i % 2 == 0:
            _rod(
                m,
                (0.130 * u, cy + 0.130 * v, 2.153),
                (0.153 * u, cy + 0.153 * v, 2.314 + 0.012 * (i % 3)),
                0.011,
                iron,
                7,
            )
    _rod(m, (-0.044, cy - 0.018, 1.816), (-0.016, cy + 0.007, 2.008), 0.026, fuel, 8)
    _rod(m, (0.032, cy + 0.024, 1.816), (0.051, cy - 0.011, 1.987), 0.021, dark, 8)
    for x in (-0.059, 0.059):
        for z in (1.644, 1.954):
            _rod(m, (x, -0.424, z), (x, -0.403, z), 0.011, iron, 8)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Prison torch requires all four audited full source canvases")
    facing, wall = META[name]
    if props.get("Facing") != facing or props.get("MoveType") != "WallObject":
        raise ValueError("Torch facing/wall-object metadata changed")
    expected = {"S": "attachedN", "E": "attachedW", "N": "attachedE", "W": "attachedS"}[
        facing
    ]
    if expected not in props or props.get("LightRadius") != "6":
        raise ValueError("Torch attachment/light metadata changed")
    mesh = _canonical(images).transformed({"N": 0, "W": 270, "E": 90, "S": 180}[wall])
    return (
        mesh,
        "High wall-mounted wrought-iron fire basket on a stone shield with open rings, forged prongs, charred unlit fuel and a wall-contact bracket",
    )
