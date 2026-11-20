"""Reference-fitted four-facing wooden HavenFall counter."""

import math
from PIL import Image
from PIL import ImageOps
from model_geometry import Mesh


NAMES = tuple(f"HavenFall-conuters-01_{i}" for i in (25, 27, 29, 31))
TURN = {"S": 0, "E": -90, "N": 180, "W": 90}
CENTERS = {
    "HavenFall-conuters-01_25": (0.0028, 0.186725),
    "HavenFall-conuters-01_27": (-0.1643, 0.008125),
    "HavenFall-conuters-01_29": (-0.0051875, -0.1408625),
    "HavenFall-conuters-01_31": (0.1823125, 0.0172375),
}
LIGHT = (0.3, 0.4, 0.8660254)
CAMERA = (0.519615, 0.69282, 0.5)
K = 78.383666
SOURCE_V0 = 120
SOURCE_HEIGHT = 136


def _material(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _wood_finish(source_art, images):
    key = "hf_counter_sampled_wood"
    if key not in images:
        values, crop = source_art[NAMES[0]]
        raw = Image.new("RGBA", (values[6], values[7]), (72, 58, 45, 255))
        raw.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
        patch = raw.crop((48, 196, 64, 212))
        tile = Image.new("RGBA", (32, 32))
        tile.paste(patch, (0, 0))
        tile.paste(ImageOps.mirror(patch), (16, 0))
        tile.paste(ImageOps.flip(patch), (0, 16))
        tile.paste(ImageOps.flip(ImageOps.mirror(patch)), (16, 16))
        images[key] = tile
    return key


def _source_canvas(name, values, image, images):
    suffix = name.rsplit("_", 1)[1]
    base = (72, 58, 45)
    full = Image.new("RGBA", (values[6], values[7]), base + (255,))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    raw = full.crop((0, SOURCE_V0, values[6], SOURCE_V0 + SOURCE_HEIGHT))
    # The authored pixels already contain the fixed-view lighting. Store one
    # inverse-lit sample per observed normal so the renderer restores that art.
    mats = {}
    for level in (0.755, 0.79, 1.0):
        key = f"hf_counter_{suffix}_src_{int(level * 1000)}"
        if key not in images:
            pixels = raw.load()
            corrected = Image.new("RGBA", raw.size)
            out = corrected.load()
            for y in range(raw.height):
                for x in range(raw.width):
                    r, g, b, _ = pixels[x, y]
                    out[x, y] = (
                        min(255, round(r / level)),
                        min(255, round(g / level)),
                        min(255, round(b / level)),
                        255,
                    )
            images[key] = corrected
        mats[round(level, 3)] = key
    return mats


def _transform(p, turn, dx, dy):
    a = math.radians(turn)
    x, y, z = p
    return (
        dx + x * math.cos(a) - y * math.sin(a),
        dy + x * math.sin(a) + y * math.cos(a),
        z,
    )


def _uv(p):
    x, y, z = p
    u = (64 + 64 * (x - y)) / 127
    v = (224 + 32 * (x + y) - K * z - SOURCE_V0) / (SOURCE_HEIGHT - 1)
    return min(1.0, max(0.0, u)), min(1.0, max(0.0, v))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    size = math.sqrt(sum(q * q for q in n))
    if size < 1e-12:
        raise ValueError("Degenerate counter face")
    return tuple(q / size for q in n)


def _face(mesh, local_points, turn, center, source_mats, generic):
    points = [_transform(p, turn, *center) for p in local_points]
    n = _normal(points)
    if source_mats and sum(n[i] * CAMERA[i] for i in range(3)) > 0:
        shade = 0.65 + 0.35 * max(0.0, sum(n[i] * LIGHT[i] for i in range(3)))
        level = min(source_mats, key=lambda value: abs(value - shade))
        material = source_mats[level]
        uv = [_uv(p) for p in points]
    else:
        material = generic
        if generic == "hf_counter_sampled_wood":
            axis = max(range(3), key=lambda i: abs(n[i]))
            axes = [i for i in range(3) if i != axis]
            lo = [min(p[i] for p in points) for i in axes]
            hi = [max(p[i] for p in points) for i in axes]
            uv = [
                (
                    0.5
                    if hi[0] - lo[0] < 1e-8
                    else (p[axes[0]] - lo[0]) / (hi[0] - lo[0]),
                    0.5
                    if hi[1] - lo[1] < 1e-8
                    else (p[axes[1]] - lo[1]) / (hi[1] - lo[1]),
                )
                for p in points
            ]
        else:
            uv = [(0.5, 0.5)] * len(points)
    mesh.face(points, material, uv)


def _box(mesh, bounds, turn, center, source_mats, generic):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for face in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, face, turn, center, source_mats, generic)


