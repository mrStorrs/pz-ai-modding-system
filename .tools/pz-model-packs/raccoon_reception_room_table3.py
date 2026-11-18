"""Observed turned-leg table and ivory mechanism with a dark upright panel."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd4_106"}
PREFIX = "reception_room_table3_"
K = 78.383666
S = 90.50966799
R = 45.254833995
CU = 3 / S
TOP = (224 + R * 0.36 - 190) / K
P0 = (-12 / S, (147 - 224 + K) / R)
P1 = (3 / S, (161 - 224 + K) / R)
L = math.dist(P0, P1)
T = ((P1[0] - P0[0]) / L, (P1[1] - P0[1]) / L)
N = (T[1], -T[0])
W = 0.25
SLOPE = 0.6


def project(p):
    u, v, z = p
    return 64 + S * u, 224 + R * v - K * z


def place(t, n, z):
    return (P0[0] + T[0] * t + N[0] * n, P0[1] + T[1] * t + N[1] * n, z)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = Mesh()
    parts = []

    def raw(p):
        x, y = project(p)
        x, y = int(x - values[4]), int(y - values[5])
        return (
            image.getpixel((x, y))
            if 0 <= x < image.width and 0 <= y < image.height
            else (0, 0, 0, 0)
        )

    def solid(label, rgb):
        k = PREFIX + label
        if k not in images:
            images[k] = Image.new("RGBA", (4, 4), (*rgb, 255))
        return k

    def recover(label, size, point, shade=1, accept=lambda c, p: True):
        k = PREFIX + label
        if k in images:
            return k
        w, h = size
        seeds = {}
        for j in range(h):
            for i in range(w):
                p = point(i / (w - 1), j / (h - 1))
                c = raw(p)
                if c[3] > 200 and accept(c, p):
                    seeds[i, j] = tuple(min(255, round(v / shade)) for v in c[:3])
        if not seeds:
            raise ValueError("No physical source finish " + label)
        pending = deque(seeds)
        while pending:
            i, j = pending.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = i + dx, j + dy
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in seeds:
                    seeds[q] = seeds[i, j]
                    pending.append(q)
        out = Image.new("RGBA", size)
        for p, c in seeds.items():
            out.putpixel(p, (*c, 255))
        if label in ("original_tabletop", "original_bare_wood"):
            sample_size = (12, 16) if label == "original_tabletop" else (4, 8)
            out = out.resize(sample_size, Image.Resampling.BOX).resize(
                size, Image.Resampling.BILINEAR
            )
        images[k] = out
        return k

    def wood(c, p):
        return c[0] > 40 and c[0] > c[1] * 1.25 and c[1] > c[2] * 1.08

    topwood = recover(
        "original_tabletop",
        (48, 64),
        lambda u, v: (CU - 0.30 + 0.60 * u, -0.42 + 0.78 * v, TOP),
        0.9531089,
        wood,
    )
    apronwood = recover(
        "original_apron",
        (48, 20),
        lambda u, v: (CU - 0.225 + 0.45 * u, 0.34, 0.60 - 0.17 * v),
        0.8215,
        wood,
    )
    legwood = recover(
        "original_turned_leg",
        (8, 64),
        lambda u, v: (CU + 0.225 - 0.023 + 0.046 * u, 0.34, 0.60 * (1 - v)),
        0.83,
        wood,
    )
    hiddenwood = recover(
        "original_bare_wood",
        (16, 32),
        lambda u, v: (CU - 0.27 + 0.055 * u, -0.30 + 0.55 * v, TOP),
        0.9531089,
        wood,
    )
    dark = solid("dark_panel", (32, 34, 30))
    grey = solid("grey_header", (122, 124, 111))
    ivory = solid("ivory_body", (208, 208, 186))
    white = solid("pale_control", (240, 240, 220))
    black = solid("dark_hardware", (24, 26, 23))
    # Recover the dark panel independently of the wooden table and ivory casing.
    dark = recover(
        "original_dark_panel",
        (20, 40),
        lambda u, v: place(L * u, -0.006, 0.99 - 0.22 * v),
        0.82,
        lambda c, p: max(c[:3]) < 115 and max(c[:3]) - min(c[:3]) < 55,
    )
    cream = []
    pale = []
    for yy in range(157, 185):
        for xx in range(67, 89):
            ix, iy = xx - values[4], yy - values[5]
            if 0 <= ix < image.width and 0 <= iy < image.height:
                c = image.getpixel((ix, iy))
                if c[3] > 200 and min(c[:3]) > 125 and max(c[:3]) - min(c[:3]) < 50:
                    cream.append(c[:3])
                if c[3] > 150 and 155 <= yy <= 169 and min(c[:3]) > 190:
                    pale.append(c[:3])
    if cream:
        images[ivory] = Image.new(
            "RGBA",
            (4, 4),
            (
                *[
                    min(255, round(sum(c[j] for c in cream) / len(cream) / 0.88))
                    for j in range(3)
                ],
                255,
            ),
        )
    if pale:
        images[white] = Image.new(
            "RGBA",
            (4, 4),
            (
                *[
                    min(255, round(sum(c[j] for c in pale) / len(pale) / 0.95))
                    for j in range(3)
                ],
                255,
            ),
        )

    def face(ps, k, uv=None):
        m.face(ps, k, uv)

    def box(label, x0, x1, y0, y1, z0, z1, keys):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, hiddenwood)
        for fi in range(start, len(m.faces)):
            ps, k, uv = m.faces[fi]
            i = fi - start
            k = keys.get(i, hiddenwood) if isinstance(keys, dict) else keys
            uv = (
                [(0, 0), (1, 0), (1, 1), (0, 1)]
                if i == 1
                else (
                    [(0, 1), (0, 0), (1, 0), (1, 1)]
                    if i == 3
                    else [(0, 1), (1, 1), (1, 0), (0, 0)]
                )
            )
            m.faces[fi] = (ps, k, uv)
        parts.append((label, start, len(m.faces)))

    # A subtly tapered footprint and finite beveled slab preserve the original almost frontal table view.
    start = len(m.faces)
    rings = []
    for z, front, back in [
        (TOP - 0.040, 0.300, 0.270),
        (TOP - 0.008, 0.300, 0.270),
        (TOP, 0.290, 0.260),
    ]:
        rings.append(
            [
                (CU - back, -0.42, z),
                (CU + back, -0.42, z),
                (CU + front, 0.36, z),
                (CU - front, 0.36, z),
            ]
        )
    face(rings[0][::-1], hiddenwood)
    face(
        rings[-1],
        topwood,
        [((p[0] - CU + 0.30) / 0.60, (p[1] + 0.42) / 0.78) for p in rings[-1]],
    )
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            face([a[i], a[j], b[j], b[i]], apronwood, [(0, 1), (1, 1), (1, 0), (0, 0)])
    parts.append(("tabletop", start, len(m.faces)))
    box(
        "front_apron", CU - 0.225, CU + 0.225, 0.315, 0.355, 0.43, 0.610, {3: apronwood}
    )
    box("rear_apron", CU - 0.225, CU + 0.225, -0.375, -0.335, 0.43, 0.610, hiddenwood)
    for i, u in enumerate((CU - 0.225, CU + 0.225)):
        box(
            "side_apron_" + str(i),
            u - 0.020,
            u + 0.020,
            -0.35,
            0.34,
            0.45,
            0.610,
            hiddenwood,
        )
    profile = [
        (0, 0.020),
        (0.035, 0.022),
        (0.065, 0.028),
        (0.095, 0.030),
        (0.120, 0.023),
        (0.170, 0.023),
        (0.205, 0.028),
        (0.230, 0.030),
        (0.255, 0.023),
        (0.300, 0.023),
        (0.335, 0.028),
        (0.360, 0.030),
        (0.385, 0.023),
        (0.435, 0.023),
        (0.470, 0.028),
        (0.495, 0.030),
        (0.525, 0.027),
        (0.615, 0.027),
    ]
    for i, u in enumerate((CU - 0.219, CU + 0.225)):
        for j, v in enumerate((-0.35, 0.34)):
            start = len(m.faces)
            rows = [
                [
                    (
                        u + r * math.cos(k * math.tau / 12),
                        v + r * math.sin(k * math.tau / 12),
                        z,
                    )
                    for k in range(12)
                ]
                for z, r in profile
            ]
            face(rows[0][::-1], legwood, [(0.5, 1)] * 12)
            face(rows[-1], legwood, [(0.5, 0)] * 12)
            for a, b in zip(rows, rows[1:]):
                for k in range(12):
                    h = (k + 1) % 12
                    face(
                        [a[k], a[h], b[h], b[k]],
                        legwood,
                        [
                            (k / 12, 1 - a[k][2] / 0.615),
                            ((k + 1) / 12, 1 - a[h][2] / 0.615),
                            ((k + 1) / 12, 1 - b[h][2] / 0.615),
                            (k / 12, 1 - b[k][2] / 0.615),
                        ],
                    )
            parts.append(("turned_leg_" + str(i) + str(j), start, len(m.faces)))

    def prism_tn(label, t0, t1, n0, n1, z0, z1, key):
        start = len(m.faces)
        a, b, c, d = [
            place(t, n, z0) for t, n in [(t0, n0), (t1, n0), (t1, n1), (t0, n1)]
        ]
        e, f, g, h = [
            place(t, n, z1) for t, n in [(t0, n0), (t1, n0), (t1, n1), (t0, n1)]
        ]
        # T/N coordinates have negative determinant, so reverse every ordinary prism face.
        for i, ps in enumerate(
            [
                (a, d, c, b),
                (e, f, g, h),
                (a, b, f, e),
                (d, h, g, c),
                (a, e, h, d),
                (b, c, g, f),
            ]
        ):
            face(
                ps[::-1],
                key,
                (
                    [(0, 0), (1, 0), (1, 1), (0, 1)]
                    if i == 2
                    else [(0, 1), (1, 1), (1, 0), (0, 0)]
                ),
            )
        parts.append((label, start, len(m.faces)))

    bottom = TOP + 0.012
    prism_tn(
        "ivory_footplate",
        0.010,
        L + 0.010,
        0.020,
        W + 0.005,
        TOP,
        bottom + 0.018,
        ivory,
    )

    def ivory_ok(c, p):
        px, py = project(p)
        return (
            min(c[:3]) > 120
            and max(c[:3]) - min(c[:3]) < 55
            and not (69 < px < 77 and 154 < py < 162)
            and not (78 < px < 91 and 159 < py < 171)
        )

    shade = 0.65 + 0.35 * (0.3 * (T[0] + T[1]) / 2**0.5 + 0.4 * (T[1] - T[0]) / 2**0.5)
    case_front = recover(
        "original_ivory_front",
        (40, 48),
        lambda u, v: place(
            L, W * u, (bottom + 0.010) * v + (1.0 - SLOPE * W * u) * (1 - v)
        ),
        shade,
        ivory_ok,
    )
    case_top = recover(
        "original_ivory_top",
        (40, 32),
        lambda u, v: place(L * u, W * v, 1.0 - SLOPE * W * v),
        0.94,
        ivory_ok,
    )
    # Closed ivory wedge: upright front and a lower rear, with its photographed dark panel mounted on the front.
    start = len(m.faces)
    base = [place(t, n, bottom + 0.010) for t, n in [(0, 0), (L, 0), (L, W), (0, W)]]
    top = [place(t, n, 1.0 - SLOPE * n) for t, n in [(0, 0), (L, 0), (L, W), (0, W)]]
    face(base, ivory)
    face(top[::-1], case_top, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        face(
            [base[i], top[i], top[j], base[j]],
            case_front if i == 1 else ivory,
            [(0, 1), (0, 0), (1, 0), (1, 1)],
        )
    parts.append(("ivory_wedge", start, len(m.faces)))
    prism_tn("dark_upright_panel", 0, L, -0.009, 0.002, 0.738, 1.001, dark)
    prism_tn("grey_header", -0.008, L + 0.008, -0.003, 0.035, 0.985, 1.020, grey)
    prism_tn("rear_header_tab", -0.010, 0.025, 0.025, 0.050, 1.000, 1.075, grey)
    for i, n in enumerate((0.003, 0.015, 0.028)):
        prism_tn(
            "header_ridge_" + str(i),
            -0.009,
            L + 0.009,
            n - 0.0035,
            n + 0.0035,
            1.018,
            1.029,
            grey,
        )

    def primitive(label, fn):
        start = len(m.faces)
        fn()
        parts.append((label, start, len(m.faces)))

    def knob_point(px, py, r):
        u = (px - 64) / S
        den = 1 + SLOPE * N[1] * K / R
        z = (
            1.0 + r - SLOPE * (N[0] * (u - P0[0]) + N[1] * ((py - 224) / R - P0[1]))
        ) / den
        v = (py - 224 + K * z) / R
        return (u, v, z)

    for i, (px, py, rx, ry, rz) in enumerate(
        [(73, 158, 0.018, 0.018, 0.019), (84, 164, 0.045, 0.022, 0.024)]
    ):
        c = knob_point(px, py, rz - 0.002)
        primitive(
            "pale_control_" + str(i),
            lambda c=c, rx=rx, ry=ry, rz=rz: m.ellipsoid(
                *c, rx, ry, rz, white, sides=16, rings=8
            ),
        )

    # Preserve the small dark hardware beneath the pale wheel and the front-end fastener.
    def face_hardware(px, py):
        u = (px - 64) / S
        t = L + 0.006
        n = (u - P0[0] - T[0] * t) / N[0]
        v = P0[1] + T[1] * t + N[1] * n
        return (u, v, (224 + R * v - py) / K)

    a = face_hardware(82, 168)
    b = face_hardware(88, 175)
    primitive("dark_lever", lambda: m.segment(a, b, 0.009, black, 10))
    a = place(L - 0.004, 0.20, 0.683)
    b = place(L + 0.010, 0.20, 0.683)
    primitive("front_fastener", lambda: m.segment(a, b, 0.009, black, 12))
    m.smooth({legwood, white, black})
    # Shallow turned collars retain flat cap normals where averaging would point inside a closed part.
    for fi, ns in list(m.face_normals.items()):
        ps = m.faces[fi][0]
        aa = [ps[1][k] - ps[0][k] for k in range(3)]
        bb = [ps[2][k] - ps[0][k] for k in range(3)]
        n = (
            aa[1] * bb[2] - aa[2] * bb[1],
            aa[2] * bb[0] - aa[0] * bb[2],
            aa[0] * bb[1] - aa[1] * bb[0],
        )
        le = math.sqrt(sum(v * v for v in n))
        nn = tuple(v / le for v in n)
        m.face_normals[fi] = [
            q if sum(a * b for a, b in zip(q, nn)) > 1e-7 else nn for q in ns
        ]
    out = m.transformed(degrees=-45)
    out.authored_parts = parts
    return (
        out,
        "Original small tapered wooden table with four turned legs/aprons and ivory mechanism: dark upright panel, ridged grey header, two pale controls, short dark lever and front fastener; hidden rear inferred",
    )
