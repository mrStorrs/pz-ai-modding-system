"""Two-cell King's Treasure Box cabinet with original artwork and physical interface recesses."""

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

NAMES = {"shisan_furniture_3_" + str(i) for i in range(16, 20)}
PREFIX = "vending_machine2_"
K = 78.383666
X0 = -0.2734375
X1 = 1.3125
Y0 = -0.46875
Y1 = 0.3984375
H = 187 / K
BEVEL = 0.002
BASE_RADIUS = 0.12
BASE_HEIGHT = 0.04
W = X1 - X0
D = Y1 - Y0


def world(m, facing):
    return (
        m
        if facing == "S"
        else m.transformed(270, dy=1).transformed(dx=-0.01171875, dy=-0.01953125)
    )


def project(p, f):
    x, y, z = p
    return (
        (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)
        if f == "S"
        else (64 * (x + y) + 0.5, 255 + 32 * (y - x) - K * z)
    )


def front_uv(p, f):
    x, y, z = p
    d = Y1 - y
    return ((x + (d if f == "S" else -d) - X0) / W, 1 - (z + 64 * d / K) / H)


def bounds(u0, u1, v0, v1):
    return (
        X0 + W * u0 / 256,
        X0 + W * u1 / 256,
        H * (1 - v1 / 384),
        H * (1 - v0 / 384),
    )


def polygon_area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def features():
    out = [
        {
            "name": "display",
            "bounds": bounds(14, 185, 35, 254),
            "offset": -0.012,
            "inset": 0.025,
            "radius": 0.120,
            "back": "front",
        },
        {
            "name": "pickup",
            "bounds": bounds(43, 165, 318, 342),
            "offset": -0.100,
            "inset": 0.008,
            "radius": 0.014,
            "back": "pickup",
        },
        {
            "name": "payment",
            "bounds": bounds(215, 230, 119, 127),
            "offset": -0.030,
            "inset": 0.002,
            "radius": 0,
            "back": "slot",
        },
        {
            "name": "latch",
            "bounds": bounds(184, 204, 274, 294),
            "offset": 0.030,
            "inset": 0.008,
            "radius": 0,
            "back": "latch",
        },
    ]
    for row, (v0, v1) in enumerate(((182, 190), (200, 207), (214, 221), (228, 235))):
        for column, u in enumerate((214, 222, 229, 236, 243)):
            out.append(
                {
                    "name": "key_" + str(row) + "_" + str(column),
                    "bounds": bounds(u - 2.5, u + 2.5, v0, v1),
                    "offset": 0.004,
                    "inset": 0,
                    "radius": 0,
                    "back": "front",
                }
            )
    return out


