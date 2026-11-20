"""Small robed tabletop figure, reaching arm and beveled square plinth."""

import math

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

NAME = "shisan_rpd7_27"
PREFIX = "art_room_sculpture4_"
SIDES = 20


def _connect(mesh, rows, material):
    for lower, upper in zip(rows, rows[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    for row, reverse in ((rows[0], True), (rows[-1], False)):
        center = tuple(sum(point[k] for point in row) / len(row) for k in range(3))
        for i in range(len(row)):
            face = [center, row[i], row[(i + 1) % len(row)]]
            if reverse:
                face.reverse()
            mesh.face(face, material)


def _loft(mesh, sections, material, sides=SIDES, folds=0.0, hem=0.0):
    rows = []
    for ring_index, (z, cx, cy, rx, ry) in enumerate(sections):
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            wave = math.cos(7 * a + 0.25) + 0.35 * math.cos(13 * a - 0.4)
            row.append(
                (
                    cx + (rx + folds * wave) * math.cos(a),
                    cy + (ry + folds * wave) * math.sin(a),
                    z
                    + hem
                    * math.cos(5 * a + 0.5)
                    * (1 if ring_index == 0 else 0.25 if ring_index == 1 else 0),
                )
            )
        rows.append(row)
    _connect(mesh, rows, material)


def _sweep(mesh, sections, material, sides=10):
    rows = []
    prior_u = None
    for index, (center, rx, ry) in enumerate(sections):
        before = sections[max(0, index - 1)][0]
        after = sections[min(len(sections) - 1, index + 1)][0]
        axis = [after[k] - before[k] for k in range(3)]
        length = math.sqrt(sum(value * value for value in axis))
        if length < 1e-8:
            raise ValueError("Sculpture sweep contains coincident points")
        axis = [value / length for value in axis]
        if prior_u is None:
            reference = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
            u = [
                axis[1] * reference[2] - axis[2] * reference[1],
                axis[2] * reference[0] - axis[0] * reference[2],
                axis[0] * reference[1] - axis[1] * reference[0],
            ]
        else:
            dot = sum(prior_u[k] * axis[k] for k in range(3))
            u = [prior_u[k] - dot * axis[k] for k in range(3)]
        length = math.sqrt(sum(value * value for value in u))
        u = [value / length for value in u]
        v = [
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        ]
        prior_u = u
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


def _ellipsoid(mesh, center, radii, material, sides=12, rings=6):
    mesh.ellipsoid(*center, *radii, material, sides=sides, rings=rings)


def _base(mesh, cx, cy):
    outline = [
        (-0.137, -0.15),
        (0.137, -0.15),
        (0.15, -0.137),
        (0.15, 0.137),
        (0.137, 0.15),
        (-0.137, 0.15),
        (-0.15, 0.137),
        (-0.15, -0.137),
    ]
    rows = []
    for z, scale in ((0.0, 0.96), (0.015, 1.0), (0.080, 1.0), (0.115, 0.91)):
        rows.append([(cx + x * scale, cy + y * scale, z) for x, y in outline])
    _connect(mesh, rows, "base")


def _statue():
    # The source silhouette is centered horizontally but sits low in its tile art.
    cx = cy = 0.195
    mesh = Mesh()
    _base(mesh, cx, cy)

    # Long robe and shoulder mantle are overlapping, closed sculpted forms.
    _loft(
        mesh,
        [
            (0.115, cx, cy, 0.105, 0.100),
            (0.15, cx, cy, 0.122, 0.115),
            (0.24, cx - 0.005, cy - 0.002, 0.116, 0.102),
            (0.34, cx - 0.005, cy, 0.092, 0.078),
            (0.43, cx, cy + 0.005, 0.080, 0.070),
        ],
        "form",
        folds=0.010,
        hem=0.008,
    )
    _loft(
        mesh,
        [
            (0.34, cx - 0.005, cy - 0.006, 0.082, 0.070),
            (0.40, cx - 0.005, cy - 0.005, 0.108, 0.078),
            (0.48, cx, cy - 0.004, 0.112, 0.079),
            (0.54, cx, cy, 0.070, 0.062),
        ],
        "form",
        folds=0.006,
    )

    # Mantle ridges fall over the left/rear side, keeping the small figure volumetric.
    _sweep(
        mesh,
        [
            ((cx - 0.075, cy - 0.025, 0.48), 0.035, 0.032),
            ((cx - 0.11, cy - 0.03, 0.39), 0.034, 0.027),
            ((cx - 0.11, cy - 0.025, 0.26), 0.027, 0.020),
            ((cx - 0.09, cy - 0.01, 0.16), 0.018, 0.015),
        ],
        "form",
        10,
    )

    # Left arm rests against the robe; the right arm reaches outward at chest height.
    _sweep(
        mesh,
        [
            ((cx - 0.072, cy + 0.015, 0.49), 0.038, 0.036),
            ((cx - 0.12, cy + 0.025, 0.42), 0.035, 0.031),
            ((cx - 0.12, cy + 0.035, 0.30), 0.026, 0.024),
            ((cx - 0.10, cy + 0.045, 0.22), 0.018, 0.018),
        ],
        "form",
        10,
    )
    _sweep(
        mesh,
        [
            ((cx + 0.075, cy + 0.005, 0.53), 0.043, 0.041),
            ((cx + 0.16, cy + 0.012, 0.55), 0.039, 0.036),
            ((cx + 0.24, cy + 0.020, 0.54), 0.031, 0.029),
            ((cx + 0.285, cy + 0.025, 0.53), 0.024, 0.024),
        ],
        "form",
        12,
    )
    _ellipsoid(
        mesh, (cx + 0.286, cy + 0.03, 0.53), (0.037, 0.031, 0.024), "form", 12, 6
    )

    # Bare head and neck rise above the cowl; shallow nose and beard relief follow the pose.
    _sweep(
        mesh,
        [((cx, cy, 0.51), 0.026, 0.026), ((cx, cy + 0.002, 0.575), 0.029, 0.029)],
        "form",
        12,
    )
    _ellipsoid(
        mesh, (cx + 0.005, cy + 0.008, 0.645), (0.050, 0.054, 0.072), "form", 16, 8
    )
    _loft(
        mesh,
        [
            (0.565, cx + 0.005, cy + 0.047, 0.030, 0.028),
            (0.595, cx + 0.005, cy + 0.050, 0.043, 0.034),
            (0.635, cx + 0.005, cy + 0.035, 0.039, 0.032),
        ],
        "form",
        sides=12,
    )
    _sweep(
        mesh,
        [
            ((cx + 0.008, cy + 0.045, 0.674), 0.010, 0.015),
            ((cx + 0.020, cy + 0.068, 0.655), 0.009, 0.011),
            ((cx + 0.022, cy + 0.064, 0.642), 0.005, 0.006),
        ],
        "form",
        8,
    )
    _ellipsoid(
        mesh, (cx + 0.005, cy + 0.005, 0.711), (0.034, 0.039, 0.014), "form", 12, 6
    )

    mesh.smooth({"form"})
    return mesh


def _sample(image, region):
    x0, y0, x1, y1 = region
    pixels = [
        p[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if (p := image.getpixel((x, y)))[3] > 240
    ]
    if not pixels:
        raise ValueError("Sculpture material sample crosses transparent source")
    return tuple(
        sorted(pixel[i] for pixel in pixels)[len(pixels) // 2] for i in range(3)
    )


def _textures(images, values, source):
    source_key = PREFIX + "projected_source"
    if source_key not in images:
        neutral = _sample(source, (4, 8, source.width - 4, source.height - 8))
        canvas = Image.new("RGBA", (128, 256), neutral + (255,))
        canvas.alpha_composite(source, (values[4], values[5]))
        images[source_key] = canvas
    stone_key = PREFIX + "side_stone"
    if stone_key not in images:
        images[stone_key] = Image.new(
            "RGBA",
            (16, 16),
            _sample(source, (4, 7, source.width - 4, source.height - 8)) + (255,),
        )
    base_key = PREFIX + "base_stone"
    if base_key not in images:
        images[base_key] = Image.new(
            "RGBA",
            (16, 16),
            _sample(source, (0, source.height * 2 // 3, source.width, source.height))
            + (255,),
        )
    return source_key, stone_key, base_key


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(value * value for value in n))
    return tuple(value / length for value in n) if length else (0.0, 0.0, 0.0)


def _finish(mesh, images, values, source):
    front, stone, base = _textures(images, values, source)
    output = Mesh()
    camera = (math.sqrt(0.5), math.sqrt(0.5))
    for points, material, _ in mesh.faces:
        normal = _normal(points)
        visible_from_source = (
            normal[0] * camera[0] + normal[1] * camera[1] > 0.10 or normal[2] > 0.72
        )
        key = front if visible_from_source else base if material == "base" else stone
        uv = [
            (
                min(127.5, max(0.0, 64 + 64 * (x - y))) / 128,
                min(255.5, max(0.0, 224 + 32 * (x + y) - 78.383666 * z)) / 256,
            )
            for x, y, z in points
        ]
        output.face(points, key, uv)
    output.smooth({front, stone, base})
    return output


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Art Room sculpture4 needs its audited source art")
    values, source = source_art[name]
    mesh = orient(_statue(), props)
    mesh = _finish(mesh, images, values, source)
    return (
        mesh,
        "Warm stone robed tabletop figurine standing on a square plinth with one arm reaching outward",
    )
