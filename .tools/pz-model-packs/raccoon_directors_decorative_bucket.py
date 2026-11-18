"""Observed wooden display pedestal and sculpted horned animal-head ornament."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd4_40"}
PREFIX = "directors_decorative_bucket_"
K = 78.383666
CX, CY = 0.265625, -0.078125
U = (2**-0.5, -(2**-0.5), 0)
V = (0.3535533906, 0.3535533906, -0.8660254038)
CAM = (0.6123724357, 0.6123724357, 0.5)


def point(px, py, depth=0.38):
    u = (px - 86) / 90.509668
    v = (py - 230) / 90.509668
    return tuple(
        (CX, CY, 0)[j] + u * U[j] + v * V[j] + depth * CAM[j] for j in range(3)
    )


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = Mesh()
    parts = []

    def color(label, c):
        k = PREFIX + label
        if k not in images:
            images[k] = Image.new("RGBA", (4, 4), (*c, 255))
        return k

    def raw(x, y):
        ix, iy = int(x - values[4]), int(y - values[5])
        return (
            image.getpixel((ix, iy))
            if 0 <= ix < image.width and 0 <= iy < image.height
            else (0, 0, 0, 0)
        )

    def inside(p, poly):
        x, y = p
        flag = False
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
                b[1] - a[1]
            ) + a[0]:
                flag = not flag
        return flag

    def texture(label, bounds, accept):
        key = PREFIX + label
        if key in images:
            return key
        x0, y0, x1, y1 = bounds
        w, h = x1 - x0 + 1, y1 - y0 + 1
        seed = {}
        for j in range(h):
            for i in range(w):
                c = raw(x0 + i, y0 + j)
                if c[3] >= 220 and accept(x0 + i, y0 + j, c):
                    seed[i, j] = c[:3]
        if not seed:
            raise ValueError(label)
        queue = deque(seed)
        while queue:
            i, j = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = i + dx, j + dy
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in seed:
                    seed[p] = seed[i, j]
                    queue.append(p)
        im = Image.new("RGBA", (w, h))
        for p, c in seed.items():
            im.putpixel(p, (*c, 255))
        images[key] = im
        return key

    bodypoly = [
        (37, 145),
        (46, 141),
        (50, 132),
        (56, 132),
        (63, 139),
        (67, 138),
        (70, 128),
        (77, 128),
        (83, 134),
        (89, 135),
        (96, 142),
        (103, 151),
        (102, 171),
        (95, 176),
        (72, 173),
        (73, 163),
        (61, 156),
        (48, 152),
        (38, 151),
    ]
    skin = texture(
        "original_animal_finish",
        (36, 126, 105, 177),
        lambda x, y, c: inside((x, y), bodypoly) and c[0] > c[2] * 1.15,
    )
    wood = texture(
        "original_wood",
        (66, 180, 104, 230),
        lambda x, y, c: 70 <= x <= 98
        and 185 <= y <= 224
        and c[0] > c[1] * 1.35
        and c[1] > c[2] * 1.05,
    )
    horn = texture(
        "original_horn",
        (48, 98, 101, 137),
        lambda x, y, c: max(c[:3]) < 77 and c[0] > c[2],
    )
    ear = texture(
        "original_pale_ear",
        (50, 120, 57, 137),
        lambda x, y, c: 51 <= x <= 55 and 122 <= y <= 130 and c[0] > 120 and c[1] > 90,
    )
    dark = color("rim_shadow", (60, 24, 9))

    def mark(label, fun):
        a = len(m.faces)
        fun()
        parts.append((label, a, len(m.faces)))
        return a, len(m.faces)

    def painted(a, b, key, bounds):
        x0, y0, x1, y1 = bounds
        for fi in range(a, b):
            ps, old, uv = m.faces[fi]
            new = []
            for p in ps:
                px, py = project(p)
                new.append(
                    (
                        max(0, min(1, (px - x0) / (x1 - x0))),
                        max(0, min(1, (py - y0) / (y1 - y0))),
                    )
                )
            # Per-face lighting compensation preserves the original photographed surface brightness.
            aa = [ps[1][j] - ps[0][j] for j in range(3)]
            bb = [ps[2][j] - ps[0][j] for j in range(3)]
            n = [
                aa[1] * bb[2] - aa[2] * bb[1],
                aa[2] * bb[0] - aa[0] * bb[2],
                aa[0] * bb[1] - aa[1] * bb[0],
            ]
            l = math.sqrt(sum(v * v for v in n))
            shade = 0.65 + 0.35 * max(
                0, sum(n[j] / l * (0.3, 0.4, 0.8660254)[j] for j in range(3))
            )
            step = round(shade * 24) / 24
            target = key + "_" + str(round(step * 24))
            if target not in images:
                im = images[key].copy()
                im.putdata(
                    [
                        (*[min(255, round(v / step)) for v in c[:3]], 255)
                        for c in im.getdata()
                    ]
                )
                images[target] = im
            m.faces[fi] = (ps, target, new)

    # Faceted timber column with substantial molded foot and crown, no painted shadow geometry.
    for label, z, r0, r1, h in [
        ("foot", 0, 0.202, 0.196, 0.085),
        ("foot_bead", 0.075, 0.196, 0.188, 0.046),
        ("column", 0.11, 0.168, 0.168, 0.60),
        ("upper_bead", 0.70, 0.192, 0.208, 0.048),
        ("upper_rim", 0.74, 0.208, 0.200, 0.052),
    ]:
        a, b = mark(
            label,
            lambda z=z, r0=r0, r1=r1, h=h: m.frustum(CX, CY, z, r0, r1, h, dark, 12),
        )
        if label in ("column",):
            painted(a, b, wood, (66, 180, 104, 230))
        else:
            bounds = (66, 225, 104, 250) if z < 0.2 else (65, 169, 105, 189)
            molding = texture(
                "original_" + label,
                bounds,
                lambda x, y, c: c[0] > c[1] * 1.35 and c[1] > c[2] * 1.05,
            )
            painted(a, b, molding, bounds)
    # Recessed dark insert is concealed where the ornament fills the crown.
    a, b = mark(
        "filled_insert", lambda: m.frustum(CX, CY, 0.758, 0.192, 0.192, 0.018, dark, 16)
    )

    def loft(label, path, radii, depths, key, bounds, sides=10):
        a = len(m.faces)
        rows = []
        for i, ((px, py), r, d) in enumerate(zip(path, radii, depths)):
            before = path[max(0, i - 1)]
            after = path[min(len(path) - 1, i + 1)]
            dx, dy = after[0] - before[0], after[1] - before[1]
            le = math.hypot(dx, dy)
            nx, ny = -dy / le, dx / le
            rows.append(
                [
                    point(
                        px + nx * r * math.cos(j * math.tau / sides),
                        py + ny * r * math.cos(j * math.tau / sides),
                        d
                        + min(0.11, max(0.004, r / 90.509668 * 0.75))
                        * math.sin(j * math.tau / sides),
                    )
                    for j in range(sides)
                ]
            )
        m.face(rows[0][::-1], key)
        m.face(rows[-1], key)
        for ra, rb in zip(rows, rows[1:]):
            for j in range(sides):
                k = (j + 1) % sides
                m.face([ra[j], ra[k], rb[k]], key)
                m.face([ra[j], rb[k], rb[j]], key)
        # Orient closed loft outward by actual signed volume.
        vol = sum(
            sum(
                ps[0][j]
                * (
                    ps[i][(j + 1) % 3] * ps[i + 1][(j + 2) % 3]
                    - ps[i][(j + 2) % 3] * ps[i + 1][(j + 1) % 3]
                )
                for j in range(3)
            )
            / 6
            for ps, k, u in m.faces[a:]
            for i in range(1, len(ps) - 1)
        )
        if vol < 0:
            for fi in range(a, len(m.faces)):
                ps, k, u = m.faces[fi]
                m.faces[fi] = (ps[::-1], k, u[::-1])
        parts.append((label, a, len(m.faces)))
        painted(a, len(m.faces), key, bounds)

    # Two distinct long-snouted heads and swept necks, rather than a textured flat silhouette.
    loft(
        "left_neck_head",
        [(84, 169), (79, 159), (67, 152), (57, 146), (51, 145), (40, 150)],
        [8, 8, 7, 7, 6, 2.9],
        [0.38, 0.40, 0.43, 0.45, 0.46, 0.46],
        skin,
        (36, 126, 105, 177),
        12,
    )
    loft(
        "right_neck_head",
        [(86, 169), (91, 156), (90, 146), (81, 139), (75, 133), (66, 144)],
        [7, 10, 11, 8, 6, 2.7],
        [0.31, 0.32, 0.32, 0.40, 0.45, 0.46],
        skin,
        (36, 126, 105, 177),
        12,
    )
    loft(
        "left_skull",
        [(55, 145), (55, 138), (55, 135)],
        [5.5, 4.5, 1.5],
        [0.45] * 3,
        skin,
        (36, 126, 105, 177),
        12,
    )
    # Pointed finite ears occupy the original pale ear silhouettes.
    loft(
        "left_ear",
        [(55, 137), (53, 130), (52, 123)],
        [1.7, 1.5, 0.5],
        [0.43, 0.43, 0.43],
        ear,
        (50, 120, 57, 137),
        8,
    )
    loft(
        "right_ear",
        [(77, 133), (82, 131), (84, 132)],
        [2.7, 2.7, 0.7],
        [0.41, 0.41, 0.41],
        skin,
        (36, 126, 105, 177),
        8,
    )
    loft(
        "swept_horn_left",
        [(54, 136), (58, 130), (63, 123), (69, 117), (74, 108), (76, 100)],
        [1.7, 1.5, 1.4, 1.2, 0.8, 0.25],
        [0.44] * 6,
        horn,
        (48, 98, 101, 137),
        8,
    )
    loft(
        "swept_horn_right",
        [(76, 130), (81, 127), (87, 124), (92, 120), (93, 115), (91, 108)],
        [1.65, 1.5, 1.35, 1.25, 0.9, 0.25],
        [0.40] * 6,
        horn,
        (48, 98, 101, 137),
        8,
    )
    loft(
        "left_horn_branch",
        [(54, 136), (60, 132), (65, 128), (69, 125)],
        [1.4, 1.35, 1.2, 0.7],
        [0.45] * 4,
        horn,
        (48, 98, 101, 137),
        8,
    )
    loft(
        "near_horn_root",
        [(74, 132), (72, 125), (69, 121), (67, 118)],
        [1.8, 1.9, 1.5, 0.8],
        [0.47] * 4,
        skin,
        (36, 126, 105, 177),
        8,
    )
    # The pale source strands are subpixel-covered geometry; hidden roots enter the occupied timber core.
    gold = color("original_gold_strands", (170, 122, 55))
    strands = [
        [(89, 137), (89, 131), (89, 125)],
        [(93, 138), (93, 133), (93, 127)],
        [(96, 139), (99, 132), (102, 126)],
        [(99, 142), (105, 133), (110, 126)],
        [(101, 145), (108, 135), (115, 126)],
        [(103, 150), (107, 146), (111, 142)],
        [(103, 154), (109, 148), (115, 143)],
        [(100, 163), (106, 164), (111, 167), (114, 170)],
    ]
    for si, visible in enumerate(strands):
        path = [point(86, 174, 0.21)] + [point(x, y, 0.21) for x, y in visible]
        a = len(m.faces)
        rows = []
        for i, c in enumerate(path):
            q = path[max(0, i - 1)]
            r = path[min(len(path) - 1, i + 1)]
            t = [r[j] - q[j] for j in range(3)]
            le = math.sqrt(sum(v * v for v in t))
            t = [v / le for v in t]
            helper = (0, 0, 1) if abs(t[2]) < 0.9 else (1, 0, 0)
            u = [
                t[1] * helper[2] - t[2] * helper[1],
                t[2] * helper[0] - t[0] * helper[2],
                t[0] * helper[1] - t[1] * helper[0],
            ]
            le = math.sqrt(sum(v * v for v in u))
            u = [v / le for v in u]
            v = [
                t[1] * u[2] - t[2] * u[1],
                t[2] * u[0] - t[0] * u[2],
                t[0] * u[1] - t[1] * u[0],
            ]
            radius = 0.0010 - (0.0003 * i / (len(path) - 1))
            rows.append(
                [
                    tuple(
                        c[j]
                        + radius
                        * (
                            u[j] * math.cos(k * math.tau / 6)
                            + v[j] * math.sin(k * math.tau / 6)
                        )
                        for j in range(3)
                    )
                    for k in range(6)
                ]
            )
        m.face(rows[0][::-1], gold)
        m.face(rows[-1], gold)
        for ra, rb in zip(rows, rows[1:]):
            for j in range(6):
                k = (j + 1) % 6
                m.face([ra[j], ra[k], rb[k]], gold)
                m.face([ra[j], rb[k], rb[j]], gold)
        vol = sum(
            sum(
                ps[0][j]
                * (
                    ps[i][(j + 1) % 3] * ps[i + 1][(j + 2) % 3]
                    - ps[i][(j + 2) % 3] * ps[i + 1][(j + 1) % 3]
                )
                for j in range(3)
            )
            / 6
            for ps, k, u in m.faces[a:]
            for i in range(1, len(ps) - 1)
        )
        if vol < 0:
            for fi in range(a, len(m.faces)):
                ps, k, u = m.faces[fi]
                m.faces[fi] = (ps[::-1], k, u[::-1])
        parts.append(("gold_strand_" + str(si), a, len(m.faces)))
    m.authored_parts = parts
    return (
        m,
        "Original faceted wooden display pedestal with two sculpted long-snouted horned heads, pale ears and finite source-visible gold strands; hidden reverse anatomy inferred from the sole source view",
    )