def materials(images, art):
    if PREFIX + "frontS" in images:
        return
    if not art or not NAMES.issubset(art):
        raise ValueError("Vending Machine2 requires all four original source sections")
    scenes = {}
    for f, items in {
        "S": [(16, 0, 0), (17, 1, 0)],
        "E": [(19, 0, 0), (18, 0, 1)],
    }.items():
        canvas = Image.new("RGBA", (400, 400))
        for number, gx, gy in items:
            v, im = art["shisan_furniture_3_" + str(number)]
            canvas.alpha_composite(
                im, (128 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5])
            )
        scenes[f] = canvas
    colors = {
        "black": (20, 23, 20),
        "well": (38, 40, 32),
        "slot": (44, 18, 14),
        "edge": (110, 108, 22),
        "back": (117, 119, 5),
        "bezel": (192, 174, 43),
        "innerbezel": (213, 213, 165),
    }
    for key, c in colors.items():
        images[PREFIX + key] = Image.new("RGBA", (4, 4), c + (255,))

    def sample(key, size, point, f, valid, base, domain):
        out = []
        seeds = []
        canvas = scenes[f]
        for v in range(size[1]):
            for u in range(size[0]):
                p = point((u + 0.5) / size[0], (v + 0.5) / size[1])
                px, py = project(p, f)
                ix, iy = round(px + 128), round(py)
                c = (
                    canvas.getpixel((ix, iy))
                    if 0 <= ix < 400 and 0 <= iy < 400
                    else (0, 0, 0, 0)
                )
                good = c[3] > 220 and valid(c) and domain(p)
                out.append(c[:3] if good else None)
                if good:
                    seeds.append(c[:3])
        assert seeds, key
        fallback = base or tuple(
            sorted(c[j] for c in seeds)[len(seeds) // 2] for j in range(3)
        )
        tex = Image.new("RGBA", size)
        tex.putdata([(c or fallback) + (255,) for c in out])
        tex.info.update(
            seed_count=len(seeds), domain="actual physical " + key + " surface only"
        )
        images[PREFIX + key] = tex

    yellow = (
        lambda c: c[0] > 0.78 * c[1]
        and c[0] < 1.30 * c[1]
        and c[0] > 1.6 * c[2]
        and c[1] > 1.6 * c[2]
        and min(c[0], c[1]) > 35
    )
    for f in ("S", "E"):
        sample(
            "front" + f,
            (192, 256),
            lambda u, v: (X0 + W * u, Y1, H * (1 - v)),
            f,
            lambda c: True,
            colors["black"],
            lambda p: True,
        )
        sample(
            "roof" + f,
            (128, 64),
            lambda u, v: (X0 + W * u, Y0 + D * v, H),
            f,
            yellow,
            None,
            lambda p: X0 + 0.012 < p[0] < X1 - 0.012 and Y0 + 0.012 < p[1] < Y1 - 0.012,
        )
    for f in ("S", "E"):
        for name, key, allowed in [
            ("pickup", "black", lambda c: True),
            (
                "latch",
                "black",
                lambda c: max(c[:3]) < 180 and max(c[:3]) - min(c[:3]) < 45,
            ),
        ]:
            feature = next(q for q in features() if q["name"] == name)
            a, b, c, d = feature["bounds"]
            q = feature["inset"]
            y = Y1 + feature["offset"]
            if name == "pickup":
                domain = (
                    lambda p: 48 / 256 < front_uv(p, f)[0] < 161 / 256
                    and 320 / 384 < front_uv(p, f)[1] < 339 / 384
                )
            else:
                domain = (
                    lambda p: 180 / 256 < front_uv(p, f)[0] < 210 / 256
                    and 270 / 384 < front_uv(p, f)[1] < 300 / 384
                )
            sample(
                name + f,
                (96, 32) if name == "pickup" else (32, 32),
                lambda u, v: (
                    a + q + (b - a - 2 * q) * u,
                    y,
                    c + q + (d - c - 2 * q) * (1 - v),
                ),
                f,
                allowed,
                colors[key],
                domain,
            )
            images[PREFIX + name + f].info[
                "occlusion_rule"
            ] = "source opening/housing only; foreground fascia excluded; unknown field plain black"
    sample(
        "right",
        (80, 256),
        lambda u, v: (X1, Y0 + D * u, H * (1 - v)),
        "S",
        yellow,
        None,
        lambda p: Y0 + 0.02 < p[1] < Y1 - 0.025 and 0.02 < p[2] < H - 0.02,
    )
    sample(
        "left",
        (80, 256),
        lambda u, v: (X0, Y0 + D * u, H * (1 - v)),
        "E",
        yellow,
        None,
        lambda p: Y0 + 0.02 < p[1] < Y1 - 0.025 and 0.02 < p[2] < H - 0.02,
    )
    sidecolors = list(images[PREFIX + "left"].getdata()) + list(
        images[PREFIX + "right"].getdata()
    )
    base = tuple(
        sorted(c[j] for c in sidecolors)[len(sidecolors) // 2] for j in range(3)
    )
    images[PREFIX + "back"] = Image.new("RGBA", (4, 4), base + (255,))


def rounded(x0, x1, z0, z1, r):
    if not r:
        return [(x0, z0), (x0, z1), (x1, z1), (x1, z0)], []
    poly = []
    corners = []
    for cx, cz, a, corner in [
        (x1 - r, z1 - r, 0, (x1, z1)),
        (x0 + r, z1 - r, 90, (x0, z1)),
        (x0 + r, z0 + r, 180, (x0, z0)),
        (x1 - r, z0 + r, 270, (x1, z0)),
    ]:
        arc = []
        for j in range(5):
            t = math.radians(a + j * 90 / 4)
            arc.append((cx + r * math.cos(t), cz + r * math.sin(t)))
        poly.extend(arc)
        corners.append((corner, arc))
    return poly[::-1], corners


def whole_mesh(images, facing):
    m = Mesh()
    frontkey = "front" + facing

    def face(ps, key, uv=None):
        m.face(ps, PREFIX + key, uv)

    def frontface(poly, y, key):
        if polygon_area(poly) > 0:
            poly = poly[::-1]
        ps = [(x, y, z) for x, z in poly]
        if key == frontkey:
            uv = [front_uv(p, facing) for p in ps]
        elif key.startswith(("pickup", "latch")):
            feature = next(q for q in features() if key.startswith(q["name"]))
            a, b, c, d = feature["bounds"]
            q = feature["inset"]
            uv = [
                ((x - a - q) / (b - a - 2 * q), 1 - (z - c - q) / (d - c - 2 * q))
                for x, y, z in ps
            ]
        else:
            uv = None
        face(ps, key, uv)

    shape = rounded(X0, X1, Y0, Y1, BEVEL)[0][::-1]
    base = rounded(X0, X1, Y0, Y1, BASE_RADIUS)[0][::-1]
    face([(x, y, 0) for x, y in base[::-1]], "black")
    face(
        [(x, y, H) for x, y in shape],
        "roof" + facing,
        [((x - X0) / W, (y - Y0) / D) for x, y in shape],
    )
    for j, (a, b) in enumerate(zip(shape, shape[1:] + shape[:1])):
        c, d = base[j], base[(j + 1) % len(base)]
        isfront = abs(a[1] - Y1) < 1e-9 and abs(b[1] - Y1) < 1e-9
        if isfront:
            frontface(
                [(c[0], 0), (d[0], 0), (b[0], BASE_HEIGHT), (a[0], BASE_HEIGHT)],
                Y1,
                frontkey,
            )
            continue
        face(
            [
                (c[0], c[1], 0),
                (d[0], d[1], 0),
                (b[0], b[1], BASE_HEIGHT),
                (a[0], a[1], BASE_HEIGHT),
            ],
            "black",
        )
        ps = [
            (a[0], a[1], BASE_HEIGHT),
            (b[0], b[1], BASE_HEIGHT),
            (b[0], b[1], H),
            (a[0], a[1], H),
        ]
        right = abs(a[0] - X1) < 1e-9 and abs(b[0] - X1) < 1e-9
        left = abs(a[0] - X0) < 1e-9 and abs(b[0] - X0) < 1e-9
        key = (
            "right"
            if right
            else (
                "left"
                if left
                else "edge" if max(a[1], b[1]) > Y1 - BEVEL - 1e-9 else "back"
            )
        )
        face(
            ps,
            key,
            (
                [((y - Y0) / D, 1 - z / H) for x, y, z in ps]
                if key in ("right", "left")
                else None
            ),
        )
    fs = features()
    xs = sorted({X0 + BEVEL, X1 - BEVEL} | {x for f in fs for x in f["bounds"][:2]})
    zs = sorted({BASE_HEIGHT, H} | {z for f in fs for z in f["bounds"][2:]})
    # Grid cuts remove the real interface footprints before adding their finite return walls.
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            x = (x0 + x1) / 2
            z = (z0 + z1) / 2
            if any(
                a <= x <= b and c <= z <= d for a, b, c, d in (f["bounds"] for f in fs)
            ):
                continue
            frontface([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], Y1, frontkey)
    for f in fs:
        x0, x1, z0, z1 = f["bounds"]
        outer, corners = rounded(x0, x1, z0, z1, f["radius"])
        q = f["inset"]
        inner, _ = rounded(x0 + q, x1 - q, z0 + q, z1 - q, max(0, f["radius"] - q))
        y = Y1 + f["offset"]
        # Rounded corners retain actual front skin outside the display/pickup opening.
        for corner, arc in corners:
            for a, b in zip(arc, arc[1:]):
                frontface([corner, a, b], Y1, frontkey)
        if len(inner) != len(outer):
            raise ValueError("Feature loop mismatch")
        if f["name"] == "display":
            ps = [(x, y, z) for x, z in inner]
            uv = [
                (
                    (20 + (180 - 20) * (x - (x0 + q)) / (x1 - x0 - 2 * q)) / 256,
                    (42 + (249 - 42) * (z1 - q - z) / (z1 - z0 - 2 * q)) / 384,
                )
                for x, z in inner
            ]
            face(ps, frontkey, uv)
            middle, _ = rounded(
                x0 + 0.012, x1 - 0.012, z0 + 0.012, z1 - 0.012, f["radius"] - 0.012
            )
            pairs = [
                (outer, Y1, middle, Y1 + 0.004, "bezel"),
                (middle, Y1 + 0.004, inner, y, "innerbezel"),
            ]
            for aa, ya, bb, yb, key in pairs:
                for a, b, c, d in zip(aa, aa[1:] + aa[:1], bb[1:] + bb[:1], bb):
                    face(
                        [
                            (a[0], ya, a[1]),
                            (b[0], ya, b[1]),
                            (c[0], yb, c[1]),
                            (d[0], yb, d[1]),
                        ],
                        key,
                    )
        else:
            backkey = (
                frontkey
                if f["back"] == "front"
                else (
                    f["back"] + facing
                    if f["back"] in ("pickup", "latch")
                    else f["back"]
                )
            )
            frontface(inner, y, backkey)
            for a, b, c, d in zip(
                outer, outer[1:] + outer[:1], inner[1:] + inner[:1], inner
            ):
                ps = [
                    (a[0], Y1, a[1]),
                    (b[0], Y1, b[1]),
                    (c[0], y, c[1]),
                    (d[0], y, d[1]),
                ]
                key = "well" if f["offset"] < 0 else "black"
                face(ps, key)

    m.smooth({PREFIX + "bezel", PREFIX + "innerbezel"})
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, source_art)
    f = props["Facing"]
    m = world(whole_mesh(images, f), f)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    out = Mesh()
    axis = 0 if f == "S" else 1
    cell = gx if f == "S" else gy
    for i, (ps, ma, uv) in enumerate(m.faces):
        if cell == 1 and all(abs(p[axis] - 0.5) < 1e-10 for p in ps):
            continue
        vertices = clean_polygon(
            clip_polygon(
                list(zip(ps, uv)),
                (1 if cell == 0 else -1) if axis == 0 else 0,
                (1 if cell == 0 else -1) if axis == 1 else 0,
                0.5 if cell == 0 else -0.5,
            )
        )
        if len(vertices) >= 3:
            normals = (
                m.face_normals.get(i)
                if len(vertices) == len(ps)
                and all(math.dist(p, q) < 1e-6 for (p, u), q in zip(vertices, ps))
                else None
            )
            out.face(
                [(x - gx, y - gy, z) for (x, y, z), u in vertices],
                ma,
                [u for p, u in vertices],
                normals,
            )
    return (
        out,
        "Source-finished yellow King's Treasure Box vending cabinet, original illustrated panel/Japanese graphics, finite rounded display bezel, payment recess, raised keys/latch and genuine pickup well",
    )
