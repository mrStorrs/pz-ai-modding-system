"""Finite Estate39 L-shaped base counter with a source-measured corner front."""

import hashlib
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = tuple(f"robin_cooking01_{i}" for i in (8, 10, 12, 14))
FACING_NAMES = dict(zip(("N", "E", "S", "W"), NAMES))
EXPECTED = {
    "robin_cooking01_8": (
        "8993af69978cefb85d8004a5514e754b6cdb9398ba1bd08081ba03519d2731d2",
        (0, 290, 126, 119, 1, 136, 128, 256),
    ),
    "robin_cooking01_10": (
        "2663ea1225023e9d9f67583e56c9ef3ab0bf7f7a68a9e0797bd2129c5e450a52",
        (604, 123, 105, 131, 0, 124, 128, 256),
    ),
    "robin_cooking01_12": (
        "e77fec5721e11db18616a41e8ea252f21a99fe3bd52707cdb001ba0ffbdafb34",
        (259, 121, 124, 121, 1, 125, 128, 256),
    ),
    "robin_cooking01_14": (
        "bd98bad9aba2d4d2e35a95441f113fc072b088398c88430370ab282984fc98f9",
        (385, 133, 107, 130, 20, 125, 128, 256),
    ),
}
PREFIX = "estate_black_corner_counter_"
CAMERA_K = 78.383666
PAD_X, PAD_Y = 64, 64
COUNTER_BASE = 0.105
COUNTER_TOP = 35 / 96 * 2.4494896
TOP_UNDERSIDE = COUNTER_TOP - 0.1
PROFILE_STEPS = 3
LOUVER_CENTERS = (0.20, 0.33, 0.46, 0.59, 0.72)


def profile(scale=1.0):
    corners = [
        (-0.5, -0.5),
        (0.12, -0.5),
        (0.5, -0.5),
        (0.5, 0.12),
        (0.12, 0.12),
        (0.12, 0.5),
        (-0.5, 0.5),
        (-0.5, 0.12),
    ]
    points, edge_ids, along = [], [], []
    for edge, a in enumerate(corners):
        b = corners[(edge + 1) % len(corners)]
        for i in range(PROFILE_STEPS):
            t = i / PROFILE_STEPS
            points.append(
                ((a[0] + (b[0] - a[0]) * t) * scale, (a[1] + (b[1] - a[1]) * t) * scale)
            )
            edge_ids.append(edge)
            along.append(t)
    return points, edge_ids, along


def projection(image, values, key, images):
    if key in images:
        return
    canvas = Image.new("RGBA", (256, 384), (31, 31, 31, 255))
    canvas.alpha_composite(
        image.convert("RGBA"), (PAD_X + values[4], PAD_Y + values[5])
    )
    canvas.putalpha(255)
    images[key] = canvas


