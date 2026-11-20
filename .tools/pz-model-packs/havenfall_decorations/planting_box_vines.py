"""Finite raised tomato beds for the three observed HavenFall growth stages."""

import hashlib
import math
import random

from PIL import Image
from model_geometry import Mesh


OWNER = "HavenFall"
PREFIX = "hfbox04_"
NAMES = {f"HavenFall-decorate-01_{i}" for i in (56, 57, 58)}
K = 78.383666
PLANTS = {
    "HavenFall-decorate-01_56": [((0.025, 0.035), 0.0, 0)],
    "HavenFall-decorate-01_57": [((-0.258, 0.258), 0.1, 0), ((-0.031, 0.031), 0.0, 0)],
    "HavenFall-decorate-01_58": [
        ((-0.408, 0.408), 0.1, 3),
        ((-0.148, 0.148), 0.0, 4),
        ((-0.078, 0.078), 0.0, 3),
        ((0.133, -0.133), -0.1, 4),
    ],
}
_PALETTES = {}


def _canvas(image, values):
    result = Image.new("RGBA", (int(values[6]), int(values[7])))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _median(rows, fallback):
    if not rows:
        return fallback
    return tuple(sorted(p[i] for p in rows)[len(rows) // 2] for i in range(3))


def _palette(name, source):
    if name in _PALETTES:
        return _PALETTES[name]
    pixels = list(source.getdata())
    active = [p for p in pixels if p[3] >= 128]
    greens = [p[:3] for p in active if p[1] > p[0] * 1.10 and p[1] > p[2] * 0.90]
    reds = [
        p[:3]
        for p in active
        if p[0] > p[1] * 1.52 and p[0] > p[2] * 1.45 and p[0] > 100
    ]
    browns = [
        p[:3]
        for p in active
        if p[0] > p[1] * 1.12 and p[1] > p[2] * 1.08 and p[0] < 160
    ]
    lower = [
        p[:3]
        for y in range(190, 256)
        for x in range(128)
        if (p := source.getpixel((x, y)))[3] >= 128
        and p[0] > p[2] * 1.20
        and p[0] < 150
    ]
    palette = {
        "leaf": tuple(min(255, int(c * 1.16)) for c in _median(greens, (65, 112, 39))),
        "leaf_dark": tuple(
            min(255, int(c * 1.12))
            for c in _median([c for c in greens if sum(c) < 230], (39, 78, 28))
        ),
        "leaf_light": tuple(
            min(255, int(c * 1.14))
            for c in _median([c for c in greens if c[1] > 95], (105, 146, 61))
        ),
        "fruit": tuple(min(255, int(c * 1.40)) for c in _median(reds, (174, 66, 43))),
        "wood": _median(
            [c for c in browns if c[0] < 112 and c[1] < 78 and c[2] < 56] or lower,
            (66, 39, 23),
        ),
        "soil": _median(
            [
                p[:3]
                for y in range(175, 230)
                for x in range(128)
                if (p := source.getpixel((x, y)))[3] >= 128
                and p[0] < 115
                and p[1] < 88
                and p[2] < 65
            ],
            (61, 42, 25),
        ),
        "berm": _median([c for c in browns if c[0] > 90 and c[0] < 170], (126, 91, 54)),
        "stem": _median([c for c in greens if c[0] < c[1] * 0.75], (42, 81, 35)),
        "stake": _median([c for c in browns if c[0] > 95], (143, 102, 57)),
        "tie": _median(
            [p[:3] for p in active if min(p[:3]) > 115 and max(p[:3]) < 235],
            (185, 178, 145),
        ),
    }
    _PALETTES[name] = palette
    return palette


def _texture(images, key, color, seed, grain=False):
    if key in images:
        return key
    rng = random.Random(seed)
    image = Image.new("RGBA", (32, 32), color + (255,))
    px = image.load()
    for y in range(32):
        for x in range(32):
            if grain:
                n = rng.randrange(-9, 10)
                if key.endswith("_wood") and y in (10, 21):
                    n -= 34
                elif key.endswith("_wood") and y in (9, 20):
                    n += 12
            else:
                n = rng.randrange(-7, 8)
            px[x, y] = tuple(max(0, min(255, c + n)) for c in color) + (255,)
    images[key] = image
    return key


def _source_uv(point):
    sx, sy = _project(point)
    return (
        max(0.0, min(1.0, (sx - 0.5) / 127.0)),
        max(0.0, min(1.0, (sy - 0.5) / 255.0)),
    )


def _sampled_foliage(images, key, source, seed, mode):
    if key in images:
        return key
    colors = []
    for p in source.getdata():
        if p[3] < 128 or not (p[1] > p[0] * 1.10 and p[1] > p[2] * 0.90):
            continue
        lum = sum(p[:3])
        if mode == "dark" and lum > 300:
            continue
        if mode == "light" and lum < 220:
            continue
        colors.append(p[:3])
    if not colors:
        colors = [(72, 112, 52)]
    rng = random.Random(seed)
    texture = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    pixels = texture.load()
    for y in range(16):
        for x in range(16):
            color = colors[rng.randrange(len(colors))]
            pixels[x, y] = tuple(min(255, int(c * 1.16)) for c in color) + (255,)
    images[key] = texture
    return key


def _projected_foliage(images, key, source, fallback):
    if key in images:
        return key
    texture = Image.new("RGBA", source.size, fallback + (255,))
    target = texture.load()
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = source.getpixel((x, y))
            if a >= 128 and g > r * 1.10 and g > b * 0.90:
                target[x, y] = tuple(min(255, int(c * 1.18)) for c in (r, g, b)) + (
                    255,
                )
    images[key] = texture
    return key


def _projected_surface(images, key, source, fallback, predicate):
    if key in images:
        return key
    texture = Image.new("RGBA", source.size, fallback + (255,))
    target = texture.load()
    for y in range(source.height):
        for x in range(source.width):
            pixel = source.getpixel((x, y))
            if pixel[3] >= 128 and predicate(x, y, pixel):
                target[x, y] = tuple(min(255, int(c * 1.16)) for c in pixel[:3]) + (
                    255,
                )
    images[key] = texture
    return key


def _face(mesh, pts, material, uv):
    mesh.face(pts, material, uv)


def _box(mesh, x0, x1, y0, y1, z0, z1, material, side_material=None, top_material=None):
    a, b = (x0, y0, z0), (x1, y0, z0)
    c, d = (x1, y1, z0), (x0, y1, z0)
    e, f = (x0, y0, z1), (x1, y0, z1)
    g, h = (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], [(0, 0), (0, 1), (1, 1), (1, 0)]),
        ([e, f, g, h], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, b, f, e], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([d, h, g, c], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, e, h, d], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([b, c, g, f], [(0, 0), (1, 0), (1, 1), (0, 1)]),
    ]
    for index, (pts, uv) in enumerate(faces):
        face_material = side_material if index in (3, 5) and side_material else material
        if index == 1 and top_material:
            face_material = top_material
        if "_projected_" in face_material:
            uv = [_source_uv(point) for point in pts]
        _face(mesh, pts, face_material, uv)


