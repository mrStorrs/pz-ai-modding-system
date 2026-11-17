"""Four-panel mobile military searchlight with stepped base and telescopic mast."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_" + str(i) for i in range(104, 108)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "military_searchlight_"
    colors = {
        "green": (43, 81, 64),
        "greenlight": (67, 102, 76),
        "yellow": (193, 142, 20),
        "dark": (30, 32, 27),
        "rust": (121, 69, 29),
        "silver": (151, 158, 151),
        "lens": (175, 178, 174),
        "back": (119, 129, 136),
        "wire": (66, 91, 105),
        "edge": (165, 157, 117),
    }
    if pre + "green" not in images:
        if source_art is None or "shisan_furniture_2_104" not in source_art:
            raise ValueError("Searchlight needs original source paint")
        v, im = source_art["shisan_furniture_2_104"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        for key, bounds, brightness in [
            ("green", (55, 217, 63, 222), 1.15),
            ("yellow", (76, 112, 78, 124), 1.0),
        ]:
            patch = canvas.crop(bounds)
            if patch.getchannel("A").getextrema()[0] < 240:
                raise ValueError("Searchlight paint crop crossed source alpha")
            patch = ImageEnhance.Brightness(patch).enhance(brightness)
            patch.putalpha(255)
            images[pre + key] = patch.resize((16, 32))
    for k, rgb in colors.items():
        if pre + k not in images:
            images[pre + k] = Image.new("RGBA", (8, 8), rgb + (255,))
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, k):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + k)
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
            span = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if span[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            m.faces[j] = (
                ps,
                ma,
                [
                    ((p[aa] - lo[aa]) / span[aa], 1 - (p[bb] - lo[bb]) / span[bb])
                    for p in ps
                ],
            )

    def seg(a, b, r, k, s=8):
        m.segment(a, b, r, pre + k, s)

    def taper(lo, hi, z0, z1, k):
        rows = []
        for z in (z0, z1 - 0.04, z1 - 0.015, z1):
            radius = lo + (hi - lo) * (z - z0) / (z1 - z0)
            rows.append(
                [
                    (-radius, -radius, z),
                    (radius, -radius, z),
                    (radius, radius, z),
                    (-radius, radius, z),
                ]
            )
        m.face(rows[0][::-1], pre + k, [(0, 0), (0, 1), (1, 1), (1, 0)])
        m.face(rows[-1], pre + "greenlight", [(0, 0), (1, 0), (1, 1), (0, 1)])
        for level, (a, b) in enumerate(zip(rows, rows[1:])):
            finish = "edge" if level == 1 else k
            for i in range(4):
                j = (i + 1) % 4
                m.face(
                    [a[i], a[j], b[j], b[i]],
                    pre + finish,
                    [(0, 1), (1, 1), (1, 0), (0, 0)],
                )

    box(-0.405, 0.405, -0.405, 0.405, 0, 0.055, "dark")
    taper(0.405, 0.335, 0.055, 0.205, "green")
    taper(0.30, 0.245, 0.205, 0.355, "green")
    for x in (-0.405, 0.405):
        for y in (-0.405, 0.405):
            seg((x, y, 0.065), (x * 1.13, y * 1.13, 0.012), 0.014, "yellow", 6)
    # A fixed lower housing surrounds the extended yellow square mast.
    box(-0.055, 0.055, -0.065, 0.065, 0.35, 1.12, "green")
    box(-0.043, 0.043, -0.045, 0.045, 1.10, 1.98, "yellow")
    box(-0.085, 0.085, -0.073, 0.073, 0.36, 0.67, "green")
    for z in (0.43, 0.74, 1.05):
        box(-0.061, 0.061, 0.066, 0.076, z, z + 0.018, "edge")
    for z in (1.20, 1.48, 1.77, 1.92):
        box(-0.047, 0.047, -0.05, 0.05, z, z + 0.018, "dark")
    for x in (-0.061, 0.061):
        seg((x, 0.071, 0.39), (x, 0.071, 1.10), 0.008, "silver", 6)
    box(-0.14, 0.14, -0.105, 0.105, 1.98, 2.075, "rust")
    m.frustum(0, 0, 2.075, 0.075, 0.075, 0.055, pre + "dark", 12)
    # Two finite brackets hold the lamp grid clear of the swivel assembly.
    for sign in (-1, 1):
        seg((sign * 0.10, -0.04, 2.04), (sign * 0.18, -0.12, 2.13), 0.024, "dark", 6)
        seg((sign * 0.18, -0.12, 2.13), (sign * 0.18, -0.12, 2.54), 0.018, "dark", 6)
    for z in (2.13, 2.54):
        seg((-0.47, -0.12, z), (0.47, -0.12, z), 0.014, "silver", 8)
        for x in (-0.34, 0.34):
            box(x - 0.025, x + 0.025, -0.15, -0.09, z - 0.035, z + 0.035, "dark")
            # Closed aluminum lamp box with an inset pale front and gray rear.
            box(x - 0.115, x + 0.115, -0.13, -0.072, z - 0.105, z + 0.105, "silver")
            box(x - 0.096, x + 0.096, -0.073, -0.066, z - 0.087, z + 0.087, "lens")
            box(x - 0.096, x + 0.096, -0.135, -0.129, z - 0.087, z + 0.087, "back")
            box(x - 0.017, x + 0.017, -0.155, -0.134, z - 0.027, z + 0.016, "dark")
            for xx in (x - 0.102, x + 0.102):
                for zz in (z - 0.091, z + 0.091):
                    box(
                        xx - 0.006,
                        xx + 0.006,
                        -0.071,
                        -0.062,
                        zz - 0.006,
                        zz + 0.006,
                        "edge",
                    )
    # One long power cord follows the mast, with short loops behind the lamps.
    points = [
        (0.12, -0.10, 2.05),
        (0.20, -0.11, 1.81),
        (0.23, -0.10, 1.53),
        (0.21, -0.09, 1.24),
        (0.14, -0.08, 1.04),
        (0.05, -0.06, 1.02),
    ]
    for a, b in zip(points, points[1:]):
        seg(a, b, 0.009, "wire", 6)
    for x in (-0.34, 0.34):
        points = [
            (x, -0.155, 2.54),
            (x + 0.025, -0.19, 2.34),
            (x + 0.018, -0.20, 2.20),
            (x - 0.025, -0.18, 2.10),
            (x, -0.155, 2.13),
        ]
        for a, b in zip(points, points[1:]):
            seg(a, b, 0.007, "green", 6)
    m = m.transformed(dz=-min(p[2] for ps, _, _ in m.faces for p in ps))
    m = m.transformed(
        {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]], dx=0.05, dy=-0.05
    )
    return (
        m,
        "Four-panel searchlight with stepped green base, yellow telescopic mast, swivel, braces and cables",
    )
