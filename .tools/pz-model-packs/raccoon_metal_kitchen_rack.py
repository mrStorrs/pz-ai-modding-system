"""Two-cell freestanding aged-metal kitchen rack, cookware and source-labelled containers."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_bar_" + str(i) for i in range(52, 56)}
PREFIX = "metal_kitchen_rack_"
K = 78.383666
X0, X1 = -0.21875, 1.28125
Y0, Y1 = -0.3875, 0.40625
LEVELS = (0.08, 0.68, 1.28, 1.88, 2.48)
GROUPS = {
    "S": ["shisan_bar_52", "shisan_bar_53"],
    "E": ["shisan_bar_54", "shisan_bar_55"],
}
CELLS = {"S": ((0, 0), (1, 0)), "E": ((0, 0), (0, 1))}
BOTTLES = [
    (-0.13, 0.05, 0.43, "brown"),
    (0.03, 0.075, 0.46, "gold"),
    (0.19, 0.075, 0.43, "brown"),
    (0.35, 0.08, 0.46, "gold"),
    (0.54, 0.08, 0.44, "brown"),
    (0.70, 0.085, 0.44, "green"),
    (0.88, 0.10, 0.46, "gold"),
    (1.10, 0.10, 0.43, "brown"),
    (1.05, -0.11, 0.47, "gold"),
]
STACKS = [(0.07, 0.24, 0.34), (0.20, 0.20, 0.28), (0.34, 0.25, 0.30)]
CANS = [(0.82, 0.10, 0.27), (0.99, 0.10, 0.31), (1.14, 0.10, 0.29)]


def world(p, facing):
    x, y, z = p
    return (y - 0.0078125, 1.0703125 - x, z) if facing == "E" else p


def shade(n, facing):
    x, y, z = n
    if facing == "E":
        x, y = y, -x
    return 0.65 + 0.35 * max(0, 0.3 * x + 0.4 * y + 0.8660254 * z)


def build_whole(facing, images, art):
    if not NAMES.issubset(art):
        raise ValueError("Metal kitchenRack needs all four original grid sprites")
    canvases = {}
    for f, names in GROUPS.items():
        canvas = Image.new("RGBA", (320, 320))
        ordered = names if f == "S" else names[::-1]
        for n in ordered:
            v, im = art[n]
            gx, gy = (
                (int(n.rsplit("_", 1)[1]) - 52, 0)
                if f == "S"
                else (0, 1 if n.endswith("54") else 0)
            )
            canvas.alpha_composite(
                im, (80 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy))
            )
        canvases[f] = canvas

    def raw(p, f=None):
        f = f or facing
        x, y, z = world(p, f)
        px = int(144 + 64 * (x - y))
        py = int(224 + 32 * (x + y) - K * z)
        return (
            canvases[f].getpixel((px, py))
            if 0 <= px < 320 and 0 <= py < 320
            else (0, 0, 0, 0)
        )

    def color(label, rgb):
        k = PREFIX + label
        if k not in images:
            images[k] = Image.new("RGBA", (4, 4), (*rgb, 255))
        return k

    def gain(c, n, f=None):
        factor = 1 / shade(n, f or facing)
        return tuple(min(255, round(v * factor)) for v in c[:3])

    def recover(label, size, point, normal=(0, 0, 1), accept=lambda c, p: True, f=None):
        k = PREFIX + label
        if k in images:
            return k
        w, h = size
        valid = {}
        for iy in range(h):
            for ix in range(w):
                p = point(ix / (w - 1), iy / (h - 1))
                c = raw(p, f)
                if c[3] >= 225 and accept(c, p):
                    valid[ix, iy] = gain(c, normal, f)
        if not valid:
            raise ValueError("No source finish in physical footprint " + label)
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
        images[k] = out
        return k

    curved_metal = color("curved_metal", (145, 150, 145))
    metal = color("metal", (181, 185, 176))
    dark = color("dark_cookware", (29, 32, 30))
    cream = color("cream", (197, 184, 151))
    tan = color("tray", (171, 151, 114))
    red = color("red_handle", (135, 39, 28))
    sx0, sx1 = X0 - 0.025, X1 + 0.025
    sy0, sy1 = Y0 - 0.025, Y1 + 0.025
    shelfkeys = []
    for i, z in enumerate(LEVELS):

        def valid(c, p, i=i):
            if i == 4:
                return True
            if min(c[:3]) < 30 or max(c[:3]) - min(c[:3]) > 50:
                return False
            if i == 3:
                return p[1] > 0.24
            if i == 2:
                return p[0] < 0.45
            return p[1] > 0.34

        shelfkeys.append(
            recover(
                f"{facing}_shelf_{i}",
                (100, 56),
                lambda u, v, z=z: (sx0 + (sx1 - sx0) * u, sy0 + (sy1 - sy0) * v, z),
                accept=valid,
            )
        )
    # Empty metal on the middle deck supplies the observed depth falloff beneath loaded lower decks.
    empty = images[shelfkeys[2]]
    falloff = [
        sum(sum(empty.getpixel((x, y))[:3]) for x in range(100)) / 300
        for y in range(56)
    ]
    front = sum(falloff[-5:]) / 5
    for i in [0, 1]:
        key = PREFIX + f"{facing}_shelf_{i}_depth_finish"
        if key not in images:
            out = images[shelfkeys[i]].copy()
            for y in range(56):
                factor = min(1, falloff[y] / front)
                for x in range(100):
                    c = out.getpixel((x, y))
                    out.putpixel(
                        (x, y), tuple(round(v * factor) for v in c[:3]) + (255,)
                    )
            images[key] = out
        shelfkeys[i] = key
    endkeys = {}
    for sign, f in [(-1, "E"), (1, "S")]:
        x = X0 - 0.007 if sign < 0 else X1 + 0.007
        endkeys[sign] = recover(
            "original_end_" + str(sign),
            (56, 100),
            lambda u, v, x=x: (x, Y0 + 0.015 + (Y1 - Y0 - 0.03) * u, 0.03 + 1.47 * v),
            (sign, 0, 0),
            f=f,
        )
    postkey = recover(
        f"{facing}_front_post",
        (6, 128),
        lambda u, v: (X0 - 0.018 + 0.036 * u, Y1 + 0.0225, 2.455 * (1 - v)),
        (0, 1, 0),
        lambda c, p: max(c[:3]) - min(c[:3]) < 65,
    )
    wirekeys = {}
    for sign, f in [(-1, "E"), (1, "S")]:
        key = PREFIX + "wire_" + str(sign)
        if key not in images:
            colors = []
            xx = X0 if sign < 0 else X1
            for iy in range(32):
                for iz in range(18):
                    c = raw(
                        (
                            xx,
                            Y0 + 0.03 + (Y1 - Y0 - 0.06) * iy / 31,
                            1.52 + 0.30 * iz / 17,
                        ),
                        f,
                    )
                    good = (
                        (c[0] > 45 and c[1] > 40 and c[1] > c[2] * 1.10)
                        if sign < 0
                        else (
                            max(c[:3]) > 28
                            and max(c[:3]) < 110
                            and max(c[:3]) - min(c[:3]) < 45
                        )
                    )
                    if c[3] >= 225 and good:
                        colors.append(gain(c, (sign, 0, 0), f))
            if not colors:
                raise ValueError("No original perforation wire finish")
            rgb = tuple(
                round(sum(c[j] for c in colors) / len(colors)) for j in range(3)
            )
            images[key] = Image.new("RGBA", (4, 4), (*rgb, 255))
        wirekeys[sign] = key
    m = Mesh()
    parts = []
    boxes = []

    def box(x0, x1, y0, y1, z0, z1, key, label, structural=False):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, key)
        for i in range(start, len(m.faces)):
            ps, k, u = m.faces[i]
            m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append((label, start, len(m.faces)))
        if structural:
            boxes.append((x0, x1, y0, y1, z0, z1))
        return start

    def face_material(start, axis, value, key, uv):
        for i in range(start, len(m.faces)):
            ps, k, u = m.faces[i]
            if all(abs(p[axis] - value) < 1e-8 for p in ps):
                m.faces[i] = (ps, key, [uv(*p) for p in ps])

    def seg(a, b, r, key, label, sides=10):
        key = curved_metal if key == metal else key
        start = len(m.faces)
        m.segment(a, b, r, key, sides)
        parts.append((label, start, len(m.faces)))

    def lathe(profile, key, label, point=lambda p: p, segment_keys=None, sides=20):
        start = len(m.faces)
        rows = [
            [
                (
                    r * math.cos(i * math.tau / sides),
                    r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            for r, z in profile
        ]
        for j in range(len(rows) - 1):
            a, b = rows[j], rows[j + 1]
            ra, za = profile[j]
            rb, zb = profile[j + 1]
            k = segment_keys.get(j, key) if segment_keys else key
            if k == metal:
                k = curved_metal
            for i in range(sides):
                ni = (i + 1) % sides
                if ra == 0:
                    ps = [a[i], b[ni], b[i]]
                    uv = [
                        (0.5, j / (len(rows) - 1)),
                        ((i + 1) / sides, (j + 1) / (len(rows) - 1)),
                        (i / sides, (j + 1) / (len(rows) - 1)),
                    ]
                elif rb == 0:
                    ps = [a[i], a[ni], b[i]]
                    uv = [
                        (i / sides, j / (len(rows) - 1)),
                        ((i + 1) / sides, j / (len(rows) - 1)),
                        (0.5, (j + 1) / (len(rows) - 1)),
                    ]
                else:
                    ps = [a[i], a[ni], b[ni], b[i]]
                    uv = [
                        (i / sides, j / (len(rows) - 1)),
                        ((i + 1) / sides, j / (len(rows) - 1)),
                        ((i + 1) / sides, (j + 1) / (len(rows) - 1)),
                        (i / sides, (j + 1) / (len(rows) - 1)),
                    ]
                m.face([point(p) for p in ps], k, uv)
        parts.append((label, start, len(m.faces)))
        return start

    # Four grounded corner posts and five independently supported horizontal decks.
    for x in [X0, X1]:
        for y in [Y0, Y1]:
            start = box(
                x - 0.0225,
                x + 0.0225,
                y - 0.0225,
                y + 0.0225,
                0,
                2.455,
                metal,
                f"post_{x}_{y}",
                True,
            )
            if y == Y1:
                face_material(
                    start,
                    1,
                    y + 0.0225,
                    postkey,
                    lambda xx, yy, zz: ((xx - x + 0.0225) / 0.045, 1 - zz / 2.455),
                )
    for i, z in enumerate(LEVELS):
        start = box(sx0, sx1, sy0, sy1, z - 0.05, z, metal, "shelf_" + str(i), True)
        face_material(
            start,
            2,
            z,
            shelfkeys[i],
            lambda x, y, zz: ((x - sx0) / (sx1 - sx0), (y - sy0) / (sy1 - sy0)),
        )
    for sign, x in [(-1, X0), (1, X1)]:
        start = box(
            x - 0.007,
            x + 0.007,
            Y0 + 0.015,
            Y1 - 0.015,
            0.03,
            1.50,
            metal,
            "solid_end_" + str(sign),
            True,
        )
        face_material(
            start,
            0,
            x + sign * 0.007,
            endkeys[sign],
            lambda xx, y, z: ((y - Y0 - 0.015) / (Y1 - Y0 - 0.03), (z - 0.03) / 1.47),
        )
        wire = wirekeys[sign]
        for i in range(15):
            y = Y0 + 0.015 + (Y1 - Y0 - 0.03) * i / 14
            box(
                x - 0.003,
                x + 0.003,
                y - 0.0035,
                y + 0.0035,
                1.497,
                2.433,
                wire,
                f"mesh_vertical_{sign}_{i}",
            )
        for i in range(19):
            z = 1.50 + 0.93 * i / 18
            box(
                x + min(sign * 0.002, sign * 0.008),
                x + max(sign * 0.002, sign * 0.008),
                Y0 + 0.012,
                Y1 - 0.012,
                z - 0.0035,
                z + 0.0035,
                wire,
                f"mesh_horizontal_{sign}_{i}",
            )
    camera = (0.612372, 0.612372, 0.5) if facing == "S" else (-0.612372, 0.612372, 0.5)

    def blocked(p):
        for x0, x1, y0, y1, z0, z1 in boxes:
            lo, hi = 1e-4, 100
            for value, d, a, b in zip(p, camera, (x0, y0, z0), (x1, y1, z1)):
                if abs(d) < 1e-12:
                    if not a <= value <= b:
                        hi = -1
                        break
                else:
                    aa, bb = (a - value) / d, (b - value) / d
                    lo = max(lo, min(aa, bb))
                    hi = min(hi, max(aa, bb))
            if hi > lo:
                return True
        return False

    def painted_profile(label, profile, point, kind, base):
        key = PREFIX + f"{facing}_{label}"
        if key in images:
            return key
        w, h = 32, max(48, (len(profile) - 1) * 8)
        out = Image.new("RGBA", (w, h))
        for iy in range(h):
            t = iy / (h - 1) * (len(profile) - 1)
            j = min(len(profile) - 2, int(t))
            f = t - j
            ra, za = profile[j]
            rb, zb = profile[j + 1]
            r = ra + (rb - ra) * f
            z = za + (zb - za) * f
            dr, dz = rb - ra, zb - za
            for ix in range(w):
                a = 0 if ix == w - 1 else ix / (w - 1) * math.tau
                co, si = math.cos(a), math.sin(a)
                p = point((r * co, r * si, z))
                p2 = point((r * co + dz * co, r * si + dz * si, z - dr))
                nn = [p2[k] - p[k] for k in range(3)]
                length = math.sqrt(sum(q * q for q in nn))
                nn = tuple(q / length for q in nn) if length > 1e-12 else (0, 0, 1)
                c = raw(p)
                valid = (
                    c[3] >= 225
                    and sum(nn[k] * camera[k] for k in range(3)) > 0
                    and not blocked(p)
                )
                if kind == "glass":
                    valid = valid and (
                        max(c[:3]) < 85 or c[0] - c[2] > 15 or c[1] - c[2] > 15
                    )
                elif kind == "orange":
                    valid = valid and (
                        c[0] > c[1] * 1.12
                        or (c[0] > 100 and c[1] > 90 and c[2] < c[1] * 0.9)
                    )
                elif kind == "red":
                    valid = valid and (
                        c[0] > c[1] * 1.25 or (min(c[:3]) > 90 and c[0] > c[2] * 1.08)
                    )
                else:
                    valid = valid and max(c[:3]) < 160
                rgb = gain(c, nn) if valid else base
                correction = {
                    "glass": 1.095 if facing == "S" else 1.18,
                    "orange": 1.003 if facing == "S" else 1.045,
                    "red": 1.085 if facing == "S" else 1.003,
                }.get(kind, 1)
                rgb = tuple(min(255, round(v * correction)) for v in rgb)
                out.putpixel((ix, iy), (*rgb, 255))
        images[key] = out
        return key

    roundkeys = {curved_metal}
    # Nine observed bottle bodies; their original labels are sampled onto circular facets.
    for i, (cx, cy, h, kind) in enumerate(BOTTLES):
        z = LEVELS[3]
        r = 0.045
        profile = [
            (0, z),
            (r * 0.88, z),
            (r, z + 0.012),
            (r, z + h * 0.64),
            (r * 0.43, z + h * 0.79),
            (r * 0.31, z + h * 0.95),
            (r * 0.36, z + h),
            (0, z + h),
        ]
        point = lambda p, cx=cx, cy=cy: (cx + p[0], cy + p[1], p[2])
        base = {"brown": (37, 24, 18), "gold": (97, 90, 27), "green": (26, 41, 25)}[
            kind
        ]
        key = painted_profile("bottle_" + str(i), profile, point, "glass", base)
        lathe(profile, key, "bottle_" + str(i), point, sides=16)
        roundkeys.add(key)

    # Thick-walled open cookware; local circular sections are rotated in object space.
    def bowl(label, cx, cy, base_z, radius, theta, azimuth=35):
        profile = [
            (0, 0),
            (0.30 * radius, 0),
            (0.62 * radius, 0.030),
            (0.65 * radius, 0.035),
            (0.68 * radius, 0.042),
            (0.88 * radius, 0.10),
            (radius, 0.20),
            (1.02 * radius, 0.23),
            (0.94 * radius, 0.23),
            (0.86 * radius, 0.16),
            (0.68 * radius, 0.075),
            (0.28 * radius, 0.025),
            (0, 0.025),
        ]
        co, si = math.cos(math.radians(theta)), math.sin(math.radians(theta))

        def rotated(p):
            x, y, z = p
            xx = x * co + z * si
            zz = -x * si + z * co
            a = math.radians(azimuth)
            return (
                xx * math.cos(a) - y * math.sin(a),
                xx * math.sin(a) + y * math.cos(a),
                zz,
            )

        local = [
            rotated(
                (rr * math.cos(i * math.tau / 20), rr * math.sin(i * math.tau / 20), zz)
            )
            for rr, zz in profile
            for i in range(20)
        ]
        lift = base_z - min(p[2] for p in local)
        point = lambda p: (cx + rotated(p)[0], cy + rotated(p)[1], lift + rotated(p)[2])
        key = painted_profile(label, profile, point, "pan", (32, 36, 34))
        lathe(profile, key, label, point, {3: metal, 6: metal, 7: metal}, sides=20)
        roundkeys.add(key)
        return point

    top_pan = bowl(
        "upper_tilted_pan",
        1.00,
        0.21,
        LEVELS[2],
        0.30,
        -50 if facing == "S" else -10,
        35 if facing == "S" else 0,
    )
    main_pan = bowl(
        "lower_wok",
        0.57,
        0.18,
        LEVELS[1],
        0.32,
        -40 if facing == "S" else 0,
        35 if facing == "S" else 0,
    )
    # The small ladle rests inside the larger bowl, with its handle joined to its scoop.
    scoop = main_pan((0, 0.17, 0.076))
    start = len(m.faces)
    m.ellipsoid(*scoop, 0.050, 0.035, 0.018, curved_metal, 12, 5)
    parts.append(("ladle_scoop", start, len(m.faces)))
    seg(scoop, main_pan((0.015, -0.31, 0.23)), 0.006, metal, "ladle_handle", 10)
    potz = LEVELS[1]
    profile = [
        (0, potz),
        (0.075, potz),
        (0.085, potz + 0.15),
        (0.073, potz + 0.15),
        (0.067, potz + 0.025),
        (0, potz + 0.025),
    ]
    lathe(
        profile,
        metal,
        "small_saucepan",
        lambda p: (-0.055 + p[0], -0.13 + p[1], p[2]),
        sides=16,
    )
    # Shallow circular pan/lid with the source's red handle, clear of the rear post.
    z = LEVELS[1]
    profile = [(0, z), (0.16, z), (0.18, z + 0.018), (0.18, z + 0.035), (0, z + 0.035)]
    point = lambda p: (0.96 + p[0], -0.11 + p[1], p[2])
    key = painted_profile("flat_pan", profile, point, "pan", (66, 68, 64))
    lathe(profile, key, "flat_pan", point, sides=20)
    roundkeys.add(key)
    seg(
        (0.96, -0.24, z + 0.025),
        (0.96, -0.30, z + 0.025),
        0.012,
        metal,
        "flat_pan_handle_stem",
        8,
    )
    box(0.937, 0.983, -0.36, -0.285, z + 0.012, z + 0.042, red, "flat_pan_red_grip")
    # Orange striped/ribbed cylindrical stacks and two loose cream dishes.
    for i, (cx, cy, h) in enumerate(STACKS):
        z = LEVELS[0]
        profile = [(0, z), (0.041, z)]
        rings = 5
        for j in range(rings):
            zz = z + (j + 1) * h / rings
            r = 0.046 + 0.009 * (j + 1) / rings
            profile.extend([(r, zz - 0.010), (r + 0.004, zz - 0.006), (r, zz)])
        profile.extend([(0.042, z + h), (0.038, z + h - 0.020), (0, z + h - 0.020)])
        point = lambda p, cx=cx, cy=cy: (cx + p[0], cy + p[1], p[2])
        key = painted_profile(
            "orange_stack_" + str(i), profile, point, "orange", (190, 83, 20)
        )
        lathe(profile, key, "orange_stack_" + str(i), point, sides=16)
        roundkeys.add(key)
    for i, (cx, cy) in enumerate([(-0.08, 0.30), (0.39, 0.36)]):
        z = LEVELS[0]
        profile = [
            (0, z),
            (0.035, z),
            (0.05, z + 0.025),
            (0.05, z + 0.040),
            (0.040, z + 0.040),
            (0.030, z + 0.014),
            (0, z + 0.014),
        ]
        lathe(
            profile,
            cream,
            "loose_cream_dish_" + str(i),
            lambda p, cx=cx, cy=cy: (cx + p[0], cy + p[1], p[2]),
            sides=16,
        )
        roundkeys.add(cream)
    # Low open beige bin, with real bottom and four separate walls around three red containers.
    z = LEVELS[0]
    box(0.66, 1.25, -0.02, 0.27, z, z + 0.025, tan, "tray_bottom")
    box(0.69, 1.22, -0.02, 0.01, z + 0.020, z + 0.175, tan, "tray_back")
    box(0.69, 1.22, 0.24, 0.27, z + 0.020, z + 0.100, tan, "tray_front")
    for x in [0.66, 1.22]:
        start = len(m.faces)
        ring = [
            (-0.02, z + 0.020),
            (0.27, z + 0.020),
            (0.27, z + 0.100),
            (-0.02, z + 0.175),
        ]
        m.face([(x, y, zz) for y, zz in ring[::-1]], tan, [(0.5, 0.5)] * 4)
        m.face([(x + 0.03, y, zz) for y, zz in ring], tan, [(0.5, 0.5)] * 4)
        for (y, zz), (a, b) in zip(ring, ring[1:] + ring[:1]):
            m.face(
                [(x, y, zz), (x, a, b), (x + 0.03, a, b), (x + 0.03, y, zz)],
                tan,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
        parts.append(("tray_side", start, len(m.faces)))
    for i, (cx, cy, h) in enumerate(CANS):
        z = LEVELS[0] + 0.025
        profile = [
            (0, z),
            (0.047, z),
            (0.052, z + 0.012),
            (0.052, z + h - 0.012),
            (0.045, z + h),
            (0, z + h),
        ]
        point = lambda p, cx=cx, cy=cy: (cx + p[0], cy + p[1], p[2])
        key = painted_profile(
            "red_container_" + str(i), profile, point, "red", (143, 42, 29)
        )
        lathe(profile, key, "red_container_" + str(i), point, sides=16)
        roundkeys.add(key)
    m.smooth(roundkeys)
    out = m.transformed(270, dx=-0.0078125, dy=1.0703125) if facing == "E" else m
    out.authored_parts = parts
    out.round_keys = roundkeys
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Original four-sprite artwork required")
    facing = props["Facing"]
    whole = build_whole(facing, images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = CELLS[facing]
    out = partition(whole.transformed(dx=-gx, dy=-gy), p)
    out.smooth(whole.round_keys)
    return (
        out,
        "Two-cell aged metal kitchen rack: five decks, lower sheet sides, open upper mesh, original-labelled bottles, cookware, ribbed stacks and a red-container tray; four grounded posts",
    )
