"""Source-fitted mailboxes, waste containers, advert stands and street props."""

import math
from statistics import median

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "42Grapeseed"
SHEET = "misc_street_details_01_"
PREFIX = "grapeseed_street_furniture_"
K = 78.383666
FITS = {
    16: (1.066, 1.0, 1.033, 0.0, 0.0),
    17: (0.935, 0.86, 1.017, 0.0, 0.0),
    18: (1.057, 1.033, 1.033, 0.0, 0.0),
    19: (1.097, 1.09, 1.016, 0.0, 0.0),
    20: (1.033, 1.131, 1.033, 0.0, 0.0),
    21: (1.148, 1.025, 1.033, 0.0, 0.0),
    22: (1.033, 1.115, 1.033, 0.0, 0.0),
    23: (1.131, 1.082, 1.0, 0.0, 0.0),
    24: (1.0, 0.999, 1.041, 0.0, 0.0),
    25: (1.155, 1.016, 1.033, 0.016, 0.0),
    26: (0.943, 1.0, 1.041, 0.0, 0.0),
    27: (1.155, 1.065, 1.0, 0.0, 0.0),
    28: (1.033, 0.967, 1.033, 0.0, 0.0),
    29: (1.082, 1.033, 1.033, 0.0, 0.0),
    30: (1.016, 0.959, 1.033, 0.0, 0.0),
    31: (1.132, 1.065, 1.016, 0.0, 0.0),
    33: (0.622, 0.622, 0.82, 0.008, 0.033),
    40: (1.402, 1.214, 1.378, -0.065, -0.065),
    41: (1.272, 1.328, 1.378, -0.065, -0.065),
    42: (1.41, 1.199, 1.378, -0.049, -0.066),
    43: (1.182, 1.393, 1.378, 0.0, 0.0),
    48: (0.9, 1.049, 0.952, -0.066, 0.0),
    49: (1.082, 0.903, 1.041, 0.033, 0.065),
    50: (0.876, 1.082, 0.999, 0.048, 0.13),
    51: (1.065, 0.885, 0.999, 0.057, 0.115),
    52: (1.1, 1.148, 1.163, 0.097, 0.065),
    53: (1.182, 1.197, 1.089, -0.05, 0.032),
    56: (1.264, 1.329, 1.33, 0.083, 0.083),
}
NAMES = tuple(SHEET + str(i) for i in (*range(16, 32), 33, *range(40, 54), 56))
DUMPSTER = {
    SHEET + str(i): (tuple(SHEET + str(j) for j in pair), west)
    for pair, west in (((45, 44), True), ((46, 47), False))
    for i in pair
}
PALETTE = {
    "post": (121, 91, 70),
    "metal": (105, 112, 114),
    "mold": (137, 130, 99),
    "flag": (165, 55, 42),
    "rim": (55, 57, 53),
    "olive": (101, 107, 74),
    "green": (76, 107, 81),
    "yellow": (148, 129, 56),
    "wheel": (49, 50, 49),
    "bag": (59, 61, 58),
    "bag_light": (75, 78, 72),
    "paper": (132, 132, 106),
    "brick": (143, 110, 54),
    "mortar": (104, 80, 54),
    "advert": (122, 105, 91),
    "surface": (169, 160, 135),
}


def add(m, bounds, role):
    m.box(*bounds, PREFIX + role)


def image_points(values, image):
    return [
        (x + values[4], y + values[5], r, g, b)
        for y in range(image.height)
        for x in range(image.width)
        for r, g, b, a in (image.getpixel((x, y)),)
        if a >= 128
    ]


def position(u, v, z=0):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def reflect(m, dx=0, dy=0):
    m.faces = [
        ([(y + dx, x + dy, z) for x, y, z in ps[::-1]], key, uv[::-1])
        for ps, key, uv in m.faces
    ]


def tube_box(m, lo, hi, section, body, endcap):
    a = [(lo, y, z) for y, z in section]
    b = [(hi, y, z) for y, z in section]
    m.face(a[::-1], PREFIX + endcap)
    m.face(b, PREFIX + endcap)
    for i in range(len(section)):
        j = (i + 1) % len(section)
        m.face([a[i], a[j], b[j], b[i]], PREFIX + body)


