"""Open black grand piano: curved case, raised shaped lid, keyboard and three casters."""

from pathlib import Path
import sys, math
from collections import deque
from PIL import Image, ImageDraw

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {
    "shisan_otherfurniture_" + str(i)
    for i in tuple(range(56, 62)) + tuple(range(64, 70))
}
S_CELLS = ((0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2))
E_CELLS = ((0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1))


def triangulate(poly):
    ids = list(range(len(poly)))
    out = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    if (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in ids
        )
        < 0
    ):
        ids.reverse()
    while len(ids) > 3:
        remove = next(
            (
                j
                for j, i in enumerate(ids)
                if abs(cross(poly[ids[j - 1]], poly[i], poly[ids[(j + 1) % len(ids)]]))
                < 1e-11
            ),
            None,
        )
        if remove is None:
            break
        ids.pop(remove)
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a = ids[j - 1]
            c = ids[(j + 1) % len(ids)]
            if cross(poly[a], poly[b], poly[c]) <= 1e-10:
                continue
            if any(
                all(
                    cross(poly[u], poly[v], poly[k]) >= -1e-10
                    for u, v in ((a, b), (b, c), (c, a))
                )
                for k in ids
                if k not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Piano contour cannot be triangulated")
    out.append(tuple(ids))
    return out


def round_profile(points, subdivisions=5):
    result = []
    for i in range(len(points) - 1):
        p1, p2 = points[i], points[i + 1]
        p0 = points[i - 1] if i else tuple(2 * a - b for a, b in zip(p1, p2))
        p3 = (
            points[i + 2]
            if i + 2 < len(points)
            else tuple(2 * b - a for a, b in zip(p1, p2))
        )
        for step in range(subdivisions):
            t = step / subdivisions
            result.append(
                tuple(
                    0.5
                    * (
                        2 * b
                        + (-a + c) * t
                        + (2 * a - 5 * b + 4 * c - d) * t * t
                        + (-a + 3 * b - 3 * c + d) * t * t * t
                    )
                    for a, b, c, d in zip(p0, p1, p2, p3)
                )
            )
    return result + [points[-1]]


def source_canvas(art, first, cells):
    canvas = Image.new("RGBA", (900, 700))
    for index, (gx, gy) in enumerate(cells, first):
        values, pixels = art["shisan_otherfurniture_" + str(index)]
        canvas.alpha_composite(
            pixels, (350 + 64 * (gx - gy) + values[4], 30 + 32 * (gx + gy) + values[5])
        )
    return canvas


def source_materials(images, art, pre):
    if pre + "harpS" in images:
        return
    if not art or not NAMES.issubset(art):
        raise ValueError("Piano Black requires all12 original source sprites")
    rectangles = {
        "S": ((251, 297, 272, 314), (348, 344, 371, 363), (430, 236, 449, 253)),
        "E": ((456, 346, 477, 363), (554, 294, 577, 313), (334, 254, 357, 274)),
    }
    for facing, first, cells in (("S", 56, S_CELLS), ("E", 64, E_CELLS)):
        canvas = source_canvas(art, first, cells)
        bounds = canvas.getbbox()
        crop = canvas.crop(bounds)
        base = Image.new("RGBA", crop.size, (168, 92, 24, 255))
        base.alpha_composite(crop)
        action = Image.new("RGBA", crop.size, (17, 19, 17, 255))
        action.putdata(
            [
                (
                    (r, g, b, 255)
                    if a > 200 and r > g * 1.08 and g > 25 and b < g * 0.95
                    else (17, 19, 17, 255)
                )
                for r, g, b, a in crop.getdata()
            ]
        )
        images[pre + "action" + facing] = action
        width, height = base.size
        nearest = [None] * (width * height)
        queue = deque()
        fixture = Image.new("L", canvas.size)
        draw = ImageDraw.Draw(fixture)
        if facing == "S":
            draw.polygon(
                [
                    (290, 212),
                    (310, 216),
                    (338, 230),
                    (344, 240),
                    (340, 256),
                    (291, 234),
                ],
                fill=255,
            )
            draw.line([(355, 183), (391, 258)], fill=255, width=6)
            draw.ellipse((386, 250, 396, 263), fill=255)
        else:
            draw.polygon(
                [
                    (536, 232),
                    (488, 257),
                    (487, 245),
                    (482, 236),
                    (501, 223),
                    (522, 216),
                    (528, 216),
                    (530, 225),
                ],
                fill=255,
            )
        flags = list(fixture.crop(bounds).getdata())
        original = list(base.getdata())
        replace = []
        for i, (r, g, b, a) in enumerate(crop.getdata()):
            replace.append(a < 200 or flags[i] > 0 or (b > r * 1.10 and b > g * 1.03))
        for i, (r, g, b, a) in enumerate(base.getdata()):
            if not replace[i] and r > 50 and g > 18 and r > g * 1.12 and b < g * 0.92:
                nearest[i] = (r, g, b, 255)
                queue.append(i)
        # Gray desk/prop pixels are foreground fixtures; keep only the original warm harp finish.
        while queue:
            i = queue.popleft()
            x, y = i % width, i // width
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= xx < width and 0 <= yy < height:
                    j = yy * width + xx
                    if nearest[j] is None:
                        nearest[j] = nearest[i]
                        queue.append(j)
        base.putdata(
            [
                nearest[i] if replace[i] else col[:3] + (255,)
                for i, col in enumerate(original)
            ]
        )
        base.info["source_bounds"] = bounds
        images[pre + "harp" + facing] = base
        rect = (290, 327, 313, 342) if facing == "S" else (512, 326, 535, 341)
        foot = canvas.crop(rect)
        out = Image.new("RGBA", foot.size)
        out.putdata(
            [
                (
                    (r, g, b, 255)
                    if a > 180 and r > 80 and g > 45 and r > g * 1.05 and b < g * 0.98
                    else (50, 41, 23, 255)
                )
                for r, g, b, a in foot.getdata()
            ]
        )
        out.info["source_rect"] = rect
        images[pre + "pedal" + facing] = out
        for i, rect in enumerate(rectangles[facing]):
            foot = canvas.crop(rect)
            out = Image.new("RGBA", foot.size)
            out.putdata(
                [
                    (
                        (r, g, b, 255)
                        if a > 150
                        and r > 30
                        and g > 20
                        and r > g * 1.05
                        and b < g * 0.95
                        else (191, 142, 39, 255)
                    )
                    for r, g, b, a in foot.getdata()
                ]
            )
            out.info["source_rect"] = rect
            images[pre + "caster" + facing + str(i)] = out
    # Recover the lid-occluded casting from the opposing view, rather than sampling its painted keyboard.
    source = images[pre + "harpS"]
    target = images[pre + "harpE"]
    sb = source.info["source_bounds"]
    eb = target.info["source_bounds"]
    visible = Image.new("L", target.size)
    d = ImageDraw.Draw(visible)
    d.polygon(
        [
            (x - eb[0], y - eb[1])
            for x, y in [(483, 183), (514, 183), (540, 213), (480, 260), (433, 260)]
        ],
        fill=255,
    )
    for yy in range(target.height):
        for xx in range(target.width):
            if visible.getpixel((xx, yy)):
                continue
            a = (xx + eb[0] - 414) / 64
            b = (yy + eb[1] - 254 + 78.383666 * 1.145) / 32
            x = (a - b + 2) / 2
            y = (a + b) / 2
            sx = round(414 + 64 * (x - y) - sb[0])
            sy = round(254 + 32 * (x + y) - 78.383666 * 1.145 - sb[1])
            target.putpixel(
                (xx, yy),
                source.getpixel(
                    (
                        max(0, min(source.width - 1, sx)),
                        max(0, min(source.height - 1, sy)),
                    )
                ),
            )
    values, pixels = art["shisan_otherfurniture_64"]
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(pixels, (values[4], values[5]))
    lid = canvas.crop((25, 132, 43, 161))
    assert lid.getchannel("A").getextrema()[0] > 0
    lid.putalpha(255)
    images[pre + "lid"] = lid.resize((32, 64))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "piano_black_"
    source_materials(images, source_art, pre)
    facing = props["Facing"]
    harp = "harp" + facing
    bounds = images[pre + harp].info["source_bounds"]
    colors = {
        "black": (17, 19, 17),
        "rim": (18, 20, 19),
        "wood": (112, 45, 15),
        "gold": (181, 127, 31),
        "string": (172, 144, 91),
        "white": (207, 210, 199),
        "keyblack": (15, 18, 17),
        "caster": (191, 142, 39),
        "steel": (68, 76, 75),
        "wing": (67, 74, 91),
        "deskfrontS": (19, 20, 19),
        "deskfrontE": (63, 64, 65),
        "propS": (68, 76, 75),
        "propE": (28, 24, 17),
        "bronze": (63, 49, 24),
        "keyedge": (43, 47, 49),
        "guideS": (92, 91, 78),
        "guideE": (78, 77, 65),
    }
    for k, col in colors.items():
        images.setdefault(pre + k, Image.new("RGBA", (8, 8), col + (255,)))
    if images[pre + "white"].size == (8, 8):
        keys = Image.new("RGBA", (8, 64))
        for row in range(64):
            t = max(0, min(1, (row - 26) / 20))
            col = tuple(
                round(a * (1 - t) + b * t)
                for a, b in zip((207, 210, 199), (118, 120, 109))
            ) + (255,)
            for x in range(8):
                keys.putpixel((x, row), col)
        images[pre + "white"] = keys
    m = Mesh()

    def uvart(p):
        x, y, z = p
        if facing == "E":
            x, y = y, 1 - x
        return (
            max(
                0,
                min(1, (350 + 64 * (x - y) + 64 - bounds[0]) / (bounds[2] - bounds[0])),
            ),
            max(
                0,
                min(
                    1,
                    (30 + 224 + 32 * (x + y) - 78.383666 * z - bounds[1])
                    / (bounds[3] - bounds[1]),
                ),
            ),
        )

    def box(x0, x1, y0, y1, z0, z1, k):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, pre + k)
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
            sp = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if sp[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            m.faces[j] = (
                ps,
                ma,
                [
                    ((p[aa] - lo[aa]) / sp[aa], 1 - (p[bb] - lo[bb]) / sp[bb])
                    for p in ps
                ],
            )

    def seg(a, b, r, k, s=8):
        m.segment(a, b, r, pre + k, s)

    def solid(poly, z0, z1, key, upper=None, transform=None):
        tris = triangulate(poly)
        lo = [min(p[a] for p in poly) for a in (0, 1)]
        sp = [max(p[a] for p in poly) - lo[a] for a in (0, 1)]

        def point(x, y, z):
            return transform(x, y, z) if transform else (x, y, z)

        for tri in tris:
            top = [point(poly[i][0], poly[i][1], z1) for i in tri]
            bottom = [point(poly[i][0], poly[i][1], z0) for i in tri[::-1]]
            m.face(
                top,
                pre + (harp if upper == "harp" else upper or key),
                (
                    [uvart(p) for p in top]
                    if upper == "harp"
                    else [
                        ((poly[i][0] - lo[0]) / sp[0], (poly[i][1] - lo[1]) / sp[1])
                        for i in tri
                    ]
                ),
            )
            m.face(
                bottom,
                pre + key,
                [
                    ((poly[i][0] - lo[0]) / sp[0], (poly[i][1] - lo[1]) / sp[1])
                    for i in tri[::-1]
                ],
            )
        area = sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        ring = poly if area > 0 else poly[::-1]
        for i, (x, y) in enumerate(ring):
            a, b = ring[(i + 1) % len(ring)]
            m.face(
                [point(x, y, z0), point(a, b, z0), point(a, b, z1), point(x, y, z1)],
                pre + key,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )

    # The grand-piano silhouette includes a true concave waist and rounded tail.
    outline = (
        [
            (-0.415, 1.98),
            (1.40, 1.98),
            (1.40, 1.80),
            (1.34, 1.70),
            (1.30, 1.65),
            (1.29, 1.64),
            (1.15, 1.46),
            (0.98, 1.32),
            (0.87, 1.18),
            (0.80, 0.98),
        ]
        + round_profile(
            [
                (0.65, -0.18),
                (0.58, -0.37),
                (0.31, -0.50),
                (-0.22, -0.50),
                (-0.41, -0.38),
                (-0.415, -0.10),
            ]
        )
        + [(-0.415, 1.64), (-0.415, 1.65)]
    )
    # Normalize winding for finite cap and rim construction.
    if (
        sum(
            outline[i][0] * outline[(i + 1) % len(outline)][1]
            - outline[(i + 1) % len(outline)][0] * outline[i][1]
            for i in range(len(outline))
        )
        < 0
    ):
        outline = outline[::-1]
    inner = [(0.50 + (x - 0.50) * 0.94, 0.80 + (y - 0.80) * 0.95) for x, y in outline]
    bottom = 0.845 if facing == "S" else 0.895
    rimbase = bottom + 0.05
    solid(outline, bottom, rimbase, "black")
    harp_outline = [(x, min(y, 1.80)) for x, y in inner]
    solid(harp_outline, 1.125, 1.145, "wood", "harp")
    box(0.01, 1.02, 1.80, 1.98, 1.10, 1.12, "black")
    for i, (x, y) in enumerate(outline):
        j = (i + 1) % len(outline)
        a, b = outline[j]
        xi, yi = inner[i]
        ai, bi = inner[j]
        hi = 1.135 if y >= 1.65 else 1.20
        hj = 1.135 if b >= 1.65 else 1.20
        m.face([(x, y, rimbase), (a, b, rimbase), (a, b, hj), (x, y, hi)], pre + "rim")
        m.face(
            [(xi, yi, hi), (ai, bi, hj), (ai, bi, rimbase), (xi, yi, rimbase)],
            pre + "wood",
        )
        top = [(x, y, hi), (a, b, hj), (ai, bi, hj), (xi, yi, hi)]
        for tri in ((0, 1, 2), (0, 2, 3)):
            m.face([top[k] for k in tri], pre + "black")
        m.face(
            [(x, y, rimbase), (xi, yi, rimbase), (ai, bi, rimbase), (a, b, rimbase)],
            pre + "black",
        )
    # Lid is a shaped finite slab, raised from the straight side hinge in the one observed state.
    lid = [
        (1.2997, 1.72),
        (-0.4074, 1.72),
        (-0.4023, -0.1294),
        (-0.3820, -0.3643),
        (-0.2143, -0.4821),
        (0.2785, -0.4834),
        (0.5376, -0.3614),
        (0.6138, -0.1876),
        (0.7612, 0.9609),
        (0.8780, 1.1648),
        (1.2997, 1.1575),
    ]
    lid = lid[:2] + round_profile(lid[2:8]) + lid[8:]
    angle = math.radians(37.312)
    co, si = math.cos(angle), math.sin(angle)

    def lidpoint(x, y, z):
        dx, dy, dz = (0.035, -0.035, -0.045) if facing == "S" else (0, 0, 0)
        return (
            -0.40 + (x + 0.40) * co - z * si + dx,
            y + dy,
            1.197 + (x + 0.40) * si + z * co + dz,
        )

    solid(lid, 0, 0.025, "lid", transform=lidpoint)

    def lidbar(x0, x1, y0, y1, z0, z1, key):
        q = Mesh()
        q.box(x0, x1, y0, y1, z0, z1, pre + key)
        for ps, k, uv in q.faces:
            m.face([lidpoint(x, y, z) for x, y, z in ps], k, uv)

    lidbar(-0.405, 1.30, 1.145, 1.177, 0.025, 0.031, "black")
    lidbar(-0.405, 1.30, 1.716, 1.731, 0, 0.026, "steel" if facing == "S" else "gold")
    for x in (-0.25, 0, 0.25, 0.50, 0.75, 1.0, 1.20):
        lidbar(x, x + 0.045, 1.150, 1.173, 0.031, 0.036, "gold")
    for y in (-0.20, 0.15, 0.50, 0.85, 1.20, 1.55):
        seg(lidpoint(-0.40, y, 0), lidpoint(-0.40, y + 0.11, 0), 0.010, "gold", 8)
    prop_top = lidpoint(1.01, 1.72, 0)
    prop_base = (1.3035, 1.6629, 1.16)
    prop_gray = tuple(a + 0.13 * (b - a) for a, b in zip(prop_top, prop_base))
    seg(prop_top, prop_gray, 0.014, "black", 8)
    seg(prop_gray, prop_base, 0.010, "prop" + facing, 8)
    box(1.275, 1.365, 1.63, 1.70, 1.14, 1.17, "black")
    # Correct 88-key pattern: A0 through C8, 52 whites and 36 raised blacks.
    front = 2.43 if facing == "S" else 2.395
    box(-0.42, 1.39, 1.98, front, 0.765, 0.815, "black")
    start = -0.20 if facing == "S" else -0.25
    width = (1.40 if facing == "S" else 1.50) / 52
    white = 0
    black_intervals = []
    for midi in range(21, 109):
        if midi % 12 in (0, 2, 4, 5, 7, 9, 11):
            x = start + white * width
            box(
                x + 0.0006,
                x + width - 0.0006,
                2.035,
                front - 0.005,
                0.815,
                0.846,
                "white",
            )
            white += 1
        else:
            x = start + white * width
            box(
                x - width * 0.28,
                x + width * 0.28,
                2.035,
                2.225,
                0.846,
                0.860,
                "keyblack",
            )
            black_intervals.append((x - width * 0.28, x + width * 0.28))
    # The visible action guide has true gaps aligned to the raised black keys.
    box(-0.30, 1.30, 2.165, 2.18, 0.875, 0.885, "guide" + facing)
    left = -0.30
    for a, b in black_intervals + [(1.30, 1.30)]:
        box(left, a, 2.165, 2.18, 0.855, 0.875, "guide" + facing)
        left = b
    box(-0.30, 1.30, 1.975, 2.025, 0.815, 0.91, "black")
    box(-0.27, 1.27, 2.013, 2.035, 0.86, 1.035, "black")
    rail = [
        (-0.25, 2.036, 0.865),
        (1.25, 2.036, 0.865),
        (1.25, 2.036, 1.030),
        (-0.25, 2.036, 1.030),
    ]
    m.face(rail[::-1], pre + "action" + facing, [uvart(p) for p in rail[::-1]])
    for x in (-0.40, 1.30):
        box(x, x + 0.10, 2.025, front, 0.815, 0.92, "black")
    box(-0.42, 1.39, front - 0.015, front, 0.78, 0.84, "black")
    box(-0.41, 1.38, front - 0.002, front + 0.004, 0.824, 0.832, "keyedge")

    # Flat front cover wings flank the music desk as seen in both original views.
    def wingpoint(x, y, z):
        return (x, y, 1.20 - 0.3269 * (y - 1.82) + z)

    solid(
        [(-0.36, 1.82), (0.01, 1.82), (0.01, 2.08), (-0.36, 2.08)],
        -0.025,
        0,
        "wing",
        transform=wingpoint,
    )
    solid(
        [(1.02, 1.82), (1.31, 1.82), (1.31, 2.08), (1.02, 2.08)],
        -0.025,
        0,
        "wing" if facing == "E" else "black",
        transform=wingpoint,
    )
    for a, b in ((-0.36, 0.01), (1.02, 1.31)):
        box(a, b, 1.80, 1.85, 1.135, 1.18, "black")
    # The measured desk plane is tilted toward the player and has a rounded scalloped crown.
    desk = [
        (1.0612, 1.0089),
        (0.3064, 1.0001),
        (0.3513, 1.1101),
        (0.3407, 1.1762),
        (0.3289, 1.2114),
        (0.6427, 1.2422),
        (0.9539, 1.2114),
        (1.0331, 1.185),
        (1.0159, 1.0969),
    ]
    desk = [(x - 0.19, z + 0.1551) for x, z in desk]

    def deskpoint(x, z, d):
        return (x, 2.03 - 0.55 * (z - 1.1731) + d, z)

    tris = triangulate(desk)
    for tri in tris:
        ps = [deskpoint(desk[i][0], desk[i][1], 0) for i in tri[::-1]]
        m.face(ps, pre + "deskfront" + facing)
        m.face([deskpoint(desk[i][0], desk[i][1], -0.025) for i in tri], pre + "black")
    area = sum(
        desk[i][0] * desk[(i + 1) % len(desk)][1]
        - desk[(i + 1) % len(desk)][0] * desk[i][1]
        for i in range(len(desk))
    )
    ring = desk if area > 0 else desk[::-1]
    for i, (x, z) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face(
            [
                deskpoint(x, z, -0.025),
                deskpoint(a, b, -0.025),
                deskpoint(a, b, 0),
                deskpoint(x, z, 0),
            ],
            pre + "black",
        )
    for x in (0.30, 0.80):
        box(x - 0.025, x + 0.025, 1.975, 2.05, 1.10, 1.175, "black")
    # Feet are measured independently in both authored facings; they are not nearest-cell proxies.
    main = m
    supports = []
    anchors = (
        ((-0.34, 2.04), (1.19, 2.06), (0.13, -0.27))
        if facing == "S"
        else ((-0.1960, 2.0398), (1.3469, 2.0203), (0.2337, -0.3118))
    )
    owners = (58, 61, 59) if facing == "S" else (69, 68, 65)
    for leg, (x, y) in enumerate(anchors):
        m = Mesh()
        height = 0.79 if leg < 2 else 0.92
        offsets = (
            ((0.030, -0.015), (0.045, -0.033), (0, 0))
            if facing == "S"
            else ((-0.040, -0.038), (-0.040, -0.038), (0, 0))
        )
        dx, dy = offsets[leg]
        lx, ly = x + dx, y + dy
        a = [
            (lx - 0.038, ly - 0.038, 0.16),
            (lx + 0.038, ly - 0.038, 0.16),
            (lx + 0.038, ly + 0.038, 0.16),
            (lx - 0.038, ly + 0.038, 0.16),
        ]
        b = [
            (lx - 0.055, ly - 0.055, height),
            (lx + 0.055, ly - 0.055, height),
            (lx + 0.055, ly + 0.055, height),
            (lx - 0.055, ly + 0.055, height),
        ]
        m.face(a[::-1], pre + "black")
        m.face(b, pre + "black")
        for i in range(4):
            j = (i + 1) % 4
            m.face([a[i], a[j], b[j], b[i]], pre + "black")
        box(lx - 0.042, lx + 0.042, ly - 0.042, ly + 0.042, 0.115, 0.175, "black")
        seg((x, y, 0.10), (lx, ly, 0.16), 0.023, "gold", 8)
        supports.append((owners[leg], m))
        for wheel, off in enumerate((-0.045, 0.045)):
            m = Mesh()
            q = Mesh()
            q.frustum(0, 0, -0.015, 0.058, 0.058, 0.030, pre + "caster", 16)
            key = "caster" + facing + str(leg)
            rect = images[pre + key].info["source_rect"]
            for ps, k, uv in q.faces:
                pts = [(a + x, c + y + off, 0.058 - b) for a, b, c in ps]
                texuv = []
                for xx, yy, zz in pts:
                    if facing == "E":
                        xx, yy = yy, 1 - xx
                    texuv.append(
                        (
                            max(
                                0,
                                min(
                                    1,
                                    (350 + 64 * (xx - yy) + 64 - rect[0])
                                    / (rect[2] - rect[0]),
                                ),
                            ),
                            max(
                                0,
                                min(
                                    1,
                                    (254 + 32 * (xx + yy) - 78.383666 * zz - rect[1])
                                    / (rect[3] - rect[1]),
                                ),
                            ),
                        )
                    )
                m.face(pts, pre + key, texuv)
            owner = 60 if facing == "S" and leg == 2 and wheel == 1 else owners[leg]
            supports.append((owner, m))
    m = main
    # Three pedals and a physically joined lyre beneath the keyboard.
    for x, side in ((0.40, 1), (0.58, -1)):
        seg((x, 2.10, 0.79), (x, 2.08, 0.14), 0.018, "black", 6)
        seg(
            (x + side * 0.012, 2.112, 0.78),
            (x + side * 0.012, 2.092, 0.16),
            0.004,
            "steel",
            6,
        )
    seg((0.49, 2.10, 0.78), (0.49, 2.09, 0.16), 0.006, "steel", 6)
    box(0.36, 0.62, 2.025, 2.145, 0.08, 0.16, "black")
    toe_z = 0.065 if facing == "S" else 0.115
    for x in (0.37, 0.46, 0.55):
        xx = x + 0.014 if facing == "E" else x
        yy = 2.253 if facing == "E" else 2.22
        seg((x, 2.09, 0.14), (xx, yy - 0.02, toe_z), 0.007, "bronze", 7)
        q = Mesh()
        q.ellipsoid(xx, yy, toe_z, 0.024, 0.055, 0.012, pre + "caster", 10, 4)
        rect = images[pre + "pedal" + facing].info["source_rect"]
        for ps, k, uv in q.faces:
            texuv = []
            for xx, yy, zz in ps:
                if facing == "E":
                    xx, yy = yy, 1 - xx
                texuv.append(
                    (
                        max(
                            0,
                            min(
                                1,
                                (350 + 64 * (xx - yy) + 64 - rect[0])
                                / (rect[2] - rect[0]),
                            ),
                        ),
                        max(
                            0,
                            min(
                                1,
                                (254 + 32 * (xx + yy) - 78.383666 * zz - rect[1])
                                / (rect[3] - rect[1]),
                            ),
                        ),
                    )
                )
            m.face(ps, pre + "pedal" + facing, texuv)
    if props["Facing"] == "E":
        m = m.transformed(270, dy=1.0)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = S_CELLS if props["Facing"] == "S" else E_CELLS
    result = partition(m.transformed(dx=-gx, dy=-gy), p)
    for owner, component in supports:
        if name != "shisan_otherfurniture_" + str(owner):
            continue
        if facing == "E":
            component = component.transformed(270, dy=1.0)
        result.add(component.transformed(dx=-gx, dy=-gy))
    result.smooth(
        {pre + "rim", pre + "caster", pre + "pedal" + facing}
        | {pre + "caster" + facing + str(i) for i in range(3)}
    )
    return (
        result,
        "Open black grand piano with shaped raised lid, original harp finish, 88-key keyboard, music desk and three-pedal lyre",
    )
