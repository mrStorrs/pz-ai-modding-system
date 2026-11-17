"""Glazed terrarium with pale branches, foliage and a perched green lizard."""

import math, random
from PIL import Image
from model_geometry import Mesh
from raccoon_luxury_tank1 import driftwood
from raccoon_bedroom import planar_uv
from begonia_furniture import chamfer

NAMES = {"shisan_furniture_4_62", "shisan_furniture_4_63"}
FOOT_CONTACTS = {
    (-0.025, -1): (-0.01, -0.025, 0.8319),
    (-0.025, 1): (-0.01, 0.015, 0.8361),
    (0.115, -1): (0.13, 0.004, 0.8164),
    (0.115, 1): (0.13, 0.044, 0.8213),
}


def fit_reference(mesh, values, image):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = (bounds[i] + values[4 + i % 2] for i in range(4))

    def projected(m):
        points = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points),
            max(p[1] for p in points),
        )

    a, b, c, d = projected(mesh)
    xy = (x1 - x0) / (c - a)
    mesh.faces = [
        ([(x * xy, y * xy, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    original = mesh
    lo, hi = 0.4, 1.4
    for _ in range(40):
        factor = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * factor) for x, y, z in ps], k, u)
            for ps, k, u in original.faces
        ]
        a, b, c, d = projected(trial)
        if d - b < y1 - y0:
            lo = factor
        else:
            hi = factor
    a, b, c, d = projected(trial)
    screen_x = ((x0 + x1 - a - c) / 2) / 64
    screen_y = ((y0 + y1 - b - d) / 2) / 32
    return trial.transformed(dx=(screen_x + screen_y) / 2, dy=(screen_y - screen_x) / 2)


