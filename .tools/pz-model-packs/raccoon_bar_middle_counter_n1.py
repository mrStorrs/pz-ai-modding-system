"""Two-cell bartender counter with open troughs, original panels and cantilever stools."""

from pathlib import Path
import math, sys
from PIL import Image

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {"shisan_bar_36", "shisan_bar_37"}
PREFIX = "bar_middle_counter_n1_"
K = 78.383666
TOP = 87 / K
UNDERSIDE = 81 / K


def project(x, y, z):
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def materials(images, art):
    if PREFIX + "top" in images:
        return
    if not art or not NAMES.issubset(art):
        raise ValueError("Both original N1 sections required")
    whole = Image.new("RGBA", (256, 320))
    for n in sorted(NAMES):
        v, im = art[n]
        gx = 0 if n.endswith("_36") else 1
        whole.alpha_composite(im, (64 * gx + v[4], 32 * gx + v[5]))
    colors = {
        "purple": (61, 26, 82),
        "lightpurple": (82, 43, 105),
        "darkpurple": (39, 17, 52),
        "back": (64, 31, 81),
        "edge": (150, 157, 149),
        "black": (27, 32, 35),
        "steel": (175, 178, 164),
        "steelshade": (117, 122, 112),
        "red": (142, 50, 57),
        "rededge": (116, 37, 43),
        "gray": (76, 78, 73),
        "grayback": (66, 68, 63),
        "blue": (68, 61, 192),
        "yellow": (190, 199, 30),
        "amber": (121, 66, 17),
        "darkglass": (13, 36, 44),
        "gold": (174, 126, 39),
        "white": (169, 178, 164),
        "wear": (128, 102, 58),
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
        lambda c: c[0] > 110 and c[1] > 70 or max(c[:3]) < 65,
        (175, 137, 93),
    )
    recover(
        "leftdoor",
        (64, 64),
        lambda u, v: (-0.46 + 0.92 * u, 0.505, 0.03 + 0.62 * (1 - v)),
        lambda c: c[2] > c[1] * 1.1 and c[0] > c[1] * 1.1,
        (52, 24, 68),
    )
    recover(
        "fridge",
        (64, 64),
        lambda u, v: (0.54 + 0.92 * u, 0.506, 0.03 + 0.62 * (1 - v)),
        lambda c: max(c[:3]) - min(c[:3]) < 35,
        (71, 73, 69),
    )
    recover(
        "shelf0",
        (64, 24),
        lambda u, v: (-0.455 + 0.91 * u, 0.20 + 0.265 * v, 0.715),
        lambda c: max(c[:3]) < 95 and c[1] >= c[0] * 0.8 and c[1] >= c[2] * 0.75,
        (24, 29, 28),
    )
    images[PREFIX + "shelf1"] = Image.new("RGBA", (4, 4), (35, 15, 48, 255))
    for i in range(2):
        cx = 0.1640625 + i
        cy = -0.4375
        recover(
            "seat" + str(i),
            (48, 48),
            lambda u, v: (cx - 0.16 + 0.32 * u, cy - 0.16 + 0.32 * v, 0.85),
            lambda c: c[0] > 85 and c[0] > c[1] * 1.4 and c[0] > c[2] * 1.25,
            (145, 52, 58),
        )
    for i, cx, cy, height, r, base in [
        (0, 0.66, 0.29, 0.32, 0.048, colors["amber"]),
        (1, 0.86, 0.36, 0.23, 0.054, colors["darkglass"]),
    ]:

        def point(u, v):
            z = 0.715 + height * (1 - v)
            t = 1 - v
            rad = (
                r * (0.9 + 0.1 * t / 0.64)
                if t <= 0.64
                else r * (1 - (t - 0.64) / 0.14 * 0.6) if t <= 0.78 else r * 0.4
            )
            angle = u * math.tau
            return cx + rad * math.cos(angle), cy + rad * math.sin(angle), z

        tex = Image.new("RGBA", (96, 48))
        data = []
        count = 0
        for v in range(48):
            for u in range(96):
                angle = (u + 0.5) / 96 * math.tau
                pos = point((u + 0.5) / 96, (v + 0.5) / 48)
                px, py = project(*pos)
                col = whole.getpixel((round(px), round(py)))
                valid = (
                    math.cos(angle) + math.sin(angle) > 0.35
                    and col[3] > 220
                    and not (col[2] > col[1] * 1.3 and col[2] > col[0] * 1.15)
                )
                if valid:
                    count += 1
                data.append((col[:3] if valid else base) + (255,))
        tex.putdata(data)
        tex.info["seed_count"] = count
        tex.info["domain"] = "bottle physical visible facets; plain unseen reverse"
        images[PREFIX + "bottle" + str(i)] = tex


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
        x0 = -0.455 + cell
        x1 = 0.455 + cell
        if cell == 0:
            box(x0, x1, 0.485, 0.505, 0.03, 0.65, "darkpurple", front="leftdoor")
        else:
            # Two real refrigerator panels retain the original source drawing on their front fields.
            for a, b in [(0.54, 0.985), (0.994, 1.46)]:
                q = Mesh()
                q.box(a, b, 0.485, 0.506, 0.03, 0.65, PREFIX + "gray")
                for j, (ps, ma, uv) in enumerate(q.faces):
                    face(
                        ps,
                        "fridge" if j == 3 else "gray",
                        (
                            [
                                ((x - 0.54) / 0.92, 1 - (z - 0.03) / 0.62)
                                for x, y, z in ps
                            ]
                            if j == 3
                            else None
                        ),
                    )
        box(x0, x1, 0.488, 0.512, 0.65, 0.678, "darkpurple")
    # Observed purple corner posts reach the actual floor.
    for x in (-0.475, 1.475):
        box(x - 0.025, x + 0.025, 0.45, 0.50, 0, 0.20, "purple")
    # Two red upholstered seats with worn original top surfaces and connected steel cantilevers.
    for i in range(2):
        cx = 0.1640625 + i
        cy = -0.4375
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
                (x, -0.32, 0.75),
            ]
            for a, b in zip(path, path[1:]):
                seg(a, b, 0.027, "steel", 8)
        seg((cx - 0.115, -0.23, 0.34), (cx + 0.115, -0.23, 0.34), 0.023, "steel", 8)
        # Raised cantilever bases terminate inside the counter rear shell.
        for x in (cx - 0.115, cx + 0.115):
            box(x - 0.035, x + 0.035, -0.30, 0.36, 0.20, 0.235, "steelshade")

    # Two source-visible lying tumblers on the left shelf, with finite open mouths.
    def tumbler(a, b, r, key):
        axis = [b[j] - a[j] for j in range(3)]
        length = math.sqrt(sum(x * x for x in axis))
        axis = [x / length for x in axis]
        ref = (0, 0, 1)
        u = [
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        ]
        l = math.sqrt(sum(x * x for x in u))
        u = [x / l for x in u]
        v = [
            axis[(j + 1) % 3] * u[(j + 2) % 3] - axis[(j + 2) % 3] * u[(j + 1) % 3]
            for j in range(3)
        ]
        loops = []
        for p, rad in [
            (a, r * 0.86),
            (b, r),
            (b, r * 0.78),
            (tuple(b[j] - axis[j] * 0.045 for j in range(3)), r * 0.70),
        ]:
            loops.append(
                [
                    tuple(
                        p[j]
                        + rad
                        * (
                            u[j] * math.cos(k * math.tau / 12)
                            + v[j] * math.sin(k * math.tau / 12)
                        )
                        for j in range(3)
                    )
                    for k in range(12)
                ]
            )
        face(loops[0][::-1], key)
        face(loops[-1], key)
        for row in range(3):
            aa, bb = loops[row], loops[row + 1]
            for j in range(12):
                k = (j + 1) % 12
                face([aa[j], aa[k], bb[k], bb[j]], key)

    tumbler((-0.37, 0.36, 0.7585), (-0.20, 0.34, 0.7585), 0.044, "blue")
    tumbler((-0.23, 0.39, 0.7615), (-0.04, 0.36, 0.7615), 0.047, "yellow")

    # The right shelf holds one tall amber bottle and one squat dark bottle.
    def bottle(cx, cy, base, height, r, key, cap):
        levels = [
            (0, r * 0.9),
            (0.64, r),
            (0.78, r * 0.4),
            (0.96, r * 0.4),
            (1, r * 0.46),
        ]
        loops = []
        sides = 16
        for t, rad in levels:
            loops.append(
                [
                    (
                        cx + rad * math.cos(j * math.tau / sides),
                        cy + rad * math.sin(j * math.tau / sides),
                        base + height * t,
                    )
                    for j in range(sides)
                ]
            )
        face(loops[0][::-1], key)
        face(loops[-1], cap)
        for row, (aa, bb) in enumerate(zip(loops, loops[1:])):
            for j in range(sides):
                k = (j + 1) % sides
                face(
                    [aa[j], aa[k], bb[k], bb[j]],
                    cap if row == 3 else key,
                    [
                        (j / sides, 1 - levels[row][0]),
                        ((j + 1) / sides, 1 - levels[row][0]),
                        ((j + 1) / sides, 1 - levels[row + 1][0]),
                        (j / sides, 1 - levels[row + 1][0]),
                    ],
                )

    bottle(0.66, 0.29, 0.715, 0.32, 0.048, "bottle0", "gold")
    bottle(0.86, 0.36, 0.715, 0.23, 0.054, "bottle1", "darkglass")
    m.smooth(
        {
            PREFIX + k
            for k in (
                "rededge",
                "steel",
                "blue",
                "yellow",
                "amber",
                "darkglass",
                "bottle0",
                "bottle1",
            )
        }
    )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, source_art)
    m = whole_mesh(images)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    result = Mesh()
    # Partition the complete object exactly once at the genuine source-cell boundary.
    for i, (ps, ma, uv) in enumerate(m.faces):
        if gx == 1 and all(abs(p[0] - 0.5) < 1e-10 for p in ps):
            continue
        vertices = clean_polygon(
            clip_polygon(
                list(zip(ps, uv)), 1 if gx == 0 else -1, 0, 0.5 if gx == 0 else -0.5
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
        "Two-cell purple bartender counter, open storage troughs, purple door, refrigerator, loose cups/bottles and red cantilever stools",
    )
