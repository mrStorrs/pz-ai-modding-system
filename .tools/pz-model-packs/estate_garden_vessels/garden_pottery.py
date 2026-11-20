"""Finite hollow pottery groups and cut-flower vases from Estate 39 source art."""

import hashlib
import math
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh
from .pottery_finish import wrap_vessel

OWNER = "Estate 39"
NAMES = tuple(f"robin_garden01_{i}" for i in (40, 41, 46, 47))
PREFIX = "estate_garden_pottery_"
PAD_X, PAD_Y = 64, 64
PROJECTION_K = 78.383666
EXPECTED = {
    "robin_garden01_40": (
        "bb122751e9c56817ae67156bf96b51169f3ac1c8313eb412f9279b8973a884e1",
        (549, 508, 84, 126, 13, 119, 128, 256),
    ),
    "robin_garden01_41": (
        "83420f2a1b555665962ac98c45c9546cc100c4e5e400c53d70e45c5438ba9cb4",
        (717, 473, 79, 96, 26, 153, 128, 256),
    ),
    "robin_garden01_46": (
        "9fcb70ae23cfb6b11db0a23ad3e94a3f77251c882a0f8200d397a372a15ef465",
        (830, 150, 98, 187, 25, 55, 128, 256),
    ),
    "robin_garden01_47": (
        "5c038c2cc9320c4d1e6fc2bf78ff5bd9922ff5ac09a979a5cb3f1f3c8439d807",
        (0, 415, 96, 171, 27, 64, 128, 256),
    ),
}
EXPECTED_PROPERTIES = {
    "BlocksPlacement": "",
    "CustomName": "Ro-Pottery",
    "IsLow": "",
    "IsMoveAble": "",
    "PickUpWeight": "30",
}


def projected_texture(images, source_art, name):
    key = PREFIX + "source_" + name.rsplit("_", 1)[1]
    if key in images:
        return key
    values, cropped = source_art[name]
    if tuple(values) != EXPECTED[name][1]:
        raise ValueError("Approved Estate39 packing changed: " + name)
    full = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    full.alpha_composite(cropped.convert("RGBA"), (int(values[4]), int(values[5])))
    if hashlib.sha256(full.tobytes()).hexdigest() != EXPECTED[name][0]:
        raise ValueError("Approved Estate39 source changed: " + name)
    pixels = [p[:3] for p in full.getdata() if p[3] >= 200]
    fallback = tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))
    canvas = Image.new("RGBA", (256, 384), fallback + (255,))
    canvas.alpha_composite(full, (PAD_X, PAD_Y))
    canvas.putalpha(255)
    images[key] = ImageEnhance.Brightness(canvas).enhance(1.25)
    return key


