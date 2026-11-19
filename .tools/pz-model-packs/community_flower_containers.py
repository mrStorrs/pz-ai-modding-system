"""Finite wooden flower planters with source-specific pink and blue blooms."""

import math
import hashlib
import random
from statistics import median

from PIL import Image

from model_geometry import Mesh


PREFIX = "community_flower_containers"
OWNER = "UnofficialMappersCommunityTilePack"
NAMES = ("DylansGardenStuff01_30", "DylansGardenStuff01_31")


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([(a, (0, 0)), (d, (1, 0)), (c, (1, 1)), (b, (0, 1))]),
        ([(e, (0, 0)), (f, (1, 0)), (g, (1, 1)), (h, (0, 1))]),
        ([(a, (0, 0)), (b, (1, 0)), (f, (1, 1)), (e, (0, 1))]),
        ([(d, (0, 0)), (h, (1, 0)), (g, (1, 1)), (c, (0, 1))]),
        ([(a, (0, 0)), (e, (1, 0)), (h, (1, 1)), (d, (0, 1))]),
        ([(b, (0, 0)), (c, (1, 0)), (g, (1, 1)), (f, (0, 1))]),
    ]
    for face in faces:
        mesh.face([p for p, _ in face], material, [uv for _, uv in face])


def _mat(images, name, image):
    key = PREFIX + "_" + name
    images.setdefault(key, image)
    return key


def _wood_material(images, source, name, variant):
    from nearest_pixels import nearest_pixels

    sx, sy = (-2, 0.5) if variant == "30" else (-7, -0.5)
    width, height = (64, 8) if name == "wood_rim" else (16, 32)
    texture = Image.new("RGBA", (width, height))
    points = []
    for row in range(height):
        for col in range(width):
            t = (col + 0.5) / width
            q = (row + 0.5) / height
            if name == "wood_rim":
                x, y, z = -0.30 + 0.60 * t, 0.39, 0.51 + 0.035 * q
                shade = 0.79
            elif name == "wood_shadow":
                x, y, z = 0.38, -0.30 + 0.12 * t, 0.14 + 0.29 * q
                shade = 0.755
            else:
                x, y, z = -0.30 + 0.12 * t, 0.38, 0.14 + 0.29 * q
                shade = 0.79
            u = 64 + 64 * (x - y) + sx
            v = 224 + 32 * (x + y) - 78.383666 * z + sy
            pixel = source.getpixel(
                (max(0, min(127, int(u))), max(0, min(255, int(v))))
            )
            r, g, b, a = pixel
            if a >= 160 and r > g * 1.2 and g > b * 1.15:
                texture.putpixel(
                    (col, row),
                    tuple(min(255, round(c * 0.8 / shade)) for c in pixel[:3]) + (255,),
                )
                points.append((col, row))
    if not points:
        raise ValueError("Original plain wood patch missing")
    near = nearest_pixels(points, width, height)
    for row in range(height):
        for col in range(width):
            if texture.getpixel((col, row))[3] == 0:
                texture.putpixel((col, row), texture.getpixel(near[row * width + col]))
    return _mat(images, name + "_" + variant, texture)


def _solid(images, name, color):
    return _mat(images, name, Image.new("RGBA", (8, 8), tuple(color) + (255,)))


def _octa(mesh, a, b, width, depth, material):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    u = [-axis[1], axis[0], 0]
    lu = math.hypot(u[0], u[1])
    u = [v / lu for v in u]
    v = [
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    ]
    mid = [(a[i] + b[i]) / 2 for i in range(3)]
    ring = [
        tuple(mid[i] + w * u[i] + d * v[i] for i in range(3))
        for w, d in ((width, 0), (0, depth), (-width, 0), (0, -depth))
    ]
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([a, ring[j], ring[i]], material)
        mesh.face([b, ring[i], ring[j]], material)


def _plant(mesh, idx, x, y, ztop, materials, rng):
    stem, leaves, petals, center = materials
    root = (x + rng.uniform(-0.008, 0.008), y + rng.uniform(-0.008, 0.008), 0.46)
    neck = (x, y, ztop)
    mesh.segment(root, (neck[0], neck[1], neck[2] - 0.015), 0.0032, stem, 3)
    anchor = tuple((root[i] + neck[i]) / 2 for i in range(3))
    angle = rng.random() * math.tau
    tip = (
        anchor[0] + 0.045 * math.cos(angle),
        anchor[1] + 0.045 * math.sin(angle),
        anchor[2] + 0.012,
    )
    _octa(mesh, anchor, tip, 0.014, 0.003, rng.choice(leaves))
    _bloom(mesh, x, y, ztop, petals, center, idx)


