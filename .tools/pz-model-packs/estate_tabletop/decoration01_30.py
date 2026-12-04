"""Finite Ro-Miku Deluxe tabletop appliance display."""

from __future__ import annotations

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_deluxe_"
SURFACE = (34.0 / 96.0) * 2.4494896
BOARD_TOP = SURFACE + 0.06
CAMERA_K = 78.383666
NAMES = {"robin_decoration01_30", "robin_decoration01_31"}


def _mat(images, key, color, prefix=PREFIX):
    name = prefix + key
    images.setdefault(name, Image.new("RGBA", (16, 16), tuple(color) + (255,)))
    return name


def _sample(image, x, y, radius=2):
    image = image.convert("RGBA")
    pixels = [
        p[:3]
        for p in image.crop(
            (x - radius, y - radius, x + radius + 1, y + radius + 1)
        ).getdata()
        if p[3] >= 96
    ]
    if not pixels:
        raise ValueError(f"No source pixels available for finish sample at {(x, y)}")
    pixels.sort(key=lambda p: sum(p))
    return pixels[len(pixels) // 2]


def _world(u, v, z):
    """Invert source pixel-center coordinates at a known physical height."""
    s = (u - 64.0) / 64.0
    d = (v - 224.0 + CAMERA_K * z) / 32.0
    return ((d + s) / 2.0, (d - s) / 2.0, z)


def _box(mesh, bounds, materials):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        ((a, d, c, b), "bottom"),
        ((e, f, g, h), "top"),
        ((a, b, f, e), "south"),
        ((d, h, g, c), "north"),
        ((a, e, h, d), "west"),
        ((b, c, g, f), "east"),
    )
    for points, side in faces:
        mesh.face(points, materials.get(side, materials.get("body")))


def _plate(mesh, points, thickness, material):
    """Closed thin extrusion of an ordered planar polygon."""
    front = [tuple(p) for p in points]
    # Select a small extrusion along the polygon's dominant normal axis.
    a, b, c = front[:3]
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    n = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    if length < 1e-10:
        return
    delta = tuple(q * thickness / length for q in n)
    back = [tuple(p[i] - delta[i] for i in range(3)) for p in front]
    faces = [front, back[::-1]]
    faces.extend(
        [
            [front[(i + 1) % len(front)], front[i], back[i], back[(i + 1) % len(front)]]
            for i in range(len(front))
        ]
    )
    vol = sum(
        (
            p[0][0] * (p[i][1] * p[i + 1][2] - p[i][2] * p[i + 1][1])
            + p[i][0] * (p[i + 1][1] * p[0][2] - p[i + 1][2] * p[0][1])
            + p[i + 1][0] * (p[0][1] * p[i][2] - p[0][2] * p[i][1])
        )
        / 6
        for p in faces
        for i in range(1, len(p) - 1)
    )
    if vol < 0:
        faces = [face[::-1] for face in faces]
    for face in faces:
        mesh.face(face, material)


def _cylinder(
    mesh,
    center,
    radius,
    z0,
    z1,
    material,
    sides=16,
    top_material=None,
    bottom_material=None,
):
    x, y = center
    lower = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    upper = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    mesh.face(lower[::-1], bottom_material or material)
    mesh.face(upper, top_material or material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _cup(
    mesh,
    center,
    radius,
    z0,
    height,
    outside,
    inside,
    rim,
    sides=12,
    band=None,
    band_fraction=(0.35, 0.52),
):
    x, y = center
    z1 = z0 + height
    r0 = radius * 0.83
    outer0 = [
        (
            x + r0 * math.cos(i * math.tau / sides),
            y + r0 * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    b0z = z0 + height * band_fraction[0]
    b1z = z0 + height * band_fraction[1]
    b0r = r0 + (radius - r0) * band_fraction[0]
    b1r = r0 + (radius - r0) * band_fraction[1]
    band0 = [
        (
            x + b0r * math.cos(i * math.tau / sides),
            y + b0r * math.sin(i * math.tau / sides),
            b0z,
        )
        for i in range(sides)
    ]
    band1 = [
        (
            x + b1r * math.cos(i * math.tau / sides),
            y + b1r * math.sin(i * math.tau / sides),
            b1z,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            x + (radius - 0.018) * math.cos(i * math.tau / sides),
            y + (radius - 0.018) * math.sin(i * math.tau / sides),
            z1 - 0.004,
        )
        for i in range(sides)
    ]
    inner0 = [
        (
            x + (r0 - 0.015) * math.cos(i * math.tau / sides),
            y + (r0 - 0.015) * math.sin(i * math.tau / sides),
            z0 + 0.025,
        )
        for i in range(sides)
    ]
    floor = [
        (
            x + (r0 - 0.015) * math.cos(i * math.tau / sides),
            y + (r0 - 0.015) * math.sin(i * math.tau / sides),
            z0 + 0.025,
        )
        for i in range(sides)
    ]
    mesh.face(outer0[::-1], outside)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], band0[j], band0[i]], outside)
        mesh.face([band0[i], band0[j], band1[j], band1[i]], band or outside)
        mesh.face([band1[i], band1[j], outer1[j], outer1[i]], outside)
        mesh.face([outer1[i], outer1[j], inner1[j], inner1[i]], rim)
        mesh.face([inner1[i], inner1[j], inner0[j], inner0[i]], inside)
    mesh.face(floor, inside)


