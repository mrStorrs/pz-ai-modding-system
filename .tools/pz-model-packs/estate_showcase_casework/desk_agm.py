"""Source-shaped two-cell drafting desk for the audited Estate 39 tiles."""

from __future__ import annotations

import math
import random

from PIL import Image

from model_geometry import Mesh


NAMES = {f"robin_furniture02_{i}" for i in (52, 53, 54, 55)}
PREFIX = "estate_desk_agm_"


def _texture(images, name, rgb, grain=False):
    key = PREFIX + name
    if key in images:
        return key
    rng = random.Random(key)
    im = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            delta = rng.randrange(-5, 6) if grain else rng.randrange(-2, 3)
            accent = -9 if grain and y % 8 == 0 else 0
            im.putpixel(
                (x, y),
                tuple(max(0, min(255, c + delta + accent)) for c in rgb) + (255,),
            )
    images[key] = im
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


def _project(p, u_shift=0):
    x, y, z = p
    return u_shift + 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _scale_xy(mesh, scale=0.92):
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [
                (0.5 + (x - 0.5) * scale, -0.432 + (y * scale + 0.432) * 0.845, z)
                for x, y, z in points
            ],
            material,
            uv,
        )
    return out


def _board_art(images, artwork, facing):
    key = PREFIX + "blueprint_" + facing.lower()
    if key in images:
        return key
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
    images[key] = canvas
    return key


def _add_surface_box(mesh, box, material, top_material=None):
    start = len(mesh.faces)
    mesh.box(*box, material)
    if top_material is None:
        return
    x0, x1, y0, y1, z0, z1 = box
    for i in range(start, len(mesh.faces)):
        points, _, uv = mesh.faces[i]
        if all(abs(p[2] - z1) < 1e-9 for p in points):
            mesh.faces[i] = (
                points,
                top_material,
                [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in points],
            )


