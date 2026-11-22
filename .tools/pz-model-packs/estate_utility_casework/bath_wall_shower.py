"""Finite wall-mounted shower, plumbing, and tiled shower pan."""

import hashlib
import math

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_furniture02_12": "E", "robin_furniture02_13": "S"}
VALUES = {
    "robin_furniture02_12": (885, 508, 75, 198, 10, 37, 128, 256),
    "robin_furniture02_13": (706, 688, 75, 198, 41, 37, 128, 256),
}
HASHES = {
    "robin_furniture02_12": "be7753e5b53f65e87419b0248714d35d0bb7dd6b41b634664d844e49de2cbb81",
    "robin_furniture02_13": "80ea29003ed0c3ec439d519448bd75da035ae415fa193d425f3c2c99e6385fe7",
}
PREFIX = "estate_bath_wall_shower_"
K = 78.383666


def _canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _median(source, box, predicate, fallback):
    x0, y0, x1, y1 = box
    pixels = [
        source.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if source.getpixel((x, y))[3] >= 160 and predicate(*source.getpixel((x, y))[:3])
    ]
    if not pixels:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))


def _shade(rgb, delta):
    return tuple(max(0, min(255, value + delta)) for value in rgb)


def _materials(source, name, images):
    metal_box = (18, 38, 68, 178)
    tray_box = (10, 192, 88, 238)
    neutral = lambda r, g, b: max(r, g, b) - min(r, g, b) < 38
    metal = _median(
        source,
        metal_box,
        lambda r, g, b: neutral(r, g, b) and min(r, g, b) > 90,
        (145, 151, 157),
    )
    metal_hi = _median(
        source,
        metal_box,
        lambda r, g, b: neutral(r, g, b) and min(r, g, b) > 175,
        (201, 207, 210),
    )
    metal_lo = _median(
        source,
        metal_box,
        lambda r, g, b: neutral(r, g, b) and max(r, g, b) < 145,
        (78, 87, 94),
    )
    pan = _median(
        source,
        tray_box,
        lambda r, g, b: neutral(r, g, b) and 25 < r < 130,
        (68, 76, 82),
    )
    pan_hi = _median(
        source,
        tray_box,
        lambda r, g, b: neutral(r, g, b) and 75 < r < 180,
        _shade(pan, 18),
    )
    pan_dark = _median(
        source,
        tray_box,
        lambda r, g, b: neutral(r, g, b) and max(r, g, b) < 70,
        _shade(pan, -24),
    )
    drain_dark = _median(
        source, tray_box, lambda r, g, b: max(r, g, b) < 50, (35, 40, 44)
    )
    colors = {
        "chrome": _shade(metal, 23),
        "chrome_high": _shade(metal_hi, 18),
        "chrome_dark": metal_lo,
        "pan": pan,
        "pan_high": pan_hi,
        "pan_dark": pan_dark,
        "drain_dark": drain_dark,
    }
    keys = {}
    for label, color in colors.items():
        key = PREFIX + name + "_" + label
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
        keys[label] = key
    cx, cy, half = -0.22, 0.035, 0.28
    stripe_h = half * 2 / 5
    for index in range(5):
        y = cy - half + (index + 0.5) * stripe_h
        if name.endswith("_13"):
            x_s, y_s = y - 2 / 64, cx
        else:
            x_s, y_s = cx, y
        u = round(64 + 64 * (x_s - y_s))
        v = round(224 + 32 * (x_s + y_s))
        samples = [
            source.getpixel((x, y))[:3]
            for y in range(max(0, v - 1), min(256, v + 2))
            for x in range(max(0, u - 1), min(128, u + 2))
            if source.getpixel((x, y))[3] >= 160
        ]
        if samples:
            color = tuple(
                sorted(channel)[len(channel) // 2] for channel in zip(*samples)
            )
        else:
            color = pan
        key = PREFIX + name + f"_pan_strip_{index}"
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
        keys[f"pan_strip_{index}"] = key
    return keys


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    mag = math.sqrt(sum(value * value for value in n))
    if mag < 1e-12:
        raise ValueError("Degenerate shower face")
    return tuple(value / mag for value in n)


def _face(mesh, points, material, outward=None):
    points = list(points)
    if outward is not None and sum(a * b for a, b in zip(_normal(points), outward)) < 0:
        points.reverse()
    mesh.face(points, material)


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    _face(mesh, [a, d, c, b], material, (0, 0, -1))
    _face(mesh, [e, f, g, h], material, (0, 0, 1))
    _face(mesh, [a, b, f, e], material, (0, -1, 0))
    _face(mesh, [d, h, g, c], material, (0, 1, 0))
    _face(mesh, [a, e, h, d], material, (-1, 0, 0))
    _face(mesh, [b, c, g, f], material, (1, 0, 0))


def _basis(axis):
    m = math.sqrt(sum(v * v for v in axis))
    w = tuple(v / m for v in axis)
    ref = (0, 0, 1) if abs(w[2]) < 0.92 else (0, 1, 0)
    u = (
        w[1] * ref[2] - w[2] * ref[1],
        w[2] * ref[0] - w[0] * ref[2],
        w[0] * ref[1] - w[1] * ref[0],
    )
    m = math.sqrt(sum(v * v for v in u))
    u = tuple(v / m for v in u)
    v = (
        w[1] * u[2] - w[2] * u[1],
        w[2] * u[0] - w[0] * u[2],
        w[0] * u[1] - w[1] * u[0],
    )
    return w, u, v


def _cylinder(
    mesh, start, end, radius, material, sides=10, radius_end=None, cap0=True, cap1=True
):
    radius_end = radius if radius_end is None else radius_end
    axis = tuple(end[i] - start[i] for i in range(3))
    w, u, v = _basis(axis)
    rings = []
    for point, rad in ((start, radius), (end, radius_end)):
        rings.append(
            [
                tuple(
                    point[k]
                    + rad
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    for i in range(sides):
        j = (i + 1) % sides
        a = (i + 0.5) * math.tau / sides
        normal = tuple(u[k] * math.cos(a) + v[k] * math.sin(a) for k in range(3))
        _face(
            mesh, [rings[0][i], rings[0][j], rings[1][j], rings[1][i]], material, normal
        )
    if cap0:
        _face(mesh, list(reversed(rings[0])), material, tuple(-q for q in w))
    if cap1:
        _face(mesh, rings[1], material, w)
    return w, u, v


def _tube(mesh, points, radius, material, sides=8):
    rings = []
    tangents = []
    for i, point in enumerate(points):
        before, after = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        axis = tuple(after[k] - before[k] for k in range(3))
        w, u, v = _basis(axis)
        tangents.append(w)
        rings.append(
            [
                tuple(
                    point[k]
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
    _face(mesh, list(reversed(rings[0])), material, tuple(-q for q in tangents[0]))
    _face(mesh, rings[-1], material, tangents[-1])
    for idx, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(sides):
            k = (j + 1) % sides
            mid = tuple(
                (a[j][q] + a[k][q] + b[j][q] + b[k][q]) * 0.25 for q in range(3)
            )
            center = tuple(
                (points[idx][q] + points[idx + 1][q]) * 0.5 for q in range(3)
            )
            normal = tuple(mid[q] - center[q] for q in range(3))
            _face(mesh, [a[j], a[k], b[k]], material, normal)
            _face(mesh, [a[j], b[k], b[j]], material, normal)


def _torus(mesh, center, major, minor, material, axis=(0, 0, 1), sides=12, rings=6):
    w, u, v = _basis(axis)
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        radial = tuple(
            u[k] * math.cos(theta) + v[k] * math.sin(theta) for k in range(3)
        )
        rows.append(
            [
                tuple(
                    center[k]
                    + (major + minor * math.cos(phi)) * radial[k]
                    + minor * math.sin(phi) * w[k]
                    for k in range(3)
                )
                for phi in (j * math.tau / rings for j in range(rings))
            ]
        )
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(rings):
            nj = (j + 1) % rings
            p = [rows[i][j], rows[ni][j], rows[ni][nj], rows[i][nj]]
            mid = tuple(sum(q[k] for q in p) / 4 for k in range(3))
            theta = (i + 0.5) * math.tau / sides
            radial = tuple(
                u[k] * math.cos(theta) + v[k] * math.sin(theta) for k in range(3)
            )
            tube_center = tuple(center[k] + major * radial[k] for k in range(3))
            outward = tuple(mid[k] - tube_center[k] for k in range(3))
            _face(mesh, p, material, outward)


def _pan(mesh, mat):
    cx, cy = -0.297, -0.016
    x0, x1 = cx - 0.125, cx + 0.125
    y0, y1 = cy - 0.443, cy + 0.443
    # Thin closed floor tray, with source-matched divided tile cap pieces.
    _box(mesh, x0, x1, y0, y1, 0, 0.025, mat["pan_dark"])
    ny = 5
    gap = 0.008
    z0 = 0.021
    z1 = 0.043
    dy = (y1 - y0) / ny
    drains = ((cx, y1 - 0.091), (cx, y0 + 0.106))
    dr = 0.047
    for iy in range(ny):
        ay0 = y0 + iy * dy + gap / 2
        ay1 = y0 + (iy + 1) * dy - gap / 2
        intervals = [(x0 + gap / 2, x1 - gap / 2)]
        for px, py in drains:
            if ay0 - dr <= py <= ay1 + dr:
                cut = dr + 0.010
                updated = []
                for left, right in intervals:
                    if left < px - cut:
                        updated.append((left, px - cut))
                    if px + cut < right:
                        updated.append((px + cut, right))
                intervals = updated
        tile = mat[f"pan_strip_{iy}"]
        for left, right in intervals:
            _box(mesh, left, right, ay0, ay1, z0, z1, tile)
    for x, y in drains:
        _cylinder(
            mesh,
            (x, y, 0.008),
            (x, y, 0.041),
            dr * 0.81,
            mat["drain_dark"],
            sides=10,
            cap0=True,
            cap1=True,
        )
        _torus(mesh, (x, y, 0.039), dr * 0.86, 0.009, mat["chrome"], sides=10, rings=4)
        _torus(
            mesh, (x, y, 0.043), dr * 0.48, 0.004, mat["chrome_dark"], sides=8, rings=3
        )


def _wall_disc(mesh, y, z, radius, thickness, mat):
    _cylinder(
        mesh, (-0.5, y, z), (-0.5 + thickness, y, z), radius, mat["chrome"], sides=12
    )
    _cylinder(
        mesh,
        (-0.501 + thickness, y, z),
        (-0.5 + thickness + 0.012, y, z),
        radius * 0.72,
        mat["chrome_high"],
        sides=12,
    )


def _build_e(mesh, mat):
    _pan(mesh, mat)
    rail_y = -0.061
    # Wall-backed riser and three substantial wall anchors.
    _wall_disc(mesh, rail_y, 2.098, 0.089, 0.029, mat)
    _wall_disc(mesh, rail_y, 1.55, 0.058, 0.025, mat)
    _wall_disc(mesh, rail_y, 0.79, 0.058, 0.024, mat)
    _tube(
        mesh,
        [(-0.478, rail_y, 0.78), (-0.478, rail_y, 1.38), (-0.478, rail_y, 1.92)],
        0.014,
        mat["chrome"],
        sides=10,
    )
    _cylinder(
        mesh,
        (-0.478, rail_y, 0.80),
        (-0.466, rail_y, 0.80),
        0.027,
        mat["chrome_high"],
        sides=10,
    )
    # Angled gooseneck ends in a real round, perforated shower head.
    _tube(
        mesh,
        [
            (-0.478, rail_y, 1.91),
            (-0.454, rail_y, 2.01),
            (-0.387, rail_y + 0.018, 2.122),
            (-0.314, -0.011, 2.082),
        ],
        0.014,
        mat["chrome"],
        sides=8,
    )
    normal = (0.72, 0.48, -0.50)
    head_center = (-0.298, -0.006, 2.071)
    axis = tuple(normal[k] * 0.035 for k in range(3))
    front = tuple(head_center[k] + axis[k] * 0.5 for k in range(3))
    back = tuple(head_center[k] - axis[k] * 0.5 for k in range(3))
    _, u, v = _cylinder(mesh, back, front, 0.078, mat["chrome"], sides=14)
    _cylinder(
        mesh,
        tuple(front[k] - normal[k] * 0.002 for k in range(3)),
        tuple(front[k] + normal[k] * 0.006 for k in range(3)),
        0.072,
        mat["chrome_high"],
        sides=14,
    )
    _torus(
        mesh,
        tuple(front[k] + normal[k] * 0.005 for k in range(3)),
        0.065,
        0.005,
        mat["chrome_dark"],
        axis=normal,
        sides=10,
        rings=4,
    )
    for row in range(-2, 3):
        for col in range(-2, 3):
            if row * row + col * col > 5:
                continue
            du, dv = col * 0.019, row * 0.019
            center = tuple(
                front[k] + u[k] * du + v[k] * dv + normal[k] * 0.004 for k in range(3)
            )
            _cylinder(
                mesh,
                center,
                tuple(center[k] + normal[k] * 0.003 for k in range(3)),
                0.0055,
                mat["drain_dark"],
                sides=4,
            )
    # Valve handle at the middle escutcheon.
    _cylinder(
        mesh,
        (-0.476, rail_y, 1.55),
        (-0.425, rail_y, 1.55),
        0.017,
        mat["chrome_high"],
        sides=10,
    )
    _cylinder(
        mesh,
        (-0.426, rail_y - 0.045, 1.55),
        (-0.426, rail_y + 0.045, 1.55),
        0.009,
        mat["chrome"],
        sides=8,
    )
    # Low cross pipe and two wall plates, joined into the riser and pan area.
    y0, y1 = -0.298, 0.128
    for y in (y0, y1):
        _wall_disc(mesh, y, 0.70, 0.066, 0.024, mat)
        _cylinder(
            mesh,
            (-0.470, y, 0.70),
            (-0.405, y, 0.70),
            0.028,
            mat["chrome_high"],
            sides=10,
        )
        _torus(
            mesh,
            (-0.418, y, 0.70),
            0.028,
            0.005,
            mat["chrome_dark"],
            axis=(1, 0, 0),
            sides=10,
            rings=4,
        )
    _tube(
        mesh,
        [(-0.478, y0, 0.70), (-0.462, rail_y, 0.72), (-0.478, y1, 0.70)],
        0.016,
        mat["chrome"],
        sides=8,
    )
    _cylinder(
        mesh,
        (-0.459, rail_y, 0.72),
        (-0.415, rail_y, 0.72),
        0.032,
        mat["chrome_high"],
        sides=10,
    )
    _cylinder(
        mesh,
        (-0.415, rail_y - 0.04, 0.72),
        (-0.415, rail_y + 0.04, 0.72),
        0.011,
        mat["chrome"],
        sides=8,
    )


def _mirror_s(mesh):
    out = Mesh()
    for points, material, uv in mesh.faces:
        transformed = [(point[1] - 2 / 64, point[0], point[2]) for point in points]
        transformed.reverse()
        out.face(transformed, material, list(reversed(uv)))
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        tuple(values) != VALUES[name]
        or props.get("CustomName") != "Shower"
        or props.get("Facing") != NAMES[name]
        or props.get("GroupName") != "Ro-Miku MB-SS"
    ):
        raise ValueError(f"Unexpected source metadata for {name}")
    source = _canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Source art hash changed for {name}")
    mat = _materials(source, name, images)
    mesh = Mesh()
    _build_e(mesh, mat)
    if name == "robin_furniture02_13":
        mesh = _mirror_s(mesh)
    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"Shower exceeds triangle budget: {name} {triangles}")
    return (
        mesh,
        "Wall-mounted chrome shower rail and head with supported controls over a tiled floor pan",
    )
