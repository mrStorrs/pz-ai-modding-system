"""Source-shaped three-section walnut bookcase, with facing-specific observed contents."""

from collections import deque
import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = tuple("shisan_rpd4_" + str(i) for i in (24, 25, 26, 27, 28, 29, 32, 33, 34))
P = "directors_office_bookcase1_"
K = 78.383666
CAM = (0.612372436, 0.612372436, 0.5)
COLORS = {
    "wood": (110, 37, 12),
    "dark": (37, 19, 11),
    "metal": (162, 150, 113),
    "paper": (217, 213, 190),
    "cardboard": (181, 154, 91),
    "box": (189, 179, 143),
    "orange": (153, 83, 29),
    "silver": (157, 163, 153),
    "red": (101, 29, 13),
    "green": (87, 104, 76),
    "book": (61, 50, 34),
    "bookspine": (85, 71, 47),
    "leather": (78, 31, 12),
    "strap": (58, 25, 14),
    "baghandle": (52, 43, 33),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][k] - ps[0][k] for k in range(3)]
    b = [ps[2][k] - ps[0][k] for k in range(3)]
    n = [
        a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
        for k in range(3)
    ]
    r = math.sqrt(dot(n, n))
    return tuple(v / r for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, k, _ = m.faces[i]
        axes = [
            j for j in range(3) if max(p[j] for p in ps) - min(p[j] for p in ps) > 1e-8
        ]
        u = axes[0]
        v = axes[1]
        lo = [min(p[j] for p in ps) for j in range(3)]
        hi = [max(p[j] for p in ps) for j in range(3)]
        m.faces[i] = (
            ps,
            k,
            [
                ((p[u] - lo[u]) / (hi[u] - lo[u]), 1 - (p[v] - lo[v]) / (hi[v] - lo[v]))
                for p in ps
            ],
        )


def lathe(m, x, y, profile, key, n=10):
    rows = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            h = (i + 1) % n
            m.face(
                [a[i], a[h], b[h], b[i]],
                key,
                [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)],
            )


