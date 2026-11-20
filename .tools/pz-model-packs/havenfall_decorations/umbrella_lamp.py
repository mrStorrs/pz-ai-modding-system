"""Finite umbrella reflector and tripod for HavenFall photography equipment."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "hf_photo_equipment83_"
NAMES = ("HavenFall-decorate-01_83", "HavenFall-decorate-01_84")
CAMERA = (0.6123724357, 0.6123724357, 0.5)
NORMAL = CAMERA
RIGHT = (0.7071067812, -0.7071067812, 0.0)
UP = (-0.3535533906, -0.3535533906, 0.8660254038)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _scale(a, value):
    return tuple(x * value for x in a)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _normalize(a):
    length = math.sqrt(_dot(a, a))
    return tuple(x / length for x in a)


def _project(point):
    x, y, z = point
    return (
        max(0.0, min(1.0, (64 + 64 * (x - y)) / 128)),
        max(0.0, min(1.0, (224 + 32 * (x + y) - 78.383666 * z) / 256)),
    )


def _face(mesh, points, outward, material, projected=None):
    points = list(points)
    actual = _cross(
        tuple(points[1][i] - points[0][i] for i in range(3)),
        tuple(points[2][i] - points[0][i] for i in range(3)),
    )
    if _dot(actual, outward) < 0:
        points.reverse()
        actual = _scale(actual, -1)
    key = projected if projected and _dot(actual, CAMERA) > 1e-8 else material
    uv = (
        [_project(point) for point in points]
        if key == projected and projected
        else None
    )
    mesh.face(points, key, uv)


def _material(images, name, palette):
    key = PREFIX + name
    if key in images:
        return key
    images[key] = Image.new("RGBA", (4, 4), tuple(palette) + (255,))
    return key


def _projection(images, name, values, image, role):
    key = PREFIX + name + "_" + role + "_projection"
    if key not in images:
        canvas = Image.new("RGBA", (128, 256), (24, 25, 27, 255))
        source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        source.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
        base = {
            "panel": (34, 35, 37),
            "black": (31, 32, 34),
            "silver": (112, 116, 119),
            "screen": (158, 202, 222),
        }[role]
        source_pixels = source.load()
        canvas_pixels = canvas.load()
        for y in range(256):
            for x in range(128):
                r, g, b, a = source_pixels[x, y]
                if a == 0:
                    continue
                bright = max(r, g, b)
                neutral = max(r, g, b) - min(r, g, b) <= 26
                if role == "panel":
                    selected = 30 <= y <= 111 and not (37 <= x <= 82 and 77 <= y <= 122)
                elif role == "black":
                    selected = (
                        77 <= y <= 255 and 28 <= x <= 100 and neutral and bright <= 112
                    )
                elif role == "silver":
                    selected = (
                        ((30 <= y <= 122) or (116 <= y <= 251))
                        and neutral
                        and 82 <= bright <= 235
                    )
                else:
                    selected = (
                        93 <= y <= 113
                        and 39 <= x <= 68
                        and bright >= 108
                        and b >= r + 8
                    )
                if selected:
                    canvas_pixels[x, y] = (r, g, b, 255)
        images[key] = canvas
    return key


def _axis_point(center, u, v, n, x, y, z):
    return tuple(center[i] + u[i] * x + v[i] * y + n[i] * z for i in range(3))


def _oriented_box(mesh, center, axes, half, material, projected):
    u, v, n = axes
    hx, hy, hz = half
    points = {
        "a": _axis_point(center, u, v, n, -hx, -hy, -hz),
        "b": _axis_point(center, u, v, n, hx, -hy, -hz),
        "c": _axis_point(center, u, v, n, hx, hy, -hz),
        "d": _axis_point(center, u, v, n, -hx, hy, -hz),
        "e": _axis_point(center, u, v, n, -hx, -hy, hz),
        "f": _axis_point(center, u, v, n, hx, -hy, hz),
        "g": _axis_point(center, u, v, n, hx, hy, hz),
        "h": _axis_point(center, u, v, n, -hx, hy, hz),
    }
    faces = (
        (("a", "d", "c", "b"), _scale(n, -1)),
        (("e", "f", "g", "h"), n),
        (("a", "b", "f", "e"), _scale(v, -1)),
        (("d", "h", "g", "c"), v),
        (("a", "e", "h", "d"), _scale(u, -1)),
        (("b", "c", "g", "f"), u),
    )
    for ids, outward in faces:
        _face(mesh, [points[i] for i in ids], outward, material, projected)


def _tube(mesh, points, radius, material, projected=None, sides=8, closed=False):
    pts = [tuple(point) for point in points]
    rings = []
    for index, point in enumerate(pts):
        if closed:
            tangent = _normalize(
                tuple(
                    pts[(index + 1) % len(pts)][i] - pts[(index - 1) % len(pts)][i]
                    for i in range(3)
                )
            )
        elif index == 0:
            tangent = _normalize(tuple(pts[1][i] - point[i] for i in range(3)))
        elif index == len(pts) - 1:
            tangent = _normalize(tuple(point[i] - pts[index - 1][i] for i in range(3)))
        else:
            tangent = _normalize(
                tuple(pts[index + 1][i] - pts[index - 1][i] for i in range(3))
            )
        reference = (0.0, 0.0, 1.0) if abs(tangent[2]) < 0.88 else (1.0, 0.0, 0.0)
        u = _normalize(_cross(tangent, reference))
        v = _cross(tangent, u)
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
    if not closed:
        _face(
            mesh,
            list(reversed(rings[0])),
            _scale(_normalize(tuple(pts[1][i] - pts[0][i] for i in range(3))), -1),
            material,
            projected,
        )
        _face(
            mesh,
            rings[-1],
            _normalize(tuple(pts[-1][i] - pts[-2][i] for i in range(3))),
            material,
            projected,
        )
    for r in range(len(rings) if closed else len(rings) - 1):
        nxt = (r + 1) % len(rings)
        for side in range(sides):
            next_side = (side + 1) % sides
            expected = tuple(
                (
                    rings[r][side][i]
                    + rings[r][next_side][i]
                    + rings[nxt][side][i]
                    + rings[nxt][next_side][i]
                )
                / 4
                - pts[r][i]
                for i in range(3)
            )
            _face(
                mesh,
                [
                    rings[r][side],
                    rings[r][next_side],
                    rings[nxt][next_side],
                    rings[nxt][side],
                ],
                expected,
                material,
                projected,
            )


def _dish_point(center, radius, angle, offset=0.0):
    sag = 0.10 - 0.26 * (radius / 0.58) ** 2
    vertical = math.sin(angle)
    shear = (
        -0.08 * vertical - 0.06 * max(0.0, vertical) ** 4 - 0.07 * max(0.0, -vertical)
    )
    radial = 0.96 * radius * math.cos(angle) + shear * (radius / 0.58)
    return tuple(
        center[i]
        + RIGHT[i] * radial
        + UP[i] * radius * vertical
        + NORMAL[i] * (sag + offset)
        for i in range(3)
    )


def _reflector(mesh, center, materials):
    radii = (0.13, 0.27, 0.43, 0.58)
    segments = 8
    front = [
        [_dish_point(center, radius, k * math.tau / segments) for k in range(segments)]
        for radius in radii
    ]
    back = [
        [
            _dish_point(center, radius, k * math.tau / segments, -0.012)
            for k in range(segments)
        ]
        for radius in radii
    ]
    front_hub = _dish_point(center, 0.0, 0.0)
    back_hub = _dish_point(center, 0.0, 0.0, -0.012)
    for k in range(segments):
        nxt = (k + 1) % segments
        _face(
            mesh,
            [front_hub, front[0][k], front[0][nxt]],
            NORMAL,
            materials["black"],
            materials["panel_projection"],
        )
        _face(
            mesh,
            [back_hub, back[0][nxt], back[0][k]],
            _scale(NORMAL, -1),
            materials["back"],
        )
    for ring in range(len(radii) - 1):
        for k in range(segments):
            nxt = (k + 1) % segments
            points = [
                front[ring][k],
                front[ring][nxt],
                front[ring + 1][nxt],
                front[ring + 1][k],
            ]
            _face(
                mesh, points, NORMAL, materials["black"], materials["panel_projection"]
            )
            points = [
                back[ring][k],
                back[ring + 1][k],
                back[ring + 1][nxt],
                back[ring][nxt],
            ]
            _face(mesh, points, _scale(NORMAL, -1), materials["back"])
    for k in range(segments):
        nxt = (k + 1) % segments
        radial_outer = _normalize(
            tuple(front[-1][k][i] + front[-1][nxt][i] - 2 * center[i] for i in range(3))
        )
        _face(
            mesh,
            [front[-1][k], front[-1][nxt], back[-1][nxt], back[-1][k]],
            radial_outer,
            materials["silver"],
            materials["silver_projection"],
        )
    rim_path = [_dish_point(center, 0.58, k * math.tau / 48) for k in range(48)]
    _tube(
        mesh,
        rim_path,
        0.015,
        materials["silver"],
        materials["silver_projection"],
        sides=8,
        closed=True,
    )
    for k in range(segments):
        angle = k * math.tau / segments
        path = [_dish_point(center, r, angle, 0.004) for r in (0.11, 0.27, 0.43, 0.57)]
        _tube(
            mesh,
            path,
            0.008,
            materials["silver"],
            materials["silver_projection"],
            sides=6,
        )


def _tripod(mesh, materials):
    dark, projection = materials["black"], materials["black_projection"]
    pole_x, pole_y = 0.0, 0.17
    _tube(
        mesh,
        [(pole_x, pole_y, 0.03), (pole_x, pole_y, 1.10)],
        0.027,
        dark,
        projection,
        sides=10,
    )
    _tube(
        mesh,
        [(pole_x, pole_y, 1.06), (pole_x, pole_y, 1.70)],
        0.019,
        dark,
        projection,
        sides=10,
    )
    mesh.ellipsoid(pole_x, pole_y, 0.52, 0.075, 0.075, 0.070, dark, sides=10, rings=4)
    _tube(
        mesh,
        [(pole_x, pole_y, 1.03), (pole_x, pole_y, 1.12)],
        0.041,
        materials["silver"],
        materials["silver_projection"],
        sides=10,
    )
    _tube(
        mesh,
        [(pole_x, pole_y, 1.61), (pole_x, pole_y, 1.70)],
        0.031,
        dark,
        projection,
        sides=10,
    )
    _tube(
        mesh,
        [(pole_x - 0.015, pole_y, 1.67), (pole_x + 0.020, pole_y, 1.73)],
        0.024,
        materials["silver"],
        materials["silver_projection"],
        sides=8,
    )
    _tube(
        mesh,
        [(pole_x + 0.020, pole_y, 1.73), (pole_x + 0.020, pole_y, 1.77)],
        0.019,
        dark,
        projection,
        sides=8,
    )
    _tube(
        mesh,
        [(pole_x, pole_y, 0.05), (pole_x, pole_y, 0.11)],
        0.043,
        materials["silver"],
        materials["silver_projection"],
        sides=10,
    )
    _tube(
        mesh,
        [(pole_x, pole_y, 0.20), (pole_x, pole_y, 0.26)],
        0.043,
        materials["silver"],
        materials["silver_projection"],
        sides=10,
    )
    _tube(
        mesh,
        [(pole_x + 0.015, pole_y, 1.08), (pole_x + 0.160, pole_y, 1.08)],
        0.017,
        dark,
        projection,
        sides=8,
    )
    mesh.ellipsoid(
        pole_x + 0.125,
        pole_y,
        1.08,
        0.025,
        0.025,
        0.025,
        materials["silver"],
        sides=8,
        rings=3,
    )
    hub_x, hub_y = _add((pole_x, pole_y, 0.0), _scale(RIGHT, 0.07))[:2]
    hub = (hub_x, hub_y, 0.52)
    for angle in (math.radians(90), math.radians(-30), math.radians(210)):
        dx, dy = math.cos(angle), math.sin(angle)
        foot = (hub_x + dx * 0.36, hub_y + dy * 0.36, 0.075)
        _tube(mesh, [hub, foot], 0.018, dark, projection, sides=8)
        _tube(mesh, [(foot[0], foot[1], 0.0), foot], 0.027, dark, projection, sides=8)
        brace_radius = 0.24
        brace_height = 0.52 + (0.075 - 0.52) * (brace_radius / 0.36)
        brace_end = (hub_x + dx * brace_radius, hub_y + dy * brace_radius, brace_height)
        _tube(
            mesh, [(pole_x, pole_y, 0.08), brace_end], 0.012, dark, projection, sides=6
        )
    left_leg_point = (hub_x, hub_y + 0.235, 0.23)
    left_spreader_knee = (-0.155, 0.330, 0.25)
    _tube(
        mesh,
        [(pole_x, pole_y, 0.52), left_spreader_knee, left_leg_point],
        0.011,
        dark,
        projection,
        sides=6,
    )


def _flash_head(mesh, center, materials):
    axes = (RIGHT, UP, NORMAL)
    dark, projection = materials["black"], materials["black_projection"]
    head_center = _add(
        center,
        _add(_scale(RIGHT, -0.15), _add(_scale(UP, -0.23), _scale(NORMAL, 0.10))),
    )
    # The ring and case meet over the dish's central aperture.
    _tube(
        mesh,
        [
            _add(
                head_center,
                _add(
                    _scale(RIGHT, 0.19 * math.cos(k * math.tau / 32)),
                    _scale(UP, 0.19 * math.sin(k * math.tau / 32)),
                ),
            )
            for k in range(32)
        ],
        0.012,
        materials["silver"],
        materials["silver_projection"],
        sides=8,
        closed=True,
    )
    body = _add(head_center, _scale(NORMAL, 0.025))
    _oriented_box(mesh, body, axes, (0.175, 0.170, 0.105), dark, projection)
    screen_center = _add(
        body,
        _add(_scale(NORMAL, 0.110), _add(_scale(RIGHT, -0.045), _scale(UP, 0.045))),
    )
    _oriented_box(
        mesh,
        screen_center,
        axes,
        (0.067, 0.025, 0.010),
        materials["screen"],
        materials["screen_projection"],
    )
    control = _add(body, _add(_scale(NORMAL, 0.110), _scale(UP, -0.095)))
    _oriented_box(mesh, control, axes, (0.084, 0.020, 0.008), dark, projection)
    for x in (-0.095, 0.095):
        _tube(
            mesh,
            [
                _axis_point(body, RIGHT, UP, NORMAL, x, -0.090, 0.10),
                _axis_point(body, RIGHT, UP, NORMAL, x, -0.090, 0.13),
            ],
            0.012,
            materials["silver"],
            materials["silver_projection"],
            sides=8,
        )
    # Short, finite tilt bracket reaches the lamp yoke and stand mount.
    _tube(
        mesh,
        [_add(head_center, _scale(NORMAL, -0.12)), (0.0, 0.17, 1.62)],
        0.028,
        dark,
        projection,
        sides=8,
    )


def _build(name, values, image, images):
    materials = {
        "black": _material(images, name + "_black", (35, 36, 38)),
        "back": _material(images, name + "_back", (27, 28, 30)),
        "silver": _material(images, name + "_silver", (112, 115, 118)),
        "screen": _material(images, name + "_screen", (158, 202, 222)),
    }
    for role in ("panel", "black", "silver", "screen"):
        materials[role + "_projection"] = _projection(images, name, values, image, role)
    mesh = Mesh()
    center = _add(_scale(RIGHT, 0.117), (0.0, 0.0, 1.78))
    _reflector(mesh, center, materials)
    _tripod(mesh, materials)
    _flash_head(mesh, center, materials)
    if name.endswith("_84"):
        mirrored = Mesh()
        projected_keys = {
            materials[role + "_projection"]
            for role in ("panel", "black", "silver", "screen")
        }
        for points, material, uv in mesh.faces:
            flipped = [(p[1], p[0], p[2]) for p in points][::-1]
            mapped = (
                [_project(p) for p in flipped]
                if material in projected_keys
                else uv[::-1]
            )
            mirrored.face(flipped, material, mapped)
        mesh = mirrored
    for points, _material_key, _uv in mesh.faces:
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        n = _normalize(_cross(a, b))
        mesh.face_normals[len(mesh.face_normals)] = [n] * len(points)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if (
        owner != "HavenFall"
        or name not in NAMES
        or props.get("CustomName") != "equipment"
    ):
        return None
    mesh = _build(name, values, image, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Source-mirrored studio umbrella reflector with faceted inner dish, flash head, screen, yoke, telescoping stand and braced three-foot tripod",
    )
