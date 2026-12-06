"""Oval teal coffee table, angular metal base and original printed tabletop items."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_bar_{i}" for i in range(96, 100)}
TOP_CENTER = (0.558, 0.006)
TOP_RADII = (0.779, 0.555)
TOP_Z = 0.467
RIM_DEPTH = 0.044


def textures(images, art):
    p = "bar_table1_"
    colors = {
        "metal": (78, 77, 64),
        "edge": (112, 109, 90),
        "dark": (43, 45, 39),
        "paper": (194, 192, 176),
        "packet_side": (120, 103, 86),
        "packet_back": (105, 48, 40),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new("RGBA", (8, 8), c + (255,))

    def in_paper(x, y, poly):
        crosses = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            cross = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
            margin = 2 * math.dist(a, b)
            crosses.append((cross, margin))
        return all(c >= -m for c, m in crosses) or all(c <= m for c, m in crosses)

    for view, ids, polygons, packet in (
        (
            "S",
            ((96, 0, 0), (97, 1, 0)),
            [
                [(100, 183), (81, 199), (131, 214), (149, 198)],
                [(117, 202), (105, 213), (127, 223), (151, 210)],
            ],
            (104, 215, 8, 12),
        ),
        (
            "E",
            ((99, 0, 0), (98, 0, 1)),
            [
                [(15, 178), (-11, 202), (21, 213), (48, 188)],
                [(40, 176), (28, 188), (48, 200), (69, 188)],
            ],
            (72, 196, 10, 14),
        ),
    ):
        finish = p + "teal_" + view
        if finish in images:
            continue
        source = Image.new("RGBA", (400, 300))
        offset = 0 if view == "S" else 96
        for idx, gx, gy in ids:
            v, im = art[f"shisan_bar_{idx}"]
            source.alpha_composite(
                im, (offset + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy))
            )
        if view == "S":
            # The outer post supplies worn metal without teal, rim or shadow pixels.
            images[p + "frame"] = source.crop((41, 211, 44, 229))
        field = Image.new("RGBA", (128, 96))
        known = set()
        queue = deque()
        for y in range(96):
            for x in range(128):
                wx = TOP_CENTER[0] + TOP_RADII[0] * (x / 127 * 2 - 1)
                wy = TOP_CENTER[1] + TOP_RADII[1] * (y / 95 * 2 - 1)
                if ((wx - TOP_CENTER[0]) / TOP_RADII[0]) ** 2 + (
                    (wy - TOP_CENTER[1]) / TOP_RADII[1]
                ) ** 2 > 0.98:
                    continue
                if view == "E":
                    wx, wy = -wy, wx
                sx = round(64 * (wx - wy) + 64)
                sy = round(224 + 32 * (wx + wy) - 78.383666 * TOP_Z)
                if (
                    any(in_paper(sx, sy, poly) for poly in polygons)
                    or ((sx - packet[0]) / packet[2]) ** 2
                    + ((sy - packet[1]) / packet[3]) ** 2
                    < 1
                ):
                    continue
                r, g, b, a = source.getpixel((sx + offset, sy))
                if a >= 240 and g > r * 1.15 and b > r * 1.15 and min(g, b) > 25:
                    field.putpixel((x, y), (r, g, b, 255))
                    known.add((x, y))
                    queue.append((x, y))
        if len(known) < 500:
            raise ValueError("Insufficient clean original tabletop finish")
        while queue:
            x, y = queue.popleft()
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= xx < 128 and 0 <= yy < 96 and (xx, yy) not in known:
                    field.putpixel((xx, yy), field.getpixel((x, y)))
                    known.add((xx, yy))
                    queue.append((xx, yy))
        images[finish] = field
    if p + "newspaper" not in images:
        whole = Image.new("RGBA", (210, 300))
        for idx, gx in [(96, 0), (97, 1)]:
            v, s = art[f"shisan_bar_{idx}"]
            whole.alpha_composite(s, (v[4] + 64 * gx, v[5] + 32 * gx))
        for k, q, size in [
            ("newspaper", (100, 183, 81, 199, 131, 214, 149, 198), (80, 48)),
            ("magazine", (117, 202, 105, 213, 127, 223, 151, 210), (48, 32)),
        ]:
            im = whole.transform(
                size, Image.Transform.QUAD, q, Image.Resampling.BICUBIC
            )
            if im.getchannel("A").getextrema()[0] < 240:
                raise ValueError(f"Table paper {k} crop crosses source alpha")
            im.putalpha(255)
            images[p + k] = im
    if p + "newspaper_E" not in images:
        whole = Image.new("RGBA", (320, 300))
        for idx, gy in [(99, 0), (98, 1)]:
            v, s = art[f"shisan_bar_{idx}"]
            whole.alpha_composite(s, (96 + v[4] - 64 * gy, v[5] + 32 * gy))
        for k, pts, size in [
            ("newspaper_E", [(19, 180), (-8, 203), (20, 212), (46, 188)], (80, 48)),
            ("magazine_E", [(40, 176), (28, 188), (48, 200), (69, 188)], (48, 32)),
        ]:
            q = tuple(c for x, y in pts for c in (x + 96, y))
            im = whole.transform(
                size, Image.Transform.QUAD, q, Image.Resampling.BICUBIC
            )
            if im.getchannel("A").getextrema()[0] < 240:
                raise ValueError(f"Table paper {k} crop crosses source alpha")
            im.putalpha(255)
            images[p + k] = im
    if p + "packet_front" not in images:
        im = art["shisan_bar_99"][1].crop((43, 17, 55, 32)).resize((16, 20))
        assert im.getchannel("A").getextrema()[0] >= 240
        im.putalpha(255)
        images[p + "packet_front"] = im
    return {
        k: p + k
        for k in [
            *colors,
            "frame",
            "teal_S",
            "teal_E",
            "newspaper",
            "magazine",
            "newspaper_E",
            "magazine_E",
            "packet_front",
        ]
    }


def beam(m, a, b, w, k):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    ref = (0, 0, 1) if abs(axis[2]) < 0.8 else (1, 0, 0)
    u = [
        ref[1] * axis[2] - ref[2] * axis[1],
        ref[2] * axis[0] - ref[0] * axis[2],
        ref[0] * axis[1] - ref[1] * axis[0],
    ]
    l = math.sqrt(sum(v * v for v in u))
    u = [v / l for v in u]
    v = [
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    ]
    rows = [
        [
            tuple(p[j] + w / 2 * (s * u[j] + t * v[j]) for j in range(3))
            for s, t in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        for p in (a, b)
    ]
    m.face(rows[0][::-1], k)
    m.face(rows[1], k)
    for i in range(4):
        q = (i + 1) % 4
        m.face(
            [rows[0][i], rows[0][q], rows[1][q], rows[1][i]],
            k,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def top(m, t):
    n = 48
    cx, cy = TOP_CENTER
    rx, ry = TOP_RADII
    bottom = [
        (
            cx + rx * math.cos(i * math.tau / n),
            cy + ry * math.sin(i * math.tau / n),
            TOP_Z - RIM_DEPTH,
        )
        for i in range(n)
    ]
    outer = [(x, y, TOP_Z) for x, y, z in bottom]
    inner = [
        (
            cx + (rx - 0.009) * math.cos(i * math.tau / n),
            cy + (ry - 0.009) * math.sin(i * math.tau / n),
            TOP_Z,
        )
        for i in range(n)
    ]
    m.face(bottom[::-1], t["dark"])
    for i in range(n):
        q = (i + 1) % n
        m.face(
            [bottom[i], bottom[q], outer[q], outer[i]],
            t["metal"],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        m.face([outer[i], outer[q], inner[q], inner[i]], t["edge"])
    m.face(
        inner,
        t["teal"],
        [((x - cx) / (2 * rx) + 0.5, (y - cy) / (2 * ry) + 0.5) for x, y, z in inner],
    )


def projected(px, py, z):
    d = (px - 64) / 64
    s = (py + 78.383666 * z - 224) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def paper(m, quad, key, edge, fold=False):
    a, b, c, d = quad
    if fold:
        e = tuple((a[j] + d[j]) / 2 for j in range(3))
        f = tuple((b[j] + c[j]) / 2 for j in range(3))
        e = (e[0], e[1], e[2] + 0.006)
        f = (f[0], f[1], f[2] + 0.006)
        faces = [
            ([a, b, f, e], [(0, 0), (0, 1), (0.5, 1), (0.5, 0)]),
            ([e, f, c, d], [(0.5, 0), (0.5, 1), (1, 1), (1, 0)]),
        ]
    else:
        faces = [([a, b, c, d], [(0, 0), (0, 1), (1, 1), (1, 0)])]
    for ps, uv in faces:
        # Source quadrilateral order is clockwise viewed from above.
        m.face(ps[::-1], key, uv[::-1])
        m.face([(x, y, z - 0.002) for x, y, z in ps], edge, uv)
    outline = [a, b, f, c, d, e] if fold else quad
    for p, q in zip(outline, outline[1:] + outline[:1]):
        m.face(
            [q, (q[0], q[1], q[2] - 0.002), (p[0], p[1], p[2] - 0.002), p],
            edge,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
        )


def whole(images, art, f):
    t = textures(images, art)
    t["teal"] = t["teal_" + f]
    m = Mesh()
    top(m, t)
    underside = TOP_Z - RIM_DEPTH
    left, right = -0.053, 1.09
    front, rear = 0.29, -0.28
    for x in (left, right):
        for y in (front, rear):
            beam(m, (x, y, 0), (x, y, underside + 0.005), 0.052, t["frame"])
    # Offset the crossed rails slightly to avoid coplanar faces at the weld.
    for a, b, height in ((front, rear, 0.026), (rear, front, 0.032)):
        beam(m, (left, a, height), (right, b, height), 0.032, t["metal"])
        beam(m, (right, a, 0.035), (0.66, a, underside), 0.028, t["metal"])
    if f == "S":
        paper(
            m,
            [
                projected(x, y, TOP_Z + 0.002)
                for x, y in [(117, 202), (105, 213), (127, 223), (151, 210)]
            ],
            t["magazine"],
            t["paper"],
        )
        paper(
            m,
            [
                projected(x, y, TOP_Z + 0.004)
                for x, y in [(100, 183), (81, 199), (131, 214), (149, 198)]
            ],
            t["newspaper"],
            t["paper"],
            True,
        )
    else:

        def ep(x, y, z):
            a, b, c = projected(x, y, z)
            return (b, -a, c)

        paper(
            m,
            [
                ep(x, y, TOP_Z + 0.002)
                for x, y in [(40, 176), (28, 188), (48, 200), (69, 188)]
            ],
            t["magazine_E"],
            t["paper"],
        )
        paper(
            m,
            [
                ep(x, y, TOP_Z + 0.004)
                for x, y in [(19, 180), (-8, 203), (20, 212), (46, 188)]
            ],
            t["newspaper_E"],
            t["paper"],
            True,
        )
    # S exposes the brown gusset. E shows the broad printed face.
    if f == "S":
        x, y, z = projected(104, 228, TOP_Z)
        yaw = -45
    else:
        a, b, z = projected(72, 205, TOP_Z)
        x, y = b, -a
        yaw = 0
    m.add(packet(t).transformed(yaw, x, y, z))
    return m


def packet(t):
    m = Mesh()
    x = z = 0
    xl, xr = -0.047, 0.047
    yl, yr = -0.065, 0.065
    h = 0.125
    m.face([(xl, yl, z), (xr, yl, z), (xr, yr, z), (xl, yr, z)], t["packet_side"])
    m.face(
        [(xr, yl, z), (x, yl, z + h), (x, yr, z + h), (xr, yr, z)],
        t["packet_front"],
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    m.face(
        [(xl, yr, z), (x, yr, z + h), (x, yl, z + h), (xl, yl, z)],
        t["packet_back"],
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    m.face([(xl, yl, z), (x, yl, z + h), (xr, yl, z)], t["packet_side"])
    m.face([(xl, yr, z), (xr, yr, z), (x, yr, z + h)], t["packet_side"])
    for i in range(len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps[::-1], key, uv[::-1])
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Bar table needs original source artwork")
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    m = whole(images, source_art, props["Facing"])
    if props["Facing"] == "E":
        m = m.transformed(90)
        p["_GridCells"] = ((0, 0), (0, 1))
    else:
        p["_GridCells"] = ((0, 0), (1, 0))
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Oval worn teal coffee table with angular metal supports, original open newspaper/magazine and folded red-white tabletop packet",
    )
