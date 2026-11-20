"""Steel cases, display storage and upright lockable furniture."""

from math import sin
from statistics import median
from random import Random

from PIL import Image

from model_geometry import Mesh

ROLES = {
    "blue": ("shisan_rpd2_120", "shisan_rpd2_121"),
    "case": ("shisan_rpd2_85", "shisan_rpd2_86"),
    "grid": ("shisan_rpd5_96", "shisan_rpd5_97"),
    "locker": tuple(f"shisan_rpd5_{i}" for i in range(100, 104)),
}


def _materials(images, name, source, role):
    colors = [p[:3] for p in source.getdata() if p[3] > 210]
    if role == "blue":
        colors = [p for p in colors if p[2] > 1.22 * p[0] and p[2] > 87]
    else:
        colors = [p for p in colors if 54 < min(p) < 212 and max(p) - min(p) < 38]
    if colors:
        skin = tuple(round(median(channel)) for channel in zip(*colors))
    else:
        skin = (77, 104, 134) if role == "blue" else (128, 121, 111)
    colors = (
        ("skin", skin),
        ("rim", tuple(min(255, round(c * 1.18 + 14)) for c in skin)),
        ("shadow", tuple(round(c * 0.50) for c in skin)),
        ("black", (31, 34, 32)),
        ("iron", (117, 122, 119)),
        ("white", (176, 180, 170)),
        ("gold", (161, 125, 60)),
        ("wood", (150, 111, 55)),
        ("amber", (178, 136, 56)),
        ("olive", (65, 83, 52)),
    )
    mats = {}
    for label, rgb in colors:
        key = name + "_storage_" + label
        mats[label] = key
        if label in ("skin", "white", "iron"):
            seed = Random(len(name) * 19 + len(role) * 11 + len(label) * 37)
            pixels = []
            freckles = [
                (seed.randrange(48), seed.randrange(48), seed.uniform(1.5, 4.1))
                for _ in range(11)
            ]
            for y in range(48):
                for x in range(48):
                    n = seed.uniform(-0.047, 0.047) + 0.025 * sin(y * 0.32)
                    rust = max(
                        (
                            radius - ((x - a) ** 2 + (y - b) ** 2) ** 0.5
                            for a, b, radius in freckles
                        ),
                        default=0,
                    )
                    shade = max(0, min(0.38, rust * 0.125))
                    pixels.append(
                        tuple(
                            max(
                                0,
                                min(255, round(v * (1 + n) * (1 - shade) + c * shade)),
                            )
                            for v, c in zip(rgb, (87, 49, 28))
                        )
                        + (255,)
                    )
            finish = Image.new("RGBA", (48, 48))
            finish.putdata(pixels)
            images[key] = finish
        else:
            images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return mats


def _case(mesh, m):
    x0, x1, y0, y1 = -0.42, 0.42, -0.34, 0.34
    mesh.box(x0, x1, y0, y1, 0, 0.51, m["black"])
    for z0, z1 in ((0.003, 0.053), (0.435, 0.474), (0.496, 0.544)):
        for y in (-0.337, 0.329):
            mesh.box(x0 - 0.014, x1 + 0.013, y - 0.015, y + 0.017, z0, z1, m["rim"])
        for x in (x0 + 0.006, x1 - 0.007):
            mesh.box(
                x - 0.017,
                x + 0.014,
                y0 - 0.008,
                y1 + 0.008,
                z0 + 0.002,
                z1 - 0.003,
                m["rim"],
            )
    for x in (x0 + 0.013, x1 - 0.014):
        for y in (y0 + 0.015, y1 - 0.015):
            mesh.box(
                x - 0.021, x + 0.021, y - 0.016, y + 0.016, 0.036, 0.518, m["iron"]
            )
    mesh.box(-0.407, 0.407, -0.324, 0.323, 0.50, 0.532, m["black"])
    for x in (-0.141, 0.148):
        mesh.box(x - 0.012, x + 0.012, -0.331, 0.326, 0.523, 0.545, m["iron"])
    mesh.box(-0.133, 0.133, 0.334, 0.354, 0.168, 0.365, m["rim"])
    mesh.box(-0.109, 0.109, 0.349, 0.360, 0.194, 0.343, m["shadow"])
    for x in (-0.09, 0.09):
        mesh.box(x - 0.012, x + 0.012, 0.35, 0.384, 0.226, 0.286, m["iron"])
    mesh.segment((-0.098, 0.379, 0.263), (0.098, 0.379, 0.263), 0.011, m["white"], 8)