def mailbox_seat(m, xyz, size, facing, materials):
    x, y, z = xyz
    l = 0.302 * size
    w = 0.161 * size
    h = 0.212 * size
    section = [(-w, 0), (w, 0), (w, 0.052 * size)]
    for i in range(1, 8):
        a = math.pi * i / 8
        section.append((w * math.cos(a), 0.052 * size + h * math.sin(a)))
    section.append((-w, 0.052 * size))
    shell = Mesh()
    tube_box(shell, -l, l, section, "metal", "mold")
    tube_box(
        shell,
        -l - 0.014 * size,
        -l + 0.023 * size,
        [(a * 0.94, b * 0.95 + 0.004 * size) for a, b in section],
        "mold",
        "metal",
    )
    add(
        shell,
        (
            -l - 0.020 * size,
            -l - 0.005 * size,
            -w * 0.33,
            w * 0.34,
            0.045 * size,
            0.067 * size,
        ),
        "rim",
    )
    add(
        shell,
        (
            -l + 0.056 * size,
            l - 0.037 * size,
            -w * 0.72,
            w * 0.72,
            -0.027 * size,
            0.023 * size,
        ),
        "post",
    )
    # The pivot and the tab both sit toward the hinged door at the -X end.
    add(
        shell,
        (
            -l * 0.79,
            -l * 0.69,
            w - 0.009 * size,
            w + 0.028 * size,
            0.041 * size,
            0.278 * size,
        ),
        "flag",
    )
    add(
        shell,
        (
            -l * 0.77,
            -l * 0.32,
            w - 0.008 * size,
            w + 0.026 * size,
            0.224 * size,
            0.277 * size,
        ),
        "flag",
    )
    textured = Mesh()
    for points, key, uv in shell.faces:
        role = key.removeprefix(PREFIX)
        if role in ("metal", "mold"):
            if len({p[0] for p in points}) == 1:
                role = "door" if points[0][0] < 0 else "end"
                uv = [
                    (0.5 + py / (2 * w), 1 - pz / (0.264 * size))
                    for px, py, pz in points
                ]
            else:
                role = "shell"
                uv = [
                    (max(0, min(1, 0.5 + px / (2 * l))), 1 - pz / (0.264 * size))
                    for px, py, pz in points
                ]
        textured.face(points, materials.get(role, key), uv)
    m.add(textured.transformed(degrees=(180, -90, 0, 90)[facing], dx=x, dy=y, dz=z))


def mailbox_materials(n, image, images):
    # Each sprite has one of four camera facings, including an offset trimmed sprite.
    art = image.crop(
        image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    )
    facing = n % 4
    if facing % 2:
        art = art.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    def swatch(box):
        return art.crop(box).convert("RGB").convert("RGBA")

    start = 10
    end = 17 if facing == 1 else 26
    field = Image.new("RGBA", (end - start, 19))
    for u in range(field.width):
        x = start + u
        y = round((x - 8) * 0.5) + 1 + (3 if facing == 3 else 0)
        for v in range(field.height):
            field.putpixel((u, v), art.getpixel((x, y + v))[:3] + (255,))
    flag_x, flag_y = ((36, 9), (22, 18), (3, 11), (14, 1))[facing]
    post_x = 13 if facing < 2 else 15
    samples = {
        "shell": field,
        "end": field.crop((1, 6, 5, 10)) if facing < 2 else swatch((32, 23, 36, 26)),
        "door": swatch((32, 23, 36, 26)) if facing < 2 else field.crop((1, 6, 5, 10)),
        "post": swatch((post_x, 35, post_x + 3, art.height - 4)),
        "flag": swatch((flag_x, flag_y, flag_x + 1, flag_y + 2)),
    }
    keys = {role: f"{SHEET}{n}_{role}" for role in samples}
    images.update({keys[role]: patch for role, patch in samples.items()})
    return keys


def mailbox(n, values, image, images):
    m = Mesh()
    points = image_points(values, image)
    bottom = max(v for _, v, *_ in points)
    support = [u for u, v, *_ in points if v >= bottom - 3]
    foot_u = median(support) + 0.5
    foot_x, foot_y, _ = position(foot_u, bottom + 1)
    head_v = max(v for u, v, *_ in points if min(abs(u - s) for s in support) > 3) + 1
    head = [(u, v, r, g, b) for u, v, r, g, b in points if v <= head_v]
    left, right = min(u for u, *_ in head), max(u for u, *_ in head)
    top = min(v for _, v, *_ in head)
    size = (right - left + 1) / 60
    center_u = (left + right) / 2 + 0.5
    c = (center_u - foot_u) / 128
    head_x, head_y = foot_x + c, foot_y - c
    h = (224 + 32 * (head_x + head_y) - (top + head_v) / 2) / K - 0.128 * size
    radius = max(0.014, min(0.043, (max(support) - min(support) + 1) / 256))
    add(
        m,
        (
            foot_x - radius,
            foot_x + radius,
            foot_y - radius,
            foot_y + radius,
            0,
            h + 0.012,
        ),
        "post",
    )
    materials = mailbox_materials(n, image, images)
    for i, (points, _, uv) in enumerate(m.faces):
        across = 0 if len({p[0] for p in points}) > 1 else 1
        center = (foot_x, foot_y)[across]
        uv = [
            (0.5 + (p[across] - center) / (2 * radius), 1 - p[2] / (h + 0.012))
            for p in points
        ]
        m.faces[i] = points, materials["post"], [(max(0, min(1, u)), v) for u, v in uv]
    mailbox_seat(m, (head_x, head_y, h), size, n % 4, materials)
    return m


