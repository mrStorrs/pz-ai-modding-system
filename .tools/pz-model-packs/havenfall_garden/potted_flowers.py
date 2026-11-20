"""Finite, source-sampled floor plants for HavenFall-f_wallvines-02."""

import math
import random
from PIL import Image
from model_geometry import Mesh

PREFIX = "hf_fwallvines02_92"
NAMES = {f"HavenFall-f_wallvines-02_{i}" for i in (102, 114, 115, 116, 117, 92, 96, 97)}
# Pot positions and botanical sampling regions are measured on each restored 128x256 source canvas.
VARIANTS = {
    92: {
        "pots": [(64, 235, 38, 43, (43, 184, 86, 233), "amphora")],
        "blooms": [((32, 43, 123, 190), 100)],
        "leaves": [((34, 90, 122, 187), 55)],
        "stems": 38,
    },
    96: {
        "pots": [
            (48, 238, 24, 24, (37, 205, 62, 246), "wood"),
            (72, 231, 22, 23, (59, 205, 82, 245), "wood"),
            (92, 229, 23, 24, (79, 201, 106, 245), "wood"),
            (108, 235, 22, 24, (95, 205, 119, 246), "wood"),
        ],
        "blooms": [
            ((29, 116, 66, 211), 20),
            ((54, 73, 104, 182), 20),
            ((67, 101, 113, 203), 20),
            ((43, 145, 103, 214), 20),
        ],
        "leaves": [((28, 120, 113, 212), 48)],
        "stems": 7,
    },
    97: {
        "pots": [
            (50, 239, 25, 31, (37, 190, 64, 238), "darkpot"),
            (75, 232, 25, 30, (62, 191, 88, 238), "terracotta"),
            (101, 236, 26, 32, (88, 188, 116, 238), "lightpot"),
        ],
        "blooms": [
            ((24, 74, 59, 196), 33),
            ((46, 73, 88, 196), 33),
            ((76, 74, 113, 197), 33),
        ],
        "leaves": [((23, 120, 113, 202), 88)],
        "stems": 10,
    },
    102: {
        "pots": [
            (51, 221, 22, 31, (39, 187, 65, 238), "terracotta"),
            (75, 237, 25, 37, (61, 187, 88, 239), "darkpot"),
            (101, 235, 25, 35, (88, 187, 115, 239), "greenpot"),
        ],
        "blooms": [
            ((27, 72, 64, 190), 34),
            ((49, 78, 90, 194), 34),
            ((78, 82, 117, 195), 34),
        ],
        "leaves": [((25, 120, 116, 200), 88)],
        "stems": 10,
    },
    114: {
        "pots": [(64, 234, 40, 39, (42, 189, 85, 239), "lightpot")],
        "blooms": [((26, 41, 104, 202), 100)],
        "leaves": [((37, 167, 96, 207), 90)],
        "stems": 42,
    },
    115: {
        "pots": [(64, 235, 40, 70, (39, 160, 88, 238), "porcelain")],
        "blooms": [((35, 75, 94, 167), 80)],
        "leaves": [((34, 126, 94, 178), 78)],
        "stems": 18,
    },
    116: {
        "pots": [(64, 235, 57, 47, (34, 181, 97, 239), "bowl")],
        "blooms": [((13, 42, 117, 194), 85)],
        "leaves": [((13, 123, 116, 199), 70)],
        "stems": 25,
    },
    117: {
        "pots": [(64, 235, 25, 42, (46, 183, 82, 238), "bluepot")],
        "blooms": [((9, 48, 119, 190), 120)],
        "leaves": [((25, 133, 105, 191), 100)],
        "stems": 36,
    },
}


def _rgb_texture(images, key, rgb, size=4):
    if key not in images:
        images[key] = Image.new(
            "RGBA", (size, size), tuple(max(0, min(255, int(c))) for c in rgb) + (255,)
        )
    return key


def _world(u, v, z):
    dx = (u - 64.0) / 64.0
    xy = (v - 224.0 + 78.383666 * z) / 32.0
    return ((xy + dx) * 0.5, (xy - dx) * 0.5, z)


def _world_source(u, v, z, depth):
    return _world(u, v, z + depth * 32.0 / 78.383666)


