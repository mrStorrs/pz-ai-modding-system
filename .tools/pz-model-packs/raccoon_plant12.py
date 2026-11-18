"""Source-shaped crooked woody plant with fine curved foliage and a dark tapered pot."""

import math
from collections import deque
from functools import lru_cache
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_plant_49"}
PREFIX = "plant12_"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
CX, CY = 0.01, 0
TOP = 0.30
SOIL = 0.275
# Source bud centers, source-visible lobe tips, and independent crown depth.
CROWNS = [
    (
        (56, 121),
        [(53, 115), (57, 115), (61, 119), (63, 123), (59, 127), (53, 125), (50, 120)],
        -0.12,
    ),
    (
        (79, 123),
        [
            (79, 110),
            (81, 115),
            (85, 119),
            (87, 123),
            (85, 128),
            (80, 128),
            (74, 124),
            (75, 118),
        ],
        -0.16,
    ),
    (
        (59, 130),
        [
            (55, 123),
            (61, 125),
            (65, 129),
            (67, 133),
            (62, 137),
            (56, 136),
            (52, 132),
            (51, 126),
        ],
        -0.02,
    ),
    (
        (50, 140),
        [
            (48, 131),
            (52, 132),
            (57, 137),
            (57, 141),
            (53, 146),
            (46, 148),
            (42, 145),
            (43, 140),
            (44, 135),
        ],
        0.08,
    ),
    (
        (67, 146),
        [
            (65, 137),
            (69, 136),
            (72, 142),
            (73, 147),
            (70, 153),
            (66, 157),
            (61, 153),
            (61, 146),
            (63, 141),
        ],
        0.12,
    ),
    (
        (80, 139),
        [(79, 132), (84, 131), (86, 137), (86, 143), (81, 146), (77, 143), (74, 138)],
        -0.08,
    ),
    (
        (44, 162),
        [
            (41, 154),
            (46, 154),
            (50, 158),
            (51, 162),
            (49, 167),
            (46, 171),
            (40, 172),
            (38, 168),
            (38, 160),
        ],
        0.20,
    ),
    (
        (54, 162),
        [(51, 154), (55, 155), (58, 159), (57, 164), (54, 166), (50, 166), (48, 162)],
        0.08,
    ),
    (
        (92, 157),
        [
            (92, 145),
            (96, 148),
            (98, 152),
            (96, 158),
            (92, 163),
            (88, 163),
            (86, 159),
            (86, 153),
            (88, 149),
        ],
        -0.06,
    ),
    (
        (80, 164),
        [
            (80, 157),
            (84, 157),
            (88, 161),
            (89, 165),
            (85, 169),
            (81, 173),
            (77, 171),
            (75, 166),
            (77, 161),
        ],
        0.10,
    ),
    (
        (65, 185),
        [
            (64, 177),
            (68, 179),
            (71, 184),
            (70, 189),
            (66, 193),
            (61, 194),
            (57, 190),
            (58, 184),
            (61, 180),
        ],
        0.27,
    ),
]
TRUNK = [
    ((65, 204), 0.01, 0.042),
    ((65, 191), 0.0, 0.039),
    ((65, 179), -0.02, 0.034),
    ((64, 167), -0.03, 0.029),
    ((67, 155), 0, 0.024),
    ((66, 145), 0, 0.019),
    ((68, 137), -0.02, 0.014),
    ((73, 132), -0.06, 0.010),
    ((79, 126), -0.16, 0.007),
]
BRANCHES = [
    (5, [((59, 133), -0.02, 0.012), ((56, 121), -0.12, 0.007)], 0),
    (6, [((59, 130), -0.02, 0.006)], 2),
    (4, [((59, 146), 0.04, 0.010), ((50, 140), 0.08, 0.006)], 3),
    (5, [((67, 146), 0.12, 0.006)], 4),
    (4, [((75, 150), -0.05, 0.008), ((80, 139), -0.08, 0.005)], 5),
    (
        3,
        [((56, 158), 0.06, 0.011), ((49, 153), 0.12, 0.008), ((44, 162), 0.20, 0.006)],
        6,
    ),
    ((6, 1), [((53, 161), 0.08, 0.006)], 7),
    (
        1,
        [
            ((76, 178), -0.04, 0.015),
            ((85, 164), -0.05, 0.010),
            ((91, 154), -0.06, 0.006),
        ],
        8,
    ),
    (2, [((76, 168), 0.04, 0.012), ((81, 164), 0.10, 0.007)], 9),
    (1, [((66, 186), 0.16, 0.014), ((65, 185), 0.27, 0.008)], 10),
]


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def unproject(px, py, d):
    q = (px - 64) / 64
    return ((d + q) / 2, (d - q) / 2, (224 + 32 * d - py) / K)


