"""Source-shaped fourteen-light brass candelabrum floor lamp."""

import math
from PIL import Image, ImageStat
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_107"}
P = "luxury_floor_lamp1_"


def textures(images, art):
    if P + "brass" in images:
        return
    v, im = art["shisan_otherfurniture_107"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    for key, rect in [
        ("brass", (64, 119, 66, 142)),
        ("ornament", (64, 167, 68, 170)),
        ("candle", (40, 70, 42, 75)),
        ("ivory", (40, 62, 42, 65)),
    ]:
        q = c.crop(rect)
        if min(q.getchannel("A").getdata()) < (80 if key == "ivory" else 200):
            raise ValueError("Source finish " + key + " crosses alpha silhouette")
        q.putalpha(255)
        if key in ("brass", "ornament"):
            means = ImageStat.Stat(q).mean
            channels = q.split()
            q = Image.merge(
                "RGBA",
                tuple(
                    channels[j].point(
                        lambda value, mean=means[j]: min(
                            255, round((mean + 0.25 * (value - mean)) * 1.12)
                        )
                    )
                    for j in range(3)
                )
                + (channels[3],),
            )
        images[P + key] = q


def lathe(m, profile, key, n=16, x=0, y=0):
    rows = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face(
                [a[i], a[j], b[j], b[i]],
                key,
                [(i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0), (i / n, 0)],
            )


def arm(m, a, r, z):
    # A continuous polygonal sweep avoids detached beads along the curved brass arms.
    lift = (0.265 - r) * 0.5
    path = [
        (0.015, 1.60 + lift),
        (0.075, 1.58 + lift),
        (0.14, 1.61 + lift),
        (r * 0.87, z - 0.11),
        (r, z - 0.035),
        (r, z),
    ]
    rows = []
    n = 6
    for j, (rr, zz) in enumerate(path):
        before = path[max(0, j - 1)]
        after = path[min(len(path) - 1, j + 1)]
        dr = after[0] - before[0]
        dz = after[1] - before[1]
        l = math.hypot(dr, dz)
        rows.append(
            [
                (
                    rr * math.cos(a)
                    + 0.014
                    * (
                        math.cos(t) * -math.sin(a) + -math.sin(t) * dz / l * math.cos(a)
                    ),
                    rr * math.sin(a)
                    + 0.014
                    * (math.cos(t) * math.cos(a) + -math.sin(t) * dz / l * math.sin(a)),
                    zz + 0.014 * math.sin(t) * dr / l,
                )
                for t in [i * math.tau / n for i in range(n)]
            ]
        )
    # Cross-section basis points radially normal to path; winding follows path direction.
    m.face(rows[0][::-1], P + "ornament")
    m.face(rows[-1], P + "ornament")
    for b, c in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face(
                [b[i], b[j], c[j], c[i]],
                P + "ornament",
                [(i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0), (i / n, 0)],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Original brass and candle finishes required")
    textures(images, source_art)
    m = Mesh()
    gold = P + "ornament"
    stem = P + "brass"
    lathe(
        m,
        [
            (0.205, 0),
            (0.235, 0.015),
            (0.240, 0.040),
            (0.218, 0.066),
            (0.200, 0.080),
            (0.178, 0.100),
            (0.142, 0.117),
            (0.134, 0.132),
            (0.095, 0.145),
            (0.070, 0.175),
            (0.060, 0.195),
        ],
        gold,
        20,
    )
    lathe(
        m,
        [
            (0.045, 0.18),
            (0.060, 0.21),
            (0.065, 0.24),
            (0.047, 0.27),
            (0.036, 0.30),
            (0.028, 0.34),
            (0.055, 0.38),
            (0.065, 0.41),
            (0.050, 0.44),
            (0.024, 0.48),
            (0.022, 0.53),
            (0.050, 0.57),
            (0.074, 0.60),
            (0.063, 0.64),
            (0.044, 0.67),
            (0.030, 0.72),
            (0.047, 0.76),
            (0.042, 0.80),
            (0.026, 0.83),
            (0.025, 0.91),
            (0.042, 0.94),
            (0.042, 0.97),
            (0.027, 1.00),
            (0.027, 1.52),
            (0.044, 1.55),
            (0.050, 1.58),
            (0.028, 1.66),
        ],
        gold,
        16,
    )
    for j, (ps, k, uv) in enumerate(m.faces):
        if (
            len(ps) == 4
            and min(q[2] for q in ps) >= 1.00
            and max(q[2] for q in ps) <= 1.52
        ):
            m.faces[j] = (ps, stem, uv)
    # The source projects an eight-light lower ring and a six-light raised inner ring.
    for count, r, z, phase in [
        (8, 0.265, 1.815, math.pi / 4),
        (6, 0.180, 1.965, math.pi / 12),
    ]:
        for i in range(count):
            a = phase + i * math.tau / count
            x = r * math.cos(a)
            y = r * math.sin(a)
            arm(m, a, r, z)
            lathe(
                m,
                [
                    (0.014, z - 0.025),
                    (0.032, z - 0.010),
                    (0.041, z),
                    (0.034, z + 0.018),
                    (0.022, z + 0.028),
                ],
                gold,
                8,
                x,
                y,
            )
            m.frustum(x, y, z + 0.023, 0.019, 0.019, 0.150, P + "candle", 8)
            lathe(
                m,
                [
                    (0.023, z + 0.171),
                    (0.025, z + 0.188),
                    (0.020, z + 0.217),
                    (0.006, z + 0.242),
                ],
                P + "ivory",
                8,
                x,
                y,
            )
    m.smooth([gold, stem, P + "candle", P + "ivory"])
    return (
        m.transformed(dx=0.020),
        "Brass floor candelabrum with turned pedestal foot, continuous curved arms, eight lower and six raised candle lights, cream finite flame-shaped tips",
    )
