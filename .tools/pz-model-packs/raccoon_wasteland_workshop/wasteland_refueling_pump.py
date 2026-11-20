"""Finite two-cell red refueling pump with a rounded canopy, dispenser and hoses."""

import math
from pathlib import Path
import sys
from PIL import Image

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
from mesh_clip import partition
from model_geometry import Mesh

NAMES = {f"shisan_wasteland_{i}" for i in range(104, 108)}
PREFIX = "wasteland_refueling_pump_"
CAMERA = (0.612372436, 0.612372436, 0.5)
K = 78.383666
META = {
    "shisan_wasteland_104": ("S", (0, 0)),
    "shisan_wasteland_105": ("S", (1, 0)),
    "shisan_wasteland_106": ("E", (0, 1)),
    "shisan_wasteland_107": ("E", (0, 0)),
}


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return key


def _box(m, b, mat):
    x0, x1, y0, y1, z0, z1 = b
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        raise ValueError("Invalid pump part bounds")
    m.box(x0, x1, y0, y1, z0, z1, mat)


def _rod(m, a, b, r, mat, sides=8):
    m.segment(a, b, r, mat, sides)


def _rounded_slab(m, x0, x1, y0, y1, z0, z1, r, mat, steps=3):
    pts = []
    for cx, cy, start in (
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, 90),
        (x0 + r, y0 + r, 180),
        (x1 - r, y0 + r, 270),
    ):
        for j in range(steps + 1):
            a = math.radians(start + j * 90 / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    # The points are CCW and convex, so a simple fan cap has no concave wedges.
    lower = [(x, y, z0) for x, y in pts]
    upper = [(x, y, z1) for x, y in pts]
    m.face(lower[::-1], mat)
    m.face(upper, mat)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        m.face([lower[i], lower[j], upper[j], upper[i]], mat)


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


def _source_texture(images, source_art, name, values):
    key = PREFIX + "source_" + name
    if key not in images:
        canvas = Image.new("RGBA", (values[6], values[7]), (115, 103, 82, 255))
        _, im = source_art[name]
        canvas.alpha_composite(im, (values[4], values[5]))
        images[key] = canvas
    return key


def _project_faces(mesh, texture):
    for i, (points, mat, uv) in enumerate(mesh.faces):
        n = _normal(points)
        length = math.sqrt(_dot(n, n))
        if length < 1e-12:
            raise ValueError("Degenerate refueling pump surface")
        if _dot(tuple(v / length for v in n), CAMERA) <= 0.035:
            continue
        coords = []
        for x, y, z in points:
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - K * z
            if not (0.5 <= sx <= 127.5 and 0.5 <= sy <= 255.5):
                break
            coords.append(((sx - 0.5) / 127, (sy - 0.5) / 255))
        if len(coords) == len(points):
            mesh.faces[i] = (points, texture, coords)


def _tube_path(m, points, r, mat):
    for a, b in zip(points, points[1:]):
        _rod(m, a, b, r, mat, 8)


def _nozzle(m, x, y, z, red, iron, silver):
    # Grip, angled trigger body, steel spout and end collar make a finite nozzle.
    _rod(m, (x, y, z), (x, y, z + 0.15), 0.028, red, 8)
    _rod(m, (x, y, z + 0.08), (x - 0.045, y, z + 0.15), 0.027, iron, 8)
    _rod(m, (x - 0.045, y, z + 0.15), (x - 0.14, y, z + 0.22), 0.016, silver, 8)
    _rod(m, (x - 0.14, y, z + 0.22), (x - 0.16, y, z + 0.235), 0.012, iron, 8)
    _rod(m, (x - 0.015, y, z + 0.06), (x + 0.035, y, z + 0.10), 0.010, iron, 6)


def _world_mesh(images):
    red = _mat(images, "pump_red", (164, 30, 35))
    darkred = _mat(images, "shadow_red", (103, 25, 27))
    gray = _mat(images, "weathered_gray", (118, 116, 106))
    iron = _mat(images, "black_iron", (34, 34, 33))
    screen = _mat(images, "glass_screen", (14, 22, 25))
    silver = _mat(images, "worn_aluminum", (147, 145, 132))
    white = _mat(images, "stripe", (207, 204, 186))
    yellow = _mat(images, "yellow_button", (191, 165, 48))
    blue = _mat(images, "blue_button", (48, 93, 126))
    green = _mat(images, "green_button", (52, 118, 65))
    m = Mesh()
    # Grounded central cabinet and the red/gray folded outer shell.
    _box(m, (-0.30, 1.30, -0.31, 0.31, 0.035, 1.92), darkred)
    _box(m, (-0.27, 1.27, -0.325, 0.325, 0.07, 1.83), gray)
    _box(m, (-0.30, 1.30, -0.35, 0.35, 0.08, 0.38), red)
    # Raised red front wings frame the gray service panels.
    for x0, x1 in ((-0.30, 0.08), (0.92, 1.30)):
        _box(m, (x0, x1, 0.318, 0.36, 0.30, 1.88), red)
        _box(m, (x0, x1, -0.36, -0.318, 0.30, 1.88), red)
    # Face plate, meter frame, digital display, readout and tactile controls.
    _box(m, (0.16, 0.84, 0.319, 0.395, 0.56, 1.72), iron)
    _box(m, (0.20, 0.80, 0.390, 0.425, 0.61, 1.67), gray)
    _box(m, (0.28, 0.72, 0.420, 0.445, 1.30, 1.55), iron)
    _box(m, (0.31, 0.69, 0.441, 0.46, 1.35, 1.51), screen)
    _box(m, (0.25, 0.75, 0.420, 0.446, 1.59, 1.67), iron)
    _box(m, (0.29, 0.71, 0.441, 0.46, 1.615, 1.645), silver)
    for i, mat in enumerate((yellow, blue, green)):
        x = 0.34 + i * 0.16
        _rod(m, (x, 0.418, 0.76), (x, 0.479, 0.76), 0.035, mat, 10)
    # Small meter keys and display frame trim.
    for i in range(4):
        x = 0.29 + i * 0.14
        _box(m, (x, x + 0.08, 0.422, 0.465, 1.16, 1.21), iron)
    _box(m, (0.13, 0.87, 0.317, 0.405, 1.75, 1.83), iron)
    _box(m, (0.17, 0.83, 0.401, 0.425, 1.78, 1.81), silver)

    # The canopy is a rounded oblong fascia with a raised red inset top and stripe.
    _rounded_slab(m, -0.51, 1.51, -0.46, 0.46, 2.23, 2.48, 0.23, darkred, 4)
    _rounded_slab(m, -0.52, 1.52, -0.47, 0.47, 2.34, 2.43, 0.235, red, 4)
    _rounded_slab(m, -0.37, 1.37, -0.32, 0.32, 2.475, 2.515, 0.18, red, 4)
    # Silver lettering stripe crosses the curved fascia; it remains supported by the rim.
    _box(m, (-0.34, 1.34, 0.445, 0.474, 2.34, 2.385), white)
    _box(m, (-0.34, 1.34, -0.474, -0.445, 2.34, 2.385), white)
    _box(m, (1.485, 1.515, -0.20, 0.20, 2.34, 2.385), white)
    _box(m, (-0.515, -0.485, -0.20, 0.20, 2.34, 2.385), white)
    # Distinct dark end caps and the canopy support posts join the pump body.
    _rounded_slab(m, -0.25, 0.12, -0.23, 0.23, 2.509, 2.59, 0.055, iron, 2)
    _rounded_slab(m, 0.88, 1.25, -0.23, 0.23, 2.509, 2.59, 0.055, iron, 2)
    for x in (-0.27, 1.27):
        for y in (-0.28, 0.28):
            _box(m, (x - 0.035, x + 0.035, y - 0.035, y + 0.035, 1.86, 2.29), silver)

    # Two hanging hoses are curved chains of closed tube segments anchored to shell fittings.
    for side in (-1, 1):
        x = -0.24 if side < 0 else 1.24
        y = 0.38
        start = (x, y, 1.78)
        path = [
            start,
            (x + side * 0.06, y + 0.02, 1.67),
            (x + side * 0.08, y + 0.04, 1.40),
            (x + side * 0.10, y + 0.05, 1.02),
            (x + side * 0.12, y + 0.06, 0.68),
            (x + side * 0.08, y + 0.065, 0.48),
            (x, y + 0.065, 0.42),
            (x - side * 0.04, y + 0.065, 0.52),
            (x, y + 0.06, 0.80),
        ]
        _tube_path(m, path, 0.018, iron)
        _box(m, (x - 0.075, x + 0.075, y - 0.035, y + 0.062, 0.74, 1.12), iron)
        _nozzle(m, x, y + 0.07, 0.77, red, iron, silver)
        _box(m, (x - 0.04, x + 0.04, 0.29, 0.42, 1.70, 1.82), silver)

    # Lower body face and side panels carry physical seams beneath their artwork.
    _box(m, (-0.27, 1.27, 0.343, 0.39, 0.12, 0.48), darkred)
    _box(m, (-0.27, 1.27, -0.39, -0.343, 0.12, 0.48), darkred)
    for x in (-0.26, 1.26):
        _box(m, (x - 0.025, x + 0.025, -0.30, 0.30, 0.09, 1.90), silver)
        _box(m, (x - 0.04, x + 0.04, -0.33, 0.33, 0.0, 0.12), iron)
    # Source pixel projections show the chassis and canopy are shallower/narrower
    # than a full two-square by one-square bounding box.
    for i, (points, material, uv) in enumerate(m.faces):
        m.faces[i] = (
            [(0.5 + (x - 0.5) * 0.85, y * 0.70, z) for x, y, z in points],
            material,
            uv,
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Refueling pump requires all audited source sections")
    facing, grid = META[name]
    actual = (
        props.get("Facing"),
        tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))),
    )
    if actual != (facing, grid):
        raise ValueError("Pump source facing/grid changed")
    if props.get("fuelAmount") != "1000" or props.get("PickUpTool") != "Crowbar":
        raise ValueError("Pump source properties changed")
    mesh = _world_mesh(images)
    if facing == "E":
        mesh = mesh.transformed(dx=-1).transformed(270)
    gx, gy = grid
    local = mesh.transformed(dx=-gx, dy=-gy)
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    section = partition(local, p)
    key = PREFIX + "source_" + name
    if key not in images:
        canvas = Image.new("RGBA", (values[6], values[7]), (89, 82, 72, 255))
        _, art = source_art[name]
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    _project_faces(section, key)
    return (
        section,
        "Two-cell rounded-canopy red fuel pump with metered dispenser, supported posts, twin nozzle hoses and floor-bearing cabinet",
    )
