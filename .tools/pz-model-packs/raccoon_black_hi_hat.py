"""Brass hi-hat pair with a telescoping chrome tripod and connected foot pedal."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_bar_stool import metal_finish

NAMES = {"shisan_furniture_5_68", "shisan_furniture_5_76"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Hi-hat requires original source cymbal finish")
    pre = "black_hi_hat_"
    if pre + "top" not in images:
        v, im = source_art["shisan_furniture_5_68"]
        c = Image.new("RGBA", (128, 256), (172, 162, 99, 255))
        raw = Image.new("RGBA", (128, 256))
        raw.paste(im, (v[4], v[5]))
        for yy in range(132, 162):
            for xx in range(18, 74):
                col = raw.getpixel((xx, yy))
                if col[3] >= 240:
                    if 40 <= xx <= 50 and 136 <= yy <= 149 and max(col[:3]) < 75:
                        col = (172, 162, 99, 255)
                    c.putpixel((xx, yy), col[:3] + (255,))
        images[pre + "top"] = c.crop((16, 130, 77, 163))
    colors = {
        "brass": (163, 153, 92),
        "silver": (150, 157, 148),
        "steel": (109, 121, 117),
        "dark": (28, 34, 30),
        "rubber": (21, 25, 23),
        "felt": (51, 53, 35),
    }
    for k, col in colors.items():
        images.setdefault(pre + k, Image.new("RGBA", (8, 8), col + (255,)))
    m = Mesh()

    def seg(a, b, r, k, s=8):
        m.segment(a, b, r, pre + k, s)

    def ball(x, y, z, rx, ry, rz, k):
        m.ellipsoid(x, y, z, rx, ry, rz, pre + k, 8, 4)

    def cymbal(offset, source):
        profile = [
            (0.28, 1.030),
            (0.09, 1.045),
            (0.055, 1.078),
            (0.014, 1.085),
            (0.014, 1.079),
            (0.055, 1.071),
            (0.09, 1.039),
            (0.28, 1.024),
        ]
        for j, (ra, za) in enumerate(profile):
            rb, zb = profile[(j + 1) % len(profile)]
            for i in range(32):
                a = math.tau * i / 32
                b = math.tau * (i + 1) / 32
                ps = [
                    (r * math.cos(t), r * math.sin(t), z + offset)
                    for r, z, t in ((ra, za, a), (ra, za, b), (rb, zb, b), (rb, zb, a))
                ]
                key = pre + ("top" if source and j < 3 else "brass")
                if key == pre + "top":
                    uv = [
                        (
                            (64 * (x - y - 0.3) + 64 - 16) / 60,
                            (224 + 32 * (x + y + 0.1) - 78.383666 * z - 130) / 32,
                        )
                        for x, y, z in ps
                    ]
                else:
                    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
                m.face(ps, key, uv)

    cymbal(0, True)
    cymbal(-0.020, False)
    # Telescoping stand and connected clutch washers under/above the paired shells.
    m.frustum(0, 0, 0.07, 0.017, 0.017, 0.34, pre + "silver", 10)
    m.frustum(0, 0, 0.41, 0.010, 0.010, 0.59, pre + "steel", 10)
    for z in (0.32, 0.39, 0.44):
        m.frustum(0, 0, z, 0.024, 0.024, 0.035, pre + "silver", 10)
    m.frustum(0, 0, 0.994, 0.022, 0.022, 0.018, pre + "felt", 10)
    m.frustum(0, 0, 1.085, 0.018, 0.018, 0.017, pre + "felt", 10)
    m.frustum(0, 0, 1.102, 0.010, 0.010, 0.029, pre + "dark", 8)
    seg((-0.022, 0, 1.115), (0.022, 0, 1.115), 0.005, "silver", 6)
    # Three legs and lower braces keep the footprint open from all angles.
    for deg in (45, 165, 285):
        a = math.radians(deg)
        foot = (0.34 * math.cos(a), 0.34 * math.sin(a), 0.014)
        seg((0, 0, 0.39), foot, 0.012, "silver", 6)
        seg(
            (0, 0, 0.17),
            (0.22 * math.cos(a), 0.22 * math.sin(a), 0.15),
            0.008,
            "steel",
            6,
        )
        ball(*foot, 0.024, 0.024, 0.014, "rubber")
    # Pedal points diagonally behind the S view, as in the clear E reference.
    ax, ay = -math.sqrt(0.5), -math.sqrt(0.5)
    bx, by = -math.sqrt(0.5), math.sqrt(0.5)
    q = Mesh()
    q.box(-0.045, 0.045, 0, 0.45, 0, 0.012, pre + "silver")
    for ps, key, _ in q.faces:
        world = [
            (bx * x + ax * y, by * x + ay * y, 0.070 - 0.11 * y + z) for x, y, z in ps
        ]
        m.face(world, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for side in (-1, 1):
        seg(
            (bx * 0.050 * side, by * 0.050 * side, 0.06),
            (bx * 0.050 * side + ax * 0.45, by * 0.050 * side + ay * 0.45, 0.015),
            0.008,
            "steel",
            6,
        )
    seg((ax * 0.06, ay * 0.06, 0.07), (0, 0, 0.18), 0.006, "dark", 6)
    for u in (0.15, 0.21, 0.27, 0.33, 0.39):
        seg(
            (ax * u + bx * 0.03, ay * u + by * 0.03, 0.083 - 0.11 * u),
            (ax * u - bx * 0.03, ay * u - by * 0.03, 0.083 - 0.11 * u),
            0.003,
            "dark",
            4,
        )
    seg(
        (bx * 0.065, by * 0.065, 0.065),
        (-bx * 0.065, -by * 0.065, 0.065),
        0.010,
        "silver",
        8,
    )
    ball(ax * 0.45, ay * 0.45, 0.014, 0.055, 0.035, 0.014, "rubber")
    m.smooth([pre + "top", pre + "brass"])
    metal_finish(m, images, pre + "silver")
    metal_finish(m, images, pre + "steel")
    # Apply source-derived local origin, then the verified facing turn.
    m = m.transformed(dx=-0.10, dy=0.20)
    if props["Facing"] == "E":
        m = m.transformed(270)
    floor = min(p[2] for ps, _, _ in m.faces for p in ps)
    m = m.transformed(dz=-floor)
    return (
        m,
        "Paired brass hi-hat cymbals with chrome tripod braces, clutch and connected foot pedal",
    )
