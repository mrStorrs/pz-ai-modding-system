"""Source-shaped two-cell drafting desk for the audited Estate 39 tiles."""

from __future__ import annotations

import math

import numpy as np
from model_geometry import Mesh
from PIL import Image

NAMES = {f"robin_furniture02_{i}" for i in (52, 53, 54, 55)}
PREFIX = "estate_desk_agm_"


def _texture(images, source, name, rgb):
    key = PREFIX + name
    if key in images:
        return key
    if name == "honey_wood":
        crop = source.crop((21, 137, 65, 171))
    elif name in ("painted_steel", "steel_shadow"):
        crop = source.crop((23, 186, 55, 219))
    elif name.startswith("pencil_"):
        crop = source.crop((27, 163, 59, 190))
    else:
        crop = source.crop((20, 142, 165, 226))
    pixels = np.asarray(crop, dtype=int)
    distance = ((pixels[:, :, :3] - rgb) ** 2).sum(axis=2)
    distance[pixels[:, :, 3] < 230] = 1000000
    y, x = np.unravel_index(distance.argmin(), distance.shape)
    rows = np.clip(y + np.arange(-4, 4), 0, crop.height - 1)
    cols = np.clip(x + np.arange(-6, 6), 0, crop.width - 1)
    patch = pixels[rows[:, None], cols].copy()
    error = distance[rows[:, None], cols]
    patch[error > distance[y, x] + 850] = pixels[y, x]
    patch[:, :, :3] = 0.72 * patch[:, :, :3] + 0.28 * pixels[y, x, :3]
    images[key] = Image.fromarray(patch.astype("uint8"))
    return key


def _vsub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(a):
    n = math.sqrt(_dot(a, a))
    if n < 1e-10:
        raise ValueError("Degenerate drafting desk member")
    return tuple(x / n for x in a)


def _beam(mesh, a, b, width, depth, material):
    """Closed rectangular member with its end faces embedded at the joints."""
    if min(a[0], b[0]) < 0.5 < max(a[0], b[0]):
        if a[1:] != b[1:]:
            raise ValueError("Expected a longitudinal tie rail at the cell joint")
        a, b = sorted((a, b))
        _beam(mesh, a, (0.4999, *a[1:]), width, depth, material)
        _beam(mesh, (0.5001, *b[1:]), b, width, depth, material)
        return
    axis = _unit(_vsub(b, a))
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    side = _unit(_cross(axis, ref))
    up = _unit(_cross(axis, side))
    ring_a, ring_b = [], []
    for center, ring in ((a, ring_a), (b, ring_b)):
        for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            ring.append(
                tuple(
                    center[k] + side[k] * s * width / 2 + up[k] * u * depth / 2
                    for k in range(3)
                )
            )
    center = tuple((a[k] + b[k]) / 2 for k in range(3))
    faces = [ring_a[::-1], ring_b]
    faces.extend(
        [ring_a[i], ring_a[(i + 1) % 4], ring_b[(i + 1) % 4], ring_b[i]]
        for i in range(4)
    )
    for face in faces:
        centroid = tuple(sum(p[k] for p in face) / len(face) for k in range(3))
        normal = _cross(_vsub(face[1], face[0]), _vsub(face[2], face[0]))
        if _dot(normal, _vsub(centroid, center)) < 0:
            face = face[::-1]
        mesh.face(face, material)


def _fit_workbench(mesh):
    out = Mesh()
    for points, material, uv in mesh.faces:
        fitted = []
        for x, y, z in points:
            long = (x - 0.5) * 0.92 + 0.5
            depth = (-0.432 + (y * 0.92 + 0.432) * 0.845) * 0.865 + 0.07
            # The feet splay out along the length. The central tie stays joined.
            long += max(-1, min(1, (long - 0.5) / 0.76)) * 0.12 * max(0, 1 - z / 0.72)
            height = 31 * 2.4494896 / 96
            elevation = (
                z * height / 0.84
                if z <= 0.84
                else height + (z - 0.84) * (1.67 - height) / 0.77
            )
            fitted.append((long + 0.105, depth, elevation))
        out.face(fitted, material, uv)
    return out


