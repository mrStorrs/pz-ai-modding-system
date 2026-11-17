"""Hexagonal two-tier side table and actual standing triangle-art picture frame."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_livingroom_12", "shisan_livingroom_13"}


def textures(images, art):
    p = "luxury_desk_lamp_holder_"
    colors = {
        "cream": (225, 215, 194),
        "gold": (135, 115, 73),
        "frameback": (41, 42, 35),
        "support": (96, 98, 88),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))
    for k, idx, q, size in [
        ("top", 12, (48, 42, 62, 50), (24, 14)),
        ("lower", 12, (42, 104, 56, 112), (24, 14)),
    ]:
        if p + k not in images:
            im = art[f"shisan_livingroom_{idx}"][1].crop(q)
            assert im.getchannel("A").getextrema()[0] > 230, (
                k,
                im.getchannel("A").getextrema(),
            )
            im = im.resize(size)
            im.putalpha(255)
            images[p + k] = im
    if p + "art" not in images:
        im = art["shisan_livingroom_13"][1].transform(
            (24, 32),
            Image.Transform.QUAD,
            (30, 7, 29, 37, 51, 32, 51, 3),
            Image.Resampling.BICUBIC,
        )
        assert im.getchannel("A").getextrema()[0] > 180
        im.putalpha(255)
        images[p + "art"] = im
    return {k: p + k for k in [*colors, "top", "lower", "art"]}


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def shelf(m, z0, z1, t, key):
    cx, cy = -0.03, 0.025
    r = 0.53
    inner = 0.495
    low = [
        (cx + r * math.cos(i * math.tau / 6), cy + r * math.sin(i * math.tau / 6), z0)
        for i in range(6)
    ]
    outer = [(x, y, z1) for x, y, z in low]
    inside = [
        (
            cx + inner * math.cos(i * math.tau / 6),
            cy + inner * math.sin(i * math.tau / 6),
            z1,
        )
        for i in range(6)
    ]
    m.face(
        low[::-1],
        key,
        [((x - cx) / (2 * r) + 0.5, (y - cy) / (2 * r) + 0.5) for x, y, z in low[::-1]],
    )
    for i in range(6):
        j = (i + 1) % 6
        m.face(
            [low[i], low[j], outer[j], outer[i]],
            t["cream"],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        m.face(
            [outer[i], outer[j], inside[j], inside[i]],
            t["cream"],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    m.face(
        inside,
        key,
        [((x - cx) / (2 * r) + 0.5, (y - cy) / (2 * r) + 0.5) for x, y, z in inside],
    )


def frame(m, t):
    # Width direction is recovered from both source facings, not screen-aligned.
    cx, cy = -0.26, 0.16
    w = (0.30, 0.10)
    normal = (-1 / math.sqrt(10), 3 / math.sqrt(10))
    height = 0.42

    def p(u, v):
        return (cx + w[0] * u + 0.008 * v, cy + w[1] * u - 0.024 * v, 1.14 + height * v)

    def back(q):
        return (q[0] - normal[0] * 0.016, q[1] - normal[1] * 0.016, q[2])

    outer = [p(0.5, 0), p(-0.5, 0), p(-0.5, 1), p(0.5, 1)]
    inside = [p(0.425, 0.06), p(-0.425, 0.06), p(-0.425, 0.94), p(0.425, 0.94)]
    m.face(
        [back(q) for q in outer[::-1]], t["frameback"], [(0, 1), (1, 1), (1, 0), (0, 0)]
    )
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [outer[i], outer[j], inside[j], inside[i]],
            t["gold"],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        m.face(
            [outer[i], back(outer[i]), back(outer[j]), outer[j]],
            t["gold"],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    m.face(inside, t["art"], [(1, 1), (0, 1), (0, 0), (1, 0)])
    # Closed triangular easel flap reaches the tabletop behind the frame.
    hinge = back(p(0, 0.72))
    base = back(p(0, 0))
    foot = (cx - normal[0] * 0.125, cy - normal[1] * 0.125, 1.14)
    u = (w[0] / math.hypot(*w) * 0.025, w[1] / math.hypot(*w) * 0.025)
    a = [(q[0] - u[0], q[1] - u[1], q[2]) for q in (hinge, base, foot)]
    b = [(q[0] + u[0], q[1] + u[1], q[2]) for q in (hinge, base, foot)]
    # The two triangle caps plus three edge faces make an actual solid support.
    m.face(a, t["support"])
    m.face(b[::-1], t["support"])
    for i in range(3):
        j = (i + 1) % 3
        m.face([a[i], b[i], b[j], a[j]], t["support"], [(0, 1), (1, 1), (1, 0), (0, 0)])


def whole(images, art):
    t = textures(images, art)
    m = Mesh()
    shelf(m, 1.11, 1.14, t, t["top"])
    shelf(m, 0.20, 0.235, t, t["lower"])
    for i in range(6):
        a = i * math.tau / 6
        x = -0.03 + 0.53 * math.cos(a)
        y = 0.025 + 0.53 * math.sin(a)
        box(m, x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0, 1.11, t["cream"])
    frame(m, t)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Side table requires both original source facings")
    return (
        whole(images, source_art).transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Cream-framed hexagonal two-tier dark side table with actual gold-black triangle-art picture frame and easel support",
    )
