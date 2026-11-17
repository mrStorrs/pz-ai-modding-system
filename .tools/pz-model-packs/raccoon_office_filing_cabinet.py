"""Two-cell metal records cabinet with shelf contents and sliding storage panels."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_2_{i}" for i in (44, 45, 46, 47, 120, 121, 122, 123)}


def mat(images, name, rgb, alpha=255):
    key = "office_filing_cabinet_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return key


def box(m, *args):
    i = len(m.faces)
    m.box(*args)
    for j in range(i, len(m.faces)):
        p, k, u = m.faces[j]
        m.faces[j] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def paint(images, art):
    key = "office_filing_cabinet_source_paint"
    if key not in images:
        v, im = art["shisan_furniture_2_45"]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        p = Image.new("RGBA", (48, 80))
        for j in range(80):
            for i in range(48):
                x = 0.40
                y = -0.34 + 0.43 * i / 47
                z = 2.20 - 1.12 * j / 79
                q = c.getpixel(
                    (
                        round(64 * (x - y) + 64),
                        round(224 + 32 * (x + y) - 78.383666 * z),
                    )
                )
                if q[3] < 200:
                    raise ValueError("Cabinet paint crop includes a transparent margin")
                p.putpixel((i, j), q[:3] + (255,))
        images[key] = p
    return key


def binder(m, x, z, w, h, color, c, lean=0):
    b = Mesh()
    for a, bx in ((-w / 2, -w / 2 + 0.006), (w / 2 - 0.006, w / 2)):
        box(b, a, bx, -0.19, 0.128, 0, h, color)
    box(b, -w / 2 + 0.010, w / 2 - 0.010, -0.182, 0.113, 0.012, h - 0.013, c["paper"])
    box(b, -w / 2, w / 2, 0.115, 0.145, 0, h, color)
    box(b, -w * 0.30, w * 0.30, 0.146, 0.148, h - 0.165, h - 0.035, c["label"])
    box(b, -0.009, 0.009, 0.146, 0.150, 0.034, 0.052, c["ring"])
    theta = math.radians(lean)
    for ps, k, uv in b.faces:
        m.face(
            [
                (
                    x + a * math.cos(theta) + d * math.sin(theta),
                    y,
                    z
                    - a * math.sin(theta)
                    + d * math.cos(theta)
                    + abs(w * 0.5 * math.sin(theta)),
                )
                for a, y, d in ps
            ],
            k,
            uv,
        )


def flat_book(m, x, y, z, w, d, t, color, c, angle=0):
    p = Mesh()
    box(p, -w / 2, w / 2, -d / 2, d / 2, 0, 0.009, color)
    box(
        p,
        -w / 2 + 0.008,
        w / 2 - 0.008,
        -d / 2 + 0.008,
        d / 2 - 0.008,
        0.009,
        t - 0.009,
        c["paper"],
    )
    box(p, -w / 2, w / 2, -d / 2, d / 2, t - 0.009, t, color)
    m.add(p.transformed(angle, dx=x, dy=y, dz=z))


def whole(images, art):
    m = Mesh()
    steel = paint(images, art)
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "edge": (147, 151, 141),
            "roof": (166, 174, 173),
            "inside": (101, 108, 99),
            "shadow": (58, 65, 59),
            "paper": (190, 183, 146),
            "label": (206, 199, 163),
            "blue": (29, 42, 91),
            "red": (86, 34, 26),
            "tan": (119, 117, 85),
            "ring": (129, 119, 77),
            "handle": (43, 47, 39),
        }.items()
    }
    glass = mat(images, "glass", (154, 175, 173), 52)
    # Closed carcass surrounds actual open storage bays.
    box(m, -0.40, 1.40, -0.45, 0.25, 0, 0.075, steel)
    box(m, -0.40, -0.365, -0.45, 0.25, 0.075, 2.45, steel)
    box(m, 1.365, 1.40, -0.45, 0.25, 0.075, 2.45, steel)
    box(m, -0.365, 1.365, -0.45, -0.415, 0.075, 2.415, steel)
    ps, _, uv = m.faces[-3]
    m.faces[-3] = (ps, c["inside"], uv)
    box(m, -0.405, 1.405, -0.455, 0.255, 2.415, 2.455, c["roof"])
    for z in (0.09, 0.87, 1.39, 1.90):
        box(m, -0.365, 1.365, -0.415, 0.21, z, z + 0.032, steel)
    for z in (0.87, 1.39, 1.90):
        box(m, -0.375, 1.375, 0.205, 0.235, z - 0.010, z + 0.041, c["edge"])
    # Back is separated at the lower-cabinet seam visible in N/W art.
    box(m, -0.395, 1.395, -0.456, -0.451, 0.845, 0.858, c["edge"])
    for x in (-0.38, 1.38):
        box(m, x - 0.009, x + 0.009, -0.457, -0.450, 0.08, 2.425, c["edge"])
    box(m, -0.395, 1.395, 0.242, 0.263, 0.065, 0.085, c["edge"])
    # Sliding lower door is closed over the right half, leaving books exposed left.
    box(m, 0.475, 1.355, 0.215, 0.245, 0.105, 0.855, steel)
    for z in (0.102, 0.855):
        box(m, -0.370, 1.370, 0.242, 0.261, z, z + 0.013, c["edge"])
    for x in (0.503, 1.305):
        box(m, x - 0.012, x + 0.012, 0.244, 0.257, 0.390, 0.485, c["handle"])
    # Right upper sliding glass panel and its actual finite frame.
    box(m, 0.484, 1.350, 0.218, 0.222, 0.923, 2.405, glass)
    for x in (0.475, 1.355):
        box(m, x - 0.012, x + 0.012, 0.211, 0.243, 0.913, 2.414, c["edge"])
    for z in (0.913, 2.401):
        box(m, 0.463, 1.367, 0.211, 0.243, z, z + 0.014, c["edge"])
    # Reference-shaped record groups: blue lower shelf, red middle, mixed upper.
    for x, w, h in (
        (-0.29, 0.105, 0.385),
        (-0.15, 0.10, 0.414),
        (-0.01, 0.11, 0.405),
        (0.13, 0.105, 0.370),
        (0.30, 0.10, 0.410),
        (0.63, 0.10, 0.390),
        (0.78, 0.11, 0.410),
        (0.94, 0.105, 0.380),
        (1.11, 0.10, 0.405),
        (1.26, 0.10, 0.390),
    ):
        binder(m, x, 0.902, w, h, c["blue"], c)
    for x, w, h in (
        (-0.24, 0.13, 0.393),
        (-0.07, 0.12, 0.420),
        (0.12, 0.13, 0.400),
        (0.29, 0.11, 0.410),
        (0.62, 0.10, 0.395),
        (0.77, 0.10, 0.375),
    ):
        binder(m, x, 1.422, w, h, c["red"], c)
    for x in (0.98, 1.13, 1.28):
        binder(m, x, 1.422, 0.11, 0.345, c["blue"], c, lean=4 if x == 1.28 else 0)
    for x, lean in ((-0.26, 18), (-0.12, 13), (0.03, 16)):
        binder(m, x, 1.932, 0.060, 0.370, c["tan"], c, lean)
    binder(m, 0.23, 1.932, 0.10, 0.360, c["blue"], c)
    binder(m, 0.35, 1.932, 0.085, 0.350, c["red"], c)
    flat_book(m, 0.80, -0.015, 1.932, 0.37, 0.29, 0.070, c["red"], c)
    flat_book(m, 0.83, -0.012, 2.002, 0.34, 0.27, 0.048, c["tan"], c, 4)
    # Loose lower-left pile includes separate covers, page blocks and skewed sheets.
    for x, y, z, w, d, t, angle, col in (
        (-0.04, -0.015, 0.122, 0.38, 0.33, 0.070, -5, "blue"),
        (-0.03, -0.005, 0.192, 0.34, 0.30, 0.066, 8, "blue"),
        (-0.02, 0.015, 0.258, 0.38, 0.31, 0.062, -12, "tan"),
        (-0.08, -0.025, 0.320, 0.39, 0.32, 0.063, 5, "blue"),
        (-0.09, -0.02, 0.383, 0.33, 0.28, 0.060, -8, "blue"),
    ):
        flat_book(m, x, y, z, w, d, t, c[col], c, angle)
    sheet = Mesh()
    box(sheet, -0.17, 0.17, -0.13, 0.13, 0, 0.012, c["paper"])
    m.add(sheet.transformed(23, dx=0.12, dy=-0.005, dz=0.443))
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Office cabinet needs verified source paint")
    m = whole(images, source_art)
    f = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if f == "S":
        m = m.transformed(dx=-gx)
        cells = [(0, 0), (1, 0)]
    elif f == "E":
        m = m.transformed(270, dy=1).transformed(dy=-gy)
        cells = [(0, 0), (0, 1)]
    elif f == "N":
        m = m.transformed(180, dx=1).transformed(dx=-gx)
        cells = [(0, 0), (1, 0)]
    else:
        m = m.transformed(90).transformed(dy=-gy)
        cells = [(0, 0), (0, 1)]
    return (
        partition(m, dict(props, _GridCells=cells)),
        "Two-cell metal records cabinet with filled upper shelves, right sliding glazing and lower metal door, open left book/paper bay and plain seamed rear",
    )
