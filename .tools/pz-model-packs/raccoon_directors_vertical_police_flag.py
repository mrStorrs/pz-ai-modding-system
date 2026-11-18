"""Original police banner on folded finite cloth, with real pole, gilded base and finial."""

import math
from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_rpd4_23"}
P = "vertical_police_flag_"
K = 78.383666
ROOT = (-0.00390625, 0.28515625)
Q = math.sqrt(0.5)
ROWS = [
    (101, 44.8, 46.0),
    (106, 42, 47),
    (113, 41, 47),
    (120, 39, 49),
    (127, 37, 49),
    (134, 36, 50),
    (141, 35, 51),
    (148, 35, 51),
    (155, 34, 52),
    (162, 34, 52),
    (169, 33, 53),
    (176, 33, 54),
    (183, 33, 54),
    (187, 32.5, 54),
    (190, 32, 53),
    (194, 31.8, 49),
    (198, 31.4, 48),
    (202, 31, 47),
    (204, 30.8, 44),
    (206, 32.0, 39),
    (207.1, 34, 35.5),
]


def world(p):
    l, d, z = p
    return ROOT[0] + Q * (l + d), ROOT[1] + Q * (d - l), z


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def unproject(u, v, d):
    l = (u - 45.5) / (64 * math.sqrt(2))
    z = (233 + 32 * math.sqrt(2) * d - v) / K
    return world((l, d, z))


def cloth_point(row, q):
    v, left, right = ROWS[row]
    t = row / (len(ROWS) - 1)
    d = 0.012 + 0.011 * (1 - math.cos(q * math.tau * 2 + 0.4 * t)) * math.sin(
        math.pi * t * 0.86
    )
    if row == 0:
        d = 0.0098
    return unproject(left + (right - left) * q, v, d)


def cloth():
    cols = 12
    front = [
        [cloth_point(j, i / cols) for i in range(cols + 1)] for j in range(len(ROWS))
    ]
    back = [
        [tuple(p[k] - 0.0012 * (Q if k < 2 else 0) for k in range(3)) for p in row]
        for row in front
    ]
    m = Mesh()
    for j in range(len(front) - 1):
        for i in range(cols):
            ps = [front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i]]
            m.face(ps, "cloth_front")
            ps = [back[j][i], back[j][i + 1], back[j + 1][i + 1], back[j + 1][i]]
            m.face(ps[::-1], "cloth_back")
    boundary = (
        [(0, i) for i in range(cols + 1)]
        + [(j, cols) for j in range(1, len(front))]
        + [(len(front) - 1, i) for i in range(cols - 1, -1, -1)]
        + [(j, 0) for j in range(len(front) - 2, 0, -1)]
    )
    for (r, c), (rr, cc) in zip(boundary, boundary[1:] + boundary[:1]):
        m.face([front[r][c], back[r][c], back[rr][cc], front[rr][cc]], "cloth_edge")
    m.smooth({"cloth_front", "cloth_back"})
    return m


def on_cloth(m, u, v):
    for ps, k, uv in m.faces:
        if k != "cloth_front":
            continue
        for j in range(1, len(ps) - 1):
            tri = [ps[0], ps[j], ps[j + 1]]
            a, b, c = [project(p) for p in tri]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-10:
                continue
            aa = ((b[1] - c[1]) * (u - c[0]) + (c[0] - b[0]) * (v - c[1])) / den
            bb = ((c[1] - a[1]) * (u - c[0]) + (a[0] - c[0]) * (v - c[1])) / den
            cc = 1 - aa - bb
            if min(aa, bb, cc) >= -1e-8:
                return tuple(
                    aa * tri[0][k]
                    + bb * tri[1][k]
                    + cc * tri[2][k]
                    - (0.0006 * Q if k < 2 else 0)
                    for k in range(3)
                )
    raise ValueError("Fringe root outside actual cloth")


