"""Source-fitted high-mounted damaged counter for HavenFall."""

import math
import random
from pathlib import Path

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_conuters01_64"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
FACING_ROTATION = {"S": 0, "E": 270}
SCREEN_K = 78.383666
X0, X1 = -0.5000, 0.4804
Y0, Y1 = -0.5000, 0.1046
Z0, Z1 = 1.8318, 2.4495


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(_dot(n, n))
    if length < 1e-12:
        raise ValueError("degenerate counter face")
    return tuple(v / length for v in n)


def _local_uv(points, normal):
    axis = min(range(3), key=lambda i: abs(normal[i]))
    axes = [i for i in range(3) if i != axis]
    low = [min(p[a] for p in points) for a in axes]
    high = [max(p[a] for p in points) for a in axes]
    return [
        tuple(
            0.5 if high[j] - low[j] < 1e-9 else (p[a] - low[j]) / (high[j] - low[j])
            for j, a in enumerate(axes)
        )
        for p in points
    ]


def _source_uv(points):
    result = []
    for x, y, z in points:
        px = 64 + 64 * (x - y)
        py = 224 + 32 * (x + y) - SCREEN_K * z
        result.append(
            (
                min(1.0, max(0.0, (px - 0.5) / 127)),
                min(1.0, max(0.0, (py - 0.5) / 255)),
            )
        )
    return result


def _face(mesh, points, material):
    n = _normal(points)
    mesh.face(points, material, _local_uv(points, n))


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, points, material)


def _chamfered_top(mesh, x0, x1, y0, y1, z0, z1, edge, material):
    ring = [
        (x0 + edge, y0),
        (x1 - edge, y0),
        (x1, y0 + edge),
        (x1, y1 - edge),
        (x1 - edge, y1),
        (x0 + edge, y1),
        (x0, y1 - edge),
        (x0, y0 + edge),
    ]
    _face(mesh, [(x, y, z0) for x, y in reversed(ring)], material)
    _face(mesh, [(x, y, z1) for x, y in ring], material)
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        _face(mesh, [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], material)


def _ellipsoid(mesh, x, y, z, rx, ry, rz, material, sides=10, rings=4):
    part = Mesh()
    part.ellipsoid(x, y, z, rx, ry, rz, material, sides=sides, rings=rings)
    mesh.add(part)


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (values[-2], values[-1]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _sampled_patch(values, image, key, images, region):
    if key in images:
        return key
    canvas = _source_canvas(values, image)
    patch = canvas.crop(region).convert("RGBA")
    pixels = [p[:3] for p in patch.getdata() if p[3] >= 220 and max(p[:3]) > 15]
    if not pixels:
        pixels = [(66, 46, 25)]
    med = tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))
    rng = random.Random(key)
    out = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            grain = rng.randrange(-2, 3)
            out.putpixel(
                (x, y),
                tuple(max(0, min(255, c + grain)) for c in med) + (255,),
            )
    images[key] = out
    return key


def _material_images(name, values, image, images):
    index = name.rsplit("_", 1)[1]
    source_key = f"{PREFIX}_{index}_source"
    if source_key not in images:
        source = _source_canvas(values, image)
        base = Image.new("RGBA", source.size, (56, 40, 22, 255))
        base.alpha_composite(source)
        images[source_key] = base
    top_region = (35, 6, 112, 34) if index == "64" else (8, 6, 88, 34)
    side_region = (95, 42, 122, 85) if index == "64" else (3, 40, 32, 88)
    cavity_region = (75, 55, 97, 85) if index == "64" else (45, 53, 72, 84)
    wood_key = _sampled_patch(
        values, image, f"{PREFIX}_{index}_wood", images, top_region
    )
    side_key = _sampled_patch(
        values, image, f"{PREFIX}_{index}_side", images, side_region
    )
    dark_key = _sampled_patch(
        values, image, f"{PREFIX}_{index}_interior", images, cavity_region
    )
    return source_key, wood_key, side_key, dark_key


