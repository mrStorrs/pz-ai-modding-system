"""Two-cell purple bartender counter with distinct contents and attached red cantilever seats."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_bar_38", "shisan_bar_39"}
PREFIX = "bar_middle_counter_n2_"
K = 78.383666
TOP = 85.5 / K
UNDER = 79.5 / K
AX = -0.015625
AY = -0.046875
CELLS = ((0, 0), (1, 0))


def build_whole(images, art):
    if not NAMES.issubset(art):
        raise ValueError("N2 requires both original grid sections")

    def raw(n, x, y, z):
        gx = 0 if n.endswith("38") else 1
        px = 64 + 64 * (x + AX - gx - y - AY)
        py = 224 + 32 * (x + AX - gx + y + AY) - K * z
        v, im = art[n]
        ix, iy = int(px - v[4]), int(py - v[5])
        if 0 <= ix < im.width and 0 <= iy < im.height:
            return im.getpixel((ix, iy))
        return (0, 0, 0, 0)

    def color(label, rgb):
        key = PREFIX + label
        if key not in images:
            images[key] = Image.new("RGBA", (4, 4), (*rgb, 255))
        return key

    def recover(label, size, point, name, accept=lambda c, p: True):
        key = PREFIX + label
        if key in images:
            return key
        w, h = size
        valid = {}
        for iy in range(h):
            for ix in range(w):
                p = point(ix / (w - 1), iy / (h - 1))
                n = name(p) if callable(name) else name
                c = raw(n, *p)
                if c[3] >= 225 and accept(c, p):
                    valid[ix, iy] = c[:3]
        if not valid:
            raise ValueError("No physical surface seeds " + label)
        queue = deque(valid)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in valid:
                    valid[q] = valid[x, y]
                    queue.append(q)
        out = Image.new("RGBA", size)
        for p, c in valid.items():
            out.putpixel(p, (*c, 255))
        images[key] = out
        return key

    purple = color("purple", (58, 20, 78))
    bright = color("purple_rails", (83, 28, 111))
    dark = color("bay_dark", (30, 7, 43))
    hinge = color("hinges", (27, 24, 28))
    brown = color("base", (46, 32, 29))
    metal = color("metal", (167, 169, 157))
    gray = color("steel_appliance", (78, 80, 73))
    rededge = color("red_edges", (136, 45, 50))
    black = color("mat_black", (23, 26, 24))

    def top_ok(c, p):
        x, y, z = p
        cell = 0 if x < 0.5 else 1
        px = 64 + 64 * (x + AX - cell - y - AY)
        py = 224 + 32 * (x + AX - cell + y + AY) - K * z
        covered = (
            cell == 0
            and ((58 < px < 67 and 119 < py < 147) or (29 < px < 57 and 123 < py < 143))
        ) or (cell == 1 and 27 < px < 81 and 128 < py < 159)
        return (
            not covered
            and c[0] > 120
            and c[1] > 85
            and c[0] > c[1] * 1.03
            and c[1] > c[2] * 1.03
        )

    top = recover(
        "original_tan_top",
        (160, 48),
        lambda u, v: (-0.5 + 2 * u, -0.09375 + 0.484375 * v, TOP),
        lambda p: "shisan_bar_38" if p[0] < 0.5 else "shisan_bar_39",
        top_ok,
    )

    def rear(z):
        return (
            0.34375
            if z <= 0.2
            else 0.34375 + (-0.075 - 0.34375) * (z - 0.2) / (UNDER - 0.2)
        )

    def fore(z):
        return (
            0.5
            if z <= 0.715
            else 0.5 + (0.390625 - 0.5) * (z - 0.715) / (UNDER - 0.715)
        )

    end = recover(
        "original_end",
        (40, 80),
        lambda u, v: (1.5, -0.075 + 0.575 * u, UNDER * (1 - v)),
        "shisan_bar_39",
        lambda c, p: rear(p[2]) <= p[1] <= fore(p[2])
        and (p[2] < 0.10 or c[2] > c[1] * 1.2),
    )

    def floor_ok(c, p):
        cell = 0 if p[0] < 0.5 else 1
        px = 64 + 64 * (p[0] + AX - cell - p[1] - AY)
        py = 224 + 32 * (p[0] + AX - cell + p[1] + AY) - K * p[2]
        hidden = (
            cell == 0
            and ((8 < px < 29 and 149 < py < 172) or (43 < px < 65 and 150 < py < 186))
        ) or (cell == 1 and 15 < px < 44 and 151 < py < 170)
        return (
            not hidden
            and c[2] > c[1] * 1.2
            and c[2] > c[0] * 0.9
            and c[0] < 125
            and c[1] < 80
        )

    floorpaint = recover(
        "original_well_floor",
        (128, 48),
        lambda u, v: (-0.455 + 1.91 * u, 0.20 + 0.29 * v, 0.715),
        lambda p: "shisan_bar_38" if p[0] < 0.5 else "shisan_bar_39",
        floor_ok,
    )
    appliance = recover(
        "original_appliance",
        (96, 96),
        lambda u, v: (-0.455 + 0.91 * u, 0.5, 0.69 - 0.65 * v),
        "shisan_bar_38",
        lambda c, p: not (c[2] > c[0] * 1.25 and c[1] < c[0] * 0.75)
        and not (0.04 < p[0] < 0.43 and 0.30 < p[2] < 0.61),
    )
    controls = recover(
        "original_controls",
        (48, 40),
        lambda u, v: (0.04 + 0.39 * u, 0.51, 0.61 - 0.31 * v),
        "shisan_bar_38",
    )
    door = recover(
        "original_door",
        (80, 80),
        lambda u, v: (0.56 + 0.88 * u, 0.505, 0.69 - 0.63 * v),
        "shisan_bar_39",
        lambda c, p: c[2] > c[1] * 1.15,
    )
    m = Mesh()
    parts = []

    def box(x0, x1, y0, y1, z0, z1, key):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, key)
        for i in range(start, len(m.faces)):
            ps, k, u = m.faces[i]
            m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append((key, start, len(m.faces)))
        return start

    def face_texture(start, axis, value, key, uv):
        for i in range(start, len(m.faces)):
            ps, k, old = m.faces[i]
            if all(abs(p[axis] - value) < 1e-8 for p in ps):
                m.faces[i] = (ps, key, [uv(*p) for p in ps])

    def prism(x0, x1, ring, key):
        start = len(m.faces)
        if sum(y * b - a * z for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1])) < 0:
            ring = ring[::-1]
        ids = list(range(len(ring)))
        triangles = []

        def cross(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        while len(ids) > 3:
            found = False
            for j in range(len(ids)):
                a, b, c = ids[j - 1], ids[j], ids[(j + 1) % len(ids)]
                if cross(ring[a], ring[b], ring[c]) <= 1e-12:
                    continue
                if any(
                    all(
                        cross(ring[t], ring[u], ring[v]) >= -1e-12
                        for t, u in [(a, b), (b, c), (c, a)]
                    )
                    for v in ids
                    if v not in (a, b, c)
                ):
                    continue
                triangles.append((a, b, c))
                ids.pop(j)
                found = True
                break
            if not found:
                raise ValueError("Cannot triangulate counter profile")
        triangles.append(tuple(ids))
        for tri in triangles:
            m.face([(x0, *ring[i]) for i in tri[::-1]], key, [(0.5, 0.5)] * 3)
            m.face([(x1, *ring[i]) for i in tri], key, [(0.5, 0.5)] * 3)
        for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1]):
            m.face(
                [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
                key,
                [(0, 1), (0, 0), (1, 0), (1, 1)],
            )
        parts.append((key, start, len(m.faces)))
        return start

    def slab(x0, x1, y0, y1, z0, z1, r, edge, cap):
        start = len(m.faces)
        loop = [
            (x0 + r, y0),
            (x1 - r, y0),
            (x1, y0 + r),
            (x1, y1 - r),
            (x1 - r, y1),
            (x0 + r, y1),
            (x0, y1 - r),
            (x0, y0 + r),
        ]
        m.face([(x, y, z0) for x, y in loop[::-1]], edge, [(0.5, 0.5)] * 8)
        m.face(
            [(x, y, z1) for x, y in loop],
            cap,
            [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in loop],
        )
        for (x, y), (a, b) in zip(loop, loop[1:] + loop[:1]):
            m.face(
                [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
                edge,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
        parts.append((cap, start, len(m.faces)))

    def seg(a, b, r, key, sides=12):
        start = len(m.faces)
        m.segment(a, b, r, key, sides)
        parts.append((key, start, len(m.faces)))

    def cylinder(cx, cy, r, z0, z1, key, sides=20):
        seg((cx, cy, z0), (cx, cy, z1), r, key, sides)

    def profile(cx, cy, rings, key, sides=20):
        start = len(m.faces)
        loops = [
            [
                (
                    cx + r * math.cos(i * math.tau / sides),
                    cy + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            for r, z in rings
        ]
        m.face(loops[0][::-1], key, [(0.5, 0.5)] * sides)
        m.face(loops[-1], key, [(0.5, 0.5)] * sides)
        for j in range(len(loops) - 1):
            for i in range(sides):
                ni = (i + 1) % sides
                m.face(
                    [loops[j][i], loops[j][ni], loops[j + 1][ni], loops[j + 1][i]],
                    key,
                    [
                        (i / sides, j / (len(loops) - 1)),
                        ((i + 1) / sides, j / (len(loops) - 1)),
                        ((i + 1) / sides, (j + 1) / (len(loops) - 1)),
                        (i / sides, (j + 1) / (len(loops) - 1)),
                    ],
                )
        parts.append((key, start, len(m.faces)))

    side = [
        (0.34375, 0),
        (0.5, 0),
        (0.5, 0.715),
        (0.390625, UNDER),
        (-0.075, UNDER),
        (0.34375, 0.20),
    ]
    for xa, xb in [(-0.5, -0.455), (0.48, 0.52), (1.455, 1.5)]:
        start = prism(xa, xb, side, purple)
        for i in range(start, len(m.faces)):
            ps, k, u = m.faces[i]
            if max(p[0] for p in ps) - min(p[0] for p in ps) < 1e-9:
                m.faces[i] = (
                    ps,
                    end,
                    [((y + 0.075) / 0.575, 1 - z / UNDER) for x, y, z in ps],
                )
    # Continuous covered customer side, with a real separate bartender compartment.
    prism(
        -0.455,
        1.455,
        [
            (0.34375, 0),
            (0.37875, 0),
            (0.37875, 0.20),
            (-0.040, UNDER),
            (-0.075, UNDER),
            (0.34375, 0.20),
        ],
        purple,
    )
    start = box(-0.455, 1.455, 0.20, 0.49, 0.69, 0.715, bright)
    face_texture(
        start,
        2,
        0.715,
        floorpaint,
        lambda x, y, z: ((x + 0.455) / 1.91, (y - 0.20) / 0.29),
    )
    box(-0.455, 1.455, 0.18, 0.21, 0.715, UNDER - 0.02, dark)
    box(-0.455, 1.455, 0.19, 0.390625, UNDER - 0.025, UNDER, dark)

    # Sloped front frame surrounds the open wells without a solid overlay filling them.
    def lip(xa, xb, z0, z1):
        prism(
            xa,
            xb,
            [
                (fore(z0), z0),
                (fore(z0) - 0.025, z0),
                (fore(z1) - 0.025, z1),
                (fore(z1), z1),
            ],
            bright,
        )

    lip(-0.455, 1.455, 0.715, 0.755)
    lip(-0.455, 1.455, UNDER - 0.035, UNDER)
    for xa, xb in [(-0.455, -0.43), (0.465, 0.535), (1.43, 1.455)]:
        lip(xa, xb, 0.755, UNDER - 0.035)
    start = box(-0.455, 0.455, 0.475, 0.5, 0.035, 0.69, gray)
    face_texture(
        start,
        1,
        0.5,
        appliance,
        lambda x, y, z: ((x + 0.455) / 0.91, (0.69 - z) / 0.655),
    )
    start = box(0.04, 0.43, 0.5, 0.51, 0.30, 0.61, hinge)
    face_texture(
        start, 1, 0.51, controls, lambda x, y, z: ((x - 0.04) / 0.39, (0.61 - z) / 0.31)
    )
    box(0.54, 1.46, 0.475, 0.50, 0.035, 0.70, hinge)
    start = box(0.56, 1.44, 0.50, 0.505, 0.065, 0.69, door)
    face_texture(
        start, 1, 0.505, door, lambda x, y, z: ((x - 0.56) / 0.88, (0.69 - z) / 0.625)
    )
    for x in [0.55, 1.415]:
        for z in [0.13, 0.61]:
            box(x, x + 0.025, 0.505, 0.513, z, z + 0.05, hinge)
    box(-0.455, 1.455, 0.47, 0.505, 0, 0.045, brown)
    slab(
        -0.5,
        1.5,
        -0.09375,
        0.390625,
        UNDER,
        TOP,
        0.018,
        color("slab_rim", (149, 146, 134)),
        top,
    )
    # Raised shared rail attaches the cantilever bases to the customer panel at Z=.20.
    slab(-0.48, 1.48, 0.10, 0.37, 0.20, 0.235, 0.014, metal, metal)
    for j in range(42):
        x = -0.465 + j * 1.93 / 41
        box(
            x - 0.004,
            x + 0.004,
            0.115,
            0.355,
            0.235,
            0.240,
            color("rail_treads", (194, 196, 183)),
        )
    for cell in [0, 1]:
        cx = 0.1640625 + cell
        cy = -0.4375
        seat = recover(
            "original_red_seat_" + str(cell),
            (48, 48),
            lambda u, v, cx=cx: (cx - 0.16 + 0.32 * u, cy - 0.16 + 0.32 * v, 0.85),
            "shisan_bar_" + str(38 + cell),
            lambda c, p: c[0] > 65 and c[0] > c[1] * 1.4 and c[0] > c[2] * 1.2,
        )
        slab(
            cx - 0.16,
            cx + 0.16,
            cy - 0.16,
            cy + 0.16,
            0.775,
            0.85,
            0.065,
            rededge,
            seat,
        )
        box(cx - 0.135, cx + 0.135, -0.355, -0.285, 0.74, 0.785, metal)
        for x in [cx - 0.115, cx + 0.115]:
            box(x - 0.032, x + 0.032, -0.30, 0.36, 0.20, 0.235, metal)
            path = [
                (x, 0.36, 0.227),
                (x, -0.28, 0.227),
                (x, -0.22, 0.30),
                (x, -0.32, 0.75),
            ]
            for a, b in zip(path, path[1:]):
                seg(a, b, 0.027, metal)
        box(cx - 0.15, cx + 0.15, -0.30, -0.25, 0.20, 0.235, metal)
        seg((cx - 0.14, -0.23, 0.34), (cx + 0.14, -0.23, 0.34), 0.023, metal)

    # Source-specific objects rest on the countertop or shelf, or mount into the rim.
    def at_pixel(px, py, z, cell=0):
        total = (py - 224 + K * z) / 32
        difference = (px - 64) / 64
        return (total + difference) / 2 - AX + cell, (total - difference) / 2 - AY

    bx, by = at_pixel(61.5, 142, TOP)
    green = color("bottle_green", (12, 49, 8))
    bottlepaint = PREFIX + "original_bottle"
    if bottlepaint not in images:
        v, im = art["shisan_bar_38"]
        valid = {}
        for y in range(28):
            for x in range(9):
                c = im.getpixel((58 + x - v[4], 119 + y - v[5]))
                if c[3] >= 225 and (
                    (c[1] > c[0] * 1.15 and c[1] > c[2] * 1.1) or max(c[:3]) < 35
                ):
                    valid[x, y] = c[:3]
        if not valid:
            raise ValueError("No original bottle paint")
        queue = deque(valid)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if 0 <= q[0] < 9 and 0 <= q[1] < 28 and q not in valid:
                    valid[q] = valid[x, y]
                    queue.append(q)
        out = Image.new("RGBA", (9, 28))
        for p, c in valid.items():
            out.putpixel(p, (*c, 255))
        images[bottlepaint] = out
    start = len(m.faces)
    profile(
        bx,
        by,
        [
            (0.024, TOP),
            (0.031, TOP + 0.012),
            (0.031, TOP + 0.17),
            (0.014, TOP + 0.215),
            (0.013, TOP + 0.265),
        ],
        green,
    )
    for i in range(start + 2, len(m.faces)):
        ps, k, u = m.faces[i]
        p, q, r = ps[:3]
        aa = [q[j] - p[j] for j in range(3)]
        bb = [r[j] - p[j] for j in range(3)]
        nx = aa[1] * bb[2] - aa[2] * bb[1]
        ny = aa[2] * bb[0] - aa[0] * bb[2]
        if nx + ny > 0:
            uv = []
            for x, y, z in ps:
                px = 64 + 64 * (x + AX - y - AY)
                py = 224 + 32 * (x + AX + y + AY) - K * z
                uv.append(
                    (max(0, min(1, (px - 58) / 9)), max(0, min(1, (py - 119) / 28)))
                )
            m.faces[i] = (ps, bottlepaint, uv)
    for cell, px, py in [(0, 35, 129), (1, 38, 135)]:
        x, y = at_pixel(px, py, TOP, cell)
        n = "shisan_bar_" + str(38 + cell)
        paper = recover(
            "original_packet_" + str(cell),
            (32, 24),
            lambda u, v, x=x, y=y: (
                x - 0.065 + 0.13 * u,
                y - 0.045 + 0.09 * v,
                TOP + 0.008,
            ),
            n,
        )
        slab(
            x - 0.065,
            x + 0.065,
            y - 0.045,
            y + 0.045,
            TOP,
            TOP + 0.008,
            0.004,
            color("paper_edges", (205, 192, 164)),
            paper,
        )
    case_x, case_y = at_pixel(39.5, 136.5, TOP + 0.014)
    slab(
        case_x - 0.055,
        case_x + 0.055,
        case_y - 0.035,
        case_y + 0.035,
        TOP,
        TOP + 0.022,
        0.012,
        black,
        black,
    )
    ax, ay = at_pixel(49, 135.5, TOP + 0.015)
    # Closed annular ashtray with a lower bowl floor; no overlapping solid disk fills it.
    start = len(m.faces)
    rings = [
        (0.058, TOP),
        (0.067, TOP + 0.01),
        (0.064, TOP + 0.026),
        (0.043, TOP + 0.026),
        (0.037, TOP + 0.011),
    ]
    loops = []
    for r, z in rings:
        loops.append(
            [
                (
                    ax + r * math.cos(i * math.tau / 20),
                    ay + r * math.sin(i * math.tau / 20),
                    z,
                )
                for i in range(20)
            ]
        )
    m.face(loops[0][::-1], black, [(0.5, 0.5)] * 20)
    for j in range(4):
        for i in range(20):
            ni = (i + 1) % 20
            m.face(
                [loops[j][i], loops[j][ni], loops[j + 1][ni], loops[j + 1][i]],
                black,
                [(0.5, 0.5)] * 4,
            )
    ashpaint = recover(
        "original_ashtray_floor",
        (24, 24),
        lambda u, v: (ax - 0.037 + 0.074 * u, ay - 0.037 + 0.074 * v, TOP + 0.011),
        "shisan_bar_38",
    )
    m.face(
        loops[-1],
        ashpaint,
        [((x - ax) / 0.074 + 0.5, (y - ay) / 0.074 + 0.5) for x, y, z in loops[-1]],
    )
    parts.append(("ashtray", start, len(m.faces)))
    mx, my = at_pixel(54, 146, TOP, 1)
    slab(
        mx - 0.30, mx + 0.30, my - 0.06, my + 0.06, TOP, TOP + 0.008, 0.01, black, black
    )
    clothkey = PREFIX + "cloth"
    if clothkey not in images:
        samples = []
        for ix in range(12):
            for iy in range(8):
                c = raw(
                    "shisan_bar_38", -0.43 + 0.15 * ix / 11, 0.32 + 0.11 * iy / 7, 0.76
                )
                if (
                    c[3] >= 225
                    and max(c[:3]) - min(c[:3]) < 45
                    and min(c[:3]) > 60
                    and max(c[:3]) < 190
                ):
                    samples.append(c[:3])
        if not samples:
            raise ValueError("No source cloth finish in its physical footprint")
        rgb = tuple(round(sum(c[j] for c in samples) / len(samples)) for j in range(3))
        images[clothkey] = Image.new("RGBA", (4, 4), (*rgb, 255))
    box(-0.43, -0.28, 0.32, 0.43, 0.715, 0.740, clothkey)
    box(-0.40, -0.29, 0.33, 0.405, 0.740, 0.76, clothkey)
    packet = recover(
        "bay_checkered_packet",
        (24, 48),
        lambda u, v: (-0.32 + 0.11 * u, 0.37, 0.935 - 0.22 * v),
        "shisan_bar_38",
    )
    start = box(-0.32, -0.21, 0.345, 0.37, 0.715, 0.935, hinge)
    face_texture(
        start, 1, 0.37, packet, lambda x, y, z: ((x + 0.32) / 0.11, (0.935 - z) / 0.22)
    )
    towel = recover(
        "bay_right_white_item",
        (40, 24),
        lambda u, v: (0.55 + 0.25 * u, 0.24, 0.795 - 0.08 * v),
        "shisan_bar_39",
        lambda c, p: max(c[:3]) - min(c[:3]) < 50 and min(c[:3]) > 125,
    )
    start = len(m.faces)
    profile(
        0,
        0,
        [
            (0.032, 0),
            (0.040, 0.01),
            (0.040, 0.15),
            (0.014, 0.18),
            (0.014, 0.24),
            (0.017, 0.25),
        ],
        towel,
    )
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        ps = [(0.55 + z, 0.24 + x, 0.755 + y) for x, y, z in ps]
        m.faces[i] = (
            ps,
            towel,
            [
                (max(0, min(1, (x - 0.55) / 0.25)), max(0, min(1, (0.795 - z) / 0.08)))
                for x, y, z in ps
            ],
        )
    can_keys = set()
    for cx in [0.14, 0.29]:
        canpaint = recover(
            "metal_vessel_" + str(cx),
            (32, 48),
            lambda u, v, cx=cx: (cx - 0.04 + 0.08 * u, 0.39, 0.945 - 0.18 * v),
            "shisan_bar_38",
            lambda c, p: not (c[2] > c[0] * 1.2 and c[1] < c[0] * 0.8),
        )
        can_keys.add(canpaint)
        start = len(m.faces)
        profile(
            cx,
            0.39,
            [(0.034, 0.765), (0.042, 0.775), (0.040, 0.935), (0.043, 0.945)],
            metal,
        )
        for i in range(start, len(m.faces)):
            ps, k, u = m.faces[i]
            if i >= start + 2:
                a, b, c = ps[:3]
                ab = [b[j] - a[j] for j in range(3)]
                ac = [c[j] - a[j] for j in range(3)]
                nx = ab[1] * ac[2] - ab[2] * ac[1]
                ny = ab[2] * ac[0] - ab[0] * ac[2]
                if nx + ny > 0:
                    m.faces[i] = (
                        ps,
                        canpaint,
                        [
                            (
                                max(0, min(1, (x - cx + 0.04) / 0.08)),
                                max(0, min(1, (0.945 - z) / 0.18)),
                            )
                            for x, y, z in ps
                        ],
                    )
        seg((cx, 0.39, 0.935), (cx, 0.39, TOP + 0.002), 0.009, metal)
    m.smooth({metal, green, bottlepaint, towel} | can_keys)
    out = m.transformed(dx=AX, dy=AY)
    out.authored_parts = parts
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Original two-cell artwork is required")
    whole = build_whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = CELLS
    result = partition(whole.transformed(dx=-gx, dy=-gy), p)
    result.smooth(
        {
            PREFIX + "metal",
            PREFIX + "bottle_green",
            PREFIX + "original_bottle",
            PREFIX + "bay_right_white_item",
            PREFIX + "metal_vessel_0.14",
            PREFIX + "metal_vessel_0.29",
        }
    )
    return (
        result,
        "Two-cell N2 bartender counter with steel-front appliance and source controls, purple cabinet, open wells and original varied contents; attached red cantilever stools",
    )
