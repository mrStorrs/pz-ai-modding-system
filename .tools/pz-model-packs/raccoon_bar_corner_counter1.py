"""Source-shaped purple corner pedestal with metal footrest, dragon and potted plant."""

from pathlib import Path
import sys, math
from PIL import Image

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh

NAMES = {"shisan_bar_" + str(i) for i in (0, 8, 16, 24)}
PREFIX = "bar_corner_counter1_"
K = 78.383666
TOP = 87 / K
UNDERSIDE = 81 / K
STEP = 20.5 / K
PEDESTAL_RINGS = (
    (0.146, 0.243, -0.168, 0.045, 0.004),
    (0.764, 0.150, -0.044, 0.225, 0.004),
    (UNDERSIDE, -0.040, 0.105, 0.075, 0.125),
)
FOOTREST = (0.135, 0.474, -0.380, -0.044, 0.14, 0.025)
FRONT_FINISH = "pedestal_front"
BACK_FINISH = "pedestal_back"
BACK_EDGES = (0, 1, 12)
FRONT_EDGES = tuple(range(2, 12))
PANEL_TEXELS = 12
BAND_TEXELS = 32
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
ANCHORS = {"S": (0, 0), "E": (0, 0), "N": (-1, 1), "W": (2, 1)}
ITEM_MASKS = {
    "S": ((76, 81, 99, 135), (87, 103, 117, 147)),
    "E": ((35, 80, 60, 129), (63, 80, 87, 126)),
    "N": ((27, 99, 51, 153), (18, 92, 45, 135)),
    "W": ((71, 103, 97, 155), (44, 121, 72, 160)),
}


def profile(x0, x1, y0, y1, radius, cut):
    out = [(x1 - cut, y0), (x1, y0 + cut), (x1, y1), (x0 + radius, y1)]
    for j in range(1, 9):
        a = math.pi / 2 + j * math.pi / 16
        out.append(
            (x0 + radius + radius * math.cos(a), y1 - radius + radius * math.sin(a))
        )
    out.append((x0, y0))
    return out


def project(x, y, z, facing):
    a = math.radians(ANGLES[facing])
    xx = x * math.cos(a) - y * math.sin(a)
    yy = x * math.sin(a) + y * math.cos(a)
    dx, dy = ANCHORS[facing]
    return 64 * (xx - yy) + 64 + dx, 224 + 32 * (xx + yy) - K * z + dy


def inside(p, poly):
    count = 0
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            count += 1
    return bool(count % 2)


def pedestal_rings():
    return [
        (height, profile(x0, 0.484375, -0.390625, y1, radius, cut))
        for height, x0, y1, radius, cut in PEDESTAL_RINGS
    ]


def pedestal_panels(rings):
    for band, ((z0, lower), (z1, upper)) in enumerate(zip(rings, rings[1:])):
        for edge in range(len(lower)):
            next_edge = (edge + 1) % len(lower)
            yield band, edge, (
                (*lower[edge], z0),
                (*lower[next_edge], z0),
                (*upper[next_edge], z1),
                (*upper[edge], z1),
            )


