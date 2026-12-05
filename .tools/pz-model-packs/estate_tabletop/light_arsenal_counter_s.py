"""Finite Ro-MG ASR-S wall-backed command counter and equipment."""

import math
import numpy as np
from PIL import Image, ImageDraw
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture_light01_40", "robin_furniture_light01_41"}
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


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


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


def _build_s(name, canvas, images, tall):
    key = lambda p: f"{PREFIX}{name}_{p}"
    m = {
        p: key(p)
        for p in (
            "metal_plain",
            "wood",
            "wood_edge",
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
        )
    }
    brown = lambda x, y, r, g, b, a: r > g * 1.18 and g > b * 1.2 and r > 90 and g > 55
    light = lambda x, y, r, g, b, a: (
        min(r, g, b) > 155 and max(r, g, b) - min(r, g, b) < 80
    )
    for role, color in {
        "metal_plain": (99, 99, 99),
        "wood_edge": (148, 114, 69),
        "wall_cyan": (69, 121, 121, 202),
        "dark": (37, 43, 41),
        "teal": (46, 158, 150),
        "red": (150, 42, 39),
        "bin": (105, 102, 91),
        "orange": (167, 107, 42),
    }.items():
        images[m[role]] = Image.new(
            "RGBA", (4, 4), (*color, 255) if len(color) == 3 else color
        )
    pegboard = Image.new("RGBA", (64, 96), (171, 142, 101, 255))
    draw = ImageDraw.Draw(pegboard)
    for y in range(7, 96, 12):
        for x in range(7, 64, 9):
            draw.rectangle((x, y, x + 1, y + 1), fill=(108, 83, 57, 255))
            draw.point((x, y + 2), fill=(187, 157, 114, 255))
    images[m["wall_tan"]] = pegboard
    wood = Image.new("RGBA", (64, 64))
    for v in range(wood.height):
        for u in range(wood.width):
            amount = round(4 * math.sin(v * 0.57) + 10 * math.sin(v * 2.15 + u * 0.04))
            wood.putpixel((u, v), (182 + amount, 145 + amount, 96 + amount, 255))
    if tall:
        pixels = np.asarray(canvas.crop(canvas.getbbox())).astype(np.int32)
        for role, target in (("wood", (171, 135, 91)), ("wall_cyan", (69, 121, 121)), ("metal_plain", (99, 99, 99))):
            distance = np.sum((pixels[:, :, :3] - target) ** 2, axis=2)
            distance[pixels[:, :, 3] < 150] = 200000
            windows = np.lib.stride_tricks.sliding_window_view(distance, (8, 8))
            y, x = np.unravel_index(windows.mean(axis=(-1, -2)).argmin(), windows.shape[:2])
            sample = pixels[y:y+8, x:x+8, :3].copy()
            sample[distance[y:y+8, x:x+8] > 5000] = target
            if role == "wall_cyan":
                sample = np.clip(target + (sample - sample.mean(axis=(0, 1))) * 0.35, 0, 255)
            patch = Image.fromarray(sample.astype(np.uint8)).convert("RGBA")
            if role == "wood":
                wood = patch
            else:
                if role == "wall_cyan":
                    patch.putalpha(202)
                images[m[role]] = patch
    images[m["wood"]] = wood
    images[m["paper"]] = _field(
        canvas,
        m["paper"],
        (205, 184, 145),
        lambda x, y, r, g, b, a: (
            light(x, y, r, g, b, a) or (brown(x, y, r, g, b, a) and x < 75)
        ),
    )
    images[m["paper_edge"]] = Image.new("RGBA", (4, 4), (47, 46, 42, 255))
    mesh = Mesh()
    cx = cy = -0.1735
    width = 1.10
    depth = 0.84
    height = 1.95 if tall else 1.20
    x0, x1 = cx - width / 2, cx + width / 2
    # Adjacent map cells share one tile of width along the counter row.
    if tall:
        x1 = x0 + 1.0
    y0, y1 = cy - depth / 2, cy + depth / 2
    wall_t = 0.08
    wall_x0 = x0
    wall_front = wall_x0 + wall_t
    wall_y0, wall_y1 = y0 - 0.125, y1
    # Build the partition around a real glazed opening instead of placing an
    # opaque wall behind translucent source-painted glass.
    panel_y0, panel_y1 = wall_y0 + 0.055, wall_y1 - 0.055
    pane_z0, pane_z1 = 1.05, 1.88
    tan_z0, tan_z1 = 0.06, pane_z0 if tall else height - 0.049
    frame = 0.055
    glass_y0, glass_y1 = panel_y0, panel_y1
    glass_z0, glass_z1 = pane_z0 + frame, pane_z1 - frame
    # The end posts continue to the floor and carry the upper frame and lower panel.
    for ya, yb in ((wall_y0, wall_y0 + 0.055), (wall_y1 - 0.055, wall_y1)):
        _box(mesh, (wall_x0, wall_front, ya, yb, 0, height), m["metal_plain"])
    # Both broad sides use the same rectified perforation detail.
    _box(
        mesh,
        (wall_x0 + 0.005, wall_front + 0.006, panel_y0, panel_y1, tan_z0, tan_z1),
        m["wood_edge"],
    )
    for index in (-2, -1):
        points, _, _ = mesh.faces[index]
        mesh.faces[index] = (
            points,
            m["wall_tan"],
            [(0, 1), (0, 0), (1, 0), (1, 1)]
            if index == -2
            else [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    _box(
        mesh,
        (wall_x0, wall_front, panel_y0 - 0.001, panel_y1 + 0.001, 0, 0.06),
        m["metal_plain"],
    )
    if not tall:
        _box(
            mesh,
            (wall_x0, wall_front, panel_y0, panel_y1, tan_z1, height),
            m["metal_plain"],
        )
    else:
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
            m["metal_plain"],
        )
    # Teal conduit and lower control box are attached to the partition surface.
    xline = wall_front + 0.012
    wire_y = panel_y0 + 0.37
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
    desk_z = 0.805
    top = 0.90
    desk_y0 = y0
    desk_y1 = y1
    _box(mesh, (x0, x1, desk_y0, desk_y1, desk_z, top), m["wood_edge"])
    points, _, _ = mesh.faces[-5]
    mesh.faces[-5] = (points, m["wood"], [(0, 0), (1, 0), (1, 1), (0, 1)])
    support_legs = ((x1 - 0.05, desk_y0), (x1 - 0.045, desk_y1 - 0.049))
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
        (x1 - 0.068, x1 - 0.003, desk_y0 + 0.04, desk_y1 - 0.037, 0.39, 0.43),
        m["metal_plain"],
    )

    control_x, control_y = -0.335, -0.055
    _box(
        mesh,
        (
            control_x - 0.052,
            control_x + 0.052,
            control_y - 0.045,
            control_y + 0.045,
            0.899,
            0.932,
        ),
        m["dark"],
    )
    _cylinder_y(
        mesh, control_x, control_y - 0.02, control_y + 0.02, 0.928, 0.030, m["red"], 10
    )
    px, py = -0.078, -0.235
    _box(
        mesh,
        (px - 0.17, px + 0.17, py - 0.12, py + 0.12, 0.899, 0.916),
        m["paper_edge"],
    )
    _box(mesh, (px - 0.15, px + 0.15, py - 0.10, py + 0.10, 0.916, 0.919), m["paper"])
    _box(
        mesh,
        (px - 0.142, px - 0.111, py - 0.067, py + 0.067, 0.918, 0.934),
        m["orange"],
    )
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
    bx = x1 - 0.35
    by = desk_y0 + 0.10
    bwidth = 0.34
    bdepth = 0.44
    bh = 0.37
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
    _box(
        mesh,
        (bx + 0.03, bx + bwidth - 0.03, by + 0.017, by + bdepth - 0.017, 0.23, 0.25),
        m["dark"],
    )
    for i in range(7):
        x = bx + 0.085 + (i % 3) * 0.070
        y = by + 0.075 + i * 0.046
        mesh.segment(
            (x, y, 0.257), (x + 0.063, y + 0.039, 0.287), 0.019, m["orange"], 5
        )
    return mesh, m


