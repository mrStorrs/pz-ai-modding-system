"""Willowbrook workshop fittings, household utilities, planters and awnings."""

from math import cos, sin, tau

from PIL import Image

from begonia_furniture import chamfer, extrude_yz, wheel
from .garden import pot
from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces
from raccoon_bar_arcade_machine1 import triangles
from willow_cabinet import _fit, measure, palette
from willow_wall_prints import closed_profile, direction, store

from .source import EQUIPMENT as NAMES, OWNER, verify

MOUNTED = {f"ZDClutter01_{i}" for i in range(48, 54)} | {
    f"ZDWallDeco01_{i}" for i in (40, 41, 42, 43, 48, 49, 50, 51)
}


def feet(m, xs, ys, height, a):
    for x in xs:
        for y in ys:
            m.box(x - 0.024, x + 0.024, y - 0.024, y + 0.024, 0, height, a["black"])


def frame(m, a, levels, width=0.67, depth=0.45):
    x = width / 2
    y = depth / 2
    feet(m, (-x, x), (-y, y), levels[-1] + 0.025, a)
    for h in levels:
        m.box(
            -x - 0.018, x + 0.018, -y - 0.018, y + 0.018, h - 0.026, h + 0.02, a["body"]
        )
        for yy in (-y, y - 0.026):
            m.box(-x, x, yy - 0.007, yy + 0.034, h - 0.073, h - 0.015, a["steel"])


def drawer_case(m, a, cart, closed=False):
    height = 0.77 if cart else 1.03
    feet(m, (-0.218, 0.218), (-0.182, 0.182), 0.086, a)
    chamfer(
        m,
        -0.275,
        0.275,
        -0.232,
        0.233,
        0.060,
        height - (0.16 if cart else 0.018),
        0.018,
        a["body"],
    )
    if not cart:
        m.box(-0.265, 0.265, -0.223, 0.22, height - 0.092, height, a["body"])
    for j in range(3 if cart else 5):
        z = height - (0.31 if cart else 0.19) - j * 0.108
        if z < 0.12:
            continue
        m.box(-0.246, 0.246, 0.222, 0.255, z, z + 0.080, a["body"])
        m.box(-0.187, 0.186, 0.248, 0.272, z + 0.053, z + 0.068, a["steel"])
    if not closed:
        m.box(-0.246, 0.246, 0.228, 0.389, 0.558, 0.591, a["steel"])
        for x in (-0.238, 0.215):
            m.box(x, x + 0.024, 0.218, 0.373, 0.576, 0.615, a["trim"])


def bottle(m, a, tall, short, handle=True):
    height = 1.25 if tall else 0.66 if short else 0.87
    radius = 0.125 if tall else 0.18
    m.frustum(0, 0, 0, radius * 0.80, radius * 0.91, 0.047, a["black"], 16)
    m.frustum(0, 0, 0.039, radius * 0.88, radius, 0.067, a["body"], 16)
    m.frustum(0, 0, 0.101, radius, radius, height - 0.24, a["body"], 20)
    m.frustum(0, 0, height - 0.145, radius, radius * 0.54, 0.088, a["body"], 16)
    m.frustum(0, 0, height - 0.060, 0.045, 0.043, 0.061, a["steel"], 12)
    m.frustum(0, 0, height - 0.013, 0.067, 0.067, 0.026, a["bronze"], 10)
    if handle and not tall:
        for x in (-0.072, 0.072):
            m.box(
                x - 0.021,
                x + 0.021,
                -0.037,
                0.037,
                height - 0.139,
                height + 0.049,
                a["body"],
            )
        m.box(-0.087, 0.087, -0.038, 0.038, height + 0.021, height + 0.060, a["body"])


def taps(m, a, count, wall=False):
    for i in range(count):
        x = (i - (count - 1) * 0.5) * 0.17
        h = 0.25 if wall else 0.36
        m.frustum(x, 0, 0, 0.025, 0.026, 0.066, a["inside"], 8)
        m.segment((x, 0, 0.041), (x, 0, h), 0.017, a["steel"], 9)
        m.segment((x, 0, h - 0.012), (x, 0.105, h - 0.012), 0.017, a["steel"], 8)
        m.segment((x, 0.098, h - 0.018), (x, 0.105, h - 0.067), 0.013, a["trim"], 8)
        m.segment(
            (x - 0.034, -0.010, h - 0.059),
            (x + 0.034, -0.010, h - 0.059),
            0.010,
            a["steel"],
            8,
        )


