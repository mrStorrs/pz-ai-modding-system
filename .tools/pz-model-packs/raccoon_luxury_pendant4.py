"""Finite twelve-light brass chandelier matched to original Pendant4 artwork."""

import math
import hashlib
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_114", "shisan_livingroom_39"}
SOURCE_RGBA = "911574ca94627298502a06f24d8c969eea6bd04b9daf2b20d2b8806f177c5f70"
PREFIX = "luxury_pendant4_"


def materials(images, im):
    if PREFIX + "gold" in images:
        return
    for key, box, gain in (
        ("gold", (33, 128, 37, 131), 1.20),
        ("dark", (50, 125, 54, 129), 1.20),
        ("bright", (40, 3, 46, 8), 1.12),
        ("glass", (4, 94, 8, 98), 1.15),
    ):
        field = im.crop(box).convert("RGBA").resize((16, 16))
        field = field.point(lambda v: min(255, round(v * gain)))
        field.putalpha(255)
        if key in ("glass", "bright"):
            pixels = list(field.getdata())
            mean = tuple(
                round(sum(p[j] for p in pixels) / len(pixels)) for j in range(4)
            )
            field = Image.blend(Image.new("RGBA", (16, 16), mean), field, 0.3)
        images[PREFIX + key] = field


def lathe(m, profile, key, sides=12, cx=0, cy=0):
    rows = []
    for r, z in profile:
        rows.append(
            [
                (
                    cx + r * math.cos(i * math.tau / sides),
                    cy + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            if r
            else [(cx, cy, z)]
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1:
                m.face([a[0], b[j], b[i]], key, [(0.5, 0.5), (1, 1), (0, 1)])
            elif len(b) == 1:
                m.face([a[i], a[j], b[0]], key, [(0, 0), (1, 0), (0.5, 1)])
            else:
                low = min(z for r, z in profile)
                high = max(z for r, z in profile)
                va = 1 - (a[i][2] - low) / (high - low)
                vb = 1 - (b[i][2] - low) / (high - low)
                m.face(
                    [a[i], a[j], b[j], b[i]],
                    key,
                    [
                        (i / sides, va),
                        (j / sides, va),
                        (j / sides, vb),
                        (i / sides, vb),
                    ],
                )
    if len(rows[0]) > 1:
        m.face(rows[0][::-1], key)
    if len(rows[-1]) > 1:
        m.face(rows[-1], key)


def sweep(m, pts, r, key, sides=6):
    rows = []
    old = None
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        axis = [b[j] - a[j] for j in range(3)]
        length = math.sqrt(sum(x * x for x in axis))
        axis = [x / length for x in axis]
        if old is None:
            old = (0, 0, 1) if abs(axis[2]) < 0.8 else (1, 0, 0)
        u = [
            old[j] - sum(old[k] * axis[k] for k in range(3)) * axis[j] for j in range(3)
        ]
        length = math.sqrt(sum(x * x for x in u))
        u = [x / length for x in u]
        old = u
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        rows.append(
            [
                tuple(
                    p[j]
                    + r
                    * (
                        math.cos(k * math.tau / sides) * u[j]
                        + math.sin(k * math.tau / sides) * v[j]
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key, [(0, 0), (1, 0), (1, 1), (0, 1)])


def normals(m):
    adjacency = {}
    face = []
    for ps, key, uv in m.faces:
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(x * x for x in n))
        n = tuple(x / length for x in n)
        face.append(n)
        for p in ps:
            adjacency.setdefault((key, p), []).append(n)
    for i, (ps, key, uv) in enumerate(m.faces):
        ns = []
        for p in ps:
            selected = [
                n
                for n in adjacency[key, p]
                if sum(n[j] * face[i][j] for j in range(3)) > -0.087
            ]
            n = [sum(q[j] for q in selected) for j in range(3)]
            length = math.sqrt(sum(x * x for x in n))
            ns.append(tuple(x / length for x in n))
        m.face_normals[i] = ns


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Pendant4 requires original source_art")
    if hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest() != SOURCE_RGBA:
        raise ValueError(
            "Shared Pendant4/Pendant5 source changed; refit the chandelier"
        )
    materials(images, image)
    m = Mesh()
    gold = PREFIX + "gold"
    bright = PREFIX + "bright"
    glass = PREFIX + "glass"
    lathe(
        m,
        [
            (r, z - 0.01)
            for r, z in (
                (0, 2.43),
                (0.045, 2.49),
                (0.10, 2.53),
                (0.107, 2.55),
                (0.09, 2.575),
                (0, 2.59),
            )
        ],
        bright,
        16,
    )
    lathe(m, [(0.006, 2.12), (0.006, 2.435)], gold, 6)
    lathe(
        m,
        [
            (0, 1.91),
            (0.048, 1.93),
            (0.065, 1.96),
            (0.065, 1.99),
            (0.047, 2.015),
            (0.042, 2.06),
            (0.025, 2.09),
            (0.025, 2.13),
            (0, 2.15),
        ],
        gold,
        12,
    )
    lathe(
        m,
        [
            (0, 0.77),
            (0.028, 0.795),
            (0.017, 0.825),
            (0.045, 0.86),
            (0.065, 0.91),
            (0.07, 0.96),
            (0.045, 1.01),
            (0.045, 1.065),
            (0.07, 1.10),
            (0.055, 1.145),
            (0.028, 1.19),
            (0.018, 1.26),
            (0.014, 1.65),
            (0.024, 1.69),
            (0.021, 1.78),
            (0.014, 1.94),
        ],
        gold,
        12,
    )
    m.torus(0, 0, 1.65, 0.15, 0.010, bright, 20, 5)
    m.torus(0, 0, 1.70, 0.145, 0.008, gold, 20, 4)
    m.torus(0, 0, 1.12, 0.345, 0.010, bright, 32, 4)
    for i in range(6):
        a = i * math.tau / 6 + 0.2
        c = math.cos(a)
        s = math.sin(a)
        sweep(
            m,
            [
                (0.056 * c, 0.056 * s, 2.10),
                (0.085 * c, 0.085 * s, 2.07),
                (0.087 * c, 0.087 * s, 1.91),
                (0.095 * c, 0.095 * s, 1.78),
                (0.145 * c, 0.145 * s, 1.66),
            ],
            0.0065,
            gold,
            4,
        )
    for i in range(12):
        a = i * math.tau / 12
        c = math.cos(a)
        s = math.sin(a)
        lift = 0.045 if i % 2 else 0

        def radial(r, z):
            return (r * c, r * s, z + lift * max(0, min(1, (r - 0.1) / 0.3)))

        sweep(
            m,
            [
                radial(0.035, 1.13),
                radial(0.15, 1.23),
                radial(0.30, 1.24),
                radial(0.37, 1.18),
                radial(0.405, 1.13),
                radial(0.43, 1.115),
                radial(0.43, 1.23),
            ],
            0.009,
            gold,
            4,
        )
        # Lower scrollwork is an open curved arm, not a solid plate between lights.
        sweep(
            m,
            [
                radial(0.11, 1.11),
                radial(0.22, 1.115),
                radial(0.34, 1.11),
                radial(0.43, 1.12),
                radial(0.465, 1.14),
                radial(0.47, 1.18),
                radial(0.45, 1.205),
                radial(0.415, 1.19),
            ],
            0.008,
            gold,
            4,
        )
        sweep(
            m,
            [radial(0.145, 1.65), radial(0.28, 1.34), radial(0.43, 1.22)],
            0.0055,
            gold,
            4,
        )
        x, y = 0.43 * c, 0.43 * s
        lathe(
            m,
            [
                (r, z + lift)
                for r, z in (
                    (0, 1.135),
                    (0.012, 1.15),
                    (0.018, 1.175),
                    (0.04, 1.20),
                    (0.06, 1.245),
                    (0.058, 1.26),
                )
            ],
            gold,
            8,
            x,
            y,
        )
        lathe(
            m,
            [
                (r, z + lift + 0.01)
                for r, z in (
                    (0, 1.245),
                    (0.050, 1.245),
                    (0.056, 1.275),
                    (0.050, 1.31),
                    (0.03, 1.33),
                    (0, 1.34),
                )
            ],
            glass,
            10,
            x,
            y,
        )
    # All nonplanar surfaces are serialized as explicit triangles before crease-aware shading.
    final = Mesh()
    for ps, key, uv in m.faces:
        if (
            key == gold
            and max(p[2] for p in ps) < 1.07
            and max(math.hypot(p[0], p[1]) for p in ps) < 0.10
        ):
            key = PREFIX + "dark"
        for i in range(1, len(ps) - 1):
            final.face([ps[0], ps[i], ps[i + 1]], key, [uv[0], uv[i], uv[i + 1]])
    normals(final)
    return (
        final,
        "Twelve-light brass chandelier with frosted globes, curled radial arms, open cage, circular rails, central finial, thin suspension and ceiling canopy",
    )
