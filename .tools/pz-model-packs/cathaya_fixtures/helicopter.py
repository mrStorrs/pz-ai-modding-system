"""Two-cell Cathaya helicopter display with a framed cockpit and wheeled undercarriage."""

import math
from PIL import Image, ImageDraw
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = tuple(f"cathaya_furniture_01_{i}" for i in range(50, 54))
P = "cathaya_rotorcraft_"
PAINT, BELLY, GLASS, FRAME, METAL, TIRE, BLADE, LAMP = [
    P + role
    for role in (
        "olive",
        "underside",
        "glazing",
        "frames",
        "metal",
        "rubber",
        "blade",
        "lamp",
    )
]


def finishes(images):
    for key, color in [
        (PAINT, (88, 82, 62)),
        (BELLY, (76, 72, 64)),
        (FRAME, (57, 56, 49)),
        (METAL, (104, 103, 97)),
        (TIRE, (32, 31, 30)),
        (BLADE, (64, 63, 61)),
        (LAMP, (201, 194, 151)),
    ]:
        images[key] = Image.new("RGB", (8, 8), color).convert("RGBA")
    skin = Image.new("RGB", (96, 32), (89, 82, 61))
    draw = ImageDraw.Draw(skin)
    for x, y in ((8, 5), (36, 20), (68, 4), (90, 26)):
        draw.polygon(
            [
                (x - 12, y - 3),
                (x + 1, y - 5),
                (x + 15, y + 3),
                (x + 9, y + 7),
                (x - 3, y + 3),
            ],
            fill=(74, 71, 54),
        )
    images[PAINT] = skin.convert("RGBA")
    pane = Image.new("RGB", (16, 24))
    pane.putdata(
        [(32 + y // 3, 42 + y // 2, 48 + y // 2) for y in range(24) for x in range(16)]
    )
    images[GLASS] = pane.convert("RGBA")


def cabin(m):
    # Cross-sections run from the nose to the tail. The flat sides carry cabin windows.
    sections = [
        (1.53, 0.056, 0.138, 0.209),
        (1.46, 0.141, 0.112, 0.286),
        (1.30, 0.205, 0.102, 0.402),
        (1.09, 0.222, 0.098, 0.448),
        (0.89, 0.228, 0.099, 0.453),
        (0.61, 0.224, 0.107, 0.438),
        (0.43, 0.188, 0.147, 0.422),
        (0.28, 0.107, 0.232, 0.365),
        (-0.22, 0.046, 0.313, 0.387),
        (-0.41, 0.029, 0.35, 0.400),
    ]
    contour = [
        (0, 0),
        (0.74, 0.035),
        (1, 0.23),
        (1, 0.60),
        (0.83, 0.89),
        (0.54, 1),
        (-0.54, 1),
        (-0.83, 0.89),
        (-1, 0.60),
        (-1, 0.23),
        (-0.74, 0.035),
    ]
    rings = [
        [(x * w, y, b + (t - b) * h) for x, h in contour] for y, w, b, t in sections
    ]
    # In the x/z plane this order points towards -Y.
    m.face(rings[0][::-1], PAINT)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            quad = [a[i], a[j], b[j], b[i]]
            glass = (k in (1, 2) and i in (3, 4, 5, 6, 7)) or (
                k in (3, 4, 5) and i in (3, 7)
            )
            if glass:
                center = tuple(sum(p[d] for p in quad) / 4 for d in range(3))
                pane = [
                    tuple(center[d] + 0.88 * (p[d] - center[d]) for d in range(3))
                    for p in quad
                ]
                for h in range(4):
                    n = (h + 1) % 4
                    m.face([quad[h], quad[n], pane[n], pane[h]], FRAME)
                m.face(pane, GLASS, [(0, 1), (0, 0), (1, 0), (1, 1)])
            else:
                m.face(
                    quad,
                    BELLY if i in (0, 9, 10) else PAINT,
                    [((p[1] + 0.42) / 2, (p[2] - 0.09) / 0.40) for p in quad],
                )
    m.face(rings[-1], PAINT)


def plate(m, outline, offset, mat):
    a, b, c = outline[:3]
    u = [y - x for x, y in zip(a, b)]
    v = [y - x for x, y in zip(a, c)]
    if (
        sum(offset[k] * (u[k - 2] * v[k - 1] - u[k - 1] * v[k - 2]) for k in range(3))
        < 0
    ):
        outline = outline[::-1]
    lower = [tuple(a - b / 2 for a, b in zip(p, offset)) for p in outline]
    upper = [tuple(a + b / 2 for a, b in zip(p, offset)) for p in outline]
    m.face(lower[::-1], mat)
    m.face(upper, mat)
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        m.face([lower[i], lower[j], upper[j], upper[i]], mat)


def aircraft():
    m = Mesh()
    cabin(m)
    for side in (-1, 1):
        x = side * 0.108
        m.ellipsoid(x, 0.75, 0.438, 0.092, 0.24, 0.061, PAINT, 12, 5)
        m.segment((x, 0.59, 0.455), (x, 0.493, 0.473), 0.047, METAL, 12)
        m.segment((x, 0.492, 0.473), (x, 0.489, 0.474), 0.036, TIRE, 12)
        # Sliding cargo door lower edge, jamb and recessed latch.
        x = side * 0.226
        m.segment((x, 0.63, 0.187), (x, 1.055, 0.174), 0.004, FRAME, 6)
        m.segment((x, 1.055, 0.174), (x, 1.061, 0.341), 0.004, FRAME, 6)
        m.box(x - 0.006, x + 0.006, 0.654, 0.701, 0.269, 0.277, METAL)
        for y in (0.62, 0.65, 0.68, 0.71, 0.74):
            m.segment(
                (side * 0.182, y, 0.448),
                (side * 0.194, y + 0.005, 0.474),
                0.005,
                FRAME,
                6,
            )
        m.segment(
            (side * 0.212, 0.70, 0.182), (side * 0.248, 0.70, 0.152), 0.007, METAL, 7
        )
        m.segment(
            (side * 0.212, 1.04, 0.173), (side * 0.248, 1.04, 0.152), 0.007, METAL, 7
        )
        m.segment(
            (side * 0.248, 0.70, 0.152), (side * 0.248, 1.04, 0.152), 0.009, FRAME, 8
        )
        m.ellipsoid(side * 0.142, 1.289, 0.389, 0.020, 0.027, 0.012, METAL, 8, 4)
    m.ellipsoid(0, 1.507, 0.163, 0.047, 0.038, 0.033, FRAME, 10, 4)
    m.ellipsoid(0, 1.535, 0.167, 0.027, 0.015, 0.019, LAMP, 10, 4)
    # Swept vertical fin and two stabilizers at the end of the narrowing boom.
    plate(
        m,
        [(0, -0.29, 0.352), (0, -0.46, 0.349), (0, -0.565, 0.667), (0, -0.506, 0.656)],
        (0.027, 0, 0),
        PAINT,
    )
    for side in (-1, 1):
        pts = [
            (0, -0.292, 0.374),
            (side * 0.225, -0.382, 0.384),
            (side * 0.221, -0.435, 0.382),
            (0, -0.389, 0.371),
        ]
        plate(m, pts if side < 0 else pts[::-1], (0, 0, 0.012), PAINT)
    for y, spread, r in ((1.215, 0.208, 0.057), (0.326, 0.066, 0.042)):
        for side in (-1, 1):
            x = side * spread
            m.segment(
                (side * spread * 0.60, y + 0.037, 0.162 if y > 1 else 0.267),
                (x, y, r),
                0.014,
                METAL,
                8,
            )
            m.segment((x - 0.023, y, r), (x + 0.023, y, r), r, TIRE, 16)
            m.segment((x - 0.024, y, r), (x + 0.024, y, r), r * 0.48, METAL, 12)
    m.frustum(0, 0.887, 0.440, 0.052, 0.039, 0.078, FRAME, 12)
    m.frustum(0, 0.887, 0.518, 0.025, 0.025, 0.039, METAL, 12)
    m.ellipsoid(0, 0.887, 0.558, 0.066, 0.066, 0.022, METAL, 12, 4)
    for i in range(4):
        a = 0.19 + i * math.pi / 2

        def blade_point(r, w, z):
            return (
                r * math.cos(a) - w * math.sin(a),
                0.887 + r * math.sin(a) + w * math.cos(a),
                z,
            )

        pts = [
            blade_point(0.027, -0.013, 0.558),
            blade_point(0.19, -0.026, 0.563),
            blade_point(1.025, -0.040, 0.550),
            blade_point(1.047, 0.004, 0.550),
            blade_point(0.19, 0.025, 0.563),
            blade_point(0.027, 0.014, 0.558),
        ]
        plate(m, pts, (0, 0, 0.009), BLADE)
    m.segment((-0.047, -0.509, 0.594), (0.052, -0.509, 0.594), 0.016, METAL, 10)
    for i in range(4):
        a = 0.38 + i * math.pi / 2

        def tail_point(r, w):
            return (
                0.054,
                -0.509 + r * math.cos(a) - w * math.sin(a),
                0.594 + r * math.sin(a) + w * math.cos(a),
            )

        plate(
            m,
            [
                tail_point(0.008, -0.009),
                tail_point(0.137, -0.016),
                tail_point(0.142, 0.008),
                tail_point(0.012, 0.010),
            ],
            (0.008, 0, 0),
            BLADE,
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    finishes(images)
    m = aircraft()
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    east = props["Facing"] == "E"
    if east:
        m.faces = [
            ([(y, x, z) for x, y, z in reversed(ps)], mat, uv[::-1])
            for ps, mat, uv in m.faces
        ]
    cells = ((0, 0), (1, 0)) if east else ((0, 0), (0, 1))
    return (
        partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells}),
        "Olive helicopter display with framed wraparound glazing, engine pods, wheel struts, swept fin and two rotor hubs.",
    )
