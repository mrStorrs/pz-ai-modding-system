"""Perpendicular two-cell bartender counter with original doors, clear mugs and raised seats."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {"shisan_bar_40", "shisan_bar_41"}
PREFIX = "bar_middle_counter_w1_"
K = 78.383666
TOP = 87 / K
UNDERSIDE = 81 / K

ASHTRAYS = [(0.484375, -0.015625), (0.609375, 0.046875)]
RIMS = [
    (82, 201),
    (100, 189),
    (108, 188),
    (115, 183),
    (128, 175),
    (133, 173),
    (140, 172),
    (147, 166),
    (153, 163),
    (162, 160),
    (169, 159),
    (176, 151),
]
MUGS = []
for index, (px, py) in enumerate(RIMS):
    height = 0.18 if index in (3, 9, 11) else 0.105 if index == 5 else 0.14
    total = (px - 64) / 64
    difference = (py - 256 + K * (0.715 + height)) / 32
    MUGS.append(((total - difference) / 2, (total + difference) / 2, height))


def project(x, y, z):
    return 64 + 64 * (x + y), 256 + 32 * (y - x) - K * z


def world(m):
    return m.transformed(270, dy=1)


def materials(images, art):
    if PREFIX + "top" in images:
        return
    if not art or not NAMES.issubset(art):
        raise ValueError("Both original W1 sections required")
    whole = Image.new("RGBA", (256, 320))
    for n in ("shisan_bar_41", "shisan_bar_40"):
        v, im = art[n]
        gy = 1 if n.endswith("_40") else 0
        whole.alpha_composite(im, (64 - 64 * gy + v[4], 32 * gy + v[5]))
    colors = {
        "purple": (61, 26, 82),
        "darkpurple": (39, 17, 52),
        "edge": (150, 157, 149),
        "steel": (175, 178, 164),
        "steelshade": (117, 122, 112),
        "rededge": (116, 37, 43),
    }
    for key, c in colors.items():
        images[PREFIX + key] = Image.new("RGBA", (4, 4), c + (255,))

    def recover(key, size, point, valid, base):
        tex = Image.new("RGBA", size)
        data = []
        seed = 0
        for v in range(size[1]):
            for u in range(size[0]):
                x, y, z = point((u + 0.5) / size[0], (v + 0.5) / size[1])
                px, py = project(x, y, z)
                ix, iy = round(px), round(py)
                col = (
                    whole.getpixel((ix, iy))
                    if 0 <= ix < 256 and 0 <= iy < 320
                    else (0, 0, 0, 0)
                )
                if col[3] > 220 and valid(col):
                    data.append(col[:3] + (255,))
                    seed += 1
                else:
                    data.append(base + (255,))
        tex.putdata(data)
        tex.info["seed_count"] = seed
        tex.info["domain"] = "exact modeled surface only"
        images[PREFIX + key] = tex

    recover(
        "top",
        (192, 48),
        lambda u, v: (-0.5 + 2 * u, -0.09375 + 0.46875 * v, TOP),
        lambda c: c[0] > 75 and not (c[0] > c[1] * 1.8 and c[0] > c[2] * 1.5),
        (175, 137, 93),
    )
    recover(
        "door0",
        (96, 80),
        lambda u, v: (-0.46 + 0.92 * u, 0.505, 0.03 + 0.62 * (1 - v)),
        lambda c: c[2] > c[1] * 1.1 and c[0] > c[1] * 1.1,
        (52, 24, 68),
    )
    recover(
        "door1",
        (96, 80),
        lambda u, v: (0.54 + 0.92 * u, 0.505, 0.03 + 0.62 * (1 - v)),
        lambda c: True,
        (52, 24, 68),
    )
    for i in range(2):
        recover(
            "shelf" + str(i),
            (64, 24),
            lambda u, v: (-0.455 + i + 0.91 * u, 0.20 + 0.265 * v, 0.715),
            lambda c: max(c[:3]) < 95 and c[1] >= c[0] * 0.8 and c[1] >= c[2] * 0.75,
            (24, 29, 28),
        )
        cx = -0.1640625 + i
        cy = -0.50
        recover(
            "seat" + str(i),
            (48, 48),
            lambda u, v: (cx - 0.16 + 0.32 * u, cy - 0.16 + 0.32 * v, 0.85),
            lambda c: c[0] > 85 and c[0] > c[1] * 1.4 and c[0] > c[2] * 1.25,
            (145, 52, 58),
        )
    # Explicitly exclude the physical ashtray footprints from underlying wood recovery.
    tex = images[PREFIX + "top"]
    for v in range(tex.height):
        for u in range(tex.width):
            x = -0.5 + 2 * (u + 0.5) / tex.width
            y = -0.09375 + 0.46875 * (v + 0.5) / tex.height
            if any(math.hypot(x - a, y - b) < 0.066 for a, b in ASHTRAYS):
                tex.putpixel((u, v), (175, 137, 93, 255))
    images[PREFIX + "ceramic"] = Image.new("RGBA", (4, 4), (217, 216, 205, 255))
    images[PREFIX + "ashpink"] = Image.new("RGBA", (4, 4), (171, 111, 176, 255))
    images[PREFIX + "glassrim"] = Image.new("RGBA", (4, 4), (220, 228, 223, 225))
    images[PREFIX + "glassinner"] = Image.new("RGBA", (4, 4), (178, 192, 193, 75))
    images[PREFIX + "glasshandle"] = Image.new("RGBA", (4, 4), (211, 224, 221, 155))
    for i, (cx, cy, height) in enumerate(MUGS):
        tex = Image.new("RGBA", (64, 32))
        data = []
        count = 0
        for v in range(32):
            z = 0.715 + height * (1 - (v + 0.5) / 32)
            rad = 0.035 + 0.007 * (z - 0.715) / height
            for u in range(64):
                a = (u + 0.5) / 64 * math.tau
                px, py = project(cx + rad * math.cos(a), cy + rad * math.sin(a), z)
                col = whole.getpixel((round(px), round(py)))
                valid = (
                    math.sin(a) - math.cos(a) > 0.2
                    and col[3] > 220
                    and max(col[:3]) - min(col[:3]) < 55
                    and min(col[:3]) > 75
                )
                opacity = (
                    max(45, min(220, round((sum(col[:3]) / 3 - 65) * 1.35)))
                    if valid
                    else 45
                )
                data.append((222, 229, 225, opacity))
                count += int(valid)
        tex.putdata(data)
        tex.info["seed_count"] = count
        tex.info["domain"] = (
            "physical mug visible facets; source-derived highlight opacity"
        )
        images[PREFIX + "mug" + str(i)] = tex


def whole_mesh(images):
    m = Mesh()

    def face(points, key, uv=None):
        m.face(points, PREFIX + key, uv)

    def box(x0, x1, y0, y1, z0, z1, key, front=None, top=None):
        q = Mesh()
        q.box(x0, x1, y0, y1, z0, z1, PREFIX + key)
        for j, (ps, ma, uv) in enumerate(q.faces):
            k = top if j == 1 and top else front if j == 3 and front else key
            if k == "top":
                uv = [((x + 0.5) / 2, (y + 0.09375) / 0.46875) for x, y, z in ps]
            elif k.startswith("shelf"):
                uv = [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y, z in ps]
            elif front and j == 3:
                uv = [
                    ((x - x0) / (x1 - x0), 1 - (z - z0) / (z1 - z0)) for x, y, z in ps
                ]
            else:
                uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
            face(ps, k, uv)

    def prism_x(x0, x1, poly, key):
        def cross(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        indices = list(range(len(poly)))
        tris = []
        while len(indices) > 3:
            for k, i in enumerate(indices):
                a, b, c = indices[k - 1], i, indices[(k + 1) % len(indices)]
                if cross(poly[a], poly[b], poly[c]) <= 1e-12:
                    continue
                if any(
                    j not in (a, b, c)
                    and min(
                        cross(poly[a], poly[b], poly[j]),
                        cross(poly[b], poly[c], poly[j]),
                        cross(poly[c], poly[a], poly[j]),
                    )
                    >= -1e-12
                    for j in indices
                ):
                    continue
                tris.append((a, b, c))
                indices.pop(k)
                break
            else:
                raise ValueError("Non-simple cabinet profile")
        tris.append(tuple(indices))
        for tri in tris:
            face([(x0, *poly[j]) for j in tri[::-1]], key)
            face([(x1, *poly[j]) for j in tri], key)
        for a, b in zip(poly, poly[1:] + poly[:1]):
            face([(x0, *a), (x0, *b), (x1, *b), (x1, *a)], key)

    def roundrect(cx, cy, hx, hy, r):
        out = []
        for x, y, a in [
            (cx + hx - r, cy + hy - r, 0),
            (cx - hx + r, cy + hy - r, 90),
            (cx - hx + r, cy - hy + r, 180),
            (cx + hx - r, cy - hy + r, 270),
        ]:
            for j in range(5):
                t = math.radians(a + j * 90 / 4)
                out.append((x + r * math.cos(t), y + r * math.sin(t)))
        return out

    def solid(poly, z0, z1, key, top=None, uvfn=None):
        face([(x, y, z0) for x, y in poly[::-1]], key)
        face(
            [(x, y, z1) for x, y in poly],
            top or key,
            [uvfn(x, y) for x, y in poly] if uvfn else None,
        )
        for a, b in zip(poly, poly[1:] + poly[:1]):
            face(
                [
                    (a[0], a[1], z0),
                    (b[0], b[1], z0),
                    (b[0], b[1], z1),
                    (a[0], a[1], z1),
                ],
                key,
            )

    def seg(a, b, r, key, s=8):
        m.segment(a, b, r, PREFIX + key, s)

    # Closed cabinet panels are individual finite pieces surrounding the actual open upper troughs.
    prism_x(
        -0.455,
        1.455,
        [
            (0.34375, 0.015),
            (0.485, 0.015),
            (0.485, 0.675),
            (0.105, 0.675),
            (0.34375, 0.20),
        ],
        "purple",
    )
    prism_x(
        -0.455,
        1.455,
        [(0.10, 0.675), (0.20, 0.675), (0.20, UNDERSIDE), (-0.075, UNDERSIDE)],
        "darkpurple",
    )
    for i in range(2):
        box(
            -0.455 + i,
            0.455 + i,
            0.18,
            0.50,
            0.675,
            0.715,
            "purple",
            top="shelf" + str(i),
        )
    box(-0.455, 1.455, 0.35, 0.395, 0.993, UNDERSIDE, "purple")
    box(-0.455, 1.455, 0.465, 0.515, 0.705, 0.755, "purple")
    side = [
        (0.34375, 0.015),
        (0.50, 0.015),
        (0.50, 0.705),
        (0.375, UNDERSIDE),
        (-0.075, UNDERSIDE),
        (0.34375, 0.20),
    ]
    for a, b in [(-0.5, -0.455), (0.478, 0.522), (1.455, 1.5)]:
        prism_x(a, b, side, "purple")
    # Sloping side frame rails define separate, unobstructed storage wells.
    box(-0.5, 1.5, -0.09375, 0.375, UNDERSIDE, TOP, "edge", top="top")
    for cell in range(2):
        x0 = -0.46 + cell
        x1 = 0.46 + cell
        box(x0, x1, 0.485, 0.505, 0.03, 0.65, "darkpurple", front="door" + str(cell))
        box(x0, x1, 0.488, 0.512, 0.65, 0.678, "darkpurple")
    # Observed purple corner posts reach the actual floor.
    for x in (-0.475, 1.475):
        box(x - 0.025, x + 0.025, 0.45, 0.50, 0, 0.20, "purple")
    # Two red upholstered seats with worn original top surfaces and connected steel cantilevers.
    for i in range(2):
        cx = -0.1640625 + i
        cy = -0.50
        poly = roundrect(cx, cy, 0.16, 0.16, 0.065)
        solid(
            poly,
            0.775,
            0.85,
            "rededge",
            "seat" + str(i),
            lambda x, y: ((x - (cx - 0.16)) / 0.32, (y - (cy - 0.16)) / 0.32),
        )
        box(cx - 0.14, cx + 0.14, cy - 0.14, cy + 0.14, 0.75, 0.777, "steelshade")
        for x in (cx - 0.115, cx + 0.115):
            path = [
                (x, 0.36, 0.227),
                (x, -0.28, 0.227),
                (x, -0.22, 0.30),
                (x, -0.3825, 0.75),
            ]
            for a, b in zip(path, path[1:]):
                seg(a, b, 0.027, "steel", 8)
        seg((cx - 0.115, -0.23, 0.34), (cx + 0.115, -0.23, 0.34), 0.023, "steel", 8)
        # Raised cantilever bases terminate inside the counter rear shell.
        for x in (cx - 0.115, cx + 0.115):
            box(x - 0.035, x + 0.035, -0.30, 0.36, 0.20, 0.235, "steelshade")
    # Twelve source-visible handled mugs have finite walls, bottoms and open mouths.
    for index, (cx, cy, h) in enumerate(MUGS):
        z0 = 0.715
        z1 = z0 + h
        sides = 12
        loops = []
        for z, r in [(z0, 0.035), (z1, 0.042), (z1, 0.035), (z0 + 0.014, 0.028)]:
            loops.append(
                [
                    (
                        cx + r * math.cos(j * math.tau / sides),
                        cy + r * math.sin(j * math.tau / sides),
                        z,
                    )
                    for j in range(sides)
                ]
            )
        face(loops[0][::-1], "glassinner")
        face(loops[-1], "glassinner")
        for row, (aa, bb) in enumerate(zip(loops, loops[1:])):
            key = (
                "mug" + str(index)
                if row == 0
                else "glassrim" if row == 1 else "glassinner"
            )
            for j in range(sides):
                k = (j + 1) % sides
                face(
                    [aa[j], aa[k], bb[k], bb[j]],
                    key,
                    [
                        (j / sides, 1),
                        ((j + 1) / sides, 1),
                        ((j + 1) / sides, 0),
                        (j / sides, 0),
                    ],
                )
        handle = []
        for j in range(9):
            a = math.pi / 2 - j * math.pi / 8
            sign = -1 if index in (3, 11) else 1
            handle.append(
                (
                    cx + sign * (0.037 + 0.027 * math.cos(a)),
                    cy,
                    z0 + h * 0.52 + h * 0.29 * math.sin(a),
                )
            )
        for a, b in zip(handle, handle[1:]):
            seg(a, b, 0.006, "glasshandle", 5)
    for cx, cy in ASHTRAYS:
        loops = []
        sides = 16
        for z, r in [
            (TOP, 0.043),
            (TOP + 0.019, 0.059),
            (TOP + 0.019, 0.046),
            (TOP + 0.006, 0.037),
        ]:
            loops.append(
                [
                    (
                        cx + r * math.cos(j * math.tau / sides),
                        cy + r * math.sin(j * math.tau / sides),
                        z,
                    )
                    for j in range(sides)
                ]
            )
        face(loops[0][::-1], "ceramic")
        face(loops[-1], "ashpink")
        for row, (aa, bb) in enumerate(zip(loops, loops[1:])):
            for j in range(sides):
                k = (j + 1) % sides
                face([aa[j], aa[k], bb[k], bb[j]], "ceramic" if row < 2 else "ashpink")
    m.smooth(
        {
            PREFIX + k
            for k in ("rededge", "steel", "glassrim", "glassinner", "glasshandle")
        }
        | {PREFIX + "mug" + str(i) for i in range(len(MUGS))}
    )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, source_art)
    m = world(whole_mesh(images))
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    result = Mesh()
    # Partition the complete object exactly once at the genuine source-cell boundary.
    for i, (ps, ma, uv) in enumerate(m.faces):
        if gy == 1 and all(abs(p[1] - 0.5) < 1e-10 for p in ps):
            continue
        vertices = clean_polygon(
            clip_polygon(
                list(zip(ps, uv)), 0, 1 if gy == 0 else -1, 0.5 if gy == 0 else -0.5
            )
        )
        if len(vertices) < 3:
            continue
        normals = (
            m.face_normals.get(i)
            if len(vertices) == len(ps)
            and all(tuple(p) == tuple(q) for (p, u), q in zip(vertices, ps))
            else None
        )
        result.face(
            [(x - gx, y - gy, z) for (x, y, z), u in vertices],
            ma,
            [u for p, u in vertices],
            normals,
        )
    return (
        result,
        "Two-cell perpendicular purple bartender counter, original decorated doors, twelve clear mugs, ashtrays and red raised cantilever stools",
    )
