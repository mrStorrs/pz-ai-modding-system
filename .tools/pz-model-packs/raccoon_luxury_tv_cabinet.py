"""Three-cell rounded white credenza with its original four tabletop decorations."""

import math, random
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv

NAMES = {f"shisan_livingroom_{i}" for i in range(6)}
GRIDS = {0: (0, 0), 1: (1, 0), 2: (2, 0), 3: (0, 2), 4: (0, 1), 5: (0, 0)}


def textures(images, name, values, image, source_art):
    top = "luxury_tv_cabinet_source_top"
    paint = "luxury_tv_cabinet_source_white"
    photo = "luxury_tv_cabinet_source_photo"
    clockprint = "luxury_tv_cabinet_source_clock"
    if top in images:
        return top, paint, photo, clockprint
    canvas = Image.new("RGBA", (512, 400))
    entries = (
        {
            n: source_art[n]
            for n in source_art
            if n in NAMES and int(n.rsplit("_", 1)[1]) < 3
        }
        if source_art
        else {name: (values, image)}
    )
    for n, (v, im) in entries.items():
        x, y = GRIDS[int(n.rsplit("_", 1)[1])]
        canvas.alpha_composite(im, (96 + 64 * (x - y) + v[4], 32 * (x + y) + v[5]))

    def point(x, y, z):
        return 96 + 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z

    def rectify(size, a, b, d):
        w, h = size
        return canvas.transform(
            size,
            Image.Transform.AFFINE,
            (
                (b[0] - a[0]) / (w - 1),
                (d[0] - a[0]) / (h - 1),
                a[0],
                (b[1] - a[1]) / (w - 1),
                (d[1] - a[1]) / (h - 1),
                a[1],
            ),
            Image.Resampling.BICUBIC,
        )

    tex = rectify(
        (16, 12),
        point(0.8, -0.30, 0.72),
        point(1.1, -0.30, 0.72),
        point(0.8, -0.15, 0.72),
    )
    images[top] = tex
    patch = canvas.crop((96 + 48, 180, 96 + 54, 187))
    images[paint] = ImageEnhance.Brightness(patch).enhance(1.24)
    for key in (top, paint):
        if source_art:
            assert (
                min(images[key].getchannel("A").getdata()) >= 240
            ), "finish includes source alpha"
        images[key].putalpha(255)
    a, b, c, d = ((209, 167), (236, 181), (231, 225), (205, 211))
    images[photo] = canvas.transform(
        (28, 44),
        Image.Transform.QUAD,
        tuple(v for p in (a, d, c, b) for v in (p[0] + 96, p[1])),
        Image.Resampling.BICUBIC,
    )
    tex = Image.new("RGBA", (24, 24))
    for py in range(24):
        for px in range(24):
            sx, sy = point(
                -0.105 - 0.096 + 0.192 * px / 23,
                -0.1195,
                0.826 + 0.096 - 0.192 * py / 23,
            )
            tex.putpixel((px, py), canvas.getpixel((round(sx), round(sy))))
    images[clockprint] = tex
    return top, paint, photo, clockprint


def rounded(m, x0, x1, y0, y1, z0, z1, r, key):
    ring = []
    for x, y, start in (
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, 90),
        (x0 + r, y0 + r, 180),
        (x1 - r, y0 + r, 270),
    ):
        for i in range(7):
            a = math.radians(start + i * 90 / 6)
            ring.append((x + r * math.cos(a), y + r * math.sin(a)))
    lo = [(x, y, z0) for x, y in ring]
    hi = [(x, y, z1) for x, y in ring]
    m.face(lo[::-1], key)
    m.face(hi, key)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        m.face([lo[i], lo[j], hi[j], hi[i]], key)


