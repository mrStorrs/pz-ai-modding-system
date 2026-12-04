"""Finite source-fitted RM-T2 turntable with a recessed speaker lattice."""

import hashlib
import math
from collections import Counter

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_decoration01_26_"
NAMES = {"robin_decoration01_26": "E", "robin_decoration01_27": "S"}
EXPECTED = {
    "robin_decoration01_26": {
        "values": [0, 972, 69, 46, 28, 121, 128, 256],
        "facing": "E",
        "hash": "6e38b936f7182b0af25b31a9cd221ed59500f6ba1995d53d24aaa5cb7f6828fe",
    },
    "robin_decoration01_27": {
        "values": [795, 844, 69, 46, 29, 121, 128, 256],
        "facing": "S",
        "hash": "b9b504dae9e1fac1283fb3d5496f9ab90a3685d74c8138ac19c21fb6a21a42d0",
    },
}
K = 78.383666
SURFACE_Z = 34 / 96 * 2.4494896
CASE_HEIGHT = 0.12
CASE_TOP = SURFACE_Z + CASE_HEIGHT
CAMERA = (0.6123724357, 0.6123724357, 0.5)
TOP_CORNERS = ((29.0, 141.0), (68.0, 122.0), (94.0, 135.0), (56.0, 154.0))
BUTTONS = (
    (79.5, 129.5),
    (81.5, 130.5),
    (76.5, 131.5),
    (83.5, 131.5),
    (78.5, 132.5),
    (85.5, 132.5),
    (80.5, 133.5),
    (87.5, 133.5),
    (82.5, 134.5),
    (84.5, 135.5),
)


def _canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _source_hash(values, image):
    return hashlib.sha256(_canvas(values, image).tobytes()).hexdigest()


def _world(u, v, z):
    q = (u - 64) / 64
    d = (v - 224 + K * z) / 32
    return (d + q) / 2, (d - q) / 2, z


