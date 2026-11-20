"""Solid component geometry for the different Willowbrook desktop electronics."""

from math import cos, sin, tau

from begonia_furniture import chamfer, extrude_yz


def case(m, mats, w, d, h, key="body"):
    chamfer(
        m, -w / 2, w / 2, -d / 2, d / 2, 0, h, min(0.029, w * 0.10, d * 0.13), mats[key]
    )


def small_device(m, i, a):
    side = i % 2
    if i in (4, 5, 44, 45):
        case(m, a, 0.64, 0.47, 0.115)
        m.box(-0.275, 0.275, -0.218, 0.205, 0.073, 0.148, a["inside"])
        extrude_yz(
            m,
            -0.269,
            0.269,
            [(-0.183, 0.11), (0.219, 0.11), (0.226, 0.176), (-0.184, 0.274)],
            a["trim"],
        )
        m.box(-0.211, 0.213, 0.11, 0.217, 0.089, 0.152, a["black"])
        extrude_yz(
            m,
            -0.202,
            0.195,
            [(-0.224, 0.165), (0.034, 0.165), (-0.026, 0.207), (-0.313, 0.241)],
            a["white"],
        )
        return side, "printer and paper feeder with angled lid"
    if i == 6:
        extrude_yz(
            m,
            -0.173,
            0.173,
            [(-0.237, 0), (0.225, 0), (0.229, 0.043), (-0.219, 0.163)],
            a["body"],
        )
        for x in (-0.126, 0.103):
            m.box(x, x + 0.048, -0.151, 0.135, 0.060, 0.148, a["inside"])
        m.segment((-0.122, -0.161, 0.142), (-0.098, 0.130, 0.077), 0.037, a["black"], 8)
        for x in (-0.002, 0.047, 0.096):
            for y in (0.094, 0.041, -0.017):
                z = 0.097 - 0.221 * y
                m.box(x, x + 0.029, y, y + 0.026, z, z + 0.008, a["white"])
        return 0, "corded desktop telephone with receiver and keypad"
    if i == 7:
        for j in range(3):
            theta = tau * j / 3
            x = 0.21 * cos(theta)
            y = 0.21 * sin(theta)
            m.frustum(x, y, 0, 0.016, 0.016, 0.035, a["wood"], 7)
            m.segment((x, y, 0.024), (x * 0.34, y * 0.34, 0.927), 0.018, a["wood"], 8)
        m.frustum(0, 0, 0.839, 0.138, 0.166, 0.12, a["inside"], 18)
        m.frustum(0, 0, 0.953, 0.165, 0.165, 0.012, a["white"], 18)
        m.frustum(0, 0, 0.965, 0.125, 0.125, 0.008, a["trim"], 18)
        return 0, "three-legged floor lamp with round shade and inset diffuser"
    if i in (8, 9):
        case(m, a, 0.64, 0.52, 0.127, "white")
        m.box(-0.242, 0.256, 0.040, 0.284, 0.075, 0.138, a["trim"])
        m.box(-0.223, 0.224, -0.193, 0.121, 0.123, 0.187, a["white"])
        m.box(-0.125, 0.125, -0.162, -0.125, 0.169, 0.326, a["black"])
        m.box(-0.102, 0.102, -0.127, -0.115, 0.203, 0.310, a["bronze"])
        for x in (-0.229, 0.188):
            m.box(x, x + 0.047, 0.176, 0.251, 0.132, 0.153, a["bronze"])
        return side, "cream register with raised display and front receipt tray"
    if i in (10, 11):
        case(m, a, 0.535, 0.495, 0.091, "inside")
        m.frustum(-0.03, -0.059, 0.085, 0.166, 0.162, 0.025, a["black"], 18)
        m.frustum(-0.03, -0.059, 0.108, 0.059, 0.059, 0.007, a["steel"], 12)
        for x in (-0.195, 0.179):
            m.box(x - 0.052, x + 0.052, 0.201, 0.262, 0.006, 0.057, a["black"])
            m.box(x - 0.031, x + 0.031, 0.244, 0.333, 0.0, 0.044, a["body"])
            m.frustum(x, 0.297, 0.039, 0.023, 0.023, 0.011, a["bronze"], 8)
        return side, "desktop disc console with lid and attached controllers"
    if i in (22, 23):
        case(m, a, 0.62, 0.237, 0.195, "white")
        for j in range(5):
            y = 0.113
            m.box(
                -0.264,
                0.261,
                y,
                y + 0.011,
                0.020 + j * 0.025,
                0.031 + j * 0.025,
                a["inside"],
            )
        m.box(-0.219, 0.196, -0.093, 0.092, 0.190, 0.208, a["trim"])
        return 0 if i == 22 else 1, "slim air-cooling unit with separate front louvers"
    if i == 24:
        case(m, a, 0.324, 0.245, 0.177, "white")
        m.box(-0.164, 0.163, -0.125, 0.126, 0.132, 0.197, a["black"])
        for x, mat in ((-0.104, "steel"), (0.104, "bronze")):
            m.frustum(x, -0.068, 0.187, 0.021, 0.018, 0.039, a[mat], 8)
        return 0, "car battery with raised terminals and lid"
    if i in (25, 26):
        case(m, a, 0.261, 0.268, 0.120, "body")
        m.frustum(0, -0.022, 0.102, 0.085, 0.104, 0.229, a["glass"], 12)
        m.frustum(0, -0.022, 0.321, 0.105, 0.101, 0.04, a["inside"], 12)
        m.segment((0.089, -0.017, 0.157), (0.129, -0.014, 0.201), 0.013, a["trim"], 7)
        m.segment((0.129, -0.014, 0.191), (0.137, -0.023, 0.288), 0.013, a["trim"], 7)
        m.segment((0.137, -0.023, 0.283), (0.083, -0.027, 0.303), 0.013, a["trim"], 7)
        return i - 25, "countertop blender with jar, lid, and handle"
    if i in (27, 28):
        case(m, a, 0.299, 0.171, 0.159, "bronze")
        m.box(-0.106, 0.103, 0.078, 0.094, 0.044, 0.128, a["inside"])
        for x in (-0.069, 0.063):
            m.segment((x, 0.079, 0.081), (x, 0.105, 0.081), 0.034, a["steel"], 12)
        m.segment((0.101, -0.052, 0.138), (0.076, -0.057, 0.249), 0.008, a["steel"], 6)
        return i - 27, "portable yellow radio with speaker circles and aerial"
    if i in (32, 33, 34, 35):
        case(m, a, 0.43, 0.30, 0.091, "black" if i < 34 else "body")
        m.box(-0.193, 0.191, 0.141, 0.166, 0.018, 0.070, a["inside"])
        m.box(-0.108, 0.098, 0.158, 0.178, 0.031, 0.060, a["steel"])
        for x in (-0.152, 0.149):
            m.segment((x, 0.161, 0.046), (x, 0.187, 0.046), 0.021, a["bronze"], 8)
        return side, "dash radio with central faceplate and projecting dials"
    if 38 <= i <= 43:
        for x in (-0.101, 0.101):
            for y in (-0.089, 0.084):
                m.frustum(x, y, 0, 0.039, 0.036, 0.064, a["black"], 9)
        m.frustum(0, 0, 0.047, 0.168, 0.159, 0.278, a["body"], 16)
        m.frustum(0, 0, 0.316, 0.163, 0.130, 0.106, a["inside"], 16)
        m.box(-0.082, 0.105, -0.046, 0.049, 0.41, 0.463, a["black"])
        hose = [
            (0.125, 0.077, 0.372),
            (0.197, 0.072, 0.424),
            (0.242, -0.103, 0.575),
            (0.181, -0.171, 0.681),
            (0.096, -0.152, 0.656),
            (0.040, -0.079, 0.536),
            (-0.078, 0.133, 0.327),
            (-0.199, 0.328, 0.148),
            (-0.260, 0.435, 0.052),
        ]
        for left, right in zip(hose, hose[1:]):
            m.segment(left, right, 0.019, a["black"], 8)
        m.box(-0.318, -0.201, 0.409, 0.468, 0.025, 0.063, a["steel"])
        return side, "rolling wet vacuum with colored canister, hose and floor wand"
    if i in (46, 47):
        case(m, a, 0.68, 0.395, 0.080, "inside")
        for x in (-0.34, 0.294):
            m.box(x, x + 0.042, -0.196, 0.201, 0.01, 0.109, a["bronze"])
        for j in range(19):
            x = -0.295 + j * 0.031
            m.box(x, x + 0.026, 0.015, 0.176, 0.074, 0.094, a["white"])
            if j % 7 in (0, 1, 3, 4, 5):
                m.box(x + 0.016, x + 0.031, 0.009, 0.098, 0.089, 0.116, a["black"])
        return (
            side,
            "desktop keyboard with black and white keys and orange cheek blocks",
        )
    if i in (48, 49):
        case(m, a, 0.504, 0.293, 0.092, "steel")
        m.box(-0.073, 0.073, -0.056, 0.063, 0.082, 0.111, a["inside"])
        m.frustum(-0.166, 0.013, 0.086, 0.028, 0.023, 0.029, a["trim"], 10)
        return side, "low media deck with raised control knob"
    if i in (52, 53):
        m.box(-0.095, 0.093, -0.099, 0.093, 0, 0.048, a["steel"])
        m.segment((0, -0.020, 0.039), (0, -0.022, 0.134), 0.024, a["steel"], 8)
        m.box(-0.083, 0.085, -0.172, 0.168, 0.118, 0.259, a["white"])
        m.segment((0, 0.161, 0.189), (0, 0.185, 0.189), 0.051, a["black"], 12)
        return side, "small surveillance camera with lens and mounting foot"
    if i in (54, 55):
        case(m, a, 0.311, 0.502, 0.259, "inside")
        m.segment((0, 0.206, 0.142), (0, 0.354, 0.142), 0.092, a["black"], 14)
        m.segment((0, 0.337, 0.142), (0, 0.362, 0.142), 0.070, a["glass"], 14)
        m.box(0.130, 0.188, -0.108, 0.071, 0.132, 0.226, a["steel"])
        for y in (-0.151, 0.095):
            m.box(-0.064, 0.023, y, y + 0.032, 0.228, 0.313, a["inside"])
        m.box(-0.066, 0.025, -0.152, 0.132, 0.292, 0.326, a["black"])
        return side, "handheld camcorder with barrel lens, side panel and top grip"
    if i in (56, 57):
        case(m, a, 0.615, 0.206, 0.229, "steel")
        for x in (-0.187, 0.186):
            m.segment((x, 0.092, 0.110), (x, 0.127, 0.110), 0.087, a["inside"], 16)
            m.segment((x, 0.123, 0.110), (x, 0.136, 0.110), 0.061, a["black"], 14)
        m.box(-0.077, 0.077, 0.096, 0.125, 0.080, 0.168, a["white"])
        m.segment((0.22, -0.055, 0.211), (0.168, -0.063, 0.312), 0.009, a["steel"], 7)
        for x in (-0.133, 0.127):
            m.box(x, x + 0.020, -0.046, 0.022, 0.209, 0.270, a["steel"])
        m.box(-0.138, 0.149, -0.045, -0.013, 0.249, 0.277, a["inside"])
        return (
            side,
            "stereo boombox with two round drivers, carrying handle and antenna",
        )
    charcoal = i in (60, 61)
    m.frustum(0, 0, 0, 0.083, 0.077, 0.028, a["inside"], 12)
    m.segment((0, 0, 0.018), (0, -0.016, 0.163), 0.018, a["steel"], 8)
    key = a["black" if charcoal else "steel"]
    m.ellipsoid(0, -0.010, 0.206, 0.042, 0.037, 0.064, key, 12, 6)
    for z in (0.170, 0.198, 0.215, 0.235):
        m.box(-0.029, 0.029, 0.015, 0.031, z, z + 0.006, a["inside"])
    return side, "short upright microphone with microphone grille and weighted foot"