def container(color):
    m = Mesh()
    add(m, (-0.398, 0.408, -0.328, 0.326, 0, 0.838), color)
    add(m, (-0.443, 0.441, -0.349, 0.354, 0.062, 0.157), color)
    for z in (0.328, 0.674, 0.851):
        add(m, (-0.438, 0.437, -0.355, 0.357, z - 0.028, z + 0.035), color)
    add(m, (-0.419, 0.423, -0.334, 0.337, 0.848, 0.915), color)
    for j in range(3):
        x = -0.389 + j * 0.256
        add(m, (x, x + 0.250, -0.307, 0.302, 0.907, 0.972), "rim")
        add(m, (x + 0.037, x + 0.214, -0.273, 0.271, 0.958, 0.982), "rim")
    for x in (-0.211, 0.214):
        m.segment(
            (x - 0.041, 0.264, 1.003),
            (x + 0.041, 0.264, 1.003),
            0.018,
            PREFIX + "rim",
            7,
        )
        for y in (x - 0.039, x + 0.038):
            m.segment((y, 0.261, 0.968), (y, 0.264, 1.010), 0.014, PREFIX + "rim", 7)
    return m


def dumpster():
    m = Mesh()
    add(m, (-0.453, 1.367, -0.437, 0.428, 0, 1.088), "yellow")
    for z in (0.081, 0.455, 0.893, 1.093):
        add(m, (-0.474, 1.392, -0.461, 0.452, z - 0.034, z + 0.036), "yellow")
    for x in (-0.459, 1.357):
        for y in (-0.385, 0.356):
            add(m, (x - 0.019, x + 0.035, y - 0.061, y + 0.065, 0.061, 1.101), "yellow")
    for j in range(6):
        x = -0.452 + j * 0.303
        sect = [
            (-0.403, 1.081),
            (0.403, 1.081),
            (0.403, 1.144),
            (0.276, 1.197),
            (0.130, 1.235),
            (-0.039, 1.252),
            (-0.220, 1.229),
            (-0.349, 1.183),
            (-0.403, 1.125),
        ]
        tube_box(m, x, x + 0.296, sect, "rim", "rim")
    return m


def wheelie(n):
    m = Mesh()
    rows = (
        (0.030, 0.195),
        (0.080, 0.261),
        (0.666, 0.327),
        (0.733, 0.347),
        (0.730, 0.291),
        (0.683, 0.280),
        (0.113, 0.211),
    )
    rings = [
        [
            (r * math.cos(i * math.tau / 12), 0.90 * r * math.sin(i * math.tau / 12), z)
            for i in range(12)
        ]
        for z, r in rows
    ]
    m.face(rings[0][::-1], PREFIX + "green")
    for a, b in zip(rings, rings[1:]):
        for i in range(12):
            j = (i + 1) % 12
            m.face([a[i], a[j], b[j], b[i]], PREFIX + "green")
    m.face(rings[-1], PREFIX + "rim")
    add(m, (-0.150, 0.150, 0.106, 0.201, 0, 0.058), "green")
    for x in (-0.23, 0.23):
        m.segment(
            (x - 0.035, -0.181, 0.078),
            (x + 0.032, -0.181, 0.078),
            0.073,
            PREFIX + "wheel",
            10,
        )
        m.segment(
            (x * 0.74, -0.174, 0.077), (x, -0.181, 0.076), 0.026, PREFIX + "rim", 7
        )
    for j, (x, y, z, rx, ry, rz) in enumerate(
        (
            (-0.123, -0.105, 0.741, 0.157, 0.173, 0.140),
            (0.106, -0.022, 0.763, 0.193, 0.159, 0.162),
            (0.001, 0.157, 0.724, 0.143, 0.113, 0.121),
        )
    ):
        m.ellipsoid(
            x, y, z, rx, ry, rz, PREFIX + ("bag" if j % 2 else "bag_light"), 10, 4
        )
        m.frustum(
            x + 0.026, y - 0.021, z + rz * 0.83, 0.028, 0.043, 0.041, PREFIX + "bag", 7
        )
    add(m, (-0.264, -0.195, -0.041, 0.155, 0.740, 0.874), "paper")
    if n == 53:
        reflect(m, 0.012, -0.016)
    return m


