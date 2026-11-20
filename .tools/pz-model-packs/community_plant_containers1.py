"""Source-sampled timber planters and separately modeled plant variants."""

import math
import hashlib
import random
from statistics import median
from functools import lru_cache

from PIL import Image

from model_geometry import Mesh


PREFIX = "community_plant_containers1"
OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"DylansGardenStuff01_{i}" for i in (20, 22, 23, 24, 25, 26, 27, 28, 29)}


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([e, f, g, h], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, b, f, e], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([d, h, g, c], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, e, h, d], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([b, c, g, f], [(0, 0), (1, 0), (1, 1), (0, 1)]),
    ]
    for points, uv in faces:
        mesh.face(points, material, uv)


def _mat(images, name, image):
    key = PREFIX + "_" + name
    if key not in images:
        images[key] = image
    return key


def _pixels(source, bounds, predicate):
    x0, y0, x1, y1 = bounds
    return [
        p[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if (p := source.getpixel((x, y)))[3] > 220 and predicate(p[:3])
    ]


def _median_rgb(pixels, fallback):
    if not pixels:
        return tuple(fallback)
    return tuple(int(median(sorted(p[i] for p in pixels))) for i in range(3))


def _wood_material(images, empty_canvas, name):
    regions = {
        "light": (29, 160, 33, 171),
        "dark": (88, 160, 93, 171),
        "rim": (30, 160, 34, 167),
    }
    crop = empty_canvas.crop(regions[name])
    good = lambda p: p[3] >= 128 and p[0] > p[1] * 1.05 and p[1] > p[2] * 1.05
    pixels = [p[:3] for p in crop.getdata() if good(p)]
    if not pixels:
        raise ValueError("Missing owned original timber coating")
    fallback = tuple(round(median(p[c] for p in pixels)) for c in range(3))
    field = Image.new("RGBA", crop.size)
    field.putdata(
        [p[:3] + (255,) if good(p) else fallback + (255,) for p in crop.getdata()]
    )
    return _mat(images, "wood_" + name, field)


def _solid(images, key, color):
    return _mat(images, key, Image.new("RGBA", (1, 1), tuple(color) + (255,)))


def _source_patch(images, key, source, bounds):
    pixels = [
        p[:3]
        for p in source.crop(bounds).getdata()
        if p[3] >= 128 and p[0] >= p[1] * 0.95 and p[1] > p[2] * 1.05
    ]
    if not pixels:
        raise ValueError("Missing original soil coating")
    return _solid(
        images, key, tuple(round(median(p[c] for p in pixels)) for c in range(3))
    )


def _plant_palette(images, name, source):
    suffix = name.rsplit("_", 1)[1]
    green = _pixels(
        source,
        (0, 70, 128, 195),
        lambda p: p[1] > p[0] * 1.035 and p[1] > p[2] * 1.01 and p[1] < 225,
    )
    yellow = _pixels(
        source,
        (0, 80, 128, 190),
        lambda p: p[0] > p[1] * 1.06
        and p[1] > p[2] * 1.23
        and p[1] > 64
        and p[0] < 235,
    )
    pink = _pixels(
        source,
        (0, 70, 128, 190),
        lambda p: p[0] > p[1] * 1.14 and p[2] > p[1] * 1.10 and p[0] > 80 and p[2] > 70,
    )
    green.sort(key=lambda p: sum(p))
    leaf_dark = _median_rgb(green[: max(1, len(green) // 3)], (49, 67, 43))
    leaf_light = _median_rgb(green[len(green) * 2 // 3 :], (91, 121, 72))
    yellow.sort(key=lambda p: sum(p))
    warm = _median_rgb(yellow[len(yellow) // 2 :], (164, 112, 48))
    pink.sort(key=lambda p: sum(p))
    pink_main = _median_rgb(pink, (157, 87, 113))
    branch = _solid(images, suffix + "_branch", leaf_dark if green else (77, 58, 38))
    leaf0 = _solid(images, suffix + "_leaf_dark", leaf_dark)
    leaf1 = _solid(images, suffix + "_leaf_light", leaf_light)
    warmmat = _solid(images, suffix + "_warm_buds", warm)
    pinkmat = _solid(images, suffix + "_pink_blooms", pink_main)
    center = _solid(
        images, suffix + "_flower_centers", tuple(min(255, c + 30) for c in pink_main)
    )
    tones = []
    for i in range(6):
        lo = len(green) * i // 6
        hi = max(lo + 1, len(green) * (i + 1) // 6)
        rgb = _median_rgb(green[lo:hi], leaf_dark if i < 3 else leaf_light)
        tones.append(_solid(images, suffix + "_leaf_tone_" + str(i), rgb))
    return (branch, (leaf0, leaf1), warmmat, pinkmat, center, tones), {
        "leaf_dark_rgb": leaf_dark,
        "leaf_light_rgb": leaf_light,
        "warm_rgb": warm,
        "pink_rgb": pink_main,
        "source_green_pixels": len(green),
        "source_warm_pixels": len(yellow),
        "source_pink_pixels": len(pink),
    }


def _leaf_blade(mesh, start, end, width, thickness, material, lobed=False):
    axis = tuple(end[i] - start[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in axis))
    if length <= 1e-7:
        raise ValueError("zero-length leaf")
    ex = tuple(v / length for v in axis)
    ey0 = (-ex[1], ex[0], 0)
    eyl = math.sqrt(sum(v * v for v in ey0))
    if eyl < 1e-6:
        ey0 = (0, 1, 0)
        eyl = 1
    ey = tuple(v / eyl for v in ey0)
    ez = (
        ex[1] * ey[2] - ex[2] * ey[1],
        ex[2] * ey[0] - ex[0] * ey[2],
        ex[0] * ey[1] - ex[1] * ey[0],
    )
    tilt = (
        0.55
        * min(1.0, max(0.0, (start[2] - 0.68) / 0.12))
        * math.sin(start[0] * 13 + start[1] * 17 + start[2] * 7)
    )
    old_ey, old_ez = ey, ez
    ey = tuple(
        old_ey[k] * math.cos(tilt) + old_ez[k] * math.sin(tilt) for k in range(3)
    )
    ez = tuple(
        old_ez[k] * math.cos(tilt) - old_ey[k] * math.sin(tilt) for k in range(3)
    )
    outline = ((0, 0), (0.20, -0.48), (0.68, -0.5), (1, 0), (0.68, 0.5), (0.20, 0.48))
    if lobed:
        outline = (
            (0, 0),
            (0.22, -0.33),
            (0.37, -0.22),
            (0.46, -0.5),
            (0.62, -0.29),
            (0.80, -0.37),
            (1, 0),
            (0.80, 0.37),
            (0.62, 0.29),
            (0.46, 0.5),
            (0.37, 0.22),
            (0.22, 0.33),
        )
    ring = [
        tuple(
            start[k] + ex[k] * along * length + ey[k] * across * width for k in range(3)
        )
        for along, across in outline
    ]
    center = tuple((start[k] + end[k]) * 0.5 for k in range(3))
    for sign in (-1, 1):
        pole = tuple(center[k] + sign * ez[k] * thickness for k in range(3))
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            ids = (i, j) if sign > 0 else (j, i)
            uv = [(outline[k][0], outline[k][1] + 0.5) for k in ids] + [(0.5, 0.5)]
            mesh.face([ring[k] for k in ids] + [pole], material, uv)


def _leaf(
    mesh,
    root,
    tip,
    width,
    material,
    branchmat,
    radius=0.0025,
    thickness=0.006,
    lobed=False,
):
    start = tuple(root[i] + (tip[i] - root[i]) * 0.15 for i in range(3))
    if math.dist(root, start) > 0.006:
        mesh.segment(
            root,
            tuple(start[k] + (tip[k] - start[k]) * 0.06 for k in range(3)),
            radius,
            branchmat,
            sides=3,
        )
    _leaf_blade(mesh, start, tip, width, thickness, material, lobed=lobed)


def _pot(mesh, images, empty_canvas):
    light = _wood_material(images, empty_canvas, "light")
    dark = _wood_material(images, empty_canvas, "dark")
    rim = _wood_material(images, empty_canvas, "rim")
    soil = _source_patch(images, "pot_soil", empty_canvas, (42, 126, 84, 141))
    nails = _solid(images, "pot_nails", (54, 36, 23))
    half, post = 0.43, 0.052
    _box(mesh, (-half + 0.02, half - 0.02, -half + 0.02, half - 0.02, 0, 0.065), dark)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (half - post / 2), sy * (half - post / 2)
            _box(
                mesh,
                (x - post / 2, x + post / 2, y - post / 2, y + post / 2, 0.035, 0.58),
                dark,
            )
    inner = half - post
    for axis in ("x", "y"):
        for side in (-1, 1):
            wall = side * (half - 0.105)
            if axis == "x":
                _box(
                    mesh, (wall - 0.007, wall + 0.007, -inner, inner, 0.08, 0.52), dark
                )
            else:
                _box(
                    mesh, (-inner, inner, wall - 0.007, wall + 0.007, 0.08, 0.52), dark
                )
    for axis in ("x", "y"):
        for side in (-1, 1):
            for i in range(3):
                lo = -inner + i * (2 * inner / 3) + 0.008
                hi = -inner + (i + 1) * (2 * inner / 3) - 0.008
                material = light if (i + (side < 0)) % 2 == 0 else dark
                center = side * (half - 0.066)
                if axis == "x":
                    _box(
                        mesh,
                        (center - 0.023, center + 0.023, lo, hi, 0.075, 0.515),
                        material,
                    )
                else:
                    _box(
                        mesh,
                        (lo, hi, center - 0.023, center + 0.023, 0.075, 0.515),
                        material,
                    )
    for side in (-1, 1):
        for z0, z1 in ((0.055, 0.105), (0.515, 0.58)):
            _box(
                mesh,
                (
                    -inner,
                    inner,
                    side * (half - 0.045) - 0.035,
                    side * (half - 0.045) + 0.035,
                    z0,
                    z1,
                ),
                rim,
            )
            _box(
                mesh,
                (
                    side * (half - 0.045) - 0.035,
                    side * (half - 0.045) + 0.035,
                    -inner,
                    inner,
                    z0,
                    z1,
                ),
                rim,
            )
    _box(mesh, (-0.332, 0.332, -0.332, 0.332, 0.064, 0.525), soil)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.09, 0.54):
                mesh.ellipsoid(
                    sx * (half + 0.002),
                    sy * (half - 0.026),
                    z,
                    0.009,
                    0.009,
                    0.009,
                    nails,
                    sides=4,
                    rings=3,
                )
                mesh.ellipsoid(
                    sx * (half - 0.026),
                    sy * (half + 0.002),
                    z,
                    0.009,
                    0.009,
                    0.009,
                    nails,
                    sides=4,
                    rings=3,
                )
    return {"rim_z": 0.58, "soil_top_z": 0.525, "footprint": [0.86, 0.86]}


def _tendril(mesh, root, tip, branchmat, radius=0.004, sides=5):
    mesh.segment(root, tip, radius, branchmat, sides=sides)


def _build_plant(mesh, index, palette, rng):
    branch, (leafdark, leaflight), warm, pink, center, tones = palette
    leaves = []
    if index == 20:
        # A low, dried remnant with scattered ochre leaves and exposed soil.
        for i in range(16):
            a = i * math.tau / 16 + rng.uniform(-0.18, 0.18)
            r = rng.uniform(0.04, 0.25)
            x, y = r * math.cos(a), r * math.sin(a)
            z = rng.uniform(0.55, 0.64)
            root = (x * 0.55, y * 0.55, 0.515)
            tip = (x, y, z)
            _leaf(
                mesh,
                root,
                tip,
                rng.uniform(0.026, 0.04),
                warm,
                branch,
                radius=0.002,
                thickness=0.005,
            )
        for x, y in ((-0.12, 0.04), (0.08, -0.06), (0.02, 0.15), (-0.18, -0.12)):
            _tendril(mesh, (x * 0.4, y * 0.4, 0.51), (x, y, 0.62), branch, 0.003)
        return {
            "form": "low dry, partly collapsed brown foliage",
            "leaf_count": 16,
            "height": 0.66,
        }

    if index == 22:
        for i in range(46):
            angle = i * 2.3999632297 + rng.uniform(-0.12, 0.12)
            level = 2 * (i + 0.5) / 46 - 1
            radius = (
                0.28
                * math.sqrt(max(0, 1 - 0.72 * level * level))
                * rng.uniform(0.88, 1.03)
            )
            root = (rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0.515)
            tip = (
                math.cos(angle) * radius,
                math.sin(angle) * radius,
                0.92 + 0.30 * level,
            )
            _tendril(mesh, root, tip, branch, 0.004, sides=3)
            for t in (0.60, 1.0):
                anchor = tuple(root[k] + (tip[k] - root[k]) * t for k in range(3))
                for side in (-1, 1):
                    direction = angle + side * 0.72
                    length = rng.uniform(0.13, 0.18)
                    leaf_tip = (
                        anchor[0] + math.cos(direction) * length,
                        anchor[1] + math.sin(direction) * length,
                        anchor[2] + rng.uniform(-0.035, 0.075),
                    )
                    _leaf(
                        mesh,
                        anchor,
                        leaf_tip,
                        rng.uniform(0.095, 0.13),
                        tones[(i + side + (t < 1)) % 6],
                        branch,
                        radius=0.0025,
                        thickness=0.008,
                    )
        for i in range(8):
            angle = i * math.tau / 8 + 0.2
            root = (0.04 * math.cos(angle), 0.04 * math.sin(angle), 0.515)
            base = (0.17 * math.cos(angle), 0.17 * math.sin(angle), 0.56)
            tip = (
                0.42 * math.cos(angle),
                0.42 * math.sin(angle),
                0.63 + rng.uniform(-0.02, 0.02),
            )
            _tendril(mesh, root, base, branch, 0.003, sides=3)
            _leaf(
                mesh,
                base,
                tip,
                0.15,
                tones[i % 6],
                branch,
                radius=0.0025,
                thickness=0.008,
            )
        return {
            "form": "rounded layered shrub with192 broad leaves rooted through54 woody branches",
            "leaf_count": 192,
            "height": 1.36,
        }

    if index == 23:
        # Branch tips carry compact leaf clusters, while exposed stems keep the crown airy.
        leaf_count = 0
        for i in range(8):
            a = i * math.tau / 8 + 0.2
            r = 0.08 + (i % 3) * 0.04
            root = (r * math.cos(a), r * math.sin(a), 0.515)
            crown_radius = 0.29 * math.sqrt((i + 0.5) / 8)
            tip = (
                crown_radius * math.cos(a),
                crown_radius * math.sin(a),
                rng.uniform(1.30, 1.48),
            )
            _tendril(mesh, root, tip, branch, 0.006, sides=4)
            for nominal_t in (0.10, 0.35, 0.60, 0.92):
                t = nominal_t + rng.uniform(-0.035, 0.035)
                anchor = tuple(root[k] + (tip[k] - root[k]) * t for k in range(3))
                for offset in (-1.0, -0.3, 0.3, 1.0):
                    leaf_ang = a + offset
                    leaf_scale = 0.70 if nominal_t > 0.7 else 1.0
                    leaf_tip = (
                        anchor[0]
                        + math.cos(leaf_ang) * rng.uniform(0.10, 0.145) * leaf_scale,
                        anchor[1]
                        + math.sin(leaf_ang) * rng.uniform(0.10, 0.145) * leaf_scale,
                        anchor[2] + rng.uniform(-0.04, 0.10),
                    )
                    _leaf_blade(
                        mesh,
                        anchor,
                        leaf_tip,
                        0.075 * leaf_scale,
                        0.004,
                        leaflight if rng.random() > 0.28 else leafdark,
                    )
                    leaf_count += 1
            for tier in (0.9, 2.6):
                t = tier / 5 + rng.uniform(-0.035, 0.035)
                sx = root[0] * (1 - t) + tip[0] * t
                sy = root[1] * (1 - t) + tip[1] * t
                sz = root[2] * (1 - t) + tip[2] * t
                for side in (-1, 1):
                    ang = a + side * (0.78 + 0.10 * tier)
                    length = rng.uniform(0.12, 0.18)
                    end = (
                        sx + math.cos(ang) * length,
                        sy + math.sin(ang) * length,
                        sz + rng.uniform(-0.04, 0.09),
                    )
                    _tendril(mesh, (sx, sy, sz), end, branch, 0.0035, sides=3)
                    for segment_pos in (0.18, 0.5, 0.82):
                        anchor = tuple(
                            (sx, sy, sz)[k]
                            + ((end[0], end[1], end[2])[k] - (sx, sy, sz)[k])
                            * segment_pos
                            for k in range(3)
                        )
                        sides = (-1, 1) if segment_pos != 0.5 else (1,)
                        for sideleaf in sides:
                            leaf_ang = ang + sideleaf * rng.uniform(0.65, 1.4)
                            leaf_tip = (
                                anchor[0]
                                + math.cos(leaf_ang) * rng.uniform(0.10, 0.145),
                                anchor[1]
                                + math.sin(leaf_ang) * rng.uniform(0.10, 0.145),
                                anchor[2] + rng.uniform(-0.04, 0.10),
                            )
                            _leaf_blade(
                                mesh,
                                anchor,
                                leaf_tip,
                                0.075,
                                0.004,
                                leaflight if rng.random() > 0.28 else leafdark,
                            )
                            leaf_count += 1
        for i in range(8):
            angle = i * math.tau / 8 + 0.1
            root = (0.04 * math.cos(angle), 0.04 * math.sin(angle), 0.515)
            base = (0.16 * math.cos(angle), 0.16 * math.sin(angle), 0.575)
            tip = (0.36 * math.cos(angle), 0.36 * math.sin(angle), 0.635)
            _tendril(mesh, root, base, branch, 0.003, sides=3)
            _leaf(
                mesh,
                base,
                tip,
                0.085,
                leaflight if i % 3 else leafdark,
                branch,
                radius=0.0025,
                thickness=0.007,
            )
            leaf_count += 1
        # Small source-colored warm tips occur within the mid foliage.
        for i in range(8):
            a = i * math.tau / 8
            bloom = (0.13 * math.cos(a), 0.13 * math.sin(a), 0.82 + (i % 3) * 0.06)
            _tendril(
                mesh,
                (bloom[0] * 0.4, bloom[1] * 0.4, 0.515),
                bloom,
                branch,
                0.003,
                sides=3,
            )
            mesh.ellipsoid(*bloom, 0.012, 0.012, 0.018, warm, sides=5, rings=3)
        return {
            "form": "airy branching shrub with supported clustered leaflets and warm detail",
            "leaf_count": leaf_count,
            "height": 1.48,
        }

    if index == 24:
        # Low bedding plant: many short stems, paired broad leaves, muted orange centers.
        for row in range(4):
            for col in range(7):
                x = -0.24 + col * 0.08 + rng.uniform(-0.025, 0.025)
                y = -0.20 + row * 0.13 + rng.uniform(-0.02, 0.02)
                z = (0.665 if (row + col) % 7 == 0 else 0.625) + rng.uniform(
                    -0.035, 0.035
                )
                root = (x * 0.45, y * 0.45, 0.515)
                top = (x, y, z)
                _tendril(mesh, root, top, branch, 0.003)
                for side in (-1, 1):
                    ang = (0 if side > 0 else math.pi) + rng.uniform(-0.25, 0.25)
                    end = (
                        x + math.cos(ang) * rng.uniform(0.07, 0.10),
                        y + math.sin(ang) * rng.uniform(0.07, 0.10),
                        z + rng.uniform(-0.01, 0.03),
                    )
                    _leaf(
                        mesh,
                        top,
                        end,
                        0.13,
                        leaflight if (row + col + side) % 2 else leafdark,
                        branch,
                        radius=0.002,
                        thickness=0.008,
                    )
                end = (
                    x + rng.uniform(-0.03, 0.03),
                    y - 0.075,
                    z + rng.uniform(-0.01, 0.03),
                )
                _leaf(
                    mesh,
                    top,
                    end,
                    0.1105,
                    leaflight,
                    branch,
                    radius=0.002,
                    thickness=0.008,
                )
        for i in range(9):
            a = i * math.tau / 9
            bloom = (0.20 * math.cos(a), 0.17 * math.sin(a), 0.66)
            _tendril(
                mesh,
                (bloom[0] * 0.4, bloom[1] * 0.4, 0.515),
                bloom,
                branch,
                0.003,
                sides=3,
            )
            mesh.ellipsoid(*bloom, 0.015, 0.015, 0.012, warm, sides=5, rings=3)
        for sx in (-1, 1):
            for sy in (-1, 1):
                base = (sx * 0.23 / 1.2, sy * 0.23 / 1.2, 0.55)
                _tendril(
                    mesh,
                    (sx * 0.1 / 1.2, sy * 0.1 / 1.2, 0.515),
                    base,
                    branch,
                    0.0025,
                    sides=3,
                )
                for x, y in ((0.31, 0.28), (0.28, 0.31)):
                    _leaf(
                        mesh,
                        base,
                        (sx * x / 1.2, sy * y / 1.2, 0.55),
                        0.12 / 1.2,
                        leaflight,
                        branch,
                        radius=0.002,
                        thickness=0.008,
                    )
        return {
            "form": "low compact leafy bedding plant with muted warm blooms",
            "leaf_count": 92,
            "height": 0.69,
        }

    if index == 25:
        # Thin upright woody stalks with repeated paired leaf tiers.
        for i in range(8):
            a = i * math.tau / 8 + 0.1
            x = 0.22 * math.cos(a)
            y = 0.22 * math.sin(a)
            h = 0.93 + (i % 3) * 0.07
            _tendril(mesh, (x * 0.7, y * 0.7, 0.515), (x, y, h), branch, 0.005)
            for tier in range(1, 8):
                t = tier / 8
                cx = x * (0.7 + 0.3 * t)
                cy = y * (0.7 + 0.3 * t)
                cz = 0.515 + (h - 0.515) * t
                for side in (-1, 1):
                    ang = a + side * 1.15
                    end = (
                        cx + math.cos(ang) * 0.09,
                        cy + math.sin(ang) * 0.09,
                        cz + rng.uniform(-0.015, 0.025),
                    )
                    _leaf(
                        mesh,
                        (cx, cy, cz),
                        end,
                        0.035,
                        leaflight if tier % 2 else leafdark,
                        branch,
                        radius=0.002,
                        thickness=0.005,
                    )
        return {
            "form": "several upright narrow woody stalks with alternating leaf tiers",
            "leaf_count": 112,
            "height": 1.0,
        }

    if index == 26:
        # Short, bushy bright-green planting, with low leaves near the rim.
        for i in range(28):
            a = i * math.tau / 28
            r = 0.10 + (i % 4) * 0.035
            x = r * math.cos(a)
            y = r * math.sin(a)
            h = 0.65 + (0.205 - r) * 2.0
            root = (x * 0.4, y * 0.4, 0.515)
            top = (x, y, h)
            _tendril(mesh, root, top, branch, 0.0035)
            for side in (-1, 1):
                ang = a + side * 0.86
                end = (
                    x + math.cos(ang) * 0.11,
                    y + math.sin(ang) * 0.11,
                    h + rng.uniform(-0.025, 0.025),
                )
                _leaf(
                    mesh,
                    top,
                    end,
                    0.0975,
                    leaflight if i % 3 else leafdark,
                    branch,
                    radius=0.002,
                    thickness=0.007,
                )
            end = (
                x + math.cos(a + math.pi) * 0.10,
                y + math.sin(a + math.pi) * 0.10,
                h - 0.03,
            )
            _leaf(
                mesh, top, end, 0.117, leaflight, branch, radius=0.002, thickness=0.008
            )
        return {
            "form": "short dense bright-green leafy bush",
            "leaf_count": 84,
            "height": 0.83,
        }

    if index == 27:
        # Flowering stalks carry paired leaves along their lower stems.
        for i in range(8):
            a = i * math.tau / 8 + 0.16
            r = 0.30
            x, y = r * math.cos(a), r * math.sin(a)
            top = 0.85 + (i % 3) * 0.06
            _tendril(
                mesh, (x * 0.45, y * 0.45, 0.515), (x, y, top - 0.25), branch, 0.0045
            )
            _tendril(
                mesh, (x, y, max(0.525, top - 0.36)), (x, y, top + 0.01), branch, 0.0045
            )
            for fraction in (0.25, 0.50, 0.70):
                z = 0.515 + (top - 0.515) * fraction
                lower_fraction = min(1.0, (z - 0.515) / (top - 0.25 - 0.515))
                anchor = (
                    x * (0.45 + 0.55 * lower_fraction),
                    y * (0.45 + 0.55 * lower_fraction),
                    z,
                )
                for side in (-1, 1):
                    angle = a + side * 1.1 + fraction * 0.6
                    tip = (
                        anchor[0] + math.cos(angle) * 0.18,
                        anchor[1] + math.sin(angle) * 0.18,
                        z + 0.045,
                    )
                    _leaf(
                        mesh,
                        anchor,
                        tip,
                        0.14,
                        leaflight if (i + side) % 3 else leafdark,
                        branch,
                        radius=0.002,
                        thickness=0.007,
                    )
            for j in range(9):
                z = top - 0.33 + j * 0.039
                mesh.ellipsoid(x, y, z, 0.022, 0.022, 0.024, pink, sides=4, rings=3)
                if j % 2 == 0:
                    mesh.ellipsoid(
                        x + 0.023,
                        y,
                        z + 0.005,
                        0.014,
                        0.014,
                        0.020,
                        center,
                        sides=4,
                        rings=3,
                    )
        for sx in (-1, 1):
            for sy in (-1, 1):
                base = (sx * 0.23, sy * 0.23, 0.55)
                _tendril(
                    mesh, (sx * 0.1, sy * 0.1, 0.515), base, branch, 0.0025, sides=3
                )
                for x, y in ((0.31, 0.28), (0.28, 0.31)):
                    _leaf(
                        mesh,
                        base,
                        (sx * x, sy * y, 0.55),
                        0.12,
                        leaflight,
                        branch,
                        radius=0.002,
                        thickness=0.008,
                    )
        return {
            "form": "broad leaves and eight upright pink flower spikes",
            "leaf_count": 56,
            "height": 1.08,
        }

    if index == 28:
        count = 0
        for i in range(20):
            angle = i * 2.3999632297
            root = (0.02 * math.cos(angle), 0.02 * math.sin(angle), 0.515)
            radius = 0.27 * math.sqrt((i + 0.5) / 20)
            knee = (radius * math.cos(angle), radius * math.sin(angle), 0.605)
            top = (
                knee[0],
                knee[1],
                1.06 - 0.29 * (radius / 0.27) ** 2 + 0.015 * math.sin(i * 1.7),
            )
            _tendril(mesh, root, knee, branch, 0.0035, sides=4)
            _tendril(mesh, knee, top, branch, 0.0035, sides=4)
            for level, z in enumerate(
                (0.615, 0.70 + 0.10 * (1 - radius / 0.27), top[2] - 0.03)
            ):
                anchor = (knee[0], knee[1], z)
                for side in (-1, 1):
                    inward = level == 1 or (level == 2 and side < 0)
                    a = angle + side * 0.8 + (math.pi if inward else 0)
                    length = rng.uniform(0.12, 0.18)
                    tip = (
                        anchor[0] + math.cos(a) * length,
                        anchor[1] + math.sin(a) * length,
                        max(0.60, anchor[2] + rng.uniform(-0.025, 0.065)),
                    )
                    _leaf(
                        mesh,
                        anchor,
                        tip,
                        rng.uniform(0.1089, 0.1694),
                        leaflight if count % 4 else leafdark,
                        branch,
                        radius=0.0024,
                        thickness=0.009,
                        lobed=True,
                    )
                    count += 1
        return {
            "form": "dense low branching mound with120 broad lobed leaves across inner and outer branches",
            "leaf_count": count,
            "height": 0.94,
        }

    if index == 29:
        # Sparse yellowing branches with long, drooping leaves and exposed soil.
        for i in range(8):
            a = i * math.tau / 8 + 0.24
            r = 0.07 + (i % 3) * 0.035
            x, y = r * math.cos(a), r * math.sin(a)
            h = 0.64 + (i % 3) * 0.035
            root = (x * 0.45, y * 0.45, 0.515)
            top = (x, y, h)
            _tendril(mesh, root, top, branch, 0.003)
            for side in (-1, 1):
                ang = a + side * (0.75 + 0.12 * i)
                end = (
                    x + math.cos(ang) * (0.11 + (i % 2) * 0.035),
                    y + math.sin(ang) * (0.11 + (i % 2) * 0.035),
                    h - 0.07 - rng.uniform(0, 0.05),
                )
                _leaf(mesh, top, end, 0.05, warm, branch, radius=0.002, thickness=0.005)
        return {
            "form": "sparse yellowing plant with angular drooping leaves",
            "leaf_count": 16,
            "height": 0.71,
        }
    raise ValueError(f"unhandled source plant {index}")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or (NAMES | {"DylansGardenStuff01_19"}) - set(source_art):
        raise ValueError(
            "exact plant source and matching empty-container art are required"
        )
    if (values[6], values[7]) != (128, 256) or image.size != (values[2], values[3]):
        raise ValueError(f"unexpected source packing: {values} / {image.size}")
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
        raise ValueError("Original planted-container source changed")
    for source_name in (*sorted(NAMES), "DylansGardenStuff01_19"):
        v, im = source_art[source_name]
        if (
            list(v) != SOURCE[source_name]["values"]
            or im.mode != "RGBA"
            or hashlib.sha256(im.tobytes()).hexdigest()
            != SOURCE[source_name]["rgba_sha256"]
        ):
            raise ValueError("Original matching planter source changed")
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    empty_values, empty_image = source_art["DylansGardenStuff01_19"]
    empty_canvas = Image.new("RGBA", (empty_values[6], empty_values[7]), (0, 0, 0, 0))
    empty_canvas.alpha_composite(
        empty_image.convert("RGBA"), (empty_values[4], empty_values[5])
    )
    idx = int(name.rsplit("_", 1)[1])
    mesh = Mesh()
    _pot(mesh, images, empty_canvas)
    rng = random.Random(idx * 2381 + 91)
    palette, _ = _plant_palette(images, name, canvas)
    plant_start = len(mesh.faces)
    plant_info = _build_plant(mesh, idx, palette, rng)
    xy_scale = {
        22: 1.10,
        23: 1.10,
        24: 1.20,
        25: 1.65,
        26: 1.50,
        27: 1.08,
        28: 1.50,
    }.get(idx, 1.0)
    height_scale = {22: 0.96, 24: 1.12, 26: 0.85, 28: 0.98}.get(idx, 1.0)
    dx, dy = (-0.015625, 0.015625) if idx in (24, 28) else (0, 0)
    for i in range(plant_start, len(mesh.faces)):
        ps, key, uv = mesh.faces[i]
        mesh.faces[i] = (
            [
                (
                    x * xy_scale + dx,
                    y * xy_scale + dy,
                    0.515 + (z - 0.515) * height_scale,
                )
                for x, y, z in ps
            ],
            key,
            uv,
        )
    plant_info["height"] = max(
        z for ps, key, uv in mesh.faces[plant_start:] for x, y, z in ps
    )

    mesh = _finish_owned(mesh, canvas, images, name)
    description = (
        f"{plant_info['form']}; {plant_info['leaf_count']} closed leaf blades on supported stems. "
        "Open single-course timber planter,0.86 tile square and0.58 high, with soil filled "
        "to the base and its exposed surface at0.525; floor Z0. "
        f"Actual total height {plant_info['height']:.6f}. Owned source coatings and leaf grain "
        f"from {name}, with matching original timber reference DylansGardenStuff01_19."
    )
    return mesh, description


SOURCE = {
    "DylansGardenStuff01_19": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Wooden containers",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "65",
            "solidtrans": "",
        },
        "values": [242, 314, 116, 143, 3, 106, 128, 256],
        "rgba_sha256": "fca1741a69d19e3d9abc13b5d2305be116776df593d1945252775306a70afbbf",
    },
    "DylansGardenStuff01_20": {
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
        "values": [855, 109, 113, 101, 3, 151, 128, 256],
        "rgba_sha256": "cb1029e89dde0182d892dbf24d72261bcfc78097feacba8b0f459e5cfaf7b4e6",
    },
    "DylansGardenStuff01_22": {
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
        "values": [360, 360, 113, 136, 6, 116, 128, 256],
        "rgba_sha256": "d4b8287a77d2facb00f88bade7585b0e972dc68a7f20a223e72aea4b37035748",
    },
    "DylansGardenStuff01_23": {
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
        "values": [625, 0, 113, 156, 6, 98, 128, 256],
        "rgba_sha256": "1b57e80a6b87eb5d3947ffd14b132f3258c17b099b148abbaa0725a4fb13b121",
    },
    "DylansGardenStuff01_24": {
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
        "values": [740, 153, 113, 105, 5, 149, 128, 256],
        "rgba_sha256": "1d4472089d099a4a45adbb8507922c51ddbd0b3096eb61e54eed0cd256800b92",
    },
    "DylansGardenStuff01_25": {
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
        "values": [625, 158, 113, 128, 4, 126, 128, 256],
        "rgba_sha256": "9528ecf0122e2c62d9d9c9aa80e49e921c20faf0cafac27e9e6aa04d6ade8a39",
    },
    "DylansGardenStuff01_26": {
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
        "values": [855, 0, 113, 107, 4, 147, 128, 256],
        "rgba_sha256": "bc78d038cb38d422d38835e501fc7538dcb2e0d92a0547ab2fccb93aacf4b148",
    },
    "DylansGardenStuff01_27": {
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
        "values": [475, 360, 113, 117, 6, 137, 128, 256],
        "rgba_sha256": "5b80a42dd16327c1f1fd9a991c65a0a06f0c77a2a2ce07450f716edcc05a4fb1",
    },
    "DylansGardenStuff01_28": {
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
        "values": [371, 237, 116, 121, 2, 133, 128, 256],
        "rgba_sha256": "12300ac9c668d404035c12896e92b3d8c129adbe6102cc77d8f63905de1e7d72",
    },
    "DylansGardenStuff01_29": {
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
        "values": [621, 288, 113, 102, 7, 152, 128, 256],
        "rgba_sha256": "1467f4963b34ad54f1927d9e6ff14bdd4e893043b75ebdee1a704d0d352a8e70",
    },
}


def _finish_owned(mesh, canvas, images, name):
    from projected_solid_finish import finish_source_surfaces

    triangles = Mesh()
    for ps, key, uv in mesh.faces:
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            points = [ps[k] for k in ids]
            material = key
            if "_wood_" in key or "soil" in key:
                a = tuple(points[1][k] - points[0][k] for k in range(3))
                b = tuple(points[2][k] - points[0][k] for k in range(3))
                n = (
                    a[1] * b[2] - a[2] * b[1],
                    a[2] * b[0] - a[0] * b[2],
                    a[0] * b[1] - a[1] * b[0],
                )
                axis = max(range(3), key=lambda k: abs(n[k]))
                material = key + "_" + str(axis) + ("p" if n[axis] > 0 else "m")
                images.setdefault(material, images[key])
            triangles.face(points, material, [uv[k] for k in ids])
    green_brightness = sorted(
        sum(p[:3])
        for p in canvas.getdata()
        if p[3] >= 128 and p[1] > p[0] * 1.035 and p[1] > p[2] * 1.01
    )
    leaf_uv = [uv for ps, k, uv in triangles.faces]

    def owns(key, p):
        r, g, b, a = p
        if "_wood_" in key:
            return r > g * 1.08 and g > b * 1.08
        if "soil" in key:
            return r > g * 1.08 and g > b * 1.10 and max(r, g, b) < 110
        if "pot_nails" in key:
            return r >= g and max(r, g, b) < 85
        if "pink" in key or "flower_centers" in key:
            return r > g * 1.14 and b > g * 1.1
        if "warm" in key:
            return r > g * 1.05 and g > b * 1.15 and g > 70 and r > 90
        if "branch" in key:
            return (g > r * 1.02 and g > b * 1.01) or (
                r > g * 1.10 and g > b * 1.10 and max(r, g, b) < 140
            )
        if "_leaf_" not in key:
            raise ValueError("Missing explicit source ownership rule for " + key)
        if not (g > r * 1.02 and g > b * 1.01):
            return False
        if green_brightness:
            brightness = r + g + b
            if "_leaf_tone_" in key:
                tone = int(key.split("_leaf_tone_", 1)[1].split("_", 1)[0])
                lo = green_brightness[
                    min(len(green_brightness) - 1, len(green_brightness) * tone // 6)
                ]
                hi = green_brightness[
                    min(
                        len(green_brightness) - 1,
                        len(green_brightness) * (tone + 1) // 6,
                    )
                ]
                return lo <= brightness <= hi
            if "leaf_dark" in key:
                return brightness <= green_brightness[len(green_brightness) * 2 // 5]
            if "leaf_light" in key:
                return brightness >= green_brightness[len(green_brightness) * 3 // 5]
        return True

    used = {k for ps, k, uv in triangles.faces}
    known_roles = (
        "_wood_",
        "soil",
        "pot_nails",
        "pink",
        "flower_centers",
        "warm",
        "branch",
        "_leaf_",
    )
    if any(not any(role in key for role in known_roles) for key in used):
        raise ValueError("A planted-container material lacks a source ownership rule")
    finish_source_surfaces(
        triangles,
        canvas,
        images,
        PREFIX + "_" + name + "_finish_",
        uniform_materials={k for k in used if "_wood_" not in k and "soil" not in k},
        accept_source_pixel=owns,
    )
    grain = _owned_leaf_grain(canvas.tobytes())
    if grain is not None:
        detail, rect = grain
        for key in sorted({key for ps, key, uv in triangles.faces if "_leaf_" in key}):
            base = images[key].getpixel((0, 0))
            field = Image.new("RGBA", detail.size)
            field.putdata(
                [
                    tuple(min(255, max(0, round(c * (1 + amount)))) for c in base[:3])
                    + (255,)
                    for amount in detail.getdata()
                ]
            )
            images[key] = field
    triangles.faces = [
        (
            ps,
            k,
            (
                leaf_uv[i]
                if grain is not None and "_leaf_" in k
                else [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv
            ),
        )
        for i, (ps, k, uv) in enumerate(triangles.faces)
    ]
    uniform = set()
    for key in {key for ps, key, uv in triangles.faces}:
        field = images[key]
        if field.size != (1, 1) and all(lo == hi for lo, hi in field.getextrema()):
            images[key] = Image.new("RGBA", (1, 1), field.getpixel((0, 0)))
            uniform.add(key)
    triangles.faces = [
        (ps, key, [(0.5, 0.5)] * len(ps) if key in uniform else uv)
        for ps, key, uv in triangles.faces
    ]
    aliases = {}
    for key in sorted({key for ps, key, uv in triangles.faces}):
        field = images[key]
        identity = hashlib.sha256(
            repr((field.mode, field.size)).encode() + field.tobytes()
        ).hexdigest()
        shared = PREFIX + "_material_" + identity
        images.setdefault(shared, field)
        aliases[key] = shared
    triangles.faces = [(ps, aliases[key], uv) for ps, key, uv in triangles.faces]
    for key in list(images):
        if key.startswith(PREFIX + "_") and not key.startswith(PREFIX + "_material_"):
            del images[key]
    return triangles


@lru_cache(maxsize=12)
def _owned_leaf_grain(rgba):
    canvas = Image.frombytes("RGBA", (128, 256), rgba)

    for size in (8, 6, 4):
        best = None
        for y in range(65, 190 - size):
            for x in range(12, 116 - size):
                patch = canvas.crop((x, y, x + size, y + size))
                pixels = list(patch.getdata())
                if not all(
                    p[3] >= 128 and p[1] > p[0] * 1.035 and p[1] > p[2] * 1.01
                    for p in pixels
                ):
                    continue
                mean = sum(sum(p[:3]) for p in pixels) / len(pixels)
                score = sum((sum(p[:3]) - mean) ** 2 for p in pixels)
                if best is None or score > best[0]:
                    best = (score, patch, (x, y, size, size))
        if best is not None:
            gray = best[1].convert("L")
            mean_luminance = sum(gray.getdata()) / (gray.width * gray.height)
            field = Image.new("F", gray.size)
            field.putdata(
                [
                    max(
                        -0.30,
                        min(
                            0.30, (a - mean_luminance) / max(1.0, mean_luminance) * 0.8
                        ),
                    )
                    for a in gray.getdata()
                ]
            )
            return field, best[2]
    return None
