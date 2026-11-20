"""Source-finished articulated prone corpse for Cathaya's corpse furniture."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_24", "cathaya_furniture_03_25"}
PREFIX = "cathaya_corpse1_"
K = 78.383666
CAMERA = (1.0, 1.0, 64 / K)


def _mat(images, name, rgb):
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return name


def _materials(images, name, source):
    if PREFIX + name + "_pants" in images:
        return
    regions = {
        "hair": ((max(0, source.width - 25), 0, source.width, 24), (104, 101, 86)),
        "jacket": (
            (
                max(0, source.width // 3),
                0,
                min(source.width, source.width * 2 // 3 + 12),
                36,
            ),
            (71, 49, 114),
        ),
        "pants": ((0, 18, source.width, source.height), (35, 38, 45)),
        "skin": (
            (
                source.width // 3,
                source.height // 3,
                source.width * 2 // 3,
                source.height,
            ),
            (157, 125, 105),
        ),
        "blood": ((0, 12, source.width, source.height), (92, 20, 27)),
        "shoe": (
            (0, source.height // 2, source.width // 2, source.height),
            (46, 40, 37),
        ),
    }
    predicates = {
        "hair": lambda r, g, b: abs(r - g) < 45
        and abs(g - b) < 50
        and max(r, g, b) > 40,
        "jacket": lambda r, g, b: b > r * 1.15 and b > g * 1.10 and r < 145,
        "pants": lambda r, g, b: max(r, g, b) < 105 and not (r > g * 1.5),
        "skin": lambda r, g, b: r > 100 and r > g * 1.08 and g > b * 1.03,
        "blood": lambda r, g, b: r > 45 and r > g * 1.35 and r > b * 1.25,
        "shoe": lambda r, g, b: r > b * 1.12 and max(r, g, b) < 110,
    }
    for part, (roi, fallback) in regions.items():
        x0, y0, x1, y1 = roi
        colors = []
        for y in range(max(0, y0), min(source.height, y1)):
            for x in range(max(0, x0), min(source.width, x1)):
                r, g, b, a = source.getpixel((x, y))
                if a >= 128 and predicates[part](r, g, b):
                    colors.append((r, g, b))
        if not colors:
            colors = [fallback]
        color = tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))
        _mat(images, PREFIX + name + "_" + part, color)


def _ellipsoid(mesh, center, radii, material, sides=12, rings=7):
    part = Mesh()
    part.ellipsoid(*center, *radii, material, sides=sides, rings=rings)
    mesh.faces.extend(part.faces)


def _capsule(mesh, start, end, radius, material, sides=10):
    mesh.segment(start, end, radius, material, sides)


def _canonical(images, name):
    part = lambda key: PREFIX + name + "_" + key
    m = Mesh()
    # Head and hair overlap the jacket's neck to make a joined prone figure.
    _ellipsoid(m, (-0.05, -0.380, 0.1082), (0.119, 0.145, 0.1148), part("hair"), 14, 8)
    _ellipsoid(m, (-0.05, -0.300, 0.111), (0.082, 0.072, 0.066), part("skin"), 12, 6)
    _ellipsoid(m, (-0.05, -0.415, 0.192), (0.105, 0.105, 0.048), part("hair"), 12, 5)
    _capsule(m, (-0.05, -0.265, 0.105), (-0.05, -0.205, 0.12), 0.052, part("skin"), 8)

    # Purple coat and dark hip section form a continuous trunk.
    _ellipsoid(m, (-0.08, 0.020, 0.1187), (0.235, 0.282, 0.1253), part("jacket"), 16, 9)
    _ellipsoid(m, (-0.08, -0.090, 0.209), (0.178, 0.145, 0.047), part("jacket"), 14, 6)
    _ellipsoid(m, (-0.08, -0.200, 0.158), (0.070, 0.058, 0.027), part("blood"), 10, 5)
    _ellipsoid(m, (0.0, 0.320, 0.0947), (0.185, 0.178, 0.1013), part("pants"), 14, 8)

    # The two bent trouser legs meet the pelvis and support the body at the floor.
    legs = (
        [(-0.105, 0.350, 0.108), (0.060, 0.480, 0.082), (0.145, 0.520, 0.040)],
        [(0.085, 0.345, 0.107), (-0.130, 0.125, 0.081), (-0.290, 0.175, 0.055)],
    )
    for leg in legs:
        _capsule(m, leg[0], leg[1], 0.071, part("pants"), 10)
        _ellipsoid(m, leg[1], (0.064, 0.065, 0.060), part("pants"), 9, 5)
        _capsule(m, leg[1], leg[2], 0.052, part("pants"), 10)
        _ellipsoid(
            m,
            (leg[2][0], leg[2][1] + 0.045, 0.043),
            (0.054, 0.074, 0.038),
            part("shoe"),
            10,
            5,
        )

    # Sleeved arms and exposed hands splay to either side of the chest.
    arms = (
        ((0.02, -0.105, 0.134), (0.200, -0.220, 0.112), (0.340, -0.285, 0.090)),
        ((-0.205, -0.080, 0.132), (0.170, -0.035, 0.089), (0.300, -0.180, 0.052)),
    )
    for shoulder, elbow, wrist in arms:
        _capsule(m, shoulder, elbow, 0.058, part("jacket"), 10)
        _ellipsoid(m, elbow, (0.056, 0.061, 0.055), part("jacket"), 10, 5)
        _capsule(m, elbow, wrist, 0.041, part("skin"), 9)
        _ellipsoid(m, wrist, (0.047, 0.055, 0.040), part("skin"), 9, 5)
        for finger in range(3):
            dx = (finger - 1) * 0.022
            _capsule(
                m,
                (wrist[0] + dx, wrist[1] + 0.028, wrist[2] - 0.008),
                (wrist[0] + dx, wrist[1] + 0.065, wrist[2] - 0.014),
                0.010,
                part("skin"),
                6,
            )

    # A shallow blood smear follows the source's red spill beneath the torso.
    body_floor = min(point[2] for points, _, _ in m.faces for point in points)
    m.box(-0.17, 0.075, -0.145, 0.127, body_floor, 0.069, part("jacket"))
    pool = []
    for i in range(24):
        angle = 2 * math.pi * i / 24
        wobble = 1 + 0.035 * math.sin(3 * angle)
        screen_x = 13 / 64 * math.cos(angle) * wobble
        screen_y = 7 / 32 * math.sin(angle) * wobble
        pool.append(
            (0.219 + (screen_x + screen_y) / 2, 0.125 + (screen_y - screen_x) / 2)
        )
    bottom = [(x, y, body_floor) for x, y in pool]
    top = [(x, y, body_floor + 0.008) for x, y in pool]
    pool_uv = [
        (
            0.5 + 0.5 * math.cos(2 * math.pi * i / 24),
            0.5 + 0.5 * math.sin(2 * math.pi * i / 24),
        )
        for i in range(24)
    ]
    m.face(top, part("blood"), pool_uv)
    m.face(list(reversed(bottom)), part("blood"), list(reversed(pool_uv)))
    for i in range(len(pool)):
        j = (i + 1) % len(pool)
        m.face(
            [bottom[i], bottom[j], top[j], top[i]],
            part("blood"),
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    m.smooth(part(key) for key in ("hair", "jacket", "pants", "skin", "blood", "shoe"))
    return m


def _project(point, values):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - K * z
    return px, py


def _finish(mesh, name, values, canvas, images, rotation=0):
    art = PREFIX + name + "_source_art"
    images.setdefault(art, canvas.copy())
    if rotation == 270:
        mesh = mesh.transformed(rotation)
    elif rotation == -1:
        reflected = Mesh()
        for points, material, uv in mesh.faces:
            points = [(y, x, z) for x, y, z in points]
            points.reverse()
            uv = list(reversed(uv))
            reflected.face(points, material, uv)
        mesh = reflected
    floor = min(point[2] for points, _, _ in mesh.faces for point in points)
    out = Mesh()
    camera = CAMERA
    for points, material, uv in mesh.faces:
        points = [(x, y, z - floor) for x, y, z in points]
        if material.startswith(PREFIX + name + "_") and material != art:
            normal = _normal(points)
            if normal and sum(normal[i] * camera[i] for i in range(3)) > 1e-6:
                projected = [_project(p, values) for p in points]
                if all(0 <= x <= 127 and 0 <= y <= 255 for x, y in projected):
                    mapped = [(x / 127, y / 255) for x, y in projected]
                    out.face(points, art, mapped)
                    continue
        out.face(points, material, uv)
    return out


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(x * x for x in n))
    return tuple(x / length for x in n) if length > 1e-10 else None


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "S" if name.endswith("_24") else "E"
    if (
        props.get("GroupName") != "corpse"
        or props.get("CustomName") != "1"
        or props.get("Facing") != facing
        or props.get("IsLow") != ""
        or props.get("IsMoveAble") != ""
    ):
        raise ValueError(f"Unexpected source properties for {name}")
    if image.size != (values[2], values[3]) or tuple(values[6:8]) != (128, 256):
        raise ValueError("Source packing or original canvas scale changed")
    _materials(images, name, image.convert("RGBA"))
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    model = _canonical(images, name)
    model = _finish(model, name, values, canvas, images, -1 if facing == "E" else 0)
    if model.triangles() > 5000:
        raise ValueError(f"{name} exceeds the 5,000 triangle budget")
    return (
        model,
        f"Prone corpse with gray hair, purple jacket, dark trousers, exposed limbs and source-colored blood; {facing} facing, {model.triangles()} triangles",
    )
