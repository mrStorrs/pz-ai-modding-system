"""Source-shaped ornate gold wall sconce with a frosted ivory globe."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_102", "shisan_otherfurniture_103"}


def materials(images, art):
    prefix = "luxury_wall_lamp3_"
    names = ("gold", "light", "dark", "globe", "rim", "bulb", "mount")
    if all(prefix + k in images for k in names):
        return {k: prefix + k for k in names}
    samples = {k: [] for k in names if k != "mount"}
    for n in sorted(NAMES):
        im = art[n][1]
        for r, g, b, a in im.getdata():
            if a > 240 and r > g * 0.95 and g > b * 1.25:
                samples["light" if r > 175 else "gold" if r > 95 else "dark"].append(
                    (r, g, b)
                )
        for y in range(6, 17):
            for x in range(6, 17):
                r, g, b, a = im.getpixel((x, y))
                if 90 < a < 130 and b > 150:
                    samples["globe"].append((r, g, b))
    samples["rim"] = samples["globe"]
    im = art["shisan_otherfurniture_102"][1]
    samples["bulb"] = [
        im.getpixel((x, y))[:3]
        for y in range(20, 23)
        for x in range(8, 14)
        if im.getpixel((x, y))[3] > 240
        and im.getpixel((x, y))[0] > 210
        and im.getpixel((x, y))[2] > 150
    ]
    for k, pixels in samples.items():
        if not pixels:
            raise ValueError("Missing original finish " + k)
        rgb = tuple(
            min(255, round(sum(p[j] for p in pixels) / len(pixels) / 0.85))
            for j in range(3)
        )
        if k in ("globe", "rim"):
            rgb = tuple(
                round(255 * sum(p[j] for p in pixels) / sum(p[0] for p in pixels))
                for j in range(3)
            )
        images[prefix + k] = Image.new(
            "RGBA",
            (8, 8),
            rgb + ((62 if k == "globe" else 109 if k == "rim" else 255),),
        )
    crop = art["shisan_otherfurniture_102"][1].crop((23, 25, 26, 40))
    images[prefix + "mount"] = Image.new("RGBA", crop.size)
    images[prefix + "mount"].putdata(
        [
            tuple(min(255, round(c / 0.85)) for c in p[:3]) + (255,)
            for p in crop.getdata()
        ]
    )
    return {k: prefix + k for k in names}


def point(px, py, y=-0.455):
    x = (px - 64) / 64 + y
    z = (224 + 32 * (x + y) - py) / 78.383666
    return (x, y, z)


def pipe(m, pts, r, key, n=6):
    rows = []
    prior = None
    for i, c in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        w = [b[j] - a[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in w))
        w = [v / length for v in w]
        ref = prior or (1, 0, 0)
        dot = sum(ref[j] * w[j] for j in range(3))
        u = [ref[j] - dot * w[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in u))
        if length < 1e-8:
            ref = (0, 1, 0)
            dot = sum(ref[j] * w[j] for j in range(3))
            u = [ref[j] - dot * w[j] for j in range(3)]
            length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        prior = u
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
            j = (i + 1) % n
            m.face([a[i], a[j], b[j]], key, [(0, 1), (1, 1), (1, 0)])
            m.face([a[i], b[j], b[i]], key, [(0, 1), (1, 0), (0, 0)])


def curve(pts, steps=2):
    out = []
    for i in range(len(pts) - 1):
        a = pts[max(0, i - 1)]
        b = pts[i]
        c = pts[i + 1]
        d = pts[min(i + 2, len(pts) - 1)]
        for j in range(steps):
            t = j / steps
            out.append(
                tuple(
                    0.5
                    * (
                        (2 * b[k])
                        + (-a[k] + c[k]) * t
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t
                    )
                    for k in range(3)
                )
            )
    return out + [pts[-1]]


def leaf(m, c, angle, length, width, thickness, key):
    part = Mesh()
    part.ellipsoid(0, 0, 0, length, thickness, width, key, 8, 4)
    ca, sa = math.cos(angle), math.sin(angle)
    for ps, k, uv in part.faces:
        m.face(
            [
                (c[0] + x * ca - z * sa, c[1] + y, c[2] + x * sa + z * ca)
                for x, y, z in ps
            ],
            k,
            uv,
        )


def backplate(m, t):
    # The flat back seats on the wall; varying cast depth gives the ornate plate real relief.
    profiles = [
        (1.835, 0.009, 0.008),
        (1.855, 0.025, 0.02),
        (1.88, 0.034, 0.023),
        (1.91, 0.048, 0.029),
        (1.94, 0.061, 0.036),
        (2.02, 0.067, 0.038),
        (2.12, 0.054, 0.032),
        (2.22, 0.029, 0.017),
        (2.32, 0.025, 0.015),
        (2.35, 0.023, 0.012),
        (2.375, 0.011, 0.012),
    ]
    cx = -0.01625
    n = 17
    rows = []
    for z, rx, depth in profiles:
        rows.append(
            [
                (
                    cx + rx * math.cos(i * math.pi / (n - 1)),
                    -0.5 + 2 * depth * math.sin(i * math.pi / (n - 1)),
                    z,
                )
                for i in range(n)
            ]
        )
    m.face(rows[0][::-1], t["dark"])
    m.face(rows[-1], t["gold"])
    for row, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            j = (i + 1) % n
            k = (
                t["dark"]
                if i == n - 1
                else t["gold"] if i in (0, n - 2) or a[i][2] > 2.22 else t["mount"]
            )
            for ps in ([a[i], a[j], b[j]], [a[i], b[j], b[i]]):
                uv = [
                    (
                        min(1, max(0, (x - cx) / 0.134 + 0.5)),
                        min(1, max(0, (2.22 - z) / 0.385)),
                    )
                    for x, y, z in ps
                ]
                m.face(ps, k, uv)
    # The small top and bottom bosses are visible beyond the main shell.
    for px, py, y, rx, ry, rz in [
        (94, 24, -0.46, 0.024, 0.018, 0.028),
        (95, 70, -0.46, 0.020, 0.015, 0.043),
        (98, 66, -0.46, 0.013, 0.013, 0.015),
    ]:
        c = point(px, py, y)
        m.ellipsoid(*c, rx, ry, rz, t["gold"], 10, 4)


def globe(m, c, r, t):
    n = 24
    steps = 12
    phi_top = 1.12
    shells = []
    for radius, reverse in ((r, False), (r - 0.003, True)):
        rows = []
        for j in range(1, steps + 1):
            phi = -math.pi / 2 + (phi_top + math.pi / 2) * j / steps
            rows.append(
                [
                    (
                        c[0] + radius * math.cos(phi) * math.cos(i * math.tau / n),
                        c[1] + radius * math.cos(phi) * math.sin(i * math.tau / n),
                        c[2] + radius * math.sin(phi),
                    )
                    for i in range(n)
                ]
            )

        def face(pts):
            m.face(pts[::-1] if reverse else pts, t["globe"])

        bottom = (c[0], c[1], c[2] - radius)
        for i in range(n):
            face([bottom, rows[0][(i + 1) % n], rows[0][i]])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                face([a[i], a[j], b[j], b[i]])
        shells.append(rows[-1])
    outer, inner = shells
    for i in range(n):
        j = (i + 1) % n
        m.face([outer[i], outer[j], inner[j], inner[i]], t["rim"])


def whole(images, art):
    t = materials(images, art)
    m = Mesh()
    backplate(m, t)
    c = point(83.8, 34.4, -0.27)
    radius = 0.139
    globe(m, c, radius, t)
    m.frustum(
        c[0], c[1] + 0.02, c[2] - radius + 0.001, 0.035, 0.035, 0.023, t["bulb"], 12
    )
    m.ellipsoid(
        c[0], c[1] + 0.02, c[2] - radius + 0.023, 0.036, 0.036, 0.008, t["bulb"], 12, 4
    )
    m.frustum(c[0], c[1], c[2] - radius - 0.026, 0.027, 0.052, 0.038, t["gold"], 16)
    m.frustum(c[0], c[1], c[2] - radius - 0.002, 0.051, 0.050, 0.012, t["light"], 16)
    paths = [
        ([(95, 64), (95, 67), (95, 71)], -0.46, -0.46, 0.013),
        ([(95, 65), (98, 66)], -0.46, -0.46, 0.009),
        ([(94, 55), (90, 55), (86, 53), (84, 50), (84, 47)], -0.44, -0.27, 0.025),
        (
            [
                (83, 48),
                (78, 47),
                (74, 47),
                (73.5, 49.5),
                (74, 52.5),
                (76.5, 54),
                (79, 53),
                (79, 50.5),
                (77.5, 50),
            ],
            -0.28,
            -0.32,
            0.010,
        ),
        (
            [
                (87, 52),
                (89, 52),
                (91, 54),
                (91.5, 57),
                (90, 59.5),
                (87, 58),
                (86.5, 55.5),
                (88, 54.5),
            ],
            -0.35,
            -0.36,
            0.014,
        ),
        ([(94, 57), (91, 60), (89, 62), (90, 64), (92, 64.5)], -0.43, -0.44, 0.012),
        ([(96, 41), (98, 40), (98, 37), (96, 35)], -0.46, -0.46, 0.014),
        ([(96, 32), (96, 29), (94, 26)], -0.46, -0.46, 0.017),
    ]
    for coords, y0, y1, r in paths:
        pts = [
            point(x, y, y0 + (y1 - y0) * i / (len(coords) - 1))
            for i, (x, y) in enumerate(coords)
        ]
        pipe(m, curve(pts, 3), r, t["gold"], 8)
    leaves = [
        (94, 28, -0.465, 1.5, 0.033, 0.014, "gold"),
        (96, 33, -0.465, 1.2, 0.032, 0.013, "light"),
        (96, 38, -0.465, 1.7, 0.028, 0.015, "gold"),
        (95, 42, -0.46, 1.4, 0.031, 0.013, "light"),
        (95, 46, -0.45, 1.2, 0.030, 0.014, "gold"),
        (90, 47, -0.435, 1.2, 0.058, 0.019, "dark"),
        (92, 50, -0.425, 1.4, 0.065, 0.021, "gold"),
        (94, 53, -0.419, 1.15, 0.065, 0.019, "gold"),
        (94, 58, -0.425, 1.1, 0.065, 0.018, "gold"),
        (93, 62, -0.43, 1.7, 0.046, 0.021, "dark"),
        (95, 61, -0.42, 1.35, 0.046, 0.015, "light"),
        (89, 55, -0.37, 0.3, 0.036, 0.018, "light"),
        (87, 51, -0.34, 1.2, 0.035, 0.020, "light"),
        (84, 50, -0.29, 0.4, 0.026, 0.017, "light"),
        (86, 55, -0.33, 1.8, 0.029, 0.014, "gold"),
        (90, 59, -0.39, 0.3, 0.034, 0.016, "light"),
    ]
    for px, py, y, a, l, w, k in leaves:
        leaf(m, point(px, py, y), a, l, w, 0.012, t[k])
    m.smooth(set(t.values()))
    for i, (ps, k, uv) in enumerate(m.faces):
        if len(ps) > 4:
            m.face_normals.pop(i, None)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Wall sconce requires both original facings")
    m = whole(images, source_art)
    if props["Facing"] == "E":
        out = Mesh()
        for i, (ps, k, uv) in enumerate(m.faces):
            out.face(
                [(y, x + 0.03125, z + 1 / 78.383666) for x, y, z in ps[::-1]],
                k,
                uv[::-1],
                (
                    [(ny, nx, nz) for nx, ny, nz in m.face_normals[i][::-1]]
                    if i in m.face_normals
                    else None
                ),
            )
        m = out
    return (
        m,
        "Ornate gilt wall sconce with open-neck hollow translucent ivory glass shade, internal cream light assembly, curved supports and raised acanthus backplate",
    )
