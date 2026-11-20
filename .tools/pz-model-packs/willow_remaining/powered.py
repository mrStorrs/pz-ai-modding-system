"""Source-fitted Willowbrook electronics, mounted sets, and games-room fixtures."""

from math import cos, sin, tau

from PIL import Image

from begonia_furniture import chamfer, extrude_yz, wheel
from .small_devices import small_device
from willow_cabinet import _fit, measure, palette, material
from model_geometry import Mesh
from raccoon_bar_arcade_machine1 import triangles
from projected_solid_finish import finish_source_surfaces

from .source import POWERED as NAMES, OWNER, verify


def _screen(mesh, a, b, y, z, h, m, color="black"):
    mesh.box(
        a - 0.027, b + 0.027, y - 0.017, y + 0.010, z - 0.025, h + 0.025, m["inside"]
    )
    mesh.box(a, b, y + 0.004, y + 0.016, z, h, m[color])


def _vent(mesh, a, b, y, z, rows, m):
    for row in range(rows):
        level = z + row * 0.022
        mesh.box(a, b, y - 0.002, y + 0.007, level, level + 0.010, m["black"])


def _crt(mesh, m, desk=False, box_tv=False):
    z = 0.048
    for x in (-0.25, 0.25):
        for y in (-0.19, 0.175):
            mesh.box(x - 0.036, x + 0.036, y - 0.031, y + 0.031, 0, 0.070, m["black"])
    chamfer(mesh, -0.33, 0.33, -0.29, 0.20, z, 0.484, 0.041, m["body"])
    chamfer(mesh, -0.308, 0.308, 0.106, 0.235, 0.064, 0.468, 0.021, m["trim"])
    if desk:
        _screen(mesh, -0.242, 0.242, 0.238, 0.121, 0.410, m)
        mesh.box(-0.20, 0.19, -0.211, 0.18, 0.019, 0.102, m["trim"])
        extrude_yz(
            mesh,
            -0.312,
            0.312,
            [(0.227, 0.018), (0.565, 0.018), (0.565, 0.053), (0.243, 0.102)],
            m["trim"],
        )
        for row in range(4):
            for col in range(11):
                y = 0.270 + row * 0.071
                x = -0.254 + col * 0.048
                level = 0.096 - row * 0.010
                mesh.box(x, x + 0.033, y, y + 0.041, level - 0.015, level, m["white"])
    else:
        _screen(mesh, -0.259, 0.142, 0.238, 0.106, 0.413, m, "glass")
        for level in (0.29, 0.373):
            wheel(mesh, 0.225, 0.247, level, 0.027, m["black"], m["steel"])
        _vent(mesh, 0.182, 0.269, 0.237, 0.133, 5, m)
        if box_tv:
            for x in (-0.133, 0.133):
                mesh.box(x - 0.025, x + 0.025, -0.044, 0.021, 0.464, 0.518, m["inside"])
            mesh.box(-0.155, 0.155, -0.039, 0.015, 0.507, 0.533, m["inside"])
        else:
            mesh.box(-0.151, 0.151, -0.116, -0.019, 0.459, 0.487, m["inside"])
    for x in (-0.25, 0.25):
        mesh.box(x - 0.015, x + 0.015, -0.29, -0.285, 0.136, 0.301, m["black"])


def _camera(mesh, m, film):
    stand = 0.92 if film else 0.81
    mesh.frustum(0, 0, 0.15, 0.029, 0.026, stand - 0.15, m["steel"], 8)
    for angle in (0, tau / 3, 2 * tau / 3):
        x = 0.338 * cos(angle)
        y = 0.338 * sin(angle)
        mesh.segment((x, y, 0.022), (x * 0.043, y * 0.043, 0.41), 0.016, m["steel"], 8)
        mesh.frustum(x, y, 0, 0.027, 0.024, 0.037, m["black"], 8)
    mesh.frustum(0, 0, stand - 0.041, 0.07, 0.09, 0.09, m["inside"], 10)
    if film:
        chamfer(
            mesh, -0.154, 0.155, -0.16, 0.153, stand, stand + 0.215, 0.032, m["body"]
        )
        mesh.segment(
            (0, 0.122, stand + 0.105), (0, 0.234, stand + 0.105), 0.079, m["inside"], 12
        )
        mesh.segment(
            (0, 0.230, stand + 0.105), (0, 0.246, stand + 0.105), 0.058, m["glass"], 12
        )
        for y in (-0.099, 0.104):
            mesh.segment(
                (-0.061, y, stand + 0.289),
                (0.057, y, stand + 0.289),
                0.117,
                m["inside"],
                14,
            )
            mesh.segment(
                (0.054, y, stand + 0.289),
                (0.069, y, stand + 0.289),
                0.090,
                m["trim"],
                14,
            )
        mesh.segment(
            (0.117, -0.103, stand + 0.073),
            (0.214, -0.248, stand + 0.002),
            0.015,
            m["steel"],
            8,
        )
    else:
        mesh.box(-0.196, 0.196, -0.144, 0.143, stand, stand + 0.248, m["body"])
        for x in (-0.196, 0.160):
            mesh.box(
                x, x + 0.036, 0.138, 0.278, stand + 0.008, stand + 0.239, m["inside"]
            )
        for z in (stand, stand + 0.224):
            mesh.box(-0.176, 0.175, 0.138, 0.275, z, z + 0.028, m["inside"])
        mesh.box(-0.170, 0.168, 0.133, 0.147, stand + 0.035, stand + 0.215, m["white"])


