"""Finite arcade cabinet and stool geometry for HavenFall electronic game03."""

import math

from PIL import Image

from model_geometry import Mesh


NAMES = tuple(f"HavenFall-decorate-01_{i}" for i in (112, 113, 114, 115))
TURN = {"S": 0.0, "E": (-90.0, "y")}
CAMERA = (0.519615, 0.69282, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
K = 78.383666


def _transform(point, turn):
    if isinstance(turn, tuple):
        degrees, mirror_axis = turn
    else:
        degrees, mirror_axis = turn, None
    angle = math.radians(degrees)
    x, y, z = point
    x, y = (
        x * math.cos(angle) - y * math.sin(angle),
        x * math.sin(angle) + y * math.cos(angle),
    )
    if mirror_axis == "x":
        x = -x
    elif mirror_axis == "y":
        y = -y
    return x, y, z


def _unit(vector):
    length = math.sqrt(sum(value * value for value in vector))
    if length < 1e-12:
        raise ValueError("zero-length normal")
    return tuple(value / length for value in vector)


def _normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    return _unit(
        (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
    )


def _source_uv(point):
    x, y, z = point
    u = (64.0 + 64.0 * (x - y)) / 127.0
    v = (224.0 + 32.0 * (x + y) - K * z) / 255.0
    return max(0.0, min(1.0, u)), max(0.0, min(1.0, v))


def _face(mesh, local_points, turn, materials, fallback, source=True, normals=None):
    mirror_axis = turn[1] if isinstance(turn, tuple) else None
    if mirror_axis:
        local_points = list(local_points)[::-1]
        if normals:
            normals = list(normals)[::-1]
    points = [_transform(point, turn) for point in local_points]
    face_normal = _normal(points)
    if source and sum(face_normal[i] * CAMERA[i] for i in range(3)) > 0.02:
        shade = 0.65 + 0.35 * max(0.0, sum(face_normal[i] * LIGHT[i] for i in range(3)))
        level = min(materials, key=lambda value: abs(value - shade))
        material = materials[level]
        uv = [_source_uv(point) for point in points]
    else:
        material = fallback
        uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        if len(points) != 4:
            uv = [
                (
                    0.5 + 0.46 * math.cos(i * math.tau / len(points)),
                    0.5 + 0.46 * math.sin(i * math.tau / len(points)),
                )
                for i in range(len(points))
            ]
    smooth = [_unit(_transform(n, turn)) for n in normals] if normals else None
    mesh.face(points, material, uv, smooth)


def _box(mesh, bounds, turn, materials, fallback, source=True):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, points, turn, materials, fallback, source)


def _display_frame(mesh, turn, materials, material):
    x0, xi0, xi1, x1 = -0.15, -0.075, 0.475, 0.55
    z0, zi0, zi1, z1 = 0.985, 1.045, 1.258, 1.325
    y0, y1 = 0.16, 0.235
    xs, zs = (x0, xi0, xi1, x1), (z0, zi0, zi1, z1)

    for xa in range(3):
        for za in range(3):
            if xa not in (0, 2) and za not in (0, 2):
                continue
            xa0, xa1, za0, za1 = xs[xa], xs[xa + 1], zs[za], zs[za + 1]
            front = [(xa0, y1, za0), (xa1, y1, za0), (xa1, y1, za1), (xa0, y1, za1)]
            back = [(xa0, y0, za0), (xa1, y0, za0), (xa1, y0, za1), (xa0, y0, za1)]
            _face(mesh, front[::-1], turn, materials, material)
            _face(mesh, back, turn, materials, material, source=False)

    for xa in range(3):
        xa0, xa1 = xs[xa], xs[xa + 1]
        for z, reverse in ((z0, True), (z1, False)):
            points = [(xa0, y0, z), (xa1, y0, z), (xa1, y1, z), (xa0, y1, z)]
            _face(
                mesh,
                points[::-1] if reverse else points,
                turn,
                materials,
                material,
                source=False,
            )

    for za in range(3):
        za0, za1 = zs[za], zs[za + 1]
        for x, reverse in ((x0, True), (x1, False)):
            points = [(x, y0, za0), (x, y1, za0), (x, y1, za1), (x, y0, za1)]
            _face(
                mesh,
                points[::-1] if reverse else points,
                turn,
                materials,
                material,
                source=False,
            )

    inner_walls = ((xi0, zi0, zi1, False), (xi1, zi0, zi1, True))
    for x, za0, za1, reverse in inner_walls:
        points = [(x, y0, za0), (x, y1, za0), (x, y1, za1), (x, y0, za1)]
        _face(
            mesh,
            points[::-1] if reverse else points,
            turn,
            materials,
            material,
            source=False,
        )
    for z, reverse in ((zi0, False), (zi1, True)):
        points = [(xi0, y0, z), (xi1, y0, z), (xi1, y1, z), (xi0, y1, z)]
        _face(
            mesh,
            points[::-1] if reverse else points,
            turn,
            materials,
            material,
            source=False,
        )


def _prism_yz(mesh, x0, x1, profile, turn, materials, fallback, source=True):
    # profile is a counter-clockwise closed outline in (y,z), extruded in x.
    front = [(x0, y, z) for y, z in profile]
    back = [(x1, y, z) for y, z in profile]
    _face(mesh, front[::-1], turn, materials, fallback, source)
    _face(mesh, back, turn, materials, fallback, source)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        _face(
            mesh,
            [front[i], front[j], back[j], back[i]],
            turn,
            materials,
            fallback,
            source,
        )


def _ellipse(
    mesh, center, radii, turn, materials, fallback, sides=16, rings=8, source=True
):
    x, y, z = center
    rx, ry, rz = radii
    rows = []
    for row in range(1, rings):
        phi = -math.pi / 2 + math.pi * row / rings
        c = math.cos(phi)
        points = []
        for i in range(sides):
            theta = i * math.tau / sides
            points.append(
                (
                    x + rx * c * math.cos(theta),
                    y + ry * c * math.sin(theta),
                    z + rz * math.sin(phi),
                )
            )
        rows.append(points)
    bottom, top = (x, y, z - rz), (x, y, z + rz)

    def smooth(point):
        return _unit(
            (
                (point[0] - x) / (rx * rx),
                (point[1] - y) / (ry * ry),
                (point[2] - z) / (rz * rz),
            )
        )

    for i in range(sides):
        j = (i + 1) % sides
        points = [bottom, rows[0][j], rows[0][i]]
        _face(
            mesh, points, turn, materials, fallback, source, [smooth(p) for p in points]
        )
        points = [rows[-1][i], rows[-1][j], top]
        _face(
            mesh, points, turn, materials, fallback, source, [smooth(p) for p in points]
        )
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [low[i], low[j], high[j], high[i]]
            _face(
                mesh,
                points,
                turn,
                materials,
                fallback,
                source,
                [smooth(p) for p in points],
            )


def _iso_point(u, v, z):
    return ((u + v) / math.sqrt(2), (-u + v) / math.sqrt(2), z)


def _iso_box(mesh, center, half_u, half_v, z0, z1, turn, materials, material):
    u, v = center
    a, b, c, d = (
        _iso_point(u - half_u, v - half_v, z0),
        _iso_point(u + half_u, v - half_v, z0),
        _iso_point(u + half_u, v + half_v, z0),
        _iso_point(u - half_u, v + half_v, z0),
    )
    e, f, g, h = (
        _iso_point(u - half_u, v - half_v, z1),
        _iso_point(u + half_u, v - half_v, z1),
        _iso_point(u + half_u, v + half_v, z1),
        _iso_point(u - half_u, v + half_v, z1),
    )
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, points, turn, materials, material)