def rose(m, center, direction, r, petal, shade):
    nx, ny, nz = direction
    ln = math.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    ref = (1, 0, 0) if abs(nx) < 0.8 else (0, 1, 0)
    u = (
        ny * ref[2] - nz * ref[1],
        nz * ref[0] - nx * ref[2],
        nx * ref[1] - ny * ref[0],
    )
    ln = math.sqrt(sum(q * q for q in u))
    u = tuple(q / ln for q in u)
    v = (ny * u[2] - nz * u[1], nz * u[0] - nx * u[2], nx * u[1] - ny * u[0])

    def tr(x, y, z):
        return tuple(
            center[k] + u[k] * x + v[k] * y + (nx, ny, nz)[k] * z for k in range(3)
        )

    rows = []
    for factor, z in ((0.5, 0), (1, 0.023), (0.65, 0.046), (0.22, 0.031)):
        rows.append(
            [
                tr(
                    r
                    * factor
                    * (1 + 0.12 * math.cos(i * math.pi))
                    * math.cos(i * math.tau / 8),
                    r
                    * factor
                    * (1 + 0.12 * math.cos(i * math.pi))
                    * math.sin(i * math.tau / 8),
                    z,
                )
                for i in range(8)
            ]
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face([a[i], a[j], b[j]], petal)
            m.face([a[i], b[j], b[i]], petal)
    for i in range(8):
        j = (i + 1) % 8
        m.face([tr(0, 0, 0), rows[0][j], rows[0][i]], petal)
        m.face([tr(0, 0, 0.031), rows[-1][i], rows[-1][j]], shade)


def whole(images, top, paint, photo, clockprint):
    rgb = {
        "edge": (91, 86, 73),
        "gold": (158, 119, 38),
        "black": (25, 28, 26),
        "vase": (211, 213, 199),
        "pink": (202, 106, 94),
        "pinklight": (222, 127, 111),
        "pinkdark": (155, 68, 61),
        "green": (43, 69, 31),
        "blue": (24, 39, 133),
        "clockrim": (197, 201, 188),
        "clockface": (229, 230, 216),
        "handle": (141, 140, 119),
        "frame": (17, 19, 18),
    }
    c = {k: material(images, "luxury_tv_cabinet_" + k, v) for k, v in rgb.items()}
    m = Mesh()
    rounded(m, -0.58, 2.38, -0.49, 0.035, 0.12, 0.687, 0.105, paint)
    rounded(m, -0.60, 2.40, -0.51, 0.055, 0.687, 0.707, 0.11, c["edge"])
    rounded(m, -0.60, 2.40, -0.51, 0.055, 0.707, 0.720, 0.11, top)
    for i in range(4):
        x0 = -0.48 + i * 0.69
        m.box(x0 + 0.010, x0 + 0.680, 0.025, 0.042, 0.135, 0.681, paint)
    for x in (0.21, 0.90, 1.59):
        m.box(x - 0.010, x + 0.010, 0.036, 0.0425, 0.135, 0.681, c["edge"])
    for x in (0.21, 1.59):
        m.box(x - 0.006, x + 0.006, 0.042, 0.052, 0.405, 0.680, c["handle"])
        m.box(x - 0.009, x + 0.009, 0.052, 0.061, 0.425, 0.657, c["handle"])
    for x in (-0.40, 2.20):
        for y in (-0.40, 0.010):
            dx = -0.025 if x < 0 else 0.025
            dy = -0.016 if y < -0.1 else 0.016
            m.frustum(x + dx, y + dy, 0, 0.015, 0.020, 0.046, c["gold"], 8)
            m.segment((x + dx, y + dy, 0.045), (x, y, 0.130), 0.017, c["black"], 8)
    # Narrow white vase and a dense set of closed, outward-facing rose heads.
    m.frustum(-0.35, -0.20, 0.720, 0.036, 0.026, 0.032, c["black"], 12)
    m.frustum(-0.35, -0.20, 0.751, 0.028, 0.018, 0.222, c["vase"], 12)
    rng = random.Random(511)
    for i in range(36):
        angle = i * 2.399963
        zz = 1 - 2 * (i + 0.5) / 36
        rr = math.sqrt(max(0, 1 - zz * zz))
        nx, ny, nz = rr * math.cos(angle), rr * math.sin(angle), zz
        center = (-0.35 + 0.210 * nx, -0.20 + 0.200 * ny, 1.210 + 0.100 * nz)
        m.segment((-0.35, -0.20, 0.965), center, 0.003, c["green"], 5)
        rose(
            m,
            center,
            (nx, ny, max(-0.25, nz) + 0.45),
            0.065 + rng.random() * 0.012,
            c["pink"] if i % 3 else c["pinklight"],
            c["pinkdark"],
        )
    # Small observed blue ornament and neighboring green stem/leaf.
    rose(m, (-0.35, -0.055, 0.720), (0, 0, 1), 0.026, c["blue"], c["blue"])
    m.segment((-0.31, -0.06, 0.722), (-0.25, -0.065, 0.722), 0.002, c["green"], 5)
    m.ellipsoid(-0.27, -0.058, 0.724, 0.022, 0.009, 0.004, c["green"], 6, 4)
    # Round clock rests on its edge; its face is a physical disc with simple hands.
    clock = Mesh()
    clock.frustum(0, 0, -0.020, 0.106, 0.106, 0.04, c["clockrim"], 24)
    clock.frustum(0, 0, 0.020, 0.096, 0.096, 0.003, c["clockface"], 24)
    for i in range(24):
        j = (i + 1) % 24
        ps = [
            (0, 0, 0.024),
            (
                0.095 * math.cos(i * math.tau / 24),
                0.095 * math.sin(i * math.tau / 24),
                0.024,
            ),
            (
                0.095 * math.cos(j * math.tau / 24),
                0.095 * math.sin(j * math.tau / 24),
                0.024,
            ),
        ]
        clock.face(
            ps,
            clockprint,
            [((x + 0.096) / 0.192, (0.096 - y) / 0.192) for x, y, z in ps],
        )
    for ps, key, uv in clock.faces:
        m.face(
            [(-0.105 + x, -0.143 + z, 0.826 + y) for x, y, z in ps[::-1]], key, uv[::-1]
        )
    # Leaning finite picture frame, with the original bridge photograph and mat.
    bottom, high = 0.720, 1.280

    def fy(z):
        return -0.40 - (z - bottom) * 0.07 / (high - bottom)

    a = [
        (x, fy(z), z)
        for x, z in ((1.80, bottom), (1.80, high), (2.20, high), (2.20, bottom))
    ]
    b = [(x, y - 0.018, z) for x, y, z in a]
    m.face(b[::-1], c["frame"])
    m.face(a, c["frame"])
    for i in range(4):
        j = (i + 1) % 4
        m.face([a[i], b[i], b[j], a[j]], c["frame"])
    m.face(
        [(x, y + 0.0005, z) for x, y, z in a], photo, [(0, 1), (0, 0), (1, 0), (1, 1)]
    )
    m.segment((2.0, -0.445, 1.02), (2.0, -0.475, 0.720), 0.007, c["frame"], 5)
    for key in set(k for ps, k, uv in m.faces):
        if key not in (photo, clockprint):
            planar_uv(m, key, 0.15)
    return m, c


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Complete original TV cabinet sources required")
    top, paint, photo, clockprint = textures(images, name, values, image, source_art)
    m, c = whole(images, top, paint, photo, clockprint)
    local = dict(props)
    local["_GridCells"] = (
        ((0, 0), (1, 0), (2, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1), (0, 2))
    )
    result = orient(m, local)
    result.smooth(
        {c["pink"], c["pinklight"], c["pinkdark"], c["vase"], c["clockrim"], c["blue"]}
    )
    return (
        result,
        "Rounded four-door credenza, source gray/white finish, coral rose vase, round clock, blue ornament and original bridge photograph",
    )