def machine(m, a, variant):
    if variant in (20, 21, 23):
        chamfer(m, -0.231, 0.231, -0.196, 0.198, 0, 0.111, 0.028, a["black"])
        m.frustum(0, -0.014, 0.098, 0.120, 0.102, 0.063, a["steel"], 12)
        m.segment((0, -0.031, 0.14), (-0.095, -0.052, 0.43), 0.047, a["bronze"], 10)
        m.ellipsoid(-0.091, -0.051, 0.43, 0.067, 0.064, 0.066, a["bronze"], 12, 5)
        m.segment(
            (-0.094, -0.056, 0.446), (0.155, 0.015, 0.568), 0.043, a["bronze"], 10
        )
        m.segment((0.146, 0.012, 0.561), (0.235, 0.111, 0.361), 0.032, a["bronze"], 8)
        m.box(0.17, 0.29, 0.073, 0.158, 0.312, 0.38, a["trim"])
        m.box(0.222, 0.31, 0.063, 0.208, 0.275, 0.331, a["body"])
        return "bench-mounted articulated industrial arm"
    if variant == 22:
        m.box(-0.188, 0.188, -0.141, 0.141, 0, 0.057, a["steel"])
        for x, y, z in (
            (-0.076, -0.026, 0.091),
            (0.076, -0.027, 0.091),
            (0, 0.031, 0.174),
        ):
            m.segment((x, y - 0.091, z), (x, y + 0.078, z), 0.059, a["steel"], 12)
            m.segment((x, y + 0.072, z), (x, y + 0.091, z), 0.042, a["inside"], 12)
        return "stacked round shop-machine fittings"
    if variant in (16, 17):
        chamfer(m, -0.268, 0.268, -0.231, 0.232, 0, 0.087, 0.018, a["white"])
        for j in range(4):
            x = -0.23
            z = 0.075 + j * 0.039
            y = -0.11 + j * 0.074
            m.box(x, 0.23, y - 0.087, y + 0.005, z, z + 0.046, a["glass"])
        m.box(-0.246, 0.246, -0.119, -0.066, 0.075, 0.211, a["body"])
        return "stepped blue feed trays with a solid white mounting base"
    if variant == 18 or variant == 19:
        chamfer(m, -0.283, 0.283, -0.244, 0.251, 0, 0.488, 0.037, a["body"])
        m.box(-0.247, 0.249, -0.226, 0.151, 0.464, 0.664, a["steel"])
        m.box(-0.191, 0.191, 0.123, 0.249, 0.44, 0.617, a["inside"])
        for i in range(5):
            m.box(
                -0.165,
                0.165,
                0.239,
                0.260,
                0.35 + 0.043 * i,
                0.371 + 0.043 * i,
                a["inside"],
            )
        return "shop machine with stepped upper shell, door and vents"
    h = 0.93 if variant in (24, 25) else 0.70
    feet(m, (-0.236, 0.237), (-0.208, 0.207), 0.099, a)
    chamfer(m, -0.285, 0.286, -0.246, 0.247, 0.074, h, 0.026, a["body"])
    for x in (-0.116, 0.112):
        m.frustum(x, -0.055, h - 0.021, 0.042, 0.042, 0.084, a["steel"], 9)
        m.frustum(x, -0.055, h + 0.048, 0.053, 0.053, 0.023, a["trim"], 9)
    m.box(-0.236, 0.235, 0.236, 0.402, 0.145, 0.231, a["steel"])
    if h > 0.90:
        m.box(-0.218, 0.148, 0.228, 0.438, 0.366, 0.507, a["steel"])
        for j in range(3):
            z = 0.493 + j * 0.064
            m.box(-0.195, 0.102, 0.241, 0.416 - j * 0.017, z, z + 0.074, a["bronze"])
    else:
        m.box(-0.216, 0.214, 0.241, 0.269, 0.267, 0.564, a["glass"])
    return "industrial machine with base tray, stacked fittings and twin exhausts"