def _prism_uz(mesh, v0, v1, profile, turn, materials, material):
    front = [_iso_point(u, v0, z) for u, z in profile]
    back = [_iso_point(u, v1, z) for u, z in profile]
    _face(mesh, front, turn, materials, material)
    _face(mesh, back[::-1], turn, materials, material, source=False)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        _face(mesh, [front[i], back[i], back[j], front[j]], turn, materials, material)


def _ellipse_iso(
    mesh, center, radii, turn, materials, material, tilt=0.0, sides=20, rings=8
):
    u, v, z = center
    ru, rv, rz = radii
    ca, sa = math.cos(tilt), math.sin(tilt)
    rows = []
    for row in range(1, rings):
        phi = -math.pi / 2 + math.pi * row / rings
        c = math.cos(phi)
        points = []
        for i in range(sides):
            a, b = (
                ru * c * math.cos(i * math.tau / sides),
                rv * c * math.sin(i * math.tau / sides),
            )
            points.append(
                _iso_point(
                    u + a * ca - b * sa, v + a * sa + b * ca, z + rz * math.sin(phi)
                )
            )
        rows.append(points)
    bottom, top = _iso_point(u, v, z - rz), _iso_point(u, v, z + rz)

    def smooth(point):
        x, y, pz = point
        dx = x - (u + v) / math.sqrt(2)
        dy = y - (-u + v) / math.sqrt(2)
        du, dv = (dx - dy) / math.sqrt(2), (dx + dy) / math.sqrt(2)
        a, b = du * ca + dv * sa, -du * sa + dv * ca
        nu, nv = (
            a * ca / (ru * ru) - b * sa / (rv * rv),
            a * sa / (ru * ru) + b * ca / (rv * rv),
        )
        return _unit(
            ((nu - nv) / math.sqrt(2), (nu + nv) / math.sqrt(2), (pz - z) / (rz * rz))
        )

    for i in range(sides):
        j = (i + 1) % sides
        points = [bottom, rows[0][j], rows[0][i]]
        _face(
            mesh, points, turn, materials, material, normals=[smooth(p) for p in points]
        )
        points = [rows[-1][i], rows[-1][j], top]
        _face(
            mesh, points, turn, materials, material, normals=[smooth(p) for p in points]
        )
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [low[i], low[j], high[j], high[i]]
            _face(
                mesh,
                points,
                turn,
                materials,
                material,
                normals=[smooth(p) for p in points],
            )