def _raw_counter(images, name, values, image, source_material):
    mesh = Mesh()
    wx = X1 - X0
    mid = (X0 + X1) * 0.5
    door_left = name.endswith("_64")
    if not door_left:
        door_x0, door_x1 = mid + 0.035, X1 - 0.055
        hole_x0, hole_x1 = X0 + 0.055, mid - 0.035
    else:
        door_x0, door_x1 = X0 + 0.055, mid - 0.035
        hole_x0, hole_x1 = mid + 0.035, X1 - 0.055

    sidewood = f"{PREFIX}_{name.rsplit('_', 1)[1]}_side"
    wood = f"{PREFIX}_{name.rsplit('_', 1)[1]}_wood"
    dark = f"{PREFIX}_{name.rsplit('_', 1)[1]}_interior"
    rag = f"{PREFIX}_{name.rsplit('_', 1)[1]}_rag"
    brass = f"{PREFIX}_{name.rsplit('_', 1)[1]}_brass"

    # Back board is the physical wall support at the plane confirmed by tileGeometry.
    _box(mesh, X0 + 0.055, X1 - 0.055, Y0, Y0 + 0.042, Z0, Z1 - 0.060, sidewood)
    _box(mesh, X0 + 0.018, X0 + 0.060, Y0 + 0.010, Y1, Z0, Z1 - 0.070, wood)
    _box(mesh, X1 - 0.060, X1 - 0.018, Y0 + 0.010, Y1, Z0, Z1 - 0.070, wood)
    _box(mesh, X0 + 0.045, X1 - 0.045, Y0 + 0.040, Y1 - 0.040, Z0, Z0 + 0.050, sidewood)

    body_bottom, body_top = Z0 + 0.085, Z1 - 0.115
    _box(
        mesh,
        X0 + 0.055,
        X1 - 0.055,
        Y0 + 0.045,
        Y1 - 0.050,
        body_bottom,
        body_bottom + 0.035,
        wood,
    )
    _box(
        mesh,
        X0 + 0.045,
        X1 - 0.045,
        Y0 + 0.050,
        Y1 - 0.045,
        body_top - 0.030,
        body_top,
        wood,
    )

    # The open right/left bay has real side, top, bottom and rear surfaces.
    hole_bottom, hole_top = Z0 + 0.130, Z1 - 0.155
    cavity_back = Y0 + 0.085
    _box(
        mesh,
        hole_x0 - 0.010,
        hole_x1 + 0.010,
        cavity_back,
        cavity_back + 0.018,
        hole_bottom,
        hole_top,
        dark,
    )
    _box(
        mesh,
        hole_x0,
        hole_x1,
        cavity_back + 0.018,
        Y1 - 0.045,
        hole_bottom - 0.012,
        hole_bottom + 0.008,
        dark,
    )
    _box(
        mesh,
        hole_x0,
        hole_x1,
        cavity_back + 0.018,
        Y1 - 0.045,
        hole_top - 0.008,
        hole_top + 0.012,
        dark,
    )
    _box(
        mesh,
        hole_x0 - 0.012,
        hole_x0 + 0.008,
        cavity_back + 0.018,
        Y1 - 0.045,
        hole_bottom,
        hole_top,
        sidewood,
    )
    _box(
        mesh,
        hole_x1 - 0.008,
        hole_x1 + 0.012,
        cavity_back + 0.018,
        Y1 - 0.045,
        hole_bottom,
        hole_top,
        sidewood,
    )

    # Front rails frame the damaged compartment and carry the closed door.
    front_inner = Y1 - 0.045
    _box(
        mesh,
        X0 + 0.030,
        X1 - 0.030,
        front_inner,
        Y1 - 0.004,
        Z0 + 0.070,
        Z0 + 0.122,
        wood,
    )
    _box(
        mesh,
        X0 + 0.030,
        X1 - 0.030,
        front_inner,
        Y1 - 0.004,
        Z1 - 0.152,
        Z1 - 0.092,
        wood,
    )
    _box(
        mesh,
        X0 + 0.028,
        X0 + 0.066,
        front_inner,
        Y1 - 0.004,
        Z0 + 0.120,
        Z1 - 0.150,
        wood,
    )
    _box(
        mesh,
        X1 - 0.066,
        X1 - 0.028,
        front_inner,
        Y1 - 0.004,
        Z0 + 0.120,
        Z1 - 0.150,
        wood,
    )
    _box(
        mesh,
        mid - 0.016,
        mid + 0.016,
        front_inner,
        Y1 - 0.002,
        Z0 + 0.115,
        Z1 - 0.145,
        wood,
    )

    # Door slab and shallow raised border reproduce the surviving paneled leaf.
    door_bottom, door_top = Z0 + 0.128, Z1 - 0.158
    door_y0, door_y1 = Y1 - 0.073, Y1 - 0.010
    _box(mesh, door_x0, door_x1, door_y0, door_y1, door_bottom, door_top, wood)
    pad = 0.035
    trim_y0, trim_y1 = Y1 - 0.026, Y1 - 0.014
    _box(
        mesh,
        door_x0 + pad,
        door_x1 - pad,
        trim_y0,
        trim_y1,
        door_bottom + 0.025,
        door_bottom + 0.044,
        sidewood,
    )
    _box(
        mesh,
        door_x0 + pad,
        door_x1 - pad,
        trim_y0,
        trim_y1,
        door_top - 0.044,
        door_top - 0.025,
        sidewood,
    )
    _box(
        mesh,
        door_x0 + pad,
        door_x0 + pad + 0.018,
        trim_y0,
        trim_y1,
        door_bottom + 0.042,
        door_top - 0.042,
        sidewood,
    )
    _box(
        mesh,
        door_x1 - pad - 0.018,
        door_x1 - pad,
        trim_y0,
        trim_y1,
        door_bottom + 0.042,
        door_top - 0.042,
        sidewood,
    )

    knob_x = door_x1 - 0.038 if door_left else door_x0 + 0.038
    knob_z = door_bottom + 0.59 * (door_top - door_bottom)
    _ellipsoid(mesh, knob_x, Y1 - 0.014, knob_z, 0.014, 0.010, 0.014, brass, 10, 4)

    # The single thick, worn worktop follows the exact source depth and width bounds.
    _chamfered_top(mesh, X0, X1, Y0 + 0.010, Y1, Z1 - 0.078, Z1, 0.012, wood)

    # Damaged edge fragments and a small supported pile remain inside the open bay.
    for x, z, rx, rz, color in (
        (hole_x0 + 0.08, hole_bottom + 0.045, 0.068, 0.040, rag),
        (hole_x0 + 0.20, hole_bottom + 0.050, 0.078, 0.046, dark),
        (hole_x0 + 0.29, hole_bottom + 0.034, 0.052, 0.028, sidewood),
    ):
        _ellipsoid(mesh, x, cavity_back + 0.11, z, rx, 0.058, rz, color, 10, 4)
    return mesh