def advert(n):
    m = Mesh()
    for x in (-0.346, 0.346):
        m.segment((x, 0.28, 0.022), (x, -0.016, 1.034), 0.035, PREFIX + "advert", 5)
        m.segment((x, -0.275, 0.022), (x, -0.016, 1.032), 0.035, PREFIX + "advert", 5)
        add(m, (x - 0.029, x + 0.029, 0.247, 0.318, 0, 0.045), "advert")
        add(m, (x - 0.029, x + 0.029, -0.307, -0.242, 0, 0.045), "advert")
    for front in (True, False):
        points = [
            (-0.356, 0.252, 0.208),
            (0.356, 0.252, 0.208),
            (0.356, 0.010, 0.995),
            (-0.356, 0.010, 0.995),
        ]
        if not front:
            points = [(x, -y, z) for x, y, z in points[::-1]]
        back = [(x, y + (-0.040 if front else 0.040), z) for x, y, z in points]
        m.face(points[::-1], PREFIX + "surface")
        m.face(back, PREFIX + "advert")
        for i in range(4):
            j = (i + 1) % 4
            m.face([points[i], points[j], back[j], back[i]], PREFIX + "advert")
    if n in (49, 51):
        reflect(m)
    return m


def pillar():
    m = Mesh()
    add(m, (-0.284, 0.284, -0.279, 0.273, 0, 0.903), "brick")
    for k in range(7):
        z = 0.040 + k * 0.119
        add(m, (-0.285, 0.285, -0.280, 0.277, z, z + 0.025), "mortar")
    add(m, (-0.310, 0.309, -0.302, 0.300, 0.862, 0.954), "brick")
    m.frustum(0, 0, 0.946, 0.165, 0.153, 0.038, PREFIX + "brick", 12)
    m.ellipsoid(0, 0, 1.148, 0.202, 0.194, 0.207, PREFIX + "brick", 16, 5)
    return m


def old_tire():
    from grapeseed_floor_placeables.geometry import ring

    m = Mesh()
    profile = (
        (0, 0.239, "rubber_side"),
        (0.032, 0.297, "rubber_side"),
        (0.077, 0.313, "rubber"),
        (0.239, 0.312, "rubber"),
        (0.275, 0.285, "rubber_side"),
        (0.277, 0.227, "rubber_side"),
        (0.226, 0.193, "rubber_inner"),
        (0.047, 0.192, "rubber_inner"),
        (0, 0.228, "rubber_side"),
    )
    ring(m, 0.007, 0.010, profile, 16, True)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    for key, rgb in PALETTE.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    n = int(name.rsplit("_", 1)[1])
    if n < 32:
        m = mailbox(n, values, image, images)
        description = "Rounded metal mailbox with source color, closed door, grounded timber post and its matching flag"
    elif n == 33:
        m = pillar()
        description = (
            "Fitted timber-colored masonry pillar with distinct courses and round cap"
        )
    elif n in (40, 41, 42, 43):
        m = container("olive" if n < 42 else "green")
        if n % 2 == 0:
            reflect(m)
        description = "Solid outdoor trash receptacle with fitted ribbed lid, raised handles and original exterior finish"
    elif n in (44, 45, 46, 47):
        m = dumpster()
        group, west = DUMPSTER[name]
        if west:
            reflect(m)
        cells = ((0, 0), (0, 1)) if west else ((0, 0), (1, 0))
        gx, gy = cells[group.index(name)]
        canvas = Image.new("RGBA", (128, 256))
        for sprite, (x, y) in zip(group, cells):
            v, im = source_art[sprite]
            x -= gx
            y -= gy
            canvas.alpha_composite(im, (v[4] + 64 * (x - y), v[5] + 32 * (x + y)))
        values, image = (0, 0, 128, 256, 0, 0, 128, 256), canvas
        m = partition(
            m.transformed(dx=-gx, dy=-gy),
            {**props, "SpriteGridPos": f"{gx},{gy}", "_GridCells": cells},
        )
        description = "Joined two-cell yellow dumpster with a continuous shell and separate rounded lid ribs"
    elif n in (48, 49, 50, 51):
        m = advert(n)
        description = "Physical A-frame advert board with source print and supported front and rear timber legs"
    elif n in (52, 53):
        m = wheelie(n)
        description = "Open green refuse bin with a grounded case, wheels, supported trash bags and separate ties"
    else:
        m = old_tire()
        description = (
            "Seated used tire with a hollow bore, visible tread and thick sidewalls"
        )
    if n in FITS:
        sx, sy, sz, dx, dy = FITS[n]
        m.faces = [
            ([(x * sx + dx, y * sy + dy, z * sz) for x, y, z in ps], key, uv)
            for ps, key, uv in m.faces
        ]
    if n == 56:
        from grapeseed_floor_placeables.geometry import tire_finish

        tire_finish(m, name, image, images)
    elif n >= 32:
        paint_observed_faces(m, name, values, image, images)
    return m, description
