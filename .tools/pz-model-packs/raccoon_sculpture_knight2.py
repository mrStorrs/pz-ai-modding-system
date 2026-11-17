"""Rearing cavalry sculpture built from shaped closed anatomical and armor lofts."""

import math, json, gzip, hashlib
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageEnhance, ImageFilter
from model_geometry import Mesh

NAMES = ("shisan_furniture_5_56", "shisan_furniture_5_57")
P = "sculpture_knight2_"


@lru_cache(maxsize=1)
def unified_body():
    return json.loads(
        gzip.decompress(
            (Path(__file__).parent / "assets" / "knight2-body.json.gz").read_bytes()
        )
    )


def stone_wear(canvas):
    luminance = canvas.convert("L")
    blur = luminance.filter(ImageFilter.GaussianBlur(1.2))
    fine = canvas.copy()
    for yy in range(canvas.height):
        for xx in range(canvas.width):
            detail = max(
                -16,
                min(
                    16, (luminance.getpixel((xx, yy)) - blur.getpixel((xx, yy))) * 0.65
                ),
            )
            fine.putpixel(
                (xx, yy),
                (round(231 + detail), round(228 + detail), round(216 + detail), 255),
            )
    return fine


def opaque_source(values, pixels, point):
    x, y = round(point[0]) - values[4], round(point[1]) - values[5]
    return (
        0 <= x < pixels.width
        and 0 <= y < pixels.height
        and pixels.getpixel((x, y))[3] >= 240
    )


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def textures(images, art):
    if P + "stone" in images:
        return
    v, im = art[NAMES[0]]
    c = Image.new("RGBA", (128, 256))
    c.paste(im, (v[4], v[5]))
    for k, b, sz in [
        ("cloth", (73, 84, 81, 96), (12, 18)),
        ("saddle", (85, 128, 94, 139), (14, 16)),
        ("stone", (32, 121, 39, 128), (14, 16)),
        ("base", (57, 223, 68, 230), (22, 14)),
    ]:
        crop = c.crop(b)
        assert crop.getchannel("A").getextrema()[0] > 200, (k, "source alpha")
        crop.putalpha(255)
        images[P + k] = (
            ImageEnhance.Brightness(crop)
            .enhance(
                1.08
                if k == "stone"
                else 1.20 if k == "cloth" else 1.12 if k == "saddle" else 1.0
            )
            .resize(sz)
        )
        if k == "cloth":
            images[P + k] = ImageEnhance.Contrast(images[P + k]).enhance(0.35)


def loft(m, sections, k, caps, n=10):
    # Cross-section frames stay in object space; all listed parts meet at their joint volumes.
    rows = []
    for i, (x, y, z, rx, rv) in enumerate(sections):
        before = sections[max(0, i - 1)]
        after = sections[min(len(sections) - 1, i + 1)]
        dy, dz = after[1] - before[1], after[2] - before[2]
        d = math.hypot(dy, dz)
        dy, dz = dy / d, dz / d
        rows.append(
            [
                (
                    x + rx * math.cos(a * math.tau / n),
                    y + dz * rv * math.sin(a * math.tau / n),
                    z - dy * rv * math.sin(a * math.tau / n),
                )
                for a in range(n)
            ]
        )
    m.face(rows[0][::-1], caps)
    m.face(rows[-1], caps)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            m.face(
                [a[i], a[q], b[q], b[i]],
                k,
                [
                    (i / n, j / (len(rows) - 1)),
                    ((i + 1) / n, j / (len(rows) - 1)),
                    ((i + 1) / n, (j + 1) / (len(rows) - 1)),
                    (i / n, (j + 1) / (len(rows) - 1)),
                ],
            )


def line(m, points, r, k, n=6):
    for a, b in zip(points, points[1:]):
        m.segment(a, b, r, k, n)