def _handle(mesh, center, z0, material):
    x, y = center
    major, minor = 0.050, 0.009
    rows = []
    for i in range(9):
        t = -math.pi / 2 + i * math.pi / 8
        rows.append(
            [
                (
                    x
                    + 0.055
                    + major * math.cos(t)
                    + minor * math.cos(j * math.tau / 8) * math.cos(t),
                    y + 0.012 + minor * math.sin(j * math.tau / 8),
                    z0
                    + 0.145
                    + major * math.sin(t)
                    + minor * math.cos(j * math.tau / 8) * math.sin(t),
                )
                for j in range(8)
            ]
        )
    mesh.face(rows[0][::-1], material)
    mesh.face(rows[-1], material)
    for i in range(8):
        for j in range(8):
            mesh.face(
                [
                    rows[i][j],
                    rows[i][(j + 1) % 8],
                    rows[i + 1][(j + 1) % 8],
                    rows[i + 1][j],
                ],
                material,
            )


def _tray(mesh, mats):
    ztop, zbottom = BOARD_TOP, SURFACE
    # This source-shaped rectangle supports the appliance and cups while the
    # source camera mostly sees its near lozenge under the foreground items.
    x0, x1, y0, y1 = -0.128, 0.131, 0.096, 0.508
    top = [(x0, y0, ztop), (x1, y0, ztop), (x1, y1, ztop), (x0, y1, ztop)]
    bottom = [
        (x0, y0, zbottom),
        (x1, y0, zbottom),
        (x1, y1, zbottom),
        (x0, y1, zbottom),
    ]
    mesh.face(top, mats["wood_top"])
    mesh.face(bottom[::-1], mats["wood_edge"])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([bottom[i], bottom[j], top[j], top[i]], mats["wood_edge"])


