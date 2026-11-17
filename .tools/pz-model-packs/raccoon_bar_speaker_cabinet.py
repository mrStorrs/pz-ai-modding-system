"""Worn black dual-woofer PA cabinet paired with a separate compact woofer box."""

import math, random
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_bar_84", "shisan_bar_85"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Both original speaker facings required")
    pre = "bar_speaker_cabinet_"
    if pre + "cover" not in images:
        if source_art and "shisan_bar_84" in source_art:
            v, im = source_art["shisan_bar_84"]
        else:
            v, im = values, image
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        tex = c.crop((71, 144, 79, 164))
        assert tex.getchannel("A").getextrema()[0] >= 240
        tex.putalpha(255)
        images[pre + "cover"] = tex
        if source_art and "shisan_bar_85" in source_art:
            v, im = source_art["shisan_bar_85"]
            c = Image.new("RGBA", (128, 256))
            c.paste(im, (v[4], v[5]))
            tex = c.crop((29, 166, 39, 182))
            assert tex.getchannel("A").getextrema()[0] >= 240
            tex.putalpha(255)
            images[pre + "other"] = tex
        else:
            images[pre + "other"] = images[pre + "cover"].copy()
    if pre + "driver_upper" not in images:
        if source_art and "shisan_bar_84" in source_art:
            v, im = source_art["shisan_bar_84"]
        else:
            v, im = values, image
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        f = c.transform(
            (128, 320),
            Image.Transform.QUAD,
            (29, 128, 29, 219, 65, 235, 65, 141),
            Image.Resampling.BICUBIC,
        )
        for key, rect in (
            ("driver_upper", (5, 42, 123, 162)),
            ("driver_lower", (5, 166, 123, 291)),
        ):
            tex = f.crop(rect).resize((32, 32), Image.Resampling.BICUBIC)
            tex.putalpha(255)
            images[pre + key] = tex
    if pre + "side_observed_S" not in images:
        for side, num, quad, mask in [
            ("S", 84, (65, 134, 65, 216, 81, 205, 81, 122), (69, 165, 81, 183)),
            ("E", 85, (22, 145, 22, 229, 47, 238, 47, 154), (28, 188, 44, 205)),
        ]:
            v, im = source_art[f"shisan_bar_{num}"]
            c = Image.new("RGBA", (128, 256))
            c.paste(im, (v[4], v[5]))
            # Remove observed carry-handle ink: the actual recessed pocket supplies it.
            for yy in range(mask[1], mask[3]):
                for xx in range(mask[0], mask[2]):
                    c.putpixel((xx, yy), c.getpixel((xx, mask[1] - 3)))
            if side == "S":
                for yy in range(180, 217):
                    for xx in range(71, 83):
                        c.putpixel((xx, yy), c.getpixel((xx, 160)))
            tex = c.transform(
                (24, 80), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
            )
            assert tex.getchannel("A").getextrema()[0] >= 240, (
                side,
                tex.getchannel("A").getextrema(),
            )
            tex.putalpha(255)
            images[pre + "side_observed_" + side] = tex
    if pre + "top" not in images:
        v, im = source_art["shisan_bar_84"]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        # Inset original top avoids detached corner fittings and transparent margins.
        top = c.transform(
            (36, 20),
            Image.Transform.QUAD,
            (46, 111, 31, 122, 64, 130, 79, 120),
            Image.Resampling.BICUBIC,
        )
        assert top.getchannel("A").getextrema()[0] >= 240
        top.putalpha(255)
        images[pre + "top"] = top
    colors = {
        "baffle": (19, 22, 20),
        "rim": (50, 55, 51),
        "cone": (36, 40, 35),
        "dust": (23, 27, 23),
        "horn": (44, 49, 48),
        "deep": (10, 14, 13),
        "silver": (111, 117, 107),
        "wear": (113, 96, 56),
        "rubber": (22, 26, 24),
    }
    for k, col in colors.items():
        images.setdefault(pre + k, Image.new("RGBA", (8, 8), col + (255,)))
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, k="cover"):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + k)
        if z1 in (1.29, 0.50) and k == "cover":
            ps, _, _ = m.faces[start + 1]
            m.faces[start + 1] = (
                ps,
                pre + "top",
                [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y, z in ps],
            )
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
            if ma == pre + "top":
                continue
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

    def seg(a, b, r, k, s=8):
        m.segment(a, b, r, pre + k, s)

    def ball(x, y, z, rx, ry, rz, k):
        m.ellipsoid(x, y, z, rx, ry, rz, pre + k, 8, 4)

    def annulus(cx, cz, w, h, r, y0=0.180, y1=0.205):
        angles = sorted(
            set(
                [math.tau * i / 24 for i in range(24)]
                + [
                    math.atan2(z, x) % math.tau
                    for x, z in (
                        (-w / 2, -h / 2),
                        (-w / 2, h / 2),
                        (w / 2, -h / 2),
                        (w / 2, h / 2),
                    )
                ]
            )
        )
        for i, a in enumerate(angles):
            b = angles[(i + 1) % len(angles)]
            rings = []
            for t in (a, b):
                dx, dz = math.cos(t), math.sin(t)
                q = min(w / 2 / max(abs(dx), 1e-12), h / 2 / max(abs(dz), 1e-12))
                rings.append(((cx + r * dx, cz + r * dz), (cx + q * dx, cz + q * dz)))
            (ia, oa), (ib, ob) = rings
            # Front/back annular baffle and finite inner/outer edge walls.
            front = [
                (ia[0], y1, ia[1]),
                (ib[0], y1, ib[1]),
                (ob[0], y1, ob[1]),
                (oa[0], y1, oa[1]),
            ]
            m.face(front, pre + "baffle")
            m.face([(x, y0, z) for x, y, z in front[::-1]], pre + "baffle")
            m.face(
                [
                    (ia[0], y0, ia[1]),
                    (ib[0], y0, ib[1]),
                    (ib[0], y1, ib[1]),
                    (ia[0], y1, ia[1]),
                ],
                pre + "baffle",
            )
            m.face(
                [
                    (oa[0], y1, oa[1]),
                    (ob[0], y1, ob[1]),
                    (ob[0], y0, ob[1]),
                    (oa[0], y0, oa[1]),
                ],
                pre + "baffle",
            )

    def driver(cx, cz, r, key):
        profile = [
            (r, 0.214),
            (r * 0.93, 0.216),
            (r * 0.84, 0.204),
            (r * 0.27, 0.144),
            (r * 0.055, 0.163),
            (r * 0.055, 0.133),
            (r, 0.133),
        ]
        for j, (ra, ya) in enumerate(profile):
            rb, yb = profile[(j + 1) % len(profile)]
            for i in range(24):
                a = math.tau * i / 24
                b = math.tau * (i + 1) / 24
                ps = [
                    (cx + rr * math.cos(t), yy, cz + rr * math.sin(t))
                    for rr, yy, t in (
                        (ra, ya, a),
                        (rb, yb, a),
                        (rb, yb, b),
                        (ra, ya, b),
                    )
                ]
                m.face(
                    ps,
                    pre + key if j < 4 else pre + "cone",
                    (
                        [
                            ((x - cx) / (2 * r) + 0.5, 0.5 - (z - cz) / (2 * r))
                            for x, y, z in ps
                        ]
                        if j < 4
                        else None
                    ),
                )
        start = len(m.faces)
        ball(cx, 0.168, cz, r * 0.27, 0.038, r * 0.27, "dust")
        for i in range(start, len(m.faces)):
            ps, ma, uv = m.faces[i]
            m.faces[i] = (
                ps,
                pre + key,
                [
                    ((x - cx) / (2 * r) + 0.5, 0.5 - (z - cz) / (2 * r))
                    for x, y, z in ps
                ],
            )

    def sidewall(x0, x1, y0, y1, height, hz, k, sign):
        # Recessed carry-handle pocket is cut through the structural side wall.
        box(x0, x1, y0, y1, 0.025, hz - 0.085, k)
        box(x0, x1, y0, y1, hz + 0.085, height - 0.025, k)
        box(x0, x1, y0, -0.075, hz - 0.085, hz + 0.085, k)
        box(x0, x1, 0.075, y1, hz - 0.085, hz + 0.085, k)
        outer = x1 if sign > 0 else x0
        back = outer - sign * 0.027
        box(
            min(back, back - sign * 0.006),
            max(back, back - sign * 0.006),
            -0.075,
            0.075,
            hz - 0.085,
            hz + 0.085,
            "deep",
        )
        for y in (-0.063, 0.063):
            seg(
                (outer - sign * 0.008, y, hz - 0.015),
                (back, y, hz - 0.015),
                0.008,
                "silver",
                6,
            )
        seg(
            (outer - sign * 0.015, -0.063, hz - 0.015),
            (outer - sign * 0.015, 0.063, hz - 0.015),
            0.009,
            "silver",
            8,
        )

    def shell(x0, x1, height, hz):
        sidewall(x0, x0 + 0.030, -0.18, 0.19, height, hz, "other", -1)
        sidewall(x1 - 0.030, x1, -0.18, 0.19, height, hz, "cover", 1)
        box(x0 + 0.030, x1 - 0.030, -0.18, -0.15, 0.025, height - 0.025, "cover")
        box(x0, x1, -0.18, 0.19, 0, 0.025, "cover")
        box(x0, x1, -0.18, 0.19, height - 0.025, height, "cover")
        for x in (x0 + 0.020, x1 - 0.020):
            for y in (-0.16, 0.17):
                ball(x, y, 0.012, 0.018, 0.018, 0.012, "rubber")
                ball(x, y, height - 0.008, 0.011, 0.011, 0.008, "silver")
        # Small original wear patches hug the corner surfaces rather than floating decals.
        rng = random.Random(str(x0))
        for side, x in ((-1, x0), (1, x1)):
            for z in (0.06, height * 0.48, height - 0.045):
                y = 0.165
                h = 0.025 + rng.random() * 0.025
                m.face(
                    [
                        (x + side * 0.0005, y - 0.018, z - h),
                        (x + side * 0.0005, y + 0.012, z - h * 0.4),
                        (x + side * 0.0005, y + 0.009, z + h),
                        (x + side * 0.0005, y - 0.020, z + h * 0.35),
                    ][::side],
                    pre + "wear",
                )

    shell(-0.35, 0.24, 1.29, 0.61)
    annulus(-0.055, 0.355, 0.530, 0.480, 0.227)
    driver(-0.055, 0.355, 0.225, "driver_lower")
    annulus(-0.055, 0.85, 0.530, 0.480, 0.227)
    driver(-0.055, 0.85, 0.225, "driver_upper")
    box(-0.320, 0.210, 0.18, 0.205, 0.595, 0.610, "baffle")
    box(-0.320, 0.210, 0.18, 0.205, 0.025, 0.115, "baffle")
    # A real recessed rectangular horn with four sloping throat walls.
    for x0, x1 in ((-0.320, -0.285), (0.175, 0.210)):
        box(x0, x1, 0.12, 0.205, 1.090, 1.265, "baffle")
    for z0, z1 in ((1.090, 1.110), (1.235, 1.265)):
        box(-0.285, 0.175, 0.12, 0.205, z0, z1, "baffle")
    outer = [
        (-0.285, 0.207, 1.110),
        (0.175, 0.207, 1.110),
        (0.175, 0.207, 1.235),
        (-0.285, 0.207, 1.235),
    ]
    inner = [
        (-0.145, 0.125, 1.155),
        (0.035, 0.125, 1.155),
        (0.035, 0.125, 1.205),
        (-0.145, 0.125, 1.205),
    ]
    for i in range(4):
        j = (i + 1) % 4
        ps = [outer[i], inner[i], inner[j], outer[j]]
        a = [ps[1][k] - ps[0][k] for k in range(3)]
        b = [ps[2][k] - ps[0][k] for k in range(3)]
        n = [
            a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
            for k in range(3)
        ]
        ln = math.sqrt(sum(t * t for t in n))
        n = [t / ln * 0.004 for t in n]
        back = [tuple(p[k] - n[k] for k in range(3)) for p in ps]
        m.face(ps, pre + "horn")
        m.face(back[::-1], pre + "horn")
        for k in range(4):
            l = (k + 1) % 4
            m.face([ps[k], back[k], back[l], ps[l]], pre + "horn")
    box(-0.145, 0.035, 0.110, 0.124, 1.155, 1.205, "deep")
    # The neighboring compact single-woofer box has its own complete shell and handles.
    shell(0.30, 0.83, 0.50, 0.25)
    annulus(0.565, 0.255, 0.470, 0.450, 0.205)
    driver(0.565, 0.255, 0.203, "driver_upper")
    for cx, cz, r in (
        (-0.055, 0.355, 0.225),
        (-0.055, 0.85, 0.225),
        (0.565, 0.255, 0.203),
    ):
        for a in (0.785, 2.356, 3.927, 5.498):
            ball(
                cx + (r + 0.007) * math.cos(a),
                0.217,
                cz + (r + 0.007) * math.sin(a),
                0.005,
                0.003,
                0.005,
                "silver",
            )
    for i, (ps, key, uv) in enumerate(m.faces):
        if key not in (pre + "cover", pre + "other"):
            continue
        if max(p[0] for p in ps) - min(p[0] for p in ps) > 1e-8:
            continue
        x = ps[0][0]
        if abs(x - 0.24) < 1e-8 or abs(x + 0.35) < 1e-8:
            positive = x > 0
            side = "S" if positive else "E"
            m.faces[i] = (
                ps,
                pre + "side_observed_" + side,
                [
                    ((0.19 - y) / 0.37 if positive else (y + 0.18) / 0.37, 1 - z / 1.29)
                    for x, y, z in ps
                ],
            )
    if props["Facing"] == "E":
        m.faces = [
            (
                [
                    (x, y - 0.22 if min(p[0] for p in ps) > 0.28 else y, z)
                    for x, y, z in ps
                ],
                key,
                uv,
            )
            for ps, key, uv in m.faces
        ]
        m = m.transformed(270)
    m.smooth(
        {
            pre + "cone",
            pre + "dust",
            pre + "rim",
            pre + "driver_upper",
            pre + "driver_lower",
        }
    )
    return (
        m,
        "Worn black dual-woofer PA cabinet with recessed horn, side handles and separate single-woofer box",
    )
