"""Eleven closed tethered balloon ovoids preserving each source arrangement."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_5_22", "shisan_furniture_5_23"}
COLORS = ("yellow", "white", "green", "blue", "red", "purple", "orange")
# Pixel centers and depth are independently fitted to both actual source views.
LAYOUTS = {
    22: [
        ("yellow", 49.5, 89, -0.12),
        ("white", 72, 102, -0.05),
        ("green", 89.5, 99, 0.15),
        ("blue", 42.5, 108.5, 0.23),
        ("red", 46, 132, -0.02),
        ("red", 70, 130, 0.30),
        ("yellow", 78, 135, -0.15),
        ("purple", 22, 146, 0.12),
        ("orange", 51.5, 162.5, 0.24),
        ("purple", 89.5, 150, 0.35),
        ("blue", 96, 158.5, -0.04),
    ],
    23: [
        ("yellow", 42, 102, -0.05),
        ("white", 64, 104, -0.22),
        ("green", 79, 88, -0.10),
        ("blue", 68, 116, 0.25),
        ("red", 59, 141, -0.06),
        ("yellow", 84, 137, 0.05),
        ("red", 96, 126, 0.30),
        ("purple", 111, 138, -0.10),
        ("blue", 100, 153, -0.30),
        ("purple", 54, 163, 0.20),
        ("orange", 82, 165, 0.30),
    ],
}


def materials(images, source_art):
    values, source = source_art["shisan_furniture_5_22"]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(source, (values[4], values[5]))
    keys = {}
    for name in COLORS:
        _, cx, cy, _ = next(row for row in LAYOUTS[22] if row[0] == name)
        samples = [
            canvas.getpixel((round(cx) + dx, round(cy) + dy))
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
        ]
        if any(p[3] < 240 for p in samples):
            raise ValueError("Balloon color sample crosses source silhouette")
        rgb = tuple(
            min(255, round(sum(p[j] for p in samples) / len(samples) * 1.10))
            for j in range(3)
        )
        key = "colorful_balloon1_" + name
        keys[name] = key
        if key in images:
            continue
        im = Image.new("RGBA", (64, 64))
        for y in range(64):
            for x in range(64):
                # The source has a soft front-facing gloss point on otherwise plain latex.
                spot = (
                    math.exp(
                        -((x / 63 - 0.13) ** 2 / 0.0017 + (y / 63 - 0.27) ** 2 / 0.0045)
                    )
                    * 0.42
                )
                im.putpixel(
                    (x, y), tuple(round(c + (255 - c) * spot) for c in rgb) + (255,)
                )
        images[key] = im
    for name, c in [("string", (165, 161, 140)), ("tie", (155, 149, 126))]:
        key = "colorful_balloon1_" + name
        keys[name] = key
        if key not in images:
            images[key] = Image.new("RGBA", (8, 8), c + (255,))
    return keys


def balloon(m, x, y, z, key):
    n = 20
    profiles = [
        (-0.205, 0.018),
        (-0.18, 0.051),
        (-0.14, 0.086),
        (-0.09, 0.116),
        (-0.025, 0.139),
        (0.04, 0.143),
        (0.10, 0.132),
        (0.15, 0.108),
        (0.185, 0.065),
    ]
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / n),
                y + r * math.sin(i * math.tau / n),
                z + h,
            )
            for i in range(n)
        ]
        for h, r in profiles
    ]
    for i in range(n):
        j = (i + 1) % n
        m.face(
            [(x, y, z - 0.22), rings[0][j], rings[0][i]],
            key,
            [(i / n, 1), ((i + 1) / n, 0.965), (i / n, 0.965)],
        )
        m.face(
            [rings[-1][i], rings[-1][j], (x, y, z + 0.205)],
            key,
            [(i / n, 0.045), ((i + 1) / n, 0.045), (i / n, 0)],
        )
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            v0 = 1 - (profiles[k][0] + 0.22) / 0.425
            v1 = 1 - (profiles[k + 1][0] + 0.22) / 0.425
            m.face(
                [a[i], a[j], b[j], b[i]],
                key,
                [(i / n, v0), ((i + 1) / n, v0), ((i + 1) / n, v1), (i / n, v1)],
            )
    m.frustum(x, y, z - 0.242, 0.011, 0.004, 0.022, key, 7)
    return (x, y, z - 0.242)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Balloons require original source colors")
    keys = materials(images, source_art)
    m = Mesh()
    m.frustum(0, 0, 0, 0.006, 0.004, 0.018, keys["tie"], 8)
    for color, px, py, depth in LAYOUTS[int(name.rsplit("_", 1)[1])]:
        delta = (px - 64) / 64
        x = (depth + delta) / 2
        y = (depth - delta) / 2
        z = (224 + 32 * depth - py) / 78.383666
        neck = balloon(m, x, y, z, keys[color])
        anchor = (0, 0, 0.018)
        # Individual light strings connect every actual neck to the observed common tie.
        pts = [
            anchor,
            (
                neck[0] * 0.31 + 0.009,
                neck[1] * 0.31 - 0.007,
                0.018 + (neck[2] - 0.018) * 0.31,
            ),
            (
                neck[0] * 0.67 + 0.007,
                neck[1] * 0.67 - 0.005,
                0.018 + (neck[2] - 0.018) * 0.67,
            ),
            neck,
        ]
        for a, b in zip(pts, pts[1:]):
            m.segment(a, b, 0.0035, keys["string"], 4)
    m.smooth(keys[color] for color in COLORS)
    return (
        m,
        "Eleven tied latex balloons: two yellow/blue/red/purple plus white, green and orange, with connected strings and source-specific arrangement",
    )
