"""Source-finished garden props for DylansGardenStuff02_48 and _53."""

import math
import hashlib
import random
from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"DylansGardenStuff02_48", "DylansGardenStuff02_53"}
PREFIX = "community_garden_objects2_"
TAU = math.tau


def _unit(v):
    n = math.sqrt(sum(q * q for q in v))
    if n <= 1e-12:
        raise ValueError("zero-length direction")
    return tuple(q / n for q in v)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _face(mesh, points, material, outward, uv=None):
    normal = _cross(
        tuple(points[1][i] - points[0][i] for i in range(3)),
        tuple(points[2][i] - points[0][i] for i in range(3)),
    )
    if _dot(normal, outward) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _box(mesh, center, size, material):
    x, y, z = center
    w, d, h = size
    x0, x1 = x - w / 2, x + w / 2
    y0, y1 = y - d / 2, y + d / 2
    z0, z1 = z - h / 2, z + h / 2
    a, b, c, e = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    f, g, j, k = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for points, n in [
        ([a, e, c, b], (0, 0, -1)),
        ([f, g, j, k], (0, 0, 1)),
        ([a, b, g, f], (0, -1, 0)),
        ([e, k, j, c], (0, 1, 0)),
        ([a, f, k, e], (-1, 0, 0)),
        ([b, c, j, g], (1, 0, 0)),
    ]:
        _face(mesh, points, material, n, uv)


