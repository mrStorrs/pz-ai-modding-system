"""Bronze headless classical male fragment in its original stance on a round plinth."""

import math
from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh

P = "directors_sculpture_"
NAMES = {"shisan_rpd4_6"}
K = 78.383666
ROOT = (0.0234375, -0.0234375)
Q = math.sqrt(0.5)


def world(p):
    l, d, z = p
    return ROOT[0] + Q * (l + d), ROOT[1] + Q * (d - l), z


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def loft(profiles, key, sides=24, torso=False):
    rows = []
    for l, d, z, rl, rd in profiles:
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            x = l + rl * math.cos(a)
            y = d + rd * math.sin(a)
            if torso:
                x += (
                    0.026
                    * max(0, math.cos(a)) ** 3
                    * math.exp(-(((z - 0.79) / 0.10) ** 2))
                )
            if torso and math.sin(a) > 0:
                y -= (
                    0.011
                    * math.exp(-((x / 0.025) ** 2))
                    * math.exp(-(((z - 1.10) / 0.22) ** 4))
                )
                y += (
                    0.013
                    * math.exp(-(((abs(x) - 0.065) / 0.035) ** 2))
                    * math.exp(-(((z - 1.16) / 0.10) ** 2))
                )
                y += (
                    0.014
                    * math.exp(-(((abs(x) - 0.06) / 0.035) ** 2))
                    * math.exp(-(((z - 0.80) / 0.07) ** 2))
                )
            if torso and math.sin(a) < 0:
                front = (-math.sin(a)) ** 2
                y -= (
                    front
                    * 0.022
                    * math.exp(-(((abs(x) - 0.067) / 0.055) ** 2))
                    * math.exp(-(((z - 1.16) / 0.065) ** 2))
                )
                y -= (
                    front
                    * 0.010
                    * math.exp(-(((abs(x) - 0.037) / 0.030) ** 2))
                    * math.exp(-(((z - 1.015) / 0.10) ** 2))
                )
                y += (
                    front
                    * 0.005
                    * math.exp(-((x / 0.018) ** 2))
                    * math.exp(-(((z - 1.14) / 0.16) ** 2))
                )
            row.append(world((x, y, z)))
        rows.append(row)
    m = Mesh()
    m.face(rows[0][::-1], key + "_cut")
    m.face(rows[-1], key + "_cut")
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)
    m.smooth({key})
    return m