def climbing_log(m, key):
    for path, radius in (
        ([(0.04, -0.02, 0.065), (0.03, 0.01, 0.38), (-0.02, -0.01, 0.76)], 0.080),
        ([(-0.02, -0.01, 0.76), (0.09, -0.13, 1.10), (0.31, -0.24, 1.29)], 0.042),
        ([(-0.02, -0.01, 0.76), (-0.19, 0.09, 0.83), (-0.27, 0.11, 0.92)], 0.035),
        ([(0.02, 0.01, 0.46), (0.31, 0.10, 0.66), (0.42, 0.12, 0.89)], 0.040),
        ([(-0.02, -0.01, 0.76), (0.08, 0.02, 0.80), (0.20, 0.03, 0.81)], 0.028),
    ):
        driftwood(m, path, radius, key)
    m.ellipsoid(-0.02, -0.01, 0.76, 0.075, 0.060, 0.080, key, 8, 4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Lizard tank requires original complete artwork")
    pre = "lizard_tank_"
    if pre + "wall" not in images:
        v, im = source_art["shisan_furniture_4_62"]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        wall = c.crop((111, 142, 119, 157))
        if wall.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Rear stone finish crosses alpha")
        tile = (
            wall.convert("RGB")
            .point(lambda v: min(255, round(v * 1.2)))
            .convert("RGBA")
            .resize((16, 30), Image.Resampling.BICUBIC)
        )
        texture = Image.new("RGBA", (128, 192))
        for yy in range(0, 192, 30):
            for xx in range(0, 128, 16):
                texture.paste(
                    (
                        tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                        if (xx // 16 + yy // 30) % 2
                        else tile
                    ),
                    (xx, yy),
                )
        images[pre + "wall"] = texture
        wood = c.crop((93, 162, 97, 166))
        if wood.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Pale log finish crosses alpha")
        images[pre + "woodlight"] = (
            wood.convert("RGB")
            .point(lambda v: min(255, round(v * 1.12)))
            .convert("RGBA")
            .resize((32, 32), Image.Resampling.BILINEAR)
        )
        soil = Image.new("RGBA", (64, 64))
        rng = random.Random(27)
        for yy in range(64):
            for xx in range(64):
                n = rng.randrange(-16, 17)
                soil.putpixel((xx, yy), (73 + n, 61 + n, 38 + n, 255))
        images[pre + "soil"] = soil
        images[pre + "glass"] = Image.new("RGBA", (8, 8), (152, 163, 158, 40))
    colors = {
        "frame": (114, 121, 122),
        "rail": (58, 64, 62),
        "dark": (34, 43, 39),
        "silver": (164, 177, 179),
        "bark": (142, 123, 87),
        "woodlight": (181, 165, 124),
        "leaf": (49, 89, 37),
        "leaflight": (81, 112, 45),
        "vine": (64, 79, 35),
        "lizard": (138, 161, 62),
        "belly": (164, 176, 86),
        "eye": (21, 29, 12),
        "rock": (153, 137, 100),
        "water": (76, 84, 63),
    }
    for k, col in colors.items():
        images.setdefault(pre + k, Image.new("RGBA", (8, 8), col + (255,)))
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, k):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + k)
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
            sp = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if sp[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            m.faces[j] = (
                ps,
                ma,
                [
                    ((p[aa] - lo[aa]) / sp[aa], 1 - (p[bb] - lo[bb]) / sp[bb])
                    for p in ps
                ],
            )

    def seg(a, b, r, k, s=7):
        m.segment(a, b, r, pre + k, s)

    def ball(x, y, z, rx, ry, rz, k, s=8, r=4):
        start = len(m.faces)
        m.ellipsoid(x, y, z, rx, ry, rz, pre + k, s, r)
        if k in ("leaf", "leaflight"):
            a = 0.65 * math.sin(11 * x + 7 * z)
            ca, sa = math.cos(a), math.sin(a)
            for i in range(start, len(m.faces)):
                ps, key, uv = m.faces[i]
                m.faces[i] = (
                    [
                        (
                            x + (px - x) * ca - (py - y) * sa,
                            y + (px - x) * sa + (py - y) * ca,
                            pz,
                        )
                        for px, py, pz in ps
                    ],
                    key,
                    uv,
                )

    chamfer(m, -0.34, 0.67, -0.33, 0.33, 0, 0.035, 0.015, pre + "frame")
    box(-0.315, 0.645, -0.305, 0.305, 0.035, 0.068, "soil")
    box(-0.325, 0.655, -0.325, -0.306, 0.035, 1.41, "wall")
    # All three exposed walls retain finite glass thickness and original alpha.
    box(-0.330, -0.324, -0.305, 0.31, 0.035, 1.41, "glass")
    box(0.654, 0.660, -0.305, 0.31, 0.035, 1.41, "glass")
    box(-0.324, 0.654, 0.305, 0.311, 0.035, 1.41, "glass")
    chamfer(m, -0.34, 0.67, -0.33, 0.33, 1.41, 1.445, 0.015, pre + "frame")
    for x in (-0.328, 0.657):
        box(x - 0.003, x + 0.003, 0.309, 0.318, 0.035, 1.41, "dark")
    box(0.165, 0.171, 0.310, 0.320, 0.035, 1.41, "dark")
    vent_start = len(m.faces)
    # Perforated front ventilation/latch rail has actual repeated rectangular holes.
    for z0, z1 in ((0.405, 0.414), (0.451, 0.460)):
        box(-0.325, 0.657, 0.312, 0.329, z0, z1, "rail")
    for i in range(25):
        x = -0.325 + 0.982 * i / 24
        box(x - 0.005, x + 0.005, 0.312, 0.329, 0.414, 0.451, "rail")
    seg((0.168, 0.329, 0.433), (0.168, 0.335, 0.433), 0.029, "silver", 12)
    for a in (0, 2.094, 4.189):
        seg(
            (0.168, 0.336, 0.433),
            (0.168 + 0.021 * math.cos(a), 0.336, 0.433 + 0.021 * math.sin(a)),
            0.005,
            "dark",
            5,
        )
    m.faces[vent_start:] = [
        ([(x, y, z + 0.124191100) for x, y, z in ps], key, uv)
        for ps, key, uv in m.faces[vent_start:]
    ]
    # Pale forked climbing log: all forks join the trunk and stand on the substrate.
    climbing_log(m, pre + "woodlight")
    ball(-0.20, 0.02, 0.105, 0.085, 0.060, 0.04, "rock", 9, 4)
    # Shallow rock-edged drinking bowl on the floor.
    m.frustum(0.29, 0.17, 0.068, 0.084, 0.075, 0.035, pre + "rock", 12)
    m.frustum(0.29, 0.17, 0.103, 0.061, 0.061, 0.003, pre + "water", 12)
    m.torus(0.29, 0.17, 0.108, 0.068, 0.011, pre + "rock", 12, 4)
    # Low bush is assembled from multiple slender stems and volumetric leaves.
    for j in range(7):
        a = j * 2.4
        x = 0.39 + 0.08 * math.cos(a)
        y = -0.12 + 0.07 * math.sin(a)
        h = 0.40 + 0.07 * (j % 3)
        seg((0.39, -0.12, 0.068), (x, y, h), 0.006, "vine", 5)
        for q in range(3):
            t = 0.4 + 0.23 * q
            xx = 0.39 + (x - 0.39) * t
            yy = -0.12 + (y + 0.12) * t
            zz = 0.068 + (h - 0.068) * t
            for side in (-1, 1):
                ball(
                    xx + side * 0.027,
                    yy,
                    zz,
                    0.060,
                    0.025,
                    0.028,
                    "leaf" if j % 2 else "leaflight",
                    6,
                    4,
                )
    # Rear trailing vine leaves cluster near the high left of the source backdrop.
    seg((-0.16, -0.28, 0.068), (-0.16, -0.28, 0.20), 0.004, "vine", 5)
    for j in range(17):
        z = 0.20 + j * 0.063
        x = -0.16 + 0.028 * math.sin(j * 0.8)
        seg((x, -0.28, z), (x + 0.008, -0.28, z + 0.065), 0.004, "vine", 5)
        ball(
            x + (0.025 if j % 2 else -0.025),
            -0.265,
            z + 0.025,
            0.050,
            0.014,
            0.032,
            "leaflight" if j % 3 == 0 else "leaf",
            6,
            4,
        )
    # Visible lime-green occupant lies across the fork; legs and toes grasp the branch.
    ball(0.045, -0.005, 0.867, 0.126, 0.041, 0.045, "lizard", 12, 5)
    ball(0.180, -0.006, 0.873, 0.044, 0.034, 0.031, "belly", 10, 5)
    for y in (-0.036, 0.027):
        ball(0.200, y, 0.883, 0.004, 0.003, 0.005, "eye", 7, 4)
    for x in (-0.025, 0.115):
        for side in (-1, 1):
            a = (x, side * 0.026, 0.855)
            c = FOOT_CONTACTS[x, side]
            b = (x - 0.018, side * 0.065, (0.855 + c[2]) / 2 - 0.008)
            seg(a, b, 0.010, "lizard", 6)
            seg(b, c, 0.006, "lizard", 5)
            for off in (-0.012, 0, 0.012):
                seg(
                    c,
                    (c[0] + off, c[1] + side * 0.006, c[2] - 0.008),
                    0.0025,
                    "belly",
                    4,
                )
    points = [
        (-0.075, 0, 0.865),
        (-0.16, -0.01, 0.84),
        (-0.22, -0.01, 0.77),
        (-0.235, 0.01, 0.68),
        (-0.205, 0.02, 0.64),
    ]
    for j, (a, b) in enumerate(zip(points, points[1:])):
        seg(a, b, 0.020 - j * 0.004, "lizard", 6)
    for key in ("woodlight", "rock"):
        planar_uv(m, pre + key, 0.1)
    if props["Facing"] == "E":
        m = m.transformed(270)
    return (
        fit_reference(m, values, image),
        "Gray-framed glass terrarium with beige rear wall, branches, live green lizard, vines and bowl",
    )
