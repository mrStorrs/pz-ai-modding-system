"""Freestanding printed warning board with finite metal A-frame supports."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_01_48", "cathaya_furniture_01_49"}
PREFIX = "cathaya_warning_block1_"
K = 78.383666
PANEL_CORNERS = {
    "cathaya_furniture_01_48": ((8, 20), (76, 38), (68, 83), (0, 66)),
    "cathaya_furniture_01_49": ((24, 35), (95, 15), (100, 70), (31, 91)),
}
CAPS = {
    "cathaya_furniture_01_48": ((18, 6), (80, 29)),
    "cathaya_furniture_01_49": ((83, 5), (27, 31)),
}
FEET = {
    "cathaya_furniture_01_48": ((7, 80), (30, 86), (69, 108), (98, 92)),
    "cathaya_furniture_01_49": ((98, 88), (73, 91), (41, 110), (3, 92)),
}


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _face(mesh, points, expected, material, uv=None):
    n = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
    if _dot(n, expected) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _box(mesh, bounds, material):
    x0, y0, z0, x1, y1, z1 = bounds
    p = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    ]
    for ids, n in (
        ((3, 2, 1, 0), (0, 0, -1)),
        ((4, 5, 6, 7), (0, 0, 1)),
        ((0, 1, 5, 4), (0, -1, 0)),
        ((1, 2, 6, 5), (1, 0, 0)),
        ((2, 3, 7, 6), (0, 1, 0)),
        ((3, 0, 4, 7), (-1, 0, 0)),
    ):
        _face(mesh, [p[i] for i in ids], n, material)


def _beam(mesh, a, b, width, depth, material, facing):
    axis = _sub(b, a)
    length = math.sqrt(_dot(axis, axis))
    axis = tuple(v / length for v in axis)
    normal = (0, 1, 0) if facing == "S" else (1, 0, 0)
    across = _cross(axis, normal)
    mag = math.sqrt(_dot(across, across))
    if mag < 1e-6:
        normal = (1, 0, 0) if facing == "S" else (0, 1, 0)
        across = _cross(axis, normal)
        mag = math.sqrt(_dot(across, across))
    across = tuple(v / mag for v in across)
    thick = _cross(axis, across)
    thick = tuple(v / math.sqrt(_dot(thick, thick)) for v in thick)
    points = []
    for endpoint in (a, b):
        for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            points.append(
                tuple(
                    endpoint[j] + sa * width / 2 * across[j] + sb * depth / 2 * thick[j]
                    for j in range(3)
                )
            )
    lo, hi = points[:4], points[4:]
    _face(mesh, list(reversed(lo)), tuple(-v for v in axis), material)
    _face(mesh, hi, axis, material)
    for i in range(4):
        j = (i + 1) % 4
        side = _cross(_sub(points[j], points[i]), axis)
        _face(
            mesh, [points[i], points[j], points[j + 4], points[i + 4]], side, material
        )


def _ellipsoid(mesh, center, radii, material, sides=12, rings=6):
    x, y, z = center
    rx, ry, rz = radii
    rows = []
    for k in range(1, rings):
        phi = -math.pi / 2 + math.pi * k / rings
        rows.append(
            [
                (
                    x + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                    y + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                    z + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
        )
    bottom = (x, y, z - rz)
    top = (x, y, z + rz)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [bottom, rows[0][j], rows[0][i]],
            (rows[0][i][0] - x, rows[0][i][1] - y, rows[0][i][2] - z),
            material,
        )
        _face(
            mesh,
            [rows[-1][i], rows[-1][j], top],
            (rows[-1][i][0] - x, rows[-1][i][1] - y, rows[-1][i][2] - z),
            material,
        )
    for lo, hi in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            c = tuple(
                sum(p[q] for p in (lo[i], lo[j], hi[j], hi[i])) / 4 for q in range(3)
            )
            _face(
                mesh,
                [lo[i], lo[j], hi[j], hi[i]],
                (c[0] - x, c[1] - y, c[2] - z),
                material,
            )


def _from_source_pixel(px, py, values, facing, z=None):
    u = values[4] + px
    v = values[5] + py
    a = (u - 64) / 64
    if z is None:
        plane = 0.65
        if facing == "S":
            y = plane
            x = y + a
        else:
            x = plane
            y = x - a
        z = (224 + 32 * (x + y) - v) / K
    else:
        b = (v + K * z - 224) / 32
        if facing == "S":
            x = (a + b) / 2
            y = (b - a) / 2
        else:
            x = (a + b) / 2
            y = (b - a) / 2
    return (x, y, z)


def _ground_point(px, py, values, facing, depth):
    a = (values[4] + px - 64) / 64
    if facing == "S":
        return (depth + a, depth, 0)
    return (depth, depth - a, 0)


def _at_depth(px, py, values, facing, depth, z):
    a = (values[4] + px - 64) / 64
    v = values[5] + py
    if facing == "S":
        x = depth + a
        y = depth
    else:
        x = depth
        y = depth - a
    z = (224 + 32 * (x + y) - v) / K if z is None else z
    return (x, y, z)


def _texture(images, key, image):
    if key not in images:
        images[key] = image.convert("RGBA").copy()
    return key


def _sampled(images, key, image, predicate, default):
    if key not in images:
        px = [
            p[:3]
            for p in image.convert("RGBA").getdata()
            if p[3] >= 128 and predicate(p[:3])
        ]
        color = (
            tuple(round(sum(p[i] for p in px) / len(px)) for i in range(3))
            if px
            else default
        )
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _panel(mesh, values, image, name, images, facing):
    corners = PANEL_CORNERS[name]
    front = [_from_source_pixel(x, y, values, facing) for x, y in corners]
    depth = 0.035
    normal = (0, -1, 0) if facing == "S" else (-1, 0, 0)
    back = [tuple(p[j] + normal[j] * depth for j in range(3)) for p in front]
    face_key = _texture(images, PREFIX + "print_" + name, image)
    backing = _sampled(
        images,
        PREFIX + "backing_" + name,
        image,
        lambda c: max(c) - min(c) < 28 and 65 < sum(c) / 3 < 205,
        (92, 88, 78),
    )
    uvs = [((x + 0.5) / image.width, (y + 0.5) / image.height) for x, y in corners]
    _face(mesh, front, (0, 1, 0) if facing == "S" else (1, 0, 0), face_key, uvs)
    _face(
        mesh, list(reversed(back)), (0, -1, 0) if facing == "S" else (-1, 0, 0), backing
    )
    front_normal = (0, 1, 0) if facing == "S" else (1, 0, 0)
    for i in range(4):
        j = (i + 1) % 4
        side_normal = _cross(_sub(front[j], front[i]), front_normal)
        _face(mesh, [front[i], front[j], back[j], back[i]], side_normal, backing)
    return front, back


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Exact source art required")
    facing = props.get("Facing")
    if facing not in ("S", "E"):
        raise ValueError("Unexpected warning-block facing")
    if values[2:] != (
        [101, 111, 18, 136, 128, 256]
        if name.endswith("48")
        else [101, 120, 10, 136, 128, 256]
    ):
        raise ValueError("Unexpected source packing or canvas scale")
    mesh = Mesh()
    front, back = _panel(mesh, values, image, name, images, facing)
    # Exact composited endpoints recover the floor footprint; cap height is inferred from the source's two orange joints.
    cap_pixels = CAPS[name]
    foot_pixels = FEET[name]
    caps = [_at_depth(x, y, values, facing, 0.35, None) for x, y in cap_pixels]
    feet = [_from_source_pixel(x, y, values, facing, z=0) for x, y in foot_pixels]
    metal = _sampled(
        images,
        PREFIX + "support_" + name,
        image,
        lambda c: max(c) - min(c) < 45 and 55 < sum(c) / 3 < 190,
        (107, 103, 93),
    )
    orange = _sampled(
        images,
        PREFIX + "cap_" + name,
        image,
        lambda c: c[0] > c[1] * 1.12
        and c[1] > c[2] * 1.3
        and c[0] > 100
        and c[1] < 180,
        (186, 112, 43),
    )
    for i, cap in enumerate(caps):
        if facing == "S":
            attach_x = 0.08 if i == 0 else 0.90
            t = (attach_x - front[0][0]) / (front[1][0] - front[0][0])
            attach = (
                attach_x,
                back[0][1],
                front[0][2] + t * (front[1][2] - front[0][2]) - 0.04,
            )
        else:
            t = (cap[1] - front[0][1]) / (front[1][1] - front[0][1])
            attach = (
                back[0][0],
                cap[1],
                front[0][2] + t * (front[1][2] - front[0][2]) - 0.04,
            )
        _beam(mesh, cap, attach, 0.05, 0.04, metal, facing)
    for i, cap in enumerate(caps):
        pair = feet[2 * i : 2 * i + 2]
        for j, foot in enumerate(pair):
            sx = cap_pixels[i][0] * 0.28 + foot_pixels[2 * i + j][0] * 0.72
            sy = cap_pixels[i][1] * 0.28 + foot_pixels[2 * i + j][1] * 0.72
            mid = _at_depth(sx, sy, values, facing, 0.35, None)
            _beam(mesh, cap, mid, 0.075, 0.052, metal, facing)
            foot_top = (foot[0], foot[1], 0.07)
            _beam(mesh, mid, foot_top, 0.075, 0.052, metal, facing)
            # A broad metal shoe finishes the sawhorse leg and gives a stable ground contact.
            _box(
                mesh,
                (
                    foot[0] - 0.045,
                    foot[1] - 0.045,
                    0,
                    foot[0] + 0.045,
                    foot[1] + 0.045,
                    0.075,
                ),
                metal,
            )
        _ellipsoid(mesh, cap, (0.055, 0.055, 0.045), orange)
        # The paired legs make the A-frame side without a low crossbar in the reference.
    return (
        mesh,
        "freestanding printed warning board on four metal legs with capped joints and floor shoes",
    )
