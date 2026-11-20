"""Two-station reception writing desk with paneled privacy screen and original papers."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

P = "reception_room_large_table1_"
NAMES = {f"shisan_rpd5_{i}" for i in range(36, 42)}
GROUPS = {
    "S": ("shisan_rpd5_36", "shisan_rpd5_37"),
    "E": ("shisan_rpd5_39", "shisan_rpd5_38"),
    "N": ("shisan_rpd5_40", "shisan_rpd5_41"),
}
ANGLE = {"S": 0, "E": 270, "N": 180}
K = 78.383666
HEIGHT = 1.785
PY = -0.5
FRONT = 0.56
BACK = 0.76
SHIFT = {"S": (0.0546875, 0.0703125), "E": (0.0625, 0.03125), "N": (0.0625, -0.0625)}


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, s):
    return tuple(x * s for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    return mul(a, 1 / math.sqrt(dot(a, a)))


def pose(p, facing):
    a = math.radians(ANGLE[facing])
    x, y, z = p
    x = -0.5 + (x + 0.5) * 0.921875
    dx, dy = SHIFT[facing]
    return (
        x * math.cos(a) - y * math.sin(a) + (0.875 if facing == "N" else 0) + dx,
        x * math.sin(a) + y * math.cos(a) + (0.875 if facing == "E" else 0) + dy,
        z,
    )


def project(p):
    x, y, z = p
    return 160 + 64 * (x - y), 256 + 32 * (x + y) - K * z


PAPER_OUTLINES = [
    [
        [-0.167098, -0.060294],
        [-0.125986, -0.194268],
        [-0.100895, -0.202388],
        [-0.004271, -0.222687],
        [0.131322, -0.222687],
        [0.14013, -0.214568],
        [0.099018, -0.080593],
        [0.073928, -0.072473],
        [-0.022697, -0.052174],
        [-0.15829, -0.052174],
    ],
    [
        [0.243419, -0.072473],
        [0.254631, -0.109012],
        [0.293339, -0.198328],
        [0.330975, -0.210508],
        [0.466568, -0.210508],
        [0.475376, -0.202388],
        [0.449213, -0.117131],
        [0.421718, -0.064353],
        [0.409173, -0.060294],
        [0.27358, -0.060294],
        [0.252227, -0.064353],
    ],
    [
        [0.883749, -0.060294],
        [0.924861, -0.194268],
        [0.949952, -0.202388],
        [1.046577, -0.222687],
        [1.18217, -0.222687],
        [1.190978, -0.214568],
        [1.153603, -0.092772],
        [1.13732, -0.076533],
        [1.124775, -0.072473],
        [1.02815, -0.052174],
        [0.892557, -0.052174],
    ],
    [
        [1.294267, -0.072473],
        [1.316691, -0.14555],
        [1.344186, -0.198328],
        [1.381822, -0.210508],
        [1.517415, -0.210508],
        [1.526223, -0.202388],
        [1.511273, -0.15367],
        [1.472566, -0.064353],
        [1.460021, -0.060294],
        [1.324427, -0.060294],
        [1.303074, -0.064353],
    ],
]

PAPER_OUTLINES_E = [
    [
        [-0.263845, -0.194268],
        [-0.190978, -0.214568],
        [-0.169625, -0.218627],
        [-0.034031, -0.218627],
        [-0.008941, -0.210508],
        [0.032171, -0.076533],
        [0.023363, -0.068413],
        [-0.049503, -0.048114],
        [-0.185097, -0.048114],
        [-0.210187, -0.056234],
        [-0.233945, -0.096832],
    ],
    [
        [0.142935, -0.194268],
        [0.151743, -0.202388],
        [0.173096, -0.206448],
        [0.308689, -0.206448],
        [0.321234, -0.202388],
        [0.344992, -0.16179],
        [0.374892, -0.064353],
        [0.366084, -0.056234],
        [0.196592, -0.056234],
    ],
    [
        [0.787003, -0.194268],
        [0.85987, -0.214568],
        [0.881223, -0.218627],
        [1.016816, -0.218627],
        [1.029361, -0.214568],
        [1.049382, -0.186149],
        [1.083019, -0.076533],
        [1.074211, -0.068413],
        [1.001344, -0.048114],
        [0.865751, -0.048114],
        [0.84066, -0.056234],
        [0.824378, -0.072473],
    ],
    [
        [1.193783, -0.194268],
        [1.20259, -0.202388],
        [1.223943, -0.206448],
        [1.359537, -0.206448],
        [1.372082, -0.202388],
        [1.407052, -0.125251],
        [1.425739, -0.064353],
        [1.416931, -0.056234],
        [1.24744, -0.056234],
        [1.21247, -0.133371],
    ],
]


def pose_part(p, facing, key):
    return pose(p, facing)


def texture_key(key, facing):
    return ("E_" if facing == "E" else "S_") + key if key.startswith("paper") else key


def build(facing="S"):
    m = Mesh()
    surfaces = {}
    parts = {}
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]

    def face(ps, key):
        if len(ps) == 4:
            m.face(ps, key, uv)
            surfaces[key] = ps
        else:
            x0 = min(p[0] for p in ps)
            x1 = max(p[0] for p in ps)
            y0 = min(p[1] for p in ps)
            y1 = max(p[1] for p in ps)
            m.face(
                ps,
                key,
                [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in ps],
            )
            z = lambda y: (
                FRONT
                + (BACK - FRONT) * (-0.035 - y) / 0.265
                - 0.0003
                + (0.0012 if key.endswith("_top") else 0)
            )
            surfaces[key] = [
                (x0, y0, z(y0)),
                (x1, y0, z(y0)),
                (x1, y1, z(y1)),
                (x0, y1, z(y1)),
            ]

    def solid(points, key):
        # Lower and upper four-corner rings share the same perimeter order.
        count = len(points) // 2
        lo, hi = points[:count], points[count:]
        face(lo[::-1], key + "_bottom")
        face(hi, key + "_top")
        for i in range(count):
            side = ("ny", "px", "py", "nx")[i] if count == 4 else "edge" + str(i)
            j = (i + 1) % count
            face([lo[i], lo[j], hi[j], hi[i]], key + "_" + side)
        parts[key] = points

    def box(x0, x1, y0, y1, z0, z1, key):
        solid(
            [
                (x0, y0, z0),
                (x1, y0, z0),
                (x1, y1, z0),
                (x0, y1, z0),
                (x0, y0, z1),
                (x1, y0, z1),
                (x1, y1, z1),
                (x0, y1, z1),
            ],
            key,
        )

    def beam(a, b, w, d, key):
        axis = unit(sub(b, a))
        u = (
            unit(cross(axis, (0, 1, 0)))
            if abs(axis[1]) < 0.95
            else unit(cross(axis, (1, 0, 0)))
        )
        v = cross(axis, u)
        lo = [
            add(a, add(mul(u, s * w / 2), mul(v, t * d / 2)))
            for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        lo = [(p[0], p[1], 0) for p in lo] if a[2] == 0 else lo
        hi = [
            add(b, add(mul(u, s * w / 2), mul(v, t * d / 2)))
            for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        solid(lo + hi, key)

    for i, x in enumerate((-0.5, 0.5, 1.5)):
        key = "post" + str(i)
        box(x - 0.036, x + 0.036, PY - 0.04, PY + 0.04, 0.018, HEIGHT - 0.075, key)
        box(x - 0.055, x + 0.055, PY - 0.055, PY + 0.055, 0, 0.06, key + "base")
        box(
            x - 0.06,
            x + 0.06,
            PY - 0.06,
            PY + 0.06,
            HEIGHT - 0.085,
            HEIGHT - 0.035,
            key + "neck",
        )
        box(
            x - 0.0625,
            x + 0.0625,
            PY - 0.0625,
            PY + 0.0625,
            HEIGHT - 0.036,
            HEIGHT,
            key + "cap",
        )
    for i in range(2):
        a = i - 0.5
        b = i + 0.5
        box(a + 0.035, b - 0.035, PY - 0.02, PY + 0.02, 0.17, 1.255, "panel" + str(i))
        box(
            a + 0.03,
            b - 0.03,
            PY - 0.045,
            PY + 0.045,
            0.15,
            0.205,
            "lowerrail" + str(i),
        )
        box(a + 0.03, b - 0.03, PY - 0.045, PY + 0.045, 1.19, 1.26, "midrail" + str(i))
        box(a + 0.03, b - 0.03, PY - 0.045, PY + 0.045, 1.645, 1.72, "toprail" + str(i))
        box(i - 0.014, i + 0.014, PY - 0.027, PY + 0.027, 0.20, 1.20, "stile" + str(i))
        for j in range(3):
            x0 = a + 0.045 + j * 0.30333 + 0.008
            x1 = x0 + 0.28733
            box(x0, x1, PY - 0.016, PY + 0.016, 1.25, 1.67, "upperinfill" + str((i, j)))
        for j in (-1, 1):
            box(
                i + j * 0.155 - 0.012,
                i + j * 0.155 + 0.012,
                PY - 0.033,
                PY + 0.033,
                1.245,
                1.68,
                "mullion" + str((i, j)),
            )
        # A sloped finite deck, flat rear ledge, and raised rear lip.
        xs = (a + 0.008, b - 0.008)
        ys = (-0.30, -0.035)
        z = lambda y: FRONT + (BACK - FRONT) * (-0.035 - y) / 0.265
        lo = [
            (xs[0], ys[0], z(ys[0]) - 0.042),
            (xs[1], ys[0], z(ys[0]) - 0.042),
            (xs[1], ys[1], z(ys[1]) - 0.042),
            (xs[0], ys[1], z(ys[1]) - 0.042),
        ]
        hi = [(x, y, zz + 0.042) for x, y, zz in lo]
        solid(lo + hi, "deck" + str(i))
        box(
            a + 0.012,
            b - 0.012,
            -0.465,
            -0.295,
            BACK - 0.045,
            BACK + 0.015,
            "ledge" + str(i),
        )
        box(
            a + 0.005,
            b - 0.005,
            -0.47,
            -0.435,
            BACK - 0.01,
            BACK + 0.085,
            "lip" + str(i),
        )
        box(
            a + 0.003,
            b - 0.003,
            -0.06,
            -0.025,
            FRONT - 0.07,
            FRONT + 0.006,
            "frontedge" + str(i),
        )
        for side, xx in enumerate((a + 0.055, b - 0.055)):
            fx, fy = (
                (-0.4915, -0.0703),
                (0.4661, -0.0781),
                (0.5424, -0.08594),
                (1.5, -0.09375),
            )[i * 2 + side]
            beam(
                (fx, fy, 0),
                (xx, -0.045, FRONT + 0.025),
                0.035,
                0.035,
                "frontleg" + str((i, side)),
            )
            beam(
                (xx, -0.395, 0),
                (xx, -0.36, BACK - 0.02),
                0.035,
                0.035,
                "rearleg" + str((i, side)),
            )
            t = 0.19 / (FRONT + 0.025)
            r = 0.19 / (BACK - 0.02)
            beam(
                (xx, -0.395 + 0.035 * r, 0.19),
                (fx + (xx - fx) * t, fy + (-0.045 - fy) * t, 0.19),
                0.023,
                0.023,
                "brace" + str((i, side)),
            )
        for j in range(2):
            ps = (PAPER_OUTLINES_E if facing == "E" else PAPER_OUTLINES)[i * 2 + j]
            low = [(x, y, z(y) - 0.0003) for x, y in ps]
            solid(
                low + [(x, y, zz + 0.0012) for x, y, zz in low], "paper" + str((i, j))
            )
        for j, xx in enumerate((i - 0.20 + 0.05 * i, i + 0.41 + 0.05 * i)):
            box(
                xx - 0.015,
                xx + 0.015,
                -0.345,
                -0.315,
                BACK + 0.011,
                BACK + 0.040,
                "brass" + str((i, j)),
            )
            box(
                xx - 0.006,
                xx + 0.006,
                -0.34,
                -0.32,
                BACK + 0.035,
                BACK + 0.058,
                "pin" + str((i, j)),
            )
        xx = i - 0.257 + 0.05 * i
        box(
            xx - 0.02,
            xx + 0.02,
            -0.05,
            -0.02,
            FRONT + 0.003,
            FRONT + 0.009,
            "clip" + str(i),
        )
    # Rear notices are original printed paper, never extra floating source-image panels.
    for j, (x, z, w, h) in enumerate(
        (
            (1.145, 1.008, 0.17, 0.17),
            (0.803, 1.042, 0.22, 0.23),
            (0.314, 1.022, 0.19, 0.20),
            (-0.168, 0.950, 0.21, 0.24),
        )
    ):
        box(
            x - w / 2,
            x + w / 2,
            PY - 0.023,
            PY - 0.0195,
            z - h / 2,
            z + h / 2,
            "notice" + str(j),
        )
    return m, surfaces, parts


def owner_map(mesh):
    depth = [-1e9] * (320 * 352)
    owners = [None] * (320 * 352)
    cam = (0.612372, 0.612372, 0.5)
    for ps, key, uv in mesh.faces:
        if dot(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])), cam) <= 0:
            continue
        q = [project(p) for p in ps]
        dd = [dot(p, cam) for p in ps]
        for j in range(1, len(ps) - 1):
            (ax, ay), (bx, by), (cx, cy) = [q[k] for k in (0, j, j + 1)]
            den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(den) < 1e-12:
                continue
            for y in range(
                max(0, math.floor(min(ay, by, cy))),
                min(352, math.ceil(max(ay, by, cy)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(ax, bx, cx))),
                    min(320, math.ceil(max(ax, bx, cx)) + 1),
                ):
                    dx, dy = x + 0.5 - ax, y + 0.5 - ay
                    v = (dx * (cy - ay) - dy * (cx - ax)) / den
                    w = ((bx - ax) * dy - (by - ay) * dx) / den
                    u = 1 - v - w
                    if min(u, v, w) < -1e-9:
                        continue
                    z = u * dd[0] + v * dd[j] + w * dd[j + 1]
                    idx = y * 320 + x
                    if z > depth[idx]:
                        depth[idx] = z
                        owners[idx] = key
    return owners


def point(ps, u, v):
    if v <= u:
        return add(add(mul(ps[0], 1 - u), mul(ps[1], u - v)), mul(ps[2], v))
    return add(add(mul(ps[0], 1 - v), mul(ps[2], u)), mul(ps[3], v - u))


def prepare(images, art):
    marker = P + "ready"
    if marker in images:
        return
    base, surfaces, parts = build()
    fields = {}
    fallback = []
    for facing, names in GROUPS.items():
        base, surfaces, parts = build(facing)
        for key in surfaces:
            fields.setdefault(texture_key(key, facing), [(16, 16), {}])
        src = Image.new("RGBA", (320, 352))
        world = Mesh()
        for n in names:
            v, im = art[n]
            gx, gy = map(
                int,
                {
                    "shisan_rpd5_36": "0,0",
                    "shisan_rpd5_37": "1,0",
                    "shisan_rpd5_38": "0,1",
                    "shisan_rpd5_39": "0,0",
                    "shisan_rpd5_40": "0,0",
                    "shisan_rpd5_41": "1,0",
                }[n].split(","),
            )
            src.alpha_composite(
                im, (96 + 64 * (gx - gy) + v[4], 32 + 32 * (gx + gy) + v[5])
            )
        for ps, key, uv in base.faces:
            world.face([pose_part(p, facing, key) for p in ps], key, uv)
        owners = owner_map(world)
        for key, ps in surfaces.items():
            n = unit(
                cross(
                    sub(pose_part(ps[1], facing, key), pose_part(ps[0], facing, key)),
                    sub(pose_part(ps[2], facing, key), pose_part(ps[0], facing, key)),
                )
            )
            shade = 0.65 + 0.35 * max(0, dot(n, (0.3, 0.4, 0.8660254)))
            if dot(n, (0.612372, 0.612372, 0.5)) <= 0:
                continue
            size = (
                (32, 24)
                if "paper" in key
                else (
                    (24, 32)
                    if "notice" in key
                    else (
                        max(4, min(64, math.ceil(math.dist(ps[0], ps[1]) * 60))),
                        max(4, min(96, math.ceil(math.dist(ps[0], ps[3]) * 60))),
                    )
                )
            )
            ww, hh = size
            entry = fields[texture_key(key, facing)]
            entry[0] = size
            known = entry[1]
            for y in range(hh):
                for x in range(ww):
                    sx, sy = project(
                        pose_part(point(ps, x / (ww - 1), y / (hh - 1)), facing, key)
                    )
                    ix, iy = math.floor(sx), math.floor(sy)
                    if (
                        not (0 <= ix < 320 and 0 <= iy < 352)
                        or owners[iy * 320 + ix] != key
                    ):
                        continue
                    r, g, b, a = src.getpixel((ix, iy))
                    if a < 180:
                        continue
                    if "notice" in key and not (r <= g * 1.25 + 8):
                        continue
                    if "paper" in key and not (abs(r - g) < 30 and abs(g - b) < 30):
                        continue
                    if not any(
                        t in key
                        for t in (
                            "notice",
                            "paper",
                            "brass",
                            "pin",
                            "clip",
                            "upperinfill",
                            "midrail",
                            "mullion",
                        )
                    ) and not (r > g * 1.12 and r > b * 1.3):
                        continue
                    c = tuple(min(255, round(v / shade)) for v in (r, g, b)) + (255,)
                    known[(x, y)] = c
                    if key.startswith("panel"):
                        fallback.append(c)
    if not fallback:
        raise ValueError("No original wood surface samples")
    for key in surfaces:
        if key.startswith("paper"):
            for facing in ("S", "E"):
                fields.setdefault(texture_key(key, facing), [(16, 16), {}])
    for key in sorted(set(surfaces) | set(fields)):
        if key.startswith("paper"):
            continue
        size, known = fields.get(key, [(16, 16), {}])
        ww, hh = size
        im = Image.new("RGBA", size)
        queue = deque(known)
        seen = set(known)
        for q, c in known.items():
            im.putpixel(q, c)
        if not known:
            ownpart = [
                c
                for k, (_, sample) in fields.items()
                if k.rsplit("_", 1)[0] == key.rsplit("_", 1)[0]
                for c in sample.values()
            ]
            pool = ownpart or fallback
            im = Image.new("RGBA", (1, 1), pool[len(pool) // 2])
        while queue:
            x, y = queue.popleft()
            c = im.getpixel((x, y))
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= q[0] < ww and 0 <= q[1] < hh and q not in seen:
                    im.putpixel(q, c)
                    queue.append(q)
                    seen.add(q)
        images[P + key] = im
    images[marker] = Image.new("RGBA", (1, 1), fallback[0])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("All original table facings are required")
    prepare(images, source_art)
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    base, surfaces, parts = build(facing)
    local = Mesh()
    for ps, key, uv in base.faces:
        local.face(
            [sub(pose_part(p, facing, key), (gx, gy, 0)) for p in ps],
            P + texture_key(key, facing),
            uv,
        )
    cells = ((0, 0), (0, 1)) if facing == "E" else ((0, 0), (1, 0))
    out = partition(local, dict(props, _GridCells=cells))
    return (
        out,
        "Whole paneled wooden privacy screen and two finite sloped writing desks, attached legs/braces/ledges, original papers and rear notices; exclusive original grid ownership",
    )