def _board_art(artwork, facing):
    canvas = Image.new("RGBA", (256, 320), (0, 0, 0, 0))
    if facing == "S":
        placements = (("robin_furniture02_54", 0, 0), ("robin_furniture02_55", 64, 32))
    else:
        # The common art origin is translated +64 so the E grid's negative-U
        # neighbor remains inside a compact page; geometry uses that same shift.
        placements = (("robin_furniture02_53", 64, 0), ("robin_furniture02_52", 0, 32))
    for name, dx, dy in placements:
        values, image = artwork[name]
        _, _, _, _, ox, oy, _, _ = values
        full = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        full.alpha_composite(image, (ox, oy))
        canvas.alpha_composite(full, (dx, dy))
    return canvas


def _add_surface_box(mesh, box, material, top_material=None):
    x0, x1, y0, y1, z0, z1 = box
    if x0 < 0.5 < x1:
        _add_surface_box(mesh, (x0, 0.4999, y0, y1, z0, z1), material, top_material)
        _add_surface_box(mesh, (0.5001, x1, y0, y1, z0, z1), material, top_material)
        return
    start = len(mesh.faces)
    mesh.box(*box, material)
    if top_material is None:
        return
    x0, x1, y0, y1, z0, z1 = box
    for i in range(start, len(mesh.faces)):
        points, _, _uv = mesh.faces[i]
        if all(abs(p[2] - z1) < 1e-9 for p in points):
            mesh.faces[i] = (
                points,
                top_material,
                [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in points],
            )