def _cap_loop(hx, hy, z, cut):
    return [
        (-hx + cut, -hy, z),
        (hx - cut, -hy, z),
        (hx, -hy + cut, z),
        (hx, hy - cut, z),
        (hx - cut, hy, z),
        (-hx + cut, hy, z),
        (-hx, hy - cut, z),
        (-hx, -hy + cut, z),
    ]


def _countertop(mesh, turn, center, source_mats, generic):
    lower = _cap_loop(0.5141, 0.2967, 0.744, 0.018)
    upper = _cap_loop(0.5141, 0.2967, 0.8742, 0.018)
    _face(mesh, list(reversed(lower)), turn, center, source_mats, generic)
    _face(mesh, upper, turn, center, source_mats, generic)
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        _face(
            mesh,
            [lower[i], lower[j], upper[j], upper[i]],
            turn,
            center,
            source_mats,
            generic,
        )


def _cylinder_y(mesh, x, y0, y1, z, radius, material, turn, center, sides=10):
    lo = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y0,
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    hi = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y1,
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    _face(mesh, lo, turn, center, {}, material)
    _face(mesh, hi[::-1], turn, center, {}, material)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [lo[i], hi[i], hi[j], lo[j]], turn, center, {}, material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None

    facing = props.get("Facing", "S")
    turn = TURN[facing]
    center = CENTERS[name]
    source_mats = _source_canvas(name, values, image, images)
    wood = _wood_finish(source_art or {NAMES[0]: (values, image)}, images)
    dark = _material(images, "hf_counter_door_shadow", (49, 39, 30))
    hardware = _material(images, "hf_counter_dark_bronze", (63, 53, 39))
    mesh = Mesh()

    # Reference bounds are 1.0282 x 0.5934 x 0.8742. The closed carcass
    # retains the source's per-facing world anchor while the plinth and cap
    # provide their real support and thick overhanging work surface.
    _box(
        mesh,
        (-0.489, 0.489, -0.273, 0.273, 0.035, 0.758),
        turn,
        center,
        source_mats,
        wood,
    )
    _box(
        mesh,
        (-0.501, 0.501, -0.285, 0.285, 0.0, 0.078),
        turn,
        center,
        source_mats,
        wood,
    )
    _countertop(mesh, turn, center, source_mats, wood)

    # The double doors are separate finite panels with a true center gap. Their
    # shallow inset faces and raised rails follow the painted door divisions.
    for x0, x1 in ((-0.451, -0.006), (0.006, 0.451)):
        _box(
            mesh, (x0, x1, 0.252, 0.297, 0.087, 0.695), turn, center, source_mats, dark
        )
        left, right = x0 + 0.018, x1 - 0.018
        low, high = 0.125, 0.659
        # Slightly recessed center panel; the surrounding slab remains the
        # visible raised stile/rail and is part of the same supported door.
        _box(
            mesh,
            (left + 0.004, right - 0.004, 0.287, 0.301, low, high),
            turn,
            center,
            source_mats,
            dark,
        )

    # The two small dark knobs sit near the inner upper corners, as painted.
    for x in (-0.035, 0.035):
        _cylinder_y(mesh, x, 0.292, 0.321, 0.602, 0.013, hardware, turn, center, 12)

    return (
        mesh,
        "low rectangular plank counter with thick wood top, grounded toe plinth, double inset doors, source-matched front/side grain, and paired dark knobs",
    )