def stump(a, b, radii, key):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(c * c for c in axis))
    axis = [c / length for c in axis]
    u = (axis[2], 0, -axis[0])
    length = math.sqrt(sum(c * c for c in u))
    u = [c / length for c in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rows = []
    for t, r in radii:
        c = [a[j] + (b[j] - a[j]) * t for j in range(3)]
        rows.append(
            [
                world(
                    tuple(
                        c[j]
                        + r
                        * (
                            u[j] * math.cos(i * math.tau / 20)
                            + v[j] * math.sin(i * math.tau / 20)
                        )
                        for j in range(3)
                    )
                )
                for i in range(20)
            ]
        )
    m = Mesh()
    m.face(rows[0][::-1], key + "_cut")
    m.face(rows[-1], key + "_cut")
    for a, b in zip(rows, rows[1:]):
        for i in range(20):
            j = (i + 1) % 20
            m.face([a[i], a[j], b[j], b[i]], key)
    m.smooth({key})
    return m


def parts():
    torso = loft(
        [
            (0.025, 0.005, 0.69, 0.075, 0.05),
            (0.040, 0.012, 0.75, 0.135, 0.067),
            (0.035, 0.020, 0.80, 0.145, 0.08),
            (0.035, 0.01, 0.855, 0.125, 0.075),
            (0.025, -0.008, 0.93, 0.103, 0.062),
            (0.020, -0.012, 1.00, 0.112, 0.068),
            (0.010, -0.008, 1.10, 0.139, 0.078),
            (0.003, -0.002, 1.17, 0.170, 0.076),
            (0, 0.002, 1.205, 0.171, 0.064),
            (-0.015, -0.003, 1.25, 0.115, 0.057),
            (0.010, -0.005, 1.275, 0.075, 0.047),
            (0.014, -0.006, 1.30, 0.04, 0.033),
            (0.015, -0.007, 1.315, 0.026, 0.027),
        ],
        "bronze",
        28,
        True,
    )
    left = loft(
        [
            (-0.16, 0.07, 0.10, 0.023, 0.027),
            (-0.157, 0.065, 0.17, 0.024, 0.027),
            (-0.14, 0.045, 0.27, 0.033, 0.04),
            (-0.12, 0.025, 0.365, 0.043, 0.047),
            (-0.105, 0.013, 0.43, 0.048, 0.042),
            (-0.095, 0.005, 0.48, 0.040, 0.038),
            (-0.08, -0.002, 0.55, 0.048, 0.045),
            (-0.065, -0.008, 0.64, 0.066, 0.053),
            (-0.06, -0.003, 0.72, 0.055, 0.060),
            (-0.06, 0, 0.80, 0.048, 0.062),
        ],
        "bronze",
        20,
    )
    right = loft(
        [
            (0.088, 0.13, 0.10, 0.025, 0.028),
            (0.088, 0.122, 0.18, 0.030, 0.029),
            (0.087, 0.098, 0.28, 0.040, 0.042),
            (0.087, 0.071, 0.37, 0.050, 0.049),
            (0.102, 0.044, 0.44, 0.042, 0.042),
            (0.098, 0.028, 0.49, 0.040, 0.037),
            (0.108, 0.015, 0.55, 0.052, 0.046),
            (0.12, 0.002, 0.65, 0.075, 0.058),
            (0.12, 0, 0.73, 0.070, 0.063),
            (0.125, 0.002, 0.80, 0.062, 0.062),
        ],
        "bronze",
        20,
    )
    result = [
        ("torso_pelvis", torso),
        ("left_leg", left),
        ("right_leg", right),
        (
            "left_arm_fragment",
            stump(
                (-0.13, 0.002, 1.205),
                (-0.175, 0.022, 1.08),
                [(0, 0.041), (0.35, 0.055), (0.72, 0.052), (1, 0.041)],
                "bronze",
            ),
        ),
        (
            "right_arm_fragment",
            stump(
                (0.132, 0.002, 1.205),
                (0.185, 0.018, 1.09),
                [(0, 0.042), (0.35, 0.055), (0.72, 0.052), (1, 0.044)],
                "bronze",
            ),
        ),
    ]
    for tag, l, d, rl, rd in [
        ("left_foot", -0.177, 0.027, 0.039, 0.078),
        ("right_foot", 0.096, 0.074, 0.035, 0.080),
    ]:
        m = Mesh()
        m.ellipsoid(l, d, 0.096, rl, rd, 0.026, "bronze", 20, 6)
        out = Mesh()
        for i, (ps, k, u) in enumerate(m.faces):
            out.face([world(p) for p in ps], k, u)
        out.smooth({"bronze"})
        result.append((tag, out))
    base = Mesh()
    rings = [
        [
            (
                ROOT[0] + r * math.cos(i * math.tau / 48),
                ROOT[1] + r * math.sin(i * math.tau / 48),
                z,
            )
            for i in range(48)
        ]
        for r, z in [
            (0.254, 0),
            (0.263, 0.010),
            (0.263, 0.029),
            (0.251, 0.042),
            (0.251, 0.052),
            (0.244, 0.064),
            (0.244, 0.075),
        ]
    ]
    base.face(rings[0][::-1], "base")
    base.face(rings[-1], "base")
    for a, b in zip(rings, rings[1:]):
        for i in range(48):
            j = (i + 1) % 48
            base.face([a[i], a[j], b[j], b[i]], "base")
    result.append(("plinth", base))
    return result


def mask_for(part):
    m = Image.new("L", (128, 256))
    d = ImageDraw.Draw(m)
    for ps, k, uv in part.faces:
        d.polygon([project(p) for p in ps], fill=255)
    return m


def texture(images, key, part, art, base=False, exclude=None):
    points = [project(p) for ps, k, uv in part.faces for p in ps]
    x0 = math.floor(min(x for x, y in points)) - 1
    y0 = math.floor(min(y for x, y in points)) - 1
    x1 = math.ceil(max(x for x, y in points)) + 1
    y1 = math.ceil(max(y for x, y in points)) + 1
    bounds = x0, y0, x1, y1
    if key in images:
        return bounds
    v, im = art["shisan_rpd4_6"]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    mask = mask_for(part)
    tex = can.crop(bounds)
    q = deque()
    seen = set()
    for y in range(tex.height):
        for x in range(tex.width):
            r, g, b, a = tex.getpixel((x, y))
            sx, sy = x + x0, y + y0
            valid = (
                0 <= sx < 128
                and 0 <= sy < 256
                and mask.getpixel((sx, sy))
                and a > 210
                and (exclude is None or not exclude.getpixel((sx, sy)))
            )
            valid = valid and (
                (max(r, g, b) > 7)
                if base
                else (r >= g * 0.98 and b <= g * 1.02 and max(r, g, b) > 7)
            )
            if valid:
                seen.add((x, y))
                q.append((x, y))
                tex.putpixel((x, y), (r, g, b, 255))
    if not q:
        raise ValueError("No own surface finish pixels " + key)
    while q:
        x, y = q.popleft()
        c = tex.getpixel((x, y))
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < tex.width and 0 <= ny < tex.height and (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append((nx, ny))
                tex.putpixel((nx, ny), c)
    images[key] = tex
    return bounds


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    art = source_art or {name: (values, image)}
    items = parts()
    figure = Mesh()
    for tag, m in items:
        if tag != "plinth":
            figure.add(m)
    footmask = mask_for(figure)
    result = Mesh()
    hidden = P + "hidden_bronze"
    if hidden not in images:
        v, im = art[name]
        tex = im.crop((60 - v[4], 128 - v[5], 64 - v[4], 139 - v[5]))
        if tex.getchannel("A").getextrema() != (255, 255):
            raise ValueError("Clean own bronze patch contains transparency")
        images[hidden] = tex
    for tag, m in items:
        key = P + tag
        bounds = texture(
            images, key, m, art, tag == "plinth", footmask if tag == "plinth" else None
        )
        x0, y0, x1, y1 = bounds
        for i, (ps, k, uv) in enumerate(m.faces):
            a = [ps[1][j] - ps[0][j] for j in range(3)]
            b = [ps[2][j] - ps[0][j] for j in range(3)]
            n = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            visible = n[0] + n[1] + n[2] * 0.816 > 0
            material = key if visible or tag == "plinth" else hidden
            uv = (
                [
                    (
                        (project(p)[0] - x0) / (x1 - x0 - 1),
                        (project(p)[1] - y0) / (y1 - y0 - 1),
                    )
                    for p in ps
                ]
                if material == key
                else [
                    (
                        (Q * ((p[0] - ROOT[0]) - (p[1] - ROOT[1])) + 0.27) / 0.54,
                        (1.35 - p[2]) / 1.35,
                    )
                    for p in ps
                ]
            )
            result.face(ps, material, uv, m.face_normals.get(i))
    return (
        result,
        "Headless bronze male classical fragment, truncated arms, sculpted back/hips and uneven supported legs on a patinated round plinth; hidden front inferred",
    )
