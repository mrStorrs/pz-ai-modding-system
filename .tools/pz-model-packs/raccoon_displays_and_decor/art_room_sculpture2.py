"""Finite source-fitted standing saint statue for the Art Room."""

import math

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

NAMES = {"shisan_rpd7_24", "shisan_rpd7_25"}
PREFIX = "art_room_sculpture2_"
SIDES = 24


def _connect(mesh, rows, material):
    for lower, upper in zip(rows, rows[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            mesh.face(
                [lower[i], lower[j], upper[j], upper[i]],
                material,
                [(0, 0), (1, 0), (1, 1), (0, 1)],
            )
    for row, reverse in ((rows[0], True), (rows[-1], False)):
        center = tuple(sum(point[k] for point in row) / len(row) for k in range(3))
        for i in range(len(row)):
            points = [center, row[i], row[(i + 1) % len(row)]]
            if reverse:
                points.reverse()
            mesh.face(points, material)


def _loft(mesh, sections, material, sides=SIDES, folds=0.0, hem=0.0):
    rows = []
    for ring_index, (z, cx, cy, rx, ry) in enumerate(sections):
        rows.append(
            [
                (
                    cx
                    + (
                        rx
                        + folds
                        * (0.55 * math.cos(9 * a + 0.3) + 0.3 * math.cos(15 * a))
                    )
                    * math.cos(a),
                    cy
                    + (
                        ry
                        + folds
                        * (0.55 * math.cos(9 * a + 0.3) + 0.3 * math.cos(15 * a))
                    )
                    * math.sin(a),
                    z
                    + hem
                    * math.cos(7 * a + 0.6)
                    * (1 if ring_index == 0 else 0.25 if ring_index == 1 else 0),
                )
                for a in (i * math.tau / sides for i in range(sides))
            ]
        )
    _connect(mesh, rows, material)


def _sweep(mesh, sections, material, sides=12):
    rows = []
    previous_u = None
    for index, (center, rx, ry) in enumerate(sections):
        before = sections[max(0, index - 1)][0]
        after = sections[min(len(sections) - 1, index + 1)][0]
        axis = [after[k] - before[k] for k in range(3)]
        length = math.sqrt(sum(value * value for value in axis))
        if length < 1e-8:
            raise ValueError("Sculpture sweep contains coincident sections")
        axis = [value / length for value in axis]
        if previous_u is None:
            reference = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
            u = [
                axis[1] * reference[2] - axis[2] * reference[1],
                axis[2] * reference[0] - axis[0] * reference[2],
                axis[0] * reference[1] - axis[1] * reference[0],
            ]
        else:
            dot = sum(previous_u[k] * axis[k] for k in range(3))
            u = [previous_u[k] - dot * axis[k] for k in range(3)]
        length = math.sqrt(sum(value * value for value in u))
        u = [value / length for value in u]
        v = [
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        ]
        previous_u = u
        rows.append(
            [
                tuple(
                    center[k]
                    + rx * math.cos(i * math.tau / sides) * u[k]
                    + ry * math.sin(i * math.tau / sides) * v[k]
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    _connect(mesh, rows, material)


def _ellipsoid(mesh, center, radii, material, sides=16, rings=8):
    mesh.ellipsoid(*center, *radii, material, sides=sides, rings=rings)


def _robe_ridges(mesh, center):
    cx, cy = center
    profile = (
        (0.52, 0.29, 0.275),
        (0.67, 0.285, 0.245),
        (0.90, 0.245, 0.205),
        (1.16, 0.205, 0.17),
        (1.40, 0.17, 0.145),
    )
    for angle in (3.55, 4.35, 5.15, 5.95):
        path = []
        for z, rx, ry in profile:
            path.append(
                (
                    (
                        cx + (rx + 0.008) * math.cos(angle),
                        cy + (ry + 0.008) * math.sin(angle),
                        z,
                    ),
                    0.012,
                    0.011,
                )
            )
        _sweep(mesh, path, "form", sides=8)


def _base(mesh, center, material="base"):
    cx, cy = center
    # A chamfered square stone block with a raised top lip.
    outline = [
        (-0.315, -0.365),
        (0.315, -0.365),
        (0.365, -0.315),
        (0.365, 0.315),
        (0.315, 0.365),
        (-0.315, 0.365),
        (-0.365, 0.315),
        (-0.365, -0.315),
    ]
    rows = []
    for z, scale in (
        (0.0, 0.94),
        (0.025, 1.0),
        (0.225, 1.0),
        (0.265, 1.0),
        (0.295, 0.91),
    ):
        rows.append([(cx + x * scale, cy + y * scale, z) for x, y in outline])
    _connect(mesh, rows, material)


def _figure(center):
    cx, cy = center
    mesh = Mesh()
    _base(mesh, center)

    # Sandaled-looking carved feet emerge beneath the heavy ankle-length robe.
    _ellipsoid(mesh, (cx - 0.135, cy + 0.105, 0.335), (0.095, 0.155, 0.052), "form")
    _ellipsoid(mesh, (cx + 0.115, cy + 0.125, 0.338), (0.092, 0.16, 0.052), "form")
    _sweep(
        mesh,
        [
            ((cx - 0.13, cy - 0.015, 0.40), 0.055, 0.060),
            ((cx - 0.135, cy + 0.03, 0.49), 0.060, 0.065),
        ],
        "form",
        12,
    )
    _sweep(
        mesh,
        [
            ((cx + 0.12, cy - 0.01, 0.40), 0.055, 0.060),
            ((cx + 0.115, cy + 0.03, 0.49), 0.060, 0.065),
        ],
        "form",
        12,
    )

    # The pleated lower robe flares from the belt and rests around the feet.
    _loft(
        mesh,
        [
            (0.42, cx, cy - 0.005, 0.255, 0.245),
            (0.50, cx, cy - 0.005, 0.290, 0.275),
            (0.67, cx, cy - 0.005, 0.285, 0.245),
            (0.90, cx + 0.01, cy, 0.245, 0.205),
            (1.16, cx + 0.015, cy - 0.005, 0.205, 0.17),
            (1.40, cx + 0.01, cy - 0.01, 0.17, 0.145),
            (1.52, cx, cy - 0.01, 0.15, 0.13),
        ],
        "form",
        folds=0.022,
        hem=0.022,
    )
    _robe_ridges(mesh, center)

    # A diagonal overfold and hanging mantle give the source's layered robe silhouette.
    _sweep(
        mesh,
        [
            ((cx - 0.18, cy + 0.12, 1.49), 0.060, 0.042),
            ((cx - 0.08, cy + 0.17, 1.36), 0.056, 0.036),
            ((cx + 0.08, cy + 0.19, 1.22), 0.050, 0.032),
            ((cx + 0.18, cy + 0.16, 1.07), 0.043, 0.028),
        ],
        "form",
        14,
    )

    # Tapered tunic and shoulder mass, with shallow carved folds in the contour.
    _loft(
        mesh,
        [
            (1.28, cx, cy, 0.17, 0.145),
            (1.42, cx, cy, 0.18, 0.145),
            (1.58, cx, cy, 0.205, 0.16),
            (1.75, cx, cy + 0.005, 0.275, 0.18),
            (1.88, cx, cy + 0.005, 0.285, 0.17),
            (1.96, cx, cy, 0.225, 0.145),
        ],
        "form",
        folds=0.012,
    )

    # Broad cloak over the right shoulder and elbow, tapering into a side-hanging hem.
    _sweep(
        mesh,
        [
            ((cx + 0.205, cy + 0.02, 1.87), 0.145, 0.135),
            ((cx + 0.29, cy + 0.025, 1.75), 0.145, 0.12),
            ((cx + 0.32, cy + 0.025, 1.56), 0.125, 0.105),
            ((cx + 0.32, cy + 0.02, 1.38), 0.115, 0.09),
            ((cx + 0.29, cy + 0.015, 1.10), 0.10, 0.07),
            ((cx + 0.25, cy, 0.80), 0.08, 0.05),
        ],
        "form",
        16,
    )

    # Raised sleeve bends to the staff; the opposite forearm folds across the waist.
    _sweep(
        mesh,
        [
            ((cx - 0.21, cy + 0.015, 1.82), 0.10, 0.10),
            ((cx - 0.32, cy + 0.03, 1.91), 0.095, 0.09),
            ((cx - 0.36, cy + 0.06, 2.00), 0.070, 0.065),
            ((cx - 0.35, cy + 0.025, 2.08), 0.055, 0.050),
        ],
        "form",
        14,
    )
    _sweep(
        mesh,
        [
            ((cx + 0.22, cy + 0.02, 1.78), 0.12, 0.11),
            ((cx + 0.30, cy + 0.07, 1.60), 0.105, 0.095),
            ((cx + 0.20, cy + 0.17, 1.48), 0.075, 0.068),
            ((cx + 0.05, cy + 0.205, 1.43), 0.060, 0.052),
        ],
        "form",
        14,
    )

    # Neck, bowed head, brow/nose and beard are modeled as finite carved masses.
    _sweep(
        mesh,
        [((cx, cy, 1.89), 0.105, 0.095), ((cx, cy + 0.006, 2.04), 0.095, 0.085)],
        "form",
        16,
    )
    _ellipsoid(
        mesh, (cx + 0.005, cy + 0.015, 2.22), (0.145, 0.145, 0.205), "form", 20, 10
    )
    _loft(
        mesh,
        [
            (2.025, cx + 0.005, cy + 0.125, 0.095, 0.075),
            (2.08, cx + 0.005, cy + 0.145, 0.118, 0.082),
            (2.16, cx + 0.01, cy + 0.11, 0.118, 0.075),
            (2.25, cx + 0.008, cy + 0.08, 0.085, 0.065),
        ],
        "form",
        sides=12,
        folds=0.006,
    )
    _sweep(
        mesh,
        [
            ((cx + 0.005, cy + 0.135, 2.30), 0.032, 0.05),
            ((cx + 0.01, cy + 0.22, 2.22), 0.028, 0.035),
            ((cx + 0.01, cy + 0.20, 2.15), 0.014, 0.018),
        ],
        "form",
        10,
    )
    _sweep(
        mesh,
        [
            ((cx + 0.005, cy + 0.12, 2.20), 0.022, 0.025),
            ((cx + 0.005, cy + 0.16, 2.06), 0.038, 0.03),
            ((cx + 0.005, cy + 0.17, 1.99), 0.012, 0.012),
        ],
        "form",
        12,
    )

    # The hand grips a slender staff planted on the pedestal, rather than floating beside it.
    staff_x, staff_y = cx - 0.36, cy - 0.005
    _sweep(
        mesh,
        [
            ((staff_x, staff_y, 0.285), 0.032, 0.032),
            ((staff_x, staff_y, 1.8), 0.029, 0.029),
            ((staff_x, staff_y, 2.24), 0.032, 0.032),
        ],
        "form",
        12,
    )
    _loft(
        mesh,
        [
            (2.18, staff_x, staff_y, 0.018, 0.020),
            (2.22, staff_x, staff_y, 0.040, 0.036),
            (2.33, staff_x, staff_y, 0.042, 0.037),
            (2.40, staff_x, staff_y, 0.030, 0.031),
            (2.43, staff_x, staff_y, 0.015, 0.018),
        ],
        "form",
        sides=12,
        folds=0.002,
    )
    _ellipsoid(
        mesh,
        (staff_x + 0.005, staff_y + 0.018, 2.065),
        (0.047, 0.050, 0.045),
        "form",
        12,
        6,
    )
    for z in (2.04, 2.075, 2.11):
        mesh.segment(
            (staff_x - 0.035, staff_y + 0.075, z),
            (staff_x + 0.035, staff_y + 0.068, z - 0.006),
            0.012,
            "form",
            sides=8,
        )

    # The second hand rests across the belly, with separate shallow fingers on the drape.
    _ellipsoid(
        mesh, (cx + 0.035, cy + 0.235, 1.43), (0.085, 0.052, 0.045), "form", 12, 6
    )
    for index in range(4):
        z = 1.455 - index * 0.019
        mesh.segment(
            (cx + 0.01, cy + 0.274, z),
            (cx - 0.09, cy + 0.265, z - 0.01),
            0.010,
            "form",
            sides=7,
        )

    # Two small carved ears and a brow ridge keep the face readable at the source scale.
    for side in (-1, 1):
        _ellipsoid(
            mesh,
            (cx + side * 0.143, cy + 0.018, 2.23),
            (0.025, 0.045, 0.062),
            "form",
            10,
            6,
        )
        _sweep(
            mesh,
            [
                ((cx + side * 0.055, cy + 0.137, 2.285), 0.014, 0.016),
                ((cx + side * 0.018, cy + 0.164, 2.29), 0.012, 0.014),
                ((cx - side * 0.016, cy + 0.165, 2.28), 0.009, 0.012),
            ],
            "form",
            8,
        )

    mesh.smooth({"form"})
    return mesh


def _opaque_sample(image, region):
    x0, y0, x1, y1 = region
    pixels = [
        p[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if (p := image.getpixel((x, y)))[3] > 240
    ]
    if not pixels:
        raise ValueError("Sculpture finish sample crossed transparent source art")
    return tuple(
        sorted(channel[i] for channel in pixels)[len(pixels) // 2] for i in range(3)
    )


def _source_texture(images, name, values, source):
    key = PREFIX + name + "_projected_source"
    if key not in images:
        neutral = _opaque_sample(
            source,
            (
                source.width // 3,
                source.height // 3,
                source.width * 2 // 3,
                source.height * 2 // 3,
            ),
        )
        canvas = Image.new("RGBA", (128, 256), neutral + (255,))
        canvas.alpha_composite(source, (values[4], values[5]))
        images[key] = canvas
    return key


def _back_texture(images, name, source, base):
    key = PREFIX + name + ("_base_back" if base else "_stone_back")
    if key not in images:
        if base:
            region = (0, source.height * 3 // 4, source.width, source.height)
        else:
            region = (
                source.width // 5,
                source.height // 5,
                source.width * 4 // 5,
                source.height * 4 // 5,
            )
        rgb = _opaque_sample(source, region)
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n) if length else (0, 0, 0)


def _projected_finish(mesh, name, values, images, source):
    front = _source_texture(images, name, values, source)
    stone = _back_texture(images, name, source, False)
    base = _back_texture(images, name, source, True)
    camera = (math.sqrt(0.5), math.sqrt(0.5))
    out = Mesh()
    for points, material, uv in mesh.faces:
        normal = _normal(points)
        face_type = "base" if material == "base" else "stone"
        projected = (normal[0] * camera[0] + normal[1] * camera[1] > 0.10) or normal[
            2
        ] > 0.72
        key = front if projected else (base if face_type == "base" else stone)
        texcoords = [
            (
                min(127.5, max(0.0, 64 + 64 * (x - y))) / 128,
                min(255.5, max(0.0, 224 + 32 * (x + y) - 78.383666 * z)) / 256,
            )
            for x, y, z in points
        ]
        out.face(points, key, texcoords, mesh.face_normals.get(len(out.faces)))
    out.smooth({front, stone, base})
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Both original Art Room sculpture facings are required")
    mesh = _figure((0.015, -0.175))
    mesh = orient(mesh, props)
    values, source = source_art[name]
    mesh = _projected_finish(mesh, name, values, images, source)
    description = "Pale carved bearded figure in layered robe gripping a vertical staff on a square stone plinth"
    return mesh, description
