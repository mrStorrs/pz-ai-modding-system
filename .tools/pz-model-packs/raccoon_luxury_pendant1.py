"""Source-shaped gold and blue-crystal two-basket ceiling pendant."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh

P = "luxury_pendant1_"
NAMES = {"shisan_otherfurniture_104"}
RADIUS = 1.0


def finishes(images, values, image):
    if P + "crystal" not in images:
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(image, (values[4], values[5]))
        # Recover only blue crystal colors; metal/background never enter the glass finish.
        crystal = Image.new("RGBA", (128, 128), (135, 160, 177, 170))
        valid = {
            (x, y): canvas.getpixel((x, y))
            for y in range(24, 118)
            for x in range(26, 96)
            if (lambda p: p[3] > 40 and p[0] < p[1] * 0.99 and p[2] > p[1] + 2)(
                canvas.getpixel((x, y))
            )
        }
        for y in range(24, 118):
            for x in range(26, 96):
                pixel = valid.get((x, y))
                if pixel is None:
                    candidates = [
                        (dx * dx + dy * dy, valid[(x + dx, y + dy)])
                        for dx in range(-5, 6)
                        for dy in range(-5, 6)
                        if (x + dx, y + dy) in valid
                    ]
                    if candidates:
                        pixel = min(candidates, key=lambda q: q[0])[1]
                if pixel:
                    crystal.putpixel((x, y), pixel[:3] + (170,))
        images[P + "crystal"] = crystal
        images[P + "crystal_light"] = ImageEnhance.Brightness(crystal).enhance(1.05)
        images[P + "crystal_dark"] = ImageEnhance.Brightness(crystal).enhance(0.97)
        gold = [
            p[:3]
            for p in image.getdata()
            if p[3] > 230 and p[0] > 110 and p[1] > p[0] * 0.70 and p[2] < p[1] * 0.78
        ]
        rgb = tuple(round(sum(p[i] for p in gold) / len(gold)) for i in range(3))
        for name, factor in [("gold", 1), ("highlight", 1.45), ("darkgold", 0.75)]:
            images[P + name] = Image.new(
                "RGBA", (8, 8), tuple(min(255, round(x * factor)) for x in rgb) + (255,)
            )
    return {
        k: P + k
        for k in (
            "crystal",
            "crystal_light",
            "crystal_dark",
            "gold",
            "highlight",
            "darkgold",
        )
    }


def lathe(mesh, profile, materials, sides=48, flutes=0):
    rows = []
    for radius, z in profile:
        rows.append(
            [
                (
                    radius
                    * RADIUS
                    * (
                        1 + 0.018 * math.cos(i * math.tau * flutes / sides)
                        if flutes
                        else 1
                    )
                    * math.cos(i * math.tau / sides),
                    radius
                    * RADIUS
                    * (
                        1 + 0.018 * math.cos(i * math.tau * flutes / sides)
                        if flutes
                        else 1
                    )
                    * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    for j, a in enumerate(rows):
        nxt = (j + 1) % len(rows)
        b = rows[nxt]
        if profile[j][0] == profile[nxt][0] == 0:
            continue
        for i in range(sides):
            n = (i + 1) % sides
            key = materials[i % len(materials)]
            if profile[j][0] == 0:
                mesh.face([a[i], b[n], b[i]], key, [(0.5, 0), (1, 1), (0, 1)])
            elif profile[nxt][0] == 0:
                mesh.face([a[i], a[n], b[i]], key, [(0, 1), (1, 1), (0.5, 0)])
            else:
                mesh.face(
                    [a[i], a[n], b[n], b[i]],
                    key,
                    [
                        (0, j / len(rows)),
                        (1, j / len(rows)),
                        (1, (j + 1) / len(rows)),
                        (0, (j + 1) / len(rows)),
                    ],
                )


def rib(mesh, profile, angle, radius, material):
    # Each wire follows the basket profile and has a round object-space section.
    rows = []
    for j, (r, z) in enumerate(profile):
        before = profile[max(j - 1, 0)]
        after = profile[min(j + 1, len(profile) - 1)]
        dr = after[0] - before[0]
        dz = after[1] - before[1]
        length = math.hypot(dr, dz)
        normal = (-math.sin(angle), math.cos(angle), 0)
        other = (
            -dz * math.cos(angle) / length,
            -dz * math.sin(angle) / length,
            dr / length,
        )
        c = (r * math.cos(angle), r * math.sin(angle), z)
        rows.append(
            [
                tuple(
                    c[q]
                    + radius
                    * (
                        normal[q] * math.cos(i * math.tau / 5)
                        + other[q] * math.sin(i * math.tau / 5)
                    )
                    for q in range(3)
                )
                for i in range(5)
            ]
        )
    mesh.face(rows[0][::-1], material, [(0.5, 0.5)] * 5)
    mesh.face(rows[-1], material, [(0.5, 0.5)] * 5)
    for a, b in zip(rows, rows[1:]):
        for i in range(5):
            n = (i + 1) % 5
            mesh.face(
                [a[i], a[n], b[n], b[i]], material, [(0, 0), (1, 0), (1, 1), (0, 1)]
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    k = finishes(images, values, image)
    m = Mesh()
    blue = [k["crystal"], k["crystal_light"], k["crystal"], k["crystal_dark"]]
    # Top cap, upper crystal basket, long neck and broad bottom basket are finite solids.
    lathe(
        m,
        [
            (0, 2.44),
            (0.076, 2.44),
            (0.080, 2.463),
            (0.066, 2.486),
            (0.040, 2.495),
            (0, 2.50),
        ],
        [k["highlight"]],
        24,
    )
    lathe(m, [(0, 2.30), (0.079, 2.30), (0.079, 2.432), (0, 2.432)], blue, 32, 8)
    lathe(
        m,
        [
            (0, 2.16),
            (0.128, 2.16),
            (0.163, 2.21),
            (0.177, 2.296),
            (0.095, 2.296),
            (0, 2.296),
        ],
        blue,
        32,
        8,
    )
    lathe(m, [(0, 1.80), (0.103, 1.80), (0.103, 2.18), (0, 2.18)], blue, 32, 8)
    bowl = [
        (0, 1.314),
        (0.055, 1.35),
        (0.12, 1.425),
        (0.26, 1.53),
        (0.34, 1.63),
        (0.370, 1.70),
        (0.375, 1.76),
        (0.10, 1.84),
        (0, 1.84),
    ]
    lathe(m, bowl, blue, 48, 12)
    for r, z, t in [
        (0.177, 2.296, 0.012),
        (0.158, 2.225, 0.008),
        (0.375, 1.76, 0.015),
        (0.363, 1.735, 0.009),
    ]:
        m.torus(0, 0, z, r * RADIUS, t, k["gold"], 32, 4)
    for a in range(8):
        angle = a * math.tau / 8
        rib(
            m,
            [(0.13, 2.16), (0.165, 2.21), (0.18, 2.296)],
            angle,
            0.0028,
            k["darkgold"],
        )
    for a in range(12):
        angle = a * math.tau / 12
        rib(
            m,
            [
                (0.056, 1.35),
                (0.123, 1.425),
                (0.264, 1.53),
                (0.344, 1.63),
                (0.374, 1.70),
                (0.379, 1.76),
            ],
            angle,
            0.0028,
            k["crystal_light"],
        )
        rib(
            m,
            [(0.105, 1.841), (0.23, 1.80), (0.374, 1.762)],
            angle,
            0.0028,
            k["crystal_light"],
        )
    m.frustum(0, 0, 1.325, 0.006, 0.006, 1.135, k["gold"], 8)
    m.ellipsoid(0, 0, 1.315, 0.024, 0.024, 0.018, k["crystal_dark"], 12, 4)
    # Source-derived crystal mottling wraps the actual modeled surfaces, never a silhouette card.
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat in blue:
            uv = [
                (
                    (61 + 64 * (x - y)) / 128,
                    (219.959165 + 32 * abs(x + y) - 78.383666 * z) / 128,
                )
                for x, y, z in ps
            ]
            m.faces[i] = (ps, mat, uv)
    m.smooth(set(k.values()))
    # Original top cap pixel(61,24) fixes the ceiling mounting point and source anchor.
    s = (24 + 78.383666 * 2.5 - 224) / 32
    d = (61 - 64) / 64
    return (
        m.transformed(dx=(s + d) / 2, dy=(s - d) / 2),
        "Ceiling-anchored gold cap, small crystal basket, fluted neck and broad blue-crystal ribbed bowl",
    )
