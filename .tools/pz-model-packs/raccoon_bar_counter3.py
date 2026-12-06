"""Purple sloped bar cabinet with original finishes and countertop objects."""

import math
from PIL import Image
from model_geometry import Mesh
from source_fit import project

NAMES = {"shisan_bar_" + str(i) for i in (3, 11, 19, 27)}
PREFIX = "bar_counter3_"
ANCHORS = {"S": (0, 0), "E": (0, 0), "N": (0.0078125, 0.0234375), "W": (0.03125, 0)}
TOP = 87 / 78.383666
UNDER = 81 / 78.383666
SHOULDER = 60 / 78.383666
X = 0.515625
REAR = -0.390625
FRONT_BOTTOM = -0.328125
FRONT_TOP = 0.203125
TREAD_X = X - 0.01
TREAD_Y0, TREAD_Y1 = -0.210, -0.0625
TREAD_Z = 20.5 / 78.383666
DOOR_X = X - 0.045
DOOR_Z0, DOOR_Z1 = 0.035, SHOULDER - 0.025


def front(z):
    return FRONT_BOTTOM + (FRONT_TOP - FRONT_BOTTOM) * z / UNDER


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Counter3 requires all four original facings")

    def source(n, x, y):
        v, im = source_art[n]
        x, y = int(x - v[4]), int(y - v[5])
        return im.getpixel(
            (max(0, min(im.width - 1, x)), max(0, min(im.height - 1, y)))
        )

    def color(key, rgb):
        k = PREFIX + key
        if k not in images:
            images[k] = Image.new("RGBA", (4, 4), (*rgb, 255))
        return k

    def sampled(key, rect, n="shisan_bar_3"):
        k = PREFIX + key
        if k not in images:
            x0, y0, x1, y1 = rect
            im = Image.new("RGBA", (x1 - x0, y1 - y0))
            for y in range(im.height):
                for x in range(im.width):
                    im.putpixel((x, y), (*source(n, x0 + x, y0 + y)[:3], 255))
            images[k] = im
        return k

    def rectified(key, sprite, size, surface):
        k = PREFIX + key
        if k not in images:
            im = Image.new("RGBA", size)
            values, _ = source_art[sprite]
            for iy in range(im.height):
                v = (iy + 0.5) / im.height
                for ix in range(im.width):
                    u = (ix + 0.5) / im.width
                    rgb = source(sprite, *project(surface(u, v), values))[:3]
                    im.putpixel((ix, iy), (*rgb, 255))
            images[k] = im
        return k

    tan = PREFIX + "countertop_original"
    if tan not in images:
        out = Image.new("RGBA", (96, 48))
        valid = {}
        for iy in range(48):
            y = -0.265625 + iy / 47 * 0.46875
            for ix in range(96):
                x = -X + ix / 95 * (2 * X)
                sx = 64 + 64 * (x - y)
                sy = 224 + 32 * (x + y) - 78.383666 * TOP
                c = source("shisan_bar_3", sx, sy)
                covered = (
                    60 <= sx <= 68
                    and 109 <= sy <= 137
                    or 64 <= sx <= 73
                    and 128 <= sy <= 147
                    or 47 <= sx <= 62
                    and 128 <= sy <= 138
                )
                if (
                    not covered
                    and c[3] >= 240
                    and c[0] > 135
                    and c[0] > c[1] * 1.03
                    and c[1] > c[2] * 1.03
                ):
                    valid[ix, iy] = c[:3]
        from collections import deque

        queue = deque(valid)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if 0 <= q[0] < 96 and 0 <= q[1] < 48 and q not in valid:
                    valid[q] = valid[x, y]
                    queue.append(q)
        for p, c in valid.items():
            out.putpixel(p, (*c, 255))
        images[tan] = out
    silver = color("silver", (193, 194, 187))
    rim = color("slab_edge", (143, 141, 131))
    purple = sampled("side_purple", (115, 189, 119, 205))
    dark = color("interior", (29, 7, 43))
    rail = color("purple_rails", (82, 29, 111))
    black = color("hinges", (30, 25, 26))
    base = color("base", (39, 28, 25))
    # Rectify the source front onto its actual sloping panel; omit foreground foot shelf.
    facekey = PREFIX + "customer_original"
    if facekey not in images:
        im = Image.new("RGBA", (128, 128))
        for yy in range(128):
            z = (1 - yy / 127) * UNDER
            y = front(z)
            for xx in range(128):
                x = -X + xx / 127 * (2 * X)
                sx = 64 + 64 * (x - y)
                sy = 224 + 32 * (x + y) - 78.383666 * z
                c = source("shisan_bar_3", sx, sy)
                if (
                    z < 0.40
                    or c[3] < 200
                    or (c[0] > 90 and not (0.44 < z < 0.79 and 0.12 < x < 0.46))
                ):
                    c = source("shisan_bar_3", 57 + xx % 5, 166 + yy % 5)
                im.putpixel((xx, yy), (*c[:3], 255))
        images[facekey] = im
    endkeys = []
    for side, n in [(1, "shisan_bar_3"), (-1, "shisan_bar_11")]:
        k = PREFIX + "end_" + str(side)
        if k not in images:
            out = Image.new("RGBA", (48, 96))
            for iy in range(96):
                z = (1 - iy / 95) * UNDER
                for ix in range(48):
                    y = REAR + ix / 47 * (FRONT_TOP - REAR)
                    x = side * X
                    wx, wy = (x, y) if side == 1 else (y, -x)
                    c = source(
                        n, 64 + 64 * (wx - wy), 224 + 32 * (wx + wy) - 78.383666 * z
                    )
                    if c[3] < 220 or (z > 0.10 and (c[1] > 90 or c[0] > 130)):
                        c = source("shisan_bar_3", 117, 195)
                    out.putpixel((ix, iy), (*c[:3], 255))
            images[k] = out
        endkeys.append(k)
    north_x, north_y = ANCHORS["N"]
    doorpaint = rectified(
        "door_original",
        "shisan_bar_19",
        (100, 70),
        lambda u, v: (
            north_x + DOOR_X * (1 - 2 * u),
            north_y - REAR + 0.007,
            DOOR_Z1 - v * (DOOR_Z1 - DOOR_Z0),
        ),
    )
    m = Mesh()
    parts = []

    def box(x0, x1, y0, y1, z0, z1, key):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, key)
        for i in range(start, len(m.faces)):
            ps, k, uv = m.faces[i]
            m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append((key, start, len(m.faces)))

    def prism(x0, x1, ring, key):
        start = len(m.faces)
        if sum(y * b - a * z for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1])) < 0:
            ring = ring[::-1]
        m.face([(x0, y, z) for y, z in ring[::-1]], key, [(0.5, 0.5)] * len(ring))
        m.face([(x1, y, z) for y, z in ring], key, [(0.5, 0.5)] * len(ring))
        for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1]):
            m.face(
                [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
                key,
                [(0, 0), (0, 1), (1, 1), (1, 0)],
            )
        parts.append((key, start, len(m.faces)))

    # Five-sided end cheeks retain the actual narrow base and sloped upper rear.
    ring = [
        (FRONT_BOTTOM, 0),
        (REAR, 0),
        (REAR, SHOULDER),
        (-0.265625, UNDER),
        (FRONT_TOP, UNDER),
    ]
    for side, (xa, xb) in enumerate([(-X, -X + 0.045), (X - 0.045, X)]):
        start = len(m.faces)
        prism(xa, xb, ring, purple)
        i = start if side == 0 else start + 1
        ps, k, uv = m.faces[i]
        m.faces[i] = (
            ps,
            endkeys[1 - side],
            [((y - REAR) / (FRONT_TOP - REAR), 1 - z / UNDER) for x, y, z in ps],
        )
    # Slanted front is a closed panel with one original painted face.
    start = len(m.faces)
    prism(
        -X + 0.045,
        X - 0.045,
        [
            (FRONT_BOTTOM, 0),
            (FRONT_BOTTOM - 0.035, 0),
            (FRONT_TOP - 0.035, UNDER),
            (FRONT_TOP, UNDER),
        ],
        facekey,
    )
    # Explicit front UV follows the full panel, including the original decal.
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (
            ps,
            facekey if all(abs(y - front(z)) < 1e-8 for x, y, z in ps) else dark,
            [((x + X) / (2 * X), 1 - z / UNDER) for x, y, z in ps],
        )
    # Bartender compartment: a real open upper bay with finite inner floor/ceiling/back.
    box(-X + 0.045, X - 0.045, REAR + 0.020, -0.08, SHOULDER - 0.025, SHOULDER, rail)
    box(-X + 0.045, X - 0.045, -0.09, -0.055, SHOULDER, UNDER - 0.02, dark)
    box(-X + 0.045, X - 0.045, -0.265625, -0.055, UNDER - 0.025, UNDER, dark)

    def rear_y(z):
        return REAR + (z - SHOULDER) * (0.125) / (UNDER - SHOULDER)

    def rear_strip(xa, xb, z0, z1):
        prism(
            xa,
            xb,
            [
                (rear_y(z0), z0),
                (rear_y(z0) + 0.028, z0),
                (rear_y(z1) + 0.028, z1),
                (rear_y(z1), z1),
            ],
            rail,
        )

    rear_strip(-X + 0.04, X - 0.04, SHOULDER - 0.008, SHOULDER + 0.035)
    rear_strip(-X + 0.04, X - 0.04, UNDER - 0.040, UNDER)
    for xa, xb in [(-X + 0.04, -X + 0.067), (X - 0.067, X - 0.04)]:
        rear_strip(xa, xb, SHOULDER + 0.035, UNDER - 0.040)

    # The fasteners share the door's artwork coordinates across the narrow bevel.
    def cabinet_box(x0, x1, y0, y1, z0, z1):
        start = len(m.faces)
        box(x0, x1, y0, y1, z0, z1, black)
        for i in range(start, len(m.faces)):
            ps, _, _ = m.faces[i]
            if all(y == y0 for _, y, _ in ps):
                m.faces[i] = (
                    ps,
                    doorpaint,
                    [
                        (
                            (x + DOOR_X) / (2 * DOOR_X),
                            (DOOR_Z1 - z) / (DOOR_Z1 - DOOR_Z0),
                        )
                        for x, _, z in ps
                    ],
                )

    cabinet_box(-DOOR_X, DOOR_X, REAR, REAR + 0.05, DOOR_Z0, DOOR_Z1)
    cabinet_box(-X + 0.058, X - 0.058, REAR - 0.007, REAR, 0.125, SHOULDER - 0.041)
    for columns, rows in (
        ((0.04, 0.96), (0.165, 0.65)),
        ((0.335, 0.68), (0.055, 0.785)),
    ):
        for u in columns:
            for v in rows:
                x = DOOR_X * (2 * u - 1)
                z = DOOR_Z1 - v * (DOOR_Z1 - DOOR_Z0)
                cabinet_box(
                    x - 0.016, x + 0.016, REAR - 0.011, REAR, z - 0.016, z + 0.016
                )
    box(-X + 0.045, X - 0.045, REAR - 0.004, REAR + 0.01, 0.015, 0.065, base)

    # Rounded slab with a distinct opaque stone/laminate rim and clean original tan top.
    def slab(x0, x1, y0, y1, z0, z1, r, key, topkey):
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
        m.face([(x, y, z0) for x, y in loop[::-1]], key, [(0.5, 0.5)] * 8)
        m.face(
            [(x, y, z1) for x, y in loop],
            topkey,
            [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in loop],
        )
        for (x, y), (a, b) in zip(loop, loop[1:] + loop[:1]):
            m.face(
                [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
                key,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
        parts.append((topkey, start, len(m.faces)))

    slab(-X, X, -0.265625, 0.203125, UNDER, TOP, 0.018, rim, tan)
    # Rectify the source tread's ribs and wear onto the shelf's walkable face.
    tread = rectified(
        "tread_original",
        "shisan_bar_3",
        (96, 12),
        lambda u, v: (
            TREAD_X * (2 * u - 1),
            TREAD_Y0 + v * (TREAD_Y1 - TREAD_Y0),
            TREAD_Z,
        ),
    )
    step_start = len(m.faces)
    slab(
        -TREAD_X,
        TREAD_X,
        TREAD_Y0,
        TREAD_Y1,
        TREAD_Z - 0.028,
        TREAD_Z,
        0.022,
        silver,
        tread,
    )
    bronze = color("worn_step_ends", (139, 106, 76))
    for i in range(step_start + 2, len(m.faces)):
        ps, k, uv = m.faces[i]
        if all(abs(x) > 0.475 for x, y, z in ps):
            m.faces[i] = (ps, bronze, uv)
    for xx in [-0.40, 0.40]:
        box(
            xx - 0.025,
            xx + 0.025,
            front(TREAD_Z) - 0.025,
            -0.19,
            TREAD_Z - 0.03,
            TREAD_Z - 0.01,
            purple,
        )
    positions = {
        "S": [(64, 134), (68, 144), (55, 134)],
        "E": [(51, 137), (71, 135.5), (61, 141.5)],
        "N": [(57.5, 143), (53.5, 136.5), (69.5, 143)],
        "W": [(78.5, 139), (59, 141.5), (70, 134)],
    }
    angle = math.radians({"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]])
    co, si = math.cos(angle), math.sin(angle)

    def placed(px, py):
        difference = (px - 64) / 64
        total = (py - 224 + 78.383666 * TOP) / 32
        wx, wy = (total + difference) / 2, (total - difference) / 2
        ax, ay = ANCHORS[props["Facing"]]
        wx -= ax
        wy -= ay
        return wx * co + wy * si, -wx * si + wy * co

    def object_paint(kind, cx, cy, rings):
        k = PREFIX + name + "_" + kind + "_original"
        if k in images:
            return k
        out = Image.new("RGBA", (64, 64))
        height = rings[-1][0] - TOP
        for yy in range(64):
            z = TOP + (1 - yy / 63) * height
            radius = rings[-1][1]
            for (za, ra), (zb, rb) in zip(rings, rings[1:]):
                if za <= z <= zb:
                    radius = ra + (rb - ra) * (z - za) / (zb - za)
                    break
            for xx in range(64):
                a = xx / 63 * math.tau
                nx, ny = math.cos(a), math.sin(a)
                x, y = cx + radius * nx, cy + radius * ny
                wx, wy = x * co - y * si, x * si + y * co
                ax, ay = ANCHORS[props["Facing"]]
                wx += ax
                wy += ay
                c = source(
                    name, 64 + 64 * (wx - wy), 224 + 32 * (wx + wy) - 78.383666 * z
                )
                visible = (nx * co - ny * si) + (nx * si + ny * co) > 0
                if kind == "bottle":
                    valid = c[3] > 200 and (
                        (c[1] > c[0] * 1.15 and c[1] > c[2] * 1.15)
                        or (c[0] > 80 and c[1] > 70 and c[2] < c[1] * 0.86)
                    )
                    fallback = (9, 35, 6)
                else:
                    valid = c[3] > 200 and not (
                        c[0] > 175 and c[1] > 145 and c[2] < 160
                    )
                    fallback = (159, 199, 197) if z > TOP + 0.09 else (173, 111, 181)
                rgb = c[:3] if visible and valid else fallback
                out.putpixel((xx, yy), (*rgb, 255))
        images[k] = out
        return k

    # Objects use circular cross-sections in object space, rather than screen-depth boxes.
    def lathe(cx, cy, rings, key, sides=16):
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
            for z, r in rings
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
                        (
                            i / sides,
                            1
                            - (rings[j][0] - rings[0][0])
                            / (rings[-1][0] - rings[0][0]),
                        ),
                        (
                            (i + 1) / sides,
                            1
                            - (rings[j][0] - rings[0][0])
                            / (rings[-1][0] - rings[0][0]),
                        ),
                        (
                            (i + 1) / sides,
                            1
                            - (rings[j + 1][0] - rings[0][0])
                            / (rings[-1][0] - rings[0][0]),
                        ),
                        (
                            i / sides,
                            1
                            - (rings[j + 1][0] - rings[0][0])
                            / (rings[-1][0] - rings[0][0]),
                        ),
                    ],
                )
        parts.append((key, start, len(m.faces)))

    bx, by = placed(*positions[props["Facing"]][0])
    bottle_rings = [
        (TOP, 0.024),
        (TOP + 0.012, 0.032),
        (TOP + 0.18, 0.032),
        (TOP + 0.225, 0.015),
        (TOP + 0.280, 0.013),
        (TOP + 0.282, 0.016),
        (TOP + 0.300, 0.016),
    ]
    green = object_paint("bottle", bx, by, bottle_rings)
    lathe(bx, by, bottle_rings, green)
    canmetal = color("can_metal", (188, 191, 185))
    pull = color("can_pull", (92, 102, 99))
    cx, cy = placed(*positions[props["Facing"]][1])
    can_rings = [
        (TOP, 0.039),
        (TOP + 0.009, 0.045),
        (TOP + 0.15, 0.045),
        (TOP + 0.16, 0.039),
    ]
    canbody = object_paint("can", cx, cy, can_rings)
    lathe(cx, cy, can_rings, canbody)
    lathe(cx, cy, [(TOP + 0.158, 0.040), (TOP + 0.166, 0.040)], canmetal)
    box(cx - 0.010, cx + 0.010, cy - 0.015, cy + 0.013, TOP + 0.166, TOP + 0.169, pull)
    # Ashtray: closed annular rim around a real recessed dark bowl and floor.
    ash = color("ashtray", (163, 165, 156))
    ashdark = color("ashtray_bowl", (58, 57, 53))
    ax, ay = placed(*positions[props["Facing"]][2])
    # One closed annular tray shell, including its recessed bowl floor.
    profile = [
        (0.064, TOP),
        (0.075, TOP + 0.008),
        (0.073, TOP + 0.022),
        (0.052, TOP + 0.022),
        (0.045, TOP + 0.010),
    ]
    # Ring strips and an actual cavity floor, all connected to the outer bottom.
    tray_start = len(m.faces)
    loops = []
    for r, z in profile:
        loops.append(
            [
                (
                    ax + r * math.cos(i * math.tau / 16),
                    ay + r * math.sin(i * math.tau / 16),
                    z,
                )
                for i in range(16)
            ]
        )
    m.face(loops[0][::-1], ash, [(0.5, 0.5)] * 16)
    for j in range(len(loops) - 1):
        for i in range(16):
            ni = (i + 1) % 16
            m.face(
                [loops[j][i], loops[j][ni], loops[j + 1][ni], loops[j + 1][i]],
                ash if j < 3 else ashdark,
                [(0.5, 0.5)] * 4,
            )
    m.face(loops[-1], ashdark, [(0.5, 0.5)] * 16)
    parts.append(("recessed_ashtray", tray_start, len(m.faces)))
    for dx, dy in [(-0.016, 0.009), (0.018, -0.007), (0.005, 0.022)]:
        box(
            ax + dx - 0.008,
            ax + dx + 0.008,
            ay + dy - 0.006,
            ay + dy + 0.006,
            TOP + 0.010,
            TOP + 0.013,
            canmetal,
        )
    m.smooth({green, canbody})
    anchor_x, anchor_y = ANCHORS[props["Facing"]]
    out = m.transformed(
        {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]], dx=anchor_x, dy=anchor_y
    )
    out.authored_parts = parts
    return (
        out,
        "Purple sloped bar counter; tan slab, original front decal, open bartender recess, lower hinged cabinet, silver tread, bottle/can/recessed ashtray",
    )