def whole(images, art):
    textures(images, art)
    cloth = P + "cloth"
    saddle = P + "saddle"
    stone = P + "stone"
    caps = mat(images, "stone_caps", (224, 220, 202))
    light = mat(images, "light_carving", (236, 232, 217))
    shadow = mat(images, "carved_shadows", (170, 168, 150))
    gold = mat(images, "base_edge", (153, 132, 85))
    m = Mesh()
    m.frustum(0, 0, 0, 0.43, 0.43, 0.035, gold, 40)
    m.frustum(0, 0, 0.035, 0.43, 0.408, 0.035, P + "base", 40)
    m.frustum(0, 0, 0.070, 0.408, 0.408, 0.045, light, 40)
    # Horse barrel, rising breast and long arched neck are shaped lofts rather than spheres.
    loft(
        m,
        [
            (0, -0.39, 0.99, 0.075, 0.14),
            (0, -0.27, 1.04, 0.22, 0.27),
            (0, -0.04, 1.13, 0.255, 0.31),
            (0, 0.18, 1.32, 0.22, 0.27),
            (0, 0.22, 1.55, 0.16, 0.20),
            (0, 0.30, 1.76, 0.145, 0.18),
            (0, 0.40, 1.92, 0.085, 0.10),
            (0, 0.50, 1.96, 0.10, 0.11),
            (0, 0.63, 1.88, 0.09, 0.10),
            (0, 0.77, 1.78, 0.075, 0.065),
            (0, 0.81, 1.75, 0.064, 0.055),
        ],
        stone,
        caps,
        16,
    )
    for s in (-1, 1):
        loft(
            m,
            [
                (s * 0.067, 0.40, 1.98, 0.033, 0.028),
                (s * 0.075, 0.37, 2.09, 0.025, 0.025),
                (s * 0.08, 0.35, 2.16, 0.004, 0.004),
            ],
            stone,
            caps,
            6,
        )
        m.ellipsoid(s * 0.087, 0.57, 1.945, 0.012, 0.018, 0.009, shadow, 8, 4)
        m.ellipsoid(s * 0.064, 0.78, 1.786, 0.008, 0.020, 0.009, shadow, 8, 4)
    line(
        m,
        [(-0.062, 0.80, 1.738), (0, 0.818, 1.726), (0.062, 0.80, 1.738)],
        0.004,
        shadow,
        5,
    )
    # Hind legs bear the figure on the stepped plinth; forelegs are lifted and bent.
    for s in (-1, 1):
        loft(
            m,
            [
                (s * 0.14, -0.26, 1.04, 0.115, 0.13),
                (s * 0.17, -0.36, 0.81, 0.072, 0.085),
                (s * 0.18, -0.39, 0.66, 0.055, 0.055),
                (s * 0.17, -0.13, 0.41, 0.045, 0.05),
                (s * 0.17, -0.04, 0.19, 0.043, 0.043),
            ],
            stone,
            caps,
            10,
        )
        loft(
            m,
            [
                (s * 0.17, -0.04, 0.20, 0.05, 0.05),
                (s * 0.17, 0.01, 0.145, 0.054, 0.075),
                (s * 0.17, 0.055, 0.135, 0.05, 0.07),
            ],
            stone,
            caps,
            8,
        )
        off = 0.09 if s > 0 else -0.09
        loft(
            m,
            [
                (s * 0.15, 0.19, 1.36, 0.088, 0.10),
                (s * 0.19, 0.37, 1.19 + off, 0.065, 0.075),
                (s * 0.21, 0.60, 1.41 + off, 0.055, 0.055),
                (s * 0.22, 0.75, 1.22 + off, 0.038, 0.045),
            ],
            stone,
            caps,
            8,
        )
        loft(
            m,
            [
                (s * 0.22, 0.73, 1.25 + off, 0.04, 0.05),
                (s * 0.22, 0.81, 1.19 + off, 0.05, 0.065),
                (s * 0.22, 0.84, 1.17 + off, 0.046, 0.055),
            ],
            stone,
            caps,
            8,
        )
    loft(
        m,
        [
            (0, -0.38, 1.10, 0.065, 0.06),
            (0, -0.54, 0.97, 0.07, 0.07),
            (0, -0.59, 0.75, 0.06, 0.05),
            (0, -0.57, 0.51, 0.045, 0.045),
            (0, -0.46, 0.39, 0.022, 0.025),
        ],
        stone,
        caps,
        8,
    )
    # Mane ridges and harness follow the neck and body rather than floating tangent artwork.
    for i in range(8):
        z = 1.48 + i * 0.07
        y = 0.17 + (z - 1.48) * 0.35
        line(
            m,
            [(-0.10, y, z), (-0.02, y - 0.04, z + 0.035), (0.10, y, z)],
            0.009,
            light,
            5,
        )
    for s in (-1, 1):
        line(
            m,
            [(s * 0.083, 0.76, 1.82), (s * 0.11, 0.64, 1.92), (s * 0.08, 0.42, 2.01)],
            0.005,
            shadow,
            5,
        )
    # Saddle blanket and scalloped armor rim sit around the horse's waist.
    loft(
        m,
        [
            (0, -0.28, 1.34, 0.17, 0.06),
            (0, -0.04, 1.44, 0.24, 0.07),
            (0, 0.14, 1.43, 0.15, 0.05),
        ],
        light,
        caps,
        10,
    )
    for s in (-1, 1):
        line(
            m,
            [
                (s * 0.195, -0.29, 1.12),
                (s * 0.235, -0.11, 1.16),
                (s * 0.22, 0.10, 1.23),
            ],
            0.012,
            light,
            6,
        )
        for i in range(6):
            y = -0.29 + i * 0.07
            line(m, [(s * 0.20, y, 1.16), (s * 0.22, y, 1.06)], 0.009, light, 5)
    # Rider coat/armor torso and skirt are connected at waist/chest.
    loft(
        m,
        [
            (0, -0.10, 1.40, 0.19, 0.14),
            (0, -0.10, 1.52, 0.17, 0.13),
            (0, -0.10, 1.72, 0.17, 0.14),
            (0, -0.11, 1.91, 0.20, 0.12),
            (0, -0.10, 1.99, 0.12, 0.09),
        ],
        stone,
        caps,
        12,
    )
    loft(
        m,
        [
            (0, -0.10, 1.40, 0.235, 0.19),
            (0, -0.10, 1.48, 0.22, 0.17),
            (0, -0.10, 1.57, 0.17, 0.13),
        ],
        stone,
        caps,
        12,
    )
    loft(
        m,
        [
            (0, -0.10, 1.96, 0.07, 0.06),
            (0, -0.10, 2.09, 0.075, 0.07),
            (0, -0.08, 2.18, 0.07, 0.07),
        ],
        stone,
        caps,
        10,
    )
    loft(
        m,
        [
            (0, -0.035, 2.075, 0.065, 0.05),
            (0, 0.008, 2.10, 0.023, 0.025),
            (0, 0.025, 2.09, 0.015, 0.012),
        ],
        light,
        caps,
        8,
    )
    line(m, [(-0.05, -0.008, 2.115), (0.05, -0.008, 2.115)], 0.004, shadow, 5)
    # The shaded face beneath the source hat includes a carved beard and eyes.
    m.ellipsoid(0, -0.018, 2.06, 0.053, 0.026, 0.055, shadow, 10, 4)
    for sign in (-1, 1):
        m.ellipsoid(sign * 0.031, -0.026, 2.125, 0.009, 0.005, 0.004, shadow, 6, 3)
    line(
        m,
        [(-0.038, 0.004, 2.093), (0, 0.016, 2.098), (0.038, 0.004, 2.093)],
        0.004,
        shadow,
        5,
    )
    # Wide brim and low rounded helmet crown match the source headgear.
    m.frustum(0, -0.10, 2.18, 0.19, 0.19, 0.022, light, 24)
    m.frustum(0, -0.10, 2.202, 0.125, 0.09, 0.075, stone, 20)
    m.frustum(0, -0.10, 2.277, 0.09, 0.035, 0.05, stone, 20)
    for s in (-1, 1):
        loft(
            m,
            [
                (s * 0.15, -0.10, 1.49, 0.07, 0.09),
                (s * 0.25, 0.05, 1.28, 0.065, 0.085),
                (s * 0.29, 0.08, 1.10, 0.055, 0.065),
                (s * 0.26, 0.10, 0.84, 0.04, 0.05),
            ],
            stone,
            caps,
            8,
        )
        loft(
            m,
            [
                (s * 0.26, 0.10, 0.86, 0.05, 0.05),
                (s * 0.26, 0.16, 0.78, 0.06, 0.09),
                (s * 0.26, 0.25, 0.77, 0.055, 0.065),
            ],
            stone,
            caps,
            8,
        )
        line(
            m,
            [
                (s * 0.29, 0.03, 0.95),
                (s * 0.31, 0.03, 0.78),
                (s * 0.31, 0.23, 0.75),
                (s * 0.29, 0.23, 0.89),
            ],
            0.007,
            shadow,
            5,
        )
    loft(
        m,
        [
            (-0.17, -0.10, 1.92, 0.085, 0.09),
            (-0.31, -0.04, 1.77, 0.075, 0.08),
            (-0.34, 0.08, 1.62, 0.06, 0.065),
            (-0.29, 0.28, 1.60, 0.045, 0.05),
        ],
        stone,
        caps,
        8,
    )
    loft(
        m,
        [
            (0.17, -0.10, 1.92, 0.08, 0.08),
            (0.30, -0.06, 1.78, 0.07, 0.075),
            (0.24, 0.12, 1.81, 0.045, 0.045),
        ],
        stone,
        caps,
        8,
    )
    # Fluted coat ridges and crossed chest straps are shallow attached relief.
    for x in (-0.12, -0.06, 0, 0.06, 0.12):
        line(
            m,
            [(x, 0.023, 1.55), (x * 0.9, 0.045, 1.74), (x * 0.8, 0.005, 1.94)],
            0.006,
            light,
            5,
        )
    line(m, [(-0.13, 0.02, 1.95), (0.13, 0.045, 1.59)], 0.009, shadow, 5)
    # Both source facings show puffed pleated sleeves around the shoulders.
    for sign in (-1, 1):
        first = len(m.faces)
        m.ellipsoid(sign * 0.225, -0.07, 1.87, 0.145, 0.13, 0.18, cloth, 12, 6)
        for index in range(first, len(m.faces)):
            ps, key, uv = m.faces[index]
            m.faces[index] = (
                ps,
                key,
                [
                    ((x - sign * 0.225 + 0.145) / 0.290, (2.05 - z) / 0.36)
                    for x, y, z in ps
                ],
            )
        for j in range(6):
            angle = math.tau * j / 6
            points = []
            for q in range(5):
                phi = 0.28 + (math.pi - 0.56) * q / 4
                points.append(
                    (
                        sign * 0.225 + 0.147 * math.sin(phi) * math.cos(angle),
                        -0.07 + 0.132 * math.sin(phi) * math.sin(angle),
                        1.87 + 0.182 * math.cos(phi),
                    )
                )
            line(m, points, 0.003, light, 5)
    # Curved saber and reins remain readable finite sculpture details.
    line(
        m,
        [
            (-0.30, 0.28, 1.60),
            (-0.19, 0.32, 1.61),
            (0.02, 0.36, 1.64),
            (0.23, 0.37, 1.69),
            (0.36, 0.36, 1.73),
        ],
        0.009,
        light,
        6,
    )
    line(m, [(-0.30, 0.28, 1.565), (-0.29, 0.28, 1.635)], 0.009, shadow, 6)
    for s in (-1, 1):
        line(
            m,
            [(s * 0.07, 0.74, 1.84), (s * 0.14, 0.52, 1.72), (-0.28, 0.28, 1.61)],
            0.0045,
            shadow,
            5,
        )
    data = unified_body()
    if (
        hashlib.sha256(json.dumps(m.faces, separators=(",", ":")).encode()).hexdigest()
        != data["source_geometry_sha256"]
    ):
        raise ValueError(
            "Knight2 procedural source changed; regenerate its unified body"
        )
    removed = set(data["source_face_indices"])
    m.faces = [face for i, face in enumerate(m.faces) if i not in removed]
    m.face_normals.clear()
    calibrate = lambda p: (p[0] - 0.06, p[1] - 0.18, 0.115 + 0.92 * (p[2] - 0.115))
    m.faces = [
        ([(calibrate(p) if index >= 126 else p) for p in ps], key, uv)
        for index, (ps, key, uv) in enumerate(m.faces)
    ]
    observed = {}
    source_maps = {}
    for facing, source in zip(("S", "E"), NAMES):
        values, pixels = art[source]
        source_maps[facing] = (values, pixels)
        key = P + "observed_" + facing
        if key not in images:
            canvas = Image.new("RGBA", (128, 256))
            canvas.paste(pixels, (values[4], values[5]))
            images[key] = stone_wear(canvas)
        observed[facing] = key
    for face in data["faces"]:
        points = [calibrate(data["vertices"][i]) for i in face]
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(v * v for v in normal))
        normal = [v / length for v in normal]
        scores = {
            "S": sum(n * v for n, v in zip(normal, (0.6124, 0.6124, 0.5))),
            "E": sum(n * v for n, v in zip(normal, (-0.6124, 0.6124, 0.5))),
        }
        facing = max(scores, key=scores.get)
        coords = []
        for x, y, z in points:
            if facing == "E":
                x, y = y, -x
            coords.append((64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z))
        coords.append(tuple(sum(p[j] for p in coords) / 3 for j in (0, 1)))
        key = observed[facing]
        canvas = images[key]
        valid = scores[facing] > 0.15 and all(
            0 <= x <= 127
            and 0 <= y <= 255
            and opaque_source(*source_maps[facing], (x, y))
            for x, y in coords
        )
        if valid:
            m.face(points, key, [(x / 127, y / 255) for x, y in coords[:3]])
        else:
            m.face(points, stone, [(x / 1.4 + 0.5, y / 2 + 0.5) for x, y, z in points])
    m.smooth({stone, light, cloth, saddle, *observed.values()})
    for i, (ps, _, _) in enumerate(m.faces):
        if len(ps) > 4:
            m.face_normals.pop(i, None)
    # Preserve sharp concave creases when smoothing would point through a triangle.
    for index, normals in list(m.face_normals.items()):
        ps = m.faces[index][0]
        if len(ps) != 3:
            continue
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        normal = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(v * v for v in normal))
        normal = tuple(v / length for v in normal)
        m.face_normals[index] = [
            normal if sum(n[j] * normal[j] for j in range(3)) < 0.05 else n
            for n in normals
        ]
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Both original sculpture facings required")
    m = whole(images, source_art)
    capkey = P + "plinth_top_" + props["Facing"]
    if capkey not in images:
        v, im = source_art[name]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        patch = c.crop((57, 215, 68, 222))
        assert patch.getchannel("A").getextrema()[0] >= 240
        patch.putalpha(255)
        images[capkey] = patch
    ps, _, _ = m.faces[85]
    m.faces[85] = (ps, capkey, [(x / 0.816 + 0.5, y / 0.816 + 0.5) for x, y, z in ps])
    m.face_normals.pop(85, None)
    if props.get("Facing") == "E":
        m = m.transformed(270)
    return (
        m,
        "Pale rearing cavalry sculpture with shaped horse/rider, wide-brim helmet, pleated sleeves, saber and stepped circular plinth",
    )