def _sample_rgb(canvas, u, v, fallback=(128, 128, 128)):
    x, y = int(round(u)), int(round(v))
    if not (0 <= x < canvas.width and 0 <= y < canvas.height):
        return fallback
    r, g, b, a = canvas.getpixel((x, y))
    return (r, g, b) if a else fallback


def _palette(canvas, region, count=8, predicate=None):
    x0, y0, x1, y1 = region
    colors = {}
    for y in range(max(0, y0), min(canvas.height, y1)):
        for x in range(max(0, x0), min(canvas.width, x1)):
            r, g, b, a = canvas.getpixel((x, y))
            if a < 96 or predicate and not predicate(r, g, b):
                continue
            key = (r // 12, g // 12, b // 12)
            colors[key] = colors.get(key, [0, [0, 0, 0]])
            colors[key][0] += 1
            for i, c in enumerate((r, g, b)):
                colors[key][1][i] += c
    ranked = sorted(colors.values(), key=lambda row: row[0], reverse=True)[:count]
    return [tuple(round(c / n) for c in sums) for n, sums in ranked] or [
        (190, 190, 190)
    ]


def _nearest(rgb, palette):
    return min(palette, key=lambda color: sum((a - b) ** 2 for a, b in zip(rgb, color)))


def _ring_mesh(mesh, cx, cy, z0, profile, material, sides=12):
    rings = []
    for radius, z in profile:
        rings.append(
            [
                (
                    cx + radius * math.cos(i * math.tau / sides),
                    cy + radius * math.sin(i * math.tau / sides),
                    z0 + z,
                )
                for i in range(sides)
            ]
        )
    for low, high in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([low[i], low[j], high[j], high[i]], material)
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)


def _pot_shell(
    mesh, cx, cy, height, radius, style, material, inner_material, soil_material
):
    profiles = {
        "wood": ((0.64, 0.75, 0.80, 0.80, 0.78), (0.0, 0.08, 0.32, 0.88, 1.0)),
        "porcelain": (
            (0.52, 0.64, 0.90, 1.0, 0.88, 0.72),
            (0.0, 0.08, 0.28, 0.62, 0.86, 1.0),
        ),
        "amphora": (
            (0.48, 0.61, 0.88, 1.0, 0.94, 0.76),
            (0.0, 0.10, 0.31, 0.59, 0.84, 1.0),
        ),
        "bowl": (
            (0.55, 0.70, 0.94, 1.0, 0.97, 0.84),
            (0.0, 0.12, 0.36, 0.66, 0.90, 1.0),
        ),
        "default": ((0.66, 0.76, 0.91, 1.0, 0.98), (0.0, 0.10, 0.35, 0.84, 1.0)),
    }
    outer_scale, levels = profiles.get(style, profiles["default"])
    outer = [(radius * scale, height * z) for scale, z in zip(outer_scale, levels)]
    inner_top = (radius * 0.76, height * 0.94)
    inner_bottom = (radius * 0.50, height * 0.10)
    rings = []
    for ring_radius, z in outer:
        rings.append(
            [
                (
                    cx + ring_radius * math.cos(i * math.tau / 12),
                    cy + ring_radius * math.sin(i * math.tau / 12),
                    z,
                )
                for i in range(12)
            ]
        )
    top_outer = rings[-1]
    top_inner = [
        (
            cx + inner_top[0] * math.cos(i * math.tau / 12),
            cy + inner_top[0] * math.sin(i * math.tau / 12),
            inner_top[1],
        )
        for i in range(12)
    ]
    for i in range(12):
        j = (i + 1) % 12
        mesh.face([top_outer[i], top_outer[j], top_inner[j], top_inner[i]], material)
    # The inner wall ends at the visible soil line; the soil cap closes the filled planter.
    soil_t = 0.10 / 0.84
    soil_z = height * 0.84
    soil_radius = radius * (0.76 + (0.50 - 0.76) * soil_t)
    soil_ring = [
        (
            cx + soil_radius * math.cos(i * math.tau / 12),
            cy + soil_radius * math.sin(i * math.tau / 12),
            soil_z,
        )
        for i in range(12)
    ]
    for i in range(12):
        j = (i + 1) % 12
        mesh.face(
            [top_inner[i], top_inner[j], soil_ring[j], soil_ring[i]], inner_material
        )
    mesh.face(soil_ring, soil_material)
    for low, high in zip(rings, rings[1:]):
        for i in range(12):
            j = (i + 1) % 12
            mesh.face([low[i], low[j], high[j], high[i]], material)
    mesh.face(rings[0][::-1], material)


