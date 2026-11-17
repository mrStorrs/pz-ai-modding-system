"""Source-fitted marked cylinder and circular-section grounded hand trolley."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_30", "shisan_otherfurniture_31"}


def materials(images, art):
    p = "oxygen_tube_"
    colors = {
        "green": (76, 246, 146),
        "black": (9, 13, 10),
        "cart": (12, 18, 14),
        "handle": (12, 18, 14),
        "guard": (220, 227, 214),
        "wheel": (74, 82, 76),
        "disc": (80, 87, 82),
        "hub": (190, 198, 186),
        "knob": (13, 20, 16),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))
    for k, idx, q in [
        ("marking", 30, (18, 91, 27, 147)),
        ("marking_E", 31, (35, 91, 44, 151)),
    ]:
        if p + k not in images:
            im = art[f"shisan_otherfurniture_{idx}"][1].crop(q)
            assert im.getchannel("A").getextrema()[0] > 200
            im = im.point(lambda v: min(255, round(v / 0.82)))
            im.putalpha(255)
            images[p + k] = im
    for key, idx, rect in [
        ("green_skin", 30, (64, 100, 96, 148)),
        ("green_skin_E", 31, (32, 100, 64, 148)),
    ]:
        if p + key in images:
            continue
        values, source = art[f"shisan_otherfurniture_{idx}"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(source, (values[4], values[5]))
        im = canvas.crop(rect)
        pix = im.load()
        seen = set()
        queue = deque()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = pix[x, y]
                if a > 220 and g > 90 and g > r * 1.2 and g > b * 1.12 and y >= 4:
                    pix[x, y] = tuple(min(255, round(v / 0.84)) for v in (r, g, b)) + (
                        255,
                    )
                    seen.add((x, y))
                    queue.append((x, y))
        if not queue:
            raise ValueError("No clean original green finish pixels")
        while queue:
            x, y = queue.popleft()
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= xx < im.width and 0 <= yy < im.height and (xx, yy) not in seen:
                    seen.add((xx, yy))
                    pix[xx, yy] = pix[x, y]
                    queue.append((xx, yy))
        # Unwrap the observed front paint onto circular rings, fading to the same known
        # clean paint at the unobserved rear rather than projecting front shadows there.
        field = im
        unwrap = Image.new("RGBA", (128, 96))
        east = idx == 31
        profile = [
            (1.09, 0.145),
            (1.34, 0.145),
            (1.40, 0.135),
            (1.45, 0.11),
            (1.49, 0.07),
            (1.515, 0.035),
        ]
        for py in range(96):
            z = 1.09 + 0.425 * (1 - py / 95)
            for j in range(len(profile) - 1):
                za, ra = profile[j]
                zb, rb = profile[j + 1]
                if za - 1e-8 <= z <= zb + 1e-8:
                    r = ra + (rb - ra) * (z - za) / (zb - za)
                    break
            for px in range(128):
                a = px / 127 * math.tau
                theta = math.pi / 2 - a if east else a
                cx, cy = (-0.145, 0.115) if east else (0.1, -0.16)
                x = cx + r * math.cos(theta)
                y = cy + r * math.sin(theta)
                sx = 64 * (x - y) + 64
                sy = 224 + 32 * (x + y) - 78.383666 * z
                u = max(0, min(field.width - 1, round(sx - rect[0])))
                v = max(0, min(field.height - 1, round(sy - rect[1])))
                sample = field.getpixel((u, v))
                weight = max(
                    0, min(1, (math.cos(theta) + math.sin(theta) + 0.25) / 0.75)
                )
                base = colors["green"]
                unwrap.putpixel(
                    (px, py),
                    tuple(
                        round(sample[k] * weight + base[k] * (1 - weight))
                        for k in range(3)
                    )
                    + (255,),
                )
        images[p + key] = unwrap
    return {
        k: p + k
        for k in [*colors, "marking", "marking_E", "green_skin", "green_skin_E"]
    }


def cylinder(m, t):
    n = 24
    cx, cy = 0.10, -0.16
    profile = [
        (0.13, 0.11),
        (0.16, 0.14),
        (0.20, 0.145),
        (0.29, 0.145),
        (1.00, 0.145),
        (1.09, 0.145),
        (1.34, 0.145),
        (1.40, 0.135),
        (1.45, 0.11),
        (1.49, 0.07),
        (1.515, 0.035),
        (1.57, 0.035),
    ]
    rows = [
        [
            (
                cx + r * math.cos(i * math.tau / n),
                cy + r * math.sin(i * math.tau / n),
                z,
            )
            for i in range(n)
        ]
        for z, r in profile
    ]
    m.face(rows[0][::-1], t["black"])
    m.face(rows[-1], t["green"])
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            key = t["green" if j >= 5 else "black"]
            uv = [(i / n, 1), (q / n, 1), (q / n, 0), (i / n, 0)]
            if 5 <= j <= 9:
                key = t["green_skin"]
                uv = [
                    (i / n, 1 - (a[i][2] - 1.09) / 0.425),
                    ((i + 1) / n, 1 - (a[q][2] - 1.09) / 0.425),
                    ((i + 1) / n, 1 - (b[q][2] - 1.09) / 0.425),
                    (i / n, 1 - (b[i][2] - 1.09) / 0.425),
                ]
            if j == 3 and i in (5, 6):
                key = t["marking"]
                u0 = 1 - (i - 5) / 2
                u1 = 1 - (i + 1 - 5) / 2
                uv = [(u0, 1), (u1, 1), (u1, 0), (u0, 0)]
            m.face([a[i], a[q], b[q], b[i]], key, uv)


def cart(m, t):
    cx, cy = 0.10, -0.16
    for z in (0.22, 0.52):
        m.torus(cx, cy, z, 0.155, 0.010, t["guard"], 24, 6)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        x = cx + 0.155 * math.cos(a)
        y = cy + 0.155 * math.sin(a)
        m.segment((x, y, 0.22), (x, y, 0.52), 0.010, t["guard"], 6)

    def yy(z):
        return -0.203 - 0.08 * min(z / 1.813, 1)

    # Rounded toe loop has true floor contact and is joined to the axle at its rear.
    foot = [(-0.22, -0.42, 0.014), (-0.22, -0.065, 0.014)]
    for j in range(1, 7):
        a = math.pi - j * math.pi / 12
        foot.append((-0.155 + 0.065 * math.cos(a), -0.065 + 0.065 * math.sin(a), 0.014))
    foot.append((0.155, 0, 0.014))
    for j in range(1, 7):
        a = math.pi / 2 - j * math.pi / 12
        foot.append((0.155 + 0.065 * math.cos(a), -0.065 + 0.065 * math.sin(a), 0.014))
    foot.append((0.22, -0.42, 0.014))
    for a, b in zip(foot, foot[1:]):
        m.segment(a, b, 0.014, t["cart"], 6)
    m.segment((-0.19, -0.315, 0.13), (0.31, -0.315, 0.13), 0.015, t["cart"], 8)
    for a, b in [
        ((-0.22, -0.42, 0.014), (-0.16, -0.315, 0.13)),
        ((0.22, -0.42, 0.014), (0.28, -0.315, 0.13)),
    ]:
        m.segment(a, b, 0.014, t["cart"], 6)
    for x in (-0.16, 0.28):
        wheel(m, x, -0.315, t)
    for x in (-0.06, 0.25):
        m.segment((x, -0.315, 0.13), (x, 0, 0.13), 0.012, t["cart"], 6)


def wheel(m, x, y, t):
    n = 24
    profile = [
        (-0.035, 0.015),
        (-0.035, 0.055),
        (-0.025, 0.102),
        (-0.027, 0.115),
        (-0.018, 0.130),
        (0.018, 0.130),
        (0.027, 0.115),
        (0.025, 0.102),
        (0.035, 0.055),
        (0.035, 0.015),
    ]
    rows = [
        [
            (
                x + a,
                y + r * math.cos(i * math.tau / n),
                0.13 + r * math.sin(i * math.tau / n),
            )
            for i in range(n)
        ]
        for a, r in profile
    ]
    m.face(rows[0][::-1], t["disc"])
    m.face(rows[-1], t["disc"])
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            m.face(
                [a[i], a[q], b[q], b[i]],
                t["wheel"] if 2 <= j <= 6 else t["disc"],
                [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)],
            )
    for sign in (-1, 1):
        m.segment(
            (x + sign * 0.035, y, 0.13),
            (x + sign * 0.040, y, 0.13),
            0.012,
            t["hub"],
            10,
        )


def pipe_path(m, pts, r, key, n=8):
    rows = []
    previous = None
    for i, c in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        w = [b[j] - a[j] for j in range(3)]
        l = math.sqrt(sum(q * q for q in w))
        w = [q / l for q in w]
        ref = previous if previous is not None else (1, 0, 0)
        dot = sum(ref[j] * w[j] for j in range(3))
        u = [ref[j] - dot * w[j] for j in range(3)]
        l = math.sqrt(sum(q * q for q in u))
        if l < 1e-8:
            ref = (0, 1, 0)
            dot = sum(ref[j] * w[j] for j in range(3))
            u = [ref[j] - dot * w[j] for j in range(3)]
            l = math.sqrt(sum(q * q for q in u))
        u = [q / l for q in u]
        previous = u
        v = [
            w[1] * u[2] - w[2] * u[1],
            w[2] * u[0] - w[0] * u[2],
            w[0] * u[1] - w[1] * u[0],
        ]
        rows.append(
            [
                tuple(
                    c[j]
                    + r
                    * (
                        u[j] * math.cos(k * math.tau / n)
                        + v[j] * math.sin(k * math.tau / n)
                    )
                    for j in range(3)
                )
                for k in range(n)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            q = (i + 1) % n
            m.face([a[i], a[q], b[q], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def handle(m, t, east):
    if not east:
        nodes = [
            (74.5, 206, -0.1),
            (74.5, 110, -0.1),
            (74.5, 94, -0.1),
            (75, 90, -0.1),
            (76, 80, -0.1),
            (77.5, 75, -0.1),
            (79.5, 70, -0.1),
            (81, 65, -0.1),
            (83.5, 61, -0.07),
            (88.5, 59, 0),
            (94.5, 60, 0.10),
            (99.5, 64, 0.23),
            (101.5, 69, 0.29),
            (101.5, 75, 0.3),
            (100.5, 80, 0.3),
            (99.5, 85, 0.3),
            (98.5, 90, 0.3),
            (96.5, 100, 0.3),
            (96.5, 110, 0.3),
            (96.5, 212, 0.3),
        ]

        def point(q):
            u, v, x = q
            y = x - (u - 64) / 64
            return (x, y, (224 + 32 * (x + y) - v) / 78.383666)

    else:
        nodes = [
            (33, 212, 0.3),
            (33, 110, 0.3),
            (33, 100, 0.3),
            (30.5, 90, 0.3),
            (29, 85, 0.3),
            (27.5, 80, 0.3),
            (26.5, 75, 0.3),
            (27, 70, 0.3),
            (29.5, 65, 0.29),
            (31.5, 63, 0.24),
            (37.5, 61, 0.12),
            (43, 63, 0),
            (44, 65, -0.07),
            (45.5, 70, -0.1),
            (47, 75, -0.1),
            (48.5, 80, -0.1),
            (50, 85, -0.1),
            (51, 90, -0.1),
            (51.5, 100, -0.1),
            (51.5, 206, -0.1),
        ]

        def point(q):
            u, v, y = q
            x = y + (u - 64) / 64
            return (x, y, (224 + 32 * (x + y) - v) / 78.383666)

    pts = [point(q) for q in nodes]
    pipe_path(m, pts, 0.013, t["handle"])
    for p in (pts[0], pts[-1]):
        q = (
            (-0.30, max(-0.175, min(0.325, p[1])), 0.13)
            if east
            else (max(-0.19, min(0.31, p[0])), -0.315, 0.13)
        )
        m.segment(p, q, 0.012, t["cart"], 6)
    cx, cy = (-0.145, 0.115) if east else (0.1, -0.16)
    posts = (
        [(-0.184375, 0.3), (-0.2953125, -0.1)]
        if east
        else [(-0.1, -0.2640625), (0.3, -0.2078125)]
    )
    for x, y in posts:
        l = math.hypot(x - cx, y - cy)
        q = (cx + 0.155 * (x - cx) / l, cy + 0.155 * (y - cy) / l, 0.52)
        m.segment(q, (x, y, 0.52), 0.008, t["guard"], 6)


def regulator(m, t, east=False):
    if not east:
        cx, cy = 0.10, -0.16
        m.segment((cx - 0.045, cy, 1.59), (cx + 0.13, cy, 1.59), 0.036, t["green"], 10)
        m.segment((cx + 0.13, cy, 1.59), (cx + 0.148, cy, 1.59), 0.029, t["hub"], 10)
        m.segment((cx, cy, 1.545), (cx, cy, 1.625), 0.023, t["green"], 10)
        m.segment((cx, cy, 1.59), (cx + 0.09, cy, 1.627), 0.023, t["green"], 8)
        m.segment(
            (cx + 0.09, cy, 1.627), (cx + 0.09, cy + 0.055, 1.627), 0.043, t["knob"], 12
        )
        m.segment(
            (cx - 0.04, cy - 0.012, 1.60),
            (cx - 0.04, cy - 0.012, 1.65),
            0.016,
            t["knob"],
            8,
        )
    else:
        # Original E has an independently turned regulator, not a mirrored printed dial.
        cx, cy = -0.145, 0.115
        m.segment((cx, cy, 1.545), (cx, cy, 1.61), 0.023, t["green"], 10)
        m.segment((cx - 0.025, cy, 1.60), (cx + 0.11, cy, 1.70), 0.034, t["green"], 10)
        m.segment((cx + 0.09, cy, 1.70), (cx + 0.135, cy, 1.70), 0.043, t["knob"], 12)
        m.segment(
            (cx - 0.025, cy - 0.02, 1.60),
            (cx - 0.025, cy - 0.02, 1.635),
            0.014,
            t["knob"],
            8,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Cylinder/cart requires both original source facings")
    t = materials(images, source_art)
    m = Mesh()
    cylinder(m, t)
    cart(m, t)
    if props["Facing"] == "E":
        reflected = Mesh()
        for ps, key, uv in m.faces:
            if key == t["marking"]:
                key = t["marking_E"]
                uv = [(1 - u, v) for u, v in uv]
            shift = (
                (0.015625, -0.015625)
                if key in (t["wheel"], t["disc"], t["hub"])
                else (0, 0)
            )
            points = [
                (y + 0.015 + shift[0], x + 0.015 + shift[1], z) for x, y, z in ps[::-1]
            ]
            if key == t["green_skin"]:
                key = t["green_skin_E"]
            uv = uv[::-1]
            reflected.face(points, key, uv)
        m = reflected
    handle(m, t, props["Facing"] == "E")
    regulator(m, t, props["Facing"] == "E")
    m.smooth(
        {
            t["green"],
            t["green_skin"],
            t["green_skin_E"],
            t["black"],
            t["marking"],
            t["marking_E"],
            t["wheel"],
            t["disc"],
            t["handle"],
        }
    )
    return (
        m,
        "Source-fitted green/black marked cylinder and pale cradle on rounded two-wheel trolley, with observed regulator facing variant",
    )
