"""Open black/gold pendant shade with linked suspension and curled metal ornaments."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_106"}
P = "luxury_pendant3_"
CEILING = 2.5
RADIUS_SCALE = 0.96


def finishes(images, values, image):
    if P + "black" not in images:
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(image, (values[4], values[5]))
        black = canvas.crop((53, 68, 64, 73))
        if black.getextrema()[3][0] < 230:
            raise ValueError("Pendant black finish intersects source transparency")
        black.putalpha(255)
        images[P + "black"] = black.resize((16, 8))
        gold = []
        for r, g, b, a in image.getdata():
            if a > 230 and r > 95 and g > r * 0.62 and b < g * 0.80:
                gold.append((r, g, b))
        rgb = tuple(round(sum(c[i] for c in gold) / len(gold)) for i in range(3))
        for name, color in (
            ("gold", rgb),
            ("gold_dark", tuple(round(v * 0.74) for v in rgb)),
            ("gold_light", tuple(min(255, round(v * 1.18)) for v in rgb)),
            ("inner", (10, 8, 5)),
            ("copper", (116, 76, 25)),
        ):
            images[P + name] = Image.new("RGBA", (8, 8), color + (255,))
    return {
        k: P + k
        for k in ("black", "gold", "gold_dark", "gold_light", "inner", "copper")
    }


def lathe(mesh, profile, materials, sides=40):
    rows = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for j, a in enumerate(rows):
        k = (j + 1) % len(rows)
        b = rows[k]
        key = materials[j] if isinstance(materials, list) else materials
        if profile[j][0] == profile[k][0] == 0:
            continue
        for i in range(sides):
            n = (i + 1) % sides
            if profile[j][0] == 0:
                mesh.face([a[i], b[n], b[i]], key, [(0.5, 0.5), (1, 1), (0, 1)])
            elif profile[k][0] == 0:
                mesh.face([a[i], a[n], b[i]], key, [(0, 1), (1, 1), (0.5, 0.5)])
            else:
                mesh.face(
                    [a[i], a[n], b[n], b[i]],
                    key,
                    [
                        (i / sides, j / len(rows)),
                        ((i + 1) / sides, j / len(rows)),
                        ((i + 1) / sides, (j + 1) / len(rows)),
                        (i / sides, (j + 1) / len(rows)),
                    ],
                )


def curve(points, steps=3):
    out = []
    for i in range(len(points) - 1):
        a = points[max(i - 1, 0)]
        b = points[i]
        c = points[i + 1]
        d = points[min(i + 2, len(points) - 1)]
        for j in range(steps):
            t = j / steps
            out.append(
                tuple(
                    0.5
                    * (
                        2 * b[q]
                        + (-a[q] + c[q]) * t
                        + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t
                        + (-a[q] + 3 * b[q] - 3 * c[q] + d[q]) * t * t * t
                    )
                    for q in range(2)
                )
            )
    out.append(points[-1])
    return out


def ornament(mesh, pixels, angle, material):
    # Pixel-guided curves are lifted into vertical radial planes, with true circular sections.
    horizontal = 64 * (math.cos(angle) - math.sin(angle))
    profile = []
    for px, py in pixels:
        r = (px - 63) / horizontal
        z = (223.77 + 32 * r * (math.cos(angle) + math.sin(angle)) - py) / 78.383666
        profile.append((r, z))
    rz = curve(profile, 2)
    radial = (math.cos(angle), math.sin(angle), 0)
    normal = (-math.sin(angle), math.cos(angle), 0)
    rows = []
    for i, (r, z) in enumerate(rz):
        before = rz[max(0, i - 1)]
        after = rz[min(len(rz) - 1, i + 1)]
        dr, dz = after[0] - before[0], after[1] - before[1]
        length = math.hypot(dr, dz)
        t = (dr * radial[0] / length, dr * radial[1] / length, dz / length)
        v = (
            t[1] * normal[2] - t[2] * normal[1],
            t[2] * normal[0] - t[0] * normal[2],
            t[0] * normal[1] - t[1] * normal[0],
        )
        center = (r * radial[0], r * radial[1], z)
        rows.append(
            [
                tuple(
                    center[q]
                    + 0.0065
                    * (
                        normal[q] * math.cos(j * math.tau / 6)
                        + v[q] * math.sin(j * math.tau / 6)
                    )
                    for q in range(3)
                )
                for j in range(6)
            ]
        )
    mesh.face(rows[0][::-1], material, [(0.5, 0.5)] * 6)
    mesh.face(rows[-1], material, [(0.5, 0.5)] * 6)
    for a, b in zip(rows, rows[1:]):
        for i in range(6):
            j = (i + 1) % 6
            mesh.face(
                [a[i], a[j], b[j], b[i]], material, [(0, 0), (1, 0), (1, 1), (0, 1)]
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    k = finishes(images, values, image)
    m = Mesh()
    # A real closed annular wall leaves both ends open; source alpha is not a wall material.
    lathe(
        m,
        [
            (r * RADIUS_SCALE, z)
            for r, z in ((0.305, 1.94), (0.242, 2.18), (0.234, 2.18), (0.296, 1.94))
        ],
        [k["black"], k["gold"], k["inner"], k["gold"]],
        48,
    )
    for r, z in ((0.242, 2.180), (0.247, 2.160), (0.305, 1.940), (0.299, 1.965)):
        m.torus(0, 0, z, r * RADIUS_SCALE, 0.0048, k["gold_light"], 32, 4)
    m.frustum(0, 0, 1.81, 0.009, 0.009, 0.55, k["gold"], 10)
    for i in range(3):
        a = i * math.tau / 3
        m.segment(
            (0, 0, 2.23),
            (
                0.237 * RADIUS_SCALE * math.cos(a),
                0.237 * RADIUS_SCALE * math.sin(a),
                2.17,
            ),
            0.0025,
            k["inner"],
            6,
        )

    ornament(
        m,
        [
            (63, 82),
            (56, 83),
            (51, 84),
            (50, 86),
            (52, 87),
            (54, 86),
            (53, 85),
            (52, 86),
            (52, 89),
            (53, 92),
            (56, 93),
            (59, 92),
            (60, 90),
            (59, 89),
        ],
        math.radians(135),
        k["gold"],
    )
    ornament(
        m,
        [
            (63, 82),
            (72, 83),
            (75, 84),
            (75, 86),
            (73, 88),
            (73, 90),
            (70, 91),
            (68, 90),
            (68, 88),
            (69, 87),
        ],
        math.radians(315),
        k["gold"],
    )
    for px, py, rr in ((52, 86, 0.026), (73, 85, 0.015)):
        angle = math.radians(135 if px < 63 else 315)
        r = (px - 63) / (64 * (math.cos(angle) - math.sin(angle)))
        z = (223.77 - py) / 78.383666
        part = Mesh()
        part.ellipsoid(r, 0, z, rr, 0.013, rr * 0.72, k["gold_light"], 10, 4)
        m.add(part.transformed(math.degrees(angle)))
    m.segment((-0.08, 0, 2.23), (0.06, 0, 2.23), 0.005, k["gold"], 6)
    m.segment((0, 0, 2.23), (0, -0.05, 2.23), 0.005, k["gold"], 6)
    lathe(
        m,
        [
            (0, 1.55),
            (0.011, 1.56),
            (0.018, 1.60),
            (0.024, 1.63),
            (0.034, 1.65),
            (0.026, 1.68),
            (0.021, 1.74),
            (0.027, 1.80),
            (0.020, 1.835),
            (0, 1.835),
        ],
        [
            k["gold"],
            k["gold"],
            k["gold"],
            k["gold_light"],
            k["gold_light"],
            k["copper"],
            k["copper"],
            k["gold"],
            k["gold"],
            k["gold"],
        ],
        16,
    )
    for z, r in ((1.62, 0.023), (1.68, 0.027), (2.23, 0.018)):
        m.ellipsoid(0, 0, z, r, r, 0.012, k["gold_light"], 8, 4)
    for i in range(6):
        link = Mesh()
        link.torus(0, 0, 0, 0.013, 0.0032, k["gold"], 10, 4)
        z = 2.515 - i * 0.030
        mapped = Mesh()
        for ps, key, uv in link.faces:
            coords = [(x, -zz, y * 1.35 + z) for x, y, zz in ps]
            mapped.face(coords, key, uv)
        m.add(mapped.transformed(90 if i % 2 else 0))
    m.smooth(set(k.values()))
    highest = max(p[2] for ps, key, uv in m.faces for p in ps)
    dz = CEILING - highest
    # A Z2.5 mounting point at original pixel(63,25) determines the source XY anchor.
    sumxy = (25 + 78.383666 * CEILING - 224) / 32
    diffxy = (63 - 64) / 64
    return (
        m.transformed(dx=(sumxy + diffxy) / 2, dy=(sumxy - diffxy) / 2, dz=dz),
        "Ceiling-anchored open black/gold tapered pendant shade, linked suspension and two observed curled ornament clusters",
    )
