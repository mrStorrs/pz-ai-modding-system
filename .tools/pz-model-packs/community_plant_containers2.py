"""Source-fitted finite garden containers and individually built plant forms."""

import math
import random
import hashlib

from PIL import Image

from model_geometry import Mesh


PREFIX = "community_plant_containers2_"
OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"DylansGardenStuff02_{index}" for index in (2, 3, *range(14, 36), 4, 5, 6, 7)}
TRAYS = set(range(16, 32))
RACKS = {32, 33, 34, 35}
URN = {3, 4, 5, 6, 7}
SQUARE = {2, 14, 15}


def _mat(images, key, source, predicate, fallback):
    from statistics import median

    name = PREFIX + key
    if name in images:
        return name
    sources = source if isinstance(source, (tuple, list)) else (source,)
    pixels = [
        p[:3]
        for art in sources
        for p in art.getdata()
        if p[3] >= 128 and predicate(p[:3])
    ]
    color = (
        tuple(round(median(p[c] for p in pixels)) for c in range(3))
        if pixels
        else tuple(fallback)
    )
    images[name] = Image.new("RGBA", (1, 1), color + (255,))
    return name


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _scale_xy(mesh, factor, shift):
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [(x * factor + shift, y * factor + shift, z) for x, y, z in points],
            material,
            uv,
        )
    return out


