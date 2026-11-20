"""Fitted Constown cabinets, toolboxes, vault and two-tile shelving."""

from math import cos, sin, tau
from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "Constown42"
PREFIX = "pineville_containers_"
NAMES = tuple(PREFIX + str(i) for i in (*range(4, 8), *range(12, 24), *range(32, 48)))
ROTATION = {"S": 0, "E": -90, "N": 180, "W": 90}
PALETTE = {
    "olive": (100, 103, 85),
    "olive_door": (108, 108, 91),
    "rust_red": (117, 63, 56),
    "red_door": (127, 68, 61),
    "oxide": (128, 48, 52),
    "drawer_red": (131, 53, 52),
    "seam": (46, 42, 37),
    "matte_steel": (124, 122, 114),
    "lock_steel": (158, 154, 140),
    "chrome": (168, 165, 155),
    "cold_white": (196, 195, 186),
    "inner_white": (113, 136, 141),
    "vault": (66, 66, 64),
    "vault_door": (77, 76, 73),
    "wheel": (44, 43, 40),
    "oak_pale": (166, 153, 116),
    "oak_surface": (193, 179, 139),
    "oak_dark": (128, 114, 84),
}
FITS = {
    16: (1.049, 0.951, 1.0, 0.0, 0.0, 0.01485, 0.02925),
    17: (1.001, 1.016, 0.984, 0.0, 0.0, 0.02205, 0.02925),
    18: (0.982, 1.05, 0.927, -0.032, 0.0, -0.03015, 0.0),
    19: (1.0, 1.0, 0.992, 0.0, 0.0, 0.06615, 0.02925),
    32: (1.032, 1.05, 1.0, 0.0, -0.065, 0.0297, 0.02925),
    33: (1.082, 0.917, 0.984, -0.032, 0.016, -0.0297, -0.0144),
    34: (0.992, 1.024, 0.992, -0.008, 0.0, -0.04815, -0.04095),
    35: (1.14, 0.893, 1.0, 0.0, 0.0, -0.0036, -0.081),
    36: (0.967, 1.082, 1.008, 0.0, 0.033, 0.00765, 0.02205),
    37: (1.099, 0.878, 1.0, 0.016, 0.0, 0.03015, -0.03285),
    38: (1.017, 1.0, 1.05, 0.0, 0.0, 0.0, 0.0),
    39: (0.99, 0.985, 1.0, -0.033, -0.033, -0.0666, -0.02205),
}

GROUPS = {}
for start in (40, 42, 44, 46):
    west = start in (42, 46)
    order = (start + 1, start) if west else (start, start + 1)
    names = tuple(PREFIX + str(i) for i in order)
    for name in names:
        GROUPS[name] = (names, west)


SHELF_FITS = {
    "pineville_containers_40": (
        (1.082, 0.86, 1.0, -0.065, 0.0, 0.01845, 0.0),
        (0.5, 0),
    ),
    "pineville_containers_41": (
        (1.082, 0.86, 1.0, -0.065, 0.0, 0.01845, 0.0),
        (0.5, 0),
    ),
    "pineville_containers_42": (
        (0.927, 1.065, 0.984, -0.024, -0.04, 0.00765, -0.0072),
        (0, 0.5),
    ),
    "pineville_containers_43": (
        (0.927, 1.065, 0.984, -0.024, -0.04, 0.00765, -0.0072),
        (0, 0.5),
    ),
    "pineville_containers_44": (
        (1.057, 0.993, 1.016, -0.032, -0.065, 0.0, 0.0369),
        (0.5, 0),
    ),
    "pineville_containers_45": (
        (1.057, 0.993, 1.016, -0.032, -0.065, 0.0, 0.0369),
        (0.5, 0),
    ),
    "pineville_containers_46": (
        (1.058, 1.041, 0.967, -0.098, -0.065, 0.01845, -0.0036),
        (0, 0.5),
    ),
    "pineville_containers_47": (
        (1.058, 1.041, 0.967, -0.098, -0.065, 0.01845, -0.0036),
        (0, 0.5),
    ),
}