def _toaster(mesh, mats):
    # The four lower corners reproduce the source's compact silver toaster.
    base = [
        _world(u, v, BOARD_TOP) for u, v in ((34, 141), (56, 152), (34, 163), (12, 152))
    ]
    xs = [p[0] for p in base]
    ys = [p[1] for p in base]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    z0, zmid, z1 = BOARD_TOP, BOARD_TOP + 0.15, BOARD_TOP + 0.23
    x1 = x0 + 0.27
    xlo, xhi = x0 + 0.035, x1 - 0.035
    ylo, yhi = y0 + 0.025, y1 - 0.025
    slot_width = (xhi - xlo) * 0.10
    slot_centers = (xlo + (xhi - xlo) * 0.36, xlo + (xhi - xlo) * 0.67)
    d0, d1 = ylo + (yhi - ylo) * 0.16, yhi - (yhi - ylo) * 0.16
    cuts = []
    for cx in slot_centers:
        cuts.append((cx - slot_width / 2, cx + slot_width / 2, d0, d1))
    xs2 = sorted({xlo, xhi, *[v for c in cuts for v in c[:2]]})
    ys2 = (ylo, d0, d1, yhi)
    xbound = sorted({x0, xlo, xhi, x1, *[v for c in cuts for v in c[:2]]})
    ybound = sorted({y0, ylo, d0, d1, yhi, y1})
    # Gridded underside supplies the matching edge splits for the rounded roof.
    for xa, xb in zip(xbound, xbound[1:]):
        for ya, yb in zip(ybound, ybound[1:]):
            mesh.face(
                [(xa, yb, z0), (xb, yb, z0), (xb, ya, z0), (xa, ya, z0)],
                mats["toaster_side"],
            )
    for ya, yb in zip(ybound, ybound[1:]):
        mesh.face(
            [(x0, ya, z0), (x0, yb, z0), (x0, yb, zmid), (x0, ya, zmid)],
            mats["toaster_side"],
        )
        mesh.face(
            [(x1, ya, z0), (x1, yb, z0), (x1, yb, zmid), (x1, ya, zmid)],
            mats["toaster_trim"],
        )
    for xa, xb in zip(xbound, xbound[1:]):
        mesh.face(
            [(xa, y0, z0), (xb, y0, z0), (xb, y0, zmid), (xa, y0, zmid)],
            mats["toaster_side"],
        )
        mesh.face(
            [(xa, y1, z0), (xb, y1, z0), (xb, y1, zmid), (xa, y1, zmid)],
            mats["toaster_front"],
        )

    def clamp_y(q):
        return min(yhi, max(ylo, q))

    def clamp_x(q):
        return min(xhi, max(xlo, q))

    for ya, yb in zip(ybound, ybound[1:]):
        ua, ub = clamp_y(ya), clamp_y(yb)
        left = [(x0, ya, zmid), (x0, yb, zmid), (xlo, ub, z1), (xlo, ua, z1)]
        right = [(x1, ya, zmid), (x1, yb, zmid), (xhi, ub, z1), (xhi, ua, z1)]
        mesh.face(
            [p for i, p in enumerate(left) if i == 0 or p != left[i - 1]],
            mats["toaster_side"],
        )
        mesh.face(
            [p for i, p in enumerate(right) if i == 0 or p != right[i - 1]],
            mats["toaster_trim"],
        )
    for xa, xb in zip(xbound, xbound[1:]):
        ua, ub = clamp_x(xa), clamp_x(xb)
        rear = [(xa, y0, zmid), (xb, y0, zmid), (ub, ylo, z1), (ua, ylo, z1)]
        front = [(xa, y1, zmid), (xb, y1, zmid), (ub, yhi, z1), (ua, yhi, z1)]
        mesh.face(
            [p for i, p in enumerate(rear) if i == 0 or p != rear[i - 1]],
            mats["toaster_side"],
        )
        mesh.face(
            [p for i, p in enumerate(front) if i == 0 or p != front[i - 1]],
            mats["toaster_front"],
        )
    _box(
        mesh,
        (x0 + 0.035, x1 - 0.035, y1, y1 + 0.006, z0 + 0.022, zmid - 0.006),
        {"body": mats["slot_dark"]},
    )
    for x in (x0 + 0.084, x1 - 0.084):
        _box(
            mesh,
            (x - 0.012, x + 0.012, y1 + 0.006, y1 + 0.011, z0 + 0.048, zmid - 0.013),
            {"body": mats["toaster_top"]},
        )
    # Top-grid cells omit only the two slot rectangles.
    for xa, xb in zip(xs2, xs2[1:]):
        for ya, yb in zip(ys2, ys2[1:]):
            opening = (
                ya == d0
                and yb == d1
                and any(
                    abs(xa - lo) < 1e-8 and abs(xb - hi) < 1e-8 for lo, hi, _, _ in cuts
                )
            )
            if not opening:
                mesh.face(
                    [(xa, ya, z1), (xb, ya, z1), (xb, yb, z1), (xa, yb, z1)],
                    mats["toaster_top"],
                )
    for xa, xb, ya, yb in cuts:
        floorz = z1 - 0.075
        mesh.face(
            [(xa, ya, floorz), (xb, ya, floorz), (xb, yb, floorz), (xa, yb, floorz)],
            mats["slot_dark"],
        )
        for u0, u1, v0, v1 in (
            (xa, xb, ya, ya),
            (xb, xb, yb, ya),
            (xb, xa, yb, yb),
            (xa, xa, ya, yb),
        ):
            if u0 == u1:
                pts = [(u0, v0, z1), (u1, v1, z1), (u1, v1, floorz), (u0, v0, floorz)]
            else:
                pts = [(u0, v0, z1), (u1, v1, z1), (u1, v1, floorz), (u0, v0, floorz)]
            mesh.face(pts, mats["slot_wall"])


