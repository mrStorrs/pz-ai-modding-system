"""Small domed silver birdcage containing a yellow-headed blue budgerigar."""

import math
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_furniture_4_67"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    pre = "birdcage3_"
    colors = {
        "silver": (170, 175, 169),
        "edge": (146, 153, 149),
        "base": (66, 69, 59),
        "floor": (119, 124, 114),
        "cyan": (24, 146, 179),
        "wing": (40, 128, 153),
        "tail": (20, 113, 154),
        "head": (195, 184, 94),
        "beak": (156, 137, 65),
        "eye": (25, 30, 24),
        "perch": (145, 127, 82),
        "cup": (212, 204, 173),
        "seed": (132, 122, 82),
    }
    for k, c in colors.items():
        if pre + k not in images:
            images[pre + k] = Image.new("RGBA", (8, 8), c + (255,))
    m = Mesh()

    def seg(a, b, r, k, s=4):
        m.segment(a, b, r, pre + k, s)

    def ball(x, y, z, rx, ry, rz, k, s=10, r=5):
        m.ellipsoid(x, y, z, rx, ry, rz, pre + k, s, r)

    def tor(x, y, z, r, t, k, s=24):
        m.torus(x, y, z, r, t, pre + k, s, 4)

    m.frustum(0, 0, 0, 0.218, 0.228, 0.035, pre + "base", 28)
    m.frustum(0, 0, 0.035, 0.228, 0.222, 0.025, pre + "edge", 28)
    m.frustum(0, 0, 0.060, 0.222, 0.212, 0.018, pre + "silver", 28)
    m.frustum(0, 0, 0.078, 0.211, 0.211, 0.006, pre + "floor", 28)
    # Open cylindrical body and curved dome, with finite individual wires.
    for i in range(20):
        a = math.tau * i / 20
        x, y = 0.207 * math.cos(a), 0.207 * math.sin(a)
        seg((x, y, 0.078), (x, y, 0.49), 0.0033, "silver")
        path = [
            (
                0.207 * math.cos(t) * math.cos(a),
                0.207 * math.cos(t) * math.sin(a),
                0.49 + 0.217 * math.sin(t),
            )
            for t in (0, 0.25, 0.50, 0.75, 1.00, 1.25, math.pi / 2)
        ]
        for aa, bb in zip(path, path[1:]):
            seg(aa, bb, 0.0033, "silver")
    for z in (0.09, 0.16, 0.32, 0.49):
        tor(0, 0, z, 0.207, 0.0044, "silver")
    tor(0, 0, 0.49 + 0.217 * math.sin(0.66), 0.207 * math.cos(0.66), 0.0035, "silver")
    ball(0, 0, 0.711, 0.012, 0.012, 0.012, "edge", 8, 4)
    loop = Mesh()
    loop.torus(0, 0, 0, 0.023, 0.005, pre + "edge", 12, 4)
    for ps, k, uv in loop.faces:
        m.face([(x, -z, y + 0.740) for x, y, z in ps], k, uv)
    # Perch joins opposite bars; feet connect the body to the perch.
    seg((-0.196, 0.035, 0.232), (0.196, 0.035, 0.232), 0.009, "perch", 8)
    for x in (-0.025, 0.005):
        seg((x, 0.012, 0.275), (x, 0.035, 0.242), 0.004, "beak", 5)
        seg((x - 0.012, 0.035, 0.239), (x + 0.012, 0.035, 0.239), 0.003, "beak", 5)
    ball(-0.015, 0.012, 0.310, 0.048, 0.037, 0.073, "cyan", 12, 6)
    ball(-0.048, 0.016, 0.368, 0.034, 0.029, 0.039, "head", 10, 5)
    ball(-0.017, 0.043, 0.310, 0.040, 0.012, 0.053, "wing", 10, 5)
    ball(-0.017, -0.020, 0.310, 0.040, 0.012, 0.053, "wing", 10, 5)
    # Long tapered blue tail slopes down behind the perched bird.
    tail = Mesh()
    tail.frustum(0, 0, 0, 0.004, 0.020, 0.18, pre + "tail", 8)
    for ps, k, uv in tail.faces:
        m.face(
            [(0.090 - x - 0.52 * z, y - 0.005, 0.115 + 0.85 * z) for x, y, z in ps],
            k,
            uv,
        )
    ball(-0.063, 0.039, 0.378, 0.005, 0.003, 0.005, "eye", 8, 4)
    ball(-0.063, -0.006, 0.378, 0.005, 0.003, 0.005, "eye", 8, 4)
    seg((-0.074, 0.016, 0.365), (-0.092, 0.016, 0.354), 0.009, "beak", 6)
    # Pale cup has an inset feed surface and a raised rounded lip.
    m.frustum(-0.125, 0.085, 0.187, 0.042, 0.055, 0.070, pre + "cup", 12)
    m.frustum(-0.125, 0.085, 0.257, 0.045, 0.045, 0.006, pre + "seed", 12)
    tor(-0.125, 0.085, 0.265, 0.050, 0.005, "cup", 12)
    seg((-0.188, 0.085, 0.214), (-0.154, 0.085, 0.214), 0.005, "silver", 6)
    # Small front door frame follows the body curvature, retaining real openings.
    for a in (0.16, 0.84):
        a *= math.pi
        seg(
            (0.209 * math.cos(a), 0.209 * math.sin(a), 0.19),
            (0.209 * math.cos(a), 0.209 * math.sin(a), 0.42),
            0.004,
            "edge",
        )
    for z in (0.19, 0.42):
        for i in range(6):
            a = (0.16 + 0.68 * i / 6) * math.pi
            b = (0.16 + 0.68 * (i + 1) / 6) * math.pi
            seg(
                (0.209 * math.cos(a), 0.209 * math.sin(a), z),
                (0.209 * math.cos(b), 0.209 * math.sin(b), z),
                0.004,
                "edge",
            )
    return (
        m,
        "Domed silver tabletop birdcage with blue budgerigar, perch, feed cup and hanging eye",
    )
