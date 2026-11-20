"""Volumetric planted wall sink, fitted independently to each source facing."""

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "HavenFall"
NAMES = {
    "HavenFall-bathroom-01_42": ("S", (0.2350, 0.0000), 1.0643, 0.4600, 0.2200),
    "HavenFall-bathroom-01_43": ("E", (0.0000, 0.2350), 1.0643, 0.4600, 0.2200),
    "HavenFall-bathroom-01_46": ("N", (0.0391, 0.2103), 0.8325, 0.4600, 0.2860),
    "HavenFall-bathroom-01_47": ("W", (0.1731, -0.0119), 0.8212, 0.4200, 0.3289),
}
PREFIX = "havenfall_bathroom01_42_"
K = 78.383666
CAMERA = (0.519615, 0.692820, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
CANONICAL_CENTER = (0.2350, 0.0)
CANONICAL_RIM = 1.0643
ROTATION = {"S": 0, "E": -90, "N": 180, "W": 90}
WALL_PLANE = {"S": ("y", -0.5), "E": ("x", -0.5), "N": ("y", 0.5), "W": ("x", 0.5)}
EXPECTED_COMMON = {
    "BlocksPlacement": "",
    "CanScrap": "",
    "CustomName": "Sink",
    "GroupName": "ESHF_flower_hanging2",
    "IsLow": "",
    "IsMoveAble": "",
    "Material": "Plumbing",
    "Material2": "Pipes",
    "Material3": "Sink",
    "MoveType": "WallObject",
    "PickUpTool": "Wrench",
    "PickUpWeight": "20",
    "PlaceTool": "Wrench",
    "ScrapSize": "Small",
    "waterAmount": "20",
    "waterMaxAmount": "20",
    "waterPiped": "",
}


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(v):
    length = math.sqrt(_dot(v, v))
    if length < 1e-10:
        raise ValueError("zero-length direction")
    return tuple(x / length for x in v)


def _normal(points):
    return _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )


def _face(mesh, points, role, outward=None):
    points = list(points)
    if outward is not None and _dot(_normal(points), outward) < 0:
        points.reverse()
    mesh.face(points, role)