def sleep_mats(m, a, crib):
    if crib:
        feet(m, (-0.399, 0.397), (-0.311, 0.308), 0.796, a)
        m.box(-0.395, 0.397, -0.312, 0.313, 0.397, 0.474, a["body"])
        chamfer(m, -0.367, 0.371, -0.292, 0.292, 0.463, 0.519, 0.039, a["white"])
        for yy in (-0.307, 0.307):
            m.box(-0.407, 0.407, yy - 0.012, yy + 0.014, 0.714, 0.762, a["steel"])
            for j in range(14):
                x = -0.398 + j * 0.061
                m.box(
                    x - 0.008,
                    x + 0.008,
                    yy - 0.012,
                    yy + 0.012,
                    0.452,
                    0.735,
                    a["steel"],
                )
        for xx in (-0.398, 0.398):
            m.box(xx - 0.016, xx + 0.017, -0.309, 0.307, 0.714, 0.759, a["steel"])
            for j in range(9):
                y = -0.285 + j * 0.070
                m.box(
                    xx - 0.010,
                    xx + 0.010,
                    y - 0.007,
                    y + 0.007,
                    0.455,
                    0.74,
                    a["steel"],
                )
        return "open bar-sided cot with fitted mattress and four slim feet"
    chamfer(m, -0.346, 0.346, -0.289, 0.297, 0, 0.112, 0.062, a["body"])
    chamfer(m, -0.270, 0.270, -0.215, 0.215, 0.095, 0.160, 0.049, a["trim"])
    for x in (-0.301, 0.301):
        chamfer(m, x - 0.046, x + 0.046, -0.241, 0.252, 0.083, 0.199, 0.021, a["body"])
    for y in (-0.243, 0.248):
        chamfer(m, -0.281, 0.281, y - 0.048, y + 0.043, 0.079, 0.189, 0.021, a["body"])
    return "shallow padded pet bed with raised bolsters and removable cushion"


def safe(m, a):
    feet(m, (-0.227, 0.227), (-0.181, 0.18), 0.073, a)
    chamfer(m, -0.29, 0.29, -0.243, 0.234, 0.053, 0.591, 0.027, a["inside"])
    chamfer(m, -0.265, 0.265, 0.182, 0.253, 0.083, 0.565, 0.021, a["steel"])
    m.box(-0.221, 0.221, 0.248, 0.270, 0.111, 0.529, a["body"])
    for z in (0.149, 0.476):
        m.box(-0.257, -0.208, 0.251, 0.289, z, z + 0.043, a["metal"])
    wheel(m, 0.037, 0.281, 0.322, 0.068, a["inside"], a["steel"])
    for dx, dz in ((0.104, 0), (-0.087, 0.049), (-0.019, -0.096)):
        m.segment(
            (0.037, 0.299, 0.322), (0.037 + dx, 0.304, 0.322 + dz), 0.016, a["steel"], 8
        )
    return "reinforced safe, hinged door frame, central dial and turning handle"


def pump(m, a, mode):
    if mode == 50 or mode == 51:
        feet(m, (-0.095, 0.094), (-0.087, 0.084), 0.062, a)
        m.frustum(0, 0, 0.05, 0.151, 0.165, 0.06, a["white"], 16)
        m.frustum(0, 0, 0.103, 0.164, 0.164, 0.584, a["white"], 20)
        m.frustum(0, 0, 0.679, 0.165, 0.141, 0.067, a["white"], 16)
        m.frustum(0, 0, 0.739, 0.106, 0.106, 0.018, a["steel"], 14)
        m.segment((0.041, 0.141, 0.602), (0.041, 0.183, 0.602), 0.024, a["black"], 10)
        return "cylindrical water tank with supported base and gauge"
    if mode in (46, 47, 48, 49):
        for x, y in ((-0.165, 0), (0.165, 0), (0, 0.156)):
            m.box(x - 0.032, x + 0.032, y - 0.027, y + 0.027, 0, 0.042, a["black"])
            m.segment((0, 0, 0.032), (x, y, 0.022), 0.018, a["steel"], 7)
        m.segment(
            (0, 0, 0.021), (0, 0, 0.753), 0.036, a["steel" if mode < 48 else "body"], 10
        )
        m.segment((0, 0, 0.714), (0, -0.111, 0.873), 0.025, a["steel"], 8)
        m.segment((-0.102, -0.105, 0.866), (0.102, -0.105, 0.866), 0.019, a["black"], 8)
        return "floor stand with tripod base, barrel and projecting grip"
    feet(m, (-0.199, 0.199), (-0.174, 0.173), 0.046, a)
    chamfer(m, -0.251, 0.253, -0.211, 0.212, 0.025, 0.357, 0.025, a["body"])
    m.box(-0.213, 0.213, 0.205, 0.236, 0.083, 0.286, a["steel"])
    for j in range(5):
        z = 0.105 + j * 0.030
        m.box(-0.183, 0.181, 0.231, 0.245, z, z + 0.009, a["black"])
    for x in (-0.177, 0.18):
        m.segment((x, -0.074, 0.351), (x, -0.074, 0.401), 0.016, a["black"], 8)
    m.box(-0.199, 0.197, -0.090, -0.058, 0.389, 0.415, a["black"])
    return "portable generator with enclosed motor, grille, feet and carry handle"