def _open_frame(mesh, m, blue):
    out = m["skin"]
    inside = m["shadow"]
    mesh.box(-0.365, 0.365, -0.27, -0.185, 0, 1.654, out)
    mesh.box(-0.371, 0.371, -0.251, 0.277, 0, 0.084, m["rim"])
    mesh.box(-0.373, 0.373, -0.248, 0.285, 1.61, 1.70, m["rim"])
    for x0, x1 in ((-0.370, -0.311), (0.312, 0.367)):
        mesh.box(x0, x1, -0.211, 0.252, 0.057, 1.657, out)
    mesh.box(-0.316, 0.315, -0.186, 0.244, 1.319, 1.366, m["iron"])
    mesh.box(-0.310, 0.309, -0.195, 0.202, 0.143, 0.196, inside)
    if blue:
        # Display stands contain generalized painted training forms with simple profiles.
        for i, material in enumerate(
            (m["olive"], m["wood"], m["black"], m["iron"], m["olive"], m["black"])
        ):
            x = -0.253 + i * 0.10
            height = 0.69 + 0.064 * (i % 3)
            angled = Mesh()
            angled.box(x - 0.029, x + 0.029, -0.045, 0.091, 0.188, 0.367, material)
            angled.box(
                x - 0.019,
                x + 0.019,
                -0.031,
                0.079,
                0.303,
                0.44 + height * 0.38,
                material,
            )
            angled.segment(
                (x, 0.022, 0.412), (x, 0.022, 0.508 + height * 0.68), 0.015, material, 8
            )
            mesh.add(angled)
        mesh.box(-0.289, 0.295, -0.024, 0.083, 0.457, 0.486, m["iron"])
        for x in (-0.302, 0.304):
            mesh.box(x - 0.022, x + 0.022, -0.063, 0.131, 0.181, 0.509, m["shadow"])
        for i in range(4):
            x = -0.225 + 0.14 * i
            mesh.box(x - 0.046, x + 0.048, -0.153, 0.132, 1.355, 1.494, m["olive"])
        mesh.box(0.297, 0.365, 0.247, 0.28, 1.413, 1.543, m["gold"])
    else:
        # A real open grid separates the upper bay from the recessed back plate.
        for x in (-0.303, 0.303):
            mesh.box(x - 0.014, x + 0.014, -0.151, -0.107, 0.884, 1.332, m["iron"])
        for z in (0.902, 1.303):
            mesh.box(-0.309, 0.310, -0.154, -0.102, z - 0.016, z + 0.018, m["iron"])
        for i in range(11):
            x = -0.28 + i * 0.056
            mesh.box(x - 0.006, x + 0.006, -0.138, -0.119, 0.901, 1.315, m["shadow"])
        for i in range(7):
            z = 0.91 + i * 0.059
            mesh.box(-0.306, 0.307, -0.143, -0.126, z - 0.006, z + 0.006, m["shadow"])
        for i in range(6):
            x = -0.252 + i * 0.097
            mesh.box(x - 0.020, x + 0.021, 0.077, 0.193, 0.190, 0.232, m["iron"])
            mesh.box(x - 0.021, x + 0.024, 0.084, 0.148, 0.534, 0.569, m["iron"])
        mesh.box(-0.310, 0.315, -0.188, 0.141, 0.526, 0.553, m["shadow"])
        # Two thin, open door leaves seat into their hinge strips on either side.
        for side in (-1, 1):
            root = 0.352 * side
            panel = Mesh()
            panel.box(-0.146, 0.146, -0.028, 0.020, 0.056, 1.617, m["skin"])
            panel.box(-0.137, 0.137, 0.015, 0.027, 0.104, 1.556, m["rim"])
            for z in (0.245, 1.353):
                panel.box(
                    -0.149, -0.120, -0.038, -0.015, z - 0.041, z + 0.039, m["iron"]
                )
            mesh.add(panel.transformed(side * 66, dx=root, dy=0.347))


