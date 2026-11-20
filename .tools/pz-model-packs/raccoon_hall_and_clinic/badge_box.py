"""Build the four-view weathered timber badge supply crate."""

import math

from PIL import Image

from model_geometry import Mesh

NAMES = {f"shisan_rpd2_{i}" for i in range(116, 120)}
PREFIX = "badge_box_"
CAMERA = (0.612372436, 0.612372436, 0.5)
FACING_ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}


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


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _source_canvas(source_art, name, values, fill):
    canvas = Image.new("RGBA", (128, 256), tuple(fill) + (255,))
    _, art = source_art[name]
    canvas.alpha_composite(art, (values[4], values[5]))
    return canvas


def _project_uv(mesh, key, facing):
    # The fitted texture is the exact current-facing 128x256 source canvas.
    for index, (points, material, old_uv) in enumerate(mesh.faces):
        normal = _normal(points)
        length = math.sqrt(_dot(normal, normal))
        if length < 1e-12:
            raise ValueError("Degenerate badge crate face")
        outward = tuple(value / length for value in normal)
        if _dot(outward, CAMERA) <= 0.035:
            continue
        uv = []
        valid = True
        for x, y, z in points:
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - 78.383666 * z
            if not (0.5 <= sx <= 127.5 and 0.5 <= sy <= 255.5):
                valid = False
                break
            uv.append(((sx - 0.5) / 127, (sy - 0.5) / 255))
        if valid:
            mesh.faces[index] = (points, key, uv)


def _crate(images, source_art, name, values, facing):
    wood = _mat(images, "weathered_plank", (91, 67, 43))
    frame = _mat(images, "dark_frame", (66, 47, 31))
    underside = _mat(images, "shadowed_inside", (52, 41, 31))
    source_key = PREFIX + "source_" + facing
    if source_key not in images:
        images[source_key] = _source_canvas(source_art, name, values, (80, 58, 39))

    m = Mesh()
    # Continuous closed inner shell and ground-bearing bottom; exterior boards overlap it.
    _box(m, (0.13, 0.87, 0.13, 0.87, 0.10, 0.69), underside)
    _box(m, (0.06, 0.94, 0.06, 0.94, 0.045, 0.145), frame)

    # Three horizontal plank courses form all four opaque crate walls.
    courses = ((0.145, 0.305), (0.31, 0.475), (0.48, 0.645))
    for z0, z1 in courses:
        _box(m, (0.16, 0.84, 0.075, 0.19, z0, z1), wood)
        _box(m, (0.16, 0.84, 0.81, 0.925, z0, z1), wood)
        _box(m, (0.075, 0.19, 0.16, 0.84, z0, z1), wood)
        _box(m, (0.81, 0.925, 0.16, 0.84, z0, z1), wood)

    # Corner stiles and two lower runners carry the crate to the floor.
    for x0, x1 in ((0.045, 0.16), (0.84, 0.955)):
        for y0, y1 in ((0.045, 0.16), (0.84, 0.955)):
            _box(m, (x0, x1, y0, y1, 0.08, 0.735), frame)
    for y0, y1 in ((0.10, 0.20), (0.80, 0.90)):
        _box(m, (0.12, 0.88, y0, y1, 0.0, 0.105), frame)

    # Lid is closed: four fitted boards sit in a raised perimeter rim.
    _box(m, (0.075, 0.925, 0.075, 0.13, 0.65, 0.755), frame)
    _box(m, (0.075, 0.925, 0.87, 0.925, 0.65, 0.755), frame)
    _box(m, (0.075, 0.133, 0.124, 0.877, 0.652, 0.754), frame)
    _box(m, (0.867, 0.925, 0.124, 0.877, 0.652, 0.754), frame)
    for i in range(4):
        y0 = 0.145 + i * 0.177
        _box(m, (0.128, 0.872, y0, y0 + 0.165, 0.687, 0.745), wood)
    # Two lid battens bind the boards and echo the broad cross-slats in the source.
    for x0, x1 in ((0.27, 0.36), (0.64, 0.73)):
        _box(m, (x0, x1, 0.12, 0.88, 0.735, 0.775), frame)

    # Face straps are separate raised timber members, not a painted box silhouette.
    for z0, z1 in ((0.20, 0.27), (0.51, 0.58)):
        _box(m, (0.12, 0.88, 0.045, 0.085, z0, z1), frame)
        _box(m, (0.12, 0.88, 0.915, 0.955, z0, z1), frame)
        _box(m, (0.045, 0.085, 0.12, 0.88, z0, z1), frame)
        _box(m, (0.915, 0.955, 0.12, 0.88, z0, z1), frame)
    for x0, x1 in ((0.29, 0.37), (0.63, 0.71)):
        _box(m, (x0, x1, 0.045, 0.085, 0.14, 0.66), frame)
        _box(m, (x0, x1, 0.915, 0.955, 0.14, 0.66), frame)
        _box(m, (0.045, 0.085, x0, x1, 0.14, 0.66), frame)
        _box(m, (0.915, 0.955, x0, x1, 0.14, 0.66), frame)

    # Face-specific source colors/grain are mapped from the original fixed camera.
    mesh = m.transformed(dx=-0.5, dy=-0.5).transformed(FACING_ROTATION[facing])
    _project_uv(mesh, source_key, facing)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Badge box requires all four audited source facings")
    facing = {
        f"shisan_rpd2_{i}": f for i, f in zip(range(116, 120), ("S", "E", "N", "W"))
    }[name]
    if props.get("Facing") != facing:
        raise ValueError("Original facing metadata changed")
    if props.get("container") != "badgebox" or props.get("ContainerCapacity") != "100":
        raise ValueError("Original badge box storage properties changed")
    mesh = _crate(images, source_art, name, values, facing)
    return (
        mesh,
        "Closed weathered timber crate with fitted lid, plank courses, corner stiles, face straps and ground runners",
    )