def green(c):
    r, g, b, a = c
    return a > 130 and g > 16 and g > r * 1.04 and g > b * 1.08


def blade_polygon(center, tip):
    dx, dy = tip[0] - center[0], tip[1] - center[1]
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    wid = 3.0 if length < 7 else 3.6
    dx *= 1 + 2 / length
    dy *= 1 + 2 / length
    tip = (center[0] + dx, center[1] + dy)
    return [
        center,
        (center[0] + dx * 0.35 + nx * wid, center[1] + dy * 0.35 + ny * wid),
        (
            center[0] + dx * 0.72 + nx * wid * 0.65,
            center[1] + dy * 0.72 + ny * wid * 0.65,
        ),
        tip,
        (
            center[0] + dx * 0.72 - nx * wid * 0.65,
            center[1] + dy * 0.72 - ny * wid * 0.65,
        ),
        (center[0] + dx * 0.35 - nx * wid, center[1] + dy * 0.35 - ny * wid),
    ]


@lru_cache(maxsize=4)
def source_tips(data):
    canvas = Image.frombytes("RGBA", (128, 256), data)
    coverage = Image.new("L", (128, 256))
    draw = ImageDraw.Draw(coverage)
    result = []
    for center, tips, d in CROWNS:
        for tip in tips:
            draw.polygon(blade_polygon(center, tip), fill=255)
    greens = [
        (x, y)
        for y in range(110, 197)
        for x in range(37, 99)
        if green(canvas.getpixel((x, y)))
    ]
    groups = [[] for _ in CROWNS]
    for p in greens:
        ci = min(range(len(CROWNS)), key=lambda i: math.dist(p, CROWNS[i][0]))
        groups[ci].append(p)

    def contains(p, poly):
        signs = [
            (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            for a, b in zip(poly, poly[1:] + poly[:1])
        ]
        return min(signs) >= -1e-8 or max(signs) <= 1e-8

    for ci, (center, tips, d) in enumerate(CROWNS):
        tips = list(tips)
        for extra in range(5):
            missing = [p for p in groups[ci] if not coverage.getpixel(p)]
            candidates = []
            for p in missing:
                if math.dist(p, center) < 2.5:
                    continue
                poly = blade_polygon(center, p)
                score = sum(contains((q[0] + 0.5, q[1] + 0.5), poly) for q in missing)
                candidates.append((score, math.dist(p, center), p))
            if not candidates:
                break
            tip = max(candidates)[2]
            tips.append(tip)
            draw.polygon(blade_polygon(center, tip), fill=255)
        result.append(tuple(tips))
    return tuple(result)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    m = Mesh()
    parts = []
    roundkeys = set()

    def solid(label, rgb):
        key = PREFIX + label
        if key not in images:
            images[key] = Image.new("RGBA", (3, 3), (*rgb, 255))
        return key

    def color(p):
        x, y = project(p)
        x, y = int(x), int(y)
        return (
            canvas.getpixel((x, y)) if 0 <= x < 128 and 0 <= y < 256 else (0, 0, 0, 0)
        )

    def gain(c, n):
        scale = 0.65 + 0.35 * max(0, 0.3 * n[0] + 0.4 * n[1] + 0.8660254 * n[2])
        return tuple(min(255, round(v / scale)) for v in c[:3])

    def fill(w, h, valid):
        if not valid:
            raise ValueError("No original physical-surface finish")
        q = deque(valid)
        while q:
            x, y = q.popleft()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                p = x + dx, y + dy
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in valid:
                    valid[p] = valid[x, y]
                    q.append(p)
        out = Image.new("RGBA", (w, h))
        for p, c in valid.items():
            out.putpixel(p, (*c, 255))
        return out

    def lathe(profile, key, label, sides=24, inner=None, rim=None):
        first = len(m.faces)
        for j, ((ra, za), (rb, zb)) in enumerate(zip(profile, profile[1:])):
            for i in range(sides):
                a = i * math.tau / sides
                b = (i + 1) * math.tau / sides
                p = [
                    (CX + ra * math.cos(a), CY + ra * math.sin(a), za),
                    (CX + ra * math.cos(b), CY + ra * math.sin(b), za),
                    (CX + rb * math.cos(b), CY + rb * math.sin(b), zb),
                    (CX + rb * math.cos(a), CY + rb * math.sin(a), zb),
                ]
                uv = [
                    (i / sides, za / TOP),
                    ((i + 1) / sides, za / TOP),
                    ((i + 1) / sides, zb / TOP),
                    (i / sides, zb / TOP),
                ]
                if ra == 0:
                    p = [p[0], p[2], p[3]]
                    uv = [uv[0], uv[2], uv[3]]
                elif rb == 0:
                    p = p[:3]
                    uv = uv[:3]
                m.face(
                    p,
                    (
                        rim
                        if rim and j == 5
                        else inner if inner and j in [0, 5, 6, 7, 8] else key
                    ),
                    uv,
                )
        parts.append((label, first, len(m.faces)))
        roundkeys.add(key)

    # True hollow tapered planter and solid supported soil.
    potkey = PREFIX + "original_pot"
    inner = solid("pot_inner", (49, 49, 45))
    soil = solid("soil", (31, 27, 20))
    if potkey not in images:
        w, h = 64, 48
        valid = {}
        for y in range(h):
            z = TOP * y / (h - 1)
            r = 0.10 + 0.055 * z / TOP
            for x in range(w):
                a = x / (w - 1) * math.tau
                n = (math.cos(a), math.sin(a), -0.18)
                p = (CX + r * n[0], CY + r * n[1], z)
                c = color(p)
                if (
                    n[0] + n[1] > 0.03
                    and c[3] > 220
                    and max(c[:3]) - min(c[:3]) < 25
                    and max(c[:3]) > 20
                ):
                    valid[x, y] = gain(c, n)
        images[potkey] = fill(w, h, valid)
        tex = images[potkey]
        for y in range(h):
            for x in range(w):
                a = x / (w - 1) * math.tau
                if math.cos(a) + math.sin(a) <= 0:
                    tex.putpixel(
                        (x, y), tex.getpixel(((x + (w - 1) // 2) % (w - 1), y))
                    )
        for y in range(h):
            for x in range(w):
                c = tex.getpixel((x, y))
                tex.putpixel(
                    (x, y), tuple(min(255, round(v * 1.09)) for v in c[:3]) + (255,)
                )
    profile = [
        (0, 0),
        (0.092, 0),
        (0.105, 0.025),
        (0.151, 0.278),
        (0.158, 0.287),
        (0.158, TOP),
        (0.143, TOP),
        (0.137, 0.278),
        (0.083, 0.028),
        (0, 0.028),
    ]
    rimcolors = []
    for i in range(48):
        a = i * math.tau / 48
        c = color((CX + 0.15 * math.cos(a), CY + 0.15 * math.sin(a), TOP))
        if (
            c[3] > 190
            and max(c[:3]) - min(c[:3]) < 25
            and max(c[:3]) > 50
            and not green(c)
        ):
            rimcolors.append(c)
    rgb = (
        tuple(round(sum(c[j] for c in rimcolors) / len(rimcolors)) for j in range(3))
        if rimcolors
        else (85, 86, 85)
    )
    rim = solid("original_rim", gain(rgb, (0, 0, 1)))
    lathe(profile, potkey, "planter", inner=inner, rim=rim)
    lathe([(0, 0.026), (0.083, 0.026), (0.136, SOIL), (0, SOIL)], soil, "soil")
    # Continuous variable-radius bark lofts follow actual branch centerlines.
    woodkey = PREFIX + "original_bark"
    woodmask = Image.new("L", (128, 256))
    wd = ImageDraw.Draw(woodmask)

    def tube(nodes, label, sides=10):
        first = len(m.faces)
        rows = []
        for i, (p, r) in enumerate(nodes):
            prev = nodes[max(0, i - 1)][0]
            nxt = nodes[min(len(nodes) - 1, i + 1)][0]
            axis = [nxt[j] - prev[j] for j in range(3)]
            length = math.sqrt(sum(q * q for q in axis))
            axis = [q / length for q in axis]
            ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
            u = (
                axis[1] * ref[2] - axis[2] * ref[1],
                axis[2] * ref[0] - axis[0] * ref[2],
                axis[0] * ref[1] - axis[1] * ref[0],
            )
            length = math.sqrt(sum(q * q for q in u))
            u = tuple(q / length for q in u)
            v = (
                axis[1] * u[2] - axis[2] * u[1],
                axis[2] * u[0] - axis[0] * u[2],
                axis[0] * u[1] - axis[1] * u[0],
            )
            rows.append(
                [
                    tuple(
                        p[j]
                        + r
                        * (
                            u[j] * math.cos(k * math.tau / sides)
                            + v[j] * math.sin(k * math.tau / sides)
                        )
                        for j in range(3)
                    )
                    for k in range(sides)
                ]
            )

        def face(p):
            uv = [
                ((project(q)[0] - 37 - 0.5) / 62, (project(q)[1] - 110 - 0.5) / 126)
                for q in p
            ]
            m.face(p, woodkey, uv)
            wd.polygon([project(q) for q in p], fill=255)

        face(rows[0][::-1])
        face(rows[-1])
        for a, b in zip(rows, rows[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                face([a[i], a[j], b[j], b[i]])
        parts.append((label, first, len(m.faces)))
        roundkeys.add(woodkey)

    branch_nodes = {}
    main = [
        (unproject(*p, d), r * (0.75 if i < 3 else 0.60))
        for i, (p, d, r) in enumerate(TRUNK)
    ]
    tube(main, "main_trunk", 12)
    buds = {1: unproject(79, 123, -0.16)}
    tube([main[-1], (buds[1], 0.005)], "top_bud_stem", 8)
    for start, path, ci in BRANCHES:
        parent = (
            main[start] if isinstance(start, int) else branch_nodes[start[0]][start[1]]
        )
        nodes = [(parent[0], path[0][2] * 0.65)] + [
            (unproject(*p, d), r * 0.55) for p, d, r in path
        ]
        tube(nodes, "branch_" + str(ci), 8)
        buds[ci] = nodes[-1][0]
        branch_nodes[ci] = nodes
    if woodkey not in images:
        valid = {}
        w, h = 62, 126
        for y in range(h):
            for x in range(w):
                c = canvas.getpixel((37 + x, 110 + y))
                if (
                    woodmask.getpixel((37 + x, 110 + y))
                    and c[3] > 225
                    and c[0] >= c[1] * 1.02
                    and c[1] > c[2] * 1.08
                    and max(c[:3]) > 25
                ):
                    valid[x, y] = tuple(min(255, round(v / 0.67)) for v in c[:3])
        images[woodkey] = fill(w, h, valid)
    # Individual source-positioned lanceolate lobes create each three-dimensional fine spray.
    foliage = PREFIX + "original_foliage"
    underside = PREFIX + "foliage_underside"
    fx, fy, fw, fh = 30, 103, 77, 98
    if foliage not in images:
        front = Image.new("RGBA", (fw, fh))
        rear = Image.new("RGBA", (fw, fh))
        for y in range(fh):
            for x in range(fw):
                c = canvas.getpixel((fx + x, fy + y))
                alpha = c[3] if green(c) else 0
                rgb = tuple(min(255, round(v / 0.83)) for v in c[:3])
                front.putpixel((x, y), rgb + (alpha,))
                rear.putpixel((x, y), tuple(round(v * 0.90) for v in rgb) + (alpha,))
        images[foliage] = front
        images[underside] = rear
    attachments = []
    for ci, (center, original_tips, depth) in enumerate(CROWNS):
        tips = source_tips(canvas.tobytes())[ci]
        bud = unproject(*center, depth)
        # The source bud and branch endpoint are physically joined, including the uppermost crown.
        if ci in buds and math.dist(buds[ci], bud) > 1e-6:
            tube([(buds[ci], 0.005), (bud, 0.004)], "bud_link_" + str(ci), 6)
        root = unproject(*center, depth + 0.035)
        first = len(m.faces)
        budkey = solid(
            "bud_" + str(ci),
            tuple(
                round(v / 0.8)
                for v in next(
                    (
                        canvas.getpixel((xx, yy))[:3]
                        for yy in range(int(center[1]) - 2, int(center[1]) + 3)
                        for xx in range(int(center[0]) - 2, int(center[0]) + 3)
                        if green(canvas.getpixel((xx, yy)))
                    ),
                    (38, 78, 12),
                )
            ),
        )
        m.segment(bud, root, 0.005, budkey, 6)
        parts.append(("green_petiole_" + str(ci), first, len(m.faces)))
        roundkeys.add(budkey)
        for li, tip in enumerate(tips):
            dx, dy = tip[0] - center[0], tip[1] - center[1]
            length = math.hypot(dx, dy)
            px = blade_polygon(center, tip)

            def point(x, y):
                t = ((x - center[0]) * dx + (y - center[1]) * dy) / (length * length)
                d = (
                    depth
                    + 0.035
                    + 0.15 * math.sin((li * 0.73 + ci) * 1.7) * t
                    + 0.10 * t
                    + 0.045 * math.sin(math.pi * t)
                )
                return unproject(x, y, d)

            key, back = foliage, underside
            x0, y0, w, h = fx, fy, fw, fh
            # A center ridge bends the real lobe instead of orienting all sprays as a card.
            middle = (center[0] + dx * 0.45, center[1] + dy * 0.45)
            frontpoints = [point(*p) for p in px]
            midpoint = point(*middle)
            first = len(m.faces)
            for i in range(len(px)):
                j = (i + 1) % len(px)
                src = [px[i], px[j], middle]
                pp = [frontpoints[i], frontpoints[j], midpoint]
                uv = [
                    ((x - x0 - 0.5) / (w - 1), (y - y0 - 0.5) / (h - 1)) for x, y in src
                ]
                # Screen winding points toward the source camera.
                aa = [pp[1][k] - pp[0][k] for k in range(3)]
                bb = [pp[2][k] - pp[0][k] for k in range(3)]
                normal = (
                    aa[1] * bb[2] - aa[2] * bb[1],
                    aa[2] * bb[0] - aa[0] * bb[2],
                    aa[0] * bb[1] - aa[1] * bb[0],
                )
                if sum(normal[k] * CAM[k] for k in range(3)) < 0:
                    pp.reverse()
                    uv.reverse()
                fp = [tuple(p[k] + CAM[k] * 0.001 for k in range(3)) for p in pp]
                rp = [tuple(p[k] - CAM[k] * 0.001 for k in range(3)) for p in pp]
                m.face(fp, key, uv)
                m.face(rp[::-1], back, uv[::-1])
            for ii, (a, b) in enumerate(
                zip(frontpoints, frontpoints[1:] + frontpoints[:1])
            ):
                af = tuple(a[k] + CAM[k] * 0.001 for k in range(3))
                ar = tuple(a[k] - CAM[k] * 0.001 for k in range(3))
                bf = tuple(b[k] + CAM[k] * 0.001 for k in range(3))
                br = tuple(b[k] - CAM[k] * 0.001 for k in range(3))
                ua = (
                    (px[ii][0] - x0 - 0.5) / (w - 1),
                    (px[ii][1] - y0 - 0.5) / (h - 1),
                )
                ub = (
                    (px[(ii + 1) % len(px)][0] - x0 - 0.5) / (w - 1),
                    (px[(ii + 1) % len(px)][1] - y0 - 0.5) / (h - 1),
                )
                m.face([af, bf, br, ar], key, [ua, ub, ub, ua])
            parts.append((f"crown_{ci}_lobe_{li}", first, len(m.faces)))
            attachments.append((ci, li, bud))
    m.smooth(roundkeys)
    m.authored_parts = parts
    m.leaf_attachments = attachments
    return (
        m,
        "Crooked original-bark woody plant with individually curved fine green lobes, supported soil and hollow dark tapered floor planter",
    )
