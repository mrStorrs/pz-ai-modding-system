"""Original split-leaf plant, woven planter and four-legged narrow stand."""

import math
from collections import defaultdict, deque
from functools import lru_cache
from PIL import Image, ImageDraw
from model_geometry import Mesh
from raccoon_juke_box import area, inside, simplify, triangulate

NAMES = {"shisan_plant_43"}
PREFIX = "plant6_"
K = 78.383666
CX, CY = 0.041, -0.019
POT_BOTTOM, POT_TOP = 0.16, 0.48
SOIL = 0.435
LEAVES = [
    (
        [
            (72, 119),
            (78, 121),
            (86, 126),
            (90, 132),
            (90, 143),
            (82, 141),
            (77, 136),
            (71, 134),
            (65, 136),
            (63, 130),
            (66, 125),
        ],
        (73, 130),
        -0.12,
    ),
    (
        [
            (49, 141),
            (57, 141),
            (62, 146),
            (62, 155),
            (58, 167),
            (50, 173),
            (40, 168),
            (32, 159),
            (30, 154),
            (35, 149),
            (42, 145),
        ],
        (52, 146),
        -0.04,
    ),
    (
        [
            (67, 135),
            (73, 138),
            (78, 143),
            (82, 153),
            (79, 160),
            (73, 166),
            (66, 165),
            (60, 159),
            (57, 150),
            (60, 142),
        ],
        (68, 141),
        0.06,
    ),
    (
        [
            (87, 148),
            (95, 151),
            (101, 158),
            (106, 168),
            (105, 172),
            (98, 165),
            (94, 160),
            (87, 158),
        ],
        (89, 151),
        -0.12,
    ),
    (
        [
            (43, 168),
            (50, 169),
            (58, 174),
            (61, 183),
            (57, 194),
            (50, 198),
            (42, 194),
            (34, 187),
            (29, 178),
            (31, 172),
            (36, 168),
        ],
        (46, 173),
        0.22,
    ),
    (
        [
            (77, 159),
            (86, 163),
            (93, 171),
            (96, 181),
            (90, 192),
            (81, 201),
            (72, 207),
            (62, 201),
            (58, 191),
            (61, 181),
            (67, 171),
        ],
        (77, 168),
        0.34,
    ),
    (
        [
            (57, 155),
            (66, 153),
            (73, 158),
            (73, 168),
            (67, 176),
            (60, 180),
            (54, 176),
            (53, 166),
        ],
        (64, 157),
        0.02,
    ),
    (
        [
            (57, 128),
            (65, 125),
            (74, 127),
            (72, 133),
            (65, 136),
            (59, 139),
            (53, 137),
            (54, 132),
        ],
        (68, 130),
        -0.20,
    ),
]
CAM = (0.6123724357, 0.6123724357, 0.5)


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def unproject(px, py, depth):
    d = (px - 64) / 64
    return ((depth + d) / 2, (depth - d) / 2, (224 + 32 * depth - py) / K)


def green(c):
    r, g, b, a = c
    return a > 160 and g > 18 and g > r * 1.03 and g > b * 1.10


def trace(pixels, scale=1):
    edges = defaultdict(list)
    for x, y in pixels:
        for q, a, b in [
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ]:
            if q not in pixels:
                edges[a].append(b)
    loops = []
    while edges:
        first = min(edges)
        p = [first]
        at = first
        while True:
            nxt = edges[at].pop()
            if not edges[at]:
                del edges[at]
            if nxt == first:
                break
            p.append(nxt)
            at = nxt
        if len(p) < 4 or abs(area(p)) < scale * scale:
            continue
        j = max(range(1, len(p)), key=lambda i: math.dist(p[0], p[i]))
        p = (
            simplify(p[: j + 1], 0.40 * scale)[:-1]
            + simplify(p[j:] + p[:1], 0.40 * scale)[:-1]
        )
        if len(p) > 2 and abs(area(p)) >= 1:
            loops.append([(x / scale, y / scale) for x, y in p])
    return loops