def _hollow_rect(mesh, cx, cy, hx, hy, z0, z1, wall, wood, soil, rim):
    """Open topped shell with an interior floor and no sealed top face."""
    outer = [
        (cx - hx, cy - hy),
        (cx + hx, cy - hy),
        (cx + hx, cy + hy),
        (cx - hx, cy + hy),
    ]
    inner = [
        (cx - hx + wall, cy - hy + wall),
        (cx + hx - wall, cy - hy + wall),
        (cx + hx - wall, cy + hy - wall),
        (cx - hx + wall, cy + hy - wall),
    ]
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        ia, ib = inner[i], inner[j]
        # Outer and inner walls have opposite winding.
        mesh.face(
            [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
            wood,
        )
        soil_z = z1 - wall * 0.65
        mesh.face(
            [
                (ib[0], ib[1], z0 + wall),
                (ia[0], ia[1], z0 + wall),
                (ia[0], ia[1], soil_z),
                (ib[0], ib[1], soil_z),
            ],
            wood,
        )
        mesh.face(
            [
                (ib[0], ib[1], soil_z),
                (ia[0], ia[1], soil_z),
                (ia[0], ia[1], z1),
                (ib[0], ib[1], z1),
            ],
            wood,
        )
        mesh.face(
            [
                (a[0], a[1], z1),
                (b[0], b[1], z1),
                (ib[0], ib[1], z1),
                (ia[0], ia[1], z1),
            ],
            rim,
        )
    mesh.face(
        [
            (cx - hx, cy - hy, z0),
            (cx - hx, cy + hy, z0),
            (cx + hx, cy + hy, z0),
            (cx + hx, cy - hy, z0),
        ],
        wood,
    )
    mesh.face(
        [
            (inner[0][0], inner[0][1], z0 + wall),
            (inner[1][0], inner[1][1], z0 + wall),
            (inner[2][0], inner[2][1], z0 + wall),
            (inner[3][0], inner[3][1], z0 + wall),
        ],
        soil,
    )
    _box(
        mesh,
        (
            cx - hx + wall - 0.0005,
            cx + hx - wall + 0.0005,
            cy - hy + wall - 0.0005,
            cy + hy - wall + 0.0005,
            z0 + wall - 0.001,
            z1 - wall * 0.65,
        ),
        soil,
    )


def _tray(mesh, cx, cy, zbase, hx, hy, soil, wood, rim):
    # Four short feet are joined into the tray underside and touch the floor.
    for x in (cx - hx * 0.83, cx + hx * 0.83):
        for y in (cy - hy * 0.72, cy + hy * 0.72):
            _box(
                mesh,
                (x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, zbase + 0.035),
                wood,
            )
    _hollow_rect(mesh, cx, cy, hx, hy, zbase, zbase + 0.19, 0.045, wood, soil, rim)


def _urn(mesh, stone, rim, soil):
    # Tapered block-built stone body, thick rolled lip and real open mouth.
    cx = cy = 0
    sides = 12
    rings = [(0, 0.43), (0.18, 0.56), (0.53, 0.62), (0.68, 0.53), (0.74, 0.53)]
    outer = []
    for z, r in rings:
        outer.append(
            [
                (
                    cx + r * math.cos(i * math.tau / sides),
                    cy + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    mesh.face(list(reversed(outer[0])), stone)
    for a, b in zip(outer, outer[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], stone)
    inner = [
        (
            cx + 0.39 * math.cos(i * math.tau / sides),
            cy + 0.39 * math.sin(i * math.tau / sides),
            0.70,
        )
        for i in range(sides)
    ]
    top = outer[-1]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([top[i], top[j], inner[j], inner[i]], rim)
    mesh.torus(0, 0, 0.72, 0.47, 0.065, rim, sides=16, rings=5)
    inner_bottom = [
        (
            cx + 0.35 * math.cos(i * math.tau / sides),
            cy + 0.35 * math.sin(i * math.tau / sides),
            0.26,
        )
        for i in range(sides)
    ]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([inner[i], inner[j], inner_bottom[j], inner_bottom[i]], stone)
    mesh.face(inner_bottom, soil)
    # Raised individually rounded masonry blocks form the visibly coursed outer wall.
    for row, (z, r) in enumerate(
        ((0.17, 0.51), (0.31, 0.58), (0.46, 0.62), (0.59, 0.58))
    ):
        count = 10
        for i in range(count):
            theta = (i + (row % 2) * 0.5) * math.tau / count
            brick = Mesh()
            brick.ellipsoid(0, 0, 0, 0.17, 0.055, 0.08, stone, sides=6, rings=3)
            brick = brick.transformed(
                math.degrees(theta) + 90,
                dx=r * math.cos(theta),
                dy=r * math.sin(theta),
                dz=z,
            )
            mesh.add(brick)


def _urn_soil(mesh, material):
    sides = 16
    lower = [
        (
            0.35 * math.cos(i * math.tau / sides),
            0.35 * math.sin(i * math.tau / sides),
            0.259,
        )
        for i in range(sides)
    ]
    upper = [
        (
            0.36 * math.cos(i * math.tau / sides),
            0.36 * math.sin(i * math.tau / sides),
            0.65,
        )
        for i in range(sides)
    ]
    mesh.face(list(reversed(lower)), material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.face(upper, material)


def _leaf(
    mesh,
    x,
    y,
    z,
    length,
    width,
    angle,
    green,
    thick=0.012,
    tilt=0,
    sides=4,
    rings=3,
    lobed=False,
):
    from community_plant_containers1 import _leaf_blade

    axis = (
        math.cos(angle) * math.cos(tilt),
        math.sin(angle) * math.cos(tilt),
        math.sin(tilt),
    )
    start = tuple(c - v * length * 0.46 for c, v in zip((x, y, z), axis))
    end = tuple(c + v * length * 0.46 for c, v in zip((x, y, z), axis))
    _leaf_blade(mesh, start, end, width, thick, green, lobed=lobed)
    return start


def _petal(mesh, x, y, z, r, angle, color):
    c, s = math.cos(angle), math.sin(angle)
    outline = (
        (0, 0),
        (0.35, -0.45),
        (0.80, -0.45),
        (1.10, 0),
        (0.80, 0.45),
        (0.35, 0.45),
    )
    ring = [
        (x + c * a * r - s * b * r, y + s * a * r + c * b * r, z) for a, b in outline
    ]
    for sign in (-1, 1):
        pole = (x + c * 0.55 * r, y + s * 0.55 * r, z + sign * 0.006)
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            ids = (i, j) if sign > 0 else (j, i)
            mesh.face([ring[k] for k in ids] + [pole], color)


def _flower_flat(mesh, x, y, z, kind, mats, scale=1):
    if kind in ("sunflower", "daisy"):
        petal = mats["yellow"] if kind == "sunflower" else mats["white"]
        center = mats["ochre"] if kind == "sunflower" else mats["yellow"]
        count = 9 if kind == "sunflower" else 7
        for i in range(count):
            _petal(
                mesh,
                x,
                y,
                z,
                (0.10 if kind == "sunflower" else 0.04) * scale,
                i * math.tau / count,
                petal,
            )
        mesh.ellipsoid(
            x,
            y,
            z + 0.008,
            (0.045 if kind == "sunflower" else 0.012) * scale,
            (0.045 if kind == "sunflower" else 0.012) * scale,
            0.018 * scale,
            center,
            sides=6,
            rings=3,
        )
    elif kind == "pink":
        for i in range(5):
            tone = mats["pink_light"] if i in (0, 3) else mats["pink"]
            _petal(mesh, x, y, z, 0.095 * scale, i * math.tau / 5, tone)
        mesh.ellipsoid(
            x,
            y,
            z + 0.009,
            0.014 * scale,
            0.014 * scale,
            0.012 * scale,
            mats["yellow"],
            sides=4,
            rings=2,
        )
    elif kind == "blue":
        for i in range(5):
            _petal(mesh, x, y, z, 0.075 * scale, i * math.tau / 5, mats["blueflower"])
        mesh.ellipsoid(
            x,
            y,
            z + 0.006,
            0.012 * scale,
            0.012 * scale,
            0.012 * scale,
            mats["yellow"],
            sides=4,
            rings=2,
        )
    else:
        mesh.ellipsoid(
            x,
            y,
            z,
            0.025 * scale,
            0.022 * scale,
            0.024 * scale,
            mats["purple"],
            sides=6,
            rings=3,
        )


def _flower(mesh, x, y, z, kind, mats, scale=1):
    head = Mesh()
    _flower_flat(head, 0, 0, 0, kind, mats, scale)
    phase = math.sin(31.0 * x + 47.0 * y + 19.0 * z)
    angle = 0.2 if kind == "sunflower" else 0.30 + 0.18 * phase
    c, t = math.cos(angle), math.sin(angle)
    azimuth = math.pi * 0.25 if kind == "sunflower" else phase * math.pi
    u, v = math.cos(azimuth), math.sin(azimuth)
    for ps, key, uv in head.faces:
        mesh.face(
            [
                (
                    x + (a * c + h * t) * u - b * v,
                    y + (a * c + h * t) * v + b * u,
                    z - a * t + h * c,
                )
                for a, b, h in ps
            ],
            key,
            uv,
        )


def _iris_plant(mesh, x, y, z0, z1, mats, rng):
    from community_plant_containers1 import _leaf_blade

    mesh.segment((x, y, z0 - 0.001), (x, y, z1), 0.004, mats["stem"], sides=4)
    for tier in range(7):
        fraction = 0.10 + tier * 0.10
        base = (x, y, z0 + (z1 - z0) * fraction)
        angle = 0.5 + tier * 1.05 + rng.uniform(-0.15, 0.15)
        for side in (-1, 1):
            direction = angle + (math.pi if side < 0 else 0)
            length = rng.uniform(0.21, 0.31) * (1 - 0.3 * fraction)
            tip = (
                x + math.cos(direction) * length,
                y + math.sin(direction) * length,
                base[2] + rng.uniform(0.04, 0.10),
            )
            _leaf_blade(
                mesh,
                base,
                tip,
                0.087,
                0.004,
                mats["leaflight"] if tier % 3 else mats["leaf"],
            )
    for i in range(4):
        angle = i * math.tau / 4 + 0.3
        base = (x, y, z0 + 0.003)
        tip = (x + math.cos(angle) * 0.23, y + math.sin(angle) * 0.23, z0 + 0.07)
        _leaf_blade(mesh, base, tip, 0.09, 0.004, mats["leaf"])
    for tier in (0, 1):
        angle = rng.random() * math.tau
        base = (
            (x, y, z1 - 0.02)
            if tier == 0
            else (x + math.cos(angle) * 0.055, y + math.sin(angle) * 0.055, z1 - 0.21)
        )
        if tier:
            mesh.segment((x, y, z1 - 0.30), base, 0.0025, mats["stem"], sides=3)
        for j in range(3):
            a = angle + j * math.tau / 3
            tip = (
                base[0] + math.cos(a) * 0.035,
                base[1] + math.sin(a) * 0.035,
                base[2] + (0.055 if j == 0 else -0.075),
            )
            _leaf_blade(mesh, base, tip, 0.025, 0.003, mats["blueflower"])


def _broad_urn_plant(mesh, mats):
    from community_plant_containers1 import _leaf_blade

    rng = random.Random(7183)
    for i in range(32):
        angle = i * 2.3999632297
        radius = 0.27 * math.sqrt((i + 0.5) / 32)
        root = (0.02 * math.cos(angle), 0.02 * math.sin(angle), 0.648)
        top = (
            radius * math.cos(angle),
            radius * math.sin(angle),
            1.20 - 0.32 * (radius / 0.27) ** 2 + rng.uniform(-0.02, 0.02),
        )
        mesh.segment(root, top, 0.004, mats["stem"], sides=3)
        for t in (0.55, 0.80, 1.0):
            base = tuple(root[k] + (top[k] - root[k]) * t for k in range(3))
            for side in (-1, 1):
                a = angle + side * 0.9 + (math.pi if i % 3 == 0 else 0)
                length = rng.uniform(0.12, 0.18)
                end = (
                    base[0] + math.cos(a) * length,
                    base[1] + math.sin(a) * length,
                    base[2] + rng.uniform(-0.025, 0.04),
                )
                _leaf_blade(
                    mesh,
                    base,
                    end,
                    rng.uniform(0.10, 0.14),
                    0.008,
                    mats["leaflight"] if (i + side) % 3 else mats["leaf"],
                )

    for i in range(16):
        angle = i * math.tau / 16 + 0.1
        root = (0.02 * math.cos(angle), 0.02 * math.sin(angle), 0.648)
        base = (0.12 * math.cos(angle), 0.12 * math.sin(angle), 0.79)
        end = (0.32 * math.cos(angle), 0.32 * math.sin(angle), 0.80)
        mesh.segment(root, base, 0.003, mats["stem"], sides=3)
        _leaf_blade(
            mesh, base, end, 0.12, 0.007, mats["leaflight"] if i % 3 else mats["leaf"]
        )


def _lavender_plant(mesh, x, y, z0, z1, mats, rng):
    height = z1 - z0
    stem = mats["stem"]
    top = (x, y, z1)
    mesh.segment((x, y, z0), top, 0.005, stem, sides=4)
    for i in range(14):
        angle = i * 2.3999632297 + rng.uniform(-0.12, 0.12)
        fraction = 0.12 + 0.05 * i
        root = (x, y, z0 + height * fraction)
        reach = (0.31 - 0.18 * fraction) * rng.uniform(0.85, 1.12)
        tip = (
            x + reach * math.cos(angle),
            y + reach * math.sin(angle),
            z0 + height * (0.62 + fraction * 0.51),
        )
        mesh.segment(root, tip, 0.0044, stem, sides=3)
        for j in range(5):
            t = 0.24 + j * 0.17
            base = tuple(a + (b - a) * t for a, b in zip(root, tip))
            direction = angle + (-0.8 if j % 2 else 0.8)
            end = (
                base[0] + 0.071 * math.cos(direction),
                base[1] + 0.071 * math.sin(direction),
                base[2] + 0.095,
            )
            _tiny_blade(mesh, base, end, 0.028, 0.002, mats["leaf"])
        if i % 2 == 0:
            mesh.ellipsoid(*tip, 0.018, 0.016, 0.031, mats["purple"], sides=4, rings=2)
    mesh.ellipsoid(*top, 0.018, 0.016, 0.029, mats["purple"], sides=4, rings=2)


def _plant_stem(mesh, x, y, z0, z1, mats, rng, style, scale=1):
    if style == "spike":
        return _iris_plant(mesh, x, y, z0, z1, mats, rng)
    if style == "lavender":
        return _lavender_plant(mesh, x, y, z0, z1, mats, rng)
    stem = mats["stem"]

    def supported_leaf(*args, **kwargs):
        base = _leaf(*args, **kwargs)
        anchor = (x, y, min(z1, max(z0, base[2])))
        if math.dist(base, anchor) > 0.0056 * scale:
            mesh.segment(anchor, base, 0.0025 * scale, stem, sides=3)

    mesh.segment((x, y, z0), (x, y, z1), 0.008 * scale, stem, sides=6)
    if style in (
        "sunflower",
        "upright",
        "seedling",
        "daisy",
        "leafy",
    ):
        leaf_count = {
            "sunflower": 12,
            "upright": 5,
            "seedling": 3,
            "daisy": 12,
            "leafy": 8,
        }[style]
        for i in range(leaf_count):
            if style in ("sunflower", "daisy"):
                fraction = 0.10 + 0.78 * i / max(1, leaf_count - 1)
            elif style == "leafy":
                fraction = 0.25 + i * 0.08
            else:
                fraction = 0.25 + i * 0.12
            z = z0 + (z1 - z0) * fraction
            side = -1 if i % 2 else 1
            angle = (
                (i * math.tau / leaf_count + rng.uniform(-0.15, 0.15))
                if style == "leafy"
                else (
                    (i * 2.3999632297 + rng.uniform(-0.2, 0.2))
                    if style in ("sunflower", "daisy")
                    else rng.uniform(-0.45, 0.45) + (0 if side > 0 else math.pi)
                )
            )
            reach = (
                0.17
                if style == "sunflower"
                else (
                    0.15
                    if style == "leafy"
                    else (
                        0.12
                        if style == "lavender"
                        else 0.16 if style == "daisy" else 0.13
                    )
                )
            )
            width = (
                0.12
                if style == "sunflower"
                else (
                    0.07
                    if style == "lavender"
                    else 0.085 if style in ("leafy", "daisy") else 0.065
                )
            )
            lx = x + reach * 0.70 * scale * math.cos(angle)
            ly = y + reach * 0.70 * scale * math.sin(angle)
            supported_leaf(
                mesh,
                lx,
                ly,
                z,
                reach * 1.55 * scale,
                width * scale,
                angle,
                mats["leaf"],
                0.009 * scale,
                tilt=0.18,
                lobed=style in ("leafy", "daisy"),
            )
    if style == "sunflower":
        _flower(mesh, x, y, z1, "sunflower", mats, 1.0 * scale)
    elif style == "daisy":
        _flower(mesh, x, y, z1, "daisy", mats, 0.82 * scale)
        for side in (-1, 1):
            branch_z = z0 + (z1 - z0) * rng.uniform(0.52, 0.78)
            bx = x + side * 0.09 * scale
            by = y + rng.uniform(-0.025, 0.025)
            mesh.segment(
                (x, y, branch_z),
                (bx, by, branch_z + 0.10 * scale),
                0.005 * scale,
                stem,
                sides=5,
            )
            supported_leaf(
                mesh,
                bx - side * 0.045,
                by,
                branch_z + 0.035,
                0.105 * scale,
                0.038 * scale,
                0 if side > 0 else math.pi,
                mats["leaf"],
                0.008 * scale,
            )
            _flower(mesh, bx, by, branch_z + 0.10 * scale, "daisy", mats, 0.55 * scale)
    elif style == "pink":
        _flower(mesh, x, y, z1, "pink", mats, 0.8 * scale)
    elif style == "blue":
        _flower(mesh, x, y, z1, "blue", mats, 0.82 * scale)


def _plant_group(mesh, variant, trays, mats):
    rng = random.Random(90417 + variant * 37)
    if variant in (20, 27):
        style, height, count = "lavender", 0.98, 2
        if variant == 27:
            height = 1.02
    elif variant in (21, 26):
        style, height, count = "sunflower", 1.10, 2
        if variant == 26:
            height = 1.00
    elif variant in (18, 29, 3):
        style, height, count = "daisy", 0.56, 2
        if variant == 18:
            height = 0.64
        if variant == 29:
            height = 0.64
        if variant == 3:
            height = 1.24
    elif variant in (23, 24):
        style, height, count = "spike", 0.78, 2
        if variant == 24:
            height = 0.78
    elif variant in (22, 25):
        style, height, count = "pink", 0.38, 20
        if variant == 25:
            height = 0.51
    elif variant in (17, 30):
        style, height, count = "seedling", 0.18, 2
    elif variant in (19, 28):
        style, height, count = "leafy", 0.40, 2
    else:
        style, height, count = "upright", 0.46, 2
    if style == "sunflower":
        observed = {
            21: (
                (37.57, 116.89, -0.28),
                (64.59, 107.87, -0.28),
                (96.59, 116.16, 0.28),
                (61.72, 134.67, 0.28),
            ),
            26: (
                (61.41, 106.87, -0.28),
                (88.43, 115.89, -0.28),
                (29.41, 115.16, 0.28),
                (64.28, 133.67, 0.28),
            ),
        }
        for u, v, cy in observed[variant]:
            fixed = cy * 0.91 + 0.045
            if variant == 21:
                wx = fixed
                wy = wx - (u - 64) / 64
                raw_x = (wy - 0.045) / 0.91
            else:
                wy = fixed
                wx = wy + (u - 64) / 64
                raw_x = (wx - 0.045) / 0.91
            head_z = (224 + 32 * (wx + wy) - v) / 78.383666
            _plant_stem(mesh, raw_x, cy, 0.19475, head_z, mats, rng, style)
        return
    for cx, cy, zsoil, hx, hy in trays:
        if style == "pink":
            for i in range(count):
                x = cx - 0.36 + (i % 5) * 0.18 + rng.uniform(-0.01, 0.01)
                offset_y = -0.15 + (i // 5) * 0.10 + rng.uniform(-0.008, 0.008)
                y = cy + offset_y
                radius2 = (((x - cx) / 0.40) ** 2 + (offset_y / 0.16) ** 2) / 2
                z = zsoil + max(0.095, 0.26 - 0.18 * radius2)
                mesh.segment((x, y, zsoil), (x, y, z), 0.004, mats["stem"], sides=3)
                _flower(mesh, x, y, z, "pink", mats, rng.uniform(0.85, 1.1))
                _leaf(
                    mesh,
                    x,
                    y,
                    z - 0.02,
                    0.08,
                    0.045,
                    rng.random() * math.tau,
                    mats["leaf"],
                    0.008,
                )
                for tier in (0.65,):
                    angle = rng.random() * math.tau
                    _leaf(
                        mesh,
                        x,
                        y,
                        zsoil + (z - zsoil) * tier,
                        0.12,
                        0.07,
                        angle,
                        mats["leaf"],
                        0.006,
                    )
            continue
        for i in range(count):
            x = (
                cx
                + (-0.28 + (0.56 * i / max(1, count - 1)))
                + rng.uniform(-0.025, 0.025)
            )
            y = cy + rng.uniform(-hy * 0.42, hy * 0.42)
            z0 = zsoil
            z1 = z0 + height * rng.uniform(0.82, 1.10)
            _plant_stem(
                mesh,
                x,
                y,
                z0,
                z1,
                mats,
                rng,
                style,
                scale=1 if style != "seedling" else 0.9,
            )


def _topiary(mesh, mats, variant, top=1.50):
    rng = random.Random(302 + variant)
    is_urn = variant == 3
    soil = 0.65 if is_urn else 0.49775
    bottom = 0.79 if is_urn else 0.595
    width = 1.20 if is_urn else 1.07
    mesh.segment(
        (0, 0, soil - 0.005), (0, 0, bottom + 0.04), 0.028, mats["stem"], sides=6
    )
    profile = (
        (0.0, 0.25),
        (0.09, 0.354),
        (0.28, 0.365),
        (0.49, 0.32),
        (0.69, 0.255),
        (0.88, 0.155),
        (1.0, 0.022),
    )
    n = 16
    rings = [
        [
            (
                width * r * math.cos(i * math.tau / n),
                width * r * math.sin(i * math.tau / n),
                bottom + (top - bottom) * t,
            )
            for i in range(n)
        ]
        for t, r in profile
    ]
    colors = mats["evergreen"]
    mesh.face(rings[0][::-1], mats["evergreen_core"])
    for low, high in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            mesh.face([low[i], low[j], high[j], high[i]], mats["evergreen_core"])
    mesh.face(rings[-1], mats["evergreen_core"])
    for row, (left, right) in enumerate(zip(profile, profile[1:])):
        t0, r0 = left
        t1, r1 = right
        count = (
            (15, 29, 32, 29, 25, 15)[row] if is_urn else (18, 36, 42, 38, 29, 16)[row]
        )
        for i in range(count):
            f = rng.uniform(0.10, 0.96)
            t = t0 + (t1 - t0) * f
            theta = (i * 2.3999632297 + row * 0.9) % math.tau
            radius = width * (r0 + (r1 - r0) * f)
            z = bottom + (top - bottom) * t
            colors_at_tier = colors[min(3, int((1 - t) * 4))]
            green = colors_at_tier[(i + i // 7) % 3]
            size = rng.uniform(0.048, 0.071)
            leaf = Mesh()
            leaf.ellipsoid(
                0, 0, 0, size * 0.70, size, size * 0.48, green, sides=5, rings=3
            )
            mesh.add(
                leaf.transformed(
                    math.degrees(theta),
                    dx=(radius - 0.009) * math.cos(theta),
                    dy=(radius - 0.009) * math.sin(theta),
                    dz=z,
                )
            )


def _square_pot(mesh, wood, rim, soil):
    # Hollow wood planter with a wide cap, inner walls and a visible soil bed.
    _hollow_rect(mesh, 0, 0, 0.40, 0.40, 0, 0.54, 0.065, wood, soil, rim)


def _cube_sign(mesh, variant, mats):
    thickness = (0.361, 0.391)
    width = (-0.21, 0.33)
    x, y = (thickness, width) if variant == 14 else (width, thickness)
    _box(mesh, (*x, *y, 0.529, 1.395), mats["marker"])


def _tiny_blade(mesh, start, end, width, thickness, material):
    import numpy as np

    a = np.array(start, dtype=float)
    b = np.array(end, dtype=float)
    axis = b - a
    axis /= np.linalg.norm(axis)
    across = np.cross((0, 0, 1), axis)
    across /= np.linalg.norm(across)
    normal = np.cross(axis, across)
    ring = (
        a,
        a + (b - a) * 0.4 - across * width * 0.5,
        b,
        a + (b - a) * 0.4 + across * width * 0.5,
    )
    outline = ((0, 0.5), (0.4, 0), (1, 0.5), (0.4, 1))
    for sign in (-1, 1):
        pole = (a + b) * 0.5 + normal * thickness * sign
        for i in range(4):
            j = (i + 1) % 4
            ids = (i, j) if sign > 0 else (j, i)
            mesh.face(
                [ring[k] for k in ids] + [pole],
                material,
                [outline[k] for k in ids] + [(0.5, 0.5)],
            )


def _rack(mesh, variant, mats):
    from community_plant_containers1 import _leaf_blade

    first_rack_face = len(mesh.faces)
    post_faces = {}
    levels = ((-0.328125, 1.0), (0.0, 0.59), (0.328125, 0.225))
    cy, hx, hy, wall = 0.004, 0.17, 0.42, 0.035
    for level_index, (cx, soil_z) in enumerate(levels):
        top = soil_z + wall * 0.65
        _hollow_rect(
            mesh,
            cx,
            cy,
            hx,
            hy,
            0.03 if level_index == 2 else top - 0.15,
            top,
            wall,
            mats["wood"],
            mats["soil"],
            mats["rim"],
        )
    for column, (x, height) in enumerate(
        (
            (-0.498125, 1.05275),
            (-0.1640625, 1.05275),
            (0.1640625, 0.64275),
        )
    ):
        for y in (cy - hy, cy + hy):
            first = len(mesh.faces)
            _box(
                mesh,
                (x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, height),
                mats["wood"],
            )
            post_faces.update(
                {i: (column, y > cy, height) for i in range(first, len(mesh.faces))}
            )
    if variant in (32, 33):
        rng = random.Random(3217 + variant)
        for level, (cx, soil_z) in enumerate(levels):
            bush = (variant == 32 and level == 2) or (variant == 33 and level == 1)
            count = 20 if bush else 40 if level == 0 else 90
            tones = mats["bed_tones"][level]
            for i in range(count):
                x = cx + rng.uniform(-0.10, 0.10)
                y = cy + rng.uniform(-0.35, 0.35)
                height = (
                    rng.uniform(0.09, 0.14)
                    if bush
                    else (
                        rng.uniform(0.018, 0.035)
                        if level == 0
                        else rng.uniform(0.035, 0.05)
                    )
                )
                top = (x, y, soil_z + height)
                mesh.segment(
                    (x, y, soil_z - 0.002),
                    top,
                    0.003 if bush else 0.0015,
                    mats["stem"],
                    sides=3,
                )
                for tier in (0.35, 0.6, 0.85) if bush else (0.8,):
                    base = (x, y, soil_z + height * tier)
                    angle = rng.random() * math.tau
                    for side in (-1, 1):
                        direction = angle + (math.pi if side < 0 else 0)
                        length = (
                            rng.uniform(0.08, 0.11)
                            if bush
                            else (
                                rng.uniform(0.018, 0.032)
                                if level == 0
                                else rng.uniform(0.03, 0.045)
                            )
                        )
                        end = (
                            x + math.cos(direction) * length,
                            y + math.sin(direction) * length,
                            base[2] + (0.012 if bush else 0.004),
                        )
                        (_leaf_blade if bush else _tiny_blade)(
                            mesh,
                            base,
                            end,
                            (
                                rng.uniform(0.04, 0.06)
                                if bush
                                else 0.014 if level == 0 else 0.025
                            ),
                            0.002,
                            tones[(i + side + int(tier * 10)) % 3],
                        )
    # Joint source/foot fitting preserves projected tray planes while keeping real feet at Z0.
    depth = 0.04
    dz = 64 * depth / 78.383666
    for i in range(first_rack_face, len(mesh.faces)):
        ps, key, uv = mesh.faces[i]
        if i in post_faces:
            column, near, height = post_faces[i]
            dx = (0.03, 0.02, 0.02)[column]
            dy = 0.02 if near else -0.02
            dh = -0.04 if column < 2 else -0.0325
            points = [
                (x + depth + dx, y + depth + dy, z * (height + dz + dh) / height)
                for x, y, z in ps
            ]
        else:
            points = [(x + depth, y + depth, z + dz) for x, y, z in ps]
        mesh.faces[i] = (points, key, uv)
    if variant in (33, 35):
        mesh.faces = [
            ([(y, x, z) for x, y, z in ps[::-1]], key, uv[::-1])
            for ps, key, uv in mesh.faces
        ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    _validate_source(name, props, values, image, source_art)

    def source_of(idx):
        return image

    output_images = images
    images = {}
    cube_art = source_of(2)
    trough_art = source_of(16)
    urn_art = source_of(4)
    rack_art = source_of(35)
    foliage_ids = (17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30)
    foliage = [source_of(i) for i in foliage_ids]
    flower_art = foliage + [source_of(4), source_of(5), source_of(6)]
    wood = _mat(
        images,
        "wood",
        trough_art,
        lambda c: c[0] > 75 and c[1] > 45 and c[0] > c[1] * 1.15 and c[1] > c[2] * 1.12,
        (112, 74, 43),
    )
    rim = _mat(
        images,
        "woodedge",
        trough_art,
        lambda c: c[0] > 88 and c[1] > 52 and c[0] > c[1] * 1.18 and c[1] > c[2] * 1.14,
        (145, 96, 53),
    )
    soil = _mat(
        images,
        "soil",
        trough_art,
        lambda c: c[0] > 55
        and c[0] > c[1] * 1.12
        and c[1] > c[2] * 1.12
        and c[0] < 120,
        (75, 52, 26),
    )
    urnsoil = _mat(
        images,
        "urnsoil",
        source_of(4),
        lambda c: c[0] > c[1] * 1.05 and c[1] > c[2] * 1.04 and 45 < c[0] < 135,
        (80, 56, 32),
    )
    cube_wood = _mat(
        images,
        "cube_wood",
        cube_art,
        lambda c: c[0] > 78
        and c[1] > 55
        and c[2] > 35
        and c[0] > c[1] * 1.05
        and c[1] > c[2] * 1.02,
        (117, 92, 66),
    )
    cube_rim = _mat(
        images,
        "cube_rim",
        cube_art,
        lambda c: c[0] > 95 and c[0] > c[1] * 1.35 and c[1] > c[2] * 1.10,
        (150, 74, 61),
    )
    cube_soil = _mat(
        images,
        "cube_soil",
        cube_art,
        lambda c: c[0] > c[1] * 1.08 and c[1] > c[2] * 1.08 and 20 < c[0] < 115,
        (68, 47, 27),
    )
    rackwood = _mat(
        images,
        "rackwood",
        rack_art,
        lambda c: c[0] > 70 and c[1] > 45 and c[0] > c[1] * 1.08 and c[1] > c[2] * 1.03,
        (114, 83, 55),
    )
    rackrim = _mat(
        images,
        "rackrim",
        rack_art,
        lambda c: c[0] > c[1] * 1.12 and c[1] > c[2] * 1.03 and c[0] > 65,
        (133, 98, 59),
    )
    racksoil = _mat(
        images,
        "racksoil",
        rack_art,
        lambda c: c[0] > c[1] * 1.05 and c[1] > c[2] * 1.03 and 20 < c[0] < 120,
        (75, 61, 39),
    )
    stone = _mat(
        images,
        "stone",
        urn_art,
        lambda c: abs(c[0] - c[1]) < 22 and abs(c[1] - c[2]) < 25 and 60 < c[0] < 140,
        (110, 106, 99),
    )
    stone_rim = _mat(
        images,
        "stonerim",
        urn_art,
        lambda c: abs(c[0] - c[1]) < 22 and abs(c[1] - c[2]) < 25 and c[0] > 155,
        (178, 174, 158),
    )
    green = _mat(
        images,
        "leaf",
        foliage,
        lambda c: c[1] > c[0] * 1.08 and c[1] > c[2] * 1.02 and 45 < c[1] < 150,
        (75, 108, 53),
    )
    darkgreen = _mat(
        images,
        "leafdark",
        foliage,
        lambda c: c[1] > c[0] * 1.02 and c[1] > c[2] * 1.01 and c[0] < 78,
        (42, 70, 32),
    )
    lightgreen = _mat(
        images,
        "leaflight",
        foliage,
        lambda c: c[1] > c[0] * 1.10 and c[1] > 65 and c[1] < 165,
        (105, 139, 63),
    )
    pink = _mat(
        images,
        "pink",
        flower_art,
        lambda c: c[0] > c[1] * 1.17 and c[2] > c[1] * 1.05 and c[0] > 105,
        (196, 91, 143),
    )
    pink_light = _mat(
        images,
        "pink_light",
        flower_art,
        lambda c: c[0] > 185 and c[0] > c[1] * 1.17 and c[2] > c[1] * 1.05,
        (214, 121, 168),
    )
    yellow = _mat(
        images,
        "yellow",
        flower_art,
        lambda c: c[0] > c[1] * 1.02 and c[1] > c[2] * 1.35 and c[0] > 140,
        (222, 191, 44),
    )
    ochre = _mat(
        images,
        "ochre",
        flower_art,
        lambda c: c[0] > c[1] * 1.2 and c[1] > c[2] * 1.1,
        (139, 90, 44),
    )
    blueflower = _mat(
        images,
        "blueflower",
        flower_art,
        lambda c: c[2] > c[0] * 1.1 and c[2] > c[1] * 1.02,
        (118, 122, 188),
    )
    white = _mat(images, "white", flower_art, lambda c: min(c) > 145, (205, 207, 191))
    purple = _mat(
        images,
        "purple",
        flower_art,
        lambda c: c[2] > c[1] * 1.08 and c[0] > c[1] * 1.12,
        (130, 89, 156),
    )
    stem = _mat(
        images,
        "stem",
        foliage,
        lambda c: c[1] > c[0] * 1.08 and 45 < c[1] < 145,
        (77, 103, 53),
    )
    marker = _mat(images, "marker", cube_art, lambda c: min(c) > 175, (214, 211, 184))
    markerblue = _mat(
        images,
        "markerblue",
        cube_art,
        lambda c: c[2] > c[0] * 1.1 and c[2] > c[1] * 1.08,
        (50, 100, 145),
    )
    marker_green = _mat(
        images,
        "markergreen",
        cube_art,
        lambda c: c[1] > c[0] * 1.1 and c[1] > c[2] * 1.08,
        (91, 118, 77),
    )
    red = _mat(
        images,
        "red",
        flower_art,
        lambda c: c[0] > c[1] * 1.5 and c[0] > c[2] * 1.3 and c[0] > 100,
        (177, 54, 66),
    )
    mats = {
        "wood": wood,
        "rim": rim,
        "soil": soil,
        "urnsoil": urnsoil,
        "cube_wood": cube_wood,
        "cube_rim": cube_rim,
        "cube_soil": cube_soil,
        "rackwood": rackwood,
        "rackrim": rackrim,
        "racksoil": racksoil,
        "leaf": green,
        "leafdark": darkgreen,
        "leaflight": lightgreen,
        "pink": pink,
        "pink_light": pink_light,
        "red": red,
        "yellow": yellow,
        "ochre": ochre,
        "blueflower": blueflower,
        "white": white,
        "purple": purple,
        "stem": stem,
        "marker": marker,
        "blue": markerblue,
        "marker_green": marker_green,
    }
    if index in (2, 3, 14, 15):
        from statistics import median

        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(image, (values[4], values[5]))
        mats["evergreen"] = []
        for tier, (top, bottom) in enumerate(
            ((95, 120), (120, 145), (145, 172), (172, 195))
        ):
            pixels = sorted(
                (r, g, b)
                for r, g, b, a in canvas.crop((0, top, 128, bottom)).getdata()
                if a >= 128 and g > r * 1.09 and g > b * 1.7
            )
            if len(pixels) < 3:
                raise ValueError("Missing clipped-crown reference color tier")
            tones = []
            for i in range(3):
                picked = pixels[len(pixels) * i // 3 : len(pixels) * (i + 1) // 3]
                color = tuple(round(median(p[c] for p in picked)) for c in range(3))
                material = f"{PREFIX}evergreen_{tier}_{i}"
                images[material] = Image.new("RGBA", (1, 1), color + (255,))
                tones.append(material)
            mats["evergreen"].append(tones)
        core = PREFIX + "evergreen_core"
        images[core] = images[mats["evergreen"][2][1]]
        mats["evergreen_core"] = core
    mesh = Mesh()
    if index in TRAYS:
        trays = []
        for cy in (-0.28, 0.28):
            _tray(mesh, 0, cy, 0.035, 0.51, 0.25, soil, wood, rim)
            trays.append((0, cy, 0.19475, 0.43, 0.18))
        if index not in (16, 31):
            _plant_group(mesh, index, trays, mats)
        mesh = _scale_xy(mesh, 0.91, 0.045)
        if index < 24:
            mesh.faces = [
                ([(y, x, z) for x, y, z in ps[::-1]], key, uv[::-1])
                for ps, key, uv in mesh.faces
            ]
        form = "paired open wooden planting troughs"
    elif index in RACKS:
        # Rack-source finish differs slightly from the low troughs.
        mats.update(
            wood=rackwood, rim=rackrim, soil=green if index in (34, 35) else racksoil
        )
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(image, (values[4], values[5]))
        mats["bed_tones"] = []
        from statistics import median

        for tier, (lo, hi) in enumerate(((104, 151), (152, 196), (193, 242))):
            is_crop = (index, tier) in ((32, 1), (33, 2))
            pixels = sorted(
                [
                    p[:3]
                    for p in canvas.crop((0, lo, 128, hi)).getdata()
                    if p[3] >= 128
                    and p[1] > p[0] * 1.01
                    and p[1] >= p[2] * 0.90
                    and (not is_crop or (p[2] > p[0] and p[1] > 95))
                ],
                key=sum,
            )
            tones = []
            for tone in range(3):
                part = pixels[len(pixels) * tone // 3 : len(pixels) * (tone + 1) // 3]
                color = (
                    tuple(round(median(v[c] for v in part)) for c in range(3))
                    if part
                    else (70, 100, 55)
                )
                key = (
                    PREFIX
                    + ("bed_cool_" if is_crop else "bed_")
                    + str(lo)
                    + "_"
                    + str(tone)
                )
                images[key] = Image.new("RGBA", (1, 1), color + (255,))
                tones.append(key)
            mats["bed_tones"].append(tones)
        liner = source_art[f"DylansGardenStuff02_{34 if index in (32, 34) else 35}"][1]
        mats["soil"] = _mat(
            images,
            "soil_green",
            liner,
            lambda c: c[1] > c[0] * 1.08 and c[2] < c[1] * 0.40,
            (78, 91, 29),
        )
        _rack(mesh, index, mats)
        form = "three tier open wooden seedling rack"
    elif index in URN:
        _urn(mesh, stone, stone, urnsoil)
        _urn_soil(mesh, urnsoil)
        # Content-specific planted crowns emerge from the stone urn mouth.
        if index in (4, 5):
            colors = {4: "pink", 5: "blue"}[index]
            rng = random.Random(index * 103)

            for i in range(19):
                angle = i * 2.3999632297 + 0.3
                r = math.sqrt((i + 0.5) / 19) * 0.30
                x = r * math.cos(angle)
                y = r * math.sin(angle)
                z = 0.813 + rng.uniform(-0.01, 0.025) - 0.02 * (r / 0.30) ** 2
                mesh.segment((x, y, 0.648), (x, y, z), 0.004, stem, sides=5)
                _flower(mesh, x, y, z, colors, mats, rng.uniform(0.93, 1.16))
                _leaf(mesh, x, y, z - 0.035, 0.115, 0.067, angle, mats["leaf"], 0.009)
        elif index == 6:
            rng = random.Random(618)

            for i in range(16):
                angle = i * 2.3999632297
                r = math.sqrt((i + 0.5) / 16) * 0.31
                x = r * math.cos(angle)
                y = r * math.sin(angle)
                z = 0.82 + rng.uniform(-0.02, 0.055)
                mesh.segment((x, y, 0.648), (x, y, z), 0.004, stem, sides=5)
                outer = mats["red"] if i % 2 else mats["pink_light"]
                for j in range(5):
                    _petal(mesh, x, y, z, 0.062, angle + j * math.tau / 5, outer)
                mesh.ellipsoid(
                    x, y, z + 0.006, 0.033, 0.033, 0.023, outer, sides=5, rings=3
                )
                for j in range(3):
                    _petal(
                        mesh,
                        x,
                        y,
                        z + 0.018,
                        0.037,
                        angle + j * math.tau / 3,
                        mats["pink"],
                    )
                _leaf(mesh, x, y, z - 0.025, 0.115, 0.068, angle, green, 0.009)
                _leaf(
                    mesh, x, y, z - 0.047, 0.119, 0.059, angle + 1.7, lightgreen, 0.008
                )
                if i % 2:
                    tip = (x * 0.89, y * 0.89, z - 0.017)
                    mesh.segment((x, y, z - 0.07), tip, 0.0026, stem, sides=3)
                    mesh.ellipsoid(*tip, 0.015, 0.015, 0.011, white, sides=4, rings=2)
        elif index == 7:
            first = len(mesh.faces)
            _broad_urn_plant(mesh, mats)
            for i in range(first, len(mesh.faces)):
                ps, key, uv = mesh.faces[i]
                mesh.faces[i] = (
                    [(x * 1.45, y * 1.45, 0.65 + (z - 0.65) * 1.15) for x, y, z in ps],
                    key,
                    uv,
                )

        else:
            _topiary(mesh, mats, index, top=1.68)
        mesh = _scale_xy(mesh, 0.80, 0.06)
        form = "open circular stone urn with rooted planting"
    else:
        _square_pot(mesh, cube_wood, cube_rim, cube_soil)
        growth_start = len(mesh.faces)
        _topiary(mesh, mats, index, top=1.43 if index in (14, 15) else 1.55)
        if index in (14, 15):
            # The plant marker has a real backing. Keep the crown clear of that plane.
            for fi in range(growth_start, len(mesh.faces)):
                points, material, uv = mesh.faces[fi]
                if index == 14:
                    points = [(0.85 * x - 0.032, y, z) for x, y, z in points]
                else:
                    points = [(x, 0.85 * y - 0.032, z) for x, y, z in points]
                mesh.faces[fi] = (points, material, uv)
            _cube_sign(mesh, index, mats)
        form = "square raised planter with clipped evergreen topiary"
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    mesh = _finish_owned(mesh, canvas, images, name)
    uniform = set()
    for key in {key for ps, key, uv in mesh.faces}:
        field = images[key]
        if field.size != (1, 1) and all(lo == hi for lo, hi in field.getextrema()):
            images[key] = Image.new("RGBA", (1, 1), field.getpixel((0, 0)))
            uniform.add(key)
    mesh.faces = [
        (ps, key, [(0.5, 0.5)] * len(ps) if key in uniform else uv)
        for ps, key, uv in mesh.faces
    ]
    aliases = {}
    for key in sorted({key for ps, key, uv in mesh.faces}):
        field = images[key]
        identity = hashlib.sha256(
            repr((field.mode, field.size)).encode() + field.tobytes()
        ).hexdigest()
        shared = PREFIX + "material_" + identity
        output_images.setdefault(shared, field)
        aliases[key] = shared
    mesh.faces = [(ps, aliases[key], uv) for ps, key, uv in mesh.faces]
    return mesh, form


def _finish_owned(mesh, canvas, images, name):
    from projected_solid_finish import finish_source_surfaces
    from community_plant_containers1 import _owned_leaf_grain
    import numpy as np

    def role(key):
        for marker in ("observed_", "inferred_"):
            if marker in key:
                key = key.split(marker, 1)[1]
        raw = key.removeprefix(PREFIX)
        if raw.startswith("soil_green"):
            return "green_liner"
        if any(word in raw for word in ("wood", "cube_rim", "rackrim")):
            return "wood"
        if "soil" in raw:
            return "soil"
        if raw.startswith("stone"):
            return "stone"
        if raw.startswith("bed_cool_"):
            return "cool_crop"
        if raw.startswith("bed_"):
            return "crop_leaf"
        if raw.startswith("evergreen_core"):
            return "evergreen_core"
        if raw.startswith("evergreen_"):
            return "evergreen"
        if raw.startswith("leaf"):
            return "leaf"
        if raw.startswith("stem"):
            return "stem"
        for tag in (
            "markerblue",
            "marker_green",
            "marker",
            "blueflower",
            "pink_light",
            "pink",
            "red",
            "yellow",
            "ochre",
            "white",
            "purple",
        ):
            if raw.startswith(tag):
                return tag
        raise ValueError("Missing explicit garden material ownership rule: " + raw)

    def owns(key, pixel):
        r, g, b, a = pixel
        kind = role(key)
        if kind == "wood":
            return r > g * 1.08 and g > b * 1.18 and r < 200
        if kind == "soil":
            return r >= g * 1.08 and g > b * 1.18 and r < 140
        if kind == "stone":
            return (
                r >= g * 0.99 and abs(r - g) < 25 and abs(g - b) < 30 and 30 < r < 205
            )
        if kind == "evergreen":
            return False
        if kind == "evergreen_core":
            return g > r * 1.09 and g > b * 1.7
        if kind == "crop_leaf":
            return g > r * 1.01 and g >= b * 0.90
        if kind == "cool_crop":
            return b > r and g > 95 and g > b
        if kind == "green_liner":
            return g > r * 1.08 and b < g * 0.40
        if kind in ("leaf", "marker_green"):
            return g > r * 1.01 and g > b * 1.02
        if kind == "stem":
            return (g > r * 1.01 and g > b * 1.02) or (r > g * 1.08 and g > b * 1.08)
        if kind in ("blueflower", "markerblue"):
            return b > r * 1.03 and b > g * 1.01
        if kind == "pink_light":
            return r > 185 and r > g * 1.17 and b > g * 1.05
        if kind in ("pink", "purple"):
            return r > g * 1.08 and b > g * 1.02
        if kind == "red":
            return r > g * 1.35 and r > b * 1.15
        if kind in ("yellow", "ochre"):
            return r >= g * 0.95 and g > b * 1.3 and r > 80
        if kind == "marker":
            return (
                (min(r, g, b) > 115 and max(r, g, b) - min(r, g, b) < 45)
                or (b > r * 1.10 and b > g * 0.95)
                or (g > r * 1.11 and 0.58 * g <= b <= 0.73 * g and 76 < r < 106)
            )
        if kind == "white":
            return min(r, g, b) > 120 and max(r, g, b) - min(r, g, b) < 45
        raise ValueError(kind)

    triangles = Mesh()
    leaf_uv = []
    for ps, key, uv in mesh.faces:
        kind = role(key)
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            points = [ps[k] for k in ids]
            material = key
            if kind in (
                "wood",
                "soil",
                "green_liner",
                "marker",
                "markerblue",
                "marker_green",
            ):
                normal = np.cross(
                    np.array(points[1]) - points[0], np.array(points[2]) - points[0]
                )
                axis = int(np.abs(normal).argmax())
                material = (
                    key + "_axis_" + str(axis) + ("p" if normal[axis] > 0 else "m")
                )
                images.setdefault(material, images[key])
            triangles.face(points, material, [uv[k] for k in ids])
            leaf_uv.append([uv[k] for k in ids])
    used = {k for ps, k, uv in triangles.faces}
    finish_source_surfaces(
        triangles,
        canvas,
        images,
        PREFIX + name + "_finish_",
        accept_source_pixel=owns,
        uniform_materials={
            k
            for k in used
            if role(k)
            in (
                "leaf",
                "crop_leaf",
                "cool_crop",
                "evergreen",
                "stem",
                "pink",
                "pink_light",
                "blueflower",
                "red",
                "purple",
            )
        },
    )
    grain = _owned_leaf_grain(canvas.tobytes())
    if grain is not None:
        field, _ = grain
        for key in {k for ps, k, uv in triangles.faces if role(k) == "leaf"}:
            base = images[key].getpixel((0, 0))
            paint = Image.new("RGBA", field.size)
            paint.putdata(
                [
                    tuple(min(255, max(0, round(c * (1 + amount)))) for c in base[:3])
                    + (255,)
                    for amount in field.getdata()
                ]
            )
            images[key] = paint
    triangles.faces = [
        (
            ps,
            key,
            (
                leaf_uv[i]
                if grain is not None and role(key) == "leaf"
                else [(0.5, 0.5)] * len(ps) if images[key].size == (1, 1) else uv
            ),
        )
        for i, (ps, key, uv) in enumerate(triangles.faces)
    ]
    return triangles


def _validate_source(name, props, values, image, source_art):
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original != SOURCE[name]["properties"]
        or list(values) != SOURCE[name]["values"]
        or image.size != tuple(SOURCE[name]["values"][2:4])
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE[name]["rgba_sha256"]
    ):
        raise ValueError("Original garden container source changed")
    if source_art is None or NAMES - source_art.keys():
        raise ValueError("Complete original garden container artwork is required")
    for n in sorted(NAMES):
        v, im = source_art[n]
        if (
            list(v) != SOURCE[n]["values"]
            or im.size != tuple(SOURCE[n]["values"][2:4])
            or im.mode != "RGBA"
            or hashlib.sha256(im.tobytes()).hexdigest() != SOURCE[n]["rgba_sha256"]
        ):
            raise ValueError("Matching original garden container artwork changed")


SOURCE = {
    "DylansGardenStuff02_14": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [221, 716, 105, 145, 11, 104, 128, 256],
        "rgba_sha256": "b81ecc3d555d16dd352742f39fcb6ae0b19048b04c32aa30c45c87d1d95073cd",
    },
    "DylansGardenStuff02_15": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [110, 762, 105, 146, 11, 104, 128, 256],
        "rgba_sha256": "c4fd7a0e3762334079d01ee652b7c0b02c910c5a508d76aab4e785f0241ae373",
    },
    "DylansGardenStuff02_16": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [0, 437, 117, 73, 5, 181, 128, 256],
        "rgba_sha256": "fdb65fc935d22be45d103bb95e29957dec75f1652b02abb87e356c9152f14a60",
    },
    "DylansGardenStuff02_17": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [252, 237, 117, 75, 5, 179, 128, 256],
        "rgba_sha256": "c1f937ff24f6860aabfcaf60d6c18d3faeb4c379637cb350c78c9cb468398d1d",
    },
    "DylansGardenStuff02_18": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [384, 0, 122, 102, 0, 152, 128, 256],
        "rgba_sha256": "bf28f5779416ef158c830fda63d199594a9a2658b7fe1edbbbf488beaf20f989",
    },
    "DylansGardenStuff02_19": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [259, 0, 123, 92, 5, 162, 128, 256],
        "rgba_sha256": "daeb984b93aa919442e4d7eb2c7635b39cb699e81b556b197c610961ed92c2fa",
    },
    "DylansGardenStuff02_2": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [0, 866, 105, 148, 13, 98, 128, 256],
        "rgba_sha256": "e349b39efe62af959c714ce9cc00940189eb92dea0f680295658cc349090a1ff",
    },
    "DylansGardenStuff02_20": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [259, 94, 122, 141, 0, 113, 128, 256],
        "rgba_sha256": "3be32eb3f95d254df2462dfa5b78a3d74491545ccabfefb74a9a883447aa783b",
    },
    "DylansGardenStuff02_21": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [123, 296, 117, 153, 5, 101, 128, 256],
        "rgba_sha256": "21388bae5e41047baba5346d6d549bafa45ddbc29abe07d67c27e13ce3fd8543",
    },
    "DylansGardenStuff02_22": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [130, 210, 120, 84, 5, 170, 128, 256],
        "rgba_sha256": "efed702a6efa24b4951ee360f3006639943fdcb49d122b0f9dfc14bb27a86e4e",
    },
    "DylansGardenStuff02_23": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [383, 104, 121, 122, 1, 132, 128, 256],
        "rgba_sha256": "f5dca81abb18e2ab47598ce949ee8844550f28a1a08f26e070025df62443ba78",
    },
    "DylansGardenStuff02_24": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [380, 379, 121, 123, 4, 131, 128, 256],
        "rgba_sha256": "431cd06e357905f4fa2339f0b366447e058b8b34ec87f3a67b865eb91a2e2034",
    },
    "DylansGardenStuff02_25": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [251, 405, 121, 82, 3, 172, 128, 256],
        "rgba_sha256": "01cc8906898dfe21ecd467e08c853f827df01977ef2245c78bafac06cc0b8a7a",
    },
    "DylansGardenStuff02_26": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [511, 0, 119, 154, 4, 100, 128, 256],
        "rgba_sha256": "8cd86befb4600a0742955db03cb8b2bf6949f1a8e5db9dc5469412268ee6f0f4",
    },
    "DylansGardenStuff02_27": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [0, 168, 124, 142, 3, 112, 128, 256],
        "rgba_sha256": "00d3299c713dabc623010ff11d833967d0238d78fc9a7d992d6d98d5d439fbdf",
    },
    "DylansGardenStuff02_28": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [632, 0, 119, 88, 4, 166, 128, 256],
        "rgba_sha256": "49f0f050ae53351ad5be17fb942f0b350d998ff7258d18ed6be120e98567eac0",
    },
    "DylansGardenStuff02_29": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [380, 274, 122, 103, 4, 151, 128, 256],
        "rgba_sha256": "a97394253e08add773444c01714377b00b980443b5b3caf35e6ca51b1c2134a4",
    },
    "DylansGardenStuff02_3": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [437, 626, 94, 152, 16, 91, 128, 256],
        "rgba_sha256": "704024f936dbcc006f7cf1d494c9d1017fcb7a8af812f1de0805331f2d19b47a",
    },
    "DylansGardenStuff02_30": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [508, 156, 119, 76, 3, 178, 128, 256],
        "rgba_sha256": "1d78ad3e24e0e3d5bd7696225648bcf260a77ad664459700a360642152fbdb9f",
    },
    "DylansGardenStuff02_31": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
        },
        "values": [632, 90, 119, 75, 4, 179, 128, 256],
        "rgba_sha256": "4788780ba115aa4e07a321d19cc0d20629346b118af453f66c8ee853bd0eb4e7",
    },
    "DylansGardenStuff02_32": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [384, 134, 122, 138, 3, 114, 128, 256],
        "rgba_sha256": "c7490941fc277366c34bf9fed3df20c3116fcca7ecf16d0ef9653686e15fd1e5",
    },
    "DylansGardenStuff02_33": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [130, 0, 125, 138, 1, 113, 128, 256],
        "rgba_sha256": "48fee6b01d612d3dcbbb1db0c148b0d36780bbc693d036a1217c57e58204eca1",
    },
    "DylansGardenStuff02_34": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [130, 140, 124, 138, 1, 114, 128, 256],
        "rgba_sha256": "02cc55ec45a7b5d531fa59b6a499b5da83ae3ba86dafb8378e9899a00a580b50",
    },
    "DylansGardenStuff02_35": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [257, 0, 125, 138, 1, 113, 128, 256],
        "rgba_sha256": "0d26090ba500ed0ec4c693d227791fdbcb8c4f552e2774508be8fc7e603327a5",
    },
    "DylansGardenStuff02_4": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [0, 221, 121, 106, 0, 140, 128, 256],
        "rgba_sha256": "48f12b1084fb54bb6f3ee26ce51a30866d0b22fc450e6a2524826a6d3d6d4342",
    },
    "DylansGardenStuff02_5": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [0, 329, 121, 106, 0, 140, 128, 256],
        "rgba_sha256": "2fc79f619418900ca2662275247daed7fe72924881e466b9c253d77c48dece41",
    },
    "DylansGardenStuff02_6": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [554, 548, 94, 107, 16, 139, 128, 256],
        "rgba_sha256": "42446a5fbbbe674ca79b9ba2b0a01a09d0a5f21afd47d01eb178614cf031bdea",
    },
    "DylansGardenStuff02_7": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Plant Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [217, 863, 94, 124, 16, 119, 128, 256],
        "rgba_sha256": "af2632a69571787ed546071d61ef1126cbbbac5ef0451afa5d0eb4868f84a42b",
    },
}