def _outward_face(mesh, points, material, normal, uv=None):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    actual = _cross(ab, ac)
    if sum(actual[i] * normal[i] for i in range(3)) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _soil_rim(mesh, half, material, top_material, seed):
    count = 16
    inner = half - 0.135
    low_z = 0.176
    rng = random.Random(seed + 71)

    def square_points(radius):
        points = []
        for side in range(4):
            for step in range(count // 4):
                t = step / (count // 4)
                if side == 0:
                    points.append((-radius + 2 * radius * t, -radius))
                elif side == 1:
                    points.append((radius, -radius + 2 * radius * t))
                elif side == 2:
                    points.append((radius - 2 * radius * t, radius))
                else:
                    points.append((-radius, radius - 2 * radius * t))
        return points

    outer = square_points(half)
    inner_ring = square_points(inner)
    outer_top = [(x, y, 0.218 + rng.uniform(-0.016, 0.028)) for x, y in outer]
    inner_top = [(x, y, outer_top[i][2] - 0.012) for i, (x, y) in enumerate(inner_ring)]
    outer_bottom = [(x, y, low_z) for x, y in outer]
    inner_bottom = [(x, y, low_z) for x, y in inner_ring]
    for i in range(count):
        j = (i + 1) % count
        mid = ((outer[i][0] + outer[j][0]) / 2, (outer[i][1] + outer[j][1]) / 2)
        radial = _unit((mid[0], mid[1], 0))
        inward = tuple(-v for v in radial)
        _outward_face(
            mesh,
            [outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]],
            material,
            radial,
        )
        _outward_face(
            mesh,
            [inner_bottom[i], inner_top[i], inner_top[j], inner_bottom[j]],
            material,
            inward,
        )
        top_points = [outer_top[i], outer_top[j], inner_top[j], inner_top[i]]
        _outward_face(
            mesh,
            top_points,
            top_material,
            (0, 0, 1),
            [_source_uv(p) for p in top_points],
        )
        _outward_face(
            mesh,
            [outer_bottom[i], inner_bottom[i], inner_bottom[j], outer_bottom[j]],
            material,
            (0, 0, -1),
        )


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    if n < 1e-9:
        raise ValueError("zero-length axis")
    return tuple(c / n for c in v)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _leaf(mesh, base, direction, length, width, front_material, back_material):
    major = _unit(direction)
    view = _unit((0.48, 0.48, 0.73))
    side = _unit(_cross(view, major))
    normal = _unit(_cross(major, side))
    tip = tuple(base[i] + major[i] * length for i in range(3))
    shoulder = tuple(base[i] + major[i] * length * 0.43 for i in range(3))
    ring = [
        base,
        tuple(shoulder[i] - side[i] * width for i in range(3)),
        tip,
        tuple(shoulder[i] + side[i] * width for i in range(3)),
    ]
    thickness = 0.008
    front = tuple(shoulder[i] + normal[i] * thickness for i in range(3))
    back = tuple(shoulder[i] - normal[i] * thickness for i in range(3))
    uv = [(0.04, 0.5), (0.5, 0.04), (0.96, 0.5), (0.5, 0.96)]

    def screen_uv(point):
        sx, sy = _project(point)
        return (
            max(0.0, min(1.0, (sx - 0.5) / 127.0)),
            max(0.0, min(1.0, (sy - 0.5) / 255.0)),
        )

    for i in range(4):
        j = (i + 1) % 4
        points = [front, ring[i], ring[j]]
        if (
            sum(
                _cross(
                    tuple(points[1][k] - points[0][k] for k in range(3)),
                    tuple(points[2][k] - points[0][k] for k in range(3)),
                )[k]
                * normal[k]
                for k in range(3)
            )
            < 0
        ):
            points.reverse()
            face_uv = [(0.5, 0.5), uv[j], uv[i]]
        else:
            face_uv = [(0.5, 0.5), uv[i], uv[j]]
        mesh.face(points, front_material, [screen_uv(p) for p in points])
        points = [back, ring[j], ring[i]]
        if (
            sum(
                _cross(
                    tuple(points[1][k] - points[0][k] for k in range(3)),
                    tuple(points[2][k] - points[0][k] for k in range(3)),
                )[k]
                * -normal[k]
                for k in range(3)
            )
            < 0
        ):
            points.reverse()
            face_uv = [(0.5, 0.5), uv[i], uv[j]]
        else:
            face_uv = [(0.5, 0.5), uv[j], uv[i]]
        mesh.face(points, back_material, face_uv)


def _oriented_ellipsoid(mesh, center, major, width, radii, material, sides=7, rings=4):
    major = _unit(major)
    width = _unit(width)
    normal = _unit(_cross(major, width))
    unit = Mesh()
    unit.ellipsoid(0, 0, 0, *radii, material, sides=sides, rings=rings)
    for points, key, uv in unit.faces:
        mapped = []
        for x, y, z in points:
            mapped.append(
                tuple(
                    center[i] + x * major[i] + y * width[i] + z * normal[i]
                    for i in range(3)
                )
            )
        mesh.face(mapped, key, uv)


def _segment(mesh, a, b, radius, material, sides=6):
    mesh.segment(a, b, radius, material, sides=sides)


def _plant(mesh, center, height, lean, fruits, extra_leaflets, mats, rng):
    x, y = center
    z0 = 0.205
    ztop = z0 + height
    trunk_bottom = (x, y, z0 - 0.025)
    trunk_top = (x + lean, y - lean * 0.35, ztop)
    _segment(mesh, trunk_bottom, trunk_top, 0.014, mats["stem"], 7)
    stake_x, stake_y = x + 0.045, y + 0.025
    _segment(
        mesh,
        (stake_x, stake_y, z0 - 0.025),
        (stake_x, stake_y, ztop + 0.035),
        0.012,
        mats["stake"],
        6,
    )

    # Pale ties visibly bind the growing stem to its upright stake.
    for t in (0.34, 0.60, 0.83):
        z = z0 + height * t
        stem = (x + lean * t, y - lean * 0.35 * t, z)
        tie_end = (stake_x, stake_y, z)
        _segment(mesh, stem, tie_end, 0.0065, mats["tie"], 5)

    levels = (0.34, 0.54, 0.73, 0.90)
    leaf_index = 0
    for li, t in enumerate(levels):
        count = 3
        for j in range(count):
            branch_t = max(0.18, min(0.98, t + rng.uniform(-0.045, 0.045)))
            node = (
                x + lean * branch_t,
                y - lean * 0.35 * branch_t,
                z0 + height * branch_t,
            )
            angle = (j / count) * math.tau + li * 1.12 + rng.uniform(-0.20, 0.20)
            length = rng.uniform(0.24, 0.31) * (1.08 if li < 3 else 0.88)
            lift = rng.uniform(-0.075, 0.10)
            end = (
                node[0] + math.cos(angle) * length,
                node[1] + math.sin(angle) * length,
                node[2] + lift,
            )
            _segment(mesh, node, end, 0.0055, mats["stem"], 4)
            # The leaf's closed, flattened oval starts on its branch and keeps a real object-space width.
            center_leaf = tuple(node[k] + (end[k] - node[k]) * 0.56 for k in range(3))
            leaf_mat = (
                mats["leaf_light"]
                if leaf_index % 5 == 0
                else (mats["leaf_dark"] if leaf_index % 4 == 0 else mats["leaf"])
            )
            _leaf(
                mesh,
                tuple(center_leaf[k] - (end[k] - node[k]) * 0.23 for k in range(3)),
                (end[0] - node[0], end[1] - node[1], lift),
                length * 0.76,
                length * 0.30,
                mats["leaf_projected"],
                leaf_mat,
            )
            # Tomato leaflets branch directly from the supported rachis, keeping each blade joined.
            for t_branch in (0.24, 0.55, 0.82):
                rachis = tuple(
                    node[k] + (end[k] - node[k]) * t_branch for k in range(3)
                )
                for side_index, sign in enumerate((-1, 1)):
                    lateral = angle + sign * (0.82 + 0.10 * t_branch)
                    subdir = (
                        math.cos(lateral),
                        math.sin(lateral),
                        rng.uniform(-0.12, 0.22),
                    )
                    subbase = tuple(
                        rachis[k] + (0.003 if k == 2 else 0.0) for k in range(3)
                    )
                    _leaf(
                        mesh,
                        subbase,
                        subdir,
                        length * 0.58,
                        length * 0.28,
                        mats["leaf_projected"],
                        mats["leaf_light"]
                        if (leaf_index + side_index + int(t_branch * 10)) % 4 == 0
                        else mats["leaf"],
                    )
            for extra_index in range(extra_leaflets):
                t_branch = (extra_index + 1) / (extra_leaflets + 1)
                rachis = tuple(
                    node[k] + (end[k] - node[k]) * t_branch for k in range(3)
                )
                lateral = angle + (1 if extra_index % 2 else -1) * (
                    1.20 + 0.17 * (extra_index // 2)
                )
                subdir = (
                    math.cos(lateral),
                    math.sin(lateral),
                    rng.uniform(-0.12, 0.24),
                )
                _leaf(
                    mesh,
                    rachis,
                    subdir,
                    length * 0.55,
                    length * 0.28,
                    mats["leaf_projected"],
                    mats["leaf_light"] if extra_index % 2 == 0 else mats["leaf"],
                )
            leaf_index += 1

    # Tomatoes hang from the outer branches as separate rounded, supported fruit.
    for j in range(fruits):
        t = 0.48 + 0.37 * (j % 3) / 2
        angle = j * 2.399 + 0.4
        node = (x + lean * t, y - lean * 0.35 * t, z0 + height * t)
        length = 0.10 + 0.025 * (j % 2)
        fruit = (
            node[0] + math.cos(angle) * length,
            node[1] + math.sin(angle) * length,
            node[2] - 0.055 - 0.012 * (j % 2),
        )
        _segment(mesh, node, fruit, 0.0045, mats["stem"], 4)
        _oriented_ellipsoid(
            mesh,
            fruit,
            (0, 0, 1),
            (1, 0, 0),
            (0.051, 0.048, 0.055),
            mats["fruit"],
            sides=6,
            rings=3,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "case" or props.get("Facing") != "S":
        raise ValueError(f"Unexpected HavenFall farming-box metadata: {name}")
    canvas = _canvas(image, values)
    palette = _palette(name, canvas)
    seed = int(hashlib.sha256(name.encode()).hexdigest()[:8], 16)
    mats = {}
    for key in (
        "wood",
        "soil",
        "berm",
        "leaf",
        "leaf_dark",
        "leaf_light",
        "stem",
        "stake",
        "tie",
        "fruit",
    ):
        texture_key = PREFIX + name.rsplit("_", 1)[1] + "_" + key
        if key == "leaf":
            mats[key] = _sampled_foliage(images, texture_key, canvas, seed, "all")
        elif key == "leaf_dark":
            mats[key] = _sampled_foliage(images, texture_key, canvas, seed + 11, "dark")
        elif key == "leaf_light":
            mats[key] = _sampled_foliage(
                images, texture_key, canvas, seed + 23, "light"
            )
        else:
            mats[key] = _texture(
                images,
                texture_key,
                palette[key],
                seed + sum(map(ord, key)),
                grain=key in ("wood", "soil"),
            )
    mats["leaf_projected"] = _projected_foliage(
        images,
        PREFIX + name.rsplit("_", 1)[1] + "_projected_leaf",
        canvas,
        palette["leaf"],
    )
    mats["wood_projected"] = _projected_surface(
        images,
        PREFIX + name.rsplit("_", 1)[1] + "_projected_wood",
        canvas,
        palette["wood"],
        lambda x, y, p: y >= 212
        and p[0] > p[1] * 1.08
        and p[1] > p[2] * 1.04
        and p[0] < 155,
    )
    mats["soil_projected"] = _projected_surface(
        images,
        PREFIX + name.rsplit("_", 1)[1] + "_projected_soil",
        canvas,
        palette["soil"],
        lambda x, y, p: 168 <= y <= 230
        and p[0] > p[1] * 1.02
        and p[1] > p[2] * 1.04
        and p[0] < 140,
    )
    mats["berm_projected"] = _projected_surface(
        images,
        PREFIX + name.rsplit("_", 1)[1] + "_projected_berm",
        canvas,
        palette["berm"],
        lambda x, y, p: 160 <= y <= 232
        and p[0] > p[1] * 1.08
        and p[1] > p[2] * 1.08
        and 85 < p[0] < 180,
    )

    mesh = Mesh()
    # Four finite timber walls and a bottom form the repeated one-cell bed.
    half, wall, bottom, top = (
        (0.415 if name.endswith("_56") else 0.455),
        0.050,
        0.018,
        0.205,
    )
    _box(
        mesh,
        -half,
        half,
        -half,
        half,
        0.0,
        bottom,
        mats["wood"],
        mats["wood_projected"],
    )
    wall_floor = bottom - 0.002
    _box(
        mesh,
        -half,
        half,
        -half,
        -half + wall,
        wall_floor,
        top,
        mats["wood"],
        mats["wood_projected"],
    )
    _box(
        mesh,
        -half,
        half,
        half - wall,
        half,
        wall_floor,
        top,
        mats["wood"],
        mats["wood_projected"],
    )
    _box(
        mesh,
        -half,
        -half + wall,
        -half + wall - 0.002,
        half - wall + 0.002,
        wall_floor,
        top,
        mats["wood"],
        mats["wood_projected"],
    )
    _box(
        mesh,
        half - wall,
        half,
        -half + wall - 0.002,
        half - wall + 0.002,
        wall_floor,
        top,
        mats["wood"],
        mats["wood_projected"],
    )

    # The bed is filled with finite soil; the surface remains inside its board rim.
    _box(
        mesh,
        -half + wall + 0.006,
        half - wall - 0.006,
        -half + wall + 0.006,
        half - wall - 0.006,
        bottom - 0.004,
        0.185,
        mats["soil"],
        top_material=mats["soil_projected"],
    )
    _soil_rim(mesh, half, mats["berm"], mats["berm_projected"], seed)

    specs = PLANTS[name]
    for i, (center, lean, fruit_count) in enumerate(specs):
        rng = random.Random(seed + 907 * (i + 1))
        height = (
            (1.40,)
            if name.endswith("_56")
            else (1.90, 1.86)
            if name.endswith("_57")
            else (1.72, 1.62, 1.58, 1.64)
        )[i]
        extra_leaflets = 2 if name.endswith("_56") else 3 if name.endswith("_57") else 1
        _plant(mesh, center, height, lean, fruit_count, extra_leaflets, mats, rng)

    source_shift = {
        "_56": (0.016, -0.016),
        "_57": (-0.031, 0.031),
        "_58": (-0.027, 0.027),
    }[name[-3:]]
    shifted_faces = []
    for points, material, uv in mesh.faces:
        moved = [(x + source_shift[0], y + source_shift[1], z) for x, y, z in points]
        if "_projected_" in material:
            uv = [_source_uv(p) for p in moved]
        shifted_faces.append((moved, material, uv))
    mesh.faces = shifted_faces

    return mesh, (
        f"One square timber raised bed (three horizontal board courses, filled with contained soil) and "
        f"{len(specs)} rooted tomato vine(s), each with round tied stake, connected stems and "
        f"closed finite leaves; {sum(s[2] for s in specs)} source-visible red fruit forms. "
        "Facing S; one physical cell per SpriteGridPos section."
    )