def lamps(m, a, tall):
    h = 0.88 if tall else 0.26
    r = 0.17 if tall else 0.159
    m.frustum(0, 0, 0, 0.12, 0.106, 0.048, a["black"], 16)
    m.frustum(0, 0, 0.040, 0.029, 0.023, h - 0.035, a["black"], 10)
    m.frustum(0, 0, h - 0.026, 0.072, 0.109, 0.047, a["trim"], 16)
    pot(m, 0, 0, r, 0.188, a, h, filled=False)
    return "upright lamp with weighted foot, stem and open shade"


def open_sink(m, a):
    x0, x1 = -0.442, 0.442
    y0, y1 = -0.313, 0.313
    m.box(x0, x1, y0, y1, 0, 0.081, a["inside"])
    for x in (x0, x1 - 0.142):
        m.box(x, x + 0.142, y0, y1, 0.059, 0.167, a["body"])
    for y in (y0, y1 - 0.126):
        m.box(x0 + 0.097, x1 - 0.099, y, y + 0.126, 0.057, 0.169, a["body"])
    m.box(-0.306, 0.309, -0.176, 0.187, 0.065, 0.086, a["black"])
    m.segment((0.087, -0.238, 0.162), (0.087, -0.238, 0.326), 0.023, a["steel"], 10)
    m.segment((0.088, -0.237, 0.317), (0.087, -0.068, 0.311), 0.019, a["steel"], 8)
    m.segment((0.087, -0.080, 0.315), (0.087, -0.068, 0.282), 0.017, a["trim"], 8)
    m.frustum(0, 0, 0.081, 0.031, 0.031, 0.009, a["steel"], 8)


def screen(m, a):
    for x in (-0.34, 0.34):
        m.box(x - 0.021, x + 0.021, -0.102, 0.103, 0, 0.063, a["wood"])
        m.box(x - 0.018, x + 0.018, -0.035, 0.035, 0.035, 1.409, a["wood"])
    for z in (0.174, 1.338):
        m.box(-0.339, 0.342, -0.034, 0.033, z, z + 0.047, a["wood"])
    m.box(-0.321, 0.321, -0.018, 0.018, 0.20, 1.344, a["body"])
    for i in range(7):
        x = -0.285 + i * 0.095
        m.box(x - 0.006, x + 0.007, -0.022, 0.021, 0.207, 1.343, a["trim"])