def _orient(mesh, points, material, normal):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if sum(n[i] * normal[i] for i in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _bloom(mesh, x, y, z, petals, center, idx):
    angle0 = (idx % 7) * 0.13
    rings = []
    for level in range(3):
        ring = []
        for i in range(10):
            a = i * math.tau / 10 + angle0
            c, t = math.cos(a), math.sin(a)
            if level == 0:
                r, h = 0.012, z - 0.035
            elif level == 1:
                r, h = (0.058 if i % 2 == 0 else 0.044), z - 0.020
            else:
                r, h = (0.048 if i % 2 == 0 else 0.036), (
                    z + 0.001 if i % 2 == 0 else z - 0.008
                )
            ring.append((x + r * c, y + r * t, h))
        rings.append(ring)
    for i in range(10):
        j = (i + 1) % 10
        a = (i + 0.5) * math.tau / 10 + angle0
        normal = (math.cos(a), math.sin(a), 0)
        _orient(
            mesh, [(x, y, z - 0.035), rings[0][j], rings[0][i]], petals[0], (0, 0, -1)
        )
        _orient(
            mesh, [(x, y, z - 0.003), rings[2][i], rings[2][j]], petals[1], (0, 0, 1)
        )
        for level in range(2):
            _orient(
                mesh,
                [
                    rings[level][i],
                    rings[level][j],
                    rings[level + 1][j],
                    rings[level + 1][i],
                ],
                petals[level],
                normal,
            )
    mesh.frustum(x, y, z - 0.004, 0.007, 0.006, 0.010, center, 5)


def _sample(source, predicate):
    colors = [c[:3] for c in source.getdata() if c[3] >= 160 and predicate(*c[:3])]
    if not colors:
        raise ValueError("Original flower finish samples missing")
    return tuple(int(median(c[i] for c in colors)) for i in range(3))


def _flower_centres(source, pink):
    p = source.load()
    petal = {
        (x, y)
        for y in range(145, 212)
        for x in range(128)
        if p[x, y][3] >= 150
        and (
            (
                p[x, y][0] > p[x, y][1] * 1.1
                and p[x, y][2] > p[x, y][1] * 1.05
                and p[x, y][0] > 100
                and p[x, y][2] > 70
            )
            if pink
            else (
                p[x, y][2] > p[x, y][0] * 1.1
                and p[x, y][2] > p[x, y][1] * 1.03
                and p[x, y][2] > 90
            )
        )
    }
    if not petal:
        raise ValueError("Original flower pixels missing")
    remaining = set()
    for y in range(145, 212):
        for x in range(128):
            r, g, b, a = p[x, y]
            if (
                a >= 150
                and r > 135
                and g > 95
                and b < g * 0.98
                and r > g * 0.95
                and any(
                    (x + dx, y + dy) in petal
                    for dx in range(-2, 3)
                    for dy in range(-2, 3)
                )
            ):
                remaining.add((x, y))
    centres = []
    while remaining:
        start = min(remaining, key=lambda p: (p[1], p[0]))
        remaining.remove(start)
        todo = [start]
        points = []
        while todo:
            x, y = todo.pop()
            points.append((x + 0.5, y + 0.5))
            for near in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if near in remaining:
                    remaining.remove(near)
                    todo.append(near)
        point = (
            sum(x for x, y in points) / len(points),
            sum(y for x, y in points) / len(points),
        )
        if not any((point[0] - x) ** 2 + (point[1] - y) ** 2 < 9 for x, y in centres):
            centres.append(point)
    while len(centres) < (42 if pink else 38):
        candidates = [
            (x + 0.5, y + 0.5)
            for x, y in sorted(petal)
            if all((x + 0.5 - u) ** 2 + (y + 0.5 - v) ** 2 > 15 for u, v in centres)
            and sum(
                (x + dx, y + dy) in petal for dx in range(-2, 3) for dy in range(-2, 3)
            )
            >= 4
        ]
        if not candidates:
            break
        best = max(
            candidates,
            key=lambda xy: (
                min((xy[0] - u) ** 2 + (xy[1] - v) ** 2 for u, v in centres),
                -xy[1],
                -xy[0],
            ),
        )
        near = [
            (x + 0.5, y + 0.5)
            for x, y in petal
            if (x + 0.5 - best[0]) ** 2 + (y + 0.5 - best[1]) ** 2 <= 4
        ]
        centres.append(
            (sum(x for x, y in near) / len(near), sum(y for x, y in near) / len(near))
        )
    return sorted(centres, key=lambda p: (p[1], p[0]))


def _build(name, source, images):
    mesh = Mesh()
    plank_a = _wood_material(images, source, "wood_warm", name[-2:])
    plank_b = _wood_material(images, source, "wood_shadow", name[-2:])
    rim = _wood_material(images, source, "wood_rim", name[-2:])
    pink = name.endswith("30")
    green = _sample(source, lambda r, g, b: g > r * 1.1 and g > b * 1.05 and g > 45)
    dark = _sample(source, lambda r, g, b: 15 < r < 65 and g < r and b < g)
    petal = _sample(
        source,
        (
            (lambda r, g, b: r > g * 1.1 and b > g * 1.05 and r > 100 and b > 70)
            if pink
            else (lambda r, g, b: b > r * 1.1 and b > g * 1.03 and b > 90)
        ),
    )
    light = _sample(
        source,
        (
            (lambda r, g, b: r > g * 1.05 and b > g * 1.05 and r > 180)
            if pink
            else (lambda r, g, b: b > r * 1.05 and b > g * 1.03 and b > 170)
        ),
    )
    cream = _sample(
        source, lambda r, g, b: r > 200 and g > 150 and b < g * 0.98 and r < g * 1.6
    )
    nail = _solid(images, name + "_nail_dark", dark)
    soil = _solid(images, name + "_soil", dark)
    stem = _solid(images, name + "_stems", green)
    leaf_a = _solid(images, name + "_leaf_green", green)
    leaf_b = leaf_a
    petals = (
        _solid(images, name + "_petals", petal),
        _solid(images, name + "_petals_light", light),
    )
    center = _solid(images, name + "_flower_centres", cream)
    half = 0.43
    post = 0.052
    _box(
        mesh,
        (-half + 0.02, half - 0.02, -half + 0.02, half - 0.02, 0.0, 0.065),
        plank_b,
    )
    for xside in (-1, 1):
        x = xside * (half - post * 0.5)
        for yside in (-1, 1):
            y = yside * (half - post * 0.5)
            _box(
                mesh,
                (x - post / 2, x + post / 2, y - post / 2, y + post / 2, 0.045, 0.60),
                plank_b,
            )
    inner = half - post
    for side in (-1, 1):
        x = side * (half - 0.105)
        _box(mesh, (x - 0.007, x + 0.007, -inner, inner, 0.08, 0.54), plank_b)
        y = side * (half - 0.105)
        _box(mesh, (-inner, inner, y - 0.007, y + 0.007, 0.08, 0.54), plank_b)
    for face_axis in ("x", "y"):
        for side in (-1, 1):
            for i in range(3):
                lo = -inner + i * (2 * inner / 3) + 0.004
                hi = -inner + (i + 1) * (2 * inner / 3) - 0.004
                zlo, zhi = 0.075, 0.535
                if face_axis == "x":
                    x = side * (half - 0.066)
                    _box(mesh, (x - 0.016, x + 0.016, lo, hi, zlo, zhi), plank_a)
                else:
                    y = side * (half - 0.066)
                    _box(mesh, (lo, hi, y - 0.016, y + 0.016, zlo, zhi), plank_a)
    for side in (-1, 1):
        _box(
            mesh,
            (
                -inner,
                inner,
                side * (half - 0.045) - 0.035,
                side * (half - 0.045) + 0.035,
                0.055,
                0.105,
            ),
            rim,
        )
        _box(
            mesh,
            (
                -inner,
                inner,
                side * (half - 0.045) - 0.035,
                side * (half - 0.045) + 0.035,
                0.535,
                0.605,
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
                0.055,
                0.105,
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
                0.535,
                0.605,
            ),
            rim,
        )
    _box(mesh, (-0.36, 0.36, -0.36, 0.36, 0.49, 0.515), soil)
    soilmat = soil
    _box(mesh, (-0.34, 0.34, -0.34, 0.34, 0.515, 0.523), soilmat)

    for side in (-1, 1):
        for edge in (-inner / 3, inner / 3):
            _box(
                mesh,
                (
                    edge - 0.01,
                    edge + 0.01,
                    side * 0.387 - 0.013,
                    side * 0.387 + 0.013,
                    0.105,
                    0.535,
                ),
                plank_a,
            )
            _box(
                mesh,
                (
                    side * 0.387 - 0.013,
                    side * 0.387 + 0.013,
                    edge - 0.01,
                    edge + 0.01,
                    0.105,
                    0.535,
                ),
                plank_a,
            )
    factor = 0.56 / 0.605
    mesh.faces = [
        ([(x, y, z * factor) for x, y, z in ps], key, uv) for ps, key, uv in mesh.faces
    ]

    rng = random.Random(300 if name.endswith("_30") else 310)
    for row in range(3):
        for col in range(4):
            lx = -0.22 + col * 0.145 + rng.uniform(-0.018, 0.018)
            ly = -0.265 + row * 0.21 + rng.uniform(-0.018, 0.018)
            mesh.ellipsoid(
                lx,
                ly,
                0.4934 + rng.uniform(-0.002, 0.002),
                0.043,
                0.027,
                0.012,
                rng.choice((leaf_a, leaf_b)),
                sides=5,
                rings=3,
            )
    flower_materials = (stem, (leaf_a, leaf_b), petals, center)
    for idx, (u, v) in enumerate(_flower_centres(source, pink)):
        z = 0.60
        sx, sy = (-2, 0.5) if pink else (-7, -0.5)
        diff = (u - sx - 64) / 64
        summ = (v - sy - 224 + 78.383666 * z) / 32
        x, y = (summ + diff) / 2, (summ - diff) / 2
        if abs(diff) > 0.67:
            continue
        summ = max(-0.67 + abs(diff), min(0.67 - abs(diff), summ))
        z = (summ * 32 - v + sy + 224) / 78.383666
        x, y = (summ + diff) / 2, (summ - diff) / 2
        if not 0.55 <= z <= 0.66:
            continue
        _plant(mesh, idx, x, y, z, flower_materials, rng)
    for side in (-1, 1):
        for other in (-1, 1):
            for z in (0.14, 0.52):
                mesh.ellipsoid(
                    side * 0.404, other * 0.431, z, 0.008, 0.003, 0.008, nail, 5, 3
                )
                mesh.ellipsoid(
                    side * 0.431, other * 0.404, z, 0.003, 0.008, 0.008, nail, 5, 3
                )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = SOURCE[name]
    original_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original_props != expected["properties"]
        or list(values) != expected["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != expected["rgba_sha256"]
    ):
        raise ValueError(f"Unexpected original flower container: {name}")
    if (values[6], values[7]) != (128, 256) or image.size != (values[2], values[3]):
        raise ValueError(f"unexpected source packing {values} / {image.size}")
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    mesh = _build(name, canvas, images)
    dx, dy = (-0.0078125, 0.0234375) if name.endswith("30") else (-0.0625, 0.046875)
    mesh = mesh.transformed(dx=dx, dy=dy)
    from projected_solid_finish import finish_source_surfaces

    finish_source_surfaces(
        mesh,
        canvas,
        images,
        PREFIX + name + "_finish_",
        accept_source_pixel=_own_finish,
    )
    return (
        mesh,
        f"Source-shaped framed wood flower planter with finite supported five-lobed rosettes and original grain; {mesh.triangles()} triangles",
    )


def _own_finish(key, p):
    r, g, b, a = p
    if a < 160:
        return False
    if "wood" in key:
        return r > g * 1.2 and g > b * 1.15
    if "petals" in key:
        return (
            (r > g * 1.05 and b > g * 1.05)
            if "01_30" in key
            else b > r * 1.05 and b > g * 1.02
        )
    if "flower_centres" in key:
        return r > 135 and g > 95 and b < g * 0.98
    if "leaf" in key or "stem" in key:
        return g > r * 1.05 and g > b * 1.03
    return max(r, g, b) < 85


SOURCE = {
    "DylansGardenStuff01_30": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Flowers Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [740, 260, 113, 101, 6, 153, 128, 256],
        "rgba_sha256": "ce9f53df29ca82cc086516234d75285515a5ce2ce5ba695fdd661618911b93cd",
    },
    "DylansGardenStuff01_31": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Flowers Container",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [590, 392, 113, 101, 1, 152, 128, 256],
        "rgba_sha256": "f07b4ba52308f5720ea23e55d215aba5b145e4fd00fc9538fff93f1377081bee",
    },
}
