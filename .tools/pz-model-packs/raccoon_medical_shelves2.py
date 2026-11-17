"""Blue/white rolling medical drawer trolley with both observed accessory sides."""

import math
from PIL import ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material

NAMES = {"shisan_otherfurniture_38", "shisan_otherfurniture_39"}
PREFIX = "medical_shelves2_"


def cylinder_y(m, x, y, z, r, depth, key, sides=10):
    rows = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                yy,
                z + r * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ]
        for yy in (y, y + depth)
    ]
    m.face(rows[0], key)
    m.face(rows[1][::-1], key)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([rows[0][i], rows[1][i], rows[1][j], rows[0][j]], key)


def fork_plate(m, y0, y1, key):
    profile = [
        (-0.050, 0.075),
        (-0.050, 0.155),
        (-0.022, 0.224),
        (0.022, 0.224),
        (0.050, 0.155),
        (0.050, 0.075),
    ]
    m.face([(x, y0, z) for x, z in profile[::-1]], key)
    m.face([(x, y1, z) for x, z in profile], key)
    for i, (x, z) in enumerate(profile):
        a, b = profile[(i + 1) % len(profile)]
        m.face([(x, y0, z), (a, y0, b), (a, y1, b), (x, y1, z)], key)


def swivel(m, lx, ly, key):
    rows = []
    sides = 12
    for x, y, z, r in (
        (0, 0, 0.235, 0.026),
        (lx * 0.5, ly * 0.5, 0.263, 0.031),
        (lx, ly, 0.292, 0.034),
    ):
        rows.append(
            [
                (
                    x + r * math.cos(i * math.tau / sides),
                    y + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)


def rounded_wheel(m, key):
    profile = (
        (-0.030, 0.053),
        (-0.023, 0.070),
        (0, 0.075),
        (0.023, 0.070),
        (0.030, 0.053),
    )
    count = 16
    rows = [
        [
            (
                r * math.cos(i * math.tau / count),
                y,
                0.075 + r * math.sin(i * math.tau / count),
            )
            for i in range(count)
        ]
        for y, r in profile
    ]
    m.face(rows[0], key)
    m.face(rows[-1][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(count):
            j = (i + 1) % count
            m.face([a[i], b[i], b[j], a[j]], key)


def round_bin(m, x, y, key, rim, inside, rib):
    r, ri, z0, z1 = 0.068, 0.058, 0.405, 0.750
    count = 20
    for i in range(count):
        a = i * math.tau / count
        b = (i + 1) * math.tau / count

        def pt(radius, z, theta):
            return (x + radius * math.cos(theta), y + radius * math.sin(theta), z)

        m.face([pt(r, z0, a), pt(r, z0, b), pt(r, z1, b), pt(r, z1, a)], key)
        m.face(
            [
                pt(ri, z0 + 0.012, a),
                pt(ri, z1, a),
                pt(ri, z1, b),
                pt(ri, z0 + 0.012, b),
            ],
            inside,
        )
        m.face([(x, y, z0), pt(r, z0, b), pt(r, z0, a)], key)
        m.face(
            [(x, y, z0 + 0.012), pt(ri, z0 + 0.012, a), pt(ri, z0 + 0.012, b)], inside
        )
    profile = [
        (
            0.063 + 0.005 * math.cos(j * math.pi / 4),
            z1 + 0.005 * math.sin(j * math.pi / 4),
        )
        for j in range(5)
    ]
    for (radius, z), (rr, zz) in zip(profile, profile[1:]):
        for i in range(count):
            a = i * math.tau / count
            b = (i + 1) * math.tau / count
            m.face(
                [pt(radius, z, a), pt(radius, z, b), pt(rr, zz, b), pt(rr, zz, a)], rim
            )
    for a in (0, math.pi / 4, math.pi / 2):
        m.segment(
            (x + 0.069 * math.cos(a), y + 0.069 * math.sin(a), z0 + 0.015),
            (x + 0.069 * math.cos(a), y + 0.069 * math.sin(a), z1 - 0.012),
            0.0025,
            rib,
            4,
        )


def pull(m, cx, z, width, front, key):
    xs = [cx - width / 2 + i * width / 10 for i in range(11)]
    upper = [z + 0.010 + 0.012 * ((x - cx) / (width / 2)) ** 2 for x in xs]
    lower = [
        h - 0.004 - 0.018 * (1 - ((x - cx) / (width / 2)) ** 2)
        for x, h in zip(xs, upper)
    ]
    for i in range(10):
        x0, x1 = xs[i : i + 2]
        a, b = upper[i : i + 2]
        c, d = lower[i : i + 2]
        m.face([(x0, front, c), (x0, front, a), (x1, front, b), (x1, front, d)], key)
        m.face(
            [
                (x0, front - 0.003, c),
                (x1, front - 0.003, d),
                (x1, front - 0.003, b),
                (x0, front - 0.003, a),
            ],
            key,
        )
        m.face(
            [
                (x0, front - 0.003, a),
                (x1, front - 0.003, b),
                (x1, front, b),
                (x0, front, a),
            ],
            key,
        )
        m.face(
            [
                (x0, front - 0.003, c),
                (x0, front, c),
                (x1, front, d),
                (x1, front - 0.003, d),
            ],
            key,
        )
    m.face(
        [
            (xs[0], front - 0.003, lower[0]),
            (xs[0], front - 0.003, upper[0]),
            (xs[0], front, upper[0]),
            (xs[0], front, lower[0]),
        ],
        key,
    )
    m.face(
        [
            (xs[-1], front - 0.003, lower[-1]),
            (xs[-1], front, lower[-1]),
            (xs[-1], front, upper[-1]),
            (xs[-1], front - 0.003, upper[-1]),
        ],
        key,
    )


def rounded_tray(m, key, z0, z1):
    points = []
    radius = 0.035
    for cx, cy, start in (
        (0.425, 0.270, 0),
        (-0.425, 0.270, 90),
        (-0.425, -0.270, 180),
        (0.425, -0.270, 270),
    ):
        for i in range(5):
            a = math.radians(start + i * 90 / 4)
            points.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    m.face([(x, y, z0) for x, y in points[::-1]], key)
    m.face([(x, y, z1) for x, y in points], key)
    for i, (x, y) in enumerate(points):
        a, b = points[(i + 1) % len(points)]
        m.face([(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], key)


def hook(m, x, y, key):
    points = [(x - 0.011, y, 1.467), (x - 0.011, y, 1.434)]
    points.extend(
        (x + 0.011 * math.cos(t), y, 1.434 + 0.011 * math.sin(t))
        for t in [math.pi + i * math.pi / 4 for i in range(1, 5)]
    )
    points.append((x + 0.011, y, 1.450))
    for a, b in zip(points, points[1:]):
        m.segment(a, b, 0.0028, key, 4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "Complete Medical Shelves2 source_art is required for observed opposite-side finishes"
        )
    white = PREFIX + "source_white"
    cyan = PREFIX + "source_cyan"
    if white not in images:
        reference = source_art["shisan_otherfurniture_38"][1]
        for key, bounds in ((white, (10, 90, 20, 100)), (cyan, (24, 26, 42, 34))):
            patch = reference.crop(bounds).convert("RGBA")
            if min(patch.getchannel("A").getdata()) < 240:
                raise ValueError("Medical paint crop crosses transparent margin")
            patch.putalpha(255)
            images[key] = ImageEnhance.Brightness(patch).enhance(
                1.27 if key == white else 1.05
            )
    silver = material(images, PREFIX + "steel", (165, 179, 172))
    chrome = material(images, PREFIX + "bright_rail", (218, 224, 220))
    pull_blue = material(images, PREFIX + "pulls", (72, 139, 165))
    canister = material(images, PREFIX + "canister_paint", (230, 234, 231))
    fork = material(images, PREFIX + "caster_fork", (205, 211, 205))
    light = material(images, PREFIX + "paper_canisters", (224, 229, 226))
    dark = material(images, PREFIX + "gaps", (47, 58, 56))
    olive = material(images, PREFIX + "side_bins", (87, 92, 69))
    rib = material(images, PREFIX + "bin_ribs", (151, 156, 122))
    rubber = material(images, PREFIX + "caster_tires", (83, 90, 81))
    rail_blue = PREFIX + "blue_rail_finish"
    images.setdefault(rail_blue, images[cyan])
    m = Mesh()
    m.box(-0.414, 0.414, -0.275, 0.275, 0.290, 1.245, white)
    rounded_tray(m, cyan, 0.290, 0.325)
    rounded_tray(m, cyan, 1.245, 1.280)
    for x in (-0.414, 0.414):
        for y in (-0.288, 0.288):
            m.frustum(x, y, 0.315, 0.020, 0.020, 0.950, cyan, 8)
    for (z0, z1), z in zip(
        (
            (0.330, 0.725),
            (0.725, 0.982),
            (0.982, 1.066),
            (1.066, 1.148),
            (1.148, 1.232),
        ),
        (0.622, 0.826, 1.030, 1.107, 1.184),
    ):
        m.box(-0.385, 0.385, 0.275, 0.280, z0 + 0.00015, z1 - 0.00015, white)
        pull(
            m,
            0.027 if props["Facing"] == "S" else -0.028,
            z,
            0.315 if props["Facing"] == "S" else 0.300,
            0.284,
            pull_blue,
        )
    # Low blue guards and a taller stainless five-hook rail.
    for x in (-0.44, 0.44):
        path = [(x, -0.285, 1.28), (x, -0.285, 1.320)]
        path.extend(
            (x, -0.260 + 0.025 * math.cos(a), 1.320 + 0.025 * math.sin(a))
            for a in [math.pi - i * math.pi / 8 for i in range(1, 5)]
        )
        path.append((x, 0.220, 1.345))
        path.extend(
            (x, 0.220 + 0.025 * math.cos(a), 1.320 + 0.025 * math.sin(a))
            for a in [math.pi / 2 - i * math.pi / 8 for i in range(1, 5)]
        )
        path.append((x, 0.245, 1.28))
        for a, b in zip(path, path[1:]):
            m.segment(a, b, 0.007, rail_blue, 6)
    rail_start = len(m.faces)
    m.segment((0.47, -0.285, 1.28), (0.47, -0.285, 1.453), 0.007, chrome, 8)
    # A bent rail carries five source-observed open hooks; its other end is free.
    bend = [
        (0.445 + 0.025 * math.cos(t), -0.285, 1.453 + 0.025 * math.sin(t))
        for t in [i * math.pi / 8 for i in range(5)]
    ]
    for a, b in zip(bend, bend[1:]):
        m.segment(a, b, 0.007, chrome, 8)
    m.segment((-0.035, -0.285, 1.478), (0.445, -0.285, 1.478), 0.007, chrome, 8)
    for x in (0.015, 0.105, 0.195, 0.285, 0.375):
        hook(m, x, -0.277, chrome)
    if props["Facing"] == "E":
        for i in range(rail_start, len(m.faces)):
            ps, key, uv = m.faces[i]
            m.faces[i] = ([(x, y, z - 0.024) for x, y, z in ps], key, uv)
    # Known right side: canister rack above two open utility/waste containers.
    accessory_start = len(m.faces)
    for y in (-0.08, 0.055, 0.19):
        m.frustum(0.50, y, 0.955, 0.060, 0.060, 0.190, canister, 12)
        m.frustum(0.50, y, 1.145, 0.063, 0.063, 0.022, canister, 12)
    m.box(0.423, 0.585, -0.145, 0.255, 0.928, 0.943, silver)
    for y in (-0.145, 0.255):
        m.segment((0.423, y, 0.94), (0.585, y, 0.94), 0.005, silver, 4)
        m.segment((0.585, y, 0.94), (0.585, y, 1.015), 0.005, silver, 4)
    for z in (0.967, 1.015):
        m.segment((0.585, -0.145, z), (0.585, 0.255, z), 0.003, silver, 4)
    for y in (-0.145, -0.045, 0.055, 0.155, 0.255):
        m.segment((0.585, y, 0.943), (0.585, y, 1.015), 0.003, silver, 4)
    for y in (0.015, 0.175):
        round_bin(m, 0.55, y, olive, chrome, dark, rib)
        m.box(0.423, 0.548, y - 0.030, y + 0.030, 0.420, 0.440, silver)
    if props["Facing"] == "E":
        for i in range(accessory_start, len(m.faces)):
            ps, key, uv = m.faces[i]
            m.faces[i] = ([(x - 0.035, y - 0.03, z) for x, y, z in ps], key, uv)
    # Known opposite side: an open wire basket with real grid holes.
    m.box(-0.510, -0.423, -0.100, 0.260, 0.520, 0.530, silver)
    # Expanded-metal diamonds, clipped to the basket face; every gap is real.
    for slope in (-1, 1):
        for intercept in [i * 0.045 for i in range(8, 24)]:
            pts = []
            for y in (-0.10, 0.26):
                z = slope * y + intercept
                if 0.530 <= z <= 0.735:
                    pts.append((-0.510, y, z))
            for z in (0.530, 0.735):
                y = (z - intercept) / slope
                if -0.10 <= y <= 0.26:
                    pts.append((-0.510, y, z))
            if len(pts) == 2 and math.dist(pts[0], pts[1]) > 0.006:
                m.segment(pts[0], pts[1], 0.0036, silver, 4)
    for y in (-0.10, 0.26):
        m.segment((-0.510, y, 0.530), (-0.510, y, 0.735), 0.0045, silver, 4)
        m.segment((-0.510, y, 0.735), (-0.423, y, 0.735), 0.0045, silver, 4)
        m.segment((-0.423, y, 0.530), (-0.423, y, 0.735), 0.0045, silver, 4)
        for z in (0.565, 0.610, 0.655, 0.700):
            m.segment((-0.510, y, z), (-0.423, y, z), 0.0036, silver, 4)
    m.segment((-0.510, -0.10, 0.735), (-0.510, 0.26, 0.735), 0.0045, silver, 4)
    # The opposite source view shows a blank white panel above the wire basket.
    m.box(-0.540, -0.522, -0.095, 0.230, 0.735, 0.940, light)
    m.box(-0.525, -0.413, 0.045, 0.075, 0.923, 0.945, silver)
    # Four real swivel caster forks carry the bottom frame to the floor.
    contacts = (
        ((-0.34, -0.20), (0.29, -0.35), (-0.46, 0.135), (0.29, 0.135))
        if props["Facing"] == "S"
        else ((-0.29, -0.34), (0.37, -0.20), (-0.29, 0.135), (0.45, 0.24))
    )
    for i, (x, y) in enumerate(contacts):
        angle = (-15, 20, 5, -22)[i]
        wheel = Mesh()
        rounded_wheel(wheel, rubber)
        cylinder_y(wheel, 0, -0.029, 0.075, 0.026, 0.058, silver, 8)
        for yy in (-0.039, 0.027):
            fork_plate(wheel, yy, yy + 0.012, fork)
        wheel.box(-0.032, 0.032, -0.040, 0.040, 0.226, 0.244, fork)
        mount_x = max(-0.425, min(0.425, x))
        mount_y = max(-0.27, min(0.27, y))
        dx, dy = mount_x - x, mount_y - y
        a = math.radians(-angle)
        lx, ly = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(
            a
        )
        swivel(wheel, lx, ly, fork)
        m.add(wheel.transformed(angle, dx=x, dy=y))
    for i, (ps, key, uv) in enumerate(m.faces):
        m.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    m.smooth({canister, olive, rubber, chrome, rail_blue})
    rotation = 0 if props["Facing"] == "S" else 270
    dx, dy = (0.09, -0.07) if rotation == 0 else (-0.08, 0.09)
    m = m.transformed(rotation, dx=dx, dy=dy)
    paper = Mesh()
    x0, x1, y0, y1 = (
        (-0.37539505575, -0.00039505575, -0.34414505575, -0.14883255575)
        if rotation == 0
        else (-0.33633255575, -0.14102005575, 0.15585494425, 0.51522994425)
    )
    paper.box(x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, 1.28, 1.346, dark)
    paper.box(x0, x1, y0, y1, 1.346, 1.352, light)
    for i, (ps, key, uv) in enumerate(paper.faces):
        paper.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    m.add(paper)
    return (
        m,
        "Blue/white five-drawer medical trolley, canisters, paired open bins, opposite wire basket, hooked top rail and four casters",
    )
