"""Source-shaped model for HavenFall's overgrown toilet variants."""

import math
import random

from PIL import Image

from model_geometry import Mesh


FACING_YAW = {"S": 0, "E": -90, "W": 90, "N": 180}
FACING_TRANSLATION = {
    "S": (0.0, 0.0),
    "E": (-0.070, -0.023),
    "W": (0.336, 0.164),
    "N": (0.180, 0.352),
}


def _face(mesh, points, material):
    mesh.face(points, material)


def _loft(mesh, rings, material, close_bottom=True, close_top=True):
    count = len(rings[0][1])
    if any(len(points) != count for _, points in rings):
        raise ValueError("loft rings must have matching point counts")
    if close_bottom:
        _face(mesh, list(reversed(rings[0][1])), material)
    for (z0, low), (z1, high) in zip(rings, rings[1:]):
        for i in range(count):
            j = (i + 1) % count
            _face(mesh, [low[i], low[j], high[j], high[i]], material)
    if close_top:
        _face(mesh, rings[-1][1], material)


def _ellipse(cx, cy, z, rx, ry, sides=16):
    return [
        (
            cx + rx * math.cos(i * math.tau / sides),
            cy + ry * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]


def _bowl(mesh, ceramic, shadow, soil):
    cx, cy = 0.0, 0.215
    rings = [
        (0.0, _ellipse(cx, cy, 0.0, 0.178, 0.185)),
        (0.075, _ellipse(cx, cy, 0.075, 0.198, 0.205)),
        (0.16, _ellipse(cx, cy, 0.16, 0.158, 0.165)),
        (0.275, _ellipse(cx, cy, 0.275, 0.176, 0.185)),
        (0.355, _ellipse(cx, cy, 0.355, 0.245, 0.252)),
        (0.435, _ellipse(cx, cy, 0.435, 0.285, 0.36)),
        (0.49, _ellipse(cx, cy, 0.49, 0.294, 0.37)),
    ]
    _loft(mesh, rings[:3], shadow, close_top=False)
    _loft(mesh, rings[2:], ceramic, close_bottom=False, close_top=False)
    outer = rings[-1][1]
    inner_top = _ellipse(cx, cy + 0.008, 0.49, 0.184, 0.19)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        _face(mesh, [outer[i], outer[j], inner_top[j], inner_top[i]], ceramic)
    inner_mid = _ellipse(cx, cy + 0.008, 0.415, 0.162, 0.168)
    inner_floor = _ellipse(cx, cy + 0.008, 0.30, 0.11, 0.12)
    for upper, lower in ((inner_top, inner_mid), (inner_mid, inner_floor)):
        for i in range(len(upper)):
            j = (i + 1) % len(upper)
            _face(mesh, [upper[i], upper[j], lower[j], lower[i]], ceramic)
    _face(mesh, inner_floor, soil)
    # A narrow molded band catches the source's double line under the seat rim.
    low_inner = _ellipse(cx, cy, 0.42, 0.275, 0.282)
    low_outer = _ellipse(cx, cy, 0.42, 0.282, 0.289)
    high_inner = _ellipse(cx, cy, 0.434, 0.282, 0.289)
    high_outer = _ellipse(cx, cy, 0.434, 0.291, 0.298)
    for i in range(len(low_inner)):
        j = (i + 1) % len(low_inner)
        _face(mesh, [low_outer[i], low_outer[j], high_outer[j], high_outer[i]], shadow)
        _face(mesh, [low_inner[j], low_inner[i], high_inner[i], high_inner[j]], shadow)
        _face(
            mesh, [high_outer[i], high_outer[j], high_inner[j], high_inner[i]], shadow
        )
        _face(mesh, [low_outer[j], low_outer[i], low_inner[i], low_inner[j]], shadow)


def _rounded_rect(cx, cy, z, hx, hy, cut=0.025):
    return [
        (cx - hx + cut, cy - hy, z),
        (cx + hx - cut, cy - hy, z),
        (cx + hx, cy - hy + cut, z),
        (cx + hx, cy + hy - cut, z),
        (cx + hx - cut, cy + hy, z),
        (cx - hx + cut, cy + hy, z),
        (cx - hx, cy + hy - cut, z),
        (cx - hx, cy - hy + cut, z),
    ]


def _tube(mesh, points, radius, material, sides=6):
    rows = []
    previous_u = None
    for i, p in enumerate(points):
        before = points[max(0, i - 1)]
        after = points[min(len(points) - 1, i + 1)]
        axis = [after[j] - before[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in axis))
        axis = [v / length for v in axis]
        if previous_u is None:
            ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
            u = [
                axis[1] * ref[2] - axis[2] * ref[1],
                axis[2] * ref[0] - axis[0] * ref[2],
                axis[0] * ref[1] - axis[1] * ref[0],
            ]
        else:
            projection = sum(previous_u[j] * axis[j] for j in range(3))
            u = [previous_u[j] - projection * axis[j] for j in range(3)]
        ul = math.sqrt(sum(v * v for v in u))
        u = [v / ul for v in u]
        v = [
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        ]
        previous_u = u
        rows.append(
            [
                tuple(
                    p[k]
                    + radius
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    _face(mesh, list(reversed(rows[0])), material)
    for segment_index, (low, high) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            for tri in ([low[i], low[j], high[j]], [low[i], high[j], high[i]]):
                a, b, c = tri
                ab = [b[k] - a[k] for k in range(3)]
                ac = [c[k] - a[k] for k in range(3)]
                n = (
                    ab[1] * ac[2] - ab[2] * ac[1],
                    ab[2] * ac[0] - ab[0] * ac[2],
                    ab[0] * ac[1] - ab[1] * ac[0],
                )
                center = tuple(sum(p[k] for p in tri) / 3 for k in range(3))
                midpoint = tuple(
                    (points[segment_index][k] + points[segment_index + 1][k]) * 0.5
                    for k in range(3)
                )
                radial = tuple(center[k] - midpoint[k] for k in range(3))
                if sum(n[k] * radial[k] for k in range(3)) < 0:
                    tri = [a, c, b]
                _face(mesh, tri, material)
    _face(mesh, rows[-1], material)


def _tank(mesh, ceramic):
    cx, cy = 0.0, -0.275
    body = [
        (0.48, _rounded_rect(cx, cy, 0.48, 0.245, 0.132, 0.035)),
        (0.55, _rounded_rect(cx, cy, 0.55, 0.245, 0.132, 0.035)),
        (0.94, _rounded_rect(cx, cy, 0.94, 0.245, 0.132, 0.035)),
        (0.975, _rounded_rect(cx, cy, 0.975, 0.235, 0.127, 0.035)),
    ]
    _loft(mesh, body, ceramic)
    lid = [
        (0.955, _rounded_rect(cx, cy, 0.955, 0.258, 0.145, 0.042)),
        (0.982, _rounded_rect(cx, cy, 0.982, 0.267, 0.151, 0.045)),
        (1.025, _rounded_rect(cx, cy, 1.025, 0.258, 0.145, 0.047)),
    ]
    _loft(mesh, lid, ceramic)


def _leaf(mesh, start, end, half_width, material, sides=8):
    axis = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    ref = (0, 0, 1) if abs(axis[2]) < 0.88 else (0, 1, 0)
    u = [
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    ]
    ul = math.sqrt(sum(v * v for v in u))
    u = [v / ul for v in u]
    v = [
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    ]
    midpoint = [start[i] + axis[i] * length * 0.48 for i in range(3)]
    points = [
        start,
        [midpoint[i] - u[i] * half_width for i in range(3)],
        end,
        [midpoint[i] + u[i] * half_width for i in range(3)],
    ]
    thick = 0.004
    front = [tuple(p[k] + v[k] * thick for k in range(3)) for p in points]
    back = [tuple(p[k] - v[k] * thick for k in range(3)) for p in points]
    _face(mesh, front, material)
    _face(mesh, list(reversed(back)), material)
    for i in range(4):
        j = (i + 1) % 4
        _face(mesh, [front[j], front[i], back[i], back[j]], material)


def _vine(mesh, points, stem, leaves, phase=0.0, count=8):
    for a, b in zip(points, points[1:]):
        delta = [b[i] - a[i] for i in range(3)]
        length = math.sqrt(sum(v * v for v in delta))
        direction = [v / length for v in delta]
        overlap = min(0.004, length * 0.12)
        start = tuple(a[i] - direction[i] * overlap for i in range(3))
        end = tuple(b[i] + direction[i] * overlap for i in range(3))
        mesh.segment(start, end, 0.006, stem, sides=6)
    rng = random.Random(
        int((sum(p[0] + p[1] + p[2] for p in points) + 2.5) * 100000) + int(phase * 10)
    )
    total_len = len(points) - 1
    for i in range(count):
        t = (i + 0.45) / count * total_len
        seg = min(len(points) - 2, int(t))
        f = t - seg
        base = tuple(
            points[seg][j] * (1 - f) + points[seg + 1][j] * f for j in range(3)
        )
        side = -1 if i % 2 else 1
        reach = rng.uniform(0.075, 0.13)
        tip = (
            base[0] + side * reach,
            base[1] + rng.uniform(-0.025, 0.045),
            base[2] + rng.uniform(-0.012, 0.035),
        )
        direction = tuple(tip[j] - base[j] for j in range(3))
        length = math.sqrt(sum(v * v for v in direction))
        start = tuple(base[j] - direction[j] / length * 0.05 for j in range(3))
        leaf_material = (
            rng.choice(leaves) if isinstance(leaves, (list, tuple)) else leaves
        )
        _leaf(mesh, start, tip, rng.uniform(0.028, 0.044), leaf_material)


def _plant(mesh, stem, leaves, soil, facing):
    # A supported root mass sits on the cistern lid; branches trail down the tank and bowl.
    mesh.ellipsoid(0.0, -0.20, 1.035, 0.06, 0.045, 0.015, soil, sides=10, rings=4)
    trunk = [
        (0.0, -0.27, 1.04),
        (-0.045, -0.215, 1.14),
        (0.025, -0.16, 1.26),
        (0.10, -0.19, 1.34),
    ]
    branches = [
        [(0.02, -0.22, 1.11), (-0.14, -0.16, 1.21), (-0.27, -0.17, 1.27)],
        [(-0.01, -0.18, 1.20), (0.18, -0.14, 1.23), (0.31, -0.20, 1.29)],
        [(0.02, -0.16, 1.25), (-0.07, -0.10, 1.33), (-0.13, -0.16, 1.39)],
        [(-0.03, -0.20, 1.13), (0.16, -0.20, 1.12), (0.26, -0.23, 1.17)],
        [
            (-0.04, -0.12, 1.16),
            (-0.08, -0.02, 1.00),
            (-0.07, 0.025, 0.81),
            (-0.02, 0.09, 0.63),
        ],
        [
            (0.02, -0.10, 1.16),
            (0.18, -0.055, 1.00),
            (0.21, 0.02, 0.83),
            (0.18, 0.10, 0.64),
        ],
        [(-0.02, -0.08, 1.10), (-0.15, -0.015, 0.94), (-0.17, 0.07, 0.75)],
        [
            (0.0, -0.11, 1.12),
            (-0.07, -0.005, 0.84),
            (-0.03, 0.095, 0.57),
            (0.01, 0.13, 0.39),
        ],
    ]
    if facing in ("S", "E"):
        trunk = [(x, y + 0.14, z - 0.20 if z > 1.10 else z) for x, y, z in trunk]
        branches = [
            [(x, y + 0.14, z - 0.20 if z > 1.10 else z) for x, y, z in branch]
            for branch in branches
        ]
    else:
        trunk = [(x, y + 0.14, min(z, 1.045)) for x, y, z in trunk]
        branches = [
            [(x, y + 0.14, min(z, 1.045)) for x, y, z in branch] for branch in branches
        ]
    _vine(mesh, trunk, stem, leaves, 1, 20 if facing in ("S", "E") else 8)
    for i, branch in enumerate(branches):
        rooted = [trunk[0], *branch]
        if facing in ("S", "E"):
            _vine(mesh, rooted, stem, leaves, i + 2, 12 if i < 4 else 8)
        else:
            _vine(mesh, rooted, stem, leaves, i + 2, 4 if i < 4 else 6)


def _upright_panel(mesh, ceramic):
    # Detached upright white ceramic lid/seat is visible on the right side of the toilet.
    # It stays a thin, closed slab rather than a camera-facing polygon.
    cy = -0.238
    bottom_center_x = 0.323
    top_center_x = 0.15
    yaw = 28.0
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    local = [
        (-0.064, -0.091, 0),
        (0.064, -0.091, 0),
        (0.064, 0.091, 0),
        (-0.064, 0.091, 0),
    ]
    lower = []
    upper = []
    for x, y, z in local:
        lower.append((bottom_center_x + x * c - y * s, cy + x * s + y * c, 0.0))
        upper.append((top_center_x + x * c - y * s, cy + x * s + y * c, 0.57))
    _face(mesh, list(reversed(lower)), ceramic)
    _face(mesh, upper, ceramic)
    for i in range(4):
        j = (i + 1) % 4
        _face(mesh, [lower[i], lower[j], upper[j], upper[i]], ceramic)


def _source_materials(name, source, images):
    rgba = source.convert("RGBA")
    pix = [p for p in rgba.getdata() if p[3] >= 128]
    classes = {
        "porcelain": lambda r, g, b: min(r, g, b) > 145
        and max(r, g, b) - min(r, g, b) < 90,
        "shadow": lambda r, g, b: max(r, g, b) < 175
        and max(r, g, b) - min(r, g, b) < 60,
        "foliage": lambda r, g, b: g > r * 1.06 and g > b * 1.08 and g < 180,
        "foliage_light": lambda r, g, b: g > r * 1.06 and g > b * 1.08 and g < 180,
        "foliage_dark": lambda r, g, b: g > r * 1.06 and g > b * 1.08 and g < 180,
        "soil": lambda r, g, b: r > g * 1.08 and g > b * 1.06 and r < 180,
    }
    result = {}
    for key, predicate in classes.items():
        samples = [p[:3] for p in pix if predicate(*p[:3])]
        if not samples:
            samples = [(205, 211, 211)] if key == "porcelain" else [(90, 105, 80)]
        rng = random.Random(name + key)
        im = Image.new("RGBA", (24, 24))
        median = tuple(
            int(sorted(p[channel] for p in samples)[len(samples) // 2])
            for channel in range(3)
        )
        gain = (
            1.22
            if key == "porcelain"
            else 1.28
            if key == "foliage_light"
            else 0.90
            if key == "foliage_dark"
            else 1.16
            if key in ("foliage", "shadow")
            else 1.12
        )
        for y in range(24):
            for x in range(24):
                broad = rng.randint(-6, 6) if x % 4 == 0 and y % 4 == 0 else 0
                noise = rng.randint(-2, 2) + broad
                im.putpixel(
                    (x, y),
                    tuple(max(0, min(255, int(v * gain + noise))) for v in median)
                    + (255,),
                )
        im = im.resize((48, 48), Image.Resampling.BICUBIC)
        material = f"havenfall_bathroom01_8_{name.rsplit('_', 1)[-1]}_{key}"
        images[material] = im
        result[key] = material
    return result


def _camera_finish(name, values, source, images):
    canvas = Image.new("RGBA", (128, 256), (205, 211, 211, 255))
    canvas.alpha_composite(source.convert("RGBA"), (values[4], values[5]))
    ceramic = Image.new("RGBA", canvas.size, (205, 211, 211, 255))
    shadow = Image.new("RGBA", canvas.size, (128, 132, 130, 255))
    source_px = canvas.load()
    ceramic_px = ceramic.load()
    shadow_px = shadow.load()
    for y in range(256):
        for x in range(128):
            r, g, b, a = source_px[x, y]
            neutral = max(r, g, b) - min(r, g, b) < 90
            if a >= 128 and neutral and min(r, g, b) > 75:
                ceramic_px[x, y] = tuple(
                    max(0, min(255, int(v * 1.18))) for v in (r, g, b)
                ) + (255,)
                if max(r, g, b) < 180:
                    shadow_px[x, y] = tuple(
                        max(0, min(255, int(v * 1.16))) for v in (r, g, b)
                    ) + (255,)
    ceramic_key = f"havenfall_bathroom01_8_{name.rsplit('_', 1)[-1]}_camera_ceramic"
    shadow_key = f"havenfall_bathroom01_8_{name.rsplit('_', 1)[-1]}_camera_shadow"
    images[ceramic_key] = ceramic
    images[shadow_key] = shadow
    return ceramic_key, shadow_key


def _project_materials(mesh, ceramic, shadow):
    remapped = Mesh()
    camera = (0.6123724357, 0.6123724357, 0.5)
    for index, (points, material, uv) in enumerate(mesh.faces):
        target = (
            ceramic
            if material.endswith("_porcelain")
            else shadow
            if material.endswith("_shadow")
            else None
        )
        a, b, c = points[:3]
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if target is not None and sum(normal[i] * camera[i] for i in range(3)) <= 1e-10:
            target = None
        if target is None:
            remapped.face(points, material, uv, mesh.face_normals.get(index))
            continue
        coords = []
        for x, y, z in points:
            u = (64 + 64 * (x - y)) / 128
            v = (224 + 32 * (x + y) - 78.383666 * z) / 256
            coords.append((max(0.0, min(1.0, u)), max(0.0, min(1.0, v))))
        remapped.face(points, target, coords, mesh.face_normals.get(index))
    return remapped


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in {
        f"HavenFall-bathroom-01_{i}" for i in (8, 9, 10, 11)
    }:
        return None
    mats = _source_materials(name, image, images)
    mesh = Mesh()
    _bowl(mesh, mats["porcelain"], mats["shadow"], mats["soil"])
    _tank(mesh, mats["porcelain"])
    facing = props.get("Facing", "S")
    if facing in ("S", "E"):
        _upright_panel(mesh, mats["porcelain"])
    _plant(
        mesh,
        mats["foliage_dark"],
        [mats["foliage"], mats["foliage_light"], mats["foliage_dark"]],
        mats["foliage_dark"],
        facing,
    )
    yaw = FACING_YAW[facing]
    dx, dy = FACING_TRANSLATION[facing]
    mesh = mesh.transformed(yaw, dx, dy)
    camera_ceramic, camera_shadow = _camera_finish(name, values, image, images)
    mesh = _project_materials(mesh, camera_ceramic, camera_shadow)
    return (
        mesh,
        "Rounded ceramic floor toilet with a real bowl cavity, raised cistern, side-stored lid, and finite rooted overgrowth; model yaw follows the original facing.",
    )