def _cylinder_z(mesh, center, radius, z0, z1, turn, materials, fallback, sides=10):
    x, y = center
    low = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    high = [(px, py, z1) for px, py, _ in low]
    _face(mesh, low[::-1], turn, materials, fallback)
    _face(mesh, high, turn, materials, fallback)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [low[i], low[j], high[j], high[i]], turn, materials, fallback)


def _source_surfaces(name, values, image, images):
    suffix = name.rsplit("_", 1)[1]
    source_key = f"hf_electronic03_{suffix}_source"
    if source_key not in images:
        full = Image.new("RGBA", (values[6], values[7]), (63, 62, 57, 255))
        full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        images[source_key] = full
    materials = {}
    for level in (0.75, 0.79, 1.0):
        key = f"{source_key}_{int(level * 1000)}"
        if key not in images:
            source = images[source_key]
            out = Image.new("RGBA", source.size)
            src, dst = source.load(), out.load()
            for y in range(source.height):
                for x in range(source.width):
                    r, g, b, _ = src[x, y]
                    dst[x, y] = (
                        min(255, round(r / level)),
                        min(255, round(g / level)),
                        min(255, round(b / level)),
                        255,
                    )
            images[key] = out
        materials[level] = key
    return materials


def _sample_material(image, values, name, key, box, images):
    if key in images:
        return key
    ox, oy = values[4], values[5]
    crop = image.convert("RGBA").crop(
        (box[0] - ox, box[1] - oy, box[2] - ox, box[3] - oy)
    )
    pixels = [p[:3] for p in crop.getdata() if p[3] >= 128]
    if not pixels:
        raise ValueError(f"empty source finish sample: {name} {box}")
    average = tuple(
        round(sum(pixel[i] for pixel in pixels) / len(pixels)) for i in range(3)
    )
    images[key] = Image.new("RGBA", (8, 8), average + (255,))
    return key


def _arcade(mesh, turn, materials, cabinet, screen, trim, accent):
    _prism_yz(
        mesh,
        -0.38,
        0.55,
        [
            (-0.40, 0.0),
            (0.40, 0.0),
            (0.40, 0.68),
            (0.20, 0.80),
            (-0.16, 0.86),
            (-0.40, 0.72),
        ],
        turn,
        materials,
        cabinet,
    )
    _prism_yz(
        mesh,
        -0.20,
        0.48,
        [(-0.25, 0.78), (0.17, 0.78), (0.17, 1.32), (-0.19, 1.38)],
        turn,
        materials,
        cabinet,
    )
    _prism_yz(
        mesh,
        -0.32,
        0.48,
        [(-0.17, 0.86), (0.40, 0.69), (0.42, 0.76), (-0.15, 0.93)],
        turn,
        materials,
        cabinet,
    )

    _display_frame(mesh, turn, materials, trim)
    _box(mesh, (-0.068, 0.468, 0.16, 0.23, 1.052, 1.251), turn, materials, screen)

    # The marquee is a finite lightbox with a sampled opaque face and dark side trim.
    _prism_yz(
        mesh,
        -0.18,
        0.50,
        [(-0.02, 1.34), (0.18, 1.34), (0.18, 1.49), (-0.02, 1.41)],
        turn,
        materials,
        trim,
    )
    _box(mesh, (-0.16, 0.44, 0.17, 0.205, 1.375, 1.475), turn, materials, accent)
    for x in (-0.18, 0.46):
        _ellipse(
            mesh,
            (x, 0.18, 1.425),
            (0.036, 0.025, 0.038),
            turn,
            materials,
            trim,
            sides=12,
            rings=6,
        )
    _ellipse(
        mesh,
        (0.14, -0.005, 1.49),
        (0.225, 0.13, 0.06),
        turn,
        materials,
        accent,
        sides=20,
        rings=10,
    )

    # Physical joystick and buttons protrude from the sloping control deck.
    def deck_z(y):
        return 0.93 - (y + 0.15) * (0.17 / 0.57)

    for x, y, radius, height in (
        (-0.15, 0.29, 0.018, 0.05),
        (0.19, 0.33, 0.014, 0.018),
        (0.25, 0.29, 0.014, 0.018),
        (0.31, 0.25, 0.014, 0.018),
    ):
        base = deck_z(y) - 0.002
        _cylinder_z(
            mesh, (x, y), radius, base, base + height, turn, materials, trim, sides=10
        )
        if height > 0.03:
            _ellipse(
                mesh,
                (x, y, base + height),
                (radius * 1.45, radius * 1.45, radius * 1.35),
                turn,
                materials,
                trim,
                sides=10,
                rings=5,
            )

    # A thick front lip and side rails support the control surface.
    _box(mesh, (-0.32, 0.48, 0.39, 0.435, 0.70, 0.765), turn, materials, trim)
    _box(mesh, (-0.36, -0.31, -0.15, 0.40, 0.77, 0.84), turn, materials, trim)
    _box(mesh, (0.47, 0.52, -0.15, 0.40, 0.77, 0.84), turn, materials, trim)


