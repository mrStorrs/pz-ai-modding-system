"""Stone display bust with a fitted blouse, swept fringe and coiled side bun."""

import math
from PIL import Image
from model_geometry import Mesh
from estate_straight_bookcases import opaque_nearest_fill

K = 78.383666
NAMES = {"robin_furniture01_46", "robin_furniture01_47"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    mirror = name.endswith("_46")
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    if mirror:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            src.size,
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST,
        )
    solid = opaque_nearest_fill(src)

    def field(label, bounds):
        key = f"{name}_{label}"
        images[key] = solid.crop(bounds)
        return key

    stone = field("stone", (71, 165, 88, 191))
    light_stone = field("light_stone", (35, 181, 51, 203))
    teal = field("plinth_band", (76, 219, 80, 221))
    porcelain = field("cap", (38, 134, 44, 137))
    hair = field("hair", (55, 76, 60, 80))
    shadow = field("hair_shade", (68, 84, 72, 90))
    skin = field("skin", (53, 99, 57, 102))
    blouse = field("blouse", (49, 121, 52, 128))
    aqua = field("tie", (57, 124, 59, 129))
    gold = field("pin", (64, 128, 67, 130))
    black = field("fastener", (52, 133, 54, 136))
    src_key = f"{name}_bust_paint"
    images[src_key] = solid
    mesh = Mesh()

    def uv(p):
        x, y, z = p
        return ((63.5 + 64 * (x - y)) / 127, (223.5 + 32 * (x + y) - K * z) / 255)

    def loft(rows, key, sides=16):
        rings = []
        for z, cx, cy, rx, ry in rows:
            rings.append(
                [
                    (
                        cx + rx * math.cos(math.tau * j / sides),
                        cy + ry * math.sin(math.tau * j / sides),
                        z,
                    )
                    for j in range(sides)
                ]
            )
        mesh.face(rings[0][::-1], key)
        mesh.face(rings[-1], key)
        for lo, hi in zip(rings, rings[1:]):
            for k in range(sides):
                n = (k + 1) % sides
                mesh.face([lo[k], lo[n], hi[n], hi[k]], key)

    def oval(x, y, z, rx, ry, rz, key, sides=10, rings=5):
        mesh.ellipsoid(x, y, z, rx, ry, rz, key, sides=sides, rings=rings)

    def pedestal(z0, z1, half, key):
        mesh.box(-half, half, -half, half, z0, z1, key)
        for k in (-6, -5, -4, -3, -2, -1):
            p, _, _ = mesh.faces[k]
            mat = key
            if k in (-3, -1, -5):
                mesh.faces[k] = (p, src_key, [uv(v) for v in p])
            else:
                mesh.faces[k] = (p, mat, [(0, 1), (0, 0), (1, 0), (1, 1)])

    pedestal(0, 0.083, 0.248, light_stone)
    pedestal(0.083, 0.107, 0.248, porcelain)
    pedestal(0.107, 0.207, 0.241, teal)
    pedestal(0.207, 1.142, 0.248, stone)
    # Keep the stone behind the physical label free of its baked lettering.
    front_key = name + "_unlabelled_stone"
    clean = solid.copy()
    for sx in range(36, 58):
        for sy in range(148, 169):
            row = sy - 0.5 * (sx - 36)
            if 148.5 <= row <= 160:
                clean.putpixel((sx, sy), solid.getpixel((sx, sy + 30)))
    images[front_key] = clean
    pts, _, tex = mesh.faces[-3]
    mesh.faces[-3] = (pts, front_key, tex)
    # Exclude the silhouette above the top from the stone seen behind the sculpture.
    pts, _, _ = mesh.faces[-5]
    mesh.faces[-5] = (pts, porcelain, [(0, 1), (0, 0), (1, 0), (1, 1)])
    # The source face contains the plaque. A matching raised face gives the plate its edge.
    plate = field("plaque", (42, 156, 48, 158))
    mesh.box(-0.170, 0.111, 0.248, 0.254, 0.862, 0.965, black)
    mesh.box(-0.165, 0.107, 0.254, 0.259, 0.871, 0.960, plate)
    first_bust = len(mesh.faces)
    loft(
        [
            (1.142, 0, 0, 0.173, 0.143),
            (1.184, 0, 0.005, 0.236, 0.158),
            (1.305, 0, -0.024, 0.255, 0.133),
            (1.370, 0, -0.023, 0.180, 0.116),
            (1.417, 0, -0.016, 0.100, 0.087),
        ],
        blouse,
    )
    loft(
        [
            (1.37, 0, -0.018, 0.086, 0.085),
            (1.46, 0, -0.004, 0.078, 0.077),
            (1.52, 0, 0.012, 0.092, 0.083),
        ],
        skin,
    )
    loft(
        [
            (1.468, 0, 0.074, 0.034, 0.042),
            (1.509, 0, 0.066, 0.080, 0.085),
            (1.57, 0, 0.040, 0.132, 0.121),
            (1.652, 0, 0.023, 0.159, 0.150),
            (1.754, 0, 0, 0.170, 0.163),
            (1.846, 0, -0.010, 0.143, 0.138),
        ],
        skin,
    )
    oval(0, 0.169, 1.592, 0.034, 0.039, 0.030, skin)
    # A single hair cap follows the dipped hairline around the face and nape.
    rings = []
    for level, rad in (
        (0, 0.91),
        (0.30, 1),
        (0.63, 0.93),
        (0.84, 0.70),
        (0.97, 0.32),
        (1, 0.04),
    ):
        ring = []
        for k in range(24):
            a = k * math.tau / 24
            low = 1.519 + 0.167 * max(0, math.sin(a)) + 0.012 * math.cos(3 * a)
            z = low + (1.965 - low) * level
            ring.append(
                (0.194 * rad * math.cos(a), -0.012 + 0.184 * rad * math.sin(a), z)
            )
        rings.append(ring)
    mesh.face(rings[0][::-1], shadow)
    mesh.face(rings[-1], hair)
    for lo, hi in zip(rings, rings[1:]):
        for k in range(24):
            n = (k + 1) % 24
            mesh.face([lo[k], lo[n], hi[n], hi[k]], hair)
    # Taper the stone hair at the nape and carry the combed strands around both sides.
    for j in range(11):
        a = math.pi * (0.95 + j * 0.107)
        ca, sa = math.cos(a), math.sin(a)
        tip = 1.494 + 0.018 * math.cos(2 * a) + 0.014 * (j % 3)
        loft(
            [
                (tip, 0.163 * ca, -0.012 + 0.155 * sa, 0.008, 0.007),
                (tip + 0.040, 0.177 * ca, -0.012 + 0.168 * sa, 0.038, 0.027),
                (1.665, 0.183 * ca, -0.012 + 0.176 * sa, 0.050, 0.038),
                (1.769, 0.176 * ca, -0.012 + 0.172 * sa, 0.046, 0.031),
                (1.834, 0.165 * ca, -0.011 + 0.166 * sa, 0.028, 0.024),
            ],
            hair,
            7,
        )
    for j, (x, tip) in enumerate(
        (
            (-0.158, 1.635),
            (-0.098, 1.601),
            (-0.033, 1.603),
            (0.034, 1.628),
            (0.101, 1.655),
            (0.152, 1.670),
        )
    ):
        y = 0.165 * (1 - (x / 0.205) ** 2) ** 0.5
        loft(
            [
                (tip, x + 0.020, y + 0.018, 0.007, 0.008),
                (tip + 0.045, x + 0.005, y + 0.032, 0.029, 0.020),
                (1.779, x - 0.020, y + 0.021, 0.044, 0.027),
                (1.844, x - 0.032, y - 0.005, 0.046, 0.038),
                (1.906, x * 0.74, y * 0.63, 0.027, 0.027),
            ],
            hair,
            7,
        )
    # The coiled bun is seated on its dark clasp; the coil faces outward.
    oval(0.155, -0.059, 1.802, 0.073, 0.077, 0.085, black)
    oval(0.216, -0.080, 1.817, 0.080, 0.110, 0.112, hair, 16, 8)
    coil = []
    for k in range(19):
        a = k * math.tau * 1.21 / 18
        radius = 0.074 * (1 - 0.78 * k / 18)
        coil.append(
            (
                0.265 + 0.026 * k / 18,
                -0.080 + radius * math.cos(a),
                1.817 + radius * math.sin(a),
            )
        )
    for a, b in zip(coil, coil[1:]):
        mesh.segment(a, b, 0.012, hair, 5)
    oval(-0.143, -0.041, 1.900, 0.047, 0.076, 0.047, black)
    oval(-0.149, -0.044, 1.919, 0.054, 0.075, 0.045, hair)
    # The shirt collar wraps over the back of the neck into the two lapels.
    loft(
        [
            (1.360, 0, -0.016, 0.118, 0.093),
            (1.382, 0, -0.018, 0.119, 0.096),
            (1.410, 0, -0.017, 0.097, 0.078),
        ],
        porcelain,
    )
    for sign in (-1, 1):
        loft(
            [
                (1.247, 0.098 * sign, 0.108, 0.015, 0.014),
                (1.304, 0.122 * sign, 0.093, 0.043, 0.017),
                (1.388, 0.057 * sign, 0.070, 0.031, 0.016),
            ],
            porcelain,
            8,
        )
    loft(
        [
            (1.158, -0.006, 0.141, 0.028, 0.010),
            (1.202, -0.006, 0.159, 0.035, 0.013),
            (1.342, 0, 0.119, 0.019, 0.010),
            (1.381, 0, 0.092, 0.026, 0.011),
        ],
        aqua,
        8,
    )
    oval(0.115, 0.104, 1.269, 0.037, 0.009, 0.010, gold)
    oval(-0.004, 0.153, 1.188, 0.014, 0.009, 0.016, black)
    # Only outward camera-facing facets carry observed facial and garment details.
    for i in range(first_bust, len(mesh.faces)):
        pts, key, tex = mesh.faces[i]
        a, b, c = pts[:3]
        ab = [b[k] - a[k] for k in range(3)]
        ac = [c[k] - a[k] for k in range(3)]
        nx = ab[1] * ac[2] - ab[2] * ac[1]
        ny = ab[2] * ac[0] - ab[0] * ac[2]
        nz = ab[0] * ac[1] - ab[1] * ac[0]
        length = math.sqrt(nx * nx + ny * ny + nz * nz)
        if 0.612 * (nx + ny) + 0.5 * nz > length * 0.24:
            coords = [uv(v) for v in pts]
            if all(
                src.getpixel((round(u * 127), round(v * 255)))[3] > 180
                for u, v in coords
            ):
                mesh.faces[i] = (pts, src_key, coords)
    # Give unobserved hair facets a continuous grain aligned with the fall of the hair.
    grain = field("combed_hair", (55, 75, 66, 86))
    for i in range(first_bust, len(mesh.faces)):
        pts, key, tex = mesh.faces[i]
        if key == hair:
            tex = [
                (
                    0.10 + 0.8 * ((math.atan2(y + 0.012, x) / (math.tau) + 0.50) % 1),
                    max(0.02, min(0.98, (1.969 - z) / 0.49)),
                )
                for x, y, z in pts
            ]
            mesh.faces[i] = (pts, grain, tex)
    mesh.smooth({grain, hair, blouse, skin, shadow})
    if mirror:
        other = Mesh()
        for i, (pts, key, tex) in enumerate(mesh.faces):
            normals = mesh.face_normals.get(i)
            other.face(
                [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in pts[::-1]],
                key,
                tex[::-1],
                [(y, x, z) for x, y, z in normals[::-1]] if normals else None,
            )
        mesh = other
    return (
        mesh,
        "Painted bust with swept fringe and a coiled side bun above a banded stone display pedestal.",
    )