def _paired(mesh, m):
    # Two narrow cupboards sit on a boxed yellow-topped bench and lower drawers.
    mesh.box(-0.429, 0.429, -0.350, 0.34, 0, 0.295, m["white"])
    mesh.box(-0.44, 0.44, -0.358, 0.362, 0.273, 0.322, m["amber"])
    for x0, x1 in ((-0.410, -0.005), (0.006, 0.411)):
        mesh.box(x0, x1, -0.287, 0.159, 0.315, 1.532, m["white"])
        mesh.box(x0 + 0.006, x1 - 0.008, 0.156, 0.174, 0.346, 1.51, m["skin"])
        mesh.box(x0 + 0.018, x1 - 0.016, 0.171, 0.182, 0.374, 1.48, m["white"])
        xx = x1 - 0.056
        mesh.box(xx - 0.017, xx + 0.017, 0.179, 0.196, 0.792, 0.886, m["rim"])
        mesh.ellipsoid(xx, 0.193, 0.838, 0.011, 0.007, 0.027, m["shadow"], 10, 5)
        for z in (0.52, 1.25):
            mesh.box(x0 + 0.003, x0 + 0.031, 0.165, 0.192, z, z + 0.071, m["iron"])
        mesh.box(x0 + 0.019, x1 - 0.021, 0.337, 0.353, 0.035, 0.252, m["skin"])
        mesh.box(
            (x0 + x1) * 0.5 - 0.037,
            (x0 + x1) * 0.5 + 0.038,
            0.349,
            0.368,
            0.139,
            0.188,
            m["black"],
        )


def _place(mesh, source, values):
    bounds = source.getchannel("A").point(lambda x: 255 if x > 191 else 0).getbbox()
    x0, y0, x1, y1 = bounds
    vertices = [p for face, _, _ in mesh.faces for p in face]
    txs = [64 * (x - y) for x, y, z in vertices]
    scale = (x1 - x0) / (max(txs) - min(txs))
    dy = [32 * (x + y) * scale for x, y, z in vertices]
    z_lo, z_hi = 0.4, 1.8
    for _ in range(26):
        sz = (z_lo + z_hi) / 2
        rows = [v - 78.383666 * p[2] * sz for v, p in zip(dy, vertices)]
        if max(rows) - min(rows) < y1 - y0:
            z_lo = sz
        else:
            z_hi = sz
    off_u = (values[4] + (x0 + x1) / 2 - 64 - (min(txs) + max(txs)) * scale / 2) / 64
    off_v = (values[5] + (y0 + y1) / 2 - 224 - (min(rows) + max(rows)) / 2) / 32
    shift_x = (off_u + off_v) / 2
    shift_y = (off_v - off_u) / 2
    result = Mesh()
    for points, key, uv in mesh.faces:
        result.face(
            [(x * scale + shift_x, y * scale + shift_y, z * sz) for x, y, z in points],
            key,
            uv,
        )
    return result


def make(owner, name, props, values, image, images, source_art=None):
    role = next((role for role, names in ROLES.items() if name in names), None)
    if owner != "RaccoonCityB42" or role is None:
        return None
    canonical = ROLES[role][0]
    m = _materials(images, canonical, source_art[canonical][1], role)
    mesh = Mesh()
    if role == "case":
        _case(mesh, m)
    elif role == "locker":
        _paired(mesh, m)
    else:
        _open_frame(mesh, m, role == "blue")
    turn = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    description = {
        "case": "Grounded black steel case with silver frame rails and a recessed carry handle",
        "locker": "Two narrow weathered metal lockers with brass hardware above an amber bench and storage drawers",
        "blue": "Blue open training-display cabinet with deep shelves and inert painted forms",
        "grid": "Open grey locker with finite door leaves, open upper grid and individual storage slots",
    }[role]
    return _place(mesh.transformed(turn), image, values), description
