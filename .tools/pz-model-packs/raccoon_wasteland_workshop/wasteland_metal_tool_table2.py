"""Finite two-cell industrial workbench with source-visible tools and fixtures."""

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

NAMES = {f"shisan_wasteland_{i}" for i in range(108, 112)}
PREFIX = "wasteland_metal_tool_table2_"
CAMERA = (0.612372436, 0.612372436, 0.5)
K = 78.383666
META = {
    "shisan_wasteland_108": ("S", (0, 0)),
    "shisan_wasteland_109": ("S", (1, 0)),
    "shisan_wasteland_110": ("E", (0, 1)),
    "shisan_wasteland_111": ("E", (0, 0)),
}


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return key


def _box(m, bounds, mat):
    x0, x1, y0, y1, z0, z1 = bounds
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        raise ValueError("Invalid workbench box bounds")
    m.box(x0, x1, y0, y1, z0, z1, mat)


def _rod(m, a, b, r, mat, sides=8):
    m.segment(a, b, r, mat, sides)


def _extrude_xz(m, profile, y0, y1, mat):
    m.face([(x, y1, z) for x, z in profile[::-1]], mat)
    m.face([(x, y0, z) for x, z in profile], mat)
    for i, (x, z) in enumerate(profile):
        xx, zz = profile[(i + 1) % len(profile)]
        m.face([(x, y1, z), (xx, y1, zz), (xx, y0, zz), (x, y0, z)], mat)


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


def _face_uv(mesh, source):
    for index, (points, material, old_uv) in enumerate(mesh.faces):
        normal = _normal(points)
        length = math.sqrt(_dot(normal, normal))
        if length < 1e-12:
            raise ValueError("Degenerate workbench face")
        if _dot(tuple(v / length for v in normal), CAMERA) <= 0.035:
            continue
        uv = []
        valid = True
        for x, y, z in points:
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - K * z
            sx = min(127.5, max(0.5, sx))
            sy = min(255.5, max(0.5, sy))
            uv.append(((sx - 0.5) / 127, (sy - 0.5) / 255))
        if valid:
            mesh.faces[index] = (points, source, uv)


def _wheel(m, x, y, z, r, metal, dark):
    # Vertical abrasive wheel: closed cylinder, front hub and a raised outer lip.
    _rod(m, (x, y - 0.055, z), (x, y + 0.055, z), r, dark, 16)
    _rod(m, (x, y + 0.052, z), (x, y + 0.075, z), r * 0.86, metal, 16)
    _rod(m, (x, y + 0.075, z), (x, y + 0.092, z), r * 0.30, dark, 12)
    _rod(m, (x, y + 0.092, z), (x, y + 0.105, z), r * 0.18, metal, 10)


def _toolbox(m, x, y, z, w, d, h, metal, dark, accent):
    _box(m, (x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h * 0.72), dark)
    _box(
        m,
        (x - w * 0.53, x + w * 0.53, y - d * 0.53, y + d * 0.53, z + h * 0.72, z + h),
        metal,
    )
    _box(
        m,
        (
            x - 0.045,
            x + 0.045,
            y + d / 2 - 0.005,
            y + d / 2 + 0.018,
            z + h * 0.43,
            z + h * 0.60,
        ),
        accent,
    )
    _box(
        m,
        (
            x - 0.025,
            x + 0.025,
            y - d / 2 - 0.015,
            y - d / 2 - 0.002,
            z + h * 0.83,
            z + h * 0.95,
        ),
        dark,
    )


