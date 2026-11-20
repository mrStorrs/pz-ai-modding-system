"""Source-fitted ceramic toilet with wall plumbing and bowl plants."""

import math

from PIL import Image, ImageFilter

from model_geometry import Mesh


SLUG = "hbt12_"
NAMES = {
    "HavenFall-bathroom-01_12": ("S", 0),
    "HavenFall-bathroom-01_13": ("E", 270),
    "HavenFall-bathroom-01_14": ("W", 90),
    "HavenFall-bathroom-01_15": ("N", 180),
}
PROJECTION_K = 78.383666
SOURCE_CAMERA = (0.6123724357, 0.6123724357, 0.5)
_MATERIAL_KEYS = set()


def _rotate(p, degrees):
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]


def _uv(p, degrees):
    x, y, z = _rotate(p, degrees)
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - PROJECTION_K * z
    return (u - 0.5) / 127.0, (v - 0.5) / 255.0


def _unit(v):
    length = math.sqrt(sum(x * x for x in v))
    if length < 1e-10:
        raise ValueError("degenerate source geometry vector")
    return tuple(x / length for x in v)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _face(mesh, points, material, degrees, expected):
    points = list(points)
    normal = _cross(
        tuple(points[1][i] - points[0][i] for i in range(3)),
        tuple(points[2][i] - points[0][i] for i in range(3)),
    )
    if _dot(normal, expected) < 0:
        points.reverse()
    if _dot(_rotate(expected, degrees), SOURCE_CAMERA) < 0:
        back_key = material + "_back"
        if back_key in _MATERIAL_KEYS:
            material = back_key
    mesh.face(points, material, [_uv(p, degrees) for p in points])


def _finish_images(name, image, values, images):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    keybase = SLUG + name.rsplit("_", 1)[1] + "_"
    materials = {}
    for kind, fallback in (
        ("ceramic", (173, 173, 162)),
        ("plant", (88, 99, 52)),
        ("metal", (139, 145, 147)),
    ):
        key = keybase + kind
        field = Image.new("RGBA", canvas.size, fallback + (255,))
        field.alpha_composite(canvas)
        pixels = field.load()
        for y in range(field.height):
            for x in range(field.width):
                r, g, b, _ = pixels[x, y]
                pixels[x, y] = (
                    min(255, round(r / 0.88)),
                    min(255, round(g / 0.88)),
                    min(255, round(b / 0.88)),
                    255,
                )
        images[key] = field
        materials[kind] = key
        back_key = key + "_back"
        blurred = field.filter(ImageFilter.GaussianBlur(radius=7))
        images[back_key] = Image.blend(field, blurred, 0.65)
        materials[kind + "_back"] = back_key
    _MATERIAL_KEYS.clear()
    _MATERIAL_KEYS.update(materials.values())
    return materials


def _ellipsoid(mesh, x, y, z, rx, ry, rz, material, degrees, sides=12, rings=4):
    rows = [
        [
            (
                x + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                y + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                z + rz * math.sin(phi),
            )
            for i in range(sides)
        ]
        for phi in (-math.pi / 2 + j * math.pi / rings for j in range(1, rings))
    ]
    for i in range(sides):
        j = (i + 1) % sides
        angle = (i + 0.5) * math.tau / sides
        _face(
            mesh,
            ((x, y, z - rz), rows[0][j], rows[0][i]),
            material,
            degrees,
            (math.cos(angle), math.sin(angle), -0.5),
        )
        _face(
            mesh,
            (rows[-1][i], rows[-1][j], (x, y, z + rz)),
            material,
            degrees,
            (math.cos(angle), math.sin(angle), 0.5),
        )
    for row_index, (low, high) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            angle = (i + 0.5) * math.tau / sides
            phi = -math.pi / 2 + (row_index + 1.5) * math.pi / rings
            expected = (
                math.cos(phi) * math.cos(angle) / rx,
                math.cos(phi) * math.sin(angle) / ry,
                math.sin(phi) / rz,
            )
            _face(mesh, (low[i], low[j], high[j], high[i]), material, degrees, expected)