def _rgba_median(image, box, predicate, fallback):
    x0, y0, x1, y1 = box
    pixels = []
    for y in range(max(0, y0), min(image.height, y1)):
        for x in range(max(0, x0), min(image.width, x1)):
            pixel = image.getpixel((x, y))
            if pixel[3] >= 128 and predicate(pixel[:3]):
                pixels.append(pixel[:3])
    if len(pixels) < 4:
        return fallback
    return tuple(sorted(channel)[len(pixels) // 2] for channel in zip(*pixels))


def _palette(image):
    return {
        "body": _rgba_median(
            image,
            (0, 0, 69, 42),
            lambda p: p[1] > p[0] * 1.5 and p[2] > p[0] * 1.25,
            (61, 157, 146),
        ),
        "side": _rgba_median(
            image,
            (0, 20, 29, 43),
            lambda p: p[1] > p[0] * 1.7 and p[2] > p[0] * 1.45,
            (40, 109, 100),
        ),
        "dark_body": _rgba_median(
            image,
            (28, 15, 69, 43),
            lambda p: max(p) < 85 and p[1] > p[0] * 1.7,
            (19, 64, 57),
        ),
        "black": _rgba_median(
            image, (12, 8, 54, 32), lambda p: max(p) < 36, (12, 12, 12)
        ),
        "platter": _rgba_median(
            image,
            (12, 8, 54, 32),
            lambda p: 35 <= max(p) <= 115 and abs(p[0] - p[1]) < 24,
            (58, 63, 63),
        ),
        "accent": _rgba_median(
            image,
            (15, 0, 68, 43),
            lambda p: p[0] > p[1] * 1.25 and p[2] > p[1] * 1.2 and p[0] > 90,
            (148, 67, 132),
        ),
        "button": _rgba_median(
            image,
            (45, 4, 66, 18),
            lambda p: p[0] > p[1] * 1.35 and p[2] > p[1] * 1.25,
            (192, 86, 169),
        ),
        "label": _rgba_median(
            image,
            (20, 12, 48, 30),
            lambda p: min(p) > 145 and max(p) - min(p) < 35,
            (171, 167, 161),
        ),
        "dark": _rgba_median(
            image, (0, 0, 69, 46), lambda p: max(p) < 28, (12, 12, 12)
        ),
    }


def _flat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _face(mesh, points, material):
    mesh.face(points, material)


def _box(bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh = Mesh()
    mesh.box(x0, x1, y0, y1, z0, z1, material)
    return mesh


def _case_shell(bounds, materials):
    x0, x1, y0, y1, z0, z1 = bounds
    cavity_y0, cavity_y1 = y0 + 0.037, y0 + (y1 - y0) * 0.48
    cavity_z0, cavity_z1 = z0 + 0.020, z1 - 0.037
    cavity_x = x1 - 0.040
    mesh = Mesh()
    y_spans = ((y0, cavity_y0), (cavity_y0, cavity_y1), (cavity_y1, y1))
    for ya, yb in y_spans:
        _face(
            mesh,
            [(x0, ya, z0), (x0, yb, z0), (x1, yb, z0), (x1, ya, z0)],
            materials["dark_body"],
        )
        _face(
            mesh,
            [(x0, ya, z1), (x1, ya, z1), (x1, yb, z1), (x0, yb, z1)],
            materials["body"],
        )
    for low, high in ((z0, cavity_z0), (cavity_z0, cavity_z1), (cavity_z1, z1)):
        for ya, yb in y_spans:
            _face(
                mesh,
                [(x0, ya, low), (x0, ya, high), (x0, yb, high), (x0, yb, low)],
                materials["dark_body"],
            )
        _face(
            mesh,
            [(x0, y1, low), (x0, y1, high), (x1, y1, high), (x1, y1, low)],
            materials["side"],
        )
        _face(
            mesh,
            [(x0, y0, low), (x1, y0, low), (x1, y0, high), (x0, y0, high)],
            materials["side"],
        )

    # Four side-wall strips leave a real recessed aperture on the source-visible +X face.
    for low, high in ((z0, cavity_z0), (cavity_z1, z1)):
        for start_y, end_y in (
            (y0, cavity_y0),
            (cavity_y0, cavity_y1),
            (cavity_y1, y1),
        ):
            _face(
                mesh,
                [
                    (x1, start_y, low),
                    (x1, end_y, low),
                    (x1, end_y, high),
                    (x1, start_y, high),
                ],
                materials["side"],
            )
    _face(
        mesh,
        [
            (x1, y0, cavity_z0),
            (x1, cavity_y0, cavity_z0),
            (x1, cavity_y0, cavity_z1),
            (x1, y0, cavity_z1),
        ],
        materials["side"],
    )
    _face(
        mesh,
        [
            (x1, cavity_y1, cavity_z0),
            (x1, y1, cavity_z0),
            (x1, y1, cavity_z1),
            (x1, cavity_y1, cavity_z1),
        ],
        materials["side"],
    )

    # Recess walls close the shell while presenting a deep, dark backing behind open grille cells.
    _face(
        mesh,
        [
            (x1, cavity_y0, cavity_z0),
            (cavity_x, cavity_y0, cavity_z0),
            (cavity_x, cavity_y0, cavity_z1),
            (x1, cavity_y0, cavity_z1),
        ],
        materials["dark_body"],
    )
    _face(
        mesh,
        [
            (x1, cavity_y1, cavity_z0),
            (x1, cavity_y1, cavity_z1),
            (cavity_x, cavity_y1, cavity_z1),
            (cavity_x, cavity_y1, cavity_z0),
        ],
        materials["dark_body"],
    )
    _face(
        mesh,
        [
            (x1, cavity_y0, cavity_z0),
            (x1, cavity_y1, cavity_z0),
            (cavity_x, cavity_y1, cavity_z0),
            (cavity_x, cavity_y0, cavity_z0),
        ],
        materials["dark_body"],
    )
    _face(
        mesh,
        [
            (x1, cavity_y0, cavity_z1),
            (cavity_x, cavity_y0, cavity_z1),
            (cavity_x, cavity_y1, cavity_z1),
            (x1, cavity_y1, cavity_z1),
        ],
        materials["dark_body"],
    )
    _face(
        mesh,
        [
            (cavity_x, cavity_y0, cavity_z0),
            (cavity_x, cavity_y1, cavity_z0),
            (cavity_x, cavity_y1, cavity_z1),
            (cavity_x, cavity_y0, cavity_z1),
        ],
        materials["dark_body"],
    )
    return mesh, (cavity_x, cavity_y0, cavity_y1, cavity_z0, cavity_z1)


def _grille_lattice(bounds, material_front, material_edge):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh = Mesh()
    gap = (z1 - z0) / 5
    for i in range(5):
        z = z0 + (i + 0.43) * gap
        mesh.box(
            x0 - 0.003,
            x1 - 0.009,
            y0 + 0.006,
            y1 - 0.005,
            z,
            z + gap * 0.26,
            material_front,
        )
    for i in range(9):
        y = y0 + (y1 - y0) * (i + 0.5) / 9
        mesh.box(
            x0 - 0.004,
            x1 - 0.013,
            y - 0.006,
            y + 0.006,
            z0 + 0.005,
            z1 - 0.006,
            material_edge,
        )
    return mesh


def _cylinder(center, z0, radius, height, material, sides=16):
    mesh = Mesh()
    mesh.frustum(
        center[0], center[1], z0, radius, radius, height, material, sides=sides
    )
    return mesh


def _annulus(
    center,
    z0,
    z1,
    outer_radius,
    inner_radius,
    side_material,
    top_material,
    bottom_material,
    sides=20,
):
    cx, cy = center
    outer0 = [
        (
            cx + outer_radius * math.cos(i * math.tau / sides),
            cy + outer_radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    inner0 = [
        (
            cx + inner_radius * math.cos(i * math.tau / sides),
            cy + inner_radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            cx + outer_radius * math.cos(i * math.tau / sides),
            cy + outer_radius * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            cx + inner_radius * math.cos(i * math.tau / sides),
            cy + inner_radius * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    mesh = Mesh()
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], side_material)
        mesh.face([inner0[j], inner0[i], inner1[i], inner1[j]], side_material)
        mesh.face([outer1[i], outer1[j], inner1[j], inner1[i]], top_material)
        mesh.face([outer0[j], outer0[i], inner0[i], inner0[j]], bottom_material)
    return mesh


def _mirror_mesh(mesh):
    result = Mesh()
    for points, material, uv in mesh.faces:
        reflected = [(y - 1 / 64, x + 1 / 64, z) for x, y, z in points]
        result.face(reflected[::-1], material, uv[::-1])
    return result


def _assert_closed_positive(mesh, label):
    edges, faces = Counter(), Counter()
    volume = 0.0
    key = lambda point: tuple(round(value, 7) for value in point)
    for points, _, _ in mesh.faces:
        face = tuple(sorted(key(point) for point in points))
        faces[face] += 1
        for i, point in enumerate(points):
            edges[key(point), key(points[(i + 1) % len(points)])] += 1
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    if any(count > 1 for count in faces.values()):
        raise ValueError(f"duplicate faces: {label}")
    if any(count != edges[end, start] for (start, end), count in edges.items()):
        raise ValueError(f"directed edge mismatch: {label}")
    if any(
        count > 2 for count in Counter(tuple(sorted(edge)) for edge in edges).values()
    ):
        raise ValueError(f"over-valent edges: {label}")
    if volume <= 1e-10:
        raise ValueError(f"non-positive volume {volume}: {label}")


def _scene(name, image, images):
    facing = NAMES[name]
    canvas = _canvas(EXPECTED[name]["values"], image)
    palette = _palette(image)
    prefix = PREFIX + name + "_"
    mats = {key: _flat(images, prefix + key, color) for key, color in palette.items()}
    pieces = []

    def add(label, mesh):
        _assert_closed_positive(mesh, f"{name}/{label}")
        pieces.append((label, mesh))

    corners = [_world(u, v, CASE_TOP) for u, v in TOP_CORNERS]
    x0, x1 = min(p[0] for p in corners), max(p[0] for p in corners)
    y0, y1 = min(p[1] for p in corners), max(p[1] for p in corners)
    body, grille_bounds = _case_shell((x0, x1, y0, y1, SURFACE_Z, CASE_TOP), mats)
    add("case-shell", body)
    cavity_x, gy0, gy1, gz0, gz1 = grille_bounds
    lattice = _grille_lattice(
        (cavity_x, x1, gy0, gy1, gz0, gz1), mats["button"], mats["accent"]
    )
    add("recessed-speaker-grille", lattice)

    # Platter and record are one closed stepped annular solid with a real spindle opening.
    record_center = _world(60.0, 139.0, CASE_TOP)[:2]
    platter = _annulus(
        record_center,
        CASE_TOP - 0.003,
        CASE_TOP + 0.012,
        0.205,
        0.182,
        mats["platter"],
        mats["platter"],
        mats["dark_body"],
        sides=24,
    )
    add("platter-ring", platter)
    record = _annulus(
        record_center,
        CASE_TOP + 0.007,
        CASE_TOP + 0.023,
        0.188,
        0.008,
        mats["black"],
        mats["black"],
        mats["black"],
        sides=24,
    )
    add("vinyl-record-with-spindle-hole", record)
    label_ring = _annulus(
        record_center,
        CASE_TOP + 0.021,
        CASE_TOP + 0.027,
        0.082,
        0.009,
        mats["accent"],
        mats["accent"],
        mats["accent"],
        sides=16,
    )
    add("printed-label-ring", label_ring)
    label = _annulus(
        record_center,
        CASE_TOP + 0.025,
        CASE_TOP + 0.029,
        0.063,
        0.010,
        mats["label"],
        mats["label"],
        mats["label"],
        sides=16,
    )
    add("center-label", label)
    spindle = _cylinder(
        record_center, CASE_TOP - 0.003, 0.009, 0.022, mats["dark"], sides=12
    )
    add("spindle", spindle)

    # Raised control keys are individually finite and placed on the source-observed top field.
    for index, (u, v) in enumerate(BUTTONS):
        center = _world(u, v, CASE_TOP)
        key = _cylinder(
            center[:2], CASE_TOP - 0.002, 0.012, 0.014, mats["button"], sides=8
        )
        add(f"top-button-{index + 1}", key)

    mesh = Mesh()
    for _, part in pieces:
        for points, material, uv in part.faces:
            mesh.face(points, material, uv)
    if facing == "S":
        mesh = _mirror_mesh(mesh)
        pieces = [(label, _mirror_mesh(part)) for label, part in pieces]
    from projected_solid_finish import finish_source_surfaces

    def accept(key, pixel):
        red, green, blue, alpha = pixel
        if alpha != 255:
            return False
        if key.endswith(mats["body"]):
            return green > red * 1.45 and blue > red * 1.25
        if key.endswith(mats["black"]):
            return max(red, green, blue) < 54
        if key.endswith(mats["label"]):
            return min(red, green, blue) > 130
        if key.endswith(mats["accent"]) or key.endswith(mats["button"]):
            return red > green * 1.15 and blue > green * 1.15
        return True

    finish_source_surfaces(
        mesh, canvas, images, prefix + "finish_", accept_source_pixel=accept
    )
    # Rectify the painted stripe from an unobstructed strip across the deck.
    ref = image if facing == "E" else image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    key = prefix + "striped_deck"
    field = Image.new("RGBA", (48, 24))
    for i in range(48):
        for j in range(24):
            x = 10 + j % 3
            offset = (i + 0.5) / 48
            sy = (
                round(19.5 - (x - 12) * 0.5 + (offset - 0.19) * 27)
                if 0.11 < offset < 0.30
                else round(17 - (x - 12) * 0.5)
            )
            sample = ref.getpixel((x, sy))
            assert sample[3] == 255
            field.putpixel((i, j), sample)
    images[key] = field
    for i, (points, mat, uv) in enumerate(mesh.faces):
        if mat.endswith("observed_" + mats["body"]):
            coords = [
                (x, y) if facing == "E" else (y - 1 / 64, x + 1 / 64)
                for x, y, z in points
            ]
            mesh.faces[i] = (
                points,
                key,
                [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in coords],
            )
    side_key = prefix + "teal_shell_return"
    side = Image.new("RGBA", (32, 10))
    for i in range(side.width):
        x = 9 + (i % 5) * 2
        for j in range(side.height):
            y = round(19.8 + x * 0.5 + j * 0.78)
            pixel = ref.getpixel((x, y))
            if pixel[3] < 255 or not pixel[1] > pixel[0] * 1.35:
                pixel = ref.getpixel((11, 33))
            assert pixel[3] == 255
            side.putpixel((i, j), pixel)
    images[side_key] = side
    for i, (points, mat, uv) in enumerate(mesh.faces):
        if mat not in {
            prefix + "finish_inferred_" + mats[k] for k in ("side", "dark_body")
        }:
            continue
        if max(z for _, _, z in points) == min(z for _, _, z in points):
            continue
        coords = [
            (x, y, z) if facing == "E" else (y - 1 / 64, x + 1 / 64, z)
            for x, y, z in points
        ]
        axis = (
            1
            if max(x for x, _, _ in coords) - min(x for x, _, _ in coords) < 1e-7
            else 0
        )
        low, high = (y0, y1) if axis else (x0, x1)
        mesh.faces[i] = (
            points,
            side_key,
            [
                ((q[axis] - low) / (high - low), (CASE_TOP - q[2]) / CASE_HEIGHT)
                for q in coords
            ],
        )
    # Clear the desk backboard and the cable leading to its control pad.
    dx, dy = (-0.045, 0.11) if facing == "S" else (0.11, -0.045)
    return mesh.transformed(0, dx=dx, dy=dy), pieces, palette


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = EXPECTED[name]
    if list(values) != spec["values"] or props.get("Facing") != spec["facing"]:
        raise ValueError(f"source packing/facing changed: {name}")
    expected_props = {
        "BlocksPlacement": "",
        "CustomName": "Dec",
        "Facing": spec["facing"],
        "GroupName": "Ro-Miku RM-T2",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "PickUpWeight": "20",
        "Surface": "34",
    }
    if props != expected_props:
        raise ValueError(f"source properties changed: {name}")
    if _source_hash(values, image) != spec["hash"]:
        raise ValueError(f"source canvas changed: {name}")
    mesh, pieces, palette = _scene(name, image, images)
    for label, part in pieces:
        _assert_closed_positive(part, f"serialized-component/{name}/{label}")
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}: {mesh.triangles()}")
    return mesh, (
        "Surface34 tabletop RM-T2: finite teal case, recessed open-cell side grille and backing, "
        "raised platter/annular black record with center hole and label, spindle, and ten supported keys; "
        f"source-sampled materials {sorted(palette)}"
    )