def _machine(mesh, mats):
    corners = [
        _world(u, v, BOARD_TOP)
        for u, v in ((64, 134), (91, 147.5), (64, 161), (37, 147.5))
    ]
    x0, x1 = min(p[0] for p in corners), max(p[0] for p in corners)
    y0, y1 = min(p[1] for p in corners), max(p[1] for p in corners)
    z0, z1 = BOARD_TOP, BOARD_TOP + 0.34
    levels = ((z0, 0.032), (z0 + 0.032, 0.0), (z1 - 0.085, 0.0), (z1, 0.070))
    rings = []
    for z, inset in levels:
        a, b, c, d = x0 + inset, x1 - inset, y0 + inset, y1 - inset
        bevel = 0.036
        rings.append(
            [
                (a + bevel, c, z),
                (b - bevel, c, z),
                (b, c + bevel, z),
                (b, d - bevel, z),
                (b - bevel, d, z),
                (a + bevel, d, z),
                (a, d - bevel, z),
                (a, c + bevel, z),
            ]
        )
    mesh.face(rings[0][::-1], mats["machine_teal"])
    mesh.face(rings[-1], mats["machine_top"])
    for level, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for index in range(len(lower)):
            following = (index + 1) % len(lower)
            keys = (
                "machine_side",
                "trim",
                "machine_vent_base",
                "trim",
                "machine_front",
                "trim",
                "machine_back",
                "trim",
            )
            key = (
                ("vent_dark" if index == 2 else "machine_top")
                if level == 2
                else keys[index]
            )
            points = [lower[index], lower[following], upper[following], upper[index]]
            if index == 4 and level < 2:
                mesh.face(
                    points,
                    mats["printed_side"],
                    [
                        ((x - x0) / (x1 - x0), (z1 - z) / (z1 - z0))
                        for x, y, z in points
                    ],
                )
            else:
                mesh.face(points, mats[key])
    # Magenta control/trim panel on the camera-facing side, with a narrow raised edge.
    for i in range(6):
        y = y0 + 0.075 + (y1 - y0 - 0.15) * i / 5
        _plate(
            mesh,
            [
                (x1 + 0.001, y - 0.006, z1 - 0.085),
                (x1 + 0.001, y + 0.006, z1 - 0.085),
                (x1 - 0.069, y + 0.006, z1 + 0.002),
                (x1 - 0.069, y - 0.006, z1 + 0.002),
            ],
            0.003,
            mats["vent_rib"],
        )
    for i in range(3):
        low = z0 + 0.125 + i * 0.046
        _box(
            mesh,
            (x0 + 0.06, x1 - 0.06, y0 - 0.006, y0, low, low + 0.015),
            {"body": mats["vent_dark"]},
        )
    # Front status strip and controls are physically mounted to the casing.
    _box(
        mesh,
        (x1 - 0.002, x1 + 0.009, y0 + 0.03, y1 - 0.03, z0 + 0.022, z0 + 0.092),
        {"body": mats["control_strip"]},
    )
    for frac, role in (
        (0.12, "control_pink"),
        (0.46, "control_button"),
        (0.84, "control_pink"),
    ):
        y = y0 + 0.03 + frac * (y1 - y0 - 0.06)
        _box(
            mesh,
            (x1 + 0.008, x1 + 0.015, y - 0.015, y + 0.015, z0 + 0.044, z0 + 0.077),
            {"body": mats[role]},
        )