def _whole(images, artwork, facing):
    mesh = Mesh()
    gray = _texture(images, "worktop", (151, 146, 137))
    gray_dark = _texture(images, "groove", (132, 129, 123))
    wood = _texture(images, "honey_wood", (141, 107, 63), True)
    metal = _texture(images, "painted_steel", (179, 184, 183))
    metal_dark = _texture(images, "steel_shadow", (77, 82, 82))
    cyan = _texture(images, "teal_fixture", (55, 136, 139))
    cyan_light = _texture(images, "teal_highlight", (99, 183, 174))
    black = _texture(images, "charcoal", (45, 44, 42))
    ivory = _texture(images, "board_frame", (178, 174, 164))
    pencil_colors = (
        _texture(images, "pencil_ivory", (207, 197, 167)),
        _texture(images, "pencil_violet", (121, 92, 143)),
        _texture(images, "pencil_green", (67, 126, 96)),
        _texture(images, "pencil_aqua", (79, 167, 166)),
    )

    # The 2x1 work surface and its squared honey-colored ends.
    _add_surface_box(mesh, (-0.48, 1.48, -0.48, 0.48, 0.72, 0.84), gray, gray)
    for y in (-0.34, -0.23, -0.12, -0.01, 0.10, 0.21, 0.32):
        _add_surface_box(
            mesh, (-0.43, 1.43, y - 0.003, y + 0.003, 0.838, 0.843), gray_dark
        )
    # Teal ruler/track runs along the board-side edge of the drafting surface.
    _add_surface_box(mesh, (-0.38, 1.38, -0.34, -0.295, 0.82, 0.87), cyan)
    for i in range(15):
        x = -0.32 + i * 0.115
        _add_surface_box(
            mesh,
            (x, x + 0.016, -0.335, -0.300, 0.868, 0.879),
            cyan_light if i % 3 else ivory,
        )
    for x0, x1 in ((-0.50, -0.37), (1.37, 1.50)):
        _add_surface_box(mesh, (x0, x1, -0.49, 0.49, 0.72, 0.86), wood)
        _add_surface_box(mesh, (x0 + 0.015, x1 - 0.015, -0.49, 0.49, 0.86, 0.879), wood)

    # Upright blueprint/drafting board, inset graphic, pale frame and fasteners.
    _add_surface_box(mesh, (-0.43, 1.43, -0.49, -0.43, 0.82, 1.61), black)
    _add_surface_box(mesh, (-0.40, 1.40, -0.437, -0.402, 0.84, 1.59), ivory)
    _add_surface_box(mesh, (-0.31, 1.31, -0.408, -0.387, 0.91, 1.51), ivory)
    # The source print is mapped through the fixed isometric pixel projection.
    art_key = _board_art(images, artwork, facing)
    shift = 0 if facing == "S" else 64
    pts = [
        (-0.25, -0.382, 0.94),
        (-0.25, -0.382, 1.48),
        (1.25, -0.382, 1.48),
        (1.25, -0.382, 0.94),
    ]
    uvs = []
    for p in pts:
        u, v = _project(p, shift)
        uvs.append((u / 256, v / 320))
    mesh.face(pts, art_key, uvs)
    paper_back = [(x, y - 0.007, z) for x, y, z in pts]
    mesh.face(paper_back[::-1], ivory)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        mesh.face([pts[i], paper_back[i], paper_back[j], pts[j]], ivory)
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
                mesh, (x - 0.13, x + 0.13, y - 0.07, y + 0.07, 0.0, 0.095), metal_dark
            )
            _add_surface_box(
                mesh, (x - 0.105, x + 0.105, y - 0.055, y + 0.055, 0.075, 0.105), metal
            )
        _beam(mesh, (x, -0.34, 0.08), (x, 0.30, 0.729), 0.075, 0.060, metal)
        _beam(mesh, (x, 0.34, 0.08), (x, -0.30, 0.729), 0.075, 0.060, metal)
        mesh.ellipsoid(x, 0, 0.40, 0.052, 0.036, 0.052, metal_dark, 10, 4)
        mesh.ellipsoid(x, -0.039, 0.40, 0.025, 0.014, 0.025, metal, 8, 3)
    # Lower tie bar and short end braces join both trestles without a false floor slab.
    _beam(mesh, (-0.326, 0.272, 0.143), (1.326, 0.272, 0.143), 0.054, 0.051, metal)
    for x in (-0.33, 1.33):
        for y in (-0.30, 0.30):
            _beam(mesh, (x, y, 0.18), (x, y * 0.70, 0.40), 0.040, 0.040, metal)

    # Pencils are carried in a turquoise near-edge rack at the left end.
    pencil_start = len(mesh.faces)
    _add_surface_box(mesh, (-0.40, 0.18, 0.35, 0.45, 0.835, 0.903), metal_dark)
    _add_surface_box(mesh, (-0.39, 0.17, 0.35, 0.385, 0.895, 0.96), cyan)
    _add_surface_box(mesh, (-0.39, 0.17, 0.373, 0.412, 0.898, 0.956), cyan_light)
    for i, x in enumerate((-0.32, -0.21, -0.10, 0.01, 0.12)):
        color = pencil_colors[i % len(pencil_colors)]
        mesh.segment(
            (x, 0.387, 0.95),
            (x - 0.012, 0.385, 1.10 - 0.012 * (i % 2)),
            0.018,
            color,
            8,
        )
        mesh.frustum(
            x - 0.012, 0.385, 1.088 - 0.012 * (i % 2), 0.018, 0, 0.025, black, 8
        )
    pencil_end = len(mesh.faces)
    for i in range(pencil_start, pencil_end):
        points, material, uv = mesh.faces[i]
        mesh.faces[i] = (
            [(x, y + 0.055, 0.851 + 0.70 * (z - 0.851)) for x, y, z in points],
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
    # The hanging cyan guide is attached to the carriage and has finite thickness.
    _beam(mesh, (1.12, 0.18, 0.88), (1.12, 0.18, 0.61), 0.036, 0.045, cyan)
    _beam(mesh, (1.28, 0.18, 0.88), (1.28, 0.18, 0.61), 0.036, 0.045, cyan)
    _beam(mesh, (1.12, 0.18, 0.61), (1.28, 0.18, 0.61), 0.036, 0.045, cyan_light)
    carriage_end = len(mesh.faces)
    for i in range(carriage_start, carriage_end):
        points, material, uv = mesh.faces[i]
        mesh.faces[i] = (
            [
                (x, y, 0.84 + (z - 0.84) * (0.61 if z > 0.84 else 1))
                for x, y, z in points
            ],
            material,
            uv,
        )

    if facing == "E":
        # The alternate facing art places the left-owned pencil rack at the
        # near end and the right-owned carriage at the far end after rotation.
        pencil = Mesh()
        pencil.faces = mesh.faces[pencil_start:pencil_end]
        carriage = Mesh()
        carriage.faces = mesh.faces[carriage_start:carriage_end]
        moved = Mesh()
        moved.faces = [
            face
            for i, face in enumerate(mesh.faces)
            if not pencil_start <= i < pencil_end
            and not carriage_start <= i < carriage_end
        ]
        moved.add(pencil.transformed(dx=1.00))
        moved.add(carriage.transformed(dx=-1.40))
        moved = _scale_xy(moved)
        # Keep the named grid order on +Y while orienting the board face into
        # the fixed source camera; the one-cell translation preserves support.
        mesh = moved.transformed(-90, dy=1)
    else:
        mesh = _scale_xy(mesh)
    shift = 64 if facing == "E" else 0
    for i, (points, material, _) in enumerate(mesh.faces):
        if material == art_key:
            mesh.faces[i] = (
                points,
                material,
                [(u / 256, v / 320) for u, v in (_project(p, shift) for p in points)],
            )
    return mesh


def _clip_axis(vertices, axis, bound, keep_less):
    if not vertices:
        return []
    out = []
    previous = vertices[-1]
    prev_inside = (
        previous[0][axis] <= bound + 1e-9
        if keep_less
        else previous[0][axis] >= bound - 1e-9
    )
    for current in vertices:
        inside = (
            current[0][axis] <= bound + 1e-9
            if keep_less
            else current[0][axis] >= bound - 1e-9
        )
        if inside != prev_inside:
            t = (bound - previous[0][axis]) / (current[0][axis] - previous[0][axis])
            point = tuple(
                previous[0][k] + t * (current[0][k] - previous[0][k]) for k in range(3)
            )
            uv = tuple(
                previous[1][k] + t * (current[1][k] - previous[1][k]) for k in range(2)
            )
            out.append((point, uv))
        if inside:
            out.append(current)
        previous, prev_inside = current, inside
    clean = []
    for point, uv in out:
        point = tuple(round(v, 8) for v in point)
        if not clean or math.dist(point, clean[-1][0]) > 1e-8:
            clean.append((point, uv))
    if len(clean) > 1 and math.dist(clean[0][0], clean[-1][0]) < 1e-8:
        clean.pop()
    return clean


def _section(mesh, props):
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = {(0, 0), (1, 0)} if props.get("Facing") == "S" else {(0, 0), (0, 1)}
    out = Mesh()
    for points, material, uv in mesh.faces:
        # Coincident shared grid-plane faces have one owner: the lower index.
        if (gx - 1, gy) in cells and all(abs(p[0] - (gx - 0.5)) < 1e-8 for p in points):
            continue
        if (gx, gy - 1) in cells and all(abs(p[1] - (gy - 0.5)) < 1e-8 for p in points):
            continue
        vertices = list(zip(points, uv))
        for axis, bound, keep_less in (
            (0, gx + 0.5, True),
            (0, gx - 0.5, False),
            (1, gy + 0.5, True),
            (1, gy - 0.5, False),
        ):
            vertices = _clip_axis(vertices, axis, bound, keep_less)
            if not vertices:
                break
        if len(vertices) >= 3:
            out.face(
                [(p[0] - gx, p[1] - gy, p[2]) for p, _ in vertices],
                material,
                [uvp for _, uvp in vertices],
            )
    return out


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