def _box(mesh, bounds, material, degrees):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, normal in (
        ((a, d, c, b), (0, 0, -1)),
        ((e, f, g, h), (0, 0, 1)),
        ((a, b, f, e), (0, -1, 0)),
        ((d, h, g, c), (0, 1, 0)),
        ((a, e, h, d), (-1, 0, 0)),
        ((b, c, g, f), (1, 0, 0)),
    ):
        _face(mesh, points, material, degrees, normal)


def _loft_shell(
    mesh, center, outer_profile, inner_profile, material, degrees, sides=32
):
    """Close an elliptical ceramic shell around a real recessed bowl."""
    cx, cy = center

    def ring(z, rx, ry, shift=0.0):
        return [
            (
                cx + rx * math.cos(i * math.tau / sides),
                cy + shift + ry * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]

    outer = [ring(*row) for row in outer_profile]
    inner = [ring(*row) for row in inner_profile]
    _face(mesh, list(reversed(outer[0])), material, degrees, (0, 0, -1))
    for low, high in zip(outer, outer[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            angle = (i + 0.5) * math.tau / sides
            expected = (math.cos(angle), math.sin(angle), 0)
            _face(mesh, (low[i], low[j], high[j], high[i]), material, degrees, expected)
    top_outer, top_inner = outer[-1], inner[0]
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            (top_outer[i], top_outer[j], top_inner[j], top_inner[i]),
            material,
            degrees,
            (0, 0, 1),
        )
    for upper, lower in zip(inner, inner[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            angle = (i + 0.5) * math.tau / sides
            expected = (-math.cos(angle), -math.sin(angle), 0)
            _face(
                mesh,
                (lower[i], upper[i], upper[j], lower[j]),
                material,
                degrees,
                expected,
            )
    _face(mesh, inner[-1], material, degrees, (0, 0, 1))


def _pedestal(mesh, center, profile, material, degrees, sides=24):
    cx, cy = center
    rings = [
        [
            (
                cx + rx * math.cos(i * math.tau / sides),
                cy + shift + ry * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, rx, ry, shift in profile
    ]
    _face(mesh, list(reversed(rings[0])), material, degrees, (0, 0, -1))
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            angle = (i + 0.5) * math.tau / sides
            _face(
                mesh,
                (lower[i], lower[j], upper[j], upper[i]),
                material,
                degrees,
                (math.cos(angle), math.sin(angle), 0),
            )
    _face(mesh, rings[-1], material, degrees, (0, 0, 1))


def _segment(mesh, a, b, radius, material, degrees, sides=10):
    axis = _unit(tuple(b[i] - a[i] for i in range(3)))
    ref = (0, 0, 1) if abs(axis[2]) < 0.88 else (0, 1, 0)
    u = _unit(_cross(axis, ref))
    v = _unit(_cross(axis, u))
    rings = []
    for point in (a, b):
        rings.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    _face(mesh, list(reversed(rings[0])), material, degrees, tuple(-x for x in axis))
    _face(mesh, rings[1], material, degrees, axis)
    for i in range(sides):
        j = (i + 1) % sides
        angle = (i + 0.5) * math.tau / sides
        expected = tuple(
            math.cos(angle) * u[k] + math.sin(angle) * v[k] for k in range(3)
        )
        _face(
            mesh,
            (rings[0][i], rings[0][j], rings[1][j], rings[1][i]),
            material,
            degrees,
            expected,
        )


def _leaf(mesh, start, direction, length, rise, width, material, degrees, sides=8):
    """Closed tapered blade whose midrib grows from the bowl's supported root."""
    dx, dy = _unit((direction[0], direction[1], 0))[:2]
    lateral = _unit((-dy, dx, 0))
    stations = []
    for t, factor in ((0.0, 0.24), (0.32, 0.78), (0.70, 1.0), (1.0, 0.08)):
        center = (
            start[0] + dx * length * t,
            start[1] + dy * length * t,
            start[2] + rise * (0.45 * t + 0.55 * t * t),
        )
        tangent = _unit((dx * length, dy * length, rise * (0.45 + 1.1 * t)))
        normal = _unit(_cross(tangent, lateral))
        half_width = width * factor
        half_thick = max(0.0018, half_width * 0.10)
        stations.append(
            [
                tuple(
                    center[k]
                    + half_width * math.cos(i * math.tau / sides) * lateral[k]
                    + half_thick * math.sin(i * math.tau / sides) * normal[k]
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    _face(
        mesh,
        list(reversed(stations[0])),
        material,
        degrees,
        tuple(-v for v in _unit((dx * length, dy * length, rise * 0.45))),
    )
    for station in range(len(stations) - 1):
        low, high = stations[station], stations[station + 1]
        t = (station + 0.5) / (len(stations) - 1)
        tangent = _unit((dx * length, dy * length, rise * (0.45 + 1.1 * t)))
        normal = _unit(_cross(tangent, lateral))
        for i in range(sides):
            j = (i + 1) % sides
            angle = (i + 0.5) * math.tau / sides
            expected = tuple(
                math.cos(angle) * lateral[k] + math.sin(angle) * normal[k]
                for k in range(3)
            )
            _face(mesh, (low[i], low[j], high[j], high[i]), material, degrees, expected)
    _face(
        mesh,
        stations[-1],
        material,
        degrees,
        _unit((dx * length, dy * length, rise * 1.55)),
    )


def _plant_cluster(mesh, root, leaves, material, degrees):
    x, y, z, root_rx, root_ry = root
    _ellipsoid(mesh, x, y, z + 0.012, root_rx, root_ry, 0.018, material, degrees, 10, 4)
    _segment(mesh, (x, y, z), (x, y, z + 0.075), 0.006, material, degrees, 8)
    for angle, length, rise, width in leaves:
        radians = math.radians(angle)
        direction = (math.cos(radians), math.sin(radians), 0)
        start = (x, y, z + 0.035)
        _leaf(mesh, start, direction, length, rise, width, material, degrees)


def _author(owner, name, props, values, image, images):
    facing, degrees = NAMES[name]
    mats = _finish_images(name, image, values, images)
    mesh = Mesh()

    # The back of the ceramic body is against the attached wall; the oval
    # footprint and pedestal stay in object space across all four facings.
    cx, cy = -0.0038, -0.0007
    _pedestal(
        mesh,
        (cx, 0.035),
        [
            (0.000, 0.166, 0.205, 0.035),
            (0.025, 0.184, 0.222, 0.035),
            (0.072, 0.178, 0.211, 0.030),
            (0.137, 0.130, 0.163, 0.024),
            (0.205, 0.158, 0.192, 0.012),
            (0.226, 0.169, 0.207, 0.006),
        ],
        mats["ceramic"],
        degrees,
    )
    _loft_shell(
        mesh,
        (cx, 0.0),
        [
            (0.205, 0.158, 0.192, 0.012),
            (0.255, 0.186, 0.232, 0.008),
            (0.320, 0.224, 0.282, 0.004),
            (0.390, 0.254, 0.333, 0.001),
            (0.458, 0.270, 0.366, -0.001),
            (0.493, 0.2772, 0.3826, -0.0007),
            (0.5130, 0.2772, 0.3826, -0.0007),
        ],
        [
            (0.5130, 0.224, 0.314, -0.0007),
            (0.487, 0.222, 0.307, -0.0007),
            (0.448, 0.199, 0.273, 0.0),
            (0.405, 0.164, 0.221, 0.003),
            (0.360, 0.112, 0.150, 0.005),
            (0.328, 0.057, 0.079, 0.006),
        ],
        mats["ceramic"],
        degrees,
    )

    # A slim exposed flush assembly fits the verified tileGeometry envelope and
    # has real brackets into the north wall rather than a floating photo plane.
    _box(mesh, (-0.048, 0.048, -0.3840, -0.3730, 0.525, 0.812), mats["metal"], degrees)
    # The wall plate returns forward behind the bowl so the high pipe is
    # mechanically tied to the ceramic body, not just adjacent to the wall.
    _box(mesh, (-0.038, 0.038, -0.3840, -0.3000, 0.438, 0.525), mats["metal"], degrees)
    for z in (0.548, 0.765, 0.812):
        _box(
            mesh,
            (-0.035, 0.035, -0.3840, -0.330, z - 0.012, z + 0.012),
            mats["metal"],
            degrees,
        )
    _segment(
        mesh,
        (0.0, -0.342, 0.438),
        (0.0, -0.342, 0.823),
        0.019,
        mats["metal"],
        degrees,
        12,
    )
    _segment(
        mesh,
        (-0.145, -0.346, 0.835),
        (0.145, -0.346, 0.835),
        0.012,
        mats["metal"],
        degrees,
        10,
    )
    _segment(
        mesh,
        (0.0, -0.346, 0.823),
        (0.0, -0.346, 0.857),
        0.018,
        mats["metal"],
        degrees,
        10,
    )
    _ellipsoid(
        mesh, 0.0, -0.346, 0.871, 0.031, 0.028, 0.018, mats["metal"], degrees, 12, 4
    )
    _segment(
        mesh,
        (0.105, -0.346, 0.835),
        (0.155, -0.346, 0.853),
        0.009,
        mats["metal"],
        degrees,
        8,
    )
    _segment(
        mesh,
        (-0.105, -0.346, 0.835),
        (-0.150, -0.346, 0.827),
        0.008,
        mats["metal"],
        degrees,
        8,
    )

    # Three supported clumps reproduce the dried olive blooms and green leaves
    # visible inside the open bowl; each blade is a finite closed tapered form.
    _plant_cluster(
        mesh,
        (-0.105, 0.045, 0.332, 0.034, 0.033),
        [
            (0, 0.14, 0.055, 0.032),
            (55, 0.12, 0.030, 0.034),
            (115, 0.15, 0.035, 0.032),
            (175, 0.15, 0.025, 0.038),
            (235, 0.13, 0.040, 0.034),
            (300, 0.14, 0.045, 0.032),
        ],
        mats["plant"],
        degrees,
    )
    _plant_cluster(
        mesh,
        (0.018, -0.070, 0.332, 0.030, 0.033),
        [
            (15, 0.16, 0.125, 0.026),
            (68, 0.14, 0.160, 0.023),
            (130, 0.18, 0.125, 0.030),
            (200, 0.16, 0.095, 0.029),
            (255, 0.14, 0.145, 0.024),
            (315, 0.17, 0.110, 0.028),
        ],
        mats["plant"],
        degrees,
    )
    _plant_cluster(
        mesh,
        (0.112, 0.085, 0.332, 0.030, 0.030),
        [
            (5, 0.15, 0.075, 0.030),
            (65, 0.13, 0.100, 0.030),
            (125, 0.14, 0.075, 0.032),
            (190, 0.13, 0.060, 0.030),
            (260, 0.15, 0.095, 0.026),
            (325, 0.12, 0.075, 0.032),
        ],
        mats["plant"],
        degrees,
    )

    mesh.smooth(mats.values())
    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {triangles}")
    description = (
        f"{facing}-facing grounded ceramic toilet; hollow oval bowl with thick rim, "
        "closed pedestal, wall-bracketed exposed flush pipe/lever, and three supported "
        "interior dried-flower/leaf clusters"
    )
    return mesh, description


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if values[6:] != [128, 256]:
        raise ValueError(f"Unexpected source canvas for {name}: {values}")
    return _author(owner, name, props, values, image, images)