def exterior(m, a, i):
    if i in (104, 105, 106, 107, 121, 122):
        if i < 121:
            z = pot(m, 0, 0, 0.222, 0.53, a)
            chamfer(
                m, -0.239, 0.239, -0.236, 0.241, z + 0.035, z + 0.079, 0.023, a["trim"]
            )
            m.segment(
                (0.144, -0.169, 0.051), (0.144, 0.169, 0.051), 0.025, a["steel"], 9
            )
            for y in (-0.154, 0.157):
                wheel(m, 0.158, y, 0.051, 0.052, a["inside"], a["steel"])
            for y in (-0.091, 0.091):
                m.box(
                    -0.128,
                    0.128,
                    y - 0.013,
                    y + 0.012,
                    z + 0.068,
                    z + 0.083,
                    a["black"],
                )
        else:
            pot(m, 0, 0, 0.207, 0.558, a, filled=False)
            m.frustum(0, 0, 0.517, 0.211, 0.209, 0.025, a["steel"], 18)
        return i % 2, "lidded standing waste bin with rim, base and surface fittings"
    if i in (112, 113):
        for y in (-0.214, 0.213):
            for x in (-0.223, 0.222):
                m.box(x - 0.017, x + 0.018, y - 0.017, y + 0.017, 0, 0.046, a["inside"])
                m.segment((x, y, 0.025), (x, y * 0.13, 0.707), 0.019, a["wood"], 8)
        for direction in (-1, 1):
            extrude_yz(
                m,
                -0.227,
                0.227,
                [
                    (0.188 * direction, 0.074),
                    (0.220 * direction, 0.074),
                    (0.043 * direction, 0.712),
                    (0.015 * direction, 0.716),
                ]
                if direction == 1
                else [
                    (-0.015, 0.716),
                    (-0.043, 0.712),
                    (-0.220, 0.074),
                    (-0.188, 0.074),
                ],
                a["black"],
            )
        return i % 2, "two hinged wood-framed chalkboard surfaces with a real A-frame"
    if i in (114, 115):
        for x in (-0.259, 0, 0.261):
            m.box(x - 0.034, x + 0.034, -0.291, 0.329, 0, 0.098, a["inside"])
        for j in range(6):
            y = -0.29 + j * 0.116
            m.box(-0.326, 0.327, y, y + 0.086, 0.073, 0.132, a["wood"])
        for x in (-0.251, 0.252):
            m.segment((x, -0.214, 0.117), (x, -0.345, 0.587), 0.041, a["wood"], 6)
        for j in range(5):
            z = 0.147 + j * 0.091
            m.box(
                -0.305,
                0.304,
                -0.218 - 0.025 * j,
                -0.159 - 0.025 * j,
                z,
                z + 0.067,
                a["wood"],
            )
        return i % 2, "stacked and tilted timber pallets with separated boards"
    if i == 119:
        lamps(m, a, True)
        return 0, "tall floor lamp with separate shade, post and base"
    if i == 120:
        m.box(-0.157, 0.157, -0.157, 0.157, 0, 0.028, a["body"])
        for j in range(5):
            m.frustum(
                0,
                0,
                0.024 + j * 0.049,
                0.104 - j * 0.014,
                0.091 - j * 0.014,
                0.052,
                a["white" if j in (1, 3) else "body"],
                14,
            )
        return 0, "tapered traffic cone with separately modeled reflective bands"
    lion(m, a)
    return (
        (i - 124) % 4,
        "stone guardian lion with sculpted mane, forelegs, haunches, tail and stepped plinth",
    )


def lion(m, a):
    for j in range(3):
        w = 0.414 - j * 0.037
        chamfer(
            m,
            -w / 2,
            w / 2,
            -w / 2,
            w / 2,
            j * 0.055,
            j * 0.055 + 0.059,
            0.022,
            a["inside" if j == 1 else "steel"],
        )
    m.ellipsoid(0, -0.043, 0.32, 0.135, 0.159, 0.161, a["body"], 16, 8)
    for x in (-0.105, 0.105):
        m.ellipsoid(x, -0.079, 0.227, 0.083, 0.084, 0.075, a["body"], 12, 6)
        m.segment((x, 0.146, 0.170), (x * 0.83, 0.097, 0.366), 0.048, a["white"], 10)
        m.ellipsoid(x, 0.161, 0.186, 0.063, 0.067, 0.033, a["white"], 12, 6)
    m.segment((0.097, -0.131, 0.271), (0.180, -0.076, 0.331), 0.031, a["body"], 9)
    m.segment((0.173, -0.082, 0.328), (0.154, 0.004, 0.433), 0.035, a["trim"], 9)
    m.ellipsoid(0, 0.049, 0.463, 0.151, 0.138, 0.177, a["body"], 16, 8)
    for j in range(12):
        a0 = tau * j / 12
        m.ellipsoid(
            0.111 * cos(a0),
            0.053 + 0.094 * sin(a0),
            0.457 + (j % 3) * 0.031,
            0.046,
            0.043,
            0.064,
            a["white" if j % 2 else "trim"],
            9,
            4,
        )
    m.ellipsoid(0, 0.146, 0.479, 0.099, 0.073, 0.079, a["trim"], 14, 6)
    m.ellipsoid(0, 0.195, 0.445, 0.073, 0.051, 0.037, a["white"], 12, 5)
    m.ellipsoid(0, 0.231, 0.478, 0.035, 0.019, 0.022, a["inside"], 10, 4)
    for x in (-0.104, 0.104):
        m.ellipsoid(x, 0.068, 0.580, 0.034, 0.033, 0.050, a["trim"], 10, 5)


