"""Finite, source-colored flowershop arrangements for the six HavenFall sprites."""

import hashlib
import math
import random

from PIL import Image
from model_geometry import Mesh


PREFIX = "havenfall_f_wallvines02_93"
NAMES = {f"HavenFall-f_wallvines-02_{i}" for i in (93, 103, 110, 111, 118, 119)}


def _material(name, color, images, salt):
    key = f"{PREFIX}_{name}"
    if key not in images:
        rng = random.Random(
            int.from_bytes(hashlib.sha256(salt.encode()).digest()[:8], "little")
        )
        texture = Image.new("RGBA", (8, 8))
        for y in range(8):
            for x in range(8):
                variation = rng.randint(-5, 5)
                texture.putpixel(
                    (x, y),
                    tuple(max(0, min(255, c + variation)) for c in color) + (255,),
                )
        images[key] = texture
    return key


def _median_color(image, predicate, fallback):
    samples = [
        pixel[:3]
        for pixel in image.getdata()
        if pixel[3] >= 160 and predicate(*pixel[:3])
    ]
    if not samples:
        return fallback
    samples.sort(key=lambda color: (sum(color), color))
    chosen = [
        sorted(color[i] for color in samples)[len(samples) // 2] for i in range(3)
    ]
    return tuple(min(255, round(c * 1.13)) for c in chosen)


def _solid(mesh, material, points, uv=None):
    mesh.face(points, material, uv)


def _revolved_shell(mesh, center, profile, material, sides=12, phase=0.0, folds=0.0):
    """Closed hollow vessel/wrap: underside, outer wall, rim, inner wall, inner floor."""
    cx, cy = center
    rings = []
    for level, (z, radius) in enumerate(profile):
        ring = []
        for i in range(sides):
            angle = math.tau * i / sides + phase
            wave = 1 + folds * math.sin(angle * max(2, sides // 2) + 0.3)
            r = radius * wave if level == len(profile) - 1 else radius
            zz = z
            ring.append((cx + r * math.cos(angle), cy + r * math.sin(angle), zz))
        rings.append(ring)
    inside = []
    for level, (z, radius) in enumerate(profile):
        inner_ring = []
        for i in range(sides):
            angle = math.tau * i / sides + phase
            wave = (
                1 + folds * math.sin(angle * max(2, sides // 2) + 0.3)
                if level == len(profile) - 1
                else 1
            )
            r = max(0.008, radius * wave - 0.014)
            inner_ring.append((cx + r * math.cos(angle), cy + r * math.sin(angle), z))
        inside.append(inner_ring)
    for level in range(len(rings) - 1):
        low, high = rings[level], rings[level + 1]
        for i in range(sides):
            j = (i + 1) % sides
            _solid(mesh, material, [low[i], low[j], high[j], high[i]])
    for i in range(sides):
        j = (i + 1) % sides
        _solid(
            mesh, material, [rings[-1][i], rings[-1][j], inside[-1][j], inside[-1][i]]
        )
        for level in range(len(inside) - 1, 0, -1):
            _solid(
                mesh,
                material,
                [
                    inside[level][i],
                    inside[level][j],
                    inside[level - 1][j],
                    inside[level - 1][i],
                ],
            )
    _solid(mesh, material, list(reversed(rings[0])))
    _solid(mesh, material, inside[0])


def _tube(mesh, a, b, radius, material, sides=7):
    mesh.segment(a, b, radius, material, sides)


def _bloom(mesh, x, y, z, petal, center, salt, images):
    rng = random.Random(salt)
    core_r = 0.018
    mesh.ellipsoid(x, y, z, core_r, core_r, 0.014, center, 5, 3)
    petal_materials = petal if isinstance(petal, tuple) else (petal, petal)
    angle0 = rng.random() * math.tau
    for i in range(5):
        angle = angle0 + i * math.tau / 5
        radius = 0.033
        px = x + math.cos(angle) * radius
        py = y + math.sin(angle) * radius
        # Short radial petals retain a round object-space cross-section.
        mesh.ellipsoid(
            px,
            py,
            z + 0.002,
            0.036,
            0.024,
            0.014,
            petal_materials[i % len(petal_materials)],
            5,
            3,
        )


def _leaf(mesh, a, b, material, width=0.024):
    mid = tuple((a[i] + b[i]) * 0.5 for i in range(3))
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in axis))
    if length < 1e-8:
        return
    direction = tuple(v / length for v in axis)
    ref = (0, 0, 1) if abs(direction[2]) < 0.8 else (1, 0, 0)
    u = (
        direction[1] * ref[2] - direction[2] * ref[1],
        direction[2] * ref[0] - direction[0] * ref[2],
        direction[0] * ref[1] - direction[1] * ref[0],
    )
    ul = math.sqrt(sum(v * v for v in u))
    u = tuple(v / ul for v in u)
    v = (
        direction[1] * u[2] - direction[2] * u[1],
        direction[2] * u[0] - direction[0] * u[2],
        direction[0] * u[1] - direction[1] * u[0],
    )
    midpoint = tuple((a[i] + b[i]) * 0.5 for i in range(3))
    rows = []
    for t in (-0.32, 0, 0.32):
        r = math.sqrt(1 - (2 * t) ** 2)
        rows.append(
            [
                tuple(
                    midpoint[k]
                    + direction[k] * length * t
                    + width * r * math.cos(i * math.tau / 7) * u[k]
                    + width * 0.34 * r * math.sin(i * math.tau / 7) * v[k]
                    for k in range(3)
                )
                for i in range(7)
            ]
        )
    low = tuple(midpoint[k] - direction[k] * length * 0.5 for k in range(3))
    high = tuple(midpoint[k] + direction[k] * length * 0.5 for k in range(3))
    for i in range(7):
        j = (i + 1) % 7
        mesh.face([low, rows[0][j], rows[0][i]], material)
        mesh.face([rows[-1][i], rows[-1][j], high], material)
        for level in range(2):
            mesh.face(
                [
                    rows[level][i],
                    rows[level][j],
                    rows[level + 1][j],
                    rows[level + 1][i],
                ],
                material,
            )


def _vase(mesh, center, profile, material, sides=12):
    _revolved_shell(mesh, center, profile, material, sides=sides)


def _petal_colors(image, variant):
    def pale(r, g, b):
        return min(r, g, b) > 135 and max(r, g, b) - min(r, g, b) < 52

    def bright_variant(r, g, b):
        return max(r, g, b) > 100 and not (g > r * 1.06 and g > b * 1.02 and g > 85)

    white = _median_color(image, pale, (220, 218, 208))
    accent = _median_color(image, bright_variant, (184, 155, 191))
    # Flower pixels from each original drive both pale petals and the small colored blooms.
    return white, accent


def _wrap_color(image, name):
    def colored(r, g, b):
        return max(r, g, b) - min(r, g, b) > 22 and max(r, g, b) > 72

    if name.endswith("_110"):
        pred = lambda r, g, b: b > g * 0.85 and r > g * 0.82 and (r + b) > g * 2.0
    elif name.endswith("_111"):
        pred = lambda r, g, b: b > r * 0.90 and g > r * 0.90 and b > 65
    elif name.endswith("_118"):
        pred = lambda r, g, b: g > r * 0.92 and g > b * 0.84 and g > 70
    else:
        pred = lambda r, g, b: r >= g * 0.95 and g >= b * 0.92 and r > 70
    region = image.crop((0, int(image.height * 0.48), image.width, image.height))
    return _median_color(region, colored and pred, (144, 112, 136))


def _round_saucer(mesh, c, z, outer, inner, thickness, material, sides=12):
    rings = []
    for zz, radius in (
        (z, outer),
        (z + thickness, outer),
        (z + thickness, inner),
        (z + thickness * 0.42, inner * 0.78),
    ):
        rings.append(
            [
                (
                    c[0] + radius * math.cos(i * math.tau / sides),
                    c[1] + radius * math.sin(i * math.tau / sides),
                    zz,
                )
                for i in range(sides)
            ]
        )
    for i in range(sides):
        j = (i + 1) % sides
        _solid(mesh, material, [rings[0][i], rings[0][j], rings[1][j], rings[1][i]])
        _solid(mesh, material, [rings[1][i], rings[1][j], rings[2][j], rings[2][i]])
        _solid(mesh, material, [rings[2][i], rings[2][j], rings[3][j], rings[3][i]])
    _solid(mesh, material, list(reversed(rings[0])))
    _solid(mesh, material, rings[3])


def _source_finish(mesh, crop, values, images, name):
    """Bake the exact source colors onto camera-facing real surfaces only."""
    from nearest_pixels import nearest_pixels

    ox, oy = values[4], values[5]
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop, (ox, oy))
    pixels = canvas.load()
    seeds = [(x, y) for y in range(256) for x in range(128) if pixels[x, y][3] >= 200]
    nearest = nearest_pixels(seeds, 128, 256)
    texture = Image.new("RGBA", (128, 256))
    for y in range(256):
        for x in range(128):
            r, g, b, a = pixels[x, y]
            if a < 200:
                sx, sy = nearest[y * 128 + x]
                r, g, b, a = pixels[sx, sy]
            else:
                r = round((r * a + 64 * (255 - a)) / 255)
                g = round((g * a + 64 * (255 - a)) / 255)
                b = round((b * a + 64 * (255 - a)) / 255)
            texture.putpixel(
                (x, y),
                (
                    min(255, round(r * 1.2)),
                    min(255, round(g * 1.2)),
                    min(255, round(b * 1.2)),
                    255,
                ),
            )
    key = f"{PREFIX}_{name}_source_finish"
    images[key] = texture
    camera = (0.6123724357, 0.6123724357, 0.5)
    for face, (points, material, old_uv) in enumerate(mesh.faces):
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        length = math.sqrt(sum(v * v for v in normal))
        if length < 1e-12:
            raise ValueError(f"Degenerate source-facing surface: {name} face {face}")
        if sum(normal[i] * camera[i] for i in range(3)) / length <= 0.05:
            continue
        projected = []
        for x, y, z in points:
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            uv = ((u - 0.5) / 127, (v - 0.5) / 255)
            if any(not 0 <= value <= 1 for value in uv):
                raise ValueError(f"Projected source UV out of bounds: {name} {uv}")
            projected.append(uv)
        mesh.faces[face] = (points, key, projected)


def _fit_source_silhouette(mesh, crop, values, center):
    """Fit uniform horizontal scale, height and XY origin to the original pixel bounds."""
    alpha = crop.getchannel("A").point(lambda p: 255 if p >= 128 else 0)
    bounds = alpha.getbbox()
    if bounds is None:
        raise ValueError("Source has no alpha-visible object")
    sx0, sy0 = values[4] + bounds[0], values[5] + bounds[1]
    sx1, sy1 = values[4] + bounds[2], values[5] + bounds[3]
    target = (sx0, sy0, sx1, sy1)
    points = [p for face, _, _ in mesh.faces for p in face]
    if not points:
        raise ValueError("Cannot fit an empty source mesh")
    cx, cy = center
    min_z = min(z for x, y, z in points)
    screen_u = [64 + 64 * (x - y) for x, y, z in points]
    su0, su1 = min(screen_u), max(screen_u)
    if su1 <= su0:
        raise ValueError("Degenerate projected width")
    scale_xy = (sx1 - sx0) / (su1 - su0)

    def projected_v(scale_z):
        vv = [
            224
            + 32 * (cx + cy + scale_xy * ((x - cx) + (y - cy)))
            - 78.383666 * scale_z * (z - min_z)
            for x, y, z in points
        ]
        return min(vv), max(vv)

    desired_h = sy1 - sy0
    choices = [0.35 + i * (1.6 / 320) for i in range(321)]
    scale_z = min(
        choices,
        key=lambda value: abs(
            (projected_v(value)[1] - projected_v(value)[0]) - desired_h
        ),
    )
    v0, v1 = projected_v(scale_z)
    du = (sx0 + sx1) / 2 - (su0 + su1) / 2
    dv = (sy0 + sy1) / 2 - (v0 + v1) / 2
    shift_x, shift_y = (du / 64 + dv / 32) / 2, (dv / 32 - du / 64) / 2
    fitted = []
    for points, material, uv in mesh.faces:
        fitted.append(
            (
                [
                    (
                        cx + shift_x + scale_xy * (x - cx),
                        cy + shift_y + scale_xy * (y - cy),
                        scale_z * (z - min_z),
                    )
                    for x, y, z in points
                ],
                material,
                uv,
            )
        )
    mesh.faces = fitted
    return {
        "source_alpha_bbox": [sx0, sy0, sx1, sy1],
        "horizontal_scale": scale_xy,
        "vertical_scale": scale_z,
        "xy_translation": [shift_x, shift_y],
        "grounded_minimum_z": 0.0,
        "pre_fit_projection_bbox": [su0, v0, su1, v1],
    }


def _dried_arrangement(mesh, c, image, images, name, values):
    pot = _material(
        "vase_93",
        _median_color(
            image,
            lambda r, g, b: r > 120 and g > 90 and b > 55 and r - g < 75,
            (201, 174, 139),
        ),
        images,
        name,
    )
    soil = _material("earth_93", (86, 65, 42), images, name + "soil")
    stems = _material(
        "dry_stems_93",
        _median_color(
            image, lambda r, g, b: r > g > b and r > 105 and g > 70, (166, 128, 85)
        ),
        images,
        name + "stem",
    )
    dry = _material(
        "dried_heads_93",
        _median_color(
            image,
            lambda r, g, b: r > 130 and g > 95 and b > 55 and r - g < 95,
            (211, 181, 139),
        ),
        images,
        name + "heads",
    )
    _vase(
        mesh,
        c,
        [
            (0.0, 0.105),
            (0.025, 0.125),
            (0.08, 0.15),
            (0.16, 0.13),
            (0.22, 0.088),
            (0.245, 0.102),
        ],
        pot,
        12,
    )
    mesh.ellipsoid(c[0], c[1], 0.108, 0.080, 0.080, 0.108, soil, 10, 4)
    rng = random.Random(9303)
    for i in range(7):
        angle = i * math.tau / 7 + 0.2
        root = (c[0] + 0.03 * math.cos(angle), c[1] + 0.03 * math.sin(angle), 0.19)
        tip = (
            c[0] + 0.12 * math.cos(angle),
            c[1] + 0.12 * math.sin(angle),
            0.58 + rng.uniform(-0.06, 0.08),
        )
        _tube(mesh, root, tip, 0.0042, stems, 6)
        for branch in range(4):
            t = 0.34 + branch * 0.15
            base = tuple(root[k] * (1 - t) + tip[k] * t for k in range(3))
            side = -1 if (branch + i) % 2 else 1
            end = (
                base[0] + side * 0.065 * math.cos(angle + 0.8),
                base[1] + side * 0.065 * math.sin(angle + 0.8),
                base[2] + 0.045,
            )
            _tube(mesh, base, end, 0.0028, stems, 5)
            mesh.ellipsoid(*end, 0.018, 0.014, 0.022, dry, 6, 3)
            for q in range(5):
                angle = q * math.tau / 5
                x = end[0] + 0.020 * math.cos(angle)
                y = end[1] + 0.020 * math.sin(angle)
                z = end[2] + 0.008 * math.sin(angle * 2)
                mesh.ellipsoid(x, y, z, 0.014, 0.012, 0.018, dry, 6, 3)
    return "pale ceramic rounded vase with a hollow mouth, soil and seven branching dried floral stems"


def _small_terracotta(mesh, c, image, images, name):
    pot_color = _median_color(
        image,
        lambda r, g, b: r > g * 1.32 and g > b * 1.1 and r > 80 and g > 28,
        (153, 80, 39),
    )
    pot = _material("terracotta_103", pot_color, images, name)
    inner = _material("soil_103", (69, 52, 29), images, name + "soil")
    stem = _material(
        "stems_103",
        _median_color(
            image,
            lambda r, g, b: g > r * 1.05 and g > b * 1.1 and g > 60,
            (82, 112, 48),
        ),
        images,
        name + "stem",
    )
    petalwhite = _material(
        "pale_blooms_103",
        _median_color(
            image,
            lambda r, g, b: min(r, g, b) > 145 and max(r, g, b) - min(r, g, b) < 60,
            (225, 207, 200),
        ),
        images,
        name + "white",
    )
    pink = _material(
        "pink_blooms_103",
        _median_color(
            image,
            lambda r, g, b: r > g * 1.12 and b > g * 1.08 and r > 110,
            (223, 145, 184),
        ),
        images,
        name + "pink",
    )
    orange = _material(
        "orange_blooms_103",
        _median_color(
            image,
            lambda r, g, b: r > g * 1.5 and g > b * 1.25 and r > 130,
            (238, 136, 35),
        ),
        images,
        name + "orange",
    )
    yellow = _material("flower_centers_103", (194, 156, 57), images, name + "yellow")
    green = _material("leaves_103", (72, 113, 48), images, name + "green")
    _round_saucer(mesh, c, 0.0, 0.118, 0.086, 0.022, pot, 12)
    _vase(
        mesh,
        c,
        [(0.018, 0.082), (0.035, 0.102), (0.11, 0.112), (0.18, 0.095), (0.205, 0.102)],
        pot,
        10,
    )
    mesh.ellipsoid(c[0], c[1], 0.096, 0.078, 0.078, 0.078, inner, 9, 4)
    flowers = [
        (-0.075, -0.035, 0.50, pink),
        (-0.045, 0.035, 0.53, petalwhite),
        (0.04, -0.045, 0.48, orange),
        (0.075, 0.035, 0.47, petalwhite),
        (0.00, -0.075, 0.46, petalwhite),
        (-0.025, 0.075, 0.50, pink),
        (0.095, -0.055, 0.49, orange),
        (-0.10, 0.04, 0.48, petalwhite),
        (0.015, 0.09, 0.52, pink),
    ]
    for i, (dx, dy, z, petal) in enumerate(flowers):
        x, y = c[0] + dx, c[1] + dy
        root = (c[0] + dx * 0.20, c[1] + dy * 0.20, 0.08)
        base = (x, y, z - 0.004)
        _tube(mesh, root, base, 0.0036, stem, 6)
        _leaf(
            mesh,
            tuple((root[k] + base[k]) * 0.5 for k in range(3)),
            (x + 0.035, y - 0.018, z - 0.14),
            green,
            0.018,
        )
        _bloom(mesh, x, y, z, petal, yellow, 10301 + i, images)
    return "small terracotta flowerpot and saucer with soil, six supported pink, white and orange flower heads"


def _bouquet(mesh, c, image, images, name, index):
    wrap_color = _wrap_color(image, name)
    wrap = _material(f"wrap_{index}", wrap_color, images, name + "wrap")
    fold = _material(
        f"wrap_fold_{index}",
        tuple(max(0, round(v * 0.76)) for v in wrap_color),
        images,
        name + "fold",
    )
    ribbon = _material(
        f"ribbon_{index}",
        tuple(min(255, round(v * 1.1)) for v in wrap_color),
        images,
        name + "ribbon",
    )
    green_color = _median_color(
        image, lambda r, g, b: g > r * 1.02 and g > b * 1.07 and g > 45, (72, 112, 59)
    )
    greens = _material(f"foliage_{index}", green_color, images, name + "green")
    white, pastel = _petal_colors(image, index)
    pale = _material(f"petals_light_{index}", white, images, name + "pale")
    accent = _material(f"petals_accent_{index}", pastel, images, name + "accent")
    centercolor = _median_color(
        image,
        lambda r, g, b: r > 100 and g > 75 and r > g * 1.02 and b < g * 1.1,
        (183, 154, 104),
    )
    center = _material(f"flower_centers_{index}", centercolor, images, name + "center")
    stem = _material(
        f"stems_{index}",
        tuple(max(0, round(v * 0.72)) for v in green_color),
        images,
        name + "stem",
    )

    # A folded, flared paper sleeve. Alternating radial creases and a wavy rim follow
    # the visible pointed wrapper corners; the inner wall and floor remain finite.
    _revolved_shell(
        mesh,
        c,
        [(0.0, 0.14), (0.09, 0.155), (0.20, 0.18), (0.47, 0.335), (0.59, 0.35)],
        wrap,
        14,
        phase=0.11,
        folds=0.12,
    )
    # Visible vertical folded seams are solid narrow ribs integrated into the paper.
    for i in range(10):
        angle = i * math.tau / 10 + 0.11
        a = (c[0] + 0.155 * math.cos(angle), c[1] + 0.155 * math.sin(angle), 0.11)
        b = (c[0] + 0.335 * math.cos(angle), c[1] + 0.335 * math.sin(angle), 0.48)
        _tube(mesh, a, b, 0.0045, fold, 5)
    # Tied cinch and two soft bow loops with tapered hanging ends.
    mesh.torus(c[0], c[1], 0.205, 0.177, 0.018, ribbon, 12, 4)
    fx, fy = 0.125, 0.125
    mesh.ellipsoid(
        c[0] + fx - 0.046, c[1] + fy + 0.046, 0.245, 0.076, 0.025, 0.031, ribbon, 8, 4
    )
    mesh.ellipsoid(
        c[0] + fx + 0.046, c[1] + fy - 0.046, 0.245, 0.076, 0.025, 0.031, ribbon, 8, 4
    )
    mesh.ellipsoid(c[0] + fx, c[1] + fy, 0.236, 0.027, 0.026, 0.03, fold, 7, 4)
    mesh.ellipsoid(
        c[0] + fx - 0.035, c[1] + fy - 0.035, 0.12, 0.025, 0.014, 0.105, ribbon, 7, 4
    )
    mesh.ellipsoid(
        c[0] + fx + 0.005, c[1] + fy + 0.005, 0.12, 0.025, 0.014, 0.10, ribbon, 7, 4
    )

    # Stems root into the sleeve's bottom and meet the densely packed flower heads.
    flowers = []
    for count, radius, zbase, phase in (
        (8, 0.21, 0.65, 0.14),
        (7, 0.13, 0.77, 0.38),
        (5, 0.055, 0.86, 0.1),
    ):
        for i in range(count):
            angle = i * math.tau / count + phase
            x = c[0] + radius * math.cos(angle)
            y = c[1] + radius * math.sin(angle)
            z = zbase + (0.035 if i % 3 == 0 else -0.018 if i % 3 == 1 else 0.008)
            flowers.append((x, y, z))
    # Real foliage fills the crown between petals instead of a solid proxy ball.
    for i in range(10):
        angle = i * math.tau / 10 + 0.2
        start = (
            c[0] + 0.035 * math.cos(angle),
            c[1] + 0.035 * math.sin(angle),
            0.43 + (i % 3) * 0.022,
        )
        end = (
            c[0] + 0.16 * math.cos(angle),
            c[1] + 0.16 * math.sin(angle),
            0.65 + (i % 4) * 0.018,
        )
        _tube(mesh, start, end, 0.0034, stem, 6)
        _leaf(mesh, start, end, greens, 0.035)
    # The tied stem bundle rests on the sleeve's inner floor and touches each stalk.
    mesh.segment((c[0], c[1], 0.0), (c[0], c[1], 0.59), 0.045, stem, 8)
    for i, (x, y, z) in enumerate(flowers):
        root = (c[0] + (x - c[0]) * 0.10, c[1] + (y - c[1]) * 0.10, 0.49)
        base = (x, y, z - 0.004)
        _tube(mesh, root, base, 0.004, stem, 6)
        _bloom(
            mesh,
            x,
            y,
            z,
            (pale, accent) if i % 3 == 1 else pale,
            center,
            11000 + index * 100 + i,
            images,
        )
    return f"folded {index} paper bouquet with cinched ribbon, sixteen individually modeled blooms, leaves and rooted stems"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if tuple(values[-2:]) != (128, 256):
        raise ValueError(f"Unexpected source canvas for {name}: {values}")
    c = (0.078, 0.078)
    mesh = Mesh()
    if name.endswith("_93"):
        description = _dried_arrangement(mesh, c, image, images, name, values)
    elif name.endswith("_103"):
        description = _small_terracotta(mesh, c, image, images, name)
    else:
        index = int(name.rsplit("_", 1)[1])
        description = _bouquet(mesh, c, image, images, name, index)
    fit = _fit_source_silhouette(mesh, image, values, c)
    smooth_materials = {
        key
        for key in images
        if key.startswith(PREFIX)
        and any(
            word in key
            for word in (
                "petals_",
                "flower_centers_",
                "foliage_",
                "stems_",
                "leaves_",
                "dried_heads_",
                "vase_",
                "terracotta_",
            )
        )
    }
    mesh.smooth(smooth_materials)
    _source_finish(mesh, image, values, images, name)
    return (
        mesh,
        "HavenFall flowershop finite vessel/arrangement: "
        + description
        + f"; source pixel fit {fit}",
    )
