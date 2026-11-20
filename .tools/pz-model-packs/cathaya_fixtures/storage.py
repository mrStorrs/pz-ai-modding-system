"""Closed cases and open furniture from Cathaya's storage sprites."""

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_storage_measured_"
NAMES = tuple(f"cathaya_furniture_01_{i}" for i in (42, 43, 44, 45, 58, 59, 112, 113))


def add(m, x0, x1, y0, y1, z0, z1, role):
    m.box(x0, x1, y0, y1, z0, z1, PREFIX + role)


def cabinet():
    m = Mesh()
    x0, x1, y0, y1 = -0.339, 1.126, -0.363, 0.363
    height = 2.106
    add(
        m,
        x0 - 0.020,
        x1 + 0.018,
        y0 - 0.016,
        y1 + 0.002,
        height - 0.055,
        height,
        "dark_wood",
    )
    add(m, x0 - 0.012, x0 + 0.039, y0, y1 - 0.009, 0, height - 0.018, "dark_wood")
    add(m, x1 - 0.041, x1 + 0.012, y0, y1 - 0.008, 0, height - 0.023, "dark_wood")
    add(
        m,
        x0 + 0.021,
        x1 - 0.018,
        y0 - 0.008,
        y0 + 0.033,
        0.044,
        height - 0.024,
        "dark_wood",
    )
    add(m, x0 + 0.026, x1 - 0.025, y0 + 0.015, y1 - 0.017, 0.005, 0.091, "dark_wood")
    seam = 0.393
    for left, right in ((x0 + 0.041, seam - 0.009), (seam + 0.005, x1 - 0.043)):
        add(m, left, right, y1 - 0.051, y1 - 0.008, 0.062, 2.016, "steel")
        add(m, left + 0.015, right - 0.015, y1 - 0.015, y1 + 0.001, 0.079, 0.995, "tan")
        add(m, left + 0.015, right - 0.015, y1 - 0.017, y1 + 0.003, 1.023, 1.989, "tan")
        center = (left + right) / 2
        window_x = center + (0.088 if center < seam else -0.088)
        add(
            m,
            window_x - 0.058,
            window_x + 0.058,
            y1 + 0.001,
            y1 + 0.009,
            1.159,
            1.884,
            "steel",
        )
        add(
            m,
            window_x - 0.048,
            window_x + 0.046,
            y1 + 0.006,
            y1 + 0.012,
            1.174,
            1.865,
            "pane",
        )
        pull = center + (-0.126 if center < seam else 0.127)
        add(
            m,
            pull - 0.176,
            pull + 0.086,
            y1 + 0.002,
            y1 + 0.038,
            1.908,
            1.964,
            "dark_wood",
        )
    return m


def crate():
    m = Mesh()
    left, right, rear, front = -0.390, 0.416, -0.338, 0.388
    for x in (left, right - 0.072):
        for y in (rear, front - 0.057):
            add(m, x, x + 0.072, y, y + 0.060, 0, 0.330, "oak")
    add(
        m,
        left + 0.026,
        right - 0.021,
        rear + 0.026,
        front - 0.019,
        0.183,
        0.232,
        "blue",
    )
    for y in (rear + 0.008, front - 0.058):
        add(m, left + 0.012, right - 0.012, y, y + 0.062, 0.164, 0.332, "oak")
    for x in (left + 0.009, right - 0.063):
        add(m, x, x + 0.065, rear + 0.025, front - 0.023, 0.157, 0.349, "oak")
        add(m, x + 0.004, x + 0.060, rear + 0.012, rear + 0.066, 0.313, 0.994, "oak")
        add(m, x + 0.009, x + 0.052, front - 0.139, front - 0.075, 0.309, 0.898, "oak")
        add(m, x + 0.002, x + 0.063, rear + 0.017, front - 0.027, 0.842, 0.999, "oak")
    add(
        m,
        left + 0.019,
        right - 0.017,
        rear + 0.026,
        rear + 0.081,
        0.314,
        0.947,
        "pegboard",
    )
    add(m, left + 0.005, right - 0.007, rear - 0.004, rear + 0.068, 0.961, 1.041, "oak")
    return m


