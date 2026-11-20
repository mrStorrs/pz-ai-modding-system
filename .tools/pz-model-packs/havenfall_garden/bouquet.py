"""Finite source-shaped flower-shop display for HavenFall."""

import math
from statistics import median

from PIL import Image
from model_geometry import Mesh
from match_semantics import art_hash


OWNER = "HavenFall"
PREFIX = "hf_wallvines02_86_"
K = 78.383666
SPRITES = {
    "HavenFall-f_wallvines-02_86": {
        "facing": "S",
        "values": (656, 200, 84, 95, 29, 144, 128, 256),
        "hash": "af5f00c07bdf5bb83b457577cfaabcce4465f25e5087bc85a48eeda083700cd5",
        "plants": (
            ((42, 214), (50, 176), 0.66, 0.095, 0.22, "white", 20),
            ((81, 211), (83, 159), 0.89, 0.105, 0.25, "pink", 14),
            ((102, 212), (99, 187), 0.59, 0.105, 0.30, "shrub", 0),
            ((49, 212), (45, 190), 0.51, 0.082, 0.20, "orange", 10),
            ((70, 226), (70, 196), 0.54, 0.082, 0.30, "pale", 11),
            ((94, 235), (98, 211), 0.48, 0.075, 0.18, "ball", 0),
        ),
    },
    "HavenFall-f_wallvines-02_87": {
        "facing": "E",
        "values": (631, 413, 81, 92, 12, 147, 128, 256),
        "hash": "00f60a7616af4285478b4a4baa4b09a67805582ca01ba07ea7ecb029f2c3b871",
        "plants": (
            ((39, 214), (38, 166), 0.78, 0.095, 0.22, "pink", 12),
            ((31, 219), (31, 191), 0.61, 0.108, 0.31, "shrub", 0),
            ((77, 219), (78, 177), 0.70, 0.095, 0.24, "white", 17),
            ((63, 237), (63, 203), 0.53, 0.085, 0.20, "orange", 9),
            ((77, 223), (78, 196), 0.53, 0.078, 0.30, "pale", 11),
            ((83, 233), (83, 209), 0.47, 0.070, 0.18, "ball", 0),
        ),
    },
}


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _face(mesh, points, material, outward=None, projection=None, vertex_normals=None):
    points = [tuple(p) for p in points]
    if vertex_normals is not None:
        vertex_normals = [tuple(n) for n in vertex_normals]
    normal = _cross(points[0], points[1], points[2])
    if outward is not None and _dot(normal, outward) < 0:
        points.reverse()
        if vertex_normals is not None:
            vertex_normals.reverse()
        normal = tuple(-v for v in normal)
    if projection is None:
        mesh.face(points, material, normals=vertex_normals)
        return
    crop, projection_material = projection
    camera = (0.6123724357, 0.6123724357, 0.5)
    if _dot(normal, camera) > 0.80:
        x0, y0, width, height = crop
        uv = []
        for x, y, z in points:
            u = (64 + 64 * (x - y) - x0 - 0.5) / max(1, width - 1)
            v = (224 + 32 * (x + y) - K * z - y0 - 0.5) / max(1, height - 1)
            uv.append((max(0, min(1, u)), max(0, min(1, v))))
        mesh.face(points, projection_material, uv, vertex_normals)
    else:
        mesh.face(points, material, normals=vertex_normals)


def _screen_point(u, v, z):
    d = (u - 64.0) / 64.0
    s = (v - 224.0 + K * z) / 32.0
    return ((s + d) * 0.5, (s - d) * 0.5, z)


def _solid(images, key, rgb):
    images.setdefault(
        key,
        Image.new(
            "RGBA", (4, 4), tuple(max(0, min(255, int(c))) for c in rgb) + (255,)
        ),
    )
    return key


def _expose(rgb, factor):
    return tuple(max(0, min(255, int(round(channel * factor)))) for channel in rgb)