def canopy(m, a):
    for x in (-0.49, 0.49):
        m.box(x - 0.017, x + 0.017, -0.454, -0.351, 0.465, 0.854, a["inside"])
        m.segment((x, -0.378, 0.493), (x, 0.17, 0.603), 0.013, a["steel"], 8)
    extrude_yz(
        m,
        -0.513,
        0.514,
        [(-0.43, 0.823), (0.192, 0.596), (0.195, 0.636), (-0.429, 0.863)],
        a["body"],
    )
    for j in range(5):
        x = -0.416 + j * 0.208
        m.box(x - 0.103, x + 0.103, 0.175, 0.202, 0.479, 0.628, a["body"])
        m.ellipsoid(x, 0.189, 0.492, 0.102, 0.018, 0.050, a["body"], 12, 5)
    m.box(-0.512, 0.513, 0.172, 0.204, 0.596, 0.621, a["trim"])


def wall_panel(name, p, values, image, images, mats):
    facing = direction(p, image)
    paint = store(images, "willow_pennants_or_print", finish(image, facing))
    mesh = Mesh()
    add_panel(
        mesh,
        _components(closed_profile(image, 117)),
        name,
        values,
        facing,
        -0.481,
        -0.5,
        paint,
        mats["inside"],
        image.size,
    )
    return (
        mesh,
        "Willowbrook source-mounted pennant fabric or musical artwork with finite backing",
    )