def _stool(mesh, center, turn, materials, seat, support, base):
    x, y = center
    u, v = (x - y) / math.sqrt(2), (x + y) / math.sqrt(2)
    _iso_box(
        mesh, (u + 0.165, v - 0.08), 0.115, 0.03, 0.0, 0.055, turn, materials, base
    )
    _iso_box(mesh, (u - 0.03, v), 0.19, 0.075, 0.035, 0.465, turn, materials, support)
    _prism_uz(
        mesh,
        v - 0.05,
        v + 0.05,
        [(u + 0.11, 0.045), (u + 0.15, 0.045), (u + 0.28, 0.15), (u + 0.11, 0.36)],
        turn,
        materials,
        support,
    )
    _ellipse_iso(
        mesh,
        (u, v, 0.505),
        (0.32, 0.06, 0.045),
        turn,
        materials,
        seat,
        tilt=math.atan(0.5),
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    facing = props.get("Facing", "S")
    if facing not in TURN:
        raise ValueError(f"unexpected source facing {facing}: {name}")
    turn = TURN[facing]
    materials = _source_surfaces(name, values, image, images)
    suffix = name.rsplit("_", 1)[1]
    mesh = Mesh()
    if name.endswith(("_113", "_114")):
        cabinet = _sample_material(
            image,
            values,
            name,
            f"hf_electronic03_{suffix}_cabinet",
            (72, 202, 104, 242),
            images,
        )
        screen = _sample_material(
            image,
            values,
            name,
            f"hf_electronic03_{suffix}_screen",
            (43, 134, 79, 164),
            images,
        )
        trim = _sample_material(
            image,
            values,
            name,
            f"hf_electronic03_{suffix}_trim",
            (49, 112, 65, 128),
            images,
        )
        accent = _sample_material(
            image,
            values,
            name,
            f"hf_electronic03_{suffix}_accent",
            (58, 118, 93, 136),
            images,
        )
        _arcade(mesh, turn, materials, cabinet, screen, trim, accent)
        description = "closed grounded arcade cabinet with angled control deck, inset display glass, framed marquee, raised controls, and source-facing graphics"
    else:
        center = (0.22, -0.11) if suffix == "112" else (0.195, -0.105)
        seat_box, support_box, base_box = (
            ((60, 179, 112, 198), (65, 195, 100, 222), (78, 205, 110, 228))
            if suffix == "112"
            else ((19, 177, 71, 198), (23, 192, 65, 219), (23, 202, 70, 226))
        )
        seat = _sample_material(
            image, values, name, f"hf_electronic03_{suffix}_seat", seat_box, images
        )
        support = _sample_material(
            image,
            values,
            name,
            f"hf_electronic03_{suffix}_support",
            support_box,
            images,
        )
        base = _sample_material(
            image, values, name, f"hf_electronic03_{suffix}_base", base_box, images
        )
        _stool(mesh, center, turn, materials, seat, support, base)
        description = "separate padded arcade stool with a broad closed pedestal, rounded seat, and grounded foot"
    return mesh, description
