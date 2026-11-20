"""HavenFall belt barriers, wire screens and grounded rope layouts."""

from math import hypot

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_barrier_ref_"
K = 78.383666
COLORS = {
    "red": (115, 44, 42),
    "stripe": (204, 189, 53),
    "dark": (42, 43, 39),
    "metal": (64, 63, 61),
    "concrete": (156, 147, 124),
    "wood": (137, 108, 77),
    "wire": (66, 68, 67),
    "sand": (147, 121, 91),
    "rope": (192, 183, 157),
    "lip": (213, 203, 180),
}


def projected(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return (s + d) / 2, (s - d) / 2, z


def barrier_belt(n, values, image):
    m = Mesh()
    origin = (-0.404, -0.404)
    x, y = origin
    if n in (8, 9, 10, 11, 24, 25, 26, 27):
        m.frustum(x, y, 0, 0.144, 0.121, 0.043, PREFIX + "dark", 14)
        m.frustum(x, y, 0.035, 0.080, 0.052, 0.034, PREFIX + "metal", 12)
        m.frustum(x, y, 0.059, 0.051, 0.052, 0.836, PREFIX + "dark", 12)
        m.frustum(x, y, 0.882, 0.054, 0.054, 0.047, PREFIX + "metal", 12)
        m.ellipsoid(x, y, 0.930, 0.054, 0.054, 0.036, PREFIX + "dark", 12, 4)
    if n in (8, 24):
        return m
    right = n in (3, 9, 11, 25, 27, 29)
    left = n in (2, 10, 11, 26, 27, 28)
    yellow = n >= 24
    for along_x in (True, False):
        if not (right if along_x else left):
            continue
        valid = {}
        joined = n in (9, 10, 11, 25, 26, 27)
        right_range = range(74 if joined else 67, 126)
        left_range = range(4, 55 if joined else 62)
        for u in right_range if along_x else left_range:
            u0 = u - values[4]
            if not 0 <= u0 < image.width:
                continue
            hit = []
            for v in range(123, 167):
                v0 = v - values[5]
                if not 0 <= v0 < image.height:
                    continue
                r, g, b, alpha = image.getpixel((u0, v0))
                if alpha >= 96 and (yellow or r >= g * 1.20):
                    hit.append(v)
            if hit:
                valid[u] = (min(hit), max(hit) + 1.0)
        lo, hi = min(valid), max(valid)
        start = lo + 0.2
        end = hi + 0.8
        if n in (9, 10, 11, 25, 26, 27):
            start = 63.3 if along_x else start
            end = 64.7 if not along_x else end

        def at(u):
            left, right = valid[lo], valid[hi]
            weight = (u - lo) / (hi - lo)
            return tuple(l + (r - l) * weight for l, r in zip(left, right))

        def point(u, v):
            if along_x:
                ry = y
                rx = ry + (u - 64) / 64
            else:
                rx = x
                ry = rx - (u - 64) / 64
            return rx, ry, (224 + 32 * (rx + ry) - v) / K

        count = 7 if yellow else 1
        for i in range(count):
            a = start + (end - start) * i / count - 0.13
            b = start + (end - start) * (i + 1) / count + 0.13
            a0, a1 = at(a)
            b0, b1 = at(b)
            front = [point(a, a0), point(b, b0), point(b, b1), point(a, a1)]
            rear = [
                (
                    x - (0.016 if not along_x else 0),
                    y - (0.016 if along_x else 0),
                    z + 0.0005 * i,
                )
                for x, y, z in front
            ]
            color = ("stripe" if i % 2 == 0 else "dark") if yellow else "red"
            m.face(front, PREFIX + color)
            m.face(rear[::-1], PREFIX + color)
            for j in range(4):
                k = (j + 1) % 4
                m.face([front[k], front[j], rear[j], rear[k]], PREFIX + color)
    return m


def concrete_base(mesh, x0, x1, c):
    levels = (
        (0, x0 - 0.057, x1 + 0.057, 0.205),
        (0.095, x0 - 0.062, x1 + 0.062, 0.214),
        (0.377, x0 - 0.032, x1 + 0.033, 0.132),
        (0.474, x0 - 0.024, x1 + 0.024, 0.110),
    )
    rings = [
        [(a, c - w, z), (b, c - w, z), (b, c + w, z), (a, c + w, z)]
        for z, a, b, w in levels
    ]
    mesh.face(rings[0][::-1], PREFIX + "sand")
    for ring, new in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([ring[i], ring[j], new[j], new[i]], PREFIX + "concrete")
    mesh.face(rings[-1], PREFIX + "concrete")


WIRE_PHASES = {
    32: (6.5, 8.36),
    33: (6.26, 8.42),
    34: ((1.22 - 0.512 - 1.48 * 127) % 11.02, (5.98 - 0.512 + 0.48 * 127) % 11.02),
    35: ((7.16 - 0.512 - 1.48 * 127) % 11.02, (2.34 - 0.512 + 0.48 * 127) % 11.02),
    36: (5.89, 8.88),
    38: (2.62, 3.01),
    39: ((3.14 - 0.512 - 1.48 * 127) % 11.02, (8.90 - 0.512 + 0.48 * 127) % 11.02),
}


def screen(
    x0=-0.50, x1=0.526, y=-0.298, height=2.283, wide=False, post_end=True, variant=32
):
    m = Mesh()
    concrete_base(m, x0, x1, y)
    for z, w, c in (
        (0.465, 0.057, "wood"),
        (1.739, 0.044, "wood"),
        (height - 0.032, 0.064, "wood"),
    ):
        m.box(
            x0 - 0.012,
            x1 + 0.012,
            y - 0.048,
            y + 0.058,
            z - w / 2,
            z + w / 2,
            PREFIX + c,
        )
    post, edge = (x1, x0) if variant in (33, 34) else (x0, x1)
    for x in (x0, x1) if post_end else (post,):
        m.box(
            x - 0.043,
            x + 0.039,
            y - 0.058,
            y + 0.062,
            0.384,
            height + 0.029,
            PREFIX + "wood",
        )
        m.box(
            x - 0.050, x + 0.048, y - 0.063, y + 0.069, 0.453, 0.498, PREFIX + "metal"
        )
        m.box(
            x - 0.046,
            x + 0.044,
            y - 0.061,
            y + 0.065,
            height - 0.015,
            height + 0.027,
            PREFIX + "metal",
        )
    if wide:
        inset = post + 0.060 if post < edge else post - 0.060
        m.box(
            inset - 0.017,
            inset + 0.017,
            y - 0.036,
            y + 0.031,
            0.466,
            height - 0.015,
            PREFIX + "metal",
        )
    if variant in (38, 39):
        x = post + 0.131
        m.box(
            x - 0.024,
            x + 0.019,
            y - 0.027,
            y + 0.067,
            0.416,
            height - 0.038,
            PREFIX + "wood",
        )
        m.box(
            x - 0.033,
            x + 0.028,
            y - 0.030,
            y + 0.091,
            height - 0.053,
            height + 0.012,
            PREFIX + "metal",
        )
    if not post_end:
        m.segment(
            (edge, y, 0.461), (edge, y, height - 0.013), 0.012, PREFIX + "wire", 6
        )
    low, high = 0.449, height - 0.036
    for handed, screen_slope, phase in zip(
        (-1, 1), (1.48, -0.48), WIRE_PHASES[variant]
    ):
        metal_y = y - 0.008 * handed
        slope = (32 - 64 * screen_slope) / K
        step = 11.02 / K
        base = (224 + 32 * metal_y - screen_slope * (64 - 64 * metal_y) - phase) / K
        for i in range(-35, 30):
            intercept = base + i * step
            xa = max(
                x0, min(x1, min((low - intercept) / slope, (high - intercept) / slope))
            )
            xb = max(
                x0, min(x1, max((low - intercept) / slope, (high - intercept) / slope))
            )
            if xb - xa < 0.009:
                continue
            p = (xa, metal_y, intercept + slope * xa)
            q = (xb, metal_y, intercept + slope * xb)
            m.segment(p, q, 0.0107 if handed > 0 else 0.0104, PREFIX + "wire", 6)
    return m


def mirrored(mesh):
    out = Mesh()
    for ps, k, uv in mesh.faces:
        out.face([(y, x, z) for x, y, z in reversed(ps)], k, uv[::-1])
    return out


def corner():
    y = -0.293
    a = screen(y, 0.54, y, height=2.289, variant=36)
    b = screen(y, 0.545, y, height=2.306, variant=36)
    # Shift the secondary rail a few millimetres into the corner post's timber.
    a.add(mirrored(b).transformed(dx=0.012))
    return a


def pillar():
    m = Mesh()
    concrete_base(m, -0.511, -0.300, -0.430)
    positions = ((-0.496, -0.329), (-0.421, -0.414), (-0.318, -0.490))
    for i, (x, y) in enumerate(positions):
        h = 2.258 + i * 0.019
        m.box(x - 0.036, x + 0.032, y - 0.034, y + 0.032, 0.420, h, PREFIX + "wood")
        m.box(
            x - 0.041,
            x + 0.039,
            y - 0.039,
            y + 0.038,
            h - 0.014,
            h + 0.026,
            PREFIX + "metal",
        )
        m.box(
            x - 0.041, x + 0.038, y - 0.042, y + 0.037, 0.448, 0.494, PREFIX + "metal"
        )
    for z in (1.19, 1.864):
        for (x, y), (a, b) in zip(positions, positions[1:]):
            m.segment((x, y, z), (a, b, z + 0.008), 0.017, PREFIX + "metal", 7)
    return m


ROPE_PATHS = {
    30: [
        [
            [82, 219],
            [82, 218],
            [74, 218],
            [74, 219],
            [70, 219],
            [69, 220],
            [61, 221],
            [60, 222],
            [56, 222],
            [55, 223],
            [51, 223],
            [50, 224],
            [39, 224],
            [39, 216],
            [42, 213],
            [49, 213],
            [50, 212],
            [61, 212],
            [61, 211],
            [74, 211],
            [75, 210],
            [81, 210],
            [82, 209],
            [85, 209],
            [89, 207],
            [91, 208],
            [96, 208],
        ],
        [[82, 219], [84, 219]],
        [[82, 219], [82, 221], [83, 221]],
        [[83, 221], [84, 221], [84, 219]],
        [
            [83, 221],
            [83, 222],
            [81, 224],
            [61, 233],
            [61, 234],
            [60, 234],
            [58, 236],
            [57, 238],
            [57, 242],
            [63, 243],
            [64, 244],
            [65, 243],
            [69, 242],
            [69, 241],
            [70, 241],
            [71, 239],
            [75, 237],
            [75, 236],
            [79, 234],
            [79, 233],
            [82, 232],
            [82, 231],
            [91, 226],
            [96, 225],
            [102, 222],
            [105, 222],
            [106, 221],
            [109, 221],
            [110, 220],
            [113, 220],
            [115, 219],
        ],
        [[84, 219], [86, 219], [87, 218], [89, 218], [89, 217], [91, 217]],
    ],
    31: [
        [
            [27, 237],
            [31, 237],
            [32, 238],
            [38, 238],
            [39, 237],
            [41, 237],
            [41, 236],
            [45, 234],
            [45, 233],
            [46, 233],
            [46, 232],
            [48, 230],
            [48, 226],
            [49, 225],
            [48, 223],
            [46, 223],
        ],
        [
            [46, 218],
            [47, 217],
            [50, 217],
            [52, 216],
            [52, 215],
            [53, 215],
            [52, 213],
            [52, 208],
            [53, 206],
            [54, 206],
            [54, 205],
            [56, 203],
            [57, 203],
            [57, 202],
            [61, 201],
            [62, 200],
            [68, 200],
            [73, 206],
            [73, 210],
            [74, 211],
            [74, 213],
            [73, 215],
            [69, 217],
            [67, 220],
            [68, 222],
            [69, 222],
            [69, 223],
            [79, 223],
            [80, 222],
            [84, 222],
            [85, 221],
            [87, 221],
            [87, 220],
            [88, 220],
            [88, 214],
            [90, 212],
            [94, 212],
            [96, 214],
            [97, 214],
            [97, 227],
            [96, 227],
            [95, 229],
            [93, 229],
            [92, 230],
            [88, 230],
            [87, 231],
            [80, 231],
            [79, 232],
            [66, 232],
            [64, 233],
            [61, 236],
            [61, 237],
            [60, 237],
            [56, 248],
            [55, 248],
            [55, 249],
            [53, 249],
        ],
        [[46, 218], [46, 223]],
        [
            [46, 218],
            [43, 218],
            [42, 217],
            [21, 217],
            [19, 218],
            [16, 222],
            [16, 226],
            [18, 226],
            [19, 227],
            [22, 227],
            [23, 226],
            [31, 226],
            [31, 225],
            [36, 225],
            [37, 224],
            [46, 223],
        ],
    ],
}


def rope(n):
    m = Mesh()
    r = 0.031
    for path in ROPE_PATHS[n]:
        pts = [projected(u + 0.5, v + 0.5, 0.025) for u, v in path]
        for index, (p, q) in enumerate(zip(pts, pts[1:])):
            dx, dy = q[0] - p[0], q[1] - p[1]
            length = hypot(dx, dy)
            sx, sy = (-dy / length, dx / length)
            profile = [
                (-0.56, 0),
                (0.56, 0),
                (1, 0.018),
                (0.81, 0.033),
                (0.36, 0.044),
                (-0.36, 0.044),
                (-0.81, 0.033),
                (-1, 0.018),
            ]

            def at(point, advance):
                return [
                    (
                        point[0] + advance * dx / length + sx * d * r,
                        point[1] + advance * dy / length + sy * d * r,
                        z,
                    )
                    for d, z in profile
                ]

            a, b = (
                at(p, -(0.008 + 0.0001 * (index % 3))),
                at(q, 0.011 + 0.0001 * (index % 3)),
            )
            m.face(a[::-1], PREFIX + "rope")
            m.face(b, PREFIX + "rope")
            for j in range(len(a)):
                k = (j + 1) % len(a)
                m.face([a[j], a[k], b[k], b[j]], PREFIX + "rope")
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-fences-01_"):
        return None
    number = int(name.rsplit("_", 1)[1])
    if number in (16, 17, 18):
        return None
    for key, rgb in COLORS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if number in (2, 3, 8, 9, 10, 11, 24, 25, 26, 27, 28, 29):
        m = barrier_belt(number, values, image)
        desc = "Finite crowd-control barrier with its source-visible post, connector belt and striped or red finish"
    elif number in (30, 31):
        m = rope(number)
        desc = "Grounded tubular rope in its source-traced loop and bend layout"
    elif number == 36:
        m = corner()
        desc = (
            "Ruined corner wire screen with two open mesh wings and a concrete footing"
        )
    elif number == 37:
        m = pillar()
        desc = "Weathered vertical fence pillar assembly with layered anchors and a concrete footing"
    elif 32 <= number <= 39:
        m = screen(wide=number in (32, 34, 38, 39), post_end=False, variant=number)
        if number in (34, 35, 39):
            m = mirrored(m).transformed(dy=0.016)
        desc = "Rust-toned security screen with real open diamond wire, reinforced timber posts and a weathered concrete footing"
    else:
        return None
    paint_observed_faces(m, name, values, image, images)
    return m, desc