def source_material(images, source_art, label, predicate, fallback):
    key = PREFIX + label
    if key in images:
        return key
    samples = []
    for name in sorted(NAMES):
        _values, image = source_art[name]
        for r, g, b, a in image.convert("RGBA").getdata():
            if a >= 180 and predicate(r, g, b):
                samples.append((r, g, b))
    if not samples:
        samples = [fallback]
    base = tuple(
        sorted(pixel[channel] for pixel in samples)[len(samples) // 2]
        for channel in range(3)
    )
    tile = Image.new("RGBA", (16, 16), base + (255,))
    images[key] = tile
    return key


def add_cap(mesh, ring, z, material, top=True):
    rectangles = [
        (-0.5, 0.12, -0.5, 0.12),
        (-0.5, 0.12, 0.12, 0.5),
        (0.12, 0.5, -0.5, 0.12),
    ]
    for x0, x1, y0, y1 in rectangles:
        xs = [x0 + (x1 - x0) * i / PROFILE_STEPS for i in range(PROFILE_STEPS + 1)]
        ys = [y0 + (y1 - y0) * i / PROFILE_STEPS for i in range(PROFILE_STEPS + 1)]
        for xi in range(PROFILE_STEPS):
            for yi in range(PROFILE_STEPS):
                pts = [
                    (xs[xi] * ring, ys[yi] * ring, z),
                    (xs[xi + 1] * ring, ys[yi] * ring, z),
                    (xs[xi + 1] * ring, ys[yi + 1] * ring, z),
                    (xs[xi] * ring, ys[yi + 1] * ring, z),
                ]
                if not top:
                    pts.reverse()
                mesh.face(pts, material)


def door_heights():
    values = {0.0, 0.07, 0.10, 0.90, 0.93, 1.0, 0.46, 0.50, 0.54}
    values.update(c + d for c in LOUVER_CENTERS for d in (-0.012, 0.0, 0.012))
    return sorted(
        COUNTER_BASE + value * (TOP_UNDERSIDE - COUNTER_BASE) for value in values
    )


def door_relief(u, z, edge_index):
    v = (z - COUNTER_BASE) / (TOP_UNDERSIDE - COUNTER_BASE)
    if u <= 1e-8 or u >= 1 - 1e-8 or v <= 1e-8 or v >= 1 - 1e-8:
        return 0.0
    if u <= 1 / 6 or u >= 5 / 6 or v <= 0.10 or v >= 0.90:
        return 0.012
    offset = -0.004
    for center in LOUVER_CENTERS:
        offset += 0.010 * max(0.0, 1.0 - abs(v - center) / 0.012)
    knob_u = 1 / 3 if edge_index == 3 else 2 / 3
    knob_r = math.sqrt(((u - knob_u) / 0.055) ** 2 + ((v - 0.50) / 0.055) ** 2)
    return offset + 0.020 * max(0.0, 1.0 - knob_r)


def normal(points):
    a = [points[1][j] - points[0][j] for j in range(3)]
    b = [points[2][j] - points[0][j] for j in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(c * c for c in n))
    return tuple(c / length for c in n)


def physical_mesh():
    mesh = Mesh()
    heights = [
        0.0,
        0.055,
        COUNTER_BASE,
        *door_heights()[1:-1],
        TOP_UNDERSIDE,
        COUNTER_TOP,
    ]
    heights = sorted(set(round(z, 8) for z in heights))
    levels = [(z, 0.91 if z == 0.0 else 0.94 if z == 0.055 else 1.0) for z in heights]
    rings = [profile(scale)[0] for z, scale in levels]
    _points, edge_ids, along = profile()
    add_cap(mesh, levels[0][1], 0.0, "body", False)
    for row in range(len(levels) - 1):
        za, _ = levels[row]
        zb, _ = levels[row + 1]
        a, b = rings[row], rings[row + 1]
        for i in range(len(a)):
            j = (i + 1) % len(a)
            edge = edge_ids[i]
            if (
                edge in (3, 4)
                and za >= COUNTER_BASE - 1e-8
                and zb <= TOP_UNDERSIDE + 1e-8
            ):
                u0, u1 = along[i], along[j] if j > i else 1.0
                nlen = math.hypot(a[j][0] - a[i][0], a[j][1] - a[i][1])
                nx, ny = (a[j][1] - a[i][1]) / nlen, -(a[j][0] - a[i][0]) / nlen

                def raised(point, u, z):
                    offset = door_relief(u, z, edge)
                    return point[0] + nx * offset, point[1] + ny * offset, z

                mesh.face(
                    [
                        raised(a[i], u0, za),
                        raised(a[j], u1, za),
                        raised(b[j], u1, zb),
                        raised(b[i], u0, zb),
                    ],
                    "inner",
                )
                continue
            if za >= TOP_UNDERSIDE - 1e-8:
                material = "top"
            else:
                material = "body"
            mesh.face(
                [
                    (a[i][0], a[i][1], za),
                    (a[j][0], a[j][1], za),
                    (b[j][0], b[j][1], zb),
                    (b[i][0], b[i][1], zb),
                ],
                material,
            )
    add_cap(mesh, 1.0, COUNTER_TOP, "top", True)
    return mesh


def orient(mesh, facing):
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}[facing]
    return mesh.transformed(degrees)


def paint_source_projection(mesh, source_art, images):
    for facing in ("S", "N"):
        values, image = source_art[FACING_NAMES[facing]]
        projection(image, values, PREFIX + "source_" + facing, images)
    painted = Mesh()
    for points, material, local_uv in mesh.faces:
        if material == "top":
            painted.face(points, PREFIX + material, local_uv)
            continue
        a, b, c = points[:3]
        normal_x = (b[1]-a[1])*(c[2]-a[2]) - (b[2]-a[2])*(c[1]-a[1])
        normal_y = (b[2]-a[2])*(c[0]-a[0]) - (b[0]-a[0])*(c[2]-a[2])
        if material != "inner" and abs(normal_x) + abs(normal_y) < 1e-9:
            painted.face(points, PREFIX + material, local_uv)
            continue
        # Both inset doors are visible together in the south source. The reverse shows both exterior panels.
        facing = "S" if material == "inner" or normal_x + normal_y >= 0 else "N"
        sign = 1 if facing == "S" else -1
        uv = []
        for x, y, z in points:
            px = 64 + sign * 64 * (x - y)
            py = 224 + sign * 32 * (x + y) - CAMERA_K * z
            uv.append(((px + PAD_X - 0.5) / 255, (py + PAD_Y - 0.5) / 383))
        painted.face(points, PREFIX + "source_" + facing, uv)
    return painted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four original Estate39 counter facings are required")
    for source_name in NAMES:
        source_values, source_image = source_art[source_name]
        digest, expected_values = EXPECTED[source_name]
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(
            source_image.convert("RGBA"), (source_values[4], source_values[5])
        )
        if (
            tuple(source_values) != expected_values
            or hashlib.sha256(canvas.tobytes()).hexdigest() != digest
        ):
            raise ValueError("Approved Estate39 source changed: " + source_name)
    facing = props.get("Facing")
    if facing not in FACING_NAMES or FACING_NAMES[facing] != name:
        raise ValueError("Facing metadata does not match the assigned source sprite")
    if props.get("Surface") != "35" or props.get("GenericCraftingSurface") != "true":
        raise ValueError("Counter crafting-surface metadata changed")
    source_material(
        images, source_art, "body", lambda r, g, b: max(r, g, b) < 70, (31, 31, 31)
    )
    source_material(
        images,
        source_art,
        "top",
        lambda r, g, b: abs(r - g) < 8 and abs(g - b) < 8 and 130 <= r <= 190,
        (160, 160, 160),
    )
    mesh = orient(paint_source_projection(physical_mesh(), source_art, images), facing)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    return (
        mesh,
        "One-cell L-plan counter carcass, notched corner doors on the two inner returns, continuous gray worktop, raised above floor with a tapered toe-kick; source-facing sampled finish",
    )