def material(key):
    return "constown_cabinet_" + key


def box(m, x0, x1, y0, y1, z0, z1, key):
    m.box(x0, x1, y0, y1, z0, z1, material(key))


def line(m, a, b, r, key, sides=8):
    m.segment(a, b, r, material(key), sides)


def foot(m, x, y, r=0.046):
    # The wheel has a flat contact patch and a horizontal axle.
    def ring(side):
        return [
            (
                x + side * 0.018,
                y + r * cos(i * tau / 10),
                r * (sin(i * tau / 10) + 0.9510565163),
            )
            for i in range(10)
        ]

    a, b = ring(-1), ring(1)
    lowest = min(p[2] for p in a)
    a, b = ([(u, v, max(0, h - lowest)) for u, v, h in row] for row in (a, b))
    m.face(a[::-1], material("wheel"))
    for i in range(len(a)):
        j = (i + 1) % len(a)
        m.face((a[i], a[j], b[j], b[i]), material("wheel"))
    m.face(b, material("wheel"))


def hinge(m, x, y, z0, z1):
    box(m, x - 0.020, x + 0.020, y - 0.026, y + 0.026, z0, z1, "matte_steel")


def beveled(m, x0, x1, y0, y1, z0, z1, r, key):
    def ring(z, inset):
        a, b = x0 + inset, x1 - inset
        c, d = y0 + inset, y1 - inset
        t = max(r * 0.2, r - inset)
        return [
            (a + t, c, z),
            (b - t, c, z),
            (b, c + t, z),
            (b, d - t, z),
            (b - t, d, z),
            (a + t, d, z),
            (a, d - t, z),
            (a, c + t, z),
        ]

    rows = (ring(z0, r * 0.77), ring(z0 + r, 0), ring(z1 - r, 0), ring(z1, r * 0.77))
    key = material(key)
    m.face(rows[0][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face((a[i], a[j], b[j], b[i]), key)
    m.face(rows[-1], key)


def latch(m, x, y, z):
    box(m, x - 0.045, x + 0.045, y - 0.006, y + 0.015, z - 0.082, z + 0.058, "seam")
    box(
        m,
        x - 0.027,
        x + 0.027,
        y + 0.009,
        y + 0.022,
        z - 0.038,
        z + 0.041,
        "matte_steel",
    )
    box(m, x - 0.015, x + 0.015, y + 0.016, y + 0.031, z - 0.013, z + 0.012, "seam")


def sloped_roof(m, width, back, front, h, key):
    bevel = 0.144
    z0 = h - bevel - 0.025
    a, b, c, d = (
        (-width, back, z0),
        (width, back, z0),
        (width, front, z0),
        (-width, front, z0),
    )
    e, f, g, k = (
        (-width, back, h),
        (width, back, h),
        (width, front, h - bevel),
        (-width, front, h - bevel),
    )
    for face in (
        (d, c, b, a),
        (e, f, g, k),
        (a, b, f, e),
        (b, c, g, f),
        (c, d, k, g),
        (d, a, e, k),
    ):
        m.face(face, material(key))


def locker(n, facing):
    red = 12 <= n <= 15
    opened = 20 <= n <= 23
    body = "rust_red" if red else "olive"
    door = "red_door" if red else "olive_door"
    m = Mesh()
    rear = facing in ("N", "W")
    h = 1.85 if rear else 1.93
    x0, x1, back, front = -0.485, 0.485, -0.465, -0.087
    z_lid = h - 0.155
    box(m, x0, x1, back, front - 0.018, 0, 0.068, body)
    box(
        m,
        x0 + 0.008,
        x1 - 0.008,
        back + 0.004,
        back + 0.044,
        0.052,
        z_lid + 0.006,
        body,
    )
    for x in (x0 + 0.023, x1 - 0.024):
        box(
            m,
            x - 0.025,
            x + 0.025,
            back + 0.018,
            front + 0.007,
            0.056,
            z_lid + 0.007,
            body,
        )
    box(m, -0.019, 0.022, back + 0.021, front + 0.006, 0.043, z_lid + 0.008, body)
    sloped_roof(m, 0.485, back, front + 0.006, h, body)
    for lane in (-1, 1):
        x = lane * 0.251
        if opened and lane == -1:
            for z in (0.334, 1.395):
                box(
                    m,
                    x - 0.208,
                    x + 0.198,
                    back + 0.031,
                    front - 0.037,
                    z - 0.042,
                    z - 0.003,
                    body,
                )
            line(
                m,
                (x - 0.168, front - 0.100, 1.347),
                (x + 0.167, front - 0.100, 1.347),
                0.012,
                "matte_steel",
                6,
            )
            continue
        box(
            m,
            x - 0.211,
            x + 0.213,
            front - 0.033,
            front + 0.012,
            0.076,
            z_lid - 0.010,
            body,
        )
        beveled(
            m,
            x - 0.194,
            x + 0.197,
            front + 0.007,
            front + 0.018,
            0.099,
            z_lid - 0.031,
            0.004,
            door,
        )
        sign = -lane
        latch(m, x + sign * 0.113, front + 0.019, 0.925)
        for z in (0.148, z_lid - 0.108):
            box(
                m,
                x + lane * 0.188 - 0.018,
                x + lane * 0.188 + 0.018,
                front + 0.009,
                front + 0.027,
                z - 0.046,
                z + 0.035,
                "matte_steel",
            )
        for j in range(3):
            z = z_lid - 0.180 - j * 0.027
            box(
                m,
                x - 0.102,
                x + 0.097,
                front + 0.015,
                front + 0.022,
                z,
                z + 0.012,
                "seam",
            )
    return m.transformed(ROTATION[facing])


def display_locker(facing):
    m = Mesh()
    x, back, front, h = 0.456, -0.427, 0.175, 1.822
    box(m, -x, x, back, back + 0.053, 0.012, h - 0.020, "cold_white")
    for a in (-x + 0.024, x - 0.025):
        box(
            m,
            a - 0.024,
            a + 0.024,
            back + 0.025,
            front + 0.011,
            0,
            h - 0.021,
            "cold_white",
        )
    box(m, -x + 0.006, x - 0.006, back + 0.012, front + 0.010, 0, 0.081, "cold_white")
    box(
        m,
        -x - 0.007,
        x + 0.007,
        back - 0.008,
        front + 0.019,
        h - 0.061,
        h,
        "cold_white",
    )
    for z in (0.603, 1.147):
        box(
            m,
            -x + 0.036,
            x - 0.036,
            back + 0.043,
            front - 0.012,
            z - 0.043,
            z,
            "inner_white",
        )
    box(m, -0.023, 0.023, front - 0.032, front + 0.017, 0.624, h - 0.033, "cold_white")
    for sign in (-1, 1):
        x = sign * 0.222
        beveled(
            m,
            x - 0.205,
            x + 0.205,
            front - 0.029,
            front + 0.029,
            0.079,
            0.613,
            0.008,
            "cold_white",
        )
        for z in (0.594, 1.177):
            box(
                m,
                x - 0.204,
                x + 0.205,
                front - 0.015,
                front + 0.020,
                z,
                z + 0.022,
                "cold_white",
            )
        box(
            m,
            x - 0.205,
            x + 0.205,
            front - 0.005,
            front + 0.002,
            0.607,
            h - 0.050,
            "glass",
        )
        latch(m, x - sign * 0.147, front + 0.023, 0.542)
    return m.transformed(ROTATION[facing])


def toolbox(facing):
    m = Mesh()
    x0, x1, back, front = -0.480, 0.480, -0.497, 0.112
    box(m, x0 + 0.014, x1 - 0.014, back + 0.009, front - 0.012, 0.112, 0.166, "seam")
    beveled(m, x0, x1, back, front - 0.026, 0.154, 0.805, 0.024, "oxide")
    beveled(
        m,
        x0 - 0.011,
        x1 + 0.011,
        back - 0.009,
        front + 0.013,
        0.786,
        0.852,
        0.013,
        "drawer_red",
    )
    for i in range(4):
        z = 0.191 + i * 0.147
        box(
            m,
            x0 + 0.040,
            x1 - 0.041,
            front - 0.037,
            front + 0.012,
            z,
            z + 0.133,
            "drawer_red",
        )
        box(
            m,
            x0 + 0.078,
            x1 - 0.084,
            front + 0.006,
            front + 0.028,
            z + 0.092,
            z + 0.114,
            "chrome",
        )
    for x in (x0 + 0.106, x1 - 0.101):
        for y in (back + 0.120, front - 0.101):
            foot(m, x, y)
            box(m, x - 0.021, x + 0.021, y - 0.024, y + 0.024, 0.063, 0.161, "seam")
            line(m, (x - 0.039, y, 0.048), (x + 0.041, y, 0.048), 0.010, "chrome", 6)
    for x, sign in ((x0, -1), (x1, 1)):
        for y in (back + 0.133, back + 0.193):
            box(
                m,
                x - 0.008,
                x + 0.007,
                y - 0.014,
                y + 0.017,
                0.550,
                0.627,
                "matte_steel",
            )
            line(
                m,
                (x + sign * 0.002, y, 0.585),
                (x + sign * 0.036, y, 0.582),
                0.010,
                "lock_steel",
                6,
            )
        line(
            m,
            (x + sign * 0.034, back + 0.133, 0.582),
            (x + sign * 0.034, back + 0.193, 0.582),
            0.011,
            "chrome",
            6,
        )
    return m.transformed(ROTATION[facing])


def vault(facing):
    m = Mesh()
    x, y, front = 0.259, -0.391, 0.246
    beveled(m, -x, x, y, front - 0.024, 0, 0.968, 0.018, "vault")
    beveled(
        m,
        -x - 0.008,
        x + 0.008,
        y - 0.010,
        front + 0.004,
        0.949,
        0.996,
        0.012,
        "vault_door",
    )
    beveled(
        m,
        -x + 0.020,
        x - 0.019,
        front - 0.026,
        front + 0.030,
        0.028,
        0.923,
        0.016,
        "vault_door",
    )
    for z in (0.191, 0.744):
        hinge(m, x - 0.032, front + 0.024, z - 0.044, z + 0.056)
    cy = front + 0.058
    x = -0.025
    z = 0.579
    line(m, (x, front + 0.012, z), (x, cy + 0.027, z), 0.027, "matte_steel", 10)
    for i in range(4):
        a = i * tau / 4 + 0.36
        reach = 0.082
        tip = (x + reach * cos(a), cy, z + reach * sin(a))
        line(m, (x, cy, z), tip, 0.012, "chrome", 7)
        m.ellipsoid(*tip, 0.016, 0.016, 0.016, material("lock_steel"), 6, 2)
    line(
        m,
        (-0.107, front + 0.016, 0.743),
        (-0.107, front + 0.041, 0.743),
        0.028,
        "lock_steel",
        10,
    )
    return m.transformed(ROTATION[facing])


def boardcase(name, props, art):
    names, west = GROUPS[name]
    cells = ((0, 0), (0, 1)) if west else ((0, 0), (1, 0))
    gx, gy = cells[names.index(name)]
    back, front, h = -0.458, 0.052, 1.379
    m = Mesh()
    box(m, -0.466, 1.474, back, back + 0.045, 0.02, h, "oak_pale")
    box(m, -0.470, 1.470, back + 0.025, front - 0.013, 0, 0.079, "oak_dark")
    for x in (-0.458, 1.458):
        box(
            m,
            x - 0.027,
            x + 0.027,
            back + 0.024,
            front + 0.009,
            0.009,
            h + 0.032,
            "oak_pale",
        )
    for z in (0.076, 0.441, 0.760, 1.126, 1.367):
        box(m, -0.451, 1.450, back + 0.026, front - 0.001, z - 0.036, z, "oak_surface")
        box(
            m,
            -0.454,
            1.454,
            front - 0.016,
            front + 0.012,
            z - 0.041,
            z - 0.006,
            "oak_pale",
        )
    facing = props["Facing"]
    if facing == "E":
        m.faces = [([(-y, x, z) for x, y, z in ps], key, uv) for ps, key, uv in m.faces]
        # The source E facing is mirrored across the cell diagonal.
        m.faces = [
            ([(-x, y, z) for x, y, z in ps[::-1]], key, uv[::-1])
            for ps, key, uv in m.faces
        ]
    elif facing == "N":
        m.faces = [
            ([(x, -y, z) for x, y, z in ps[::-1]], key, uv[::-1])
            for ps, key, uv in m.faces
        ]
    elif facing == "W":
        m.faces = [([(-y, x, z) for x, y, z in ps], key, uv) for ps, key, uv in m.faces]
    (sx, sy, sz, dx, dy, tx, ty), (px, py) = SHELF_FITS[name]
    m.faces = [
        (
            [
                (
                    px + (x - px) * sx + dx + z * tx,
                    py + (y - py) * sy + dy + z * ty,
                    z * sz,
                )
                for x, y, z in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in m.faces
    ]
    canvas = Image.new("RGBA", (128, 256))
    for sprite, (x, y) in zip(names, cells):
        values, image = art[sprite]
        dx, dy = x - gx, y - gy
        canvas.alpha_composite(
            image, (values[4] + 64 * (dx - dy), values[5] + 32 * (dx + dy))
        )
    return partition(
        m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells}
    ), canvas


def make(owner, name, props, values, image, images, art):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    facing = props["Facing"]
    if n in range(40, 48):
        m, image = boardcase(name, props, art)
        values = (0, 0, 128, 256, 0, 0, 128, 256)
        description = "Joined two-cell VHS shelving with separate supported shelves and a continuous back"
    elif n in range(16, 20):
        m = display_locker(facing)
        description = "Fitted white metal display cabinet with a recessed upper bay and double lower doors"
    elif n in range(32, 36):
        m = toolbox(facing)
        description = "Rolling red tool chest with a beveled metal shell, four separate drawer fronts and grounded casters"
    elif n in range(36, 40):
        m = vault(facing)
        description = "Fitted grey vault with an inset door, raised hinges, lock and four-spoke handle"
    else:
        m = locker(n, facing)
        description = "Wall-seated twin locker with separate fitted doors and a shallow sloping roof"
        if n in range(20, 24):
            description = "Twin olive wall locker with a physically recessed open compartment and fitted shelves"
    if n in FITS:
        sx, sy, sz, dx, dy, tx, ty = FITS[n]
        m.faces = [
            (
                [
                    (x * sx + dx + z * tx, y * sy + dy + z * ty, z * sz)
                    for x, y, z in ps
                ],
                key,
                uv,
            )
            for ps, key, uv in m.faces
        ]
    for key, rgb in PALETTE.items():
        images.setdefault(material(key), Image.new("RGBA", (1, 1), (*rgb, 255)))
    if n in range(16, 20):
        images.setdefault(
            material("glass"), Image.new("RGBA", (1, 1), (144, 175, 184, 34))
        )
    paint_observed_faces(m, name, values, image, images, {material(k) for k in PALETTE})
    return m, description