def _region_color(image, values, box, role, fallback):
    x0, y0 = values[4], values[5]
    crop = image.convert("RGBA")
    xa, ya, xb, yb = (
        int(box[0] - x0),
        int(box[1] - y0),
        int(box[2] - x0),
        int(box[3] - y0),
    )
    pixels = []
    for y in range(max(0, ya), min(crop.height, yb)):
        for x in range(max(0, xa), min(crop.width, xb)):
            r, g, b, a = crop.getpixel((x, y))
            if a < 96:
                continue
            if role == "green" and g > r * 0.88 and g > b * 1.02:
                pixels.append((r, g, b))
            elif role == "pink" and r > g * 1.12 and b > g * 1.04:
                pixels.append((r, g, b))
            elif role == "orange" and r > g * 1.12 and g > b * 1.18:
                pixels.append((r, g, b))
            elif (
                role == "white"
                and min(r, g, b) > 155
                and max(r, g, b) - min(r, g, b) < 105
            ):
                pixels.append((r, g, b))
            elif role == "pot" and r > g * 1.05 and g > b * 1.02 and 45 < r < 230:
                pixels.append((r, g, b))
    if not pixels:
        return fallback
    return tuple(int(median(p[i] for p in pixels)) for i in range(3))


def _materials(name, image, values, images):
    is_s = SPRITES[name]["facing"] == "S"
    xoff, yoff = values[4], values[5]
    regions = {
        "pink": ((65, 145, 103, 180), (21, 145, 52, 178)),
        "white": ((30, 157, 68, 195), (57, 155, 94, 195)),
        "orange": ((31, 180, 62, 210), (48, 184, 78, 220)),
        "pale": ((55, 179, 89, 208), (59, 177, 91, 209)),
        "green": ((75, 171, 112, 207), (12, 171, 51, 210)),
        "ball": ((80, 194, 113, 224), (84, 194, 115, 222)),
        "pot": ((38, 198, 111, 239), (25, 199, 108, 242)),
    }
    bounds = {key: region[0 if is_s else 1] for key, region in regions.items()}
    colors = {
        "pink": _expose(
            _region_color(image, values, bounds["pink"], "pink", (202, 132, 156)), 1.15
        ),
        "white": _expose(
            _region_color(image, values, bounds["white"], "white", (219, 213, 177)),
            1.11,
        ),
        "orange": _expose(
            _region_color(image, values, bounds["orange"], "orange", (225, 148, 63)),
            1.15,
        ),
        "pale": _expose((212, 195, 179), 1.11),
        "green": _expose(
            _region_color(image, values, bounds["green"], "green", (89, 107, 49)), 1.42
        ),
        "ball": _expose(
            _region_color(image, values, bounds["ball"], "green", (143, 155, 70)), 1.10
        ),
        "pot": _expose(
            _region_color(image, values, bounds["pot"], "pot", (177, 147, 106)), 1.08
        ),
    }
    # Use distinct, source-observed container finishes and role-specific plant colors.
    result = {
        role: _solid(images, PREFIX + name[-2:] + "_" + role, color)
        for role, color in colors.items()
    }
    result["leaf_dark"] = _solid(
        images,
        PREFIX + name[-2:] + "_leaf_dark",
        tuple(int(c * 0.76) for c in colors["green"]),
    )
    result["leaf_light"] = _solid(
        images,
        PREFIX + name[-2:] + "_leaf_light",
        tuple(min(255, int(c * 1.12)) for c in colors["green"]),
    )
    result["soil"] = _solid(images, PREFIX + name[-2:] + "_soil", (65, 48, 33))
    result["pink_center"] = _solid(
        images, PREFIX + name[-2:] + "_pink_center", (224, 183, 115)
    )
    result["white_center"] = _solid(
        images, PREFIX + name[-2:] + "_white_center", (211, 169, 91)
    )
    result["orange_center"] = _solid(
        images, PREFIX + name[-2:] + "_orange_center", (239, 183, 66)
    )
    result["stem"] = _solid(
        images,
        PREFIX + name[-2:] + "_stem",
        tuple(int(c * 0.63) for c in colors["green"]),
    )
    result["pot_light"] = _solid(
        images, PREFIX + name[-2:] + "_pot_light", _expose((196, 178, 146), 1.08)
    )
    result["pot_gray"] = _solid(
        images, PREFIX + name[-2:] + "_pot_gray", _expose((150, 143, 128), 1.08)
    )
    result["pot_mid"] = _solid(
        images, PREFIX + name[-2:] + "_pot_mid", _expose((177, 149, 110), 1.08)
    )
    projections = {}
    for style in ("white", "pink", "orange", "pale", "shrub", "ball"):
        projected_key = PREFIX + name[-2:] + "_source_" + style
        fallback = colors[
            "ball" if style == "ball" else ("green" if style == "shrub" else style)
        ]
        projected = image.convert("RGBA").copy()
        pix = projected.load()
        for yy in range(projected.height):
            for xx in range(projected.width):
                r, g, b, a = pix[xx, yy]
                leaf = g > r * 0.88 and g > b * 0.92 and g > 30
                if style in ("shrub", "ball"):
                    keep = leaf or (style == "ball" and g > r * 0.75 and r > b * 1.15)
                elif style == "pink":
                    keep = leaf or (r > g * 1.04 and b > g * 1.0 and r > 70)
                elif style == "orange":
                    keep = leaf or (r > g * 1.05 and g > b * 1.12 and r > 70)
                elif style == "white":
                    keep = leaf or (
                        min(r, g, b) > 135 and max(r, g, b) - min(r, g, b) < 130
                    )
                else:
                    keep = leaf or (
                        min(r, g, b) > 125 and max(r, g, b) - min(r, g, b) < 125
                    )
                pix[xx, yy] = (r, g, b, 255) if a >= 100 and keep else (*fallback, 255)
        images.setdefault(projected_key, projected)
        projections[style] = projected_key
    result["projection"] = projections
    return result