def pedestal_finish(images, canvases):
    # The W sprite shows the corner and both back panels, E shows the rounded front.
    panels = list(pedestal_panels(pedestal_rings()))
    for key, edges, facing in (
        (BACK_FINISH, BACK_EDGES, "W"),
        (FRONT_FINISH, FRONT_EDGES, "E"),
    ):
        canvas = canvases[facing]
        tex = Image.new("RGBA", (PANEL_TEXELS * len(edges), BAND_TEXELS * 2))
        for band, edge, points in panels:
            if edge not in edges:
                continue
            samples = {}
            for y in range(BAND_TEXELS):
                v = (y + 0.5) / BAND_TEXELS
                for x in range(PANEL_TEXELS):
                    u = (x + 0.5) / PANEL_TEXELS
                    # Follow the same diagonal as the OBJ polygon fan.
                    weights = (
                        (1 - u, u + v - 1, 1 - v, 0)
                        if u + v >= 1
                        else (v, 0, u, 1 - u - v)
                    )
                    p = tuple(
                        sum(weight * pt[i] for weight, pt in zip(weights, points))
                        for i in range(3)
                    )
                    px, py = project(*p, facing)
                    r, g, b, a = canvas.getpixel((math.floor(px), math.floor(py)))
                    # Low-saturation pixels belong to the metal footrest beneath the paint.
                    limit = 144 if facing == "W" else 112
                    if a >= 200 and max(r, b) <= limit and max(r, b) - g >= 20:
                        samples[x, y] = tuple(round(c * 1.12) for c in (r, g, b)) + (255,)
            x0 = edges.index(edge) * PANEL_TEXELS
            y0 = (1 - band) * BAND_TEXELS
            for y in range(BAND_TEXELS):
                row = [x for x in range(PANEL_TEXELS) if (x, y) in samples]
                for x in range(PANEL_TEXELS):
                    nearest = (min(row, key=lambda i: abs(i - x)), y) if row else None
                    if nearest is None and samples:
                        nearest = min(samples, key=lambda p: abs(p[1] - y) + abs(p[0] - x))
                    color = samples.get(nearest, (68, 35, 82, 255))
                    tex.putpixel((x0 + x, y0 + y), color)
        images[PREFIX + key] = tex