def sweep(points, radii, key, sides=10):
    rows = []
    for i, p in enumerate(points):
        a = points[max(0, i - 1)]
        b = points[min(len(points) - 1, i + 1)]
        axis = [b[k] - a[k] for k in range(3)]
        length = math.sqrt(sum(c * c for c in axis))
        axis = [c / length for c in axis]
        ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
        u = (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
        length = math.sqrt(sum(c * c for c in u))
        u = [c / length for c in u]
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        rows.append(
            [
                tuple(
                    p[k]
                    + radii[i]
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    m = Mesh()
    m.face(rows[0][::-1], key + "_cut")
    m.face(rows[-1], key + "_cut")
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)
    m.smooth({key})
    return m


def ellipsoid(p, rl, rd, rz, key):
    raw = Mesh()
    raw.ellipsoid(*p, rl, rd, rz, key, 16, 6)
    m = Mesh()
    for ps, k, uv in raw.faces:
        m.face([world(p) for p in ps], k, uv)
    m.smooth({key})
    return m


def parts():
    base = Mesh()
    rows = [
        [
            (
                ROOT[0] + r * math.cos(i * math.tau / 40),
                ROOT[1] + r * math.sin(i * math.tau / 40),
                z,
            )
            for i in range(40)
        ]
        for r, z in [
            (0.18, 0),
            (0.195, 0.012),
            (0.195, 0.025),
            (0.178, 0.04),
            (0.17, 0.055),
            (0.138, 0.075),
            (0.10, 0.09),
            (0.06, 0.105),
            (0.02, 0.112),
        ]
    ]
    base.face(rows[0][::-1], "base_cut")
    base.face(rows[-1], "base_cut")
    for a, b in zip(rows, rows[1:]):
        for i in range(40):
            j = (i + 1) % 40
            base.face([a[i], a[j], b[j], b[i]], "base")
    base.smooth({"base"})
    out = [("base", base)]
    pole = Mesh()
    pole.frustum(*ROOT, 0.095, 0.010, 0.010, 1.615, "pole", 16)
    out.append(("pole", pole))
    collar = Mesh()
    collar.frustum(*ROOT, 1.675, 0.0155, 0.0155, 0.045, "collar", 20)
    out.append(("collar", collar))
    stem = Mesh()
    stem.frustum(*ROOT, 1.705, 0.0125, 0.0125, 0.098, "finial", 16)
    out.append(("finial_stem", stem))
    out.append(("finial_body", ellipsoid((0, 0, 1.81), 0.024, 0.023, 0.045, "finial")))
    out.append(
        (
            "finial_head",
            ellipsoid((-0.020, 0.003, 1.895), 0.022, 0.020, 0.030, "finial"),
        )
    )
    out.append(
        (
            "finial_beak",
            sweep(
                [world((-0.022, 0.005, 1.899)), world((-0.046, 0.012, 1.885))],
                [0.013, 0.003],
                "finial",
                10,
            ),
        )
    )
    out.append(
        (
            "finial_hook",
            sweep(
                [
                    world((-0.009, 0, 1.917)),
                    world((0.020, 0.004, 1.903)),
                    world((0.044, 0.006, 1.876)),
                    world((0.057, 0.008, 1.843)),
                    world((0.057, 0.010, 1.819)),
                    world((0.035, -0.012, 1.802)),
                    world((0.010, -0.006, 1.793)),
                ],
                [0.016, 0.015, 0.012, 0.009, 0.004, 0.008, 0.010],
                "finial",
                12,
            ),
        )
    )
    fabric = cloth()
    out.append(("cloth", fabric))
    # The hem and three pale fringe ends remain real bounded geometry even below source alpha128.
    path = [cloth_point(j, 1) for j in range(12, len(ROWS))]
    out.append(("hem", sweep(path, [0.0028] * len(path), "hem", 8)))
    for i, (u, endv) in enumerate([(33.3, 208.0), (34.3, 208.3), (35.2, 208.0)]):
        a = on_cloth(fabric, u, 206.4)
        d = ((a[0] - ROOT[0]) + (a[1] - ROOT[1])) * Q
        b = unproject(u + 0.05, endv, d)
        out.append((f"fringe{i}", sweep([a, b], [0.0015, 0.0010], "hem", 7)))
    return out


def mask(part):
    out = Image.new("L", (128, 256))
    d = ImageDraw.Draw(out)
    for ps, k, uv in part.faces:
        d.polygon([(project(p)[0] - 0.5, project(p)[1] - 0.5) for p in ps], fill=255)
    return out


def texture(part, key, art, images, kind):
    points = [project(p) for ps, k, uv in part.faces for p in ps]
    x0 = math.floor(min(x for x, y in points)) - 1
    y0 = math.floor(min(y for x, y in points)) - 1
    x1 = math.ceil(max(x for x, y in points)) + 1
    y1 = math.ceil(max(y for x, y in points)) + 1
    bounds = x0, y0, x1, y1
    if key in images:
        return bounds
    v, im = art["shisan_rpd4_23"]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    physical = mask(part)
    tex = can.crop(bounds)
    q = deque()
    seen = set()
    for y in range(tex.height):
        for x in range(tex.width):
            sx, sy = x + x0, y + y0
            r, g, b, a = tex.getpixel((x, y))
            valid = (
                0 <= sx < 128
                and 0 <= sy < 256
                and physical.getpixel((sx, sy))
                and a > 5
            )
            if kind == "gold":
                valid = valid and r > b * 1.25 and g > b * 1.20 and g > 35
                if key == P + "base":
                    # Reject the darkest projected pole/socket-shadow seeds before hidden-face fill.
                    valid = valid and r >= 110
            elif kind == "hem":
                valid = valid and r > 60 and g > 55 and b > 25
            if valid:
                seen.add((x, y))
                q.append((x, y))
                tex.putpixel((x, y), (r, g, b, 255))
    if not q:
        values = []
        region = (
            (29, 226, 63, 241)
            if kind == "gold"
            else (31, 201, 44, 208) if kind == "hem" else (43, 211, 47, 223)
        )
        for sy in range(region[1], region[3]):
            for sx in range(region[0], region[2]):
                r, g, b, a = can.getpixel((sx, sy))
                if a > 5 and (
                    (r > 60 and g > 55)
                    if kind in ("gold", "hem")
                    else max(r, g, b) < 55
                ):
                    values.append((r, g, b))
        if not values:
            raise ValueError("No original own finish " + key)
        rgb = tuple(sorted(c[j] for c in values)[len(values) // 2] for j in range(3))
        tex = Image.new("RGBA", tex.size, rgb + (255,))
    else:
        while q:
            x, y = q.popleft()
            c = tex.getpixel((x, y))
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (
                    0 <= nx < tex.width
                    and 0 <= ny < tex.height
                    and (nx, ny) not in seen
                ):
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
    result = Mesh()
    navy = P + "navy_back"
    if navy not in images:
        v, im = art[name]
        samples = []
        physical = mask(dict(items)["cloth"])
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = im.getpixel((x, y))
                if (
                    physical.getpixel((x + v[4], y + v[5]))
                    and a > 5
                    and b > r
                    and b > g
                    and max(r, g, b) < 35
                    and 101 <= y + v[5] < 207
                ):
                    samples.append((r, g, b))
        if not samples:
            raise ValueError("No original navy fabric")
        rgb = tuple(sorted(c[j] for c in samples)[len(samples) // 2] for j in range(3))
        images[navy] = Image.new("RGBA", (4, 4), rgb + (255,))
    for material, region, kind in [
        (P + "clean_pole", (44, 211, 47, 224), "pole"),
        (P + "gold_base_back", (29, 226, 63, 241), "gold"),
        (P + "gold_finial_back", (40, 82, 53, 99), "gold"),
    ]:
        if material in images:
            continue
        v, im = art[name]
        samples = []
        for sy in range(region[1], region[3]):
            for sx in range(region[0], region[2]):
                if not (0 <= sx - v[4] < im.width and 0 <= sy - v[5] < im.height):
                    continue
                r, g, b, alpha = im.getpixel((sx - v[4], sy - v[5]))
                if alpha > 5 and (
                    (r > b * 1.25 and g > b * 1.20 and g > 35)
                    if kind == "gold"
                    else max(r, g, b) < 35
                ):
                    samples.append((r, g, b))
        if not samples:
            raise ValueError("No clean original finish " + material)
        rgb = tuple(sorted(c[j] for c in samples)[len(samples) // 2] for j in range(3))
        images[material] = Image.new("RGBA", (4, 4), rgb + (255,))
    for tag, m in items:
        key = P + tag
        kind = (
            "cloth"
            if tag == "cloth"
            else (
                "hem"
                if tag == "hem" or tag.startswith("fringe")
                else "gold" if tag == "base" or tag.startswith("finial") else "pole"
            )
        )
        x0, y0, x1, y1 = texture(m, key, art, images, kind)
        for i, (ps, k, u) in enumerate(m.faces):
            a = [ps[1][j] - ps[0][j] for j in range(3)]
            b = [ps[2][j] - ps[0][j] for j in range(3)]
            normal = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            hidden = normal[0] + normal[1] + normal[2] * 0.816 < 0
            if tag == "pole":
                material = P + "clean_pole"
                uv = [(0.5, 0.5) for p in ps]
            elif hidden and (tag == "base" or tag.startswith("finial")):
                material = P + (
                    "gold_base_back" if tag == "base" else "gold_finial_back"
                )
                uv = [(0.5, 0.5) for p in ps]
            elif k == "cloth_back":
                material = navy
                uv = [(0.5, 0.5) for p in ps]
            else:
                material = key
                uv = [
                    (
                        (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1),
                        (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1),
                    )
                    for p in ps
                ]
            result.face(ps, material, uv, m.face_normals.get(i))
    return (
        result,
        "Original police graphic on finite folded navy cloth with supported pale hem/fringe, black pole, collar, hooked gilded finial and grounded gold base; lined back inferred",
    )
