"""Build Grapeseed's store fixtures and detailed tabletop furniture props."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

OWNER = "42Grapeseed"
PREFIX = "grapeseed_store_furniture_"
FIT = {
    10: (1, 1, 1, 0, 0),
    38: (0.687, 1.345, 0.983, 0.121, 0.023),
    39: (1.115, 1.065, 0.984, -0.031, -0.013),
    40: (1.247, 1.390, 0.967, 0.047, 0.047),
    41: (1.285, 1.156, 0.853, -0.094, 0.073),
    46: (1.115, 0.968, 0.844, 0, 0),
    47: (1.151, 1.000, 0.885, 0.021, -0.031),
    56: (1.026, 1.410, 1.345, 0, -0.115),
    57: (0.812, 1.000, 1.328, -0.151, 0.044),
    58: (1.025, 1.271, 1.196, -0.136, -0.014),
    59: (1.165, 1.345, 1.378, -0.063, 0.051),
    60: (1, 1, 1, 0, 0),
}
NAMES = tuple(
    f"location_gas_paperco_01_{n}"
    for n in (10, 38, 39, 40, 41, 46, 47, 56, 57, 58, 59, 60)
)
TOP = 0.87
COLORS = {
    "oak": (117, 85, 57),
    "end": (138, 102, 66),
    "linen": (203, 205, 203),
    "orange": (164, 80, 44),
    "shadow": (116, 53, 32),
    "foam": (184, 135, 95),
    "plastic": (194, 193, 186),
    "seam": (66, 65, 61),
    "blue": (61, 87, 114),
    "steel": (98, 108, 111),
    "dark_blue": (46, 63, 82),
    "display": (137, 169, 155),
    "green": (76, 103, 66),
    "wood": (122, 103, 76),
    "tan": (169, 139, 98),
    "paper": (188, 184, 171),
    "red": (157, 69, 60),
    "orange_petals": (195, 121, 43),
}


def add(m, x0, x1, y0, y1, z0, z1, key):
    m.box(x0, x1, y0, y1, z0, z1, PREFIX + key)


def rounded(m, x, y, rows, key, power=4, count=12):
    sections = []
    for z, rx, ry in rows:
        row = []
        for i in range(count):
            angle = i * math.tau / count
            cx, cy = round(math.cos(angle), 12), round(math.sin(angle), 12)
            row.append(
                (
                    x + rx * math.copysign(abs(cx) ** (2 / power), cx),
                    y + ry * math.copysign(abs(cy) ** (2 / power), cy),
                    z,
                )
            )
        sections.append(row)
    k = PREFIX + key
    low, top = sections[0], sections[-1]
    for i in range(count):
        j = (i + 1) % count
        m.face([(x, y, low[0][2]), low[j], low[i]], k)
        m.face([(x, y, top[0][2]), top[i], top[j]], k)
    for a, b in zip(sections, sections[1:]):
        for i in range(count):
            j = (i + 1) % count
            m.face([a[i], a[j], b[j]], k)
            m.face([a[i], b[j], b[i]], k)


def table():
    m = Mesh()
    for x in (-0.382, 0.409):
        for y in (-0.353, 0.313):
            add(m, x - 0.049, x + 0.049, y - 0.048, y + 0.048, 0, 0.845, "oak")
    for y in (-0.354, 0.315):
        for z in (0.125, 0.761):
            add(m, -0.421, 0.448, y - 0.033, y + 0.033, z, z + 0.066, "oak")
    for i in range(5):
        x = -0.421 + i * 0.174
        add(m, x, x + 0.163, -0.383, 0.34, 0.181, 0.222, "end")
    add(m, -0.428, 0.472, -0.417, 0.432, 0.795, 0.85, "oak")
    # A supported centre and a folded corner pleat on each hem keep the cloth solid.
    top = [
        (-0.439, -0.417),
        (0.003, -0.424),
        (0.455, -0.421),
        (0.477, -0.397),
        (0.481, 0.003),
        (0.477, 0.415),
        (0.453, 0.442),
        (0.004, 0.439),
        (-0.418, 0.439),
        (-0.445, 0.420),
        (-0.451, 0.008),
        (-0.449, -0.397),
    ]
    low = []
    high = []
    for i, (x, y) in enumerate(top):
        corner = i % 3 != 1
        low.append(
            (
                x * (1.012 if corner else 1.006),
                y * (1.016 if corner else 1.006),
                0.719 if corner else 0.750,
            )
        )
        high.append((x, y, 0.855 if corner else 0.86))
    for i in range(len(top)):
        j = (i + 1) % len(top)
        m.face([(0, 0, 0.802), low[j], low[i]], PREFIX + "linen")
        m.face([(0, 0, 0.864), high[i], high[j]], PREFIX + "linen")
        m.face([low[i], low[j], high[j]], PREFIX + "linen")
        m.face([low[i], high[j], high[i]], PREFIX + "linen")
    return m


def table_finish(mesh, name, values, image, images):
    from source_fit import rectify, source_silhouette

    linen = name + "_woven_linen"
    top = [
        (x, y, 0.858)
        for x, y in ((-0.414, 0.409), (0.442, 0.409), (0.442, -0.388), (-0.414, -0.388))
    ]
    images[linen] = rectify(
        image, values, top, source_silhouette(values, image), 72, 72, nearest=True
    )

    from grapeseed_worn_finishes import patch

    images[name + "oak"] = patch(image, ((62, 74), (66, 74), (62, 113)), (7, 40))
    images[name + "end"] = patch(image, ((20, 80), (49, 65), (25, 83)), (34, 6))
    hem = name + "_linen_hem"
    images[hem] = patch(image, ((3, 34), (56, 60), (3, 44)), (54, 11))
    faces = []
    for ps, key, uv in mesh.faces:
        if key == PREFIX + "linen":
            if min(z for x, y, z in ps) > 0.83:
                uv = [((x + 0.46) / 0.95, (y + 0.43) / 0.88) for x, y, z in ps]
                key = linen
            else:
                key = hem
                axis = int(
                    max(
                        range(2),
                        key=lambda i: max(p[i] for p in ps) - min(p[i] for p in ps),
                    )
                )
                uv = [
                    (
                        min(1, max(0, (p[axis] + 0.46) / 0.95)),
                        min(1, max(0, (0.858 - p[2]) / 0.18)),
                    )
                    for p in ps
                ]

        else:
            key = name + key.removeprefix(PREFIX)
            mins = [min(p[i] for p in ps) for i in range(3)]
            sizes = [max(p[i] for p in ps) - mins[i] for i in range(3)]
            short, long = sorted(range(3), key=lambda i: sizes[i])[1:]
            uv = [
                (
                    (p[short] - mins[short]) / sizes[short],
                    (p[long] - mins[long]) / sizes[long],
                )
                for p in ps
            ]
        faces.append((ps, key, uv))
    mesh.faces = faces


def chair():
    m = Mesh()
    for x in (-0.325, 0.328):
        for y in (-0.298, 0.313):
            add(m, x - 0.046, x + 0.047, y - 0.046, y + 0.046, 0, 0.111, "wood")
    rounded(
        m,
        0,
        0,
        (
            (0.074, 0.404, 0.375),
            (0.127, 0.432, 0.393),
            (0.297, 0.419, 0.388),
            (0.354, 0.393, 0.368),
        ),
        "orange",
        6,
    )
    rounded(
        m,
        -0.013,
        0.078,
        ((0.281, 0.280, 0.264), (0.304, 0.302, 0.270), (0.430, 0.287, 0.259)),
        "foam",
        4,
    )
    for x in (-0.348, 0.347):
        rounded(
            m,
            x,
            0.004,
            (
                (0.241, 0.097, 0.379),
                (0.299, 0.110, 0.393),
                (0.571, 0.105, 0.383),
                (0.631, 0.086, 0.354),
            ),
            "orange",
            5,
        )
    rounded(
        m,
        0.0,
        -0.284,
        (
            (0.299, 0.377, 0.098),
            (0.355, 0.393, 0.133),
            (0.798, 0.391, 0.121),
            (0.829, 0.378, 0.103),
        ),
        "orange",
        5,
    )
    rounded(
        m,
        0.008,
        -0.188,
        (
            (0.379, 0.263, 0.076),
            (0.437, 0.269, 0.078),
            (0.717, 0.261, 0.073),
            (0.743, 0.232, 0.064),
        ),
        "shadow",
        5,
    )
    return m


def display_face(m, x0, x1, z0, z1, offset, thickness, key):
    heights = (z0, z1)
    front = [
        (x, 0.302 - 0.250 * (z - 1.02) + offset, z)
        for x, z in (
            (x0, heights[0]),
            (x1, heights[0]),
            (x1, heights[1]),
            (x0, heights[1]),
        )
    ]
    back = [(x, y - thickness, z) for x, y, z in front]
    material = PREFIX + key
    m.face(front[::-1], material)
    m.face(back, material)
    for i in range(4):
        j = (i + 1) % 4
        m.face([front[i], front[j], back[j], back[i]], material)


def atm(east):
    m = Mesh()
    rounded(
        m,
        0,
        -0.018,
        ((0, 0.245, 0.272), (0.083, 0.252, 0.276), (1.067, 0.254, 0.273)),
        "blue",
        6,
    )
    for x in (-0.239, 0.238):
        # End cheeks meet the sloping terminal shroud and leave the screen inset.
        points = [
            (x - 0.037, -0.288, 1.001),
            (x + 0.036, -0.288, 1.001),
            (x + 0.036, 0.303, 1.001),
            (x - 0.037, 0.303, 1.001),
        ]
        top = [
            (u, y if y < 0 else -0.024, 2.179 - (0.022 if y < 0 else 0))
            for u, y, _ in points
        ]
        m.face(points[::-1], PREFIX + "dark_blue")
        m.face(top, PREFIX + "dark_blue")
        for i in range(4):
            j = (i + 1) % 4
            m.face([points[i], points[j], top[j], top[i]], PREFIX + "dark_blue")
    add(m, -0.250, 0.249, -0.292, -0.222, 1.002, 2.132, "dark_blue")
    add(m, -0.250, 0.247, -0.285, -0.019, 2.110, 2.147, "dark_blue")
    for x0, x1, z0, z1, key in (
        (-0.239, 0.239, 1.113, 1.345, "steel"),
        (-0.231, 0.231, 1.795, 2.103, "blue"),
        (-0.233, -0.157, 1.300, 1.834, "blue"),
        (0.147, 0.235, 1.300, 1.832, "blue"),
        (-0.228, 0.228, 1.610, 1.812, "dark_blue"),
    ):
        display_face(m, x0, x1, z0, z1, -0.005, 0.155, key)
    display_face(m, -0.157, 0.148, 1.332, 1.627, -0.042, 0.144, "display")
    display_face(m, -0.253, 0.250, 2.074, 2.164, 0.012, 0.238, "dark_blue")
    add(m, -0.200, 0.202, 0.232, 0.276, 0.312, 0.782, "dark_blue")
    add(m, -0.143, 0.144, 0.260, 0.290, 0.529, 0.578, "seam")
    add(m, -0.154, 0.151, 0.260, 0.296, 1.083, 1.137, "steel")
    dx, dy = (0.090, -0.137)
    if east:
        m.faces = [
            (
                [
                    (y * 0.889 - 0.128, x * 0.889 - 0.031, z * 0.871)
                    for x, y, z in ps[::-1]
                ],
                key,
                uv[::-1],
            )
            for ps, key, uv in m.faces
        ]
    else:
        m = m.transformed(dx=dx, dy=dy)
    return m


def console():
    m = Mesh()
    rounded(
        m,
        0.018,
        0.005,
        (
            (TOP, 0.298, 0.274),
            (0.905, 0.313, 0.281),
            (1.056, 0.316, 0.287),
            (1.090, 0.304, 0.277),
        ),
        "plastic",
        6,
    )
    add(m, -0.286, 0.315, 0.265, 0.283, 0.898, 1.018, "seam")
    add(m, -0.289, 0.312, 0.266, 0.293, 1.022, 1.053, "plastic")
    add(m, -0.280, 0.306, 0.259, 0.288, 0.874, 0.921, "plastic")
    add(m, -0.207, 0.154, -0.247, 0.268, 1.066, 1.105, "plastic")
    add(m, 0.223, 0.285, -0.144, 0.202, 1.056, 1.092, "steel")
    for y in (-0.191, -0.151, -0.113, -0.074):
        add(m, 0.106, 0.263, y - 0.009, y + 0.009, 1.072, 1.087, "seam")
    for x in (-0.214, 0.071):
        add(m, x, x + 0.076, 0.277, 0.290, 0.947, 0.969, "seam")
    return m


def appliance():
    m = Mesh()
    rounded(
        m,
        -0.010,
        0.013,
        (
            (0, 0.408, 0.415),
            (0.041, 0.442, 0.429),
            (0.733, 0.438, 0.429),
            (0.759, 0.414, 0.401),
        ),
        "blue",
        6,
    )
    add(m, -0.452, 0.419, -0.401, 0.435, 0.742, 0.788, "plastic")
    add(m, -0.448, -0.411, -0.408, 0.429, 0.072, 0.770, "plastic")
    for y in (-0.194, -0.128, -0.062, 0.004, 0.071):
        add(m, -0.284, 0.066, y - 0.016, y + 0.016, 0.783, 0.792, "seam")
    key = PREFIX + "steel"
    m.segment((-0.455, -0.232, 0.160), (-0.455, -0.228, 0.564), 0.018, key, 8)
    for z in (0.178, 0.548):
        m.segment((-0.429, -0.228, z), (-0.460, -0.228, z), 0.016, key, 7)
    return m


def open_crate(m, x, y, z, rx, ry, height, color):
    add(m, x - rx, x + rx, y - ry, y + ry, z, z + 0.054, color)
    for u in (-rx, rx - 0.045):
        add(
            m,
            x + u,
            x + u + 0.045,
            y - ry + 0.018,
            y + ry - 0.018,
            z + 0.035,
            z + height,
            color,
        )
    for v in (-ry, ry - 0.043):
        add(
            m,
            x - rx + 0.02,
            x + rx - 0.019,
            y + v,
            y + v + 0.044,
            z + 0.035,
            z + height,
            color,
        )
    for v in (-ry - 0.007, ry - 0.040):
        add(
            m,
            x - rx - 0.004,
            x + rx + 0.004,
            y + v,
            y + v + 0.045,
            z + height - 0.041,
            z + height + 0.007,
            color,
        )
    for u in (-rx - 0.006, rx - 0.040):
        add(
            m,
            x + u,
            x + u + 0.045,
            y - ry + 0.009,
            y + ry - 0.009,
            z + height - 0.046,
            z + height + 0.007,
            color,
        )


def books(m, x, y, z, count):
    for j in range(count):
        o = 0.022 * math.sin(j * 2.26)
        add(
            m,
            x - 0.126 + o,
            x + 0.127 + o,
            y - 0.077,
            y + 0.078,
            z + j * 0.049,
            z + j * 0.049 + 0.047,
            ("red", "paper", "wood")[j % 3],
        )


def clutter(n):
    m = Mesh()
    if n == 56:
        open_crate(m, -0.162, 0.023, TOP, 0.170, 0.152, 0.253, "green")
        add(m, 0.199, 0.379, -0.166, 0.103, TOP, TOP + 0.463, "plastic")
        for z, r in ((TOP + 0.274, 0.067), (TOP + 0.377, 0.027)):
            m.segment((0.288, 0.099, z), (0.288, 0.111, z), r, PREFIX + "seam", 12)
        m.frustum(-0.294, 0.280, TOP, 0.063, 0.068, 0.029, PREFIX + "tan", 9)
        m.frustum(-0.293, 0.281, TOP + 0.019, 0.020, 0.017, 0.179, PREFIX + "paper", 8)
    elif n == 57:
        open_crate(m, 0.060, -0.139, TOP, 0.206, 0.182, 0.224, "green")
        open_crate(m, 0.061, -0.140, TOP + 0.212, 0.206, 0.183, 0.198, "green")
        x, y = -0.220, 0.161
        m.frustum(x, y, TOP, 0.076, 0.115, 0.154, PREFIX + "paper", 10)
        m.frustum(x, y, TOP + 0.145, 0.118, 0.112, 0.029, PREFIX + "blue", 10)
        for i in range(9):
            phi = i * 2.39996
            dx, dy = 0.077 * math.cos(phi), 0.074 * math.sin(phi)
            z = TOP + 0.259 + 0.031 * (i % 3)
            m.segment(
                (x, y, TOP + 0.161), (x + dx, y + dy, z), 0.012, PREFIX + "green", 6
            )
            m.ellipsoid(
                x + dx, y + dy, z, 0.047, 0.041, 0.024, PREFIX + "orange_petals", 7, 3
            )
    elif n == 58:
        open_crate(m, -0.143, 0.071, TOP, 0.206, 0.167, 0.208, "wood")
        open_crate(m, 0.057, -0.154, TOP, 0.219, 0.160, 0.224, "blue")
        books(m, -0.135, 0.065, TOP + 0.055, 3)
        books(m, 0.088, -0.121, TOP + 0.051, 3)
        add(m, 0.200, 0.416, 0.160, 0.291, TOP, TOP + 0.069, "paper")
        add(m, 0.214, 0.410, 0.159, 0.286, TOP + 0.063, TOP + 0.095, "green")
        add(m, 0.091, 0.167, 0.262, 0.318, TOP, TOP + 0.143, "red")
    elif n == 59:
        open_crate(m, 0.221, -0.163, TOP, 0.197, 0.173, 0.217, "wood")
        open_crate(m, 0.222, -0.162, TOP + 0.207, 0.194, 0.169, 0.208, "green")
        add(m, -0.298, -0.064, -0.038, 0.226, TOP, TOP + 0.254, "tan")
        add(m, -0.273, -0.057, -0.018, 0.205, TOP + 0.241, TOP + 0.397, "red")
        add(m, -0.270, -0.048, -0.043, 0.213, TOP + 0.376, TOP + 0.419, "red")
        add(m, 0.010, 0.059, 0.148, 0.322, TOP, TOP + 0.226, "paper")
        add(m, 0.064, 0.124, 0.142, 0.313, TOP, TOP + 0.254, "red")
    else:
        open_crate(m, -0.210, -0.164, TOP, 0.233, 0.167, 0.285, "blue")
        open_crate(m, 0.027, 0.271, TOP, 0.195, 0.155, 0.231, "tan")
        add(m, -0.268, -0.152, 0.125, 0.378, TOP + 0.150, TOP + 0.180, "wood")
        add(m, -0.095, 0.099, 0.202, 0.339, TOP + 0.052, TOP + 0.147, "blue")
        add(m, 0.191, 0.401, -0.389, -0.149, TOP, TOP + 0.312, "paper")
        m.frustum(0.391, 0.125, TOP, 0.063, 0.068, 0.224, PREFIX + "steel", 12)
        m.frustum(0.391, 0.125, TOP + 0.209, 0.072, 0.070, 0.021, PREFIX + "steel", 12)
    return m


def fitted_finish(mesh, name, values, image, images):
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))

    def accept(key, pixel):
        r, g, b, _ = pixel
        role = key.rsplit(PREFIX, 1)[-1]
        high, low = max(r, g, b), min(r, g, b)
        if role == "green":
            return g >= r + 3 and g >= b + 5
        if role == "blue":
            return (
                b >= r + (7 if name.endswith("_60") else 0)
                and b >= g - 4
                and high < 179
            )
        if role in {"wood", "oak", "end", "tan"}:
            return r > g * 1.07 and r > b * 1.15
        if role == "linen":
            return low >= 127 and high - low < 32
        if role in {"paper", "plastic", "steel"}:
            return high - low < 33 or low >= 151
        if role == "red":
            return r > g + 21 and r > b + 11
        if role == "orange_petals":
            return r > g + 20 and g > b + 12
        return True

    finish_source_surfaces(
        mesh, canvas, images, PREFIX + name + "_", accept_source_pixel=accept
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    for key, rgb in COLORS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if n == 10:
        m = table()
        label = "Timber worktable with a raised five-plank shelf, joined rails and folded linen corners"
    elif n in (38, 39):
        m = chair()
        if n == 38:
            floor = min(y for ps, _, _ in m.faces for _, y, _ in ps)
            m.faces = [
                ([(x + 0.05, -z + 0.388, y - floor) for x, y, z in ps], key, uv)
                for ps, key, uv in m.faces
            ]
            add(m, -0.211, 0.318, -0.363, 0.076, 0, 0.038, "shadow")
        else:
            m.segment(
                (-0.014, -0.286, 0.850),
                (0.127, -0.289, 0.850),
                0.034,
                PREFIX + "green",
                9,
            )
            m.segment(
                (0.097, -0.289, 0.849),
                (0.176, -0.289, 0.849),
                0.020,
                PREFIX + "green",
                8,
            )
            m.segment(
                (0.166, -0.289, 0.849),
                (0.183, -0.289, 0.849),
                0.021,
                PREFIX + "steel",
                8,
            )
            add(m, 0.003, 0.088, 0.370, 0.449, 0, 0.047, "tan")
        label = "Orange armchair with independently rounded cushions, visible feet and source wear"
    elif n in (40, 41):
        m = atm(n == 40)
        label = "Tapered ATM shell with recessed screen, standing bezel, buttons, access panel and actual source labels"
    elif n == 46:
        m = console()
        label = "Layered tabletop game console with a separate faceplate, controller slots and ventilation"
    elif n == 47:
        m = appliance()
        label = "Toppled appliance with vented pale metal panel, side shell and separated handle"
    else:
        m = clutter(n)
        label = "Source-arranged tabletop items with recessed crates and distinct supported objects"
    sx, sy, sz, dx, dy = FIT[n]
    pivot = TOP if "IsTableTop" in props else 0
    m.faces = [
        (
            [(x * sx + dx, y * sy + dy, pivot + (z - pivot) * sz) for x, y, z in ps],
            key,
            uv,
        )
        for ps, key, uv in m.faces
    ]
    if n == 10:
        table_finish(m, name, values, image, images)
    elif n in (56, 57, 59, 60):
        fitted_finish(m, name, values, image, images)
    else:
        paint_observed_faces(m, name, values, image, images)
    return m, label
