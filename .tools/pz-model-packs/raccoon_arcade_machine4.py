"""Two-cell illustrated motorcycle-racing arcade and physical simulator motorcycle."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_arcade_machine3 import triangles

NAMES = {"shisan_furniture_5_" + str(i) for i in range(96, 100)}

PROFILE = [
    (-0.50, 0),
    (0.16, 0),
    (0.18, 0.55),
    (0.33, 0.70),
    (0.30, 0.84),
    (0.18, 0.90),
    (0.08, 1.46),
    (-0.06, 1.65),
    (-0.28, 1.65),
    (-0.50, 1.46),
]


def cabinet_shell(mesh):
    for y, key in ((0.44, "arcade_machine4_side96"), (-0.44, "arcade_machine4_side99")):
        for tri in triangles(PROFILE):
            ps = [(PROFILE[i][0], y, PROFILE[i][1]) for i in tri]
            if y > 0:
                ps.reverse()
            uv = []
            for x, yy, z in ps:
                if y < 0:
                    x, yy = -yy, x
                uv.append(
                    (
                        (64 * (x - yy) + 64) / 128,
                        (224 + 32 * (x + yy) - 78.383666 * z) / 256,
                    )
                )
            mesh.face(ps, key, uv)
    for j, (x, z) in enumerate(PROFILE):
        a, b = PROFILE[(j + 1) % len(PROFILE)]
        mesh.face(
            [(x, -0.44, z), (x, 0.44, z), (a, 0.44, b), (a, -0.44, b)],
            "arcade_machine4_dark",
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "arcade_machine4_"
    if pre + "screen" not in images:
        if not source_art or not all(
            "shisan_furniture_5_" + str(i) in source_art for i in (96, 97, 98, 99)
        ):
            raise ValueError(
                "Machine4 needs source_art96/97/99 for original cabinet and motorcycle illustrations"
            )
        art = {}
        for i in (96, 97, 98, 99):
            v, im = source_art["shisan_furniture_5_" + str(i)]
            c = Image.new("RGBA", (128, 256))
            c.paste(im, (v[4], v[5]))
            art[i] = c
            opaque = Image.new("RGBA", (128, 256), (21, 24, 25, 255))
            opaque.alpha_composite(c)
            images[pre + "side" + str(i)] = opaque
        crops = {
            "screen": ((64, 64), (31, 129, 34, 167, 81, 143, 76, 111), 96),
            "marquee": ((80, 40), (45, 80, 43, 108, 96, 83, 92, 60), 96),
            "lower": ((32, 48), (46, 202, 46, 234, 69, 222, 69, 191), 96),
            "fairing": ((96, 128), (26, 182, 27, 200, 50, 211, 46, 193), 97),
            "controls": ((16, 16), (50, 166, 55, 180, 65, 176, 59, 163), 96),
        }
        for key, (size, quad, i) in crops.items():
            im = art[i].transform(
                size, Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
            )
            if key != "marquee":
                bg = Image.new("RGBA", size, (39, 36, 30, 255))
                bg.alpha_composite(im)
                im = bg
            images[pre + key] = im
            if key == "marquee":
                backing = Image.new("RGBA", im.size, (75, 80, 78, 255))
                backing.putalpha(im.getchannel("A"))
                images[pre + "marquee_back"] = backing
    colors = {
        "dark": (25, 28, 29),
        "rubber": (31, 34, 33),
        "silver": (141, 153, 153),
        "yellow": (220, 185, 43),
        "red": (130, 58, 58),
        "cream": (174, 157, 142),
        "cyan": (65, 184, 186),
        "platform": (75, 73, 61),
        "engine": (100, 112, 110),
    }
    for k, col in colors.items():
        images.setdefault(pre + k, Image.new("RGBA", (8, 8), col + (255,)))
    m = Mesh()
    compress_body = False

    def box(x0, x1, y0, y1, z0, z1, k):
        if compress_body:
            z0, z1 = 0.82 * z0 - 0.114, 0.82 * z1 - 0.114
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + k)
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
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
        if compress_body:
            a = (a[0], a[1], 0.82 * a[2] - 0.114)
            b = (b[0], b[1], 0.82 * b[2] - 0.114)
        m.segment(a, b, r, pre + k, s)

    def ball(x, y, z, rx, ry, rz, k, s=10, r=5):
        if compress_body:
            z, rz = 0.82 * z - 0.114, 0.82 * rz
        m.ellipsoid(x, y, z, rx, ry, rz, pre + k, s, r)

    def artface(ps, key, uv=None):
        if compress_body:
            ps = [(x, y, 0.82 * z - 0.114) for x, y, z in ps]
        m.face(ps, pre + key, uv or [(0, 1), (1, 1), (1, 0), (0, 0)])

    cabinet_shell(m)
    # Real screen/bezel and forward yellow control deck; original art is on matching faces.
    ps = [
        (0.215, 0.35, 0.88),
        (0.215, -0.35, 0.88),
        (0.105, -0.35, 1.41),
        (0.105, 0.35, 1.41),
    ]
    artface(ps[::-1], "screen", [(0, 1), (1, 1), (1, 0), (0, 0)][::-1])
    for a, b in zip(ps, ps[1:] + ps[:1]):
        seg(a, b, 0.018, "dark", 6)
    box(0.17, 0.36, -0.43, 0.43, 0.67, 0.72, "yellow")
    for y in (-0.28, 0.28):
        box(0.215, 0.335, y - 0.10, y + 0.10, 0.722, 0.735, "dark")
    box(0.20, 0.27, -0.11, 0.11, 0.72, 0.755, "silver")
    artface(
        [
            (0.20, -0.11, 0.756),
            (0.27, -0.11, 0.756),
            (0.27, 0.11, 0.756),
            (0.20, 0.11, 0.756),
        ],
        "controls",
    )
    for y in (-0.16, 0.16):
        m.frustum(0.28, y, 0.735, 0.015, 0.015, 0.015, pre + "dark", 8)
    artface(
        [
            (0.1631, 0.39, 0.08),
            (0.1631, -0.39, 0.08),
            (0.1791, -0.39, 0.52),
            (0.1791, 0.39, 0.52),
        ][::-1],
        "lower",
        [(0, 1), (1, 1), (1, 0), (0, 0)][::-1],
    )
    box(-0.02, 0.08, -0.46, 0.46, 1.49, 1.69, "silver")
    artface(
        [
            (0.085, 0.46, 1.58),
            (0.085, -0.46, 1.58),
            (0.085, -0.46, 1.98),
            (0.085, 0.46, 1.98),
        ][::-1],
        "marquee",
        [(0, 1), (1, 1), (1, 0), (0, 0)][::-1],
    )
    artface(
        [
            (0.077, 0.46, 1.58),
            (0.077, -0.46, 1.58),
            (0.077, -0.46, 1.98),
            (0.077, 0.46, 1.98),
        ],
        "marquee_back",
    )
    for y in (-0.47, 0.47):
        path = [
            (0.30, y, 0.78),
            (0.18, y, 1.04),
            (0.16, y, 1.32),
            (0.24, y, 1.54),
            (0.36, y, 1.59),
        ]
        for a, b in zip(path, path[1:]):
            seg(a, b, 0.024, "cream", 10)
        for a, b in zip(path, path[1:]):
            seg(
                (a[0] - 0.035, a[1], a[2]), (b[0] - 0.035, b[1], b[2]), 0.006, "cyan", 6
            )
    # One complete motorcycle/platform; wheels remain actual round volumes.
    body_start = len(m.faces)
    for y0, y1 in ((-0.37, -0.09), (0.25, 0.51)):
        box(0.68, 1.22, y0, y1, 0, 0.10, "platform")
        for x in (0.75, 1.15):
            seg((x, (y0 + y1) / 2, 0.10), (x, 0.08, 0.24), 0.025, "dark", 8)

    def wheel(x):
        q = Mesh()
        q.frustum(0, 0, -0.09, 0.250, 0.250, 0.180, pre + "rubber", 24)
        q.frustum(0, 0, -0.096, 0.145, 0.145, 0.192, pre + "engine", 16)
        q.frustum(0, 0, -0.099, 0.045, 0.045, 0.198, pre + "yellow", 12)
        for ps, k, uv in q.faces:
            m.face([(a + x, c + 0.08, 0.256 - b) for a, b, c in ps], k, uv)
        for off in (-0.047, 0, 0.047):
            q = Mesh()
            q.torus(0, 0, 0, 0.250, 0.006, pre + "dark", 24, 4)
            for ps, k, uv in q.faces:
                m.face([(a + x, c + 0.08 + off, 0.256 - b) for a, b, c in ps], k, uv)

    wheel(1.34)
    for x in (1.34,):
        for i in range(10):
            a = math.tau * i / 10
            seg(
                (x + 0.030 * math.cos(a), 0.181, 0.256 + 0.030 * math.sin(a)),
                (x + 0.135 * math.cos(a), 0.181, 0.256 + 0.135 * math.sin(a)),
                0.004,
                "silver",
                4,
            )
    # The source simulator has an exposed rear wheel and a fixed front support.
    # Yellow frame/swingarm and metallic engine remain visible around the fairing.
    compress_body = True
    for y in (-0.005, 0.165):
        for a, b in (
            ((0.60, y, 0.30), (0.73, y, 0.74)),
            ((0.73, y, 0.74), (1.06, y, 0.55)),
            ((1.06, y, 0.55), (1.34, y, 0.4512195122)),
            ((0.60, y, 0.30), (1.06, y, 0.55)),
            ((0.73, y, 0.74), (1.26, y, 0.77)),
        ):
            seg(a, b, 0.018, "yellow", 7)
        seg((0.62, y, 0.32), (0.51, y, 0.82), 0.016, "silver", 8)
    ball(0.92, 0.08, 0.44, 0.16, 0.095, 0.14, "engine", 12, 5)
    seg((0.91, 0.19, 0.39), (1.27, 0.20, 0.26), 0.022, "silver", 10)
    outline = [
        (0.62, 0.20),
        (1.12, 0.20),
        (1.30, 0.34),
        (1.25, 0.64),
        (0.94, 0.76),
        (0.67, 0.67),
    ]
    for y, key in ((-0.07, "side98"), (0.23, "side97")):
        ps = [(x, y, z) for x, z in outline]
        if y > 0:
            ps = ps[::-1]
        uv = []
        for x, yy, z in ps:
            if y > 0:
                uv.append(
                    (64 * (x - yy) / 128, (192 + 32 * (x + yy) - 78.383666 * z) / 256)
                )
            else:
                uv.append(
                    (
                        (128 - 64 * (x + yy)) / 128,
                        (192 + 32 * (x - yy) - 78.383666 * z) / 256,
                    )
                )
        artface(ps, key, uv)
    for i, (x, z) in enumerate(outline):
        a, b = outline[(i + 1) % len(outline)]
        artface([(x, -0.07, z), (x, 0.23, z), (a, 0.23, b), (a, -0.07, b)], "yellow")
    rows = []
    for x, width, bottom, top in (
        (0.57, 0.09, 0.67, 0.81),
        (0.68, 0.16, 0.68, 0.92),
        (0.86, 0.15, 0.68, 0.89),
        (1.0, 0.095, 0.70, 0.78),
    ):
        e = 0.02
        rows.append(
            [
                (x, 0.08 - width + e, bottom),
                (x, 0.08 + width - e, bottom),
                (x, 0.08 + width, bottom + e),
                (x, 0.08 + width, top - e),
                (x, 0.08 + width - e, top),
                (x, 0.08 - width + e, top),
                (x, 0.08 - width, top - e),
                (x, 0.08 - width, bottom + e),
            ]
        )
    rows = [[(x, y, 0.82 * z - 0.114) for x, y, z in row] for row in rows]
    m.face(rows[0][::-1], pre + "red")
    m.face(rows[-1], pre + "red")
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(8):
            k = (i + 1) % 8
            material = "yellow" if i in (3, 4, 5) and j < 2 else "red"
            m.face([a[i], a[k], b[k], b[i]], pre + material)
    box(0.97, 1.40, -0.045, 0.205, 0.73, 0.78, "dark")
    ball(1.27, 0.08, 0.758, 0.23, 0.125, 0.036, "dark", 12, 4)
    box(1.22, 1.40, -0.005, 0.165, 0.793, 0.815, "yellow")
    ball(1.33, 0.08, 0.683, 0.065, 0.11, 0.026, "red", 10, 4)
    seg((0.55, 0.08, 0.75), (0.48, 0.08, 1.005), 0.020, "silver", 8)
    seg((0.48, -0.11, 1.005), (0.48, 0.27, 1.005), 0.016, "silver", 8)
    for y in (-0.12, 0.27):
        seg((0.48, y - 0.045, 1.005), (0.48, y + 0.045, 1.005), 0.024, "dark", 8)
    # The front simulator spine physically reaches the screen unit.
    box(0.24, 0.66, -0.035, 0.195, 0.15, 0.45, "dark")
    fuel = pre + "fuel_cap"
    if fuel not in images:
        v, im = source_art["shisan_furniture_5_97"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        patch = canvas.transform(
            (12, 12),
            Image.Transform.QUAD,
            (36, 145, 32, 149, 37, 152, 42, 148),
            Image.Resampling.BICUBIC,
        )
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Tank cap crop crosses source alpha")
        patch.putalpha(255)
        images[fuel] = patch
        plate = canvas.crop((29, 214, 32, 217)).resize(
            (16, 8), Image.Resampling.BICUBIC
        )
        if plate.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Footboard metal crop crosses alpha")
        plate.putalpha(255)
        images[pre + "platform"] = plate
    points = [
        (x, y, 0.92 - (x - 0.68) * 0.03 / 0.18 + 0.00015)
        for x, y in ((0.68, 0.08), (0.76, 0.08), (0.76, 0.16), (0.68, 0.16))
    ]
    artface(points, "fuel_cap")
    base = (0.72, 0.12, (0.92 - (0.72 - 0.68) * 0.03 / 0.18) * 0.82 - 0.114 + 0.0002)
    m.segment(
        base, (base[0] + 0.00054, base[1], base[2] + 0.00396), 0.012, pre + "silver", 12
    )
    # Original part1 art places the simulator diagonally behind its tile origin.
    for i in range(body_start, len(m.faces)):
        ps, key, uv = m.faces[i]
        ps = [(x - 0.30, y - 0.30, z) for x, y, z in ps]
        if key == pre + "side97":
            uv = [
                (64 * (x - y) / 128, (192 + 32 * (x + y) - 78.383666 * z) / 256)
                for x, y, z in ps
            ]
        elif key == pre + "side98":
            uv = [
                ((128 - 64 * (x + y)) / 128, (192 + 32 * (x - y) - 78.383666 * z) / 256)
                for x, y, z in ps
            ]
        m.faces[i] = (ps, key, uv)
    for material in (pre + "side96", pre + "side99", pre + "side97", pre + "side98"):
        faces = [(ps, uv) for ps, key, uv in m.faces if key == material]
        if not faces:
            continue
        field = images[material]
        rect = field.info.get("projection_rect")
        if rect is None:
            coords = [q for ps, uv in faces for q in uv]
            left = max(0, math.floor(min(u for u, v in coords) * 127) - 1)
            right = min(128, math.ceil(max(u for u, v in coords) * 127) + 2)
            top = max(0, math.floor(min(v for u, v in coords) * 255) - 1)
            bottom = min(256, math.ceil(max(v for u, v in coords) * 255) + 2)
            rect = (left, top, right, bottom)
            field = field.crop(rect)
            field.info["projection_rect"] = rect
            images[material] = field
        left, top, right, bottom = rect
        for i, (ps, key, uv) in enumerate(m.faces):
            if key == material:
                m.faces[i] = (
                    ps,
                    key,
                    [
                        (
                            (u * 127 - left) / (right - left - 1),
                            (v * 255 - top) / (bottom - top - 1),
                        )
                        for u, v in uv
                    ],
                )
    # Source cells each own one complete connected unit, including its overhangs.
    selected = Mesh()
    cabinet = name.endswith(("_96", "_99"))
    selected.faces = m.faces[:body_start] if cabinet else m.faces[body_start:]
    if props["Facing"] == "E":
        selected = selected.transformed(90)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    result = selected.transformed(dx=-gx, dy=-gy)
    result.smooth({pre + k for k in ("rubber", "red", "engine", "cream")})
    return (
        result,
        "Illustrated motorcycle-racing cabinet with finite cutout marquee and grounded simulator bike, fuller fairing/tank, original both-side livery, round rear tire and separate footboards",
    )