def floor_profile(name, group, i, m, a):
    if group == "ZDRandomFurniture01":
        if i <= 7:
            label = sleep_mats(m, a, i >= 4)
        elif i <= 9:
            label = safe(m, a)
        elif i <= 11:
            drawer_case(m, a, False)
            label = (
                "shop drawer cabinet with extended tray, drawer pulls and caster feet"
            )
        elif i <= 13:
            frame(m, a, (0.10, 0.39, 0.685))
            label = "open wheeled shop cart with individual rails and supported trays"
        elif i <= 15:
            drawer_case(m, a, True, True)
            label = "small side cabinet with raised wood top and fitted door panel"
        elif i <= 25:
            label = machine(m, a, i)
        elif i <= 29:
            for j in range((1, 2, 4, 4)[i - 26]):
                x = (j % 2 - 0.5) * 0.268
                y = (j // 2 - 0.5) * 0.268
                chamfer(
                    m,
                    x - 0.112,
                    x + 0.112,
                    y - 0.114,
                    y + 0.115,
                    0,
                    0.319,
                    0.018,
                    a["inside"],
                )
                for xx in (x - 0.052, x + 0.052):
                    m.box(
                        xx - 0.015,
                        xx + 0.015,
                        y - 0.046,
                        y + 0.042,
                        0.311,
                        0.372,
                        a["body"],
                    )
                m.box(
                    x - 0.064, x + 0.065, y - 0.044, y - 0.019, 0.355, 0.383, a["body"]
                )
                m.frustum(
                    x + 0.056, y + 0.073, 0.31, 0.030, 0.029, 0.040, a["bronze"], 8
                )
            label = "jerrycans with individual capped necks and carry handles"
        elif i in (30, 31, 32, 33, 34, 35, 40, 41):
            bottle(m, a, i in (35, 40), i in (30, 32, 34))
            label = "rounded gas bottle with reinforced foot, separate valve and guard"
        elif i <= 39:
            taps(m, a, 2 if i <= 37 else 5)
            label = "individual pipe and tap fittings with supported spouts"
        else:
            label = pump(m, a, i)
        return i % 2, label
    if group == "ZDWallDeco01":
        canopy(m, a)
        return i % 2, "sloped fabric awning with scalloped valance and metal braces"
    if group == "ZDClutter01":
        extrude_yz(
            m,
            -0.260,
            0.260,
            [(-0.236, 0.056), (0.212, 0), (0.215, 0.031), (-0.236, 0.087)],
            a["wood"],
        )
        ring = [
            (-0.225, 0.085),
            (0.020, 0.046),
            (0.215, 0.032),
            (0.211, 0.048),
            (0.025, 0.067),
            (-0.221, 0.100),
        ]
        shell = Mesh()
        extrude_yz(shell, -0.248, 0.248, ring, a["white"])
        for face in triangles(ring):
            m.face([(-0.248, *ring[k]) for k in reversed(face)], a["white"])
            m.face([(0.248, *ring[k]) for k in face], a["white"])
        for points, key, uv in shell.faces[2:]:
            m.face(points, key, uv)
        m.box(-0.252, 0.252, 0.177, 0.213, 0, 0.034, a["wood"])
        m.box(-0.259, -0.237, -0.21, 0.183, 0.044, 0.082, a["trim"])
        return (
            i % 2,
            "folded paper map with a finite backing and slightly curled corners",
        )
    if group == "zhb6" or group == "zhb7":
        if name == "zhb6_43":
            feet(m, (-0.112, 0.112), (-0.071, 0.071), 0.058, a)
            m.box(-0.143, 0.144, -0.106, 0.108, 0, 0.034, a["wood"])
            for x in (-0.087, 0.085):
                m.box(x - 0.019, x + 0.019, -0.071, -0.031, 0.019, 0.947, a["wood"])
            m.box(-0.123, 0.122, -0.099, 0.09, 0.86, 0.92, a["wood"])
            m.box(-0.128, 0.129, -0.096, 0.088, 1.054, 1.090, a["wood"])
            for x in (-0.109, 0.090):
                m.box(x, x + 0.020, -0.094, 0.086, 0.90, 1.065, a["trim"])
            m.box(-0.106, 0.109, -0.076, 0.077, 0.912, 1.063, a["white"])
            return 0, "tall twin-post wooden lamp with square framed diffuser"
        lamps(m, a, group == "zhb7")
        return 0, "shade, stem and weighted foot with closed lamp fittings"
    if group == "zhb9":
        if i >= 77:
            open_sink(m, a)
            return (
                i - 77
            ) % 4, "open charcoal countertop sink with visible bowl and metal tap"
        for x in (-0.306, 0.306):
            for y in (-0.164, 0.165):
                m.box(x - 0.009, x + 0.009, y - 0.009, y + 0.009, 0, 1.282, a["body"])
        for z in (0.094, 0.367, 0.640, 0.912, 1.25):
            for x in (-0.309, 0.310):
                m.box(x - 0.009, x + 0.009, -0.169, 0.169, z, z + 0.015, a["body"])
            for j in range(7):
                y = -0.164 + j * 0.055
                m.box(
                    -0.314, 0.317, y - 0.006, y + 0.006, z + 0.005, z + 0.016, a["trim"]
                )
        return (
            i - 59
        ) % 2, "open wire rack with five rail-supported levels and slim posts"
    if i == 4:
        screen(m, a)
        return 0, "wood-framed privacy screen with slats and grounded feet"
    if i in (100, 101, 102, 103):
        taps(m, a, 3 if i < 102 else 2, wall=True)
        return i % 2, "separate short wall tap pipes, valve handles and spouts"
    return exterior(m, a, i)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    props = props.get("_SourceProperties", props)
    verify(name, props, values, image)
    group, index = name.rsplit("_", 1)
    i = int(index)
    mats = palette(images, image, "utilities", "")
    if name in MOUNTED:
        return wall_panel(name, props, values, image, images, mats)
    m = Mesh()
    turn, label = floor_profile(name, group, i, m, mats)
    rotation = (0, 270, 180, 90)[turn]
    if props.get("Facing") in ("S", "E", "N", "W") and group not in (
        "ZDWallDeco01",
        "ZDRandomFurniture01",
    ):
        rotation = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    m = _fit(m.transformed(rotation), measure(image, values))
    if group == "ZDWallDeco01":
        wall_axis = 1 if i % 2 == 0 else 0
        rear = min(p[wall_axis] for ps, _, _ in m.faces for p in ps)
        shift = -0.5 - rear
        m = m.transformed(dx=shift, dy=shift, dz=64 * shift / 78.383666)
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    finish_source_surfaces(m, canvas, images, f"willow_{name}_")
    return m, "Willowbrook " + label
