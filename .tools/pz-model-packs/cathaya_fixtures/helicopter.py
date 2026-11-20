"""Physical tabletop helicopter with a shaped cabin, wheels and slender rotors."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_helicopter_full_"
NAMES = tuple(f"cathaya_furniture_01_{i}" for i in range(50, 54))
K = 78.383666


def loc(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return (s + d) / 2, (s - d) / 2, z


def hull(m):
    # Nose, cabin shoulder, cargo body and tapered tail-boom stations.
    sections = (
        (-7.8, 246.0, 0.145, 0.020, 0.027),
        (-5.8, 240.5, 0.160, 0.105, 0.075),
        (2.1, 233.7, 0.175, 0.146, 0.111),
        (11.3, 229.4, 0.188, 0.163, 0.128),
        (22.4, 222.4, 0.196, 0.178, 0.139),
        (32.6, 216.8, 0.205, 0.159, 0.136),
        (43.0, 212.9, 0.205, 0.150, 0.130),
        (52.4, 209.3, 0.210, 0.083, 0.085),
        (67.2, 207.6, 0.236, 0.044, 0.048),
        (82.3, 204.7, 0.270, 0.035, 0.037),
        (94.3, 201.1, 0.305, 0.031, 0.034),
        (101.2, 192.4, 0.387, 0.025, 0.030),
    )
    sides = 12
    rows = []
    for u, v, z, width, height in sections:
        x, y, _ = loc(u + 1.35, v + 4.1 + (u + 8) * 0.027, z)
        rows.append(
            [
                (
                    x + width * math.cos(a * math.tau / sides),
                    y,
                    z + height * math.sin(a * math.tau / sides),
                )
                for a in range(sides)
            ]
        )
    m.face(rows[0][::-1], PREFIX + "body")
    for ring_index, (first, second) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            role = (
                "glass"
                if ring_index in (1, 2, 3) and i in (0, 1, 2, 3, 4, 5)
                else "body"
            )
            m.face([first[i], first[j], second[j]], PREFIX + role)
            m.face([first[i], second[j], second[i]], PREFIX + role)
    m.face(rows[-1], PREFIX + "body")


def rotor(m, a, b, width, thickness, role):
    ax, ay, az = a
    bx, by, bz = b
    horizontal = math.hypot(bx - ax, by - ay)
    vx, vy = (-(by - ay) / horizontal * width / 2, (bx - ax) / horizontal * width / 2)
    corners = [
        (ax - vx, ay - vy, az),
        (bx - vx, by - vy, bz),
        (bx + vx, by + vy, bz),
        (ax + vx, ay + vy, az),
    ]
    top = [(x, y, z + thickness) for x, y, z in corners]
    m.face(corners[::-1], PREFIX + role)
    m.face(top, PREFIX + role)
    for i in range(4):
        j = (i + 1) % 4
        m.face([corners[i], corners[j], top[j], top[i]], PREFIX + role)


def wheel(m, x, y, radius, width):
    edges = []
    for xx in (x - width / 2, x + width / 2):
        edges.append(
            [
                (
                    xx,
                    y + radius * math.cos(a * math.tau / 12 + math.pi / 12),
                    radius
                    * (
                        math.cos(math.pi / 12)
                        + math.sin(a * math.tau / 12 + math.pi / 12)
                    ),
                )
                for a in range(12)
            ]
        )
    a, b = edges
    key = PREFIX + "rubber"
    m.face(a[::-1], key)
    m.face(b, key)
    for i in range(12):
        j = (i + 1) % 12
        m.face([a[i], a[j], b[j], b[i]], key)


def model():
    m = Mesh()
    hull(m)
    center = loc(33, 212, 0.467)
    x, y, z = center
    m.segment(loc(34, 222, 0.205), (x, y, z + 0.028), 0.027, PREFIX + "hardware", 9)
    m.frustum(x, y, z - 0.021, 0.061, 0.045, 0.045, PREFIX + "hardware", 12)
    for u, v in ((-38, 245), (83, 181), (-22, 188.5), (89, 240)):
        rotor(m, center, loc(u, v, z), 0.037, 0.011, "rotor")
    ax = loc(101.4, 201.3, 0.365)
    top = loc(108.4, 171.3, 0.640)
    rotor(m, ax, top, 0.057, 0.047, "body")
    a = loc(82, 198.1, 0.346)
    b = loc(111, 210.6, 0.335)
    rotor(m, a, b, 0.081, 0.022, "body")
    x, y, z = loc(104, 181.6, 0.516)
    fin_center = tuple((a + b) / 2 for a, b in zip(ax, top))
    m.segment(fin_center, (x - 0.009, y, z), 0.016, PREFIX + "hardware", 7)
    m.segment((x - 0.095, y, z), (x + 0.107, y, z), 0.014, PREFIX + "hardware", 8)
    for a in (0.45, 2.54, 4.64):
        start = (x - 0.083 + (a - 0.45) * 0.0007, y, z)
        tip = (x - 0.083, y + 0.131 * math.cos(a), z + 0.131 * math.sin(a))
        rotor(m, start, tip, 0.023, 0.007, "rotor")
    x, y, _ = loc(16, 246, 0.052)
    for side in (-1, 1):
        xx = x + side * 0.096
        m.segment(
            (x + 0.002, y + 0.025, 0.148), (xx, y, 0.052), 0.017, PREFIX + "hardware", 7
        )
        wheel(m, xx, y, 0.052, 0.053)
    x, y, _ = loc(26, 244, 0.054)
    m.segment(
        (x, y, 0.054), (x - 0.019, y - 0.075, 0.206), 0.019, PREFIX + "hardware", 8
    )
    wheel(m, x, y, 0.054, 0.046)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    facing = props["Facing"]
    m = model()
    if facing == "E":
        m.faces = [
            ([(y, x, z) for x, y, z in reversed(ps)], role, uv[::-1])
            for ps, role, uv in m.faces
        ]
    for role, rgb in (
        ("body", (81, 77, 65)),
        ("glass", (41, 48, 53)),
        ("rotor", (76, 73, 65)),
        ("hardware", (98, 94, 83)),
        ("rubber", (47, 47, 44)),
    ):
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))
    cells = ((0, 0), (0, 1)) if facing == "S" else ((0, 0), (1, 0))
    members = NAMES[2:][::-1] if facing == "S" else NAMES[:2]
    canvas = Image.new("RGBA", (128, 256))
    for sprite, (x, y) in zip(members, cells):
        v, im = source_art[sprite]
        x -= gx
        y -= gy
        canvas.alpha_composite(im, (v[4] + 64 * (x - y), v[5] + 32 * (x + y)))
    m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
    paint_observed_faces(m, name, (0, 0, 128, 256, 0, 0, 128, 256), canvas, images)
    return (
        m,
        "Tabletop helicopter with molded cabin and windows, supported tail boom, thin rotors, and landing wheels",
    )