def _ring(cx, cy, z, rx, ry, sides=20, angle=0.0):
    return [
        (
            cx + rx * math.cos(angle + i * math.tau / sides),
            cy + ry * math.sin(angle + i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]


def _loft(mesh, lower, upper, role, inward=False):
    n = len(lower)
    for i in range(n):
        j = (i + 1) % n
        if inward:
            _face(mesh, [lower[i], upper[i], upper[j], lower[j]], role)
        else:
            _face(mesh, [lower[i], lower[j], upper[j], upper[i]], role)


def _disk(mesh, ring, center, role, top):
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        _face(
            mesh,
            [center, ring[i], ring[j]] if top else [center, ring[j], ring[i]],
            role,
            (0, 0, 1 if top else -1),
        )


def _basin(mesh, cx, cy, rim, rx, ry):
    sides = 20
    outer = [
        _ring(cx, cy, rim - 0.315, rx * 0.88, ry * 0.85, sides),
        _ring(cx, cy, rim - 0.230, rx * 0.95, ry * 0.93, sides),
        _ring(cx, cy, rim - 0.120, rx * 0.985, ry * 0.975, sides),
        _ring(cx, cy, rim - 0.025, rx * 0.985, ry * 0.975, sides),
        _ring(cx, cy, rim, rx, ry, sides),
    ]
    for lower, upper in zip(outer, outer[1:]):
        _loft(mesh, lower, upper, "ceramic")
    _disk(mesh, outer[0], (cx, cy, rim - 0.315), "ceramic", False)

    inner = [
        _ring(cx, cy, rim, rx * 0.900, ry * 0.885, sides),
        _ring(cx, cy, rim - 0.035, rx * 0.875, ry * 0.860, sides),
        _ring(cx, cy, rim - 0.140, rx * 0.860, ry * 0.840, sides),
        _ring(cx, cy, rim - 0.255, rx * 0.740, ry * 0.720, sides),
    ]
    _loft(mesh, outer[-1], inner[0], "ceramic")
    for upper, lower in zip(inner, inner[1:]):
        _loft(mesh, upper, lower, "ceramic")
    _disk(mesh, inner[-1], (cx, cy, rim - 0.255), "ceramic", True)


def _box(mesh, x0, x1, y0, y1, z0, z1, role):
    temp = Mesh()
    temp.box(x0, x1, y0, y1, z0, z1, role)
    mesh.add(temp)


def _tube(mesh, a, b, radius, role, sides=8):
    axis = _unit(tuple(b[i] - a[i] for i in range(3)))
    reference = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.82 else (0.0, 1.0, 0.0)
    u = _unit(_cross(reference, axis))
    v = _cross(axis, u)
    first, second = [], []
    for i in range(sides):
        angle = i * math.tau / sides
        radial = tuple(
            math.cos(angle) * u[k] + math.sin(angle) * v[k] for k in range(3)
        )
        first.append(tuple(a[k] + radius * radial[k] for k in range(3)))
        second.append(tuple(b[k] + radius * radial[k] for k in range(3)))
    _face(mesh, first[::-1], role, tuple(-q for q in axis))
    _face(mesh, second, role, axis)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [first[i], first[j], second[j], second[i]], role)


def _sweep_tube(mesh, points, radius, role, sides=8):
    tangents = []
    for i, point in enumerate(points):
        if i == 0:
            direction = tuple(points[1][j] - point[j] for j in range(3))
        elif i == len(points) - 1:
            direction = tuple(point[j] - points[i - 1][j] for j in range(3))
        else:
            before = _unit(tuple(point[j] - points[i - 1][j] for j in range(3)))
            after = _unit(tuple(points[i + 1][j] - point[j] for j in range(3)))
            direction = tuple(before[j] + after[j] for j in range(3))
        tangents.append(_unit(direction))
    rings = []
    for point, tangent in zip(points, tangents):
        reference = (1.0, 0.0, 0.0) if abs(tangent[0]) < 0.82 else (0.0, 1.0, 0.0)
        u = _unit(_cross(reference, tangent))
        v = _cross(tangent, u)
        rings.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        math.cos(i * math.tau / sides) * u[k]
                        + math.sin(i * math.tau / sides) * v[k]
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    _face(mesh, rings[0][::-1], role, tuple(-v for v in tangents[0]))
    _face(mesh, rings[-1], role, tangents[-1])
    for row, (lower, upper) in enumerate(zip(rings, rings[1:])):
        center = tuple((points[row][k] + points[row + 1][k]) * 0.5 for k in range(3))
        for i in range(sides):
            j = (i + 1) % sides
            face = [lower[i], lower[j], upper[j], upper[i]]
            outward = tuple(sum(p[k] - center[k] for p in face) / 4 for k in range(3))
            _face(mesh, face, role, outward)


def _leaf(mesh, base, tip, width, thickness, role="foliage"):
    axis = tuple(tip[i] - base[i] for i in range(3))
    horizontal = (axis[0], axis[1], 0.0)
    if math.sqrt(_dot(horizontal, horizontal)) < 1e-6:
        horizontal = (1.0, 0.0, 0.0)
    side = _unit((-horizontal[1], horizontal[0], 0.0))
    middle = tuple(base[i] + axis[i] * 0.53 for i in range(3))
    outline = [
        base,
        tuple(middle[i] + side[i] * width * 0.5 for i in range(3)),
        tip,
        tuple(middle[i] - side[i] * width * 0.5 for i in range(3)),
    ]
    normal = _unit(_cross(axis, side))
    upper = [
        tuple(p[i] + normal[i] * thickness * 0.5 for i in range(3)) for p in outline
    ]
    lower = [
        tuple(p[i] - normal[i] * thickness * 0.5 for i in range(3)) for p in outline
    ]
    center = tuple(sum(p[i] for p in upper + lower) / 8 for i in range(3))
    _face(mesh, upper, role, normal)
    _face(mesh, lower[::-1], role, tuple(-q for q in normal))
    for i in range(4):
        j = (i + 1) % 4
        side_points = [upper[i], upper[j], lower[j], lower[i]]
        outward = tuple(
            sum(p[k] - center[k] for p in side_points) / 4 for k in range(3)
        )
        _face(mesh, side_points, role, outward)


def _cylinder_z(mesh, x, y, z0, z1, r0, r1, role, sides=12):
    lower = _ring(x, y, z0, r0, r0, sides)
    upper = _ring(x, y, z1, r1, r1, sides)
    _disk(mesh, lower, (x, y, z0), role, False)
    _disk(mesh, upper, (x, y, z1), role, True)
    _loft(mesh, lower, upper, role)


def _plants(mesh, cx, cy, rim, rx, ry, tall_succulent=True):
    soil_z = rim - 0.155
    soil_radius = min(rx, ry) * 0.67
    _cylinder_z(
        mesh,
        cx + 0.012,
        cy + 0.012,
        rim - 0.258,
        soil_z,
        soil_radius,
        soil_radius * 0.98,
        "soil",
        20,
    )

    if tall_succulent:
        # The source E facing shows only the lower bowl canopy; the other views
        # expose this compact upright rosette behind the front foliage.
        tall_x, tall_y = cx + 0.045, cy - 0.115
        bulb_z = rim - 0.105
        _cylinder_z(
            mesh,
            tall_x,
            tall_y,
            soil_z - 0.012,
            bulb_z + 0.025,
            0.044,
            0.031,
            "foliage_dark",
            10,
        )
        for i in range(8):
            angle = i * math.tau / 8 + 0.10
            radial = 0.060 + 0.025 * (i % 3)
            rise = 0.13 + 0.065 * ((i * 7) % 5) / 4
            base = (tall_x, tall_y, bulb_z)
            tip = (
                tall_x + math.cos(angle) * radial,
                tall_y + math.sin(angle) * radial,
                bulb_z + rise,
            )
            _leaf(
                mesh,
                base,
                tip,
                0.046 + 0.012 * (i % 3),
                0.012,
                "foliage_light" if i % 4 == 0 else "foliage",
            )

    # Low, broad leaf masses fill the bowl without a flat foliage plate.
    clusters = [(-0.110, -0.015, 6), (0.105, 0.025, 7), (-0.015, 0.115, 6)]
    for cluster_index, (ox, oy, count) in enumerate(clusters):
        bx, by = cx + ox, cy + oy
        root_z = rim - 0.130 - (0.012 if cluster_index == 2 else 0.0)
        _cylinder_z(
            mesh, bx, by, soil_z - 0.01, root_z + 0.018, 0.025, 0.017, "foliage_dark", 8
        )
        for lobe in range(3):
            angle = cluster_index * 0.71 + lobe * math.tau / 3
            mesh.ellipsoid(
                bx + math.cos(angle) * 0.035,
                by + math.sin(angle) * 0.035,
                root_z + 0.038,
                0.047,
                0.042,
                0.032,
                "foliage_light" if lobe == 1 else "foliage",
                sides=8,
                rings=4,
            )
        for i in range(count):
            angle = (i + cluster_index * 0.37) * math.tau / count
            length = 0.070 + 0.048 * ((i * 5 + cluster_index) % 7) / 6
            tip_z = root_z + 0.015 + 0.070 * ((i * 3 + cluster_index) % 5) / 4
            base = (bx, by, root_z)
            tip = (bx + math.cos(angle) * length, by + math.sin(angle) * length, tip_z)
            _leaf(
                mesh,
                base,
                tip,
                0.054 + 0.020 * (i % 3),
                0.014,
                "foliage_light" if (i + cluster_index) % 5 == 0 else "foliage",
            )

    # Four supported runners cross the rim and droop below its outer edge.
    vine_specs = [(cx - 0.10, cy + 0.11, -1, 1), (cx + 0.10, cy + 0.11, 1, 1)]
    for vi, (x, y, sx, sy) in enumerate(vine_specs):
        points = [
            (x, y, rim - 0.13),
            (x + sx * 0.055, y + sy * 0.05, rim - 0.055),
            (x + sx * 0.10, y + sy * 0.09, rim - 0.095),
            (x + sx * 0.13, y + sy * 0.11, rim - 0.15 - 0.012 * (vi % 2)),
        ]
        for p, q in zip(points, points[1:]):
            _tube(mesh, p, q, 0.0055, "foliage_dark", 6)
        for li, point in enumerate(points[1:]):
            stem = _unit(tuple(point[k] - points[li][k] for k in range(3)))
            base = tuple(point[k] - stem[k] * 0.012 for k in range(3))
            tip = (
                point[0] + sx * (0.030 + 0.009 * (li % 2)),
                point[1] + sy * 0.018,
                point[2] - 0.010,
            )
            _leaf(
                mesh,
                base,
                tip,
                0.032 + 0.008 * (li % 2),
                0.008,
                "foliage_light" if li == 1 else "foliage",
            )


def _faucet(mesh, cx, cy, rim, rx, ry):
    # A compact chrome gooseneck and two separate handles rise behind the basin.
    fx = cx + 0.015
    fy = cy - ry * 0.94
    points = [
        (fx, fy, rim - 0.020),
        (fx, fy, rim + 0.055),
        (fx, fy + 0.025, rim + 0.105),
        (fx, fy + 0.085, rim + 0.125),
        (fx, fy + 0.145, rim + 0.115),
        (fx, fy + 0.153, rim + 0.065),
    ]
    _sweep_tube(mesh, points, 0.012, "metal", 8)
    _cylinder_z(mesh, fx, fy, rim - 0.025, rim + 0.020, 0.026, 0.026, "metal", 10)
    for side in (-1, 1):
        hx = cx + side * 0.12
        hy = cy - ry * math.sqrt(max(0.0, 1.0 - (0.12 / rx) ** 2))
        _cylinder_z(mesh, hx, hy, rim - 0.012, rim + 0.037, 0.018, 0.018, "metal", 8)
        _tube(
            mesh,
            (hx - 0.016, hy, rim + 0.040),
            (hx + 0.016, hy, rim + 0.040),
            0.006,
            "metal",
            6,
        )


def _pedestal(mesh, cx, cy, rim, bottom):
    x, y = cx + 0.136, cy
    _cylinder_z(mesh, x, y, bottom, rim - 0.236, 0.067, 0.074, "pipe", 12)
    _cylinder_z(mesh, x, y, rim - 0.250, rim - 0.222, 0.082, 0.076, "pipe", 12)


def _transform(mesh, name, target_center, rim):
    facing = NAMES[name][0]
    angle = math.radians(ROTATION[facing])
    c, s = math.cos(angle), math.sin(angle)
    tx, ty = target_center
    out = Mesh()
    for points, role, uv in mesh.faces:
        mapped = []
        for x, y, z in points:
            dx, dy = x - CANONICAL_CENTER[0], y - CANONICAL_CENTER[1]
            mapped.append(
                (tx + c * dx - s * dy, ty + s * dx + c * dy, z + rim - CANONICAL_RIM)
            )
        out.face(mapped, role)
    return out


def _wall_pad(mesh, name, center, rim, ry):
    facing = NAMES[name][0]
    axis, plane = WALL_PLANE[facing]
    cx, cy = center
    z = rim - 0.085
    inside_plane = plane - math.copysign(0.020, plane)
    if axis == "y":
        rear = cy + (0.89 * ry if plane > 0 else -0.89 * ry)
        depth = inside_plane - rear
        dz = (64.0 / K) * depth
        end = (cx + depth, inside_plane, z + dz)
        _tube(mesh, (cx, rear, z), end, 0.022, "pipe", 8)
        _tube(mesh, end, (end[0], plane, end[2]), 0.030, "pipe", 8)
    else:
        rear = cx + (0.89 * ry if plane > 0 else -0.89 * ry)
        depth = inside_plane - rear
        dz = (64.0 / K) * depth
        end = (inside_plane, cy + depth, z + dz)
        _tube(mesh, (rear, cy, z), end, 0.022, "pipe", 8)
        _tube(mesh, end, (plane, end[1], end[2]), 0.030, "pipe", 8)


def _role_color(source, role):
    pixels = [p[:3] for p in source.getdata() if p[3] >= 180]
    if role == "foliage" or role.startswith("foliage_"):
        selected = [
            p
            for p in pixels
            if p[1] > p[0] * 1.07 and p[1] > p[2] * 1.10 and p[1] < 205
        ]
    elif role == "soil":
        selected = [
            p for p in pixels if p[0] < 125 and p[1] < 145 and p[1] > p[2] * 1.04
        ]
    elif role == "metal":
        selected = [p for p in pixels if min(p) > 95 and max(p) - min(p) < 55]
    elif role in ("pipe", "mount"):
        selected = [
            p
            for p in pixels
            if p[0] > 80
            and p[0] < 180
            and p[1] > 70
            and p[1] < 170
            and p[0] > p[1] * 0.9
        ]
    else:
        selected = [p for p in pixels if min(p) > 155 and max(p) - min(p) < 60]
    if not selected:
        selected = pixels
    return tuple(
        round(sorted(p[i] for p in selected)[len(selected) // 2]) for i in range(3)
    )


def _role_pixel(rgb, alpha, role):
    r, g, b = rgb
    if alpha < 80:
        return False
    if role.startswith("foliage"):
        return g > r * 1.05 and g > b * 1.06 and g < 225
    if role == "soil":
        return r > g * 1.015 and g > b * 1.02 and r < 155
    if role == "ceramic":
        return min(rgb) > 100 and max(rgb) - min(rgb) < 75
    if role == "metal":
        return min(rgb) > 55 and max(rgb) - min(rgb) < 55
    if role == "pipe":
        return r > 65 and r > g * 0.90 and r < 175 and g < 170
    return min(rgb) > 55 and max(rgb) - min(rgb) < 70


def _materials_and_uv(mesh, name, values, source, images):
    ox, oy, width, height = values[4], values[5], values[2], values[3]
    role_fallback = {}
    for role in (
        "ceramic",
        "foliage",
        "foliage_light",
        "foliage_dark",
        "soil",
        "metal",
        "pipe",
        "mount",
    ):
        role_fallback[role] = _role_color(source, role)
    for index, (points, role, _) in enumerate(mesh.faces):
        normal = _normal(points)
        shade_raw = 0.65 + 0.35 * max(0.0, _dot(normal, LIGHT))
        shade = max(0.65, min(1.0, round(shade_raw / 0.10) * 0.10))
        project = _dot(normal, CAMERA) > 0.10
        group = "foliage" if role.startswith("foliage") else "surface"
        key = (
            f"{PREFIX}{name}_{group}_source_{round(shade * 100)}"
            if project
            else f"{PREFIX}{name}_back_{role}"
        )
        if key not in images:
            if project:
                texture = source.copy().convert("RGBA")
                pixels = texture.load()
                fallback = role_fallback["foliage" if group == "foliage" else "ceramic"]
                for y in range(texture.height):
                    for x in range(texture.width):
                        r, g, b, a = pixels[x, y]
                        if a == 0:
                            r, g, b = fallback
                        pixels[x, y] = (
                            min(255, round(r / shade)),
                            min(255, round(g / shade)),
                            min(255, round(b / shade)),
                            255,
                        )
            else:
                texture = Image.new("RGBA", (1, 1), role_fallback[role] + (255,))
            images[key] = texture
        if project:
            uv = []
            for x, y, z in points:
                px = 64 + 64 * (x - y)
                py = 224 + 32 * (x + y) - K * z
                uv.append(
                    (
                        min(1.0, max(0.0, (px - ox) / max(1, width - 1))),
                        min(1.0, max(0.0, (py - oy) / max(1, height - 1))),
                    )
                )
        else:
            uv = [(0.5, 0.5)] * len(points)
        mesh.faces[index] = (points, key, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError(
            "The four-facing sink requires the complete audited source mapping"
        )
    expected_values, source = source_art[name]
    if list(values) != list(expected_values) or image.size != source.size:
        raise ValueError("Source art changed for " + name)
    expected_props = EXPECTED_COMMON | {
        "Facing": NAMES[name][0],
        "attached" + {"S": "N", "E": "W", "N": "S", "W": "E"}[NAMES[name][0]]: "",
    }
    if props != expected_props:
        raise ValueError("Unexpected source properties for " + name)

    facing, center, rim, rx, ry = NAMES[name]
    bottom = (
        rim
        - {
            "S": 0.434,
            "E": 0.539,
            "N": 0.550,
            "W": 0.4619,
        }[facing]
    )
    canonical = Mesh()
    _basin(canonical, *CANONICAL_CENTER, CANONICAL_RIM, rx, ry)
    _pedestal(canonical, *CANONICAL_CENTER, CANONICAL_RIM, bottom + CANONICAL_RIM - rim)
    _faucet(canonical, *CANONICAL_CENTER, CANONICAL_RIM, rx, ry)
    _plants(canonical, *CANONICAL_CENTER, CANONICAL_RIM, rx, ry, facing != "E")
    mesh = _transform(canonical, name, center, rim)
    _wall_pad(mesh, name, center, rim, ry)
    _materials_and_uv(mesh, name, values, source, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "rounded hollow ceramic wall sink, chrome gooseneck/handles, underside pipe, rear wall-contact mounts, planted soil bed, closed multi-cluster foliage and rim runners",
    )