def _reservoir(mesh, mats):
    # Cyan capped vessel mounted to the back half of the appliance top.
    cx = cy = -0.07
    base = BOARD_TOP + 0.34
    _cylinder(mesh, (cx, cy), 0.145, base, base + 0.041, mats["reservoir_base"], 20)
    _cylinder(
        mesh,
        (cx, cy),
        0.128,
        base + 0.025,
        base + 0.402,
        mats["reservoir"],
        20,
        mats["reservoir_top"],
        mats["reservoir_base"],
    )
    _cylinder(
        mesh,
        (cx, cy),
        0.113,
        base + 0.046,
        base + 0.196,
        mats["reservoir_cloud"],
        20,
        mats["reservoir_top"],
        mats["reservoir_cloud"],
    )
    _cylinder(
        mesh,
        (cx, cy),
        0.141,
        base + 0.395,
        base + 0.433,
        mats["cap_ring"],
        20,
        mats["cap_ring"],
        mats["cap_ring"],
    )
    _cylinder(
        mesh,
        (cx, cy),
        0.096,
        base + 0.428,
        base + 0.456,
        mats["cap_center"],
        20,
        mats["cap_top"],
        mats["cap_top"],
    )


def _cups(mesh, mats):
    containers = [
        (20, 71, "tan"),
        (27, 67, "blue"),
        (27, 77, "ochre"),
        (33, 72, "purple"),
    ]
    for x, y, finish in containers:
        center = _world(13 + x, 80 + y, BOARD_TOP + 0.14)[:2]
        _cylinder(
            mesh, center, 0.043, BOARD_TOP, BOARD_TOP + 0.133, mats["jar_white"], 12
        )
        _cylinder(
            mesh, center, 0.047, BOARD_TOP + 0.128, BOARD_TOP + 0.146, mats[finish], 12
        )
    center = _world(54, 144, BOARD_TOP + 0.18)[:2]
    _cup(
        mesh,
        center,
        0.053,
        BOARD_TOP,
        0.18,
        mats["mug_white"],
        mats["mug_inside"],
        mats["mug_rim"],
        16,
        mats["mug_teal"],
        (0.34, 0.55),
    )
    handle = Mesh()
    _handle(handle, center, BOARD_TOP, mats["handle_dark"])
    mesh.add(handle.transformed(dx=-0.009, dz=-0.04))


def _mirror_south(mesh):
    out = Mesh()
    shift = 1.0 / 64.0
    for points, material, uv in mesh.faces:
        # E/S sources are exact mirrored crops, with their packed anchors offset by two pixels.
        mirrored = [(y - shift, x - shift, z) for x, y, z in points][::-1]
        out.face(mirrored, material, [pair for pair in reversed(uv)])
    return out