def _fan(mesh, m, tower):
    if tower:
        chamfer(mesh, -0.175, 0.175, -0.149, 0.142, 0, 0.817, 0.017, m["white"])
        for start in (0.112, 0.344, 0.574):
            mesh.box(-0.108, 0.108, 0.136, 0.149, start, start + 0.169, m["glass"])
            _vent(mesh, -0.100, 0.100, 0.148, start + 0.031, 4, m)
    base = 0.815 if tower else 0
    mesh.frustum(0, 0, base, 0.119, 0.080, 0.053, m["trim"], 12)
    mesh.segment((0, 0, base + 0.044), (0, 0.022, base + 0.257), 0.034, m["trim"], 10)
    mesh.segment(
        (0, -0.035, base + 0.247), (0, 0.057, base + 0.247), 0.062, m["steel"], 10
    )
    for angle in (0.39, 0.39 + tau / 3, 0.39 + 2 * tau / 3):
        x = 0.143 * cos(angle)
        z = 0.143 * sin(angle)
        mesh.segment(
            (x * 0.20, 0.047, base + 0.247 + z * 0.20),
            (x, 0.060, base + 0.247 + z),
            0.032,
            m["trim"],
            8,
        )


def _rack(mesh, m, kind):
    wide, depth, height = {
        "air": (0.50, 0.36, 0.27),
        "server": (0.54, 0.48, 1.18),
        "console": (0.47, 0.39, 1.09),
        "dishwasher": (0.50, 0.51, 0.59),
        "vending": (0.52, 0.47, 1.42),
        "partition": (0.50, 0.17, 1.52),
        "compartment": (0.41, 0.35, 0.46),
        "console_black": (0.43, 0.45, 0.37),
        "fan_box": (0.44, 0.45, 0.36),
    }[kind]
    chamfer(
        mesh,
        -wide / 2,
        wide / 2,
        -depth / 2,
        depth / 2,
        0,
        height,
        min(0.025, depth * 0.10),
        m["body"],
    )
    front = depth / 2
    if kind in ("vending", "partition", "compartment", "console_black"):
        _screen(
            mesh,
            -wide * 0.36,
            wide * 0.36,
            front - 0.002,
            height * 0.22,
            height * 0.86,
            m,
            "glass",
        )
        if kind in ("vending", "partition"):
            for y in (0.34, 0.48, 0.63, 0.76):
                mesh.box(
                    -wide * 0.34,
                    wide * 0.34,
                    front + 0.003,
                    front + 0.014,
                    height * y,
                    height * y + 0.019,
                    m["trim"],
                )
        if kind == "compartment":
            mesh.box(
                wide * 0.22,
                wide * 0.54,
                front - 0.043,
                front + 0.19,
                height * 0.11,
                height * 0.90,
                m["white"],
            )
    elif kind in ("server", "console"):
        for row in range(8):
            z = height * (0.21 + row * 0.078)
            mesh.box(
                -wide * 0.42,
                wide * 0.42,
                front - 0.008,
                front + 0.014,
                z,
                z + height * 0.046,
                m["black"],
            )
            for x in (-0.123, -0.073, 0.109):
                mesh.box(
                    x,
                    x + 0.023,
                    front + 0.010,
                    front + 0.020,
                    z + 0.015,
                    z + 0.031,
                    m["glass"],
                )
    else:
        _vent(
            mesh,
            -wide * 0.36,
            wide * 0.36,
            front - 0.002,
            height * 0.16,
            7 if height > 0.30 else 6,
            m,
        )
    if kind in ("fan_box", "server"):
        mesh.frustum(-0.09, -0.045, height - 0.010, 0.067, 0.067, 0.019, m["black"], 12)
        mesh.box(
            0.025, 0.161, -0.138, 0.091, height - 0.012, height + 0.007, m["inside"]
        )


