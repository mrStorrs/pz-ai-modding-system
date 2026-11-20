"""Finite Ro-MG ASR-S wall-backed command counter and equipment."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture_light01_40", "robin_furniture_light01_41"}
CANONICAL = "robin_furniture_light01_41"
PREFIX = "estate_asrs_counter_"
K = 78.383666


def _canvas(values, image):
    out = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return out


def _uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _field(canvas, key, fallback, predicate=None):
    out = Image.new("RGBA", canvas.size, (*fallback, 255))
    src = canvas.load()
    dst = out.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = src[x, y]
            if a >= 32 and (predicate is None or predicate(x, y, r, g, b, a)):
                inv = 255 - a
                dst[x, y] = (
                    (r * a + fallback[0] * inv + 127) // 255,
                    (g * a + fallback[1] * inv + 127) // 255,
                    (b * a + fallback[2] * inv + 127) // 255,
                    255,
                )
    return out


def _translucent_field(canvas, predicate):
    out = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    src = canvas.load()
    dst = out.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = src[x, y]
            if a and predicate(x, y, r, g, b, a):
                dst[x, y] = (r, g, b, a)
    return out


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _front_panel(mesh, x0, x1, y, z0, z1, material):
    mesh.face([(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], material)


def _cylinder_y(mesh, x, y0, y1, z, radius, material, sides=6):
    ring0 = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y0,
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    ring1 = [(px, y1, pz) for px, _, pz in ring0]
    mesh.face(ring0, material)
    mesh.face(list(reversed(ring1)), material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([ring0[i], ring1[i], ring1[j], ring0[j]], material)


def _cylinder_x(mesh, x0, x1, y, z, radius, material, sides=6):
    ring0 = [
        (
            x0,
            y + radius * math.cos(i * math.tau / sides),
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    ring1 = [(x1, py, pz) for _, py, pz in ring0]
    mesh.face(list(reversed(ring0)), material)
    mesh.face(ring1, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([ring0[i], ring0[j], ring1[j], ring1[i]], material)


def _mapped(mesh, keys):
    faces = []
    for pts, mat, uv in mesh.faces:
        mapped = []
        if mat in keys:
            for point in pts:
                u, v = _uv(point)
                mapped.append((max(0, min(1, u)), max(0, min(1, v))))
        else:
            mapped = uv
        faces.append((pts, keys.get(mat, mat), mapped))
    mesh.faces = faces


def _reflect_diagonal(mesh, dx=0, dy=0):
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        points = list(reversed(points))
        uv = list(reversed(uv))
        normals = mesh.face_normals.get(index)
        out.face(
            [(y + dx, x + dy, z) for x, y, z in points],
            material,
            uv,
            [(ny, nx, nz) for nx, ny, nz in reversed(normals)] if normals else None,
        )
    return out


def _build_s(name, canvas, images):
    key = lambda p: f"{PREFIX}{name}_{p}"
    m = {
        p: key(p)
        for p in (
            "metal",
            "metal_plain",
            "wood",
            "wall_cyan",
            "wall_tan",
            "dark",
            "screen",
            "paper",
            "paper_edge",
            "teal",
            "red",
            "bin",
            "orange",
            "keyboard",
        )
    }
    gray = lambda x, y, r, g, b, a: max(r, g, b) - min(r, g, b) < 40 and 48 < r < 190
    brown = lambda x, y, r, g, b, a: r > g * 1.18 and g > b * 1.2 and r > 90 and g > 55
    cyan = lambda x, y, r, g, b, a: g > r * 1.28 and b > r * 1.2 and g > 75
    green = lambda x, y, r, g, b, a: g > r * 1.30 and g > b * 1.02 and g > 45
    light = lambda x, y, r, g, b, a: (
        min(r, g, b) > 155 and max(r, g, b) - min(r, g, b) < 80
    )
    images[m["metal"]] = _field(canvas, m["metal"], (92, 97, 98), gray)
    images[m["metal_plain"]] = Image.new("RGBA", (8, 8), (91, 96, 97, 255))
    images[m["wood"]] = _field(canvas, m["wood"], (145, 105, 62), brown)
    images[m["wall_cyan"]] = _translucent_field(
        canvas, lambda x, y, r, g, b, a: cyan(x, y, r, g, b, a) and x < 90 and y < 150
    )
    images[m["wall_tan"]] = _field(
        canvas,
        m["wall_tan"],
        (169, 137, 93),
        lambda x, y, r, g, b, a: b < r * 0.82 and g > 65 and r > 100 and x < 95,
    )
    images[m["dark"]] = _field(
        canvas, m["dark"], (36, 42, 39), lambda x, y, r, g, b, a: max(r, g, b) < 90
    )
    images[m["screen"]] = _field(
        canvas,
        m["screen"],
        (32, 86, 56),
        lambda x, y, r, g, b, a: green(x, y, r, g, b, a) and x < 90 and 70 < y < 170,
    )
    images[m["paper"]] = _field(
        canvas,
        m["paper"],
        (205, 184, 145),
        lambda x, y, r, g, b, a: (
            light(x, y, r, g, b, a) or (brown(x, y, r, g, b, a) and x < 75)
        ),
    )
    images[m["paper_edge"]] = _field(
        canvas,
        m["paper_edge"],
        (50, 48, 42),
        lambda x, y, r, g, b, a: max(r, g, b) < 100 or brown(x, y, r, g, b, a),
    )
    images[m["teal"]] = _field(
        canvas,
        m["teal"],
        (28, 145, 142),
        lambda x, y, r, g, b, a: cyan(x, y, r, g, b, a) or (g > r * 1.4 and g > 75),
    )
    images[m["red"]] = _field(
        canvas,
        m["red"],
        (150, 42, 39),
        lambda x, y, r, g, b, a: r > g * 1.6 and r > b * 1.35 and r > 80,
    )
    images[m["bin"]] = _field(canvas, m["bin"], (95, 101, 100), gray)
    images[m["orange"]] = _field(
        canvas,
        m["orange"],
        (165, 94, 34),
        lambda x, y, r, g, b, a: r > g * 1.35 and g > b * 1.2 and r > 85 and x < 70,
    )
    images[m["keyboard"]] = _field(
        canvas,
        m["keyboard"],
        (36, 39, 37),
        lambda x, y, r, g, b, a: max(r, g, b) < 85 or light(x, y, r, g, b, a),
    )

    mesh = Mesh()
    cx = cy = -0.1735
    width = 1.10
    depth = 0.84
    height = 1.95
    x0, x1 = cx - width / 2, cx + width / 2
    y0, y1 = cy - depth / 2, cy + depth / 2
    wall_t = 0.08
    wall_x0 = x0
    wall_front = wall_x0 + wall_t
    wall_y0, wall_y1 = y0 - 0.125, y1
    # Build the partition around a real glazed opening instead of placing an
    # opaque wall behind translucent source-painted glass.
    panel_y0, panel_y1 = wall_y0 + 0.055, wall_y1 - 0.055
    pane_z0, pane_z1 = 1.05, 1.88
    tan_z0, tan_z1 = 0.06, pane_z0
    frame = 0.055
    glass_y0, glass_y1 = panel_y0, panel_y1
    glass_z0, glass_z1 = pane_z0 + frame, pane_z1 - frame
    # The end posts continue to the floor and carry the upper frame and lower panel.
    for ya, yb in ((wall_y0, wall_y0 + 0.055), (wall_y1 - 0.055, wall_y1)):
        _box(mesh, (wall_x0, wall_front, ya, yb, 0, height), m["metal_plain"])
    # Lower console skin and the narrow opaque frame around the pane.
    _box(
        mesh,
        (wall_front - 0.001, wall_front + 0.006, panel_y0, panel_y1, tan_z0, tan_z1),
        m["wall_tan"],
    )
    _box(
        mesh,
        (wall_x0, wall_front, panel_y0 - 0.001, panel_y1 + 0.001, 0, 0.06),
        m["metal_plain"],
    )
    _box(
        mesh,
        (wall_x0, wall_front, panel_y0, panel_y1, pane_z0, glass_z0),
        m["metal_plain"],
    )
    _box(
        mesh,
        (wall_x0, wall_front, panel_y0 - 0.001, panel_y1 + 0.001, glass_z1, height),
        m["metal_plain"],
    )
    _box(
        mesh,
        (
            wall_front - 0.002,
            wall_front + 0.002,
            glass_y0,
            glass_y1,
            glass_z0,
            glass_z1,
        ),
        m["wall_cyan"],
    )
    _box(
        mesh,
        (
            wall_front - 0.004,
            wall_front + 0.003,
            (glass_y0 + glass_y1) / 2 - 0.012,
            (glass_y0 + glass_y1) / 2 + 0.012,
            glass_z0,
            glass_z1,
        ),
        m["metal"],
    )
    # Framing is integral to the partition rings above, with no hidden duplicate wall.
    # Regular low-profile fasteners make the observed perforated panel texture legible.
    for ix in range(7):
        y = panel_y0 + 0.10 + ix * (panel_y1 - panel_y0 - 0.20) / 6
        for iz in range(6):
            z = 0.18 + iz * 0.115
            _cylinder_x(
                mesh, wall_front - 0.006, wall_front + 0.010, y, z, 0.006, m["dark"], 6
            )
    # Teal conduit and lower control box are attached to the partition surface.
    xline = wall_front + 0.012
    wire_y = panel_y0 + 0.15
    path = [
        (xline, wire_y, 0.82),
        (xline, wire_y, 0.42),
        (xline, wire_y + 0.06, 0.22),
        (xline, wire_y + 0.16, 0.19),
    ]
    for a, b in zip(path, path[1:]):
        mesh.segment(a, b, 0.012, m["teal"], 5)
    _box(
        mesh,
        (wall_front, wall_front + 0.022, wire_y + 0.13, wire_y + 0.27, 0.12, 0.27),
        m["dark"],
    )
    for z in (0.155, 0.205, 0.245):
        _box(
            mesh,
            (
                wall_front + 0.021,
                wall_front + 0.026,
                wire_y + 0.15,
                wire_y + 0.17,
                z,
                z + 0.012,
            ),
            m["teal"],
        )

    # Desktop touches the partition along its rear edge; its legs bear on Z=0.
    desk_z = 0.72
    top = 0.90
    desk_y0 = y0
    desk_y1 = y1
    _box(mesh, (x0, x1, desk_y0, desk_y1, desk_z, top), m["wood"])
    support_legs = ((x1 - 0.05, desk_y0), (x1, desk_y1 - 0.24))
    for x, y in support_legs:
        _box(mesh, (x, x + 0.04, y, y + 0.04, 0, desk_z), m["metal_plain"])
    # Side aprons and cross braces support the desktop without a floating panel.
    _box(
        mesh,
        (x0 + 0.045, x1 - 0.045, desk_y1 - 0.05, desk_y1 - 0.015, 0.66, desk_z),
        m["metal_plain"],
    )
    _box(
        mesh,
        (x1 - 0.068, x1 + 0.045, desk_y0 + 0.04, desk_y1 - 0.24, 0.39, 0.43),
        m["metal_plain"],
    )

    # Monitor housing, broad green display, stem, and base sit directly on the desk.
    monx = cx - 0.21
    mony = desk_y0 + 0.23
    monw = 0.53
    monh = 0.36
    monz = 1.20
    _box(
        mesh,
        (monx - monw / 2, monx + monw / 2, mony, mony + 0.055, monz, monz + monh),
        m["dark"],
    )
    _box(
        mesh,
        (
            monx - monw / 2 + 0.025,
            monx + monw / 2 - 0.025,
            mony + 0.054,
            mony + 0.059,
            monz + 0.025,
            monz + monh - 0.025,
        ),
        m["screen"],
    )
    _box(
        mesh,
        (monx - 0.018, monx + 0.018, mony + 0.01, mony + 0.05, 0.92, monz + 0.03),
        m["metal_plain"],
    )
    _box(
        mesh,
        (monx - 0.10, monx + 0.10, mony - 0.015, mony + 0.075, 0.899, 0.925),
        m["metal_plain"],
    )
    # Keyboard, red track control and annotated paper remain separate supported objects.
    _box(
        mesh,
        (monx - 0.18, monx + 0.18, desk_y1 - 0.34, desk_y1 - 0.20, 0.899, 0.922),
        m["keyboard"],
    )
    for row in range(3):
        y = desk_y1 - 0.325 + row * 0.035
        _box(mesh, (monx - 0.15, monx + 0.165, y, y + 0.021, 0.920, 0.927), m["metal"])
    _box(
        mesh,
        (monx + 0.28, monx + 0.37, desk_y1 - 0.29, desk_y1 - 0.20, 0.899, 0.932),
        m["dark"],
    )
    _cylinder_y(
        mesh, monx + 0.325, desk_y1 - 0.24, desk_y1 - 0.20, 0.933, 0.028, m["red"], 10
    )
    px = monx - 0.42
    py = desk_y1 - 0.47
    _box(
        mesh,
        (px - 0.17, px + 0.17, py - 0.12, py + 0.12, 0.899, 0.916),
        m["paper_edge"],
    )
    _box(mesh, (px - 0.15, px + 0.15, py - 0.10, py + 0.10, 0.916, 0.919), m["paper"])
    for zrow in range(3):
        x = px - 0.10 + zrow * 0.035
        _box(
            mesh,
            (
                x,
                x + 0.13,
                py - 0.04 + zrow * 0.035,
                py - 0.035 + zrow * 0.035,
                0.919,
                0.920,
            ),
            m["red"],
        )

    # Open floor-standing lower supply tote with visible orange contents.
    bx = x1 - 0.37
    by = desk_y0 + 0.05
    bwidth = 0.30
    bdepth = 0.27
    bh = 0.42
    floor = 0
    _box(mesh, (bx, bx + bwidth, by, by + bdepth, floor, floor + 0.025), m["bin"])
    _box(mesh, (bx, bx + bwidth, by, by + 0.018, floor + 0.024, floor + bh), m["bin"])
    _box(
        mesh,
        (bx, bx + bwidth, by + bdepth - 0.018, by + bdepth, floor + 0.024, floor + bh),
        m["bin"],
    )
    _box(
        mesh,
        (bx + 0.017, bx + 0.035, by, by + bdepth, floor + 0.024, floor + bh),
        m["bin"],
    )
    _box(
        mesh,
        (
            bx + bwidth - 0.035,
            bx + bwidth - 0.017,
            by,
            by + bdepth,
            floor + 0.024,
            floor + bh,
        ),
        m["bin"],
    )
    for i in range(3):
        x = bx + 0.055 + i * 0.075
        _box(
            mesh,
            (x, x + 0.055, by + 0.06, by + 0.20, floor + 0.024, floor + 0.13),
            m["orange"],
        )
    return mesh, m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (props.get("GroupName"), props.get("CustomName")) != (
        "Ro-MG ASR-S",
        "Counter",
    ) or props.get("Facing") not in ("S", "E"):
        raise ValueError(f"Unexpected ASR-S metadata: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing: {values}/{image.size}")
    if source_art is None or CANONICAL not in source_art:
        raise ValueError("Canonical S-facing source required")
    s_values, s_image = source_art[CANONICAL]
    s_canvas = _canvas(s_values, s_image)
    canvas = _canvas(values, image)
    build_canvas = s_canvas if props["Facing"] == "S" else canvas
    mesh, mats = _build_s(name, build_canvas, images)
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh, dx=0.0625, dy=0.0625)
    else:
        mesh = mesh.transformed(0, dx=0.046875, dy=0.078125)
    keys = {
        mats[k]: mats[k]
        for k in (
            "metal",
            "wood",
            "wall_cyan",
            "wall_tan",
            "dark",
            "screen",
            "paper",
            "paper_edge",
            "teal",
            "red",
            "bin",
            "orange",
            "keyboard",
        )
    }
    _mapped(mesh, keys)
    return (
        mesh,
        "Freestanding military command counter with a supported rear partition, framed cyan panel, perforated tan console wall, supported desk, terminal monitor, keyboard, paper, track control and open lower supply tote",
    )