def fridge():
    m = Mesh()
    left, right, rear, front = -0.529, 0.474, -0.409, 0.109
    top = 1.642
    for a, b in ((left, left + 0.046), (right - 0.048, right)):
        add(m, a, b, rear + 0.007, front - 0.023, 0.101, top - 0.028, "body")
    add(m, left + 0.013, right - 0.010, rear, rear + 0.041, 0.113, top - 0.027, "body")
    add(
        m,
        left - 0.004,
        right + 0.004,
        rear - 0.004,
        front + 0.005,
        top - 0.063,
        top,
        "body",
    )
    add(
        m,
        left + 0.013,
        right - 0.015,
        rear + 0.024,
        front - 0.025,
        0.048,
        0.180,
        "body",
    )
    add(m, left + 0.009, right - 0.022, rear + 0.014, front - 0.014, 0, 0.127, "plinth")
    for z in (0.213, 0.650, 1.111):
        add(
            m,
            left + 0.033,
            right - 0.037,
            rear + 0.031,
            front - 0.043,
            z - 0.019,
            z + 0.003,
            "cool",
        )
    for a, b in ((left + 0.011, left + 0.057), (right - 0.063, right - 0.010)):
        add(m, a, b, front - 0.035, front + 0.014, 0.157, top - 0.041, "frame")
    for z in (0.170, 1.124, top - 0.056):
        add(
            m,
            left + 0.034,
            right - 0.033,
            front - 0.031,
            front + 0.012,
            z - 0.021,
            z + 0.016,
            "frame",
        )
    for lo, hi in ((0.181, 1.122), (1.126, top - 0.055)):
        add(
            m, left + 0.052, right - 0.054, front - 0.004, front + 0.006, lo, hi, "cool"
        )
    x = left + 0.039
    m.segment(
        (x, front + 0.041, 0.794), (x, front + 0.041, 1.151), 0.015, PREFIX + "steel", 8
    )
    for z in (0.799, 1.144):
        m.segment(
            (x, front - 0.005, z), (x, front + 0.045, z), 0.012, PREFIX + "steel", 7
        )
    return m


def flipped(m, dx, dy):
    out = Mesh()
    for ps, key, uv in m.faces:
        out.face([(y + dx, x + dy, z) for x, y, z in reversed(ps)], key, uv[::-1])
    return out


def fit(m, sx, sy, sz, dx=0, dy=0, px=0, py=0):
    m.faces = [
        (
            [
                (px + (x - px) * sx + dx, py + (y - py) * sy + dy, z * sz)
                for x, y, z in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in m.faces
    ]


def crate_finish(m, name, values, image, images):
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))

    def accept(key, pixel):
        r, g, b, _ = pixel
        if key.endswith("_blue"):
            return b > r * 1.07
        return r > b * 1.12

    finish_source_surfaces(
        m, canvas, images, PREFIX + name + "_", accept_source_pixel=accept
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    number = int(name.rsplit("_", 1)[1])
    facing = props["Facing"]
    for role, rgb in (
        ("dark_wood", (64, 44, 30)),
        ("oak", (149, 107, 64)),
        ("pegboard", (160, 130, 92)),
        ("steel", (116, 111, 103)),
        ("pane", (74, 76, 76)),
        ("tan", (201, 160, 102)),
        ("blue", (83, 103, 122)),
        ("body", (67, 63, 60)),
        ("frame", (48, 46, 43)),
        ("cool", (155, 177, 184)),
        ("plinth", (38, 34, 30)),
    ):
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if number in (42, 43, 44, 45):
        m = cabinet()
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        if facing == "E":
            m = flipped(m, -0.034, 0.087)
            fit(m, 0.975, 1.008, 1.025, 0.107, -0.008, py=0.5)
            members = (43, 42)
            cells = ((0, 0), (0, 1))
        else:
            fit(m, 1.049, 0.886, 1, dy=-0.033, px=0.5)
            members = (44, 45)
            cells = ((0, 0), (1, 0))
        canvas = Image.new("RGBA", (128, 256))
        for number, (x, y) in zip(members, cells):
            v, im = source_art[f"cathaya_furniture_01_{number}"]
            x -= gx
            y -= gy
            canvas.alpha_composite(im, (v[4] + 64 * (x - y), v[5] + 32 * (x + y)))
        m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
        values, image = (0, 0, 128, 256, 0, 0, 128, 256), canvas
        label = "Paired steel locker doors with inlaid windows and handles in a continuous wood cabinet"
    elif number in (58, 59):
        m = fridge()
        if facing == "E":
            m = flipped(m, 0, 0)
            fit(m, 0.942, 0.984, 1.008)
        else:
            fit(m, 0.984, 0.974, 1)
        label = "Display fridge with recessed shelves, inset panes, supported handles and exact cabinet graphics"
    else:
        m = crate()
        if facing == "E":
            m = flipped(m, 0, 0.012)
            fit(m, 0.877, 1.188, 1)
        else:
            fit(m, 1.181, 0.836, 1, 0.016)
        label = "Open wooden crate with inset blue base, raised backboard, empty sides and integral legs"
        crate_finish(m, name, values, image, images)
        return m, label
    paint_observed_faces(m, name, values, image, images)
    return m, label