def ring(cx, cy, z, radius, sides):
    return [
        (
            cx + radius * math.cos(i * math.tau / sides),
            cy + radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]


def connect(mesh, lower, upper, material):
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def cap_bottom(mesh, points, material):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    z = points[0][2]
    center = (cx, cy, z)
    for i in range(len(points)):
        j = (i + 1) % len(points)
        mesh.face([center, points[j], points[i]], material)


def cap_top(mesh, points, material):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    z = points[0][2]
    center = (cx, cy, z)
    for i in range(len(points)):
        j = (i + 1) % len(points)
        mesh.face([center, points[i], points[j]], material)


def lathe_open(cx, cy, profile, material, sides=10):
    """Revolve an outer-to-rim-to-inner section into one closed vessel shell."""
    mesh = Mesh()
    rows = [ring(cx, cy, z, r, sides) for z, r in profile]
    cap_bottom(mesh, rows[0], material)
    for lower, upper in zip(rows, rows[1:]):
        connect(mesh, lower, upper, material)
    cap_top(mesh, rows[-1], material)
    mesh.smooth([material])
    return wrap_vessel(mesh, cx, cy, projection_uv)


def make_pot(cx, cy, height, max_radius, kind, material):
    if kind == "large_red":
        profile = [
            (0.000, 0.116),
            (0.018, 0.150),
            (0.060, 0.176),
            (0.15, 0.215),
            (0.30, 0.255),
            (0.47, 0.268),
            (0.60, 0.252),
            (0.72, 0.216),
            (0.81, 0.158),
            (0.86, 0.124),
            (0.94, 0.124),
            (0.972, 0.145),
            (0.994, 0.143),
            (0.994, 0.103),
            (0.970, 0.096),
            (0.89, 0.096),
            (0.84, 0.126),
            (0.77, 0.183),
            (0.67, 0.219),
            (0.52, 0.228),
            (0.36, 0.216),
            (0.20, 0.178),
            (0.105, 0.125),
            (0.08, 0.025),
        ]
    elif kind == "cream_band":
        profile = [
            (0.000, 0.075),
            (0.018, 0.111),
            (0.11, 0.151),
            (0.22, 0.174),
            (0.34, 0.177),
            (0.40, 0.169),
            (0.42, 0.183),
            (0.46, 0.183),
            (0.48, 0.166),
            (0.52, 0.139),
            (0.58, 0.092),
            (0.61, 0.082),
            (0.61, 0.061),
            (0.585, 0.055),
            (0.53, 0.071),
            (0.45, 0.119),
            (0.37, 0.135),
            (0.25, 0.131),
            (0.14, 0.108),
            (0.08, 0.070),
        ]
    elif kind == "small_vial":
        profile = [
            (0.000, 0.040),
            (0.02, 0.071),
            (0.10, 0.091),
            (0.17, 0.098),
            (0.25, 0.092),
            (0.30, 0.070),
            (0.33, 0.049),
            (0.375, 0.050),
            (0.392, 0.064),
            (0.392, 0.047),
            (0.375, 0.039),
            (0.32, 0.038),
            (0.28, 0.050),
            (0.22, 0.069),
            (0.14, 0.071),
            (0.09, 0.050),
        ]
    elif kind == "large_ribbed":
        profile = [
            (0.000, 0.118),
            (0.018, 0.161),
            (0.10, 0.204),
            (0.18, 0.226),
            (0.22, 0.238),
            (0.235, 0.251),
            (0.255, 0.239),
            (0.30, 0.249),
            (0.315, 0.262),
            (0.335, 0.250),
            (0.38, 0.258),
            (0.395, 0.270),
            (0.415, 0.257),
            (0.46, 0.251),
            (0.475, 0.264),
            (0.495, 0.251),
            (0.54, 0.224),
            (0.575, 0.183),
            (0.605, 0.127),
            (0.625, 0.115),
            (0.625, 0.168),
            (0.608, 0.150),
            (0.575, 0.143),
            (0.53, 0.183),
            (0.47, 0.213),
            (0.40, 0.218),
            (0.33, 0.211),
            (0.26, 0.195),
            (0.18, 0.170),
            (0.12, 0.123),
            (0.09, 0.025),
        ]
    elif kind == "brown_shoulder":
        profile = [
            (0.000, 0.091),
            (0.018, 0.124),
            (0.105, 0.159),
            (0.20, 0.178),
            (0.295, 0.181),
            (0.36, 0.164),
            (0.425, 0.127),
            (0.475, 0.089),
            (0.50, 0.073),
            (0.535, 0.073),
            (0.552, 0.093),
            (0.552, 0.061),
            (0.53, 0.052),
            (0.48, 0.056),
            (0.43, 0.088),
            (0.37, 0.128),
            (0.30, 0.143),
            (0.21, 0.137),
            (0.13, 0.106),
            (0.08, 0.068),
        ]
    elif kind == "cream_planter":
        profile = [
            (0.000, 0.105),
            (0.018, 0.155),
            (0.085, 0.191),
            (0.18, 0.226),
            (0.31, 0.241),
            (0.44, 0.229),
            (0.54, 0.194),
            (0.61, 0.145),
            (0.645, 0.111),
            (0.663, 0.116),
            (0.675, 0.144),
            (0.675, 0.109),
            (0.65, 0.092),
            (0.61, 0.105),
            (0.54, 0.151),
            (0.45, 0.180),
            (0.34, 0.187),
            (0.23, 0.172),
            (0.14, 0.130),
            (0.095, 0.08),
        ]
    elif kind == "dark_vase":
        profile = [
            (0.000, 0.092),
            (0.018, 0.132),
            (0.085, 0.162),
            (0.18, 0.171),
            (0.29, 0.153),
            (0.37, 0.111),
            (0.42, 0.074),
            (0.47, 0.064),
            (0.495, 0.075),
            (0.505, 0.102),
            (0.522, 0.105),
            (0.532, 0.075),
            (0.51, 0.055),
            (0.47, 0.048),
            (0.42, 0.061),
            (0.36, 0.088),
            (0.28, 0.117),
            (0.19, 0.127),
            (0.12, 0.105),
            (0.075, 0.065),
        ]
    else:
        raise ValueError("Unknown vessel shape: " + kind)
    scale = height / max(z for z, _radius in profile)
    profile = [(z * scale, min(r, max_radius)) for z, r in profile]
    return lathe_open(cx, cy, profile, material, 10)


def tube_between(a, b, radius, material, sides=5):
    mesh = Mesh()
    direction = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in direction))
    axis = tuple(v / length for v in direction)
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ul = math.sqrt(sum(v * v for v in u))
    u = tuple(v / ul for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rows = []
    for point in (a, b):
        rows.append(
            [
                (
                    point[0]
                    + radius
                    * (
                        u[0] * math.cos(i * math.tau / sides)
                        + v[0] * math.sin(i * math.tau / sides)
                    ),
                    point[1]
                    + radius
                    * (
                        u[1] * math.cos(i * math.tau / sides)
                        + v[1] * math.sin(i * math.tau / sides)
                    ),
                    point[2]
                    + radius
                    * (
                        u[2] * math.cos(i * math.tau / sides)
                        + v[2] * math.sin(i * math.tau / sides)
                    ),
                )
                for i in range(sides)
            ]
        )
    cap_bottom(mesh, rows[0], material)
    connect(mesh, rows[0], rows[1], material)
    cap_top(mesh, rows[1], material)
    return mesh


def convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("A flower component needs at least three boundary points")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def petal_components(source, variant):
    alpha = source.getchannel("A")
    pixels = source.load()
    y_limit = 175 if variant == 46 else 165
    remaining = {
        (x, y)
        for y in range(60, y_limit)
        for x in range(source.width)
        if alpha.getpixel((x, y)) >= 128
        and min(pixels[x, y][:3]) >= 160
        and max(pixels[x, y][:3]) - min(pixels[x, y][:3]) < 75
    }
    components = []
    while remaining:
        stack = [remaining.pop()]
        points = list(stack)
        while stack:
            x, y = stack.pop()
            for yy in range(max(60, y - 1), min(y_limit, y + 2)):
                for xx in range(max(0, x - 1), min(source.width, x + 2)):
                    if (xx, yy) in remaining:
                        remaining.remove((xx, yy))
                        stack.append((xx, yy))
                        points.append((xx, yy))
        if len(points) < 20:
            continue
        corners = [
            (x + dx, y + dy)
            for x, y in points
            for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))
        ]
        outline = convex_hull(corners)
        if len(outline) > 8:
            outline = [outline[round(i * (len(outline) - 1) / 7)] for i in range(8)]
        bottom_y = max(y for x, y in points)
        bottom_x = sum(x for x, y in points if y >= bottom_y - 1) / sum(
            y >= bottom_y - 1 for x, y in points
        )
        components.append(
            (
                outline,
                (
                    sum(x + 0.5 for x, y in points) / len(points),
                    sum(y + 0.5 for x, y in points) / len(points),
                ),
                (bottom_x, bottom_y + 0.5),
                len(points),
            )
        )
    return sorted(components, key=lambda row: (row[1][1], row[1][0]))