@lru_cache(maxsize=8)
def leaf_geometry(data, index):
    canvas = Image.frombytes("RGBA", (128, 256), data)
    roi, attach, depth = LEAVES[index]
    mask = Image.new("L", (128, 256))
    ImageDraw.Draw(mask).polygon(roi, fill=255)
    pixels = {
        (x, y)
        for y in range(min(p[1] for p in roi), max(p[1] for p in roi) + 1)
        for x in range(min(p[0] for p in roi), max(p[0] for p in roi) + 1)
        if mask.getpixel((x, y)) and green(canvas.getpixel((x, y)))
    }
    binary = Image.new("L", (128, 256))
    for p in pixels:
        binary.putpixel(p, 255)
    binary = binary.resize((512, 1024), Image.Resampling.BILINEAR).point(
        lambda v: 255 if v > 128 else 0
    )
    bb = binary.getbbox()
    pixels = {
        (x, y)
        for y in range(bb[1], bb[3])
        for x in range(bb[0], bb[2])
        if binary.getpixel((x, y))
    }
    loops = trace(pixels, 4)
    pieces = []
    for outer in [p for p in loops if area(p) > 0]:
        if area(outer) < 3:
            continue
        holes = [p for p in loops if area(p) < 0 and inside(p[0], outer)]

        rings = [outer] + holes
        counts = defaultdict(int)
        for ring in rings:
            for p in ring:
                counts[p] += 1
        fixed = []
        for ring in rings:
            rr = []
            for i, p in enumerate(ring):
                if counts[p] > 1:
                    a, b = ring[i - 1], ring[(i + 1) % len(ring)]
                    d = (a[0] + b[0] - 2 * p[0], a[1] + b[1] - 2 * p[1])
                    length = math.hypot(*d)
                    p = (
                        (p[0] + 0.08 * d[0] / length, p[1] + 0.08 * d[1] / length)
                        if length
                        else p
                    )
                rr.append(p)
            fixed.append(rr)
        outer, holes = fixed[0], fixed[1:]
        last = None
        for ordered in [
            holes,
            holes[::-1],
            sorted(holes, key=lambda h: max(p[0] for p in h), reverse=True),
            sorted(holes, key=lambda h: min(p[1] for p in h)),
        ]:
            try:
                poly, tris = triangulate(outer, ordered)
                break
            except ValueError as e:
                last = e
        else:
            raise ValueError("Source leaf triangulation " + str(index)) from last
        pieces.append((poly, tris, [outer] + holes))
    return pieces


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    data = canvas.tobytes()
    m = Mesh()
    parts = []
    roundkeys = set()
    attachments = []

    def solid(label, rgb):
        key = PREFIX + label
        if key not in images:
            images[key] = Image.new("RGBA", (3, 3), (*rgb, 255))
        return key

    def gain(c, n):
        f = 0.65 + 0.35 * max(0, 0.3 * n[0] + 0.4 * n[1] + 0.8660254 * n[2])
        return tuple(min(255, round(v / f)) for v in c[:3])

    def raw(p):
        x, y = project(p)
        x, y = int(x), int(y)
        return (
            canvas.getpixel((x, y)) if 0 <= x < 128 and 0 <= y < 256 else (0, 0, 0, 0)
        )

    def lathe(profile, key, label, sides=24, segment_keys=None):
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
                    (i / sides, j / (len(profile) - 1)),
                    ((i + 1) / sides, j / (len(profile) - 1)),
                    ((i + 1) / sides, (j + 1) / (len(profile) - 1)),
                    (i / sides, (j + 1) / (len(profile) - 1)),
                ]
                if ra == 0:
                    p = [p[0], p[2], p[3]]
                    uv = [uv[0], uv[2], uv[3]]
                elif rb == 0:
                    p = p[:3]
                    uv = uv[:3]
                if label == "woven_planter":
                    uv = [
                        (u, (pp[2] - POT_BOTTOM) / (POT_TOP - POT_BOTTOM))
                        for pp, (u, v) in zip(p, uv)
                    ]
                m.face(p, segment_keys.get(j, key) if segment_keys else key, uv)
        parts.append((label, first, len(m.faces)))
        roundkeys.add(key)

    def segment(a, b, r, key, label, sides=8):
        first = len(m.faces)
        m.segment(a, b, r, key, sides)
        parts.append((label, first, len(m.faces)))
        roundkeys.add(key)

    # Source-painted circular basket shell, including its real inner wall and bottom.
    potkey = PREFIX + "original_woven_planter"
    profile = [
        (0, POT_BOTTOM),
        (0.185, POT_BOTTOM),
        (0.200, 0.18),
        (0.220, 0.45),
        (0.231, 0.468),
        (0.231, 0.48),
        (0.213, 0.48),
        (0.204, 0.448),
        (0.170, 0.185),
        (0, 0.185),
    ]
    if potkey not in images:
        w, h = 72, 56
        valid = {}
        for y in range(h):
            z = POT_BOTTOM + (POT_TOP - POT_BOTTOM) * y / (h - 1)
            r = min(0.231, max(0.185, 0.20 + (z - 0.18) * 0.02 / 0.27))
            for x in range(w):
                a = x / (w - 1) * math.tau
                nn = (math.cos(a), math.sin(a), 0)
                p = (CX + r * nn[0], CY + r * nn[1], z)
                c = raw(p)
                if (
                    nn[0] + nn[1] > 0.05
                    and c[3] > 220
                    and not green(c)
                    and max(c[:3]) > 38
                    and max(c[:3]) - min(c[:3]) < 65
                ):
                    valid[x, y] = gain(c, nn)
        if not valid:
            raise ValueError("No original planter finish")
        observed = dict(valid)
        for x in range(w):
            rows = [yy for xx, yy in observed if xx == x and yy < h * 0.60]
            if len(rows) < 4:
                continue
            lo, hi = min(rows), max(rows)
            for y in range(hi + 1, h):
                if (x, y) not in valid:
                    mapped = lo + (y - lo) % (hi - lo + 1)
                    yy = min(rows, key=lambda q: abs(q - mapped))
                    valid[x, y] = observed[x, yy]
        queue = deque(valid)
        while queue:
            x, y = queue.popleft()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                p = x + dx, y + dy
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in valid:
                    valid[p] = valid[x, y]
                    queue.append(p)
        tex = Image.new("RGBA", (w, h))
        for p, c in valid.items():
            tex.putpixel(p, (*c, 255))
        for y in range(h):
            for x in range(w):
                a = x / (w - 1) * math.tau
                if math.cos(a) + math.sin(a) <= 0.05:
                    tex.putpixel(
                        (x, y), tex.getpixel(((x + (w - 1) // 2) % (w - 1), y))
                    )
        for y in range(h):
            for x in range(w):
                c = tex.getpixel((x, y))
                tex.putpixel(
                    (x, y), tuple(min(255, round(v * 1.188)) for v in c[:3]) + (255,)
                )
        images[potkey] = tex
    inner = solid("planter_inner", (100, 96, 80))
    lathe(
        profile,
        potkey,
        "woven_planter",
        segment_keys={0: inner, 5: inner, 6: inner, 7: inner, 8: inner},
    )
    soil = solid("soil", (39, 34, 24))
    lathe([(0, 0.183), (0.170, 0.183), (0.202, SOIL), (0, SOIL)], soil, "soil", 24)
    # Narrow stand: four actual legs and crossed rails supporting the planter bottom.
    colors = []
    for x, y in [(52, 220), (52, 224), (82, 224), (82, 228), (53, 227)]:
        c = canvas.getpixel((x, y))
        if c[3] > 140 and c[0] >= c[1] and c[1] > c[2]:
            colors.append(c)
    rgb = (
        tuple(round(sum(c[j] for c in colors) / len(colors) / 0.75) for j in range(3))
        if colors
        else (79, 69, 40)
    )
    wood = solid("original_stand", rgb)
    for i in range(4):
        a = i * math.pi / 2
        x = CX + 0.222 * math.cos(a)
        y = CY + 0.222 * math.sin(a)
        first = len(m.faces)
        m.box(x - 0.008, x + 0.008, y - 0.008, y + 0.008, 0, 0.355, wood)
        for fi in range(first, len(m.faces)):
            p, k, u = m.faces[fi]
            m.faces[fi] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append(("stand_leg_" + str(i), first, len(m.faces)))
    segment(
        (CX - 0.228, CY, 0.152), (CX + 0.228, CY, 0.152), 0.010, wood, "stand_cross_x"
    )
    segment(
        (CX, CY - 0.228, 0.152), (CX, CY + 0.228, 0.152), 0.010, wood, "stand_cross_y"
    )
    stem = solid("original_stem", (56, 87, 27))
    root = (CX, CY, SOIL - 0.012)
    node = unproject(65, 165, -0.05)
    upper = unproject(72, 140, -0.12)
    segment(root, node, 0.010, stem, "main_stem_lower")
    segment(node, upper, 0.008, stem, "main_stem_upper")
    # Each source-defined lamina has a distinct curved finite surface and actual split/inner holes.
    for index, (roi, attach, depth) in enumerate(LEAVES):
        if index == 3:
            points = [node] + [
                unproject(x, y, depth)
                for x, y in [(87, 149), (93, 153), (99, 160), (104, 167)]
            ]
            for j, (a, b) in enumerate(zip(points, points[1:])):
                segment(
                    a, b, 0.008 if j < 2 else 0.006, stem, "arching_stalk_" + str(j)
                )
        pieces = leaf_geometry(data, index)
        x0 = min(p[0] for p in roi) - 1
        y0 = min(p[1] for p in roi) - 1
        x1 = max(p[0] for p in roi) + 2
        y1 = max(p[1] for p in roi) + 2
        w, h = x1 - x0, y1 - y0
        midx = sum(p[0] for p in roi) / len(roi)
        midy = sum(p[1] for p in roi) / len(roi)

        def point(px, py):
            u = (px - midx) / max(8, w / 2)
            v = (py - midy) / max(8, h / 2)
            sx, sy = [
                (0.9, -0.3),
                (-0.8, 0.5),
                (0.6, -0.7),
                (0, 0),
                (-0.7, -0.35),
                (0.8, -0.65),
                (-0.5, 0.4),
                (-0.6, 0.2),
            ][index]
            d = (
                depth
                + sx * (px - midx) / 64
                + sy * (py - midy) / 64
                + 0.055 * u * u
                - 0.045 * math.sin(v * math.pi / 2)
                + 0.035 * u * v
            )
            if index in [4, 5]:
                d = max(0.37, d + 0.18)
            return unproject(px, py, d)

        front = PREFIX + "leaf_" + str(index) + "_original"
        back = PREFIX + "leaf_" + str(index) + "_back"
        edge = PREFIX + "leaf_" + str(index) + "_edge"
        if front not in images:
            tex = canvas.crop((x0, y0, x1, y1))
            colors = []
            for y in range(h):
                for x in range(w):
                    c = tex.getpixel((x, y))
                    if green(c):
                        colors.append(c[:3])
                    p = point(x0 + x + 0.5, y0 + y + 0.5)
                    px = point(x0 + x + 0.6, y0 + y + 0.5)
                    py = point(x0 + x + 0.5, y0 + y + 0.6)
                    a = [px[j] - p[j] for j in range(3)]
                    b = [py[j] - p[j] for j in range(3)]
                    n = (
                        a[1] * b[2] - a[2] * b[1],
                        a[2] * b[0] - a[0] * b[2],
                        a[0] * b[1] - a[1] * b[0],
                    )
                    length = math.sqrt(sum(q * q for q in n))
                    n = tuple(q / length for q in n)
                    tex.putpixel(
                        (x, y),
                        tuple(min(255, round(v * 1.038)) for v in gain(c, n)) + (255,),
                    )
            mean = tuple(
                round(sum(c[j] for c in colors) / len(colors)) for j in range(3)
            )
            images[front] = tex
            rear = tex.copy()
            for yy in range(h):
                for xx in range(w):
                    c = rear.getpixel((xx, yy))
                    rear.putpixel(
                        (xx, yy),
                        tuple(
                            min(255, round((c[j] * 0.45 + mean[j] * 0.55) * 1.15))
                            for j in range(3)
                        )
                        + (255,),
                    )
            images[back] = rear
            images[edge] = Image.new(
                "RGBA", (3, 3), tuple(round(c * 0.65) for c in mean) + (255,)
            )
        branch_candidates = []
        component_anchors = []
        for part, (poly, tris, rings) in enumerate(pieces):
            first = len(m.faces)
            triangles = []
            component_candidates = []
            for tri in tris:
                pts = [poly[j] for j in tri]
                aa = abs(area(pts))
                if aa > 80:
                    center = tuple(sum(p[j] for p in pts) / 3 for j in range(2))
                    triangles.extend(
                        [[pts[i], pts[(i + 1) % 3], center] for i in range(3)]
                    )
                else:
                    triangles.append(pts)
            for pts in triangles:
                center = tuple(sum(p[j] for p in pts) / 3 for j in range(2))
                base = [point(*p) for p in pts]
                candidate = (
                    math.dist(center, attach),
                    tuple(sum(p[j] for p in base) / 3 for j in range(3)),
                )
                branch_candidates.append(candidate)
                component_candidates.append(candidate)
                frontpoints = [
                    tuple(p[j] + CAM[j] * 0.0015 for j in range(3)) for p in base
                ]
                rearpoints = [
                    tuple(p[j] - CAM[j] * 0.0015 for j in range(3)) for p in base
                ]
                uv = [((x - x0) / (w - 1), (y - y0) / (h - 1)) for x, y in pts]
                m.face(frontpoints, front, uv)
                m.face(rearpoints[::-1], back, uv[::-1])
            for ring in rings:
                for a, b in zip(ring, ring[1:] + ring[:1]):
                    p, q = point(*a), point(*b)
                    pf = tuple(p[j] + CAM[j] * 0.0015 for j in range(3))
                    pr = tuple(p[j] - CAM[j] * 0.0015 for j in range(3))
                    qf = tuple(q[j] + CAM[j] * 0.0015 for j in range(3))
                    qr = tuple(q[j] - CAM[j] * 0.0015 for j in range(3))
                    m.face([pf, pr, qr, qf], edge, [(0, 0), (0, 1), (1, 1), (1, 0)])
            parts.append(
                ("leaf_" + str(index) + "_part_" + str(part), first, len(m.faces))
            )
            component_anchors.append(
                (
                    sum(abs(area([poly[j] for j in tri])) for tri in tris),
                    min(component_candidates)[1],
                )
            )
        if not branch_candidates:
            raise ValueError("Missing original leaf " + str(index))
        tip = max(component_anchors)[1]
        for ci, (a, p) in enumerate(component_anchors):
            if p != tip:
                segment(
                    tip,
                    p,
                    0.0035,
                    stem,
                    "leaf_support_vein_" + str(index) + "_" + str(ci),
                    6,
                )
        start = upper if index in [0, 1, 2, 7] else node
        mid = tuple((start[j] + tip[j]) / 2 for j in range(3))
        mid = (mid[0] - 0.018, mid[1] - 0.012, mid[2] + 0.02)
        segment(start, mid, 0.006, stem, "petiole_" + str(index) + "_a")
        segment(mid, tip, 0.005, stem, "petiole_" + str(index) + "_b")
        attachments.append((index, tip))
    m.smooth(roundkeys)
    m.authored_parts = parts
    m.leaf_attachments = attachments
    return (
        m,
        "Original split/perforated green leaves on connected petioles, source-painted woven planter with real soil cavity, crossed stand rails and four floor legs",
    )