def _orient_closed_components(mesh):
    """Solve shared-edge winding, then make each closed component positive."""
    incidence = {}
    for fi, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            key = tuple(sorted((a, b)))
            incidence.setdefault(key, []).append((fi, 1 if (a, b) == key else -1))
    graph = {i: [] for i in range(len(mesh.faces))}
    for uses in incidence.values():
        if len(uses) == 2:
            (a, da), (b, db) = uses
            graph[a].append((b, da == db))
            graph[b].append((a, da == db))
    flips = {}
    components = []
    for start in graph:
        if start in flips:
            continue
        flips[start] = False
        stack = [start]
        component = []
        while stack:
            a = stack.pop()
            component.append(a)
            for b, needs_flip in graph[a]:
                expected = flips[a] ^ needs_flip
                if b not in flips:
                    flips[b] = expected
                    stack.append(b)
                elif flips[b] != expected:
                    raise ValueError("non-orientable source component")
        components.append(component)
    for i, flip in flips.items():
        if flip:
            points, material, uv = mesh.faces[i]
            mesh.faces[i] = (points[::-1], material, uv[::-1])
            if i in mesh.face_normals:
                mesh.face_normals[i] = mesh.face_normals[i][::-1]
    for component in components:
        volume = 0.0
        for fi in component:
            points = mesh.faces[fi][0]
            for j in range(1, len(points) - 1):
                a, b, c = points[0], points[j], points[j + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if volume < 0:
            for fi in component:
                points, material, uv = mesh.faces[fi]
                mesh.faces[fi] = (points[::-1], material, uv[::-1])
                if fi in mesh.face_normals:
                    mesh.face_normals[fi] = mesh.face_normals[fi][::-1]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    required = {
        "GroupName": "Ro-Miku MBB",
        "CustomName": "Deluxe",
        "Surface": "34",
        "Facing": "E" if name.endswith("30") else "S",
    }
    if any(props.get(k) != v for k, v in required.items()):
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    if tuple(values[-2:]) != (128, 256) or tuple(image.size) != (82, 93):
        raise ValueError(
            f"Unexpected packed source geometry for {name}: {values} / {image.size}"
        )
    sample_image = (
        image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if name.endswith("31")
        else image
    )
    palette = {
        "wood_top": _sample(sample_image, 42, 80),
        "wood_edge": _sample(sample_image, 28, 89),
        "toaster_top": _sample(sample_image, 23, 47),
        "toaster_front": _sample(sample_image, 8, 62),
        "toaster_side": _sample(sample_image, 29, 60),
        "toaster_trim": _sample(sample_image, 2, 62),
        "slot_dark": _sample(sample_image, 11, 50),
        "slot_wall": _sample(sample_image, 14, 51),
        "machine_teal": _sample(sample_image, 47, 48),
        "machine_top": _sample(sample_image, 42, 43),
        "machine_front": _sample(sample_image, 54, 60),
        "machine_back": _sample(sample_image, 56, 42),
        "machine_side": _sample(sample_image, 50, 60),
        "machine_vent_base": _sample(sample_image, 67, 53),
        "vent_dark": _sample(sample_image, 69, 49),
        "vent_rib": _sample(sample_image, 73, 56),
        "magenta": _sample(sample_image, 48, 59),
        "magenta_bright": _sample(sample_image, 49, 63),
        "trim": _sample(sample_image, 44, 46),
        "control_strip": _sample(sample_image, 65, 69),
        "control_dark": _sample(sample_image, 51, 70),
        "control_button": _sample(sample_image, 55, 70),
        "control_pink": _sample(sample_image, 78, 67),
        "reservoir": _sample(sample_image, 51, 27),
        "reservoir_cloud": _sample(sample_image, 52, 31),
        "reservoir_base": _sample(sample_image, 49, 38),
        "reservoir_top": _sample(sample_image, 50, 5),
        "cap_ring": _sample(sample_image, 50, 10),
        "cap_top": _sample(sample_image, 50, 3),
        "cap_center": _sample(sample_image, 50, 5),
        "cup_white": _sample(sample_image, 19, 78),
        "cup_inside": _sample(sample_image, 20, 70),
        "cup_rim": _sample(sample_image, 19, 69),
        "cup_sleeve": _sample(sample_image, 18, 71),
        "coffee": _sample(sample_image, 19, 68),
        "mug_white": _sample(sample_image, 39, 75),
        "mug_inside": _sample(sample_image, 38, 69),
        "mug_rim": _sample(sample_image, 40, 68),
        "mug_teal": _sample(sample_image, 40, 73),
        "handle_dark": _sample(sample_image, 46, 72),
        "jar_white": _sample(sample_image, 56, 76),
        "jar_inside": _sample(sample_image, 58, 70),
        "jar_rim": _sample(sample_image, 58, 69),
        "jar_band": _sample(sample_image, 54, 72),
        "jar_lid": _sample(sample_image, 58, 67),
    }
    facing_prefix = PREFIX + ("e_" if name.endswith("30") else "s_")
    mats = {
        key: _mat(images, key, color, facing_prefix) for key, color in palette.items()
    }
    for glass, opacity in (
        ("reservoir", 119),
        ("reservoir_cloud", 196),
        ("reservoir_top", 155),
    ):
        images[mats[glass]].putalpha(opacity)
    from nearest_pixels import nearest_pixels
    from PIL import ImageFilter, ImageStat

    def finish(part, box, accept):
        patch = sample_image.crop(box)
        seeds = [
            (x, y)
            for y in range(patch.height)
            for x in range(patch.width)
            if (pixel := patch.getpixel((x, y)))[3] == 255 and accept(*pixel[:3])
        ]
        if not seeds:
            raise ValueError(f"No opaque {part} finish in {name}")
        patch.putdata([patch.getpixel(p) for p in nearest_pixels(seeds, *patch.size)])
        patch = patch.filter(ImageFilter.MedianFilter(3))
        mean = ImageStat.Stat(patch).median
        patch.putdata(
            [
                tuple(
                    round(median + 0.40 * (v - median))
                    for median, v in zip(mean[:3], pixel[:3])
                )
                + (255,)
                for pixel in patch.getdata()
            ]
        )
        images[mats[part]] = patch

    timber = lambda r, g, b: r > g + 17 and g > b + 18
    nickel = lambda r, g, b: 110 < min(r, g, b) and max(r, g, b) - min(r, g, b) < 40
    teal = lambda r, g, b: min(g, b) > r + 24
    charcoal = lambda r, g, b: max(r, g, b) < 68 and max(r, g, b) - min(r, g, b) < 18
    violet = lambda r, g, b: r > g + 18 and b > g + 10
    finish("wood_top", (28, 71, 53, 82), timber)
    finish("wood_edge", (19, 85, 40, 91), timber)
    for part, box in (
        ("toaster_top", (5, 46, 26, 56)),
        ("toaster_side", (14, 52, 32, 66)),
        ("toaster_front", (3, 56, 13, 72)),
    ):
        finish(part, box, nickel)
    for part in ("toaster_trim", "trim", "machine_teal", "cap_ring", "cap_top"):
        finish(
            part, (41, 2, 62, 12) if part.startswith("cap") else (1, 53, 15, 74), teal
        )
    for part in (
        "machine_back",
        "machine_side",
        "machine_front",
        "vent_dark",
        "vent_rib",
        "machine_vent_base",
    ):
        finish(part, (46, 46, 74, 59), charcoal)
    for part in ("magenta", "magenta_bright"):
        finish(part, (37, 49, 53, 61), violet)
    for role, xy in {
        "tan": (20, 71),
        "blue": (27, 67),
        "ochre": (27, 77),
        "purple": (33, 72),
    }.items():
        mats[role] = _mat(
            images, role, _sample(sample_image, *xy, radius=1), facing_prefix
        )
    finish("jar_white", (17, 75, 35, 82), nickel)
    finish("control_strip", (62, 62, 78, 71), nickel)
    finish("control_button", (62, 63, 80, 72), charcoal)
    finish("control_pink", (74, 58, 80, 65), violet)
    finish("machine_top", (36, 39, 63, 49), nickel)
    finish(
        "vent_rib",
        (48, 46, 71, 59),
        lambda r, g, b: 35 < g < 80 and max(r, g, b) - min(r, g, b) < 25,
    )
    finish("slot_dark", (8, 47, 25, 54), charcoal)
    finish("slot_wall", (8, 47, 25, 54), charcoal)
    finish(
        "cap_ring",
        (40, 7, 62, 17),
        lambda r, g, b: r < 46 and 40 < g < 110 and b > r + 14,
    )
    finish("cap_top", (46, 2, 57, 7), lambda r, g, b: r < 100 and g > 110 and b > 110)
    printed = Image.new("RGBA", (48, 32))
    ink = []
    for py in range(32):
        for px in range(48):
            u, v = px / 47, py / 31
            sx = round(35 + 25 * u)
            sy = round(42 + 12.5 * u + 19 * v)
            red, green, blue, alpha = sample_image.getpixel((sx, sy))
            if alpha == 255 and (
                violet(red, green, blue) or charcoal(red, green, blue)
            ):
                printed.putpixel((px, py), (red, green, blue, 255))
                ink.append((px, py))
    filled = printed.copy()
    filled.putdata([printed.getpixel(p) for p in nearest_pixels(ink, *printed.size)])
    mats["printed_side"] = facing_prefix + "printed_side"
    images[mats["printed_side"]] = filled
    mesh = Mesh()
    _tray(mesh, mats)
    toaster = Mesh()
    _toaster(toaster, mats)
    mesh.add(toaster.transformed(dy=0.074, dz=-0.06))
    brewer = Mesh()
    _machine(brewer, mats)
    _reservoir(brewer, mats)
    mesh.add(brewer.transformed(dy=-0.081, dz=-0.06))
    _cups(mesh, mats)
    if name.endswith("31"):
        mesh = _mirror_south(mesh)
    _orient_closed_components(mesh)
    if name.endswith("30"):
        mesh = mesh.transformed(dx=-0.085, dy=-0.05, dz=64 / CAMERA_K - SURFACE)
    else:
        mesh = mesh.transformed(dx=-0.055, dy=-0.044, dz=70 / CAMERA_K - SURFACE)
    return (
        mesh,
        "Estate Deluxe tabletop appliance set: wood tray, two-slot toaster, vented beverage appliance, capped cyan reservoir, a handled mug and four individually lidded canisters",
    )