def _tile(images, source_art, name, key, crop):
    from statistics import median

    values, trim = source_art[name]
    canvas = Image.new("RGBA", tuple(values[6:]))
    canvas.paste(trim, tuple(values[4:6]))
    pixels = [p[:3] for p in canvas.crop(crop).getdata() if p[3] >= 128]
    if "leaf" in key or "leaves" in key or "stem" in key:
        pixels = [
            p
            for p in pixels
            if p[1] >= p[0] * 0.90 and p[1] > p[2] * 1.15 and p[1] > 35
        ]
    if not pixels:
        raise ValueError("Missing owned garden coating " + key)
    if key.endswith("leaflight"):
        pixels = sorted(pixels, key=sum)[max(0, len(pixels) * 2 // 3) :]
    rgb = tuple(round(median(p[c] for p in pixels)) for c in range(3))
    images[key] = Image.new("RGBA", (1, 1), rgb + (255,))
    return key


def _materials(idx, source_art, images):
    name = f"DylansGardenStuff02_{idx}"
    p = PREFIX + str(idx) + "_"
    if idx == 48:
        return {
            "carton": _tile(
                images, source_art, name, p + "cardboard", (18, 206, 47, 223)
            ),
            "pot": _tile(
                images, source_art, name, p + "terracotta", (25, 173, 39, 183)
            ),
            "soil": _tile(images, source_art, name, p + "soil", (28, 164, 38, 170)),
            "leaf": _tile(images, source_art, name, p + "leaves", (89, 126, 108, 143)),
            "leaf_light": _tile(
                images, source_art, name, p + "leaflight", (96, 126, 109, 139)
            ),
            "stem": _tile(images, source_art, name, p + "stem", (94, 137, 105, 143)),
            "paper": _tile(
                images, source_art, name, p + "foldedpaper", (45, 155, 63, 169)
            ),
        }
    return {
        "carton": _tile(images, source_art, name, p + "cardboard", (46, 204, 70, 225)),
        "wood": _tile(images, source_art, name, p + "planterwood", (72, 176, 84, 185)),
        "soil": _tile(images, source_art, name, p + "soil", (76, 165, 84, 169)),
        "leaf": _tile(images, source_art, name, p + "leaves", (64, 155, 87, 171)),
        "leaf_light": _tile(
            images, source_art, name, p + "leaflight", (69, 155, 84, 169)
        ),
        "stem": _tile(images, source_art, name, p + "stem", (63, 163, 70, 168)),
        "pot": _tile(images, source_art, name, p + "darkpot", (41, 179, 49, 184)),
        "potsoil": _tile(images, source_art, name, p + "potsoil", (45, 178, 51, 182)),
    }


def _open_pot(
    mesh,
    x,
    y,
    z,
    r0,
    r1,
    height,
    wall,
    body,
    soil,
    sides=12,
    fill=True,
    interior=None,
    rim=None,
):
    """Closed hollow pottery shell with a real rim, inner wall and bottom."""
    sides = 24
    ri0 = max(0.012, r0 - wall)
    ri1 = max(0.014, r1 - wall)
    outer0 = [
        (
            x
            + (
                r0
                - (min(0.002, r0 * (1 - math.cos(TAU / sides)) * 0.7) if i % 2 else 0)
            )
            * math.cos(i * TAU / sides),
            y
            + (
                r0
                - (min(0.002, r0 * (1 - math.cos(TAU / sides)) * 0.7) if i % 2 else 0)
            )
            * math.sin(i * TAU / sides),
            z,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x
            + (
                r1
                - (min(0.002, r1 * (1 - math.cos(TAU / sides)) * 0.7) if i % 2 else 0)
            )
            * math.cos(i * TAU / sides),
            y
            + (
                r1
                - (min(0.002, r1 * (1 - math.cos(TAU / sides)) * 0.7) if i % 2 else 0)
            )
            * math.sin(i * TAU / sides),
            z + height,
        )
        for i in range(sides)
    ]
    base_thickness = min(0.018, height * 0.12)
    inner_z = z + base_thickness
    inner0 = [
        (
            x + ri0 * math.cos(i * TAU / sides),
            y + ri0 * math.sin(i * TAU / sides),
            inner_z,
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            x + ri1 * math.cos(i * TAU / sides),
            y + ri1 * math.sin(i * TAU / sides),
            z + height,
        )
        for i in range(sides)
    ]
    for i in range(sides):
        j = (i + 1) % sides
        radial = _unit(
            (math.cos((i + 0.5) * TAU / sides), math.sin((i + 0.5) * TAU / sides), 0.15)
        )
        _face(mesh, [outer0[i], outer0[j], outer1[j], outer1[i]], body, radial)
        _face(mesh, [outer1[i], outer1[j], inner1[j], inner1[i]], body, (0, 0, 1))
        _face(
            mesh,
            [inner1[i], inner1[j], inner0[j], inner0[i]],
            interior or body,
            tuple(-q for q in radial),
        )
    bottom = list(reversed(outer0))
    _face(mesh, bottom, body, (0, 0, -1))
    _face(mesh, inner0, interior or body, (0, 0, 1))
    mesh.torus(
        x,
        y,
        z + height - 0.006,
        (r1 + ri1) / 2,
        max(0.006, wall * 0.6),
        rim or body,
        sides=24,
        rings=6,
    )
    if fill:
        soil_top = z + height - 0.010
        base = inner_z - 0.001
        radius = ri0 + (ri1 - ri0) * (soil_top - inner_z) / (height - base_thickness)
        mesh.frustum(
            x, y, base, ri0 + 0.001, radius + 0.001, soil_top - base, soil, sides
        )
        return soil_top
    return inner_z


def _leaf(mesh, center, direction, normal, length, width, thick, material):
    u = _unit(direction)
    normal = tuple(normal[i] - u[i] * _dot(normal, u) for i in range(3))
    n = _unit(normal)
    v = _unit(_cross(n, u))
    outline = [
        (-0.5, 0),
        (-0.22, -0.5),
        (0.23, -0.45),
        (0.5, 0),
        (0.23, 0.45),
        (-0.22, 0.5),
    ]
    ring = [
        tuple(center[i] + u[i] * a * length + v[i] * b * width for i in range(3))
        for a, b in outline
    ]
    for sign in (-1, 1):
        tip = tuple(center[i] + n[i] * thick / 2 * sign for i in range(3))
        for j in range(len(ring)):
            _face(
                mesh,
                [ring[j], ring[(j + 1) % len(ring)], tip],
                material,
                tuple(sign * q for q in n),
            )


def _branch(mesh, a, b, material, radius=0.007):
    mesh.segment(a, b, radius, material, 6)


def _shrub(mesh, center, base_z, mats, seed):
    rng = random.Random(seed)
    cx, cy = center
    count = 48
    for i in range(count):
        angle = i * 2.3999632297 + rng.uniform(-0.12, 0.12)
        t = (i + 0.5) / count
        level = 2 * t - 1
        radius = 0.14 * math.sqrt(max(0, 1 - level * level)) * rng.uniform(0.88, 1.02)
        top = base_z + 0.285 + 0.27 * level
        end = (cx + math.cos(angle) * radius, cy + math.sin(angle) * radius, top)
        root = (
            cx + rng.uniform(-0.02, 0.02),
            cy + rng.uniform(-0.02, 0.02),
            base_z - 0.012,
        )
        mesh.segment(root, end, 0.006, mats["stem"], 4)
        for side in (-1, 1):
            direction = _unit(
                (
                    math.cos(angle + side * 0.70),
                    math.sin(angle + side * 0.70),
                    0.18 + rng.uniform(-0.06, 0.14),
                )
            )
            lateral = _unit((-direction[1], direction[0], 0))
            tilt = rng.uniform(-0.85, 0.85)
            normal = (lateral[0] * tilt, lateral[1] * tilt, 1)
            center = tuple(end[k] + direction[k] * 0.020 for k in range(3))
            material = mats["leaf_light"] if i % 4 == 0 else mats["leaf"]
            _leaf(mesh, center, direction, normal, 0.105, 0.080, 0.004, material)
            middle = tuple(
                (root[k] + end[k]) * 0.5 + direction[k] * 0.012 for k in range(3)
            )
            _leaf(mesh, middle, direction, normal, 0.100, 0.075, 0.004, material)


def _carton(mesh, center, size, mats, detail=True, slot=False):
    x, y, z = center
    w, d, h = size
    start = len(mesh.faces)
    _box(mesh, center, size, mats["carton"])
    for index in range(start, len(mesh.faces)):
        points, key, uv = mesh.faces[index]
        normal = _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
        axis = max(range(3), key=lambda i: abs(normal[i]))
        face = "xyz"[axis] + ("p" if normal[axis] > 0 else "m")
        mesh.faces[index] = (points, mats["carton_" + face], uv)
        if face == "yp":
            front_index = index
    if slot:
        from raccoon_juke_box import triangulate

        mesh.faces.pop(front_index)
        front_y = y + d / 2
        back_y = front_y - 0.015
        cx = x + 0.055
        cz = z + h / 2 - 0.085
        outer = [
            (x - w / 2, z - h / 2),
            (x + w / 2, z - h / 2),
            (x + w / 2, z + h / 2),
            (x - w / 2, z + h / 2),
        ]
        hole = [
            (cx + 0.032 * math.cos(i * TAU / 12), cz + 0.009 * math.sin(i * TAU / 12))
            for i in range(12)
        ]
        polygon, triangles = triangulate(outer, [hole[::-1]])
        for tri in triangles:
            _face(
                mesh,
                [(polygon[i][0], front_y, polygon[i][1]) for i in tri],
                mats["carton_yp"],
                (0, 1, 0),
            )
        _face(mesh, [(a, back_y, b) for a, b in hole], mats["grip"], (0, 1, 0))
        for a, b in zip(hole, hole[1:] + hole[:1]):
            inward = (cx - (a[0] + b[0]) / 2, 0, cz - (a[1] + b[1]) / 2)
            _face(
                mesh,
                [
                    (a[0], front_y, a[1]),
                    (b[0], front_y, b[1]),
                    (b[0], back_y, b[1]),
                    (a[0], back_y, a[1]),
                ],
                mats["grip"],
                inward,
            )
    if detail:
        # The source shows shut cardboard flaps and crease/tape lines, not an open box.
        top = z + h / 2
        _branch(
            mesh,
            (x - w * 0.46, y, top + 0.0015),
            (x + w * 0.46, y, top + 0.0015),
            mats["fold"],
            0.0025,
        )
        for side in (-1, 1):
            _branch(
                mesh,
                (x + side * w * 0.45, y - d * 0.46, top + 0.0015),
                (x + side * w * 0.45, y + d * 0.46, top + 0.0015),
                mats["fold"],
                0.002,
            )


def _planter(mesh, center, size, mats, wall=0.025, soil_gap=0.0255):
    x, y, z = center
    w, d, h = size
    base = z - h / 2
    top = z + h / 2
    outer = [
        (x - w / 2, y - d / 2),
        (x + w / 2, y - d / 2),
        (x + w / 2, y + d / 2),
        (x - w / 2, y + d / 2),
    ]
    inner = [
        (x - w / 2 + wall, y - d / 2 + wall),
        (x + w / 2 - wall, y - d / 2 + wall),
        (x + w / 2 - wall, y + d / 2 - wall),
        (x - w / 2 + wall, y + d / 2 - wall),
    ]
    ob = [(a, b, base) for a, b in outer]
    ot = [(a, b, top) for a, b in outer]
    ib = [(a, b, base + wall) for a, b in inner]
    it = [(a, b, top) for a, b in inner]
    _face(mesh, ob, mats["wood"], (0, 0, -1))
    _face(mesh, ib, mats["wood"], (0, 0, 1))
    for i in range(4):
        j = (i + 1) % 4
        radial = (
            (outer[i][0] + outer[j][0]) / 2 - x,
            (outer[i][1] + outer[j][1]) / 2 - y,
            0,
        )
        _face(mesh, [ob[i], ob[j], ot[j], ot[i]], mats["wood"], radial)
        _face(mesh, [ot[i], ot[j], it[j], it[i]], mats["wood"], (0, 0, 1))
        _face(
            mesh, [it[i], it[j], ib[j], ib[i]], mats["wood"], tuple(-q for q in radial)
        )
    soil_base = base + wall - 0.001
    soil_top = top - soil_gap
    _box(
        mesh,
        (x, y, (soil_base + soil_top) / 2),
        (w - 2 * wall + 0.002, d - 2 * wall + 0.002, soil_top - soil_base),
        mats["soil"],
    )
    return soil_top


def _variegated_plant(mesh, center, base_z, mats):
    rng = random.Random(8053)
    cx, cy = center
    for leaf in range(20):
        angle = leaf * 2.39996323
        direction = (math.cos(angle), math.sin(angle), 0)
        perp = (-direction[1], direction[0], 0)
        outer = leaf >= 8
        reach = rng.uniform(0.18, 0.24) if outer else rng.uniform(0.08, 0.14)
        rise = rng.uniform(0.10, 0.24) if outer else rng.uniform(0.28, 0.37)
        rings = []
        for t, width in ((0, 0.008), (1 / 3, 0.080), (2 / 3, 0.100), (1, 0.002)):
            x = cx + direction[0] * reach * t
            y = cy + direction[1] * reach * t
            z = base_z - 0.006 + rise * t + 0.035 * math.sin(math.pi * t)
            rings.append(
                [
                    (x + perp[0] * width * a, y + perp[1] * width * a, z + offset)
                    for offset, a in (
                        (0.0015, -0.5),
                        (0.0015, -0.20),
                        (0.0015, 0.20),
                        (0.0015, 0.5),
                        (-0.0015, 0.5),
                        (-0.0015, 0.20),
                        (-0.0015, -0.20),
                        (-0.0015, -0.5),
                    )
                ]
            )
        for a, b in zip(rings, rings[1:]):
            for strip in range(3):
                _face(
                    mesh,
                    [a[strip], b[strip], b[strip + 1], a[strip + 1]],
                    mats["leaf_light"] if strip == 1 else mats["leaf"],
                    (0, 0, 1),
                )
                low = 7 - strip
                _face(
                    mesh,
                    [a[low], a[low - 1], b[low - 1], b[low]],
                    mats["leaf"],
                    (0, 0, -1),
                )
            _face(mesh, [a[0], a[7], b[7], b[0]], mats["leaf"], tuple(-q for q in perp))
            _face(mesh, [a[3], b[3], b[4], a[4]], mats["leaf"], perp)
        for ring, outward in (
            (rings[0], tuple(-q for q in direction)),
            (rings[-1], direction),
        ):
            for i in range(3):
                _face(
                    mesh,
                    [ring[i], ring[i + 1], ring[6 - i], ring[7 - i]],
                    mats["leaf"],
                    outward,
                )


def _bonsai(mesh, center, base_z, mats):
    x, y = center
    trunk = mats["trunk"]
    root = (x, y, base_z - 0.004)
    head = (x + 0.012, y + 0.006, base_z + 0.205)
    _branch(mesh, root, head, trunk, 0.011)
    pads = [
        (x - 0.065, y - 0.015, base_z + 0.18),
        (x + 0.060, y + 0.025, base_z + 0.125),
        (x + 0.005, y + 0.010, base_z + 0.225),
    ]
    for pad_index, pad in enumerate(pads):
        joint = (x + 0.007, y, base_z + 0.10 + pad_index * 0.04)
        _branch(mesh, joint, pad, trunk, 0.006)
        for i in range(9):
            t = (i + 0.5) / 9
            angle = i * 2.39996323 + pad_index
            radius = 0.035 * math.sqrt(t)
            end = (
                pad[0] + radius * math.cos(angle),
                pad[1] + radius * math.sin(angle),
                pad[2] + 0.035 * math.sqrt(1 - t),
            )
            _branch(mesh, pad, end, mats["stem"], 0.003)
            _leaf(
                mesh,
                end,
                (math.cos(angle), math.sin(angle), 0.25 - 0.4 * t),
                (0.25 * math.cos(angle), 0.25 * math.sin(angle), 1),
                0.060,
                0.045,
                0.004,
                mats["bonsai_leaf"],
            )


def _model48(mesh, mats, carton_h=0.45):
    left = (-0.169, 0.257, carton_h / 2)
    right = (0.272, -0.148, carton_h / 2)
    _carton(mesh, left, (0.40, 0.40, carton_h), mats)
    _carton(mesh, right, (0.46, 0.46, carton_h), mats, slot=True)
    left_pot = (left[0] + 0.04, left[1] - 0.017)
    _open_pot(
        mesh,
        *left_pot,
        carton_h,
        0.078,
        0.105,
        0.205,
        0.014,
        mats["pot"],
        mats["soil"],
        12,
        False,
        interior=mats["soil"],
        rim=mats["potrim"],
    )
    planted_pot = (right[0] - 0.06, right[1] + 0.025)
    plant_z = _open_pot(
        mesh,
        *planted_pot,
        carton_h,
        0.090,
        0.112,
        0.205,
        0.014,
        mats["pot"],
        mats["soil"],
        12,
        True,
        interior=mats["soil"],
        rim=mats["potrim"],
    )
    _shrub(mesh, planted_pot, plant_z, mats, 8048)
    _box(mesh, (0, 0.091, carton_h + 0.009), (0.27, 0.20, 0.018), mats["paper"])
    for xy, heights in [
        ([(-0.13, 0.0), (0.12, 0.0), (-0.03, 0.185)], [0.026, 0.026, 0.052]),
        ([(-0.12, 0.005), (0.10, 0.005), (0.10, 0.15)], [0.027, 0.027, 0.041]),
    ]:
        low = [(x, y, carton_h + 0.018) for x, y in xy]
        high = [(x, y, carton_h + h) for (x, y), h in zip(xy, heights)]
        center = (sum(x for x, y in xy) / 3, sum(y for x, y in xy) / 3)
        _face(mesh, low, mats["paper"], (0, 0, -1))
        _face(mesh, high, mats["paper"], (0, 0, 1))
        for i in range(3):
            j = (i + 1) % 3
            outward = (
                (xy[i][0] + xy[j][0]) / 2 - center[0],
                (xy[i][1] + xy[j][1]) / 2 - center[1],
                0,
            )
            _face(mesh, [low[i], low[j], high[j], high[i]], mats["paper"], outward)
    shift = 78.383666 * (carton_h - 0.45) / (64 * 1.10)
    for i, (points, key, uv) in enumerate(mesh.faces):
        mesh.faces[i] = ([(x + shift, y + shift, z) for x, y, z in points], key, uv)
    _open_pot(
        mesh,
        0.247 + shift,
        0.219 + shift,
        0,
        0.100,
        0.132,
        0.245,
        0.016,
        mats["pot"],
        mats["soil"],
        12,
        False,
        interior=mats["soil"],
        rim=mats["potrim"],
    )


def _prepare_faces(mats, images):
    for face in ("zm", "zp", "ym", "yp", "xm", "xp"):
        key = mats["carton"] + "_" + face
        images[key] = images[mats["carton"]].copy()
        mats["carton_" + face] = key
    if "potrim" not in mats:
        key = mats["pot"] + "_rim"
        rgb = images[mats["pot"]].getpixel((0, 0))
        images[key] = Image.new(
            "RGBA", (1, 1), tuple(min(255, round(c * 1.25)) for c in rgb[:3]) + (255,)
        )
        mats["potrim"] = key


def _transform(mesh, sx, sy, dx, dy):
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [(sx * x + dx, sy * y + dy, z) for x, y, z in points],
            material,
            uv,
        )


def _model53(mesh, mats):
    base = (0, 0, 0.21)
    base_size = (0.43, 0.43, 0.42)
    _carton(mesh, base, base_size, mats)
    top = base[2] + base_size[2] / 2
    planter_size = (0.28, 0.22, 0.17)
    planter_center = (0.065, -0.05, top + planter_size[2] / 2 - 0.003)
    _planter(mesh, planter_center, planter_size, mats)
    soil_top = planter_center[2] + planter_size[2] / 2 - 0.0255
    _variegated_plant(mesh, (planter_center[0], planter_center[1]), soil_top, mats)
    small = (-0.135, 0.13, top)
    small_mats = {"wood": mats["pot"], "soil": mats["potsoil"]}
    bonsai_soil = _planter(
        mesh,
        (small[0], small[1], top + 0.027),
        (0.18, 0.12, 0.054),
        small_mats,
        wall=0.009,
        soil_gap=0.010,
    )
    _bonsai(mesh, small[:2], bonsai_soil, mats)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "GardenStuff02_48/_53 need both exact source sprites for source-owned material sampling"
        )
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original != SOURCE[name]["properties"]
        or list(values) != SOURCE[name]["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE[name]["rgba_sha256"]
    ):
        raise ValueError("Original garden clutter changed")
    for source_name in NAMES:
        v, im = source_art[source_name]
        if (
            list(v) != SOURCE[source_name]["values"]
            or im.mode != "RGBA"
            or hashlib.sha256(im.tobytes()).hexdigest()
            != SOURCE[source_name]["rgba_sha256"]
        ):
            raise ValueError("Original matching garden clutter changed")
    idx = int(name.rsplit("_", 1)[1])
    mats = _materials(idx, source_art, images)
    _prepare_faces(mats, images)
    mesh = Mesh()
    if idx == 48:
        from statistics import median

        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(image, tuple(values[4:6]))
        label = []
        grip = []
        for y in range(216, 230):
            for x in range(14, 33):
                r, g, b, a = canvas.getpixel((x, y))
                if a >= 128 and min(r, g, b) > 95 and max(r, g, b) - min(r, g, b) < 35:
                    label.append((r, g, b))
        for y in range(195, 200):
            for x in range(78, 85):
                r, g, b, a = canvas.getpixel((x, y))
                if a >= 128 and max(r, g, b) < 65:
                    grip.append((r, g, b))
        for role, pixels in (("label", label), ("grip", grip)):
            if not pixels:
                raise ValueError("Missing original carton " + role)
            key = PREFIX + "48_" + role
            images[key] = Image.new(
                "RGBA",
                (1, 1),
                tuple(round(median(p[c] for p in pixels)) for c in range(3)) + (255,),
            )
            mats[role] = key
    if idx == 53:
        from statistics import median

        full = Image.new("RGBA", (128, 256))
        full.paste(image, tuple(values[4:6]))
        green = []
        brown = []
        dark = []
        for y in range(160, 200):
            for x in range(32, 64):
                r, g, b, a = full.getpixel((x, y))
                if a < 128:
                    continue
                if g > r * 1.1 and g > b * 1.1 and 25 < g < 110:
                    green.append((r, g, b))
                if r > g * 1.2 and g > b * 1.15 and r > 35:
                    brown.append((r, g, b))
                if max(r, g, b) < 55:
                    dark.append((r, g, b))
        for role, pixels in (("trunk", brown), ("bonsai_leaf", green), ("pot", dark)):
            if not pixels:
                raise ValueError("Missing original bonsai " + role)
            key = PREFIX + "53_" + role
            images[key] = Image.new(
                "RGBA",
                (1, 1),
                tuple(round(median(p[c] for p in pixels)) for c in range(3)) + (255,),
            )
            mats[role] = key
    if idx == 48:
        # Fold lines use their own observed pale cardboard color band.
        mats["fold"] = _tile(
            images, source_art, name, PREFIX + "48_fold", (36, 206, 46, 215)
        )
        _model48(mesh, mats, 0.525)
        _transform(mesh, 1.10, 1.10, -0.20, -0.20)
        front_y = (0.257 + 0.20) * 1.10 - 0.20 + 78.383666 * (0.525 - 0.45) / 64
        u, v = 22.75, 222.875
        x = front_y + (u - 64) / 64
        z = (224 + 32 * (x + front_y) - v) / 78.383666
        _box(
            mesh,
            (x, front_y + 0.0002, z),
            (16.5 / 64, 0.0015, 3.0 / 78.383666),
            mats["label"],
        )
        mesh = mesh.transformed(
            dx=-BALANCE_48 * 78.383666 * (0.525 - 0.45) / 64,
            dy=-BALANCE_48 * 78.383666 * (0.525 - 0.45) / 64,
        )
        desc = "Cartons with a bounded paper label and recessed carry slot, three fluted rolled-rim pots, a supported shrub and folded packets"
    else:
        mats["fold"] = _tile(
            images, source_art, name, PREFIX + "53_fold", (52, 211, 62, 220)
        )
        _model53(mesh, mats)
        _transform(mesh, 1, 1, 0.02, -0.02)
        desc = "Carton supporting a closed hollow wood planter with rooted variegated foliage and a bonsai in a shallow rectangular pot"
    triangles = Mesh()
    for ps, key, uv in mesh.faces:
        for j in range(1, len(ps) - 1):
            triangles.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    mesh = triangles
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))

    def owns(key, pixel):
        r, g, b, a = pixel
        if a < 128:
            return False
        if key.endswith("leaflight"):
            return g >= r * 0.9 and g > b * 1.08 and g > (150 if idx == 53 else 125)
        if key.endswith("bonsai_leaf"):
            return g > r * 1.1 and g > b * 1.1 and 35 < g < 120
        if any(word in key for word in ("leaf", "leaves")):
            return g >= r * 0.9 and g > b * 1.15 and g > 70
        if key.endswith("stem"):
            return g >= r * 0.9 and g > b * 1.1 and g > 25
        if key.endswith("label"):
            return min(r, g, b) > 95 and max(r, g, b) - min(r, g, b) < 35
        if key.endswith("grip"):
            return max(r, g, b) < 65
        if key.endswith("trunk"):
            return r > g * 1.2 and g > b * 1.15
        if "terracotta" in key:
            return (
                r > g * 1.25
                and g > b * 1.1
                and g > (45 if key.endswith("_rim") else 30)
            )
        if key.endswith(("soil", "darkpot", "_pot")):
            return max(r, g, b) < 110 and r >= g * 0.9
        if "cardboard" in key:
            return (r > g > b and r > 80) or (
                max(r, g, b) - min(r, g, b) < 35 and min(r, g, b) > 110
            )
        return r >= g * 0.95 and g > b * 1.05

    finish_source_surfaces(
        mesh,
        canvas,
        images,
        PREFIX + str(idx) + "_finish_",
        uniform_materials=set(images),
        accept_source_pixel=owns,
    )
    # Retain measured paper/wood grain without projecting large scene shadows onto it.
    from PIL import ImageFilter

    crop = (16, 195, 32, 213) if idx == 48 else (43, 205, 62, 225)
    patch = canvas.crop(crop).resize((16, 16), Image.Resampling.BILINEAR).convert("L")
    low = patch.filter(ImageFilter.GaussianBlur(1.4))
    grain = [
        max(-0.055, min(0.055, (a - b) / 255 * 0.8))
        for a, b in zip(patch.getdata(), low.getdata())
    ]
    for key in sorted({k for ps, k, uv in mesh.faces}):
        if not any(role in key for role in ("cardboard", "planterwood")):
            continue
        base = images[key].getpixel((0, 0))
        field = Image.new("RGBA", (16, 16))
        field.putdata(
            [
                tuple(min(255, max(0, round(c * (1 + amount)))) for c in base[:3])
                + (255,)
                for amount in grain
            ]
        )
        images[key] = field
    mesh.faces = [
        (ps, k, [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv)
        for ps, k, uv in mesh.faces
    ]
    return mesh, desc


SOURCE = {
    "DylansGardenStuff02_48": {
        "properties": {
            "BlocksPlacement": "",
            "IsMoveAble": "",
            "PickUpWeight": "30",
            "solidtrans": "",
        },
        "values": [256, 140, 124, 125, 3, 113, 128, 256],
        "rgba_sha256": "e617d802746ae60421bb8aee622ba3373b7c0ed3ff705c157504ab6b22142386",
    },
    "DylansGardenStuff02_53": {
        "properties": {
            "BlocksPlacement": "",
            "IsMoveAble": "",
            "PickUpWeight": "30",
            "solidtrans": "",
        },
        "values": [693, 806, 66, 96, 32, 146, 128, 256],
        "rgba_sha256": "2466d95244e5adbd6e430445c6dcf4b7c9708fdd2f772c621d1f438646fa0534",
    },
}

BALANCE_48 = 0.5