def tube(m, path, r, key, n=6):
    rows = []
    for i, point in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(len(path) - 1, i + 1)]
        axis = [b[k] - a[k] for k in range(3)]
        mag = math.sqrt(dot(axis, axis))
        axis = [v / mag for v in axis]
        fixed = min(
            range(3), key=lambda k: max(p[k] for p in path) - min(p[k] for p in path)
        )
        ref = tuple(1 if k == fixed else 0 for k in range(3))
        u = [
            axis[(k + 1) % 3] * ref[(k + 2) % 3] - axis[(k + 2) % 3] * ref[(k + 1) % 3]
            for k in range(3)
        ]
        mag = math.sqrt(dot(u, u))
        u = [v / mag for v in u]
        v = [
            axis[(k + 1) % 3] * u[(k + 2) % 3] - axis[(k + 2) % 3] * u[(k + 1) % 3]
            for k in range(3)
        ]
        rows.append(
            [
                tuple(
                    point[k]
                    + r
                    * (
                        u[k] * math.cos(j * math.tau / n)
                        + v[k] * math.sin(j * math.tau / n)
                    )
                    for k in range(3)
                )
                for j in range(n)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for j in range(n):
            h = (j + 1) % n
            m.face([a[j], a[h], b[h], b[j]], key)


def pull(m, x, z):
    for xx in (x - 0.055, x + 0.055):
        box(m, xx - 0.012, xx + 0.012, 0.175, 0.205, z - 0.015, z + 0.015, "metal")
    tube(
        m,
        [
            (x - 0.055, 0.20, z),
            (x - 0.045, 0.232, z - 0.027),
            (x + 0.045, 0.232, z - 0.027),
            (x + 0.055, 0.20, z),
        ],
        0.008,
        "metal",
    )


def panel(m, x0, x1, z0, z1, front=True):
    y0, y1 = (0.115, 0.181) if front else (-0.654, -0.61)
    box(m, x0, x1, y0, y1, z0, z1, "wood")
    th = 0.045
    # Separate raised frame and inset field preserve real depth without photo-only ornament.
    fy0, fy1 = (0.179, 0.195) if front else (-0.668, -0.652)
    frame = Mesh()
    ring(
        frame,
        x0 + 0.012,
        x1 - 0.012,
        z0 + 0.012,
        z1 - 0.012,
        -fy1,
        -fy0,
        th - 0.012,
        "wood",
    )
    for ps, k, uv in frame.faces:
        m.face([(x, -ydepth, z) for x, z, ydepth in ps], k, uv)


def paper_stack(m, x0, x1, z, levels=4):
    for j in range(levels):
        a = x0 + 0.007 * (j % 2)
        box(
            m,
            a,
            x1 - 0.005 * (j % 3),
            -0.31 + 0.001 * j,
            0.105 - 0.001 * j,
            z + j * 0.025 - 0.002,
            z + j * 0.025 + 0.024,
            "paper" if j % 2 else "box",
        )


def folders(m, x0, x1, z):
    for j in range(2):
        a = x0 + (x1 - x0) * j / 2
        b = x0 + (x1 - x0) * (j + 1) / 2 - 0.012
        part = Mesh()
        box(part, a, b, -0.10, 0.107, z - 0.002, z + 0.205, "paper")
        for ps, k, uv in part.faces:
            m.face(
                [
                    (x + (0.02 if j else -0.02) * (zz - z) / 0.205, y, zz)
                    for x, y, zz in ps
                ],
                k,
                uv,
            )


def books(m, x0, x1, z, height=0.16):
    n = max(2, round((x1 - x0) / 0.047))
    for j in range(n):
        xa = x0 + (x1 - x0) * j / n
        xb = x0 + (x1 - x0) * (j + 1) / n - 0.006
        h = height * (0.83 + 0.17 * ((j * 7) % 5) / 4)
        key = ["book", "paper", "red", "dark", "box"][j % 5]
        box(m, xa, xb, -0.35, 0.103, z - 0.002, z + h, "book")
        box(
            m,
            xa + 0.001,
            xb - 0.001,
            0.102,
            0.110,
            z + 0.002,
            z + h - 0.002,
            "bookspine",
        )


def cabinet(f):
    m = Mesh()
    x0, x1 = -0.44, 2.44
    for x in (-0.27, 2.27):
        for y in (-0.56, 0.09):
            lathe(
                m,
                x,
                y,
                [
                    (0.065, 0),
                    (0.073, 0.026),
                    (0.067, 0.060),
                    (0.052, 0.088),
                    (0.056, 0.17),
                ],
                "wood",
                10,
            )
    for za, zb, inset in [
        (0.15, 0.18, 0.045),
        (0.18, 0.22, 0),
        (0.22, 0.245, 0.035),
        (0.95, 0.985, 0.025),
        (0.985, 1.015, 0),
        (1.015, 1.035, 0.045),
        (1.864, 1.90, 0.10),
        (1.90, 1.925, 0.065),
        (1.925, 1.96, 0),
    ]:
        box(
            m,
            x0 + inset,
            x1 - inset,
            -0.75 + inset,
            0.28 - inset,
            za - 0.002,
            zb,
            "wood",
        )
    # One closed lower carcass; thin upper back leaves genuine empty shelving bays.
    box(m, -0.31, 2.31, -0.65, 0.12, 0.235, 0.963, "wood")
    box(m, -0.30, 2.30, -0.649, -0.585, 1.027, 1.903, "wood")
    for xa, xb in [(-0.31, -0.23), (2.23, 2.31), (0.32, 0.395), (1.605, 1.68)]:
        box(m, xa, xb, -0.64, 0.175, 1.025, 1.905, "wood")
    for xa, xb in [(-0.25, 0.34), (1.66, 2.25)]:
        for z in (1.03, 1.30, 1.57, 1.84):
            box(m, xa, xb, -0.635, 0.165, z - 0.025, z, "wood")
    for xa, xb in [(0.397, 0.994), (1.006, 1.603)]:
        panel(m, xa, xb, 1.042, 1.875)
        panel(m, xa, xb, 0.267, 0.932)
        for z in (0.60, 1.46):
            hx = xb - 0.055 if xa < 1 else xa + 0.055
            box(m, hx - 0.008, hx + 0.008, 0.177, 0.207, z - 0.045, z + 0.045, "metal")
    for xa, xb in [(-0.274, 0.32), (1.68, 2.274)]:
        for z in (0.275, 0.493, 0.711):
            panel(m, xa, xb, z, z + 0.207)
            pull(m, (xa + xb) / 2, z + 0.145)
    # Observed paneled rear, continued in the unobserved portions with no invented fixtures.
    for xa, xb in [(-0.26, 0.94), (0.99, 2.26)]:
        panel(m, xa, xb, 0.28, 0.92, False)
        panel(m, xa, xb, 1.055, 1.87, False)
    for xa in (-0.305, 0.954, 2.245):
        box(m, xa, xa + 0.06, -0.68, -0.635, 0.24, 1.905, "wood")
    if f == "E":
        folders(m, -0.19, 0.26, 1.031)
        books(m, -0.18, 0.27, 1.301, 0.19)
        paper_stack(m, -0.19, 0.26, 1.571, 5)
        books(m, 1.72, 2.17, 1.031, 0.17)
        paper_stack(m, 1.72, 2.17, 1.301, 5)
        box(m, 1.72, 2.17, -0.35, 0.10, 1.841, 1.88, "dark")
    elif f == "S":
        box(m, -0.18, 0.26, -0.35, 0.10, 1.031, 1.20, "dark")
        box(m, -0.16, 0.24, 0.099, 0.108, 1.07, 1.17, "silver")
        box(m, -0.14, 0.22, 0.108, 0.111, 1.08, 1.16, "dark")
        books(m, -0.18, 0.27, 1.841, 0.035)
        books(m, 1.72, 2.17, 1.031, 0.21)
        books(m, 1.72, 2.17, 1.301, 0.22)
        for a, b in [(1.72, 1.89), (1.98, 2.15)]:
            sheet_solid(
                m,
                [
                    (a, -0.05, 1.84),
                    (b, -0.05, 1.84),
                    (b + 0.02, 0.11, 1.90),
                    (a + 0.02, 0.11, 1.90),
                ],
                0.008,
                "paper",
            )
    elif f == "W":
        # The back-facing source does not reveal its contents; retain conservative shelves.
        pass
    start = len(m.faces)
    groups = []
    if f == "E":
        g = len(m.faces)
        box(m, 0.12, 0.80, -0.43, 0.05, 1.959, 2.43, "cardboard")
        box(m, 0.115, 0.805, -0.435, 0.055, 2.425, 2.441, "cardboard")
        groups.append((g, len(m.faces), 0))
        g = len(m.faces)
        flap = [
            (0.455, -0.50, 2.445),
            (0.611, -0.50, 2.445),
            (0.611, 0.077, 2.445),
            (0.455, 0.077, 2.445),
        ]
        sheet_solid(m, flap, 0.006, "cardboard")
        groups.append((g, len(m.faces), 1))
        g = len(m.faces)
        box(m, 0.78, 1.53, -0.51, 0.08, 1.959, 2.18, "box")
        box(m, 1.00, 1.015, -0.512, 0.082, 1.957, 2.182, "cardboard")
        groups.append((g, len(m.faces), 1))
        # Observed two-bin organizer: one finite open perimeter and a shared divider.
        box(m, 1.492, 1.938, -0.244, 0.081, 1.959, 1.985, "orange")
        ring(m, 1.49, 1.94, -0.246, 0.083, 1.98, 2.145, 0.012, "orange")
        box(m, 1.707, 1.722, -0.238, 0.075, 1.982, 2.147, "orange")
        ring(m, 1.489, 1.941, -0.247, 0.084, 2.140, 2.151, 0.009, "silver")
        box(m, 1.705, 1.724, -0.239, 0.076, 2.143, 2.153, "silver")
        for a in (1.49, 1.716):
            box(m, a + 0.09, a + 0.13, 0.081, 0.090, 2.035, 2.075, "silver")
        g = len(m.faces)
        box(m, 0.145, 0.270, 0.049, 0.056, 2.201, 2.278, "green")
        for xx in (0.15, 0.69):
            box(m, xx, xx + 0.035, 0.049, 0.056, 1.96, 2.03, "red")
        groups.append((g, len(m.faces), 0))
    elif f == "S":
        for a, b, ya, yb, z0, z1 in [
            (0.60, 1.10, -0.53, 0.00, 1.959, 2.20),
            (1.30, 1.765, -0.54, 0.06, 1.959, 2.15),
            (1.775, 2.30, -0.54, 0.06, 1.959, 2.15),
            (1.56, 2.26, -0.50, 0.02, 2.145, 2.39),
        ]:
            g = len(m.faces)
            box(m, a, b, ya, yb, z0, z1, "box")
            groups.append((g, len(m.faces), 1 if a < 1.2 else 2))
        for xa, xb, ya, yb, z, own in [
            (0.55, 0.605, -0.53, 0.00, 2.199, 0),
            (1.25, 1.305, -0.54, 0.06, 2.149, 1),
        ]:
            g = len(m.faces)
            box(m, xa, xb, ya, yb, z - 0.006, z, "box")
            groups.append((g, len(m.faces), own))
    elif f == "W":
        sheet_solid(
            m,
            [
                (-0.08, -0.44, 1.968),
                (0.58, -0.45, 1.968),
                (0.65, -0.17, 1.968),
                (0.51, -0.035, 1.968),
                (0.02, -0.035, 1.968),
                (-0.10, -0.15, 1.968),
            ],
            0.010,
            "paper",
        )
        bag(m, 0.22, -0.24, 1.963)
        groups.append((start, len(m.faces), 0))
    m.face_owners = [None] * start + [
        min(2, max(0, int(sum(p[0] for p in ps) / len(ps) + 0.5)))
        for ps, k, uv in m.faces[start:]
    ]
    for lo, hi, own in groups:
        for i in range(lo, hi):
            m.face_owners[i] = own
    out = Mesh()
    owners = []
    for fi, (ps, key, uv) in enumerate(m.faces):
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
            owners.append(m.face_owners[fi])
    out.face_owners = owners
    return out


def ring(m, x0, x1, y0, y1, z0, z1, t, key):
    a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    b = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [
                (a[i][0], a[i][1], z0),
                (a[j][0], a[j][1], z0),
                (a[j][0], a[j][1], z1),
                (a[i][0], a[i][1], z1),
            ],
            key,
        )
        m.face(
            [
                (b[j][0], b[j][1], z0),
                (b[i][0], b[i][1], z0),
                (b[i][0], b[i][1], z1),
                (b[j][0], b[j][1], z1),
            ],
            key,
        )
        m.face(
            [
                (a[j][0], a[j][1], z0),
                (a[i][0], a[i][1], z0),
                (b[i][0], b[i][1], z0),
                (b[j][0], b[j][1], z0),
            ],
            key,
        )
        m.face(
            [
                (a[i][0], a[i][1], z1),
                (a[j][0], a[j][1], z1),
                (b[j][0], b[j][1], z1),
                (b[i][0], b[i][1], z1),
            ],
            key,
        )


def sheet_solid(m, ps, thick, key):
    low = [(x, y, z - thick) for x, y, z in ps]
    m.face(low[::-1], key)
    m.face(ps, key)
    for i in range(len(ps)):
        j = (i + 1) % len(ps)
        m.face([low[i], low[j], ps[j], ps[i]], key)


def bag(m, x, y, z):
    # Rounded rectangular leather holdall with finite end panels and continuous handles.
    outline = [
        (-0.32, -0.18),
        (-0.27, -0.24),
        (0.27, -0.24),
        (0.32, -0.18),
        (0.32, 0.18),
        (0.27, 0.24),
        (-0.27, 0.24),
        (-0.32, 0.18),
    ]
    rows = [
        [(x + xx * sx, y + yy * sy, z + zz) for xx, yy in outline]
        for zz, sx, sy in [
            (0, 0.92, 0.9),
            (0.055, 1, 1),
            (0.26, 0.95, 0.88),
            (0.34, 0.82, 0.65),
        ]
    ]
    m.face(rows[0][::-1], "leather")
    m.face(rows[-1], "leather")
    for a, b in zip(rows, rows[1:]):
        for j in range(8):
            h = (j + 1) % 8
            m.face([a[j], a[h], b[h], b[j]], "leather")
    for dx in (-0.19, 0.19):
        tube(
            m,
            [
                (x + dx, y - 0.209, z + 0.02),
                (x + dx, y - 0.215, z + 0.23),
                (x + dx, y - 0.15, z + 0.32),
                (x + dx, y + 0.15, z + 0.32),
                (x + dx, y + 0.215, z + 0.23),
                (x + dx, y + 0.209, z + 0.02),
            ],
            0.012,
            "strap",
        )
    for yy in (-0.10, 0.10):
        tube(
            m,
            [
                (x - 0.14, y + yy, z + 0.325),
                (x - 0.14, y + yy, z + 0.365),
                (x - 0.10, y + yy, z + 0.405),
                (x, y + yy, z + 0.42),
                (x + 0.10, y + yy, z + 0.405),
                (x + 0.14, y + yy, z + 0.365),
                (x + 0.14, y + yy, z + 0.325),
            ],
            0.014,
            "baghandle",
        )
    for dx in (-0.19, 0.19):
        box(
            m,
            x + dx - 0.017,
            x + dx + 0.017,
            y - 0.225,
            y - 0.211,
            z + 0.17,
            z + 0.205,
            "metal",
        )


def worldpoint(p, f, frame=True):
    x, y, z = p
    if f in ("E", "S"):
        z += 0.05 * max(0, min(1, (z - 1) / 0.96)) if frame else 0.05
    if frame and f == "E":
        x, y = 1 + (x - 1) * 0.9513888889 + 0.034375, y + 0.096875
    elif frame and f == "W":
        x = 2.44 + (x - 2.44) * 0.951171875
    elif frame and f == "S":
        x, y = 1 + (x - 1) * 0.9565972222 + 0.078125, y + 0.078125
    if f == "E":
        return y, 2 - x, z
    if f == "W":
        return -y - 0.2109375, x - 0.0703125, z
    return x - 0.09375, y + 0.09375, z


def transform(m, f):
    out = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        out.face([worldpoint(p, f, m.face_owners[i] is None) for p in ps], key, uv)
    out.face_owners = m.face_owners
    return out


def source_sheet(art, f):
    im = Image.new("RGBA", (550, 400))
    for n in sorted(
        NAMES, key=lambda n: sum(map(int, art_props[n]["SpriteGridPos"].split(",")))
    ):
        if art_props[n]["Facing"] != f:
            continue
        gx, gy = map(int, art_props[n]["SpriteGridPos"].split(","))
        v, src = art[n]
        im.alpha_composite(src, (180 + 64 * (gx - gy) + v[4], v[5] + 32 * (gx + gy)))
    return im


# Fixed source-facing/grid roles are independent of any rewritten metadata.
art_props = {
    **{
        f"shisan_rpd4_{26-i}": {"Facing": "E", "SpriteGridPos": f"0,{i}"}
        for i in range(3)
    },
    **{
        f"shisan_rpd4_{29-i}": {"Facing": "W", "SpriteGridPos": f"0,{i}"}
        for i in range(3)
    },
    **{
        f"shisan_rpd4_{32+i}": {"Facing": "S", "SpriteGridPos": f"{i},0"}
        for i in range(3)
    },
}


def materials(images, art, m, f):
    prefix = P + f + "_"
    if prefix + "wood" in images:
        return
    src = source_sheet(art, f)
    labels = [""] * (550 * 400)
    depth = [-1e9] * len(labels)
    shades = [1.0] * len(labels)
    for ps, key, uv in m.faces:
        n = normal(ps)
        if dot(n, CAM) <= 0:
            continue
        pts = [(project(p)[0] + 180, project(p)[1], dot(p, CAM)) for p in ps]
        for j in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[j], pts[j + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-12:
                continue
            shade = 0.65 + 0.35 * max(0, dot(n, (0.3, 0.4, 0.8660254)))
            for y in range(
                max(0, int(min(ay, by, cy))), min(400, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(550, int(max(ax, bx, cx)) + 1)
                ):
                    u = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                    v = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                    w = 1 - u - v
                    if min(u, v, w) < 0:
                        continue
                    z = u * az + v * bz + w * cz
                    ix = y * 550 + x
                    if z > depth[ix]:
                        depth[ix] = z
                        labels[ix] = key
                        shades[ix] = shade
    for key, base in COLORS.items():
        field = Image.new("RGBA", (550, 400), base + (255,))
        seeds = {}
        for ix, label in enumerate(labels):
            if label != key:
                continue
            x, y = ix % 550, ix // 550
            c = src.getpixel((x, y))
            if c[3] < 220:
                continue
            if key in ["wood", "leather", "strap"] and not (
                c[0] > c[1] * 1.35 and c[1] > c[2] * 1.25
            ):
                continue
            if key in ["box", "cardboard", "paper"] and not (
                c[0] >= c[1] >= c[2] and c[0] - c[2] < 110 and min(c[:3]) > 70
            ):
                continue
            if key == "dark" and max(c[:3]) > 80:
                continue
            if key == "baghandle" and (
                max(c[:3]) > 130 or max(c[:3]) - min(c[:3]) > 50
            ):
                continue
            if key == "green" and not (c[1] > c[0] * 0.91 and c[1] > c[2] * 1.18):
                continue
            if key == "metal" and max(c[:3]) - min(c[:3]) > 65:
                continue
            seeds[x, y] = tuple(min(255, round(v / shades[ix])) for v in c[:3]) + (255,)
        original = list(seeds.items())
        if original:
            cs = [c for xy, c in original]
            mid = tuple(sorted(c[k] for c in cs)[len(cs) // 2] for k in range(3))
            field = Image.new("RGBA", (550, 400), mid + (255,))
        queue = deque(seeds) if key in ["wood", "leather", "strap"] else deque()
        while queue:
            x, y = queue.popleft()
            for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (
                    0 <= a < 550
                    and 0 <= b < 400
                    and labels[b * 550 + a] == key
                    and (a, b) not in seeds
                ):
                    seeds[a, b] = seeds[x, y]
                    queue.append((a, b))
        for xy, c in seeds.items():
            field.putpixel(xy, c)
        points = [p for ps, k, uv in m.faces if k == key for p in ps]
        if points:
            us = [project(p)[0] + 180 for p in points]
            vs = [project(p)[1] for p in points]
            rect = (
                max(0, math.floor(min(us)) - 1),
                max(0, math.floor(min(vs)) - 1),
                min(550, math.ceil(max(us)) + 2),
                min(400, math.ceil(max(vs)) + 2),
            )
            field = field.crop(rect)
        else:
            rect = (0, 0, 1, 1)
            field = field.crop(rect)
        field.info["rect"] = rect
        images[prefix + key] = field
        hidden = Image.new("RGBA", (8, 32), base + (255,))
        if original:
            cs = [c for xy, c in original]
            mid = tuple(sorted(c[k] for c in cs)[len(cs) // 2] for k in range(3))
            for y in range(32):
                for x in range(8):
                    c = cs[(y * 11 + x * 3) % len(cs)]
                    hidden.putpixel(
                        (x, y),
                        tuple(
                            max(0, min(255, max(mid[k] - 6, min(mid[k] + 6, c[k]))))
                            for k in range(3)
                        )
                        + (255,),
                    )
        images[prefix + key + "_plain"] = hidden.resize(
            (16, 64), Image.Resampling.BILINEAR
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("All nine original bookcase sprites required")
    f = art_props[name]["Facing"]
    canonical = cabinet(f)
    m = transform(canonical, f)
    for view in "EWS":
        materials(images, source_art, transform(cabinet(view), view), view)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cell = gy if f != "S" else gx
    out = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        texview = f
        sampleps = ps
        facing = dot(normal(ps), CAM) > 0
        if key == "wood":
            cn = normal(canonical.faces[i][0])
            if cn[1] < -0.5:
                texview = "W"
            elif cn[1] > 0.5 and f == "W":
                texview = "S"
            elif cn[0] < -0.5:
                texview = "E"
            elif cn[0] > 0.5 and f == "E":
                texview = "S"
            if texview != f:
                sampleps = [worldpoint(p, texview, True) for p in canonical.faces[i][0]]
                facing = dot(normal(sampleps), CAM) > 0
        material = P + texview + "_" + key
        if facing:
            x0, y0, x1, y1 = images[material].info["rect"]
            uv = [
                (
                    max(
                        0,
                        min(1, (project(p)[0] + 180 - x0 - 0.5) / max(1, x1 - x0 - 1)),
                    ),
                    max(0, min(1, (project(p)[1] - y0 - 0.5) / max(1, y1 - y0 - 1))),
                )
                for p in sampleps
            ]
        else:
            material += "_plain"
        own = m.face_owners[i]
        if own is not None:
            # E reverses canonical section order under the actual 270-degree turn.
            if cell != (2 - own if f == "E" else own):
                continue
            verts = list(zip(ps, uv))
        else:
            verts = list(zip(ps, uv))
            axis = 1 if f != "S" else 0
            cuts = [0.6, 1.6] if f == "E" else [0.4, 1.46] if f == "S" else [0.5, 1.5]
            if cell > 0:
                verts = clip_polygon(
                    verts,
                    -1 if axis == 0 else 0,
                    -1 if axis == 1 else 0,
                    -cuts[cell - 1],
                )
            if cell < 2:
                verts = clip_polygon(
                    verts, 1 if axis == 0 else 0, 1 if axis == 1 else 0, cuts[cell]
                )
            if cell > 0 and all(abs(p[axis] - cuts[cell - 1]) < 1e-9 for p in ps):
                continue
            verts = clean_polygon(verts)
        if len(verts) >= 3:
            out.face(
                [(p[0] - gx, p[1] - gy, p[2]) for p, u in verts],
                material,
                [u for p, u in verts],
            )
    return (
        out,
        "Finite three-cell turned-foot walnut bookcase with paneled rear, raised upper/lower central doors, six drawers and U pulls, two open three-level side bays, facing-specific books/papers/boxes or leather holdall; source-shaped whole exclusively partitioned under original grids.",
    )