def materials(images, source_art):
    if PREFIX + "top" in images:
        return
    if not source_art or not NAMES.issubset(source_art):
        raise ValueError("Corner counter requires all four original source sprites")
    canvases = {}
    for n in sorted(NAMES):
        v, im = source_art[n]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        canvases[{0: "S", 8: "E", 16: "N", 24: "W"}[int(n.rsplit("_", 1)[1])]] = canvas
    pedestal_finish(images, canvases)
    domains = {
        "top": profile(-0.125, 0.5, -0.421875, 0.203125, 0.15625, 0.15625),
        "step": profile(*FOOTREST),
    }
    ranges = {
        "top": (-0.125, 0.5, -0.421875, 0.203125, TOP),
        "step": (*FOOTREST[:4], STEP),
    }
    for key, poly in domains.items():
        x0, x1, y0, y1, z = ranges[key]
        pixels = []
        seeds = []
        for v in range(64):
            for u in range(64):
                x = x0 + (x1 - x0) * (u + 0.5) / 64
                y = y0 + (y1 - y0) * (v + 0.5) / 64
                colors = []
                if inside((x, y), poly):
                    for facing, canvas in canvases.items():
                        px, py = project(x, y, z, facing)
                        if key == "top" and any(
                            a <= px <= c and b <= py <= d
                            for a, b, c, d in ITEM_MASKS[facing]
                        ):
                            continue
                        ix, iy = round(px), round(py)
                        if not (0 <= ix < 128 and 0 <= iy < 256):
                            continue
                        r, g, b, a = canvas.getpixel((ix, iy))
                        valid = a > 220 and (
                            (
                                r > 140
                                and g > 110
                                and b > 65
                                and r > g * 1.03
                                and g > b * 1.12
                            )
                            if key == "top"
                            else (
                                min(r, g, b) > 90 and max(r, g, b) - min(r, g, b) < 35
                            )
                        )
                        if valid:
                            colors.append((r, g, b))
                            seeds.append((r, g, b))
                pixels.append(
                    tuple(
                        round(sum(c[j] for c in colors) / len(colors)) for j in range(3)
                    )
                    if colors
                    else None
                )
        assert seeds, key
        base = tuple(sorted(c[j] for c in seeds)[len(seeds) // 2] for j in range(3))
        tex = Image.new("RGBA", (64, 64))
        tex.putdata([(col or base) + (255,) for col in pixels])
        tex.info["seed_count"] = len(seeds)
        tex.info["surface_bounds"] = ranges[key]
        images[PREFIX + key] = tex
    colors = {
        "rim": (172, 177, 169),
        "edge": (208, 209, 193),
        "purple": (58, 21, 77),
        "post": (51, 39, 31),
        "pot": (91, 44, 25),
        "potrim": (136, 72, 46),
        "soil": (124, 118, 92),
        "stem": (113, 100, 51),
        "leaf": (123, 117, 63),
        "gold": (177, 139, 71),
        "goldlight": (214, 183, 112),
        "golddark": (112, 81, 35),
    }
    for key, col in colors.items():
        images[PREFIX + key] = Image.new("RGBA", (4, 4), col + (255,))


def clean(points):
    out = []
    for p in points:
        if not out or math.dist(p, out[-1]) > 1e-9:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) < 1e-9:
        out.pop()
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, source_art)
    m = Mesh()

    def face(points, key, uv=None):
        points = clean(points)
        if len(points) >= 3:
            m.face(
                points,
                PREFIX + key,
                uv if uv is None or len(uv) == len(points) else None,
            )

    def box(x0, x1, y0, y1, z0, z1, key):
        q = Mesh()
        q.box(x0, x1, y0, y1, z0, z1, PREFIX + key)
        for ps, ma, uv in q.faces:
            face(ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])

    def solid(poly, z0, z1, key, upper=None):
        face([(x, y, z0) for x, y in poly[::-1]], key)
        top = [(x, y, z1) for x, y in poly]
        if upper:
            bounds = images[PREFIX + upper].info["surface_bounds"]
            a, b, c, d, z = bounds
            face(top, upper, [((x - a) / (b - a), (y - c) / (d - c)) for x, y in poly])
        else:
            face(top, key)
        for a, b in zip(poly, poly[1:] + poly[:1]):
            face(
                [
                    (a[0], a[1], z0),
                    (b[0], b[1], z0),
                    (b[0], b[1], z1),
                    (a[0], a[1], z1),
                ],
                key,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )

    def ell(x, y, z, rx, ry, rz, key, s=10, rings=4):
        m.ellipsoid(x, y, z, rx, ry, rz, PREFIX + key, s, rings)

    def seg(a, b, r, key, s=6):
        m.segment(a, b, r, PREFIX + key, s)

    def sweep(points, radii, key, sides=8):
        q = Mesh()
        loops = []
        for i, p in enumerate(points):
            a = points[max(0, i - 1)]
            b = points[min(len(points) - 1, i + 1)]
            t = [b[j] - a[j] for j in range(3)]
            l = math.sqrt(sum(v * v for v in t))
            t = [v / l for v in t]
            ref = (0, 1, 0)
            u = [ref[j] - sum(a * b for a, b in zip(ref, t)) * t[j] for j in range(3)]
            l = math.sqrt(sum(v * v for v in u))
            u = [v / l for v in u]
            v = [
                t[(j + 1) % 3] * u[(j + 2) % 3] - t[(j + 2) % 3] * u[(j + 1) % 3]
                for j in range(3)
            ]
            r = radii[i]
            loops.append(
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
        q.face(loops[0][::-1], PREFIX + key)
        q.face(loops[-1], PREFIX + key)
        for a, b in zip(loops, loops[1:]):
            for j in range(sides):
                k = (j + 1) % sides
                q.face([a[j], a[k], b[k], b[j]], PREFIX + key)
        q.smooth({PREFIX + key})
        m.add(q)

    top = profile(-0.125, 0.5, -0.421875, 0.203125, 0.15625, 0.15625)
    solid(top, UNDERSIDE, TOP - 0.014, "rim")
    wood = profile(-0.1171875, 0.4921875, -0.4140625, 0.1953125, 0.1484375, 0.1484375)
    solid(wood, TOP - 0.014, TOP, "edge", "top")
    rings = pedestal_rings()
    face([(x, y, rings[0][0]) for x, y in rings[0][1][::-1]], "post")
    face([(x, y, rings[-1][0]) for x, y in rings[-1][1]], "purple")
    for band, edge, points in pedestal_panels(rings):
        if edge in BACK_EDGES:
            key = BACK_FINISH
            panel = BACK_EDGES.index(edge)
        else:
            key = FRONT_FINISH
            panel = FRONT_EDGES.index(edge)
        width, height = images[PREFIX + key].size
        u0 = panel * PANEL_TEXELS / (width - 1)
        u1 = ((panel + 1) * PANEL_TEXELS - 1) / (width - 1)
        v0 = (1 - band) * BAND_TEXELS / (height - 1)
        v1 = ((2 - band) * BAND_TEXELS - 1) / (height - 1)
        face(points, key, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    # The narrow real floor post continues below the raised foot platform.
    bottom = [
        (0.4453125, -0.4140625, 0),
        (0.4921875, -0.4140625, 0),
        (0.4921875, -0.3671875, 0),
        (0.4453125, -0.3671875, 0),
    ]
    upper = [
        (0.42875, -0.421875, 0.22),
        (0.5, -0.421875, 0.22),
        (0.5, -0.350625, 0.22),
        (0.42875, -0.350625, 0.22),
    ]
    face(bottom[::-1], "purple")
    face(upper, "purple")
    for j in range(4):
        k = (j + 1) % 4
        face([bottom[j], bottom[k], upper[k], upper[j]], "purple")
    step = profile(*FOOTREST)
    solid(step, 18 / K, STEP, "edge", "step")
    # Soil-filled tapered pot: the visible inner wall and recessed soil are real geometry.
    cx, cy = 0.03515625, -0.30859375
    z0 = TOP
    z1 = TOP + 0.17
    zsoil = z1 - 0.018
    sides = 16
    outer0 = [
        (
            cx + 0.070 * math.cos(j * math.tau / sides),
            cy + 0.070 * math.sin(j * math.tau / sides),
            z0,
        )
        for j in range(sides)
    ]
    outer1 = [
        (
            cx + 0.100 * math.cos(j * math.tau / sides),
            cy + 0.100 * math.sin(j * math.tau / sides),
            z1,
        )
        for j in range(sides)
    ]
    inner = [
        (
            cx + 0.089 * math.cos(j * math.tau / sides),
            cy + 0.089 * math.sin(j * math.tau / sides),
            z1,
        )
        for j in range(sides)
    ]
    soil = [
        (
            cx + 0.085 * math.cos(j * math.tau / sides),
            cy + 0.085 * math.sin(j * math.tau / sides),
            zsoil,
        )
        for j in range(sides)
    ]
    face(outer0[::-1], "pot")
    face(soil, "soil")
    for j in range(sides):
        k = (j + 1) % sides
        face([outer0[j], outer0[k], outer1[k], outer1[j]], "pot")
        face([outer1[j], outer1[k], inner[k], inner[j]], "potrim")
        face([inner[j], inner[k], soil[k], soil[j]], "pot")
    stem = [
        (cx, cy, zsoil),
        (cx - 0.01, cy + 0.006, 1.35),
        (cx, cy, 1.43),
        (cx - 0.018, cy - 0.002, 1.51),
        (cx - 0.004, cy - 0.01, 1.59),
        (cx - 0.009, cy, 1.68),
    ]
    for a, b in zip(stem, stem[1:]):
        seg(a, b, 0.0027, "stem", 6)

    def stem_at(z):
        for a, b in zip(stem, stem[1:]):
            if a[2] <= z <= b[2]:
                t = (z - a[2]) / (b[2] - a[2])
                return tuple(a[k] + t * (b[k] - a[k]) for k in range(3))
        raise ValueError("Branch outside main stem")

    for j in range(1, 11):
        z = 1.31 + j * 0.031
        a = math.pi * 0.72 * j
        r = 0.025 + 0.015 * (1 - j / 12)
        root = stem_at(z)
        end = (cx + r * math.cos(a), cy + r * math.sin(a), z + 0.015)
        seg(root, end, 0.0018, "stem", 5)
        ell(*end, 0.007, 0.004, 0.017, "leaf", 8, 4)
    branch = [
        stem_at(1.37),
        (cx + 0.035, cy + 0.028, 1.43),
        (cx + 0.05, cy + 0.032, 1.50),
    ]
    for a, b in zip(branch, branch[1:]):
        seg(a, b, 0.0022, "stem", 6)
    for p in branch[1:]:
        ell(p[0] + 0.008, p[1], p[2] + 0.009, 0.009, 0.004, 0.018, "leaf", 8, 4)
    # Gilded dragon on a finite rectangular plinth, with a hollow coiled body and raised orb claw.
    dx, dy = 0.3984375, -0.2265625
    box(dx - 0.080, dx + 0.080, dy - 0.057, dy + 0.057, TOP, TOP + 0.022, "golddark")
    box(
        dx - 0.073,
        dx + 0.073,
        dy - 0.050,
        dy + 0.050,
        TOP + 0.022,
        TOP + 0.029,
        "goldlight",
    )
    body = [
        (0.42, dy, 1.505),
        (0.39, dy, 1.465),
        (0.425, dy, 1.415),
        (0.38, dy, 1.375),
        (0.325, dy, 1.35),
        (0.31, dy, 1.295),
        (0.35, dy, 1.255),
        (0.405, dy, 1.275),
        (0.44, dy, 1.32),
        (0.42, dy, 1.36),
        (0.37, dy, 1.36),
    ]
    sweep(
        body,
        [0.012, 0.013, 0.016, 0.020, 0.023, 0.025, 0.026, 0.020, 0.015, 0.011, 0.006],
        "gold",
        8,
    )
    for side in (-1, 1):
        hip = (0.35, dy + side * 0.030, 1.27)
        knee = (0.325, dy + side * 0.046, 1.215)
        ankle = (0.37, dy + side * 0.041, TOP + 0.045)
        seg(hip, knee, 0.014, "gold", 7)
        seg(knee, ankle, 0.009, "gold", 7)
        ell(
            0.385,
            dy + side * 0.041,
            TOP + 0.037,
            0.026,
            0.012,
            0.009,
            "goldlight",
            8,
            4,
        )
    ell(0.419, dy, 1.514, 0.025, 0.020, 0.026, "gold", 10, 4)
    ell(0.449, dy, 1.505, 0.026, 0.014, 0.012, "goldlight", 8, 4)
    ell(0.445, dy, 1.489, 0.022, 0.013, 0.006, "gold", 8, 4)
    for sy in (-1, 1):
        seg(
            (0.408, dy + sy * 0.015, 1.533),
            (0.400, dy + sy * 0.022, 1.560),
            0.005,
            "goldlight",
            5,
        )
        seg(
            (0.417, dy + sy * 0.013, 1.535),
            (0.426, dy + sy * 0.022, 1.548),
            0.004,
            "gold",
            5,
        )
    ball = (0.48, dy + 0.025, 1.40)
    ell(*ball, 0.018, 0.018, 0.018, "goldlight", 10, 4)
    seg((0.40, dy + 0.015, 1.411), (0.447, dy + 0.030, 1.383), 0.007, "gold", 6)
    seg((0.447, dy + 0.030, 1.383), (0.474, dy + 0.025, 1.387), 0.005, "gold", 6)
    for j in range(3):
        a = j * math.tau / 3
        seg(
            (0.474, dy + 0.025, 1.39),
            (0.48 + 0.010 * math.cos(a), dy + 0.025 + 0.010 * math.sin(a), 1.40),
            0.0025,
            "goldlight",
            5,
        )
    for side in (-1, 1):
        seg(
            (0.40, dy + side * 0.012, 1.43),
            (0.375, dy + side * 0.047, 1.405),
            0.008,
            "gold",
            6,
        )
        seg(
            (0.375, dy + side * 0.047, 1.405),
            (0.42, dy + side * 0.055, 1.415),
            0.006,
            "goldlight",
            6,
        )
    # Raised dorsal fins preserve the source's pointed silhouette without a printed sculpture card.
    for x, y, z in [body[i] for i in (1, 3, 4, 5)]:
        q = Mesh()
        q.frustum(x, y - 0.008, z - 0.003, 0.006, 0.001, 0.016, PREFIX + "goldlight", 5)
        m.add(q)
    m.smooth({PREFIX + k for k in ("pot", FRONT_FINISH, "gold", "goldlight", "leaf")})
    facing = props["Facing"]
    m = m.transformed(ANGLES[facing])
    px, py = ANCHORS[facing]
    sx = (px / 64 + py / 32) / 2
    sy = (py / 32 - px / 64) / 2
    m = m.transformed(dx=sx, dy=sy)
    return (
        m,
        "Rounded/chamfered tan corner counter on purple tapered pedestal, raised metal footrest, gold dragon statuette and sparse woody potted plant",
    )