def _assign_source_finish(mesh, source_key):
    finished = []
    for points, old_material, uv in mesh.faces:
        normal = _normal(points)
        if _dot(normal, CAMERA) > 1e-8:
            finished.append((points, source_key, _source_uv(points)))
        else:
            finished.append((points, old_material, uv))
    mesh.faces = finished


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in (
        "HavenFall-conuters-01_64",
        "HavenFall-conuters-01_66",
    ):
        return None
    if (
        props.get("CustomName") != "Counter"
        or props.get("GroupName") != "ESHF_messy hanging 06"
    ):
        return None
    source_key, wood_key, side_key, dark_key = _material_images(
        name, values, image, images
    )
    index = name.rsplit("_", 1)[1]
    images.setdefault(
        f"{PREFIX}_{index}_rag", Image.new("RGBA", (16, 16), (135, 126, 109, 255))
    )
    images.setdefault(
        f"{PREFIX}_{index}_brass", Image.new("RGBA", (16, 16), (93, 67, 30, 255))
    )
    mesh = _raw_counter(images, name, values, image, source_key)
    mesh = mesh.transformed(FACING_ROTATION[props["Facing"]])
    _assign_source_finish(mesh, source_key)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "HavenFall damaged high-mounted wood counter with a wall-contacting rear panel, paneled door, open cavity and supported debris",
    )