def _whole(images, artwork, facing):
    mesh = Mesh()
    source = _board_art(artwork, "S")
    gray = _texture(images, source, "worktop", (151, 146, 137))
    wood = _texture(images, source, "honey_wood", (165, 131, 91))
    metal = _texture(images, source, "painted_steel", (212, 211, 205))
    metal_dark = _texture(images, source, "steel_shadow", (77, 82, 82))
    cyan = _texture(images, source, "teal_fixture", (55, 136, 139))
    cyan_light = _texture(images, source, "teal_highlight", (99, 183, 174))
    black = _texture(images, source, "charcoal", (45, 44, 42))
    ivory = _texture(images, source, "board_frame", (178, 174, 164))
    pencil_colors = (
        _texture(images, source, "pencil_ivory", (207, 197, 167)),
        _texture(images, source, "pencil_brown", (165, 110, 71)),
        _texture(images, source, "pencil_green", (67, 126, 96)),
        _texture(images, source, "pencil_violet", (131, 97, 155)),
    )

    surface_key = PREFIX + "slatted_aluminum"
    if surface_key not in images:
        field = Image.new("RGBA", (80, 64))
        for v in range(64):
            for u in range(80):
                x = 71 + u // 3
                y = round(157 + (x - 86) * 0.5 + v * 35 / 63)
                field.putpixel((u, v), source.getpixel((x, y)))
        images[surface_key] = field
    _add_surface_box(mesh, (-0.48, 1.48, -0.48, 0.48, 0.72, 0.84), gray, surface_key)
    for x in (-0.36, 1.36):
        _add_surface_box(
            mesh, (x - 0.026, x + 0.026, -0.415, 0.455, 0.842, 0.864), cyan
        )
        for tick in range(10):
            y = -0.38 + tick * 0.087
            _add_surface_box(
                mesh, (x - 0.019, x + 0.019, y, y + 0.021, 0.861, 0.869), ivory
            )
    for x0, x1 in ((-0.50, -0.37), (1.37, 1.50)):
        _add_surface_box(mesh, (x0, x1, -0.49, 0.49, 0.72, 0.86), wood)
        _add_surface_box(mesh, (x0 + 0.015, x1 - 0.015, -0.49, 0.49, 0.86, 0.879), wood)

    # Upright blueprint/drafting board, inset graphic, pale frame and fasteners.
    _add_surface_box(mesh, (-0.43, 1.43, -0.49, -0.43, 0.82, 1.61), black)
    _add_surface_box(mesh, (-0.40, 1.40, -0.437, -0.402, 0.84, 1.59), ivory)
    _add_surface_box(mesh, (-0.31, 1.31, -0.408, -0.387, 0.91, 1.51), ivory)
    # The source print is mapped through the fixed isometric pixel projection.
    paper_key = PREFIX + "drawing_" + facing
    if paper_key not in images:
        if facing == "E":
            source = _board_art(artwork, facing)
        paper = Image.new("RGBA", (84, 58))
        for y in range(58):
            for x in range(84):
                column = 76 + x if facing == "S" else 112 - x
                origin = 51 + column / 2 if facing == "S" else 145 - column / 2
                paper.putpixel((x, y), source.getpixel((column, round(origin + y))))
        images[paper_key] = paper
    for lo, hi in ((-0.285, 0.4999), (0.5001, 1.285)):
        start = len(mesh.faces)
        _add_surface_box(mesh, (lo, hi, -0.381, -0.376, 0.887, 1.536), ivory)
        for i in range(start, len(mesh.faces)):
            pts, material, uv = mesh.faces[i]
            if all(abs(y + 0.376) < 1e-7 for x, y, z in pts):
                mesh.faces[i] = (
                    pts,
                    paper_key,
                    [((x + 0.285) / 1.57, (1.536 - z) / 0.649) for x, y, z in pts],
                )
    # Narrow rails protect the print; side fasteners are real raised pieces.
    _add_surface_box(mesh, (-0.40, -0.305, -0.416, -0.363, 0.88, 1.56), ivory)
    _add_surface_box(mesh, (1.305, 1.40, -0.416, -0.363, 0.88, 1.56), ivory)
    _add_surface_box(mesh, (-0.31, 1.31, -0.416, -0.363, 0.88, 0.94), ivory)
    _add_surface_box(mesh, (-0.31, 1.31, -0.416, -0.363, 1.49, 1.56), ivory)
    for x in (-0.355, 1.355):
        for i in range(7):
            z = 0.94 + i * 0.086
            mesh.ellipsoid(x, -0.360, z, 0.018, 0.015, 0.018, metal_dark, 8, 3)
    _beam(mesh, (-0.30, -0.40, 0.89), (1.30, -0.40, 0.89), 0.045, 0.045, metal)
    for x in (-0.20, 1.20):
        _beam(mesh, (x, -0.371, 0.791), (x, -0.43, 1.10), 0.035, 0.035, metal_dark)
        _add_surface_box(mesh, (x - 0.018, x + 0.018, -0.505, -0.48, 0.86, 1.58), metal)
    for z in (0.91, 1.54):
        _add_surface_box(
            mesh, (-0.405, 1.405, -0.506, -0.486, z, z + 0.026), metal_dark
        )

    # Cross-braced steel trestles are finite closed members with real top joints.
    for x in (-0.33, 1.33):
        for y in (-0.36, 0.36):
            _add_surface_box(
                mesh, (x - 0.075, x + 0.075, y - 0.06, y + 0.06, 0.0, 0.036), metal_dark
            )
            _add_surface_box(
                mesh, (x - 0.068, x + 0.068, y - 0.055, y + 0.055, 0.032, 0.068), metal
            )
        _beam(mesh, (x, -0.38, 0.048), (x, 0.38, 0.048), 0.055, 0.055, metal)
        _beam(mesh, (x, -0.34, 0.06), (x, 0.30, 0.729), 0.077, 0.105, metal)
        _beam(mesh, (x, 0.34, 0.06), (x, -0.30, 0.729), 0.077, 0.105, metal)
        mesh.ellipsoid(x, 0, 0.40, 0.052, 0.036, 0.052, metal_dark, 10, 4)
        mesh.ellipsoid(x, -0.039, 0.40, 0.025, 0.014, 0.025, metal, 8, 3)
    # Lower tie bar and short end braces join both trestles without a false floor slab.
    _beam(mesh, (-0.326, 0.0, 0.195), (1.326, 0.0, 0.195), 0.060, 0.078, metal)
    for x in (-0.33, 1.33):
        for y in (-0.30, 0.30):
            _beam(mesh, (x, y, 0.18), (x, y * 0.70, 0.40), 0.040, 0.040, metal)

    # Pencils are carried in a turquoise near-edge rack at the left end.
    pencil_start = len(mesh.faces)
    _add_surface_box(mesh, (-0.40, 0.18, 0.35, 0.45, 0.835, 0.903), metal_dark)
    _add_surface_box(mesh, (-0.39, 0.17, 0.35, 0.385, 0.895, 0.96), cyan)
    _add_surface_box(mesh, (-0.39, 0.17, 0.373, 0.412, 0.898, 0.956), cyan_light)
    for i, x in enumerate((-0.32, -0.21, -0.10, 0.01, 0.12)):
        mesh.segment((x, 0.385, 0.69), (x, 0.387, 0.951), 0.015, metal, 8)
        color = pencil_colors[i % len(pencil_colors)]
        mesh.segment(
            (x, 0.387, 0.938),
            (x - 0.012, 0.385, 1.10 - 0.012 * (i % 2)),
            0.023,
            color,
            8,
        )
        mesh.frustum(
            x - 0.012, 0.385, 1.088 - 0.012 * (i % 2), 0.018, 0, 0.025, black, 8
        )
    for i in range(pencil_start, len(mesh.faces)):
        points, material, uv = mesh.faces[i]
        mesh.faces[i] = (
            [(x, y + 0.133, 0.748 + 0.92 * (z - 0.851)) for x, y, z in points],
            material,
            uv,
        )

    # Compact drafting carriage at the right near corner, bolted to the tabletop edge.
    carriage_start = len(mesh.faces)
    _add_surface_box(mesh, (0.98, 1.42, 0.28, 0.45, 0.84, 0.91), cyan)
    _add_surface_box(mesh, (1.01, 1.39, 0.23, 0.43, 0.91, 1.00), metal)
    _add_surface_box(mesh, (1.04, 1.36, 0.22, 0.43, 1.00, 1.035), metal_dark)
    _add_surface_box(mesh, (1.08, 1.33, 0.20, 0.23, 0.94, 1.01), cyan_light)
    for x in (1.11, 1.17, 1.23, 1.29):
        _add_surface_box(mesh, (x, x + 0.025, 0.199, 0.232, 0.853, 0.97), cyan)
    for x in (1.11, 1.29):
        mesh.segment((x, 0.31, 1.035), (x, 0.31, 1.09), 0.012, metal_dark, 8)
    _add_surface_box(mesh, (1.14, 1.26, 0.27, 0.35, 1.035, 1.065), black)
    mesh.frustum(1.20, 0.31, 1.065, 0.045, 0.035, 0.035, metal, 10)
    mesh.ellipsoid(1.20, 0.31, 1.11, 0.022, 0.022, 0.018, cyan_light, 8, 3)
    _add_surface_box(mesh, (1.068, 1.33, 0.195, 0.233, 0.795, 0.945), cyan)
    for x in (1.08, 1.135, 1.19, 1.245, 1.30):
        _add_surface_box(mesh, (x, x + 0.022, 0.183, 0.20, 0.805, 0.94), cyan_light)
    mesh.segment((1.2, 0.198, 0.609), (1.2, 0.198, 0.838), 0.018, metal, 10)
    for z in (0.63, 0.67, 0.71, 0.75, 0.79):
        mesh.frustum(1.2, 0.198, z, 0.023, 0.023, 0.016, cyan, 10)
    for i in range(carriage_start, len(mesh.faces)):
        points, material, uv = mesh.faces[i]
        mesh.faces[i] = (
            [
                (x, 0.50 + (0.32 - y), 0.84 + (z - 0.84) * (0.61 if z > 0.84 else 1))
                for x, y, z in points
            ],
            material,
            uv,
        )

    mesh = _fit_workbench(mesh)
    if facing == "E":
        mesh.faces = [
            ([(y, x, z) for x, y, z in reversed(pts)], mat, list(reversed(uv)))
            for pts, mat, uv in mesh.faces
        ]
    return mesh


def _section(mesh, props):
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    axis = int(props["Facing"] == "E")
    section = Mesh()
    for pts, mat, uv in mesh.faces:
        coords = [p[axis] for p in pts]
        if min(coords) < 0.60499 and max(coords) > 0.60501:
            raise ValueError("Part crosses the join without an end cap")
        if (sum(coords) / len(coords) > 0.605) == bool(gx + gy):
            section.face([(x - gx, y - gy, z) for x, y, z in pts], mat, uv)
    return section


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = props.get("Facing", "S")
    if facing not in ("S", "E"):
        return None
    artwork = source_art or {}
    if not artwork:
        raise ValueError(
            "Exact source art is required for board print and section ownership"
        )
    whole = _whole(images, artwork, facing)
    part = _section(whole, props)
    return (
        part,
        "Two-cell drafting table with ribbed worktop, source-facing pencil rack and drafting carriage, full blueprint board and cross-braced steel trestles",
    )