def _pot(mesh, center, height, radius, kind, mats):
    x, y, z0 = center
    n = 8
    # Closed cross-section runs from the underside through the outer wall, rim,
    # cavity and interior floor; the soil disk meets the inside base.
    profile = [
        (radius * 0.69, z0),
        (radius * 0.89, z0 + height * 0.53),
        (radius, z0 + height * 0.91),
        (radius * 1.045, z0 + height * 0.97),
        (radius * 1.045, z0 + height),
        (radius * 0.80, z0 + height),
        (radius * 0.69, z0 + height * 0.56),
        (radius * 0.58, z0 + 0.045),
    ]
    rings = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            midr = (profile[k][0] + profile[k + 1][0]) * 0.5
            midz = (profile[k][1] + profile[k + 1][1]) * 0.5 - z0
            radial = (
                math.cos((i + 0.5) * math.tau / n),
                math.sin((i + 0.5) * math.tau / n),
            )
            if k == 4:
                outward = (0, 0, 1)
            elif k >= 5:
                outward = (-radial[0], -radial[1], 0.35)
            else:
                outward = (radial[0], radial[1], 0.20)
            if k == 4:
                vertex_normals = [(0, 0, 1)] * 4
            else:
                dz = profile[k + 1][1] - profile[k][1]
                slope = (
                    (profile[k + 1][0] - profile[k][0]) / dz if abs(dz) > 1e-9 else 0
                )
                sign = -1 if k >= 5 else 1
                vertex_normals = []
                for idx in (i, j, j, i):
                    angle = idx * math.tau / n
                    normal = (
                        sign * math.cos(angle),
                        sign * math.sin(angle),
                        -sign * slope,
                    )
                    length = math.sqrt(_dot(normal, normal))
                    vertex_normals.append(tuple(value / length for value in normal))
            if k == 4:
                material = mats["pot"]
            elif kind == "ribbed" and k in (1, 2):
                material = mats["pot_alt"] if i % 3 == 0 else mats["pot"]
            elif kind == "terracotta" and k < 3:
                material = mats["terracotta"]
            elif kind == "dark" and k < 3:
                material = mats["darkpot"]
            elif kind == "light" and k < 3:
                material = mats["pot_light"]
            elif kind == "gray" and k < 3:
                material = mats["pot_gray"]
            elif kind == "mid" and k < 3:
                material = mats["pot_mid"]
            else:
                material = mats["pot"]
            _face(
                mesh,
                [a[i], a[j], b[j], b[i]],
                material,
                outward,
                vertex_normals=vertex_normals,
            )
    _face(mesh, list(reversed(rings[0])), mats["pot"], (0, 0, -1))
    _face(mesh, rings[-1], mats["pot"], (0, 0, 1))
    # Soil is inset below the open rim with the stem roots reaching its volume.
    soil_z = z0 + height * 0.80
    soil_r0, soil_r1 = radius * 0.50, radius * 0.77
    soil_bottom = [
        (
            x + soil_r0 * math.cos(i * math.tau / n),
            y + soil_r0 * math.sin(i * math.tau / n),
            z0 + 0.045,
        )
        for i in range(n)
    ]
    soil_top = [
        (
            x + soil_r1 * math.cos(i * math.tau / n),
            y + soil_r1 * math.sin(i * math.tau / n),
            soil_z,
        )
        for i in range(n)
    ]
    for i in range(n):
        j = (i + 1) % n
        _face(
            mesh,
            [soil_bottom[i], soil_bottom[j], soil_top[j], soil_top[i]],
            mats["soil"],
            (math.cos((i + 0.5) * math.tau / n), math.sin((i + 0.5) * math.tau / n), 0),
        )
    _face(mesh, list(reversed(soil_bottom)), mats["soil"], (0, 0, -1))
    _face(mesh, soil_top, mats["soil"], (0, 0, 1))
    return soil_z