def _copier(mesh, m):
    chamfer(mesh, -0.324, 0.324, -0.263, 0.253, 0, 0.77, 0.029, m["white"])
    mesh.box(-0.267, 0.265, 0.243, 0.269, 0.134, 0.578, m["trim"])
    for z in (0.204, 0.366):
        mesh.box(-0.227, 0.223, 0.25, 0.283, z, z + 0.019, m["inside"])
    mesh.box(-0.298, 0.294, -0.249, 0.258, 0.752, 0.821, m["trim"])
    mesh.box(-0.266, 0.271, -0.232, 0.157, 0.804, 0.874, m["white"])
    mesh.box(-0.209, 0.185, -0.207, 0.113, 0.867, 0.883, m["steel"])
    mesh.box(-0.229, 0.213, 0.248, 0.394, 0.588, 0.626, m["inside"])
    for x in (-0.205, 0.194):
        mesh.box(x, x + 0.038, 0.248, 0.387, 0.611, 0.673, m["steel"])
    for x in (0.08, 0.132, 0.181):
        mesh.box(x, x + 0.028, 0.194, 0.221, 0.819, 0.837, m["steel"])


def _arcade(mesh, m, lightgun=False):
    chamfer(mesh, -0.325, 0.325, -0.271, 0.244, 0, 0.700, 0.020, m["body"])
    for x in (-0.332, 0.277):
        profile = [
            (-0.27, 0.56),
            (0.243, 0.56),
            (0.246, 0.747),
            (0.128, 0.866),
            (0.037, 1.45),
            (-0.273, 1.56),
        ]
        panel = Mesh()
        extrude_yz(panel, x, x + 0.055, profile, m["trim"])
        for a, b, c in triangles(profile):
            mesh.face([(x, *profile[j]) for j in (c, b, a)], m["trim"])
            mesh.face([(x + 0.055, *profile[j]) for j in (a, b, c)], m["trim"])
        for points, key, uv in panel.faces[2:]:
            mesh.face(points, key, uv)
    mesh.box(-0.315, 0.313, -0.256, -0.059, 0.68, 1.50, m["body"])
    extrude_yz(
        mesh,
        -0.300,
        0.298,
        [(-0.257, 1.43), (0.107, 1.43), (0.061, 1.56), (-0.269, 1.59)],
        m["trim"],
    )
    extrude_yz(
        mesh,
        -0.278,
        0.278,
        [(-0.088, 0.89), (0.005, 0.87), (0.081, 1.395), (-0.047, 1.416)],
        m["black"],
    )
    extrude_yz(
        mesh,
        -0.241,
        0.239,
        [(0.005, 0.943), (0.025, 0.945), (0.086, 1.357), (0.065, 1.36)],
        m["glass"],
    )
    extrude_yz(
        mesh,
        -0.296,
        0.297,
        [(0.061, 0.677), (0.253, 0.677), (0.238, 0.751), (0.064, 0.817)],
        m["inside"],
    )
    for x, y in ((-0.184, 0.164), (0.143, 0.170)):
        mesh.segment((x, y, 0.746), (x, y, 0.803), 0.013, m["metal"], 8)
        mesh.ellipsoid(x, y, 0.807, 0.027, 0.027, 0.024, m["bronze"], 8, 4)
    for x in (-0.20, -0.135, 0.087, 0.149, 0.20):
        mesh.frustum(x, 0.103, 0.783, 0.017, 0.017, 0.019, m["trim"], 8)
    for x in (-0.31, 0.285):
        mesh.box(x, x + 0.031, 0.230, 0.255, 0.105, 0.54, m["trim"])
    if lightgun:
        mesh.segment((0.196, 0.180, 0.744), (0.207, 0.279, 0.697), 0.011, m["black"], 7)
        mesh.segment((0.207, 0.279, 0.691), (0.233, 0.305, 0.450), 0.011, m["black"], 7)
        mesh.segment((0.233, 0.305, 0.451), (0.283, 0.172, 0.344), 0.011, m["black"], 7)