def _pot(
    mesh, canvas, images, name, center_u, base_v, width_px, height_px, region, style
):
    r = width_px / 128.0
    h = height_px / 78.383666
    ground = _world(center_u, base_v, 0.0)
    cx, cy = ground[:2]
    x0, y0, x1, y1 = region
    source_colors = []
    for y in range(max(0, y0), min(canvas.height, y1)):
        for x in range(max(0, x0), min(canvas.width, x1)):
            pr, pg, pb, alpha = canvas.getpixel((x, y))
            if alpha > 100 and max(pr, pg, pb) > 55:
                source_colors.append((pr, pg, pb))
    source_colors.sort(key=lambda c: (sum(c), c[0]))
    if source_colors:
        shell_color = tuple(
            int(source_colors[len(source_colors) * 2 // 3][i]) for i in range(3)
        )
    else:
        shell_color = {
            "terracotta": (151, 89, 59),
            "wood": (107, 72, 48),
            "darkpot": (100, 110, 104),
            "greenpot": (115, 120, 64),
            "lightpot": (204, 191, 163),
            "porcelain": (220, 218, 208),
            "bluepot": (137, 184, 187),
        }.get(style, (170, 150, 120))
    shell = _rgb_texture(images, f"{PREFIX}_{name}_{style}_body", shell_color)
    inner = _rgb_texture(
        images, f"{PREFIX}_{name}_{style}_inside", tuple(c * 0.42 for c in shell_color)
    )
    soil = _rgb_texture(images, f"{PREFIX}_{name}_soil", (75, 58, 37))
    if style == "wood":
        profile = [
            (r * 0.64, 0),
            (r * 0.75, h * 0.12),
            (r * 0.80, h * 0.9),
            (r * 0.78, h),
        ]
    elif style == "porcelain":
        profile = [
            (r * 0.58, 0),
            (r * 0.80, h * 0.08),
            (r * 0.95, h * 0.24),
            (r * 0.76, h * 0.62),
            (r * 0.68, h * 0.92),
            (r * 0.84, h),
        ]
    else:
        profile = [(r * 0.66, 0), (r * 0.76, h * 0.10), (r, h * 0.84), (r * 0.98, h)]
    _pot_shell(mesh, cx, cy, h, r, style, shell, inner, soil)
    if style in ("wood", "terracotta"):
        band = _rgb_texture(
            images,
            f"{PREFIX}_{name}_{style}_band",
            tuple(c * 0.72 for c in shell_color),
        )
        mesh.torus(cx, cy, h * 0.08, r * 0.72, 0.018, band, sides=12, rings=4)
    if style == "wood":
        stave = _rgb_texture(
            images, f"{PREFIX}_{name}_stave", tuple(c * 0.78 for c in shell_color)
        )
        band = _rgb_texture(
            images, f"{PREFIX}_{name}_hoop", tuple(c * 0.60 for c in shell_color)
        )
        mesh.torus(cx, cy, h * 0.16, r * 0.78, 0.012, band, sides=8, rings=3)
        mesh.torus(cx, cy, h * 0.86, r * 0.79, 0.012, band, sides=8, rings=3)
        for i in range(5):
            angle = i * math.tau / 5
            _rod(
                mesh,
                (
                    cx + math.cos(angle) * r * 0.78,
                    cy + math.sin(angle) * r * 0.78,
                    h * 0.12,
                ),
                (
                    cx + math.cos(angle) * r * 0.78,
                    cy + math.sin(angle) * r * 0.78,
                    h * 0.90,
                ),
                0.007,
                stave,
                sides=4,
            )
    return shell, inner, soil


def _rod(mesh, a, b, radius, material, sides=5):
    mesh.segment(a, b, radius, material, sides=sides)


def _flower(mesh, point, radius, rgb, images, key):
    x, y, z = point
    petal = _rgb_texture(images, key + "_petal", rgb)
    mesh.ellipsoid(
        x, y, z, radius, radius * 0.82, radius * 0.74, petal, sides=4, rings=2
    )


def _stalk_flower(mesh, root, center, radius, stem_material, flower_material, sides=4):
    axis = [center[i] - root[i] for i in range(3)]
    length = math.sqrt(sum(value * value for value in axis))
    axis = [value / length for value in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    u_length = math.sqrt(sum(value * value for value in u))
    u = [value / u_length for value in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    neck = [center[i] - axis[i] * radius for i in range(3)]
    lower = [center[i] - axis[i] * radius * 0.32 for i in range(3)]
    upper = [center[i] + axis[i] * radius * 0.50 for i in range(3)]
    tip = [center[i] + axis[i] * radius for i in range(3)]
    stem_radius = 0.0045

    def ring(origin, ring_radius):
        return [
            tuple(
                origin[k]
                + ring_radius
                * (
                    u[k] * math.cos(j * math.tau / sides)
                    + v[k] * math.sin(j * math.tau / sides)
                )
                for k in range(3)
            )
            for j in range(sides)
        ]

    lower_ring = ring(root, stem_radius)
    neck_ring = ring(neck, stem_radius)
    bloom_low = ring(lower, radius * 0.78)
    bloom_high = ring(upper, radius * 0.56)
    mesh.face(lower_ring[::-1], stem_material)
    for low, high, material in (
        (lower_ring, neck_ring, stem_material),
        (neck_ring, bloom_low, flower_material),
        (bloom_low, bloom_high, flower_material),
    ):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([low[i], low[j], high[j], high[i]], material)
    for i in range(sides):
        mesh.face([bloom_high[i], bloom_high[(i + 1) % sides], tip], flower_material)


def _source_candidates(canvas, region, predicate):
    x0, y0, x1, y1 = region
    return [
        (x + 0.5, y + 0.5, canvas.getpixel((x, y))[:3])
        for y in range(max(0, y0), min(canvas.height, y1))
        for x in range(max(0, x0), min(canvas.width, x1))
        if canvas.getpixel((x, y))[3] >= 100 and predicate(*canvas.getpixel((x, y))[:3])
    ]


def _scatter(candidates, count, rng, min_spacing=5.0):
    rng.shuffle(candidates)
    selected = []
    for x, y, rgb in candidates:
        if all(
            (x - sx) ** 2 + (y - sy) ** 2 >= min_spacing**2 for sx, sy, _ in selected
        ):
            selected.append((x, y, rgb))
            if len(selected) >= count:
                break
    return selected


def _make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError(
            "Original source art is required for every HavenFall flower variant"
        )
    variant = int(name.rsplit("_", 1)[1])
    spec = VARIANTS[variant]
    canvas = Image.new("RGBA", (values[-2], values[-1]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    mesh = Mesh()
    rng = random.Random(f"{PREFIX}:{name}")
    pot_tops = []
    smooth_materials = []
    for i, (u, base_v, width_px, height_px, pot_region, style) in enumerate(
        spec["pots"]
    ):
        smooth_materials.extend(
            _pot(
                mesh,
                canvas,
                images,
                f"{name}_{i}",
                u,
                base_v,
                width_px,
                height_px,
                pot_region,
                style,
            )
        )
        base = _world(u, base_v, 0)
        pot_tops.append(
            (
                base[0],
                base[1],
                height_px / 78.383666,
                width_px / 128.0,
                u,
                base_v,
                base_v - height_px,
            )
        )
    flower_materials = []
    for region, count in spec["blooms"]:
        palette = _palette(
            canvas,
            region,
            8,
            lambda r, g, b: max(r, g, b) > 125 and not (g > r * 1.16 and g > b * 1.08),
        )
        flower_materials.append((region, count, palette))
    leaf_region = spec["leaves"][0][0]
    green_predicate = lambda r, g, b: g > r * 1.05 and g > b * 1.03 and g > 45
    leaf_colors = _palette(canvas, leaf_region, 4, green_predicate)
    if not _source_candidates(canvas, leaf_region, green_predicate):
        leaf_colors = _palette(canvas, leaf_region, 4)
    leaf_keys = [
        _rgb_texture(images, f"{PREFIX}_{name}_leaf{i}", color)
        for i, color in enumerate(leaf_colors)
    ]
    stem_color = (
        _sample_rgb(canvas, 64, 180, (92, 67, 50)) if variant == 92 else (92, 67, 50)
    )
    if variant not in (92, 117):
        stem_color = tuple(int(c * 0.72) for c in leaf_colors[0])
    stem = _rgb_texture(images, f"{PREFIX}_{name}_stem", stem_color)
    if variant == 117:
        stem = _rgb_texture(
            images, f"{PREFIX}_{name}_trunk", _sample_rgb(canvas, 64, 184, (92, 67, 50))
        )
        pot = pot_tops[0]
        root_z = pot[2] * 0.84 - 0.004
        trunk_top = pot[2] + 0.64
        _rod(
            mesh,
            (pot[0], pot[1], root_z),
            (pot[0], pot[1], trunk_top),
            0.018,
            stem,
            sides=6,
        )
        for offset in (-0.18, 0.18):
            _rod(
                mesh,
                (pot[0], pot[1], pot[2] + 0.38),
                (pot[0] + offset, pot[1] - offset * 0.35, pot[2] + 0.76),
                0.009,
                stem,
                sides=5,
            )
    candidate_heads = []
    for region, count, palette in flower_materials:
        white_or_color = lambda r, g, b: max(r, g, b) > 150 and not (
            g > r * 1.20 and g > b * 1.12
        )
        choices = _source_candidates(canvas, region, white_or_color)
        selected = _scatter(choices, count, rng, max(3.6, 190 / max(count, 1)))
        if not selected:
            selected = _scatter(
                _source_candidates(canvas, region, lambda r, g, b: max(r, g, b) > 100),
                count,
                rng,
                3.0,
            )
        for x, y, rgb in selected:
            pot = min(pot_tops, key=lambda item: abs(item[4] - x))
            depth = rng.uniform(-pot[3] * 0.72, pot[3] * 0.72)
            radius = (
                rng.uniform(0.040, 0.058)
                if variant == 96
                else rng.uniform(0.030, 0.046)
            )
            candidate_heads.append(
                (x, y, _nearest(rgb, palette), region, depth, radius, pot[5])
            )
    for i, (u, v, rgb, region, depth, radius, base_v) in enumerate(candidate_heads):
        z = max(0.07, (base_v - v) / 78.383666)
        p = _world_source(u, v, z, depth)
        sample_key = f"{PREFIX}_{name}_flower{int(rgb[0] // 16)}_{int(rgb[1] // 16)}_{int(rgb[2] // 16)}"
        flower_material = _rgb_texture(images, sample_key + "_petal", rgb)
        pot = min(pot_tops, key=lambda item: abs(item[4] - u))
        if variant == 117:
            root_z = pot[2] * 0.84 - 0.004 + (z - pot[2]) * 0.32
            root = (pot[0], pot[1], root_z)
        else:
            root = (pot[0], pot[1], pot[2] * 0.84 - 0.004)
        _stalk_flower(mesh, root, p, radius, stem, flower_material)
        smooth_materials.append(flower_material)
    # Source-visible green clusters are represented as bounded leaves and rooted stems.
    leaf_count = spec["leaves"][0][1]
    leaf_candidates = _source_candidates(canvas, leaf_region, green_predicate)
    selected_leaves = _scatter(leaf_candidates, leaf_count, rng, 4.0)
    for i, (u, v, rgb) in enumerate(selected_leaves):
        pot = min(pot_tops, key=lambda p: abs(p[4] - u))
        z = max(pot[2] + 0.04, (pot[5] - v) / 78.383666)
        depth = rng.uniform(-pot[3] * 0.72, pot[3] * 0.72)
        x, y, z = _world_source(u, v, z, depth)
        material = leaf_keys[i % len(leaf_keys)]
        leaf_center = (x, y, z)
        leaf_length = rng.uniform(0.034, 0.060)
        root = (pot[0], pot[1], pot[2] * 0.84 - 0.004)
        _stalk_flower(mesh, root, leaf_center, leaf_length * 0.78, stem, material)
    mesh.smooth(set(smooth_materials + leaf_keys + [stem]))
    return (
        mesh,
        f"HavenFall floor flower arrangement {variant}: {len(spec['pots'])} individual hollow-planter forms, {len(candidate_heads)} finite sampled blossom heads, rooted stems to each blossom and {len(selected_leaves)} source-green leaves",
    )


def make(owner, name, props, values, image, images, source_art=None):
    return _make(owner, name, props, values, image, images, source_art)