def _ellipsoid(mesh, center, axes, radii, material, sides=7, rings=4, projection=None):
    axis = tuple(v / math.sqrt(_dot(axes, axes)) for v in axes)
    reference = (0.0, 0.0, 1.0) if abs(axis[2]) < 0.85 else (1.0, 0.0, 0.0)
    u = (
        axis[1] * reference[2] - axis[2] * reference[1],
        axis[2] * reference[0] - axis[0] * reference[2],
        axis[0] * reference[1] - axis[1] * reference[0],
    )
    ulen = math.sqrt(_dot(u, u))
    u = tuple(t / ulen for t in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )

    def point(phi, theta):
        return tuple(
            center[i]
            + radii[0] * math.cos(phi) * math.cos(theta) * u[i]
            + radii[1] * math.cos(phi) * math.sin(theta) * v[i]
            + radii[2] * math.sin(phi) * axis[i]
            for i in range(3)
        )

    def smooth_normal(p):
        delta = tuple(p[i] - center[i] for i in range(3))
        local = (_dot(delta, u), _dot(delta, v), _dot(delta, axis))
        components = tuple(local[i] / (radii[i] * radii[i]) for i in range(3))
        normal = tuple(
            components[0] * u[i] + components[1] * v[i] + components[2] * axis[i]
            for i in range(3)
        )
        length = math.sqrt(_dot(normal, normal))
        return tuple(value / length for value in normal)

    rows = [
        [
            point(-math.pi / 2 + j * math.pi / rings, i * math.tau / sides)
            for i in range(sides)
        ]
        for j in range(1, rings)
    ]
    bottom, top = (
        tuple(center[i] - axis[i] * radii[2] for i in range(3)),
        tuple(center[i] + axis[i] * radii[2] for i in range(3)),
    )
    for i in range(sides):
        j = (i + 1) % sides
        bottom_face = [bottom, rows[0][j], rows[0][i]]
        top_face = [rows[-1][i], rows[-1][j], top]
        _face(
            mesh,
            bottom_face,
            material,
            tuple(bottom[k] - center[k] for k in range(3)),
            projection,
            [smooth_normal(p) for p in bottom_face],
        )
        _face(
            mesh,
            top_face,
            material,
            tuple(top[k] - center[k] for k in range(3)),
            projection,
            [smooth_normal(p) for p in top_face],
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            c = tuple(
                sum(p[k] for p in (a[i], a[j], b[j], b[i])) / 4 - center[k]
                for k in range(3)
            )
            face_points = [a[i], a[j], b[j], b[i]]
            _face(
                mesh,
                face_points,
                material,
                c,
                projection,
                [smooth_normal(p) for p in face_points],
            )


def _stem(mesh, a, b, mat, radius=0.006):
    mesh.segment(a, b, radius, mat, sides=3)


def _flower(mesh, center, color, center_mat, radius=0.068, petals=3, projection=None):
    cx, cy, cz = center
    sides = 6
    bottom = (cx, cy, cz - radius * 0.30)
    top = (cx, cy, cz + radius * 0.38)
    lower = [
        (
            cx + radius * 0.58 * math.cos(i * math.tau / sides),
            cy + radius * 0.58 * math.sin(i * math.tau / sides),
            cz - radius * 0.14,
        )
        for i in range(sides)
    ]
    upper = [
        (
            cx
            + radius
            * (0.92 + 0.08 * math.cos(petals * i * math.tau / sides))
            * math.cos(i * math.tau / sides),
            cy
            + radius
            * (0.92 + 0.08 * math.cos(petals * i * math.tau / sides))
            * math.sin(i * math.tau / sides),
            cz + radius * 0.12,
        )
        for i in range(sides)
    ]

    def petal_normal(point, vertical):
        radial = (point[0] - cx, point[1] - cy)
        length = math.hypot(*radial)
        normal = (radial[0] / length, radial[1] / length, vertical)
        magnitude = math.sqrt(_dot(normal, normal))
        return tuple(value / magnitude for value in normal)

    for i in range(sides):
        j = (i + 1) % sides
        angle = (i + 0.5) * math.tau / sides
        radial = (math.cos(angle), math.sin(angle), -0.15)
        lower_face = [bottom, lower[j], lower[i]]
        side_face = [lower[i], lower[j], upper[j], upper[i]]
        upper_face = [upper[i], upper[j], top]
        lower_normals = [(0, 0, -1)] + [petal_normal(p, -0.42) for p in lower_face[1:]]
        side_normals = [petal_normal(p, -0.2) for p in side_face]
        upper_normals = [petal_normal(p, 0.42) for p in upper_face[:2]] + [(0, 0, 1)]
        _face(mesh, lower_face, color, radial, projection, lower_normals)
        _face(
            mesh,
            side_face,
            color,
            (math.cos(angle), math.sin(angle), 0),
            projection,
            side_normals,
        )
        _face(
            mesh,
            upper_face,
            color,
            (math.cos(angle), math.sin(angle), 0.2),
            projection,
            upper_normals,
        )


def _plant(mesh, base, crown, style, count, mats, seed, projection):
    bx, by, soil_z = base
    cx, cy, cz = crown
    # Every crown is rooted to its own pot soil; stems and branches connect each
    # independently closed leaf or flower volume back to that root.
    top_root = (bx, by, soil_z - 0.018)
    crown_root = (cx, cy, cz + 0.04)
    rng = seed * 1.61803398875
    if style in ("shrub", "ball"):
        rx, ry, rz = (0.19, 0.15, 0.20) if style == "shrub" else (0.125, 0.12, 0.14)
        crown_root = (cx, cy, cz + rz * 0.9)
        _stem(mesh, top_root, crown_root, mats["stem"], 0.009)
        _ellipsoid(
            mesh,
            (cx, cy, cz),
            (0, 0, 1),
            (rx * 0.76, ry * 0.78, rz * 0.72),
            mats["leaf_dark"],
            8,
            4,
            projection,
        )
        golden = math.pi * (3 - math.sqrt(5))
        for i in range(22):
            zdir = 1 - 2 * (i + 0.5) / 22
            radial = math.sqrt(max(0, 1 - zdir * zdir))
            angle = i * golden + rng
            point = (
                cx + rx * radial * math.cos(angle) * 0.86,
                cy + ry * radial * math.sin(angle) * 0.86,
                cz + rz * zdir * 0.86,
            )
            axis = (radial * math.cos(angle), radial * math.sin(angle), zdir * 0.7)
            _ellipsoid(
                mesh,
                point,
                axis,
                (0.070, 0.040, 0.035),
                mats["ball"]
                if style == "ball"
                else mats["leaf_light" if i % 4 == 0 else "green"],
                4,
                2,
                projection,
            )
            leaf_root = tuple(
                (cx, cy, cz)[j] + (point[j] - (cx, cy, cz)[j]) * 0.42 for j in range(3)
            )
            _stem(mesh, leaf_root, point, mats["stem"], 0.006)
        return
    _stem(mesh, top_root, crown_root, mats["stem"], 0.009)
    # Airy multi-stem flower sprays, with source-specific flower colors and height.
    colors = {
        "white": (mats["white"], mats["white_center"]),
        "pink": (mats["pink"], mats["pink_center"]),
        "orange": (mats["orange"], mats["orange_center"]),
        "pale": (mats["pale"], mats["white_center"]),
    }
    petal, center = colors[style]
    body_center = (cx, cy, cz - 0.15)
    body_r = (
        ((0.245, 0.195, 0.18) if style == "white" else (0.205, 0.17, 0.17))
        if style in ("white", "pink")
        else (0.17, 0.14, 0.12)
    )
    _ellipsoid(
        mesh, body_center, (0, 0, 1), body_r, mats["leaf_dark"], 8, 3, projection
    )
    # Layer rooted leaf volumes around the crown so blooms sit in a leafy mass.
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(20):
        zd = 1 - 2 * (i + 0.5) / 20
        radial = math.sqrt(max(0, 1 - zd * zd))
        angle = i * golden + rng
        leaf_center = (
            cx + body_r[0] * radial * math.cos(angle) * 0.92,
            cy + body_r[1] * radial * math.sin(angle) * 0.92,
            body_center[2] + body_r[2] * zd * 0.92,
        )
        axis = (radial * math.cos(angle), radial * math.sin(angle), zd * 0.48)
        _ellipsoid(
            mesh,
            leaf_center,
            axis,
            (0.065, 0.033, 0.027),
            mats["leaf_light" if i % 4 == 0 else "green"],
            4,
            2,
            projection,
        )
        leaf_root = tuple(
            body_center[j] + (leaf_center[j] - body_center[j]) * 0.42 for j in range(3)
        )
        _stem(mesh, leaf_root, leaf_center, mats["stem"], 0.006)
    for i in range(count):
        angle = i * 2.399963229728653 + rng
        ring = 0.09 + 0.045 * (i % 3)
        h = cz - 0.015 + 0.040 * math.sin(i * 1.73 + rng)
        flower_center = (cx + math.cos(angle) * ring, cy + math.sin(angle) * ring, h)
        branch = tuple(
            body_center[axis] + (flower_center[axis] - body_center[axis]) * 0.18
            for axis in range(3)
        )
        _stem(mesh, branch, flower_center, mats["stem"], 0.0035)
        flower_radius = 0.050 if style == "orange" else 0.055
        _flower(mesh, flower_center, petal, center, flower_radius, 3, projection)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    spec = SPRITES[name]
    if tuple(values) != spec["values"] or props.get("Facing") != spec["facing"]:
        raise ValueError(f"Unexpected source metadata for {name}: {values}, {props}")
    if (
        props.get("GroupName") != "ESHF_flowershop01"
        or props.get("CustomName") != "flowers"
    ):
        raise ValueError(f"Unexpected family for {name}: {props}")
    if source_art is None or name not in source_art:
        raise ValueError("Both original facing images are required for export QA")
    src_values, src_image = source_art[name]
    if (
        list(src_values) != list(values)
        or art_hash(src_values, src_image) != spec["hash"]
        or src_image.tobytes() != image.tobytes()
    ):
        raise ValueError(f"Approved source hash/crop mismatch for {name}")
    mats = _materials(name, image, values, images)
    mats["pot_alt"] = _solid(
        images, PREFIX + name[-2:] + "_pot_alt", _expose((198, 176, 143), 1.08)
    )
    mats["terracotta"] = _solid(
        images, PREFIX + name[-2:] + "_terracotta", _expose((148, 77, 43), 1.08)
    )
    mats["darkpot"] = _solid(
        images, PREFIX + name[-2:] + "_darkpot", _expose((90, 55, 32), 1.03)
    )
    mesh = Mesh()
    for index, (base_uv, crown_uv, crown_z, radius, height, style, count) in enumerate(
        spec["plants"]
    ):
        facing_shift = -6 if spec["facing"] == "E" else 0
        base_x, base_y, z0 = _screen_point(base_uv[0] + facing_shift, base_uv[1] - 2, 0)
        pot_height = height
        pot_kind = ("light", "terracotta", "ribbed", "mid", "gray", "dark")[index]
        soil_z = _pot(mesh, (base_x, base_y, 0), pot_height, radius, pot_kind, mats)
        crown_v_shift = -8 if spec["facing"] == "E" else -7
        crown_z_shift = 0.10 if spec["facing"] == "E" else 0.09
        crown = _screen_point(
            crown_uv[0] + facing_shift,
            crown_uv[1] + crown_v_shift,
            crown_z + crown_z_shift,
        )
        projection = None
        _plant(
            mesh,
            (base_x, base_y, soil_z),
            crown,
            style,
            count,
            mats,
            index + (0 if spec["facing"] == "S" else 7),
            projection,
        )
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return (
        mesh,
        f"Six individual floor pots with open soil cavities and rooted {spec['facing']}-facing flower-shop plants, including white/pink/orange flower sprays, a ribbed shrub pot and a rounded foliage specimen",
    )