def _add_monitor(mesh, canvas, mats, facing):
    left = 47 if facing == "E" else 27
    imagesize = (49, 36)
    face = canvas.crop((left + 2, 97, left + imagesize[0], 130))
    z = 1.30
    x_minus_y = (left + imagesize[0] / 2 - 64) / 64
    x_plus_y = (113 - 224 + K * z) / 32
    x, y = (x_plus_y + x_minus_y) / 2, (x_plus_y - x_minus_y) / 2
    monitor = Mesh()
    half_w = imagesize[0] / (128 * math.sqrt(2))
    half_h = imagesize[1] / (2 * K)
    monitor.box(
        -half_w, half_w, -0.055, 0.002, z - half_h, z + half_h, mats["metal_plain"]
    )
    screen_z0, screen_z1 = z - half_h + 0.023, z + half_h - 0.023
    screen_w = half_w - 0.018
    monitor.box(
        -screen_w, screen_w, 0.001, 0.006, screen_z0, screen_z1, mats["black_plain"]
    )
    monitor.face(
        [
            (-screen_w, 0.007, screen_z0),
            (-screen_w, 0.007, screen_z1),
            (screen_w, 0.007, screen_z1),
            (screen_w, 0.007, screen_z0),
        ],
        mats["screen"],
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    monitor.box(
        -0.025, 0.025, -0.048, -0.008, 0.928, z - half_h + 0.002, mats["metal_plain"]
    )
    monitor.box(-0.106, 0.106, -0.083, 0.046, 0.897, 0.933, mats["metal_plain"])
    for index in range(5):
        vent_z = z - 0.09 + index * 0.028
        monitor.box(
            -0.16, 0.16, -0.059, -0.054, vent_z, vent_z + 0.010, mats["black_plain"]
        )
    mesh.add(monitor.transformed(-45, dx=x, dy=y))
    return face


def build_counter(name, props, values, image, images, family):
    facing = props.get("Facing")
    if (props.get("GroupName"), props.get("CustomName")) != (
        f"Ro-MG ASR-{family}",
        "Counter",
    ) or facing not in ("S", "E"):
        raise ValueError(f"Unexpected ASR-{family} metadata: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing: {values}/{image.size}")
    canvas = _canvas(values, image)
    mesh, mats = _build_s(name, canvas, images, tall=family == "S")
    if facing == "E":
        mesh = _reflect_diagonal(mesh, dx=0.0625, dy=0.0625)
    else:
        mesh = mesh.transformed(0, dx=0.046875, dy=0.078125)
    keys = {mats[k]: mats[k] for k in ("paper",)}
    _mapped(mesh, keys)
    mats["black_plain"] = PREFIX + "monitor_black"
    images[mats["black_plain"]] = Image.new("RGBA", (4, 4), (36, 40, 40, 255))
    images[mats["screen"]] = _add_monitor(mesh, canvas, mats, facing)
    partition = "tall cyan partition" if family == "S" else "short perforated partition"
    return (
        mesh,
        f"ASR-{family} workbench with {partition}, flat screen, clipboard, attached conduit and open parts bin.",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    return build_counter(name, props, values, image, images, "S")
