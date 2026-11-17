"""Cream molded wraparound chair with orange pad and four-spoke swivel base."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh

NAMES = {f"shisan_kfc_{i}" for i in range(28, 32)}


def textures(images, art):
    p = "kfc_chair_"
    colors = {
        "edge": (211, 202, 183),
        "metal": (37, 41, 38),
        "rubber": (24, 29, 25),
        "silver": (104, 111, 103),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))
    for k, idx, q, size in [
        ("inner", 28, (22, 10, 31, 19), (24, 24)),
        ("outer", 30, (17, 22, 29, 29), (24, 16)),
        ("orange", 28, (15, 34, 23, 39), (24, 12)),
    ]:
        if p + k not in images:
            im = art[f"shisan_kfc_{idx}"][1].crop(q)
            assert im.getchannel("A").getextrema()[0] >= 240, (
                k,
                im.getchannel("A").getextrema(),
            )
            im = im.resize(size)
            im.putalpha(255)
            images[p + k] = ImageEnhance.Brightness(im).enhance(
                {"inner": 1.25, "outer": 1.18, "orange": 1.08}[k]
            )
    return {k: p + k for k in [*colors, "inner", "outer", "orange"]}


def shell(m, t):
    n = 32
    layers = 5
    outer = []
    inner = []
    for j in range(layers + 1):
        s = j / layers
        row = []
        inrow = []
        for i in range(n + 1):
            a = math.radians(150 + 240 * i / n)
            height = 0.500 + 0.235 * max(0, -math.sin(a)) ** 0.8
            rx = 0.210 + 0.045 * math.sin(s * math.pi / 2)
            ry = 0.175 + 0.065 * math.sin(s * math.pi / 2)
            z = 0.38 + s * (height - 0.38)
            row.append((rx * math.cos(a), ry * math.sin(a), z))
            inrow.append(((rx - 0.014) * math.cos(a), (ry - 0.014) * math.sin(a), z))
        outer.append(row)
        inner.append(inrow)
    for j in range(layers):
        for i in range(n):
            uv = [
                (i / n, 1 - j / layers),
                ((i + 1) / n, 1 - j / layers),
                ((i + 1) / n, 1 - (j + 1) / layers),
                (i / n, 1 - (j + 1) / layers),
            ]
            m.face(
                [outer[j][i], outer[j][i + 1], outer[j + 1][i + 1], outer[j + 1][i]],
                t["outer"],
                uv,
            )
            m.face(
                [inner[j][i], inner[j + 1][i], inner[j + 1][i + 1], inner[j][i + 1]],
                t["inner"],
                [uv[k] for k in (0, 3, 2, 1)],
            )
    for i in range(n):
        m.face(
            [outer[-1][i], outer[-1][i + 1], inner[-1][i + 1], inner[-1][i]], t["edge"]
        )
        m.face([outer[0][i + 1], outer[0][i], inner[0][i], inner[0][i + 1]], t["edge"])
    for j in range(layers):
        m.face([outer[j][0], outer[j + 1][0], inner[j + 1][0], inner[j][0]], t["edge"])
        m.face(
            [outer[j][-1], inner[j][-1], inner[j + 1][-1], outer[j + 1][-1]], t["edge"]
        )


def pad(m, k):
    n = 24
    rows = [
        [
            (
                rx * math.cos(i * math.tau / n),
                0.025 + ry * math.sin(i * math.tau / n),
                z,
            )
            for i in range(n)
        ]
        for rx, ry, z in (
            (0.195, 0.170, 0.393),
            (0.220, 0.195, 0.405),
            (0.220, 0.195, 0.424),
            (0.204, 0.181, 0.441),
            (0.160, 0.140, 0.449),
        )
    ]
    uv = lambda ps: [(x / 0.440 + 0.5, (y - 0.025) / 0.390 + 0.5) for x, y, z in ps]
    m.face(rows[0][::-1], k, uv(rows[0][::-1]))
    m.face(rows[-1], k, uv(rows[-1]))
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            q = (i + 1) % n
            ps = [a[i], a[q], b[q], b[i]]
            m.face(ps, k, uv(ps))


def whole(images, art):
    t = textures(images, art)
    m = Mesh()
    shell(m, t)
    pad(m, t["orange"])
    # Seat pan and central swivel post support the molded shell and cushion.
    pan = Mesh()
    pan.frustum(0, 0.015, 0.365, 0.185, 0.195, 0.028, t["edge"], 24)
    pan.faces = [
        ([(x, y * 0.88, z) for x, y, z in ps], k, uv) for ps, k, uv in pan.faces
    ]
    m.add(pan)
    m.frustum(0, 0, 0.095, 0.027, 0.025, 0.270, t["metal"], 10)
    m.frustum(0, 0, 0.09, 0.042, 0.03, 0.025, t["metal"], 10)
    for i in range(4):
        a = i * math.pi / 2
        x = 0.30 * math.cos(a)
        y = 0.30 * math.sin(a)
        m.segment((0, 0, 0.108), (x, y, 0.065), 0.010, t["metal"], 4)
        m.segment((x, y, 0.038), (x, y, 0.073), 0.010, t["silver"], 6)
        # Compact caster wheel; its lowest point is on the ground.
        dx = 0.014 * math.cos(a + math.pi / 2)
        dy = 0.014 * math.sin(a + math.pi / 2)
        m.segment(
            (x - dx, y - dy, 0.025), (x + dx, y + dy, 0.025), 0.025, t["rubber"], 10
        )
    m.smooth({t["inner"], t["outer"], t["orange"]})
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Chair requires all four original source facings")
    m = whole(images, source_art).transformed(
        {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    )
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 240 else 0).getbbox()
    source = [bounds[i] + values[4 + i % 2] for i in range(4)]
    pixels = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for ps, _, _ in m.faces
        for x, y, z in ps
    ]
    target = [min(p[j] for p in pixels) for j in (0, 1)] + [
        max(p[j] for p in pixels) for j in (0, 1)
    ]
    sx = ((source[0] + source[2]) - (target[0] + target[2])) / 128
    sy = ((source[1] + source[3]) - (target[1] + target[3])) / 64
    return (
        m.transformed(dx=(sx + sy) / 2, dy=(sy - sx) / 2),
        "Cream molded wraparound shell chair with orange rounded seat pad and dark four-spoke caster swivel base",
    )