def map_screen_to_plane(point, depth_sum):
    u, v = point
    difference = (u - 64) / 64
    x = (depth_sum + difference) / 2
    y = (depth_sum - difference) / 2
    z = (224 + 32 * depth_sum - v) / PROJECTION_K
    return (x, y, z)


def extruded_petal(outline, depth_sum, material):
    front = [map_screen_to_plane(p, depth_sum) for p in outline]
    center2 = (
        sum(p[0] for p in outline) / len(outline),
        sum(p[1] for p in outline) / len(outline),
    )
    center = map_screen_to_plane(center2, depth_sum)
    normal = (1 / math.sqrt(2), 1 / math.sqrt(2), 0)
    thickness = 0.012
    front = [tuple(p[i] + normal[i] * thickness / 2 for i in range(3)) for p in front]
    center = tuple(center[i] + normal[i] * thickness / 2 for i in range(3))
    back = [tuple(p[i] - normal[i] * thickness for i in range(3)) for p in front]
    mesh = Mesh()
    camera = (1, 1, PROJECTION_K / 64)
    a = tuple(front[1][i] - front[0][i] for i in range(3))
    b = tuple(front[2][i] - front[0][i] for i in range(3))
    face_normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if sum(face_normal[i] * camera[i] for i in range(3)) < 0:
        front.reverse()
        back.reverse()
    center = map_screen_to_plane(center2, depth_sum)
    center = tuple(center[i] + normal[i] * thickness / 2 for i in range(3))
    back_center = tuple(center[i] - normal[i] * thickness for i in range(3))
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([center, front[i], front[j]], material)
        mesh.face([back_center, back[j], back[i]], material)
        mesh.face([front[j], front[i], back[i], back[j]], material)
    return mesh