def _world_mesh(images):
    rust = _mat(images, "rusted_steel", (97, 78, 60))
    iron = _mat(images, "dark_iron", (54, 52, 48))
    green = _mat(images, "painted_cabinet", (56, 67, 44))
    worn = _mat(images, "wood_shelf", (83, 66, 48))
    yellow = _mat(images, "tool_yellow", (177, 137, 45))
    orange = _mat(images, "hammer_wood", (133, 72, 34))
    gray = _mat(images, "tool_gray", (89, 91, 88))
    silver = _mat(images, "worn_metal", (131, 126, 113))
    black = _mat(images, "dark_recess", (27, 28, 26))
    m = Mesh()

    # Left lower cabinet and right open leg bay share one ground-supported worktop.
    _box(m, (-0.49, 0.48, -0.43, 0.38, 0, 0.77), rust)
    for z0, z1 in ((0.15, 0.285), (0.30, 0.435), (0.45, 0.585), (0.60, 0.72)):
        _box(m, (-0.43, 0.42, 0.373, 0.414, z0, z1), green)
        _box(m, (-0.12, 0.02, 0.408, 0.443, z0 + 0.045, z0 + 0.075), iron)
    _box(m, (-0.495, 1.493, -0.441, 0.392, 0.736, 0.843), rust)

    # Four supports and an open lower shelf carry the right hand section.
    for x in (0.59, 1.43):
        for y in (-0.385, 0.315):
            _box(m, (x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.0, 0.76), iron)
            _box(m, (x - 0.062, x + 0.062, y - 0.062, y + 0.062, 0.0, 0.075), rust)
    _box(m, (0.55, 1.48, -0.36, 0.32, 0.18, 0.245), rust)
    _box(m, (0.60, 1.43, -0.33, 0.29, 0.242, 0.275), iron)

    # Raised rear shelf carcass with two actual open storage bays.
    upper_start = len(m.faces)
    _box(m, (-0.48, 1.48, -0.455, -0.405, 0.83, 2.08), iron)
    for x0, x1 in ((-0.49, -0.40), (1.40, 1.49)):
        _box(m, (x0, x1, -0.455, 0.32, 0.83, 2.12), rust)
    for z0, z1 in ((0.83, 0.91), (1.32, 1.39), (1.77, 1.84), (2.08, 2.17)):
        _box(m, (-0.49, 1.49, -0.45, 0.34, z0, z1), rust)
    # Dark inset backs make open bays readable; no front panel closes the shelves.
    for z0, z1 in ((0.91, 1.32), (1.39, 1.77), (1.84, 2.08)):
        _box(m, (-0.39, 1.39, -0.408, -0.388, z0, z1), black)

    # Upper shelf contents: two distinct hard cases and a small loose fastener.
    _toolbox(m, -0.15, -0.04, 2.163, 0.40, 0.32, 0.24, gray, black, yellow)
    _toolbox(m, 1.08, -0.02, 2.163, 0.48, 0.38, 0.32, iron, black, yellow)
    _box(m, (0.52, 0.56, 0.12, 0.18, 2.16, 2.195), yellow)

    # Middle shelf has a handled saw and a slim hand tool supported by the board.
    _box(m, (-0.22, 0.28, 0.12, 0.16, 1.383, 1.42), silver)
    _rod(m, (-0.22, 0.14, 1.43), (0.28, 0.14, 1.43), 0.018, yellow, 6)
    _box(m, (0.72, 0.95, 0.08, 0.14, 1.384, 1.43), yellow)
    _rod(m, (0.95, 0.11, 1.41), (1.17, 0.11, 1.41), 0.012, silver, 6)
    # Lower cubby has a dark compact meter tucked against the back.
    _toolbox(m, -0.08, -0.19, 0.905, 0.34, 0.26, 0.23, iron, black, yellow)
    upper_end = len(m.faces)
    for i in range(upper_start, upper_end):
        points, material, uv = m.faces[i]
        m.faces[i] = (
            [(x, y, 0.83 + max(0, z - 0.83) * 0.70) for x, y, z in points],
            material,
            uv,
        )

    # Bench grinder: bolted foot, motor housing and a thick vertical abrasive wheel.
    _box(m, (-0.02, 0.43, -0.04, 0.22, 0.812, 0.865), iron)
    _box(m, (0.05, 0.37, -0.005, 0.18, 0.861, 1.04), rust)
    _box(m, (0.09, 0.34, 0.015, 0.20, 1.00, 1.08), gray)
    _wheel(m, 0.31, 0.10, 1.13, 0.205, silver, iron)
    _box(m, (0.02, 0.08, -0.03, 0.25, 1.25, 1.30), iron)
    _box(m, (0.17, 0.42, -0.035, 0.14, 1.32, 1.36), rust)

    # Large bench vise clamps to the front edge, with jaws, screw, and cross handle.
    _box(m, (0.72, 1.04, 0.38, 0.51, 0.80, 0.91), iron)
    _box(m, (0.72, 0.86, 0.47, 0.54, 0.906, 1.035), rust)
    _box(m, (0.90, 1.045, 0.47, 0.54, 0.906, 1.035), rust)
    _box(m, (0.85, 0.91, 0.49, 0.53, 0.88, 0.94), silver)
    _rod(m, (0.88, 0.51, 0.865), (0.88, 0.60, 0.865), 0.018, silver, 8)
    _rod(m, (0.78, 0.595, 0.865), (0.98, 0.595, 0.865), 0.012, iron, 8)
    _rod(m, (0.78, 0.58, 0.83), (0.78, 0.61, 0.90), 0.010, silver, 6)
    _rod(m, (0.98, 0.58, 0.83), (0.98, 0.61, 0.90), 0.010, silver, 6)

    # Clamped scrap, pliers and scattered hand tools rest on the work surface.
    _box(m, (0.42, 0.70, -0.22, -0.16, 0.814, 0.86), rust)
    _rod(m, (0.45, -0.05, 0.87), (0.66, 0.02, 0.89), 0.016, silver, 6)
    _rod(m, (0.66, 0.02, 0.89), (0.77, 0.00, 0.86), 0.014, yellow, 6)
    _rod(m, (0.77, 0.00, 0.86), (0.69, -0.06, 0.84), 0.012, iron, 6)
    _box(m, (-0.27, -0.15, 0.19, 0.23, 0.813, 0.837), yellow)
    _rod(m, (-0.15, 0.21, 0.83), (-0.02, 0.26, 0.83), 0.013, iron, 6)
    _rod(m, (1.14, 0.14, 0.83), (1.30, 0.20, 0.83), 0.013, yellow, 6)

    # A second small case and a handled hammer occupy the open lower bay.
    _toolbox(m, 1.04, -0.02, 0.270, 0.34, 0.28, 0.18, gray, black, yellow)
    _box(m, (1.12, 1.37, -0.11, 0.03, 0.075, 0.16), iron)
    _rod(m, (1.25, -0.04, 0.16), (1.25, -0.04, 0.38), 0.021, orange, 8)
    _box(m, (1.17, 1.33, -0.08, 0, 0.33, 0.39), iron)
    for i, (points, material, uv) in enumerate(m.faces):
        m.faces[i] = ([(x, y * 0.62, z) for x, y, z in points], material, uv)
    return m


def _source_texture(images, source_art, name, values):
    key = PREFIX + "source_" + name
    if key not in images:
        canvas = Image.new("RGBA", (128, 256), (58, 48, 37, 255))
        _, art = source_art[name]
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Tool table2 requires all four audited source sections")
    facing, grid = META[name]
    actual = (
        props.get("Facing"),
        tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))),
    )
    if actual != (facing, grid):
        raise ValueError("Tool table2 source facing/grid changed")
    if props.get("container") != "counter" or props.get("ContainerCapacity") != "100":
        raise ValueError("Tool table2 source storage metadata changed")
    mesh = _world_mesh(images)
    if facing == "E":
        mesh = mesh.transformed(dx=-1).transformed(270)
    gx, gy = grid
    local = mesh.transformed(dx=-gx, dy=-gy)
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    section = partition(local, p)
    source = _source_texture(images, source_art, name, values)
    _face_uv(section, source)
    return (
        section,
        "Two-cell rusted metal repair bench with left drawer cabinet, open supported work bay, rear two-level tool rack, grinder, vise and source-visible hand tools",
    )