def _gaming_table(mesh, m, style):
    if style == "round":
        mesh.frustum(0, 0, 0, 0.34, 0.275, 0.085, m["body"], 16)
        mesh.frustum(0, 0, 0.079, 0.106, 0.148, 0.572, m["trim"], 12)
        mesh.frustum(0, 0, 0.647, 0.55, 0.56, 0.077, m["body"], 24)
        mesh.frustum(0, 0, 0.719, 0.459, 0.459, 0.009, m["glass"], 24)
    else:
        for x in (-0.365, 0.364):
            for y in (-0.344, 0.344):
                mesh.box(
                    x - 0.037, x + 0.037, y - 0.038, y + 0.038, 0, 0.72, m["steel"]
                )
        chamfer(mesh, -0.474, 0.473, -0.433, 0.435, 0.671, 0.764, 0.085, m["body"])
        chamfer(mesh, -0.394, 0.395, -0.358, 0.357, 0.752, 0.772, 0.058, m["glass"])
        if style == "roulette":
            mesh.frustum(-0.154, -0.097, 0.766, 0.197, 0.187, 0.027, m["trim"], 20)
            mesh.frustum(-0.154, -0.097, 0.79, 0.159, 0.145, 0.025, m["bronze"], 20)
            mesh.frustum(-0.154, -0.097, 0.809, 0.043, 0.037, 0.039, m["gold"], 12)


def _wall_tv(mesh, m, flat):
    low = 0.60
    for x in (-0.284, 0.284):
        mesh.box(x - 0.027, x + 0.027, -0.310, -0.252, 0, 1.25, m["steel"])
        mesh.box(x - 0.038, x + 0.038, -0.271, -0.065, 0.60, 0.657, m["steel"])
    chamfer(
        mesh,
        -0.447,
        0.447,
        -0.197,
        0.145 if flat else 0.233,
        low,
        1.273,
        0.033,
        m["body"],
    )
    _screen(mesh, -0.373, 0.374, 0.147 if flat else 0.235, 0.674, 1.208, m, "black")
    for y in (-0.320, -0.30):
        mesh.box(-0.362, 0.362, y, y + 0.029, 0.20, 0.225, m["steel"])


def _workstation(mesh, m, kind):
    if kind == "record":
        chamfer(mesh, -0.35, 0.35, -0.27, 0.26, 0, 0.086, 0.02, m["body"])
        mesh.frustum(-0.063, 0, 0.083, 0.208, 0.207, 0.014, m["black"], 24)
        mesh.frustum(-0.063, 0, 0.096, 0.048, 0.048, 0.003, m["bronze"], 12)
        mesh.frustum(0.223, -0.153, 0.076, 0.040, 0.036, 0.069, m["steel"], 10)
        mesh.segment(
            (0.223, -0.153, 0.130), (0.165, 0.064, 0.117), 0.015, m["steel"], 8
        )
        mesh.segment((0.170, 0.056, 0.117), (0.107, 0.107, 0.103), 0.015, m["steel"], 8)
    elif kind == "office":
        # The two office devices are open-top paper feeders, with different trays.
        chamfer(mesh, -0.295, 0.295, -0.224, 0.223, 0, 0.131, 0.025, m["body"])
        mesh.box(-0.193, 0.193, -0.177, 0.156, 0.124, 0.177, m["trim"])
        extrude_yz(
            mesh,
            -0.195,
            0.195,
            [(-0.163, 0.154), (0.060, 0.154), (-0.018, 0.221), (-0.249, 0.258)],
            m["white"],
        )
        mesh.box(-0.225, 0.225, 0.180, 0.215, 0.040, 0.084, m["inside"])
        for x in (0.175, 0.215):
            mesh.box(x, x + 0.020, 0.103, 0.126, 0.123, 0.147, m["steel"])
    else:
        chamfer(mesh, -0.277, 0.277, -0.258, 0.246, 0, 0.233, 0.026, m["body"])
        chamfer(mesh, -0.229, 0.230, -0.177, 0.211, 0.220, 0.361, 0.023, m["trim"])
        _screen(mesh, -0.190, 0.048, 0.212, 0.248, 0.331, m, "white")
        for z in (0.261, 0.309):
            wheel(mesh, 0.146, 0.217, z, 0.022, m["black"], m["steel"])
        mesh.box(-0.227, 0.224, 0.228, 0.257, 0.087, 0.160, m["inside"])
        _vent(mesh, -0.169, 0.162, 0.257, 0.103, 2, m)