def bouquet(mesh, cx, cy, vase_top, variant, material, source):
    center_depth = 0.28
    components = petal_components(source, variant)
    mesh.frustum(cx, cy, 0.115, 0.06, 0.06, 0.07, material, 16)
    for index, (outline, center, bottom, _count) in enumerate(components):
        depth_sum = center_depth + ((index * 7) % 11 - 5) * 0.030
        attachment_screen = (
            bottom[0] * 0.90 + center[0] * 0.10,
            bottom[1] * 0.90 + center[1] * 0.10,
        )
        attachment = map_screen_to_plane(attachment_screen, depth_sum)
        angle = math.tau * index / len(components)
        stem_start = (cx + 0.018 * math.cos(angle), cy + 0.018 * math.sin(angle), 0.15)
        mesh.add(tube_between(stem_start, attachment, 0.004, material, 6))
        mesh.add(extruded_petal(outline, depth_sum, material))
    return components


def projection_uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - PROJECTION_K * z
    return ((px + PAD_X - 0.5) / 255, (py + PAD_Y - 0.5) / 383)


def project_finish(mesh, source_key):
    out = Mesh()
    for i, (points, previous, uv) in enumerate(mesh.faces):
        field = (
            uv
            if previous == "vessel_finish"
            else [projection_uv(point) for point in points]
        )
        out.face(points, source_key, field, mesh.face_normals.get(i))
    return out


def build_40(mesh, material):
    mesh.add(make_pot(0.03, 0.03, 1.28, 0.27, "large_red", material))
    mesh.add(make_pot(-0.35, 0.22, 0.78, 0.18, "cream_band", material))
    mesh.add(make_pot(0.35, 0.10, 0.52, 0.10, "small_vial", material))


def build_41(mesh, material):
    mesh.add(make_pot(0.12, -0.13, 0.80, 0.27, "large_ribbed", material))
    mesh.add(make_pot(-0.32, 0.03, 0.62, 0.14, "cream_band", material))
    mesh.add(make_pot(0.27, 0.30, 0.68, 0.18, "brown_shoulder", material))


def build_46(mesh, material, source):
    cx, cy = 0.10, 0.045
    vase_top = 0.85
    mesh.add(make_pot(cx, cy, vase_top, 0.241, "cream_planter", material))
    bouquet(mesh, cx, cy, vase_top, 46, material, source)


def build_47(mesh, material, source):
    cx, cy = 0.06, 0.028
    vase_top = 0.85
    mesh.add(make_pot(cx, cy, vase_top, 0.19, "dark_vase", material))
    bouquet(mesh, cx, cy, vase_top, 47, material, source)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four approved Estate39 pottery sprites are required")
    if props != EXPECTED_PROPERTIES:
        raise ValueError("Pottery source metadata changed")
    source_key = projected_texture(images, source_art, name)
    mesh = Mesh()
    if name.endswith("_40"):
        build_40(mesh, source_key)
        description = "Three distinctly scaled open pottery vessels: tall two-tone urn, cream/brown banded jar, and small cream vial with tapered clay foot"
    elif name.endswith("_41"):
        build_41(mesh, source_key)
        description = "Three open pottery vessels: broad ribbed cream jar, smaller banded cream pot and brown-shouldered cream bottle with clay bases"
    elif name.endswith("_46"):
        source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        source.alpha_composite(
            source_art[name][1].convert("RGBA"), tuple(source_art[name][0][4:6])
        )
        build_46(mesh, source_key, source)
        description = "Open two-tone cream and terracotta vase supporting fifteen separate golden stems and elongated white calla-like flower heads"
    else:
        source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        source.alpha_composite(
            source_art[name][1].convert("RGBA"), tuple(source_art[name][0][4:6])
        )
        build_47(mesh, source_key, source)
        description = "Open glossy charcoal vase supporting fourteen separate golden stems and elongated white calla-like flower heads"
    final = project_finish(mesh, source_key)
    if final.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name}: {final.triangles()}")
    return final, description
