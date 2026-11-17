"""Portable petrol generator with tubular cage, engine and controls."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import chamfer

NAMES = {"shisan_furniture_4_12", "shisan_furniture_4_13"}


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def cylinder(m, a, b, r, k, n=10):
    m.segment(a, b, r, k, n)


def mats(images, art):
    p = "special_alternator_"
    colors = {
        "yellow": (211, 176, 48),
        "rust": (145, 87, 36),
        "steel": (99, 101, 94),
        "silver": (167, 176, 174),
        "black": (29, 31, 29),
        "rubber": (20, 22, 21),
        "engine": (58, 56, 48),
        "white": (192, 190, 164),
        "red": (153, 37, 18),
        "dark": (11, 14, 13),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))
    s = art["shisan_furniture_4_12"][1]
    if p + "rustpaint" not in images:
        im = s.crop((23, 76, 29, 79)).resize((80, 24))
        assert (
            im.getchannel("A").getextrema()[0] >= 240
        ), "Generator rust crop crosses source alpha"
        im.putalpha(255)
        images[p + "rustpaint"] = im
    if p + "tank" not in images:
        im = s.crop((49, 21, 64, 26)).resize((96, 40))
        assert (
            im.getchannel("A").getextrema()[0] >= 240
        ), "Generator tank crop crosses source alpha"
        im.putalpha(255)
        images[p + "tank"] = im
    if p + "controls" not in images:
        im = s.transform(
            (192, 58),
            Image.Transform.QUAD,
            (54, 58, 54, 68, 101, 47, 101, 37),
            Image.Resampling.BICUBIC,
        )
        assert (
            im.getchannel("A").getextrema()[0] >= 240
        ), "Generator control crop crosses source alpha"
        im.putalpha(255)
        images[p + "controls"] = im
    return {k: p + k for k in [*colors, "tank", "controls", "rustpaint"]}


def hoop(m, y, t):
    pts = [(-0.51, y, 0.12), (-0.51, y, 1.07)]
    for j in range(1, 5):
        a = math.pi - j * math.pi / 8
        pts.append((-0.40 + 0.11 * math.cos(a), y, 1.07 + 0.11 * math.sin(a)))
    pts.append((0.40, y, 1.18))
    for j in range(1, 5):
        a = math.pi / 2 - j * math.pi / 8
        pts.append((0.40 + 0.11 * math.cos(a), y, 1.07 + 0.11 * math.sin(a)))
    pts.append((0.51, y, 0.12))
    pts.append((0.43, y, 0.07))
    pts.append((-0.43, y, 0.07))
    pts.append((-0.51, y, 0.12))
    for a, b in zip(pts, pts[1:]):
        cylinder(m, a, b, 0.024, t["yellow"], 8)


def whole(images, art):
    t = mats(images, art)
    m = Mesh()
    for y in (-0.43, 0.43):
        hoop(m, y, t)
    # Rear axle, two substantial rubber tires and small front vibration feet.
    cylinder(m, (-0.59, -0.33, 0.19), (0.59, -0.33, 0.19), 0.025, t["steel"])
    for x, sgn in [(-0.57, -1), (0.57, 1)]:
        cylinder(
            m, (x - 0.055, -0.33, 0.19), (x + 0.055, -0.33, 0.19), 0.19, t["rubber"], 14
        )
        cylinder(
            m,
            (x + sgn * 0.057, -0.33, 0.19),
            (x + sgn * 0.064, -0.33, 0.19),
            0.095,
            t["steel"],
            12,
        )
        cylinder(
            m,
            (x + sgn * 0.065, -0.33, 0.19),
            (x + sgn * 0.070, -0.33, 0.19),
            0.052,
            t["silver"],
            10,
        )
        for j in range(6):
            a = j * math.tau / 6
            cylinder(
                m,
                (
                    x + sgn * 0.071,
                    -0.33 + 0.067 * math.cos(a),
                    0.19 + 0.067 * math.sin(a),
                ),
                (
                    x + sgn * 0.075,
                    -0.33 + 0.067 * math.cos(a),
                    0.19 + 0.067 * math.sin(a),
                ),
                0.008,
                t["dark"],
                5,
            )
    for x in (-0.50, 0.50):
        cylinder(m, (x, 0.43, 0), (x, 0.43, 0.12), 0.036, t["rubber"], 8)
        box(m, x - 0.065, x + 0.065, 0.385, 0.48, 0.67, 0.73, t["yellow"])
        cylinder(m, (x, 0.44, 0.53), (x, 0.44, 0.69), 0.025, t["yellow"], 8)
        cylinder(m, (x, 0.44, 0.45), (x, 0.44, 0.54), 0.028, t["rubber"], 8)
    box(m, -0.46, 0.46, -0.36, 0.36, 0.18, 0.24, t["rustpaint"])
    for x in (-0.35, 0.35):
        box(m, x - 0.04, x + 0.04, -0.37, 0.37, 0.24, 0.28, t["rustpaint"])
    # Exposed engine core, cast alternator housing and side cooling fins.
    chamfer(m, -0.20, 0.22, -0.18, 0.18, 0.30, 0.72, 0.04, t["engine"])
    cylinder(m, (-0.05, -0.18, 0.43), (-0.05, 0.29, 0.43), 0.18, t["black"], 12)
    cylinder(m, (-0.05, 0.29, 0.43), (-0.05, 0.36, 0.43), 0.135, t["steel"], 12)
    cylinder(m, (-0.05, 0.36, 0.43), (-0.05, 0.38, 0.43), 0.075, t["dark"], 10)
    for z in (0.35, 0.40, 0.45, 0.50, 0.55):
        box(m, 0.22, 0.237, -0.18, 0.12, z, z + 0.018, t["steel"])
    box(m, -0.35, -0.13, 0.12, 0.33, 0.42, 0.79, t["black"])
    for z in (0.45, 0.49, 0.53, 0.57, 0.61, 0.65, 0.69, 0.73, 0.77):
        box(m, -0.365, -0.12, 0.12, 0.35, z, z + 0.014, t["engine"])
    cylinder(m, (-0.12, -0.04, 0.76), (0.1, -0.04, 0.76), 0.065, t["black"], 10)
    box(m, -0.13, 0.06, -0.12, 0.12, 0.71, 0.84, t["steel"])
    cylinder(m, (-0.15, -0.16, 0.67), (-0.15, -0.16, 0.82), 0.025, t["steel"], 8)
    cylinder(m, (-0.15, -0.16, 0.82), (-0.28, -0.16, 0.82), 0.025, t["steel"], 8)
    for yy in (0.04, 0.12):
        cylinder(m, (0.23, yy, 0.38), (0.30, yy, 0.64), 0.014, t["silver"], 6)
    # Rear protective mesh is open slatted metal, rather than a picture panel.
    box(m, -0.385, -0.365, -0.30, 0.29, 0.31, 0.76, t["dark"])
    for y in [-0.28 + i * 0.055 for i in range(11)]:
        box(m, -0.397, -0.385, y, y + 0.012, 0.33, 0.74, t["engine"])
    for z in [0.34 + i * 0.05 for i in range(8)]:
        box(m, -0.401, -0.397, -0.29, 0.29, z, z + 0.012, t["steel"])
    # Black ribbed fuel tank, small silver filler cap and front instrument board.
    chamfer(m, -0.45, 0.45, -0.36, 0.36, 0.85, 1.08, 0.025, t["tank"])
    for x in (-0.33, -0.18, -0.03, 0.12, 0.27):
        box(m, x - 0.015, x + 0.015, -0.32, 0.32, 1.078, 1.095, t["black"])
    box(m, 0.14, 0.29, 0.06, 0.21, 1.08, 1.095, t["black"])
    m.frustum(0.215, 0.135, 1.095, 0.046, 0.046, 0.02, t["silver"], 12)
    box(m, 0.451, 0.469, -0.33, 0.33, 0.79, 1.065, t["black"])
    m.face(
        [
            (0.470, -0.32, 0.80),
            (0.470, 0.32, 0.80),
            (0.470, 0.32, 1.055),
            (0.470, -0.32, 1.055),
        ],
        t["controls"],
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    for y in (-0.24, -0.13, -0.02):
        cylinder(m, (0.471, y, 0.89), (0.48, y, 0.89), 0.027, t["steel"], 8)
        cylinder(m, (0.481, y, 0.89), (0.485, y, 0.89), 0.014, t["dark"], 8)
    box(m, 0.472, 0.485, 0.08, 0.26, 0.85, 1.02, t["silver"])
    box(m, 0.486, 0.488, 0.10, 0.24, 0.995, 1.012, t["red"])
    cylinder(m, (0.34, 0.29, 0.35), (0.38, 0.29, 0.35), 0.025, t["red"], 8)
    # A few source-observed exposed fasteners and rusty cage clamps stay geometric.
    for x in (-0.49, 0.49):
        for y in (-0.43, 0.43):
            box(m, x - 0.029, x + 0.029, y - 0.029, y + 0.029, 0.25, 0.28, t["rust"])
            cylinder(m, (x, y, 0.281), (x, y, 0.29), 0.010, t["steel"], 6)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Generator requires source artwork")
    m = whole(images, source_art).transformed({"S": 0, "E": 270}[props["Facing"]])
    left, top, right, bottom = image.getbbox()
    left += values[4]
    right += values[4] - 1
    top += values[5]
    bottom += values[5] - 1
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    radial = (right - left) / (max(xs) - min(xs))
    lo, hi = 0.4, 1.3
    for _ in range(24):
        vertical = (lo + hi) / 2
        ys = [
            224 + 32 * (x + y) * radial - 78.383666 * z * vertical for x, y, z in points
        ]
        if max(ys) - min(ys) < bottom - top:
            lo = vertical
        else:
            hi = vertical
    vertical = (lo + hi) / 2
    m.faces = [
        ([(x * radial, y * radial, z * vertical) for x, y, z in ps], k, u)
        for ps, k, u in m.faces
    ]
    points = [p for ps, k, u in m.faces for p in ps]
    xs = [64 * (x - y) + 64 for x, y, z in points]
    ys = [224 + 32 * (x + y) - 78.383666 * z for x, y, z in points]
    difference = ((left + right) - (min(xs) + max(xs))) / 128
    total = (bottom - max(ys)) / 32
    m = m.transformed(dx=(total + difference) / 2, dy=(total - difference) / 2)
    return (
        m,
        "Portable petrol generator with worn yellow cage, ribbed black fuel tank, controls, exposed engine, rear grille and two wheels",
    )