def _punching_bag(mesh, m):
    mesh.frustum(0, 0, 0.32, 0.066, 0.134, 0.086, m["body"], 14)
    mesh.frustum(0, 0, 0.404, 0.134, 0.134, 0.811, m["body"], 14)
    mesh.frustum(0, 0, 1.209, 0.134, 0.065, 0.087, m["body"], 14)
    for angle in (0, tau / 3, 2 * tau / 3):
        mesh.segment(
            (0.082 * cos(angle), 0.082 * sin(angle), 1.265),
            (0, 0, 1.48),
            0.009,
            m["steel"],
            6,
        )
    mesh.segment((0, 0, 1.465), (0, 0, 1.507), 0.021, m["steel"], 8)


def _floor_profile(name, i, m):
    mesh = Mesh()
    if name.startswith("ZDElectronics01"):
        if i in (0, 1, 14, 15):
            _crt(mesh, m, desk=True)
            side = i % 2
            label = "desktop tube monitor, keyboard, feet and front controls"
        elif i in (12, 13, 18, 19):
            _crt(mesh, m, box_tv=i in (12, 13))
            side = i % 2
            label = "portable tube television with carry handle, separate bezel, knobs and speaker grille"
        elif i in (16, 17):
            _camera(mesh, m, i == 17)
            side = 0
            label = (
                "floor tripod and camera with two film reels"
                if i == 17
                else "studio light with tripod and barn doors"
            )
        elif i in (29, 30, 62, 63):
            kind = "air" if i < 60 else "server"
            _rack(mesh, m, kind)
            side = 0 if i in (29, 62) else 1
            label = kind + " case, vents and hardware"
        elif i == 31:
            _workstation(mesh, m, "record")
            side = 0
            label = "turntable platter, tonearm and rectangular case"
        elif i in (36, 37):
            _fan(mesh, m, True)
            side = i % 2
            label = "fan and vented tower cabinet"
        elif i in (20, 21):
            _fan(mesh, m, False)
            side = i % 2
            label = "desk fan with three blades, articulated neck and weighted base"
        elif i in (2, 3):
            _workstation(mesh, m, "printer" if i == 2 else "office")
            side = i % 2
            label = "office feed trays and stepped machine case"
        else:
            side, label = small_device(mesh, i, m)
    elif i >= 44:
        _arcade(mesh, m, 56 <= i <= 59)
        side = (i % 2) + (2 if i % 4 in (2, 3) else 0)
        label = "arcade cabinet, controls, screen recess and original surface colors"
    elif i >= 36:
        _wall_tv(mesh, m, i >= 38)
        side = i % 2
        label = "television, bezel, set housing and steel mount bars"
    elif i in (20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35):
        kind = (
            {
                20: "partition",
                22: "vending",
                24: "compartment",
                26: "console_black",
                28: "fan_box",
                32: "console",
                34: "dishwasher",
            }
        )[i // 2 * 2]
        _rack(mesh, m, kind)
        side = i % 2
        label = kind + " case with visible working surfaces"
    elif i in (12, 13, 18, 19):
        _punching_bag(mesh, m)
        side = 0
        label = "hanging cylinder with tapered ends and supported cable attachment"
    elif 8 <= i <= 11:
        _copier(mesh, m)
        side = (i % 2) + (2 if i >= 10 else 0)
        label = "office photocopier with folded lid, controls and projecting paper tray"
    elif i in (5, 6, 7):
        mesh.ellipsoid(0, 0, 0.345, 0.345, 0.345, 0.345, m["body"], 20, 12)
        mesh.faces = [
            ([(x, y, max(0, z - 0.012)) for x, y, z in ps], key, uv)
            for ps, key, uv in mesh.faces
        ]
        side = 0
        label = "round exercise ball with source color"
    else:
        kind = "round" if i == 4 else "roulette" if i in (1, 2) else "printed"
        _gaming_table(mesh, m, kind)
        side = i % 2
        label = kind + " gaming table with frame, legs, rail and felt"
    return mesh, side, label


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    props = props.get("_SourceProperties", props)
    verify(name, props, values, image)
    i = int(name.rsplit("_", 1)[1])
    m = palette(images, image, "electronics", "")
    m["gold"] = material(images, "equipment_gold", (150, 122, 51))
    mesh, side, label = _floor_profile(name, i, m)
    degrees = (0, 270, 180, 90)[side]
    mesh = _fit(mesh.transformed(degrees), measure(image, values))
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    finish_source_surfaces(mesh, canvas, images, f"willow_{name}_")
    return mesh, "Willowbrook " + label
