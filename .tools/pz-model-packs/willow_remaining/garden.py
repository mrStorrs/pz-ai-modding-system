"""Finite Willowbrook planters, ground foliage and color-matched bicycle variants."""

from math import cos, sin, tau
from random import Random
from statistics import median


from PIL import Image

from begonia_furniture import chamfer
from community_orange_bicycle import _whole_bicycle, GRID, ROTATION
from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import profiles_for_print
from mesh_clip import partition
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces
from willow_cabinet import _fit, measure, palette, material
from willow_wall_prints import closed_profile, store
from .wild_relief import wild_relief

from .source import GARDEN as NAMES, OWNER, verify


def box(m, x, y, w, d, h, mats, z=0, filled=True, thin=False):
    a, b, c, e = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    wall = min(w, d) * (0.085 if not thin else 0.046)
    m.box(a, b, c, e, z, z + 0.046, mats["wood"])
    for xa, xb in ((a, a + wall), (b - wall, b)):
        m.box(xa, xb, c, e, z + 0.033, z + h, mats["body"])
    for yc, yd in ((c, c + wall), (e - wall, e)):
        m.box(a + 0.8 * wall, b - 0.8 * wall, yc, yd, z + 0.034, z + h, mats["body"])
    for yc, yd in ((c - 0.009, c + wall + 0.011), (e - wall - 0.011, e + 0.009)):
        m.box(a - 0.009, b + 0.009, yc, yd, z + h - 0.037, z + h + 0.005, mats["wood"])
    for xa, xb in ((a - 0.009, a + wall + 0.014), (b - wall - 0.014, b + 0.009)):
        m.box(
            xa,
            xb,
            c + wall - 0.007,
            e - wall + 0.007,
            z + h - 0.037,
            z + h + 0.005,
            mats["wood"],
        )
    if filled:
        m.box(
            a + wall * 0.78,
            b - wall * 0.78,
            c + wall * 0.78,
            e - wall * 0.78,
            z + 0.028,
            z + h - 0.046,
            mats["toe"],
        )
    return z + h - 0.048


def pot(m, x, y, r, h, mats, z=0, filled=True):
    sides = 14
    rings = []
    for rad, level in (
        (r * 0.71, z),
        (r * 0.84, z + h * 0.24),
        (r, z + h * 0.91),
        (r, z + h),
        (r * 0.83, z + h),
        (r * 0.78, z + h * 0.91),
        (r * 0.61, z + h * 0.19),
    ):
        rings.append(
            [
                (x + rad * cos(i * tau / sides), y + rad * sin(i * tau / sides), level)
                for i in range(sides)
            ]
        )
    m.face(rings[0][::-1], mats["toe"])
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            k = (i + 1) % sides
            m.face([a[i], a[k], b[k], b[i]], mats["trim" if j == 2 else "body"])
    m.face(rings[-1], mats["inside"])
    if filled:
        m.frustum(x, y, z + h * 0.157, r * 0.61, r * 0.80, h * 0.66, mats["toe"], sides)
    return z + h * 0.81


def pigments(image, images, mats):
    data = [p[:3] for p in image.getdata() if p[3] >= 160]
    green = [p for p in data if p[1] > p[0] * 1.04 and p[1] > p[2] * 1.12]
    flower = [
        p
        for p in data
        if (
            p[0] > p[1] * 1.30
            or p[2] > p[1] * 1.17
            or p[0] > 151
            and p[1] > 114
            and p[2] < 93
        )
        and max(p) - min(p) > 42
        and max(p) > 105
    ]

    def swatch(rows, default, ratio=1):
        return (
            tuple(min(255, round(median(p[i] for p in rows) * ratio)) for i in range(3))
            if rows
            else default
        )

    base = swatch(green, (65, 99, 56), 1.22)
    leaf = (
        swatch(green, (73, 113, 55), 1.55),
        base,
        tuple(round(c * 0.83) for c in base),
    )
    petals = swatch(flower, (196, 136, 54), 1.25)
    for i, rgb in enumerate(leaf):
        mats[f"l{i}"] = material(images, f"willow_leaf_{i}", rgb)
    mats["petal"] = material(images, "willow_petal", petals)
    mats["stem"] = material(images, "willow_stem", (72, 85, 44))


def leaf(m, base, angle, length, width, rise, tint):
    x, y, z = base
    u, v = cos(angle), sin(angle)
    neck = (x + u * length * 0.41, y + v * length * 0.41, z + rise * 0.54)
    mid = (neck[0], neck[1], neck[2] + 0.012)
    low = (neck[0], neck[1], neck[2] - 0.009)
    shape = [
        (x, y, z),
        (neck[0] + v * width, neck[1] - u * width, neck[2]),
        (x + length * u, y + length * v, z + rise),
        (neck[0] - v * width, neck[1] + u * width, neck[2]),
    ]
    for i, a in enumerate(shape):
        b = shape[(i + 1) % 4]
        m.face([a, b, mid], tint)
        m.face([b, a, low], tint)


def branch_cluster(m, x, y, z, w, d, h, count, mats, seed, style):
    g = Random(seed)
    if z == 0:
        m.frustum(x, y, 0, 0.016, 0.015, 0.019, mats["stem"], 7)
        z = 0.015
    for j in range(count):
        angle = j * 2.399963
        limit = (j + 0.5) / count
        span = limit**0.66
        dx, dy = w * cos(angle) * span, d * sin(angle) * span
        ht = h * (0.63 + 0.37 * (1 - span)) * g.uniform(0.85, 1.09)
        origin = (x + dx * 0.14, y + dy * 0.14, z - 0.006)
        bend = (x + dx * 0.76, y + dy * 0.73, z + ht * 0.49)
        crown = (x + dx, y + dy, z + ht)
        radius = 0.009 if style != "fern" else 0.005
        m.segment(origin, bend, radius, mats["stem"], 6)
        m.segment(bend, crown, radius * 0.90, mats["stem"], 6)
        for k, t in enumerate((0.16, 0.36, 0.55, 0.72, 0.9)):
            a, b, f = (origin, bend, t * 2) if t < 0.5 else (bend, crown, 2 * t - 1)
            pt = tuple(a[i] * (1 - f) + b[i] * f for i in range(3))
            for other in (0, 1):
                az = angle + 2.2 + other * pi_like + k * 0.36
                leaf(
                    m,
                    pt,
                    az,
                    min(0.20, h * 0.43) * g.uniform(0.68, 1.14),
                    0.035 if style != "fern" else 0.014,
                    0.041 if not other else -0.014,
                    mats[f"l{(j + k + other) % 3}"],
                )
        if style in ("flower", "pink", "sun"):
            r = 0.053 if style == "sun" else 0.029
            stem_end = (crown[0], crown[1], crown[2] + 0.031)
            m.segment(crown, stem_end, 0.011, mats["stem"], 6)
            for k in range(6):
                a = k * tau / 6
                leaf(m, stem_end, a, r, r * 0.26, 0.008, mats["petal"])
            m.frustum(
                stem_end[0],
                stem_end[1],
                stem_end[2] - 0.005,
                r * 0.34,
                r * 0.43,
                0.017,
                mats["wood"],
                8,
            )


pi_like = 2.79


def fence(m, mats, woven=False):
    n = 7 if woven else 14
    for i in range(n):
        x = -0.536 + i * 1.07 / (n - 1)
        chamfer(
            m,
            x - 0.018,
            x + 0.018,
            -0.037,
            0.037,
            0,
            (0.68 if woven else 0.45) + 0.014 * (i % 3),
            0.010,
            mats["wood" if woven else "white"],
        )
    for z in (0.117, 0.351):
        m.box(
            -0.562,
            0.558,
            -0.041,
            0.009,
            z,
            z + 0.039,
            mats["wood" if woven else "white"],
        )
    if woven:
        for k in range(8):
            x = -0.553 + 0.14 * k
            m.box(x, x + 0.139, -0.042, 0.037, 0.086, 0.624, mats["body"])


def bike(i, image, images):
    phase = (i - 48) % 4
    facing = "S" if phase < 2 else "E"
    color = "red" if i < 56 else "green"
    samples = [
        p[:3]
        for p in image.getdata()
        if p[3] >= 160
        and (
            p[0] > p[1] * 1.36 and p[0] > p[2] * 1.32 and p[0] > 50
            if color == "red"
            else p[1] > p[0] * 1.34 and p[1] > p[2] * 1.04 and p[1] > 53
        )
    ]
    finish = (
        tuple(round(median(p[j] for p in samples)) for j in range(3))
        if samples
        else ((133, 40, 35) if color == "red" else (51, 103, 87))
    )
    swatches = {
        "frame": finish,
        "frame_highlight": tuple(min(255, round(c * 1.31 + 10)) for c in finish),
        "metal": (144, 151, 151),
        "rubber": (31, 31, 33),
        "dark": (22, 22, 23),
        "fork": (36, 36, 37),
        "tire_side": (44, 44, 44),
    }
    raw = {}
    assembly = _whole_bicycle(swatches, raw).transformed(ROTATION[facing])
    local = {
        k: store(images, "willow_" + color + "_bicycle", v) for k, v in raw.items()
    }
    assembly.faces = [(p, local[k], u) for p, k, u in assembly.faces]
    dx, dy = (0.112, 0.144) if facing == "S" else (0.03125, 0.171875)
    x, y = ((0, 1), (0, 0), (0, 0), (1, 0))[phase]
    result = partition(
        assembly.transformed(dx=dx - x, dy=dy - y),
        {"SpriteGridPos": f"{x},{y}", "_GridCells": GRID[facing]},
    )
    return (
        result,
        "Willowbrook "
        + color
        + " bicycle section with separate spokes, crank, seat and frame",
    )


def lily(name, values, image, mats, images):
    mask = closed_profile(image, 120)
    mesh = Mesh()
    shown = store(images, "willow_lily", image)
    w, h = image.size
    px, py = values[4:6]

    def position(point, z):
        u = ((point[0] + px) - 64) / 128
        v = ((point[1] + py) - 224 + 78.383666 * 0.017) / 64
        return u + v, v - u, z

    def uv(point):
        return (
            max(0, min(1, (point[0] - 0.5) / max(1, w - 1))),
            max(0, min(1, (point[1] - 0.5) / max(1, h - 1))),
        )

    for group in _components(mask):
        for edges, ps, tris in profiles_for_print(group, name, False):
            for ids in tris:
                mesh.face(
                    [position(ps[i], 0.017) for i in ids],
                    shown,
                    [uv(ps[i]) for i in ids],
                )
                mesh.face([position(ps[i], 0) for i in reversed(ids)], mats["l2"])
            for a, b in edges:
                mesh.face(
                    [
                        position(b, 0.017),
                        position(a, 0.017),
                        position(a, 0),
                        position(b, 0),
                    ],
                    mats["l2"],
                )
    return (
        mesh,
        "Willowbrook supported water-lily leaves, source contours and coloration",
    )


def yard(m, i, group, mat):
    if group == "ZDGardenStuff01":
        if i in (12, 13, 16, 17):
            fence(m, mat, i >= 16)
            return i % 2, "individual fence pickets with solid joined rails"
        if i in (45, 46):
            m.frustum(0, 0, 0, 0.077, 0.080, 0.028, mat["body"], 12)
            m.ellipsoid(0, 0, 0.093, 0.064, 0.049, 0.084, mat["l1"], 12, 5)
            m.ellipsoid(0, -0.005, 0.16, 0.051, 0.042, 0.043, mat["white"], 12, 5)
            m.frustum(0, -0.01, 0.178, 0.053, 0.003, 0.115, mat["petal"], 12)
            return i % 2, "painted garden gnome with pointed hat and grounded shoes"
        if 8 <= i <= 11:
            for j in range(2):
                z = j * 0.264
                chamfer(
                    m, -0.244, 0.249, -0.225, 0.225, z, z + 0.269, 0.029, mat["wood"]
                )
                m.box(-0.037, 0.035, -0.228, 0.229, z + 0.259, z + 0.274, mat["trim"])
                m.box(-0.037, 0.035, 0.223, 0.232, z + 0.02, z + 0.260, mat["trim"])
            return i % 2, "paired taped cartons with chamfered folded edges"
        if i in (0, 1):
            for x in (-0.225, 0.225):
                for y in (-0.188, 0.188):
                    m.box(
                        x - 0.016,
                        x + 0.016,
                        y - 0.016,
                        y + 0.016,
                        0,
                        0.042,
                        mat["black"],
                    )
                    m.segment(
                        (x, y, 0.026),
                        (x * 0.78, y * 0.77, 0.418),
                        0.018,
                        mat["black"],
                        8,
                    )
            for y in (-0.177, 0.177):
                m.segment((-0.222, y, 0.106), (0.218, y, 0.269), 0.013, mat["steel"], 7)
                m.segment((0.221, y, 0.106), (-0.214, y, 0.267), 0.013, mat["steel"], 7)
            z = box(m, 0, 0, 0.49, 0.39, 0.199, mat, 0.392)
            branch_cluster(m, 0, 0, z, 0.16, 0.121, 0.348, 11, mat, 208, "flower")
            return i % 2, "raised iron flower stand and rooted flowering planter"
        z = box(m, 0, 0, 0.38, 0.34, 0.153, mat)
        branch_cluster(
            m, 0, 0, z, 0.122, 0.112, 0.27 if i == 4 else 0.355, 11, mat, i, "shrub"
        )
        return i % 2, "square timber pot with grounded leafy shrub"
    if group == "ZDGardenStuff02":
        if i in (0, 1):
            for j, (x, y) in enumerate(
                (
                    (-0.30, 0.08),
                    (-0.202, -0.104),
                    (-0.087, 0.112),
                    (0.022, 0.047),
                    (0.079, -0.113),
                    (0.194, 0.101),
                    (0.295, -0.058),
                )
            ):
                top = 0.42 + (0.039, 0.124, 0.088, 0.115, 0.169, 0.134, 0)[j]
                m.frustum(x, y, 0, 0.012, 0.011, 0.029, mat["stem"], 7)
                m.segment((x, y, 0.014), (x - 0.011, y, top), 0.010, mat["stem"], 7)
                for k, z in enumerate((top * 0.34, top * 0.59)):
                    leaf(
                        m,
                        (x - 0.008, y, z),
                        0.34 + k * 3.02,
                        0.087,
                        0.023,
                        0.038,
                        mat["l0"],
                    )
                if i == 0:
                    normal = (0.7071, 0.7071)
                else:
                    normal = (-0.7071, 0.7071)
                nx, ny = normal
                center = (x - 0.012, y, top)
                m.segment(
                    (center[0] - nx * 0.018, y - ny * 0.018, top),
                    (center[0] + nx * 0.032, y + ny * 0.032, top),
                    0.039,
                    mat["toe"],
                    12,
                )
                for k in range(9):
                    angle = k * tau / 9
                    u, v = cos(angle), sin(angle)
                    m.ellipsoid(
                        center[0] + ny * u * 0.058 + nx * 0.023,
                        y - nx * u * 0.058 + ny * 0.023,
                        top + v * 0.058,
                        0.025,
                        0.025,
                        0.027,
                        mat["petal"],
                        8,
                        4,
                    )
            return i % 2, "individual sunflower heads with seven rooted stems"
        if 16 <= i <= 31:
            wide = 0.91
            length = 0.83
            z = box(m, 0, 0, wide, length, 0.165, mat, thin=True)
            flowering = i in (16, 17, 18, 20, 22, 23)
            tall = i in (16, 17, 18, 21, 22, 23, 24, 27, 28, 29, 30, 31)
            for j in range(3):
                for k in range(3):
                    x = (j - 1) * 0.237
                    y = (k - 1) * 0.209
                    if tall:
                        ht = 0.33 + (j % 2) * 0.129
                        m.segment(
                            (x, y, z - 0.009),
                            (x + 0.018, y, ht + z),
                            0.01,
                            mat["wood"],
                            6,
                        )
                    else:
                        ht = 0.127
                    if i not in (24, 25, 31):
                        branch_cluster(
                            m,
                            x,
                            y,
                            z,
                            0.046,
                            0.058,
                            ht,
                            2,
                            mat,
                            110 * (i // 2) + j * 17 + k,
                            "flower" if flowering and (k == 2 or i == 20) else "shrub",
                        )
            return (
                i % 2,
                "raised timber growing bed, soil and individually rooted plants or stakes",
            )
        if 32 <= i <= 37:
            tiers = 3
            height = 1.15 if i == 32 else 0.78
            for x in (-0.387, 0.388):
                for y in (-0.336, 0.336):
                    m.box(
                        x - 0.022,
                        x + 0.022,
                        y - 0.025,
                        y + 0.025,
                        0,
                        height,
                        mat["wood"],
                    )
            for j in range(tiers):
                shelf = j * height * 0.35 + 0.041
                for x in (-0.385, 0.385):
                    m.box(
                        x - 0.031,
                        x + 0.031,
                        -0.343,
                        0.343,
                        shelf - 0.03,
                        shelf + 0.018,
                        mat["wood"],
                    )
                z = box(
                    m, 0, 0.066 - j * 0.073, 0.819, 0.70 - j * 0.14, 0.105, mat, shelf
                )
                if i in (32, 33, 36, 37):
                    branch_cluster(
                        m,
                        0,
                        -0.045 - j * 0.04,
                        z,
                        0.31,
                        0.16,
                        0.137,
                        6,
                        mat,
                        i * 11 + j,
                        "flower" if i >= 36 else "shrub",
                    )
            return i % 2, "three-tier growing rack with individual open trays"
        if i == 38:
            mesh_ivy(m, mat, i)
            return i % 2, "trellis with finite trailing vines"
        if i in (40, 41):
            for j, (x, y) in enumerate(
                ((-0.175, 0.103), (0.019, 0.073), (0.175, -0.135))
            ):
                z = box(m, x, y, 0.149, 0.142, 0.077, mat)
                branch_cluster(m, x, y, z, 0.026, 0.026, 0.064, 3, mat, j + i, "shrub")
            return i % 2, "three separate seedling baskets with exposed soil"
        if i in (44, 49) or 50 <= i <= 52:
            h = 0.201 if i == 44 else 0.361
            if i == 44:
                pot(m, 0, 0, 0.17, h, mat, filled=False)
            else:
                for j in range(3 if i == 49 else 4):
                    pot(
                        m,
                        0,
                        0,
                        0.154 - 0.008 * j,
                        h * 0.46,
                        mat,
                        j * 0.053,
                        filled=False,
                    )
            return 0, "nested open terracotta pots"
        if 54 <= i <= 61:
            chamfer(m, -0.26, 0.26, -0.237, 0.244, 0, 0.396, 0.015, mat["wood"])
            if i == 57:
                return 0, "closed cardboard garden carton"
            if i in (58, 59, 60):
                z = box(m, 0, 0, 0.371, 0.333, 0.138, mat, 0.391)
                branch_cluster(
                    m,
                    0,
                    0,
                    z,
                    0.13,
                    0.105,
                    0.159 if i < 60 else 0.245,
                    11,
                    mat,
                    i,
                    "flower" if i == 59 else "shrub",
                )
            elif i == 61:
                for x, y in ((-0.188, 0.036), (0.165, 0.071), (0.117, -0.147)):
                    pot(m, x, y, 0.096, 0.175, mat, 0.392, filled=False)
            else:
                for x, y in ((-0.09, -0.064), (0.103, 0.064)) if i == 56 else ((0, 0),):
                    z = pot(m, x, y, 0.109, 0.151, mat, 0.391)
                    branch_cluster(m, x, y, z, 0.092, 0.092, 0.244, 8, mat, i, "shrub")
            return (
                0,
                "open planters or rooted foliage displayed on closed cardboard cartons",
            )
        if i in (46, 47):
            for x, y in ((-0.133, 0.102), (0.085, 0.124), (0.06, -0.124)):
                z = pot(m, x, y, 0.121, 0.185, mat, filled=x >= 0)
                if x >= 0:
                    branch_cluster(m, x, y, z, 0.08, 0.07, 0.22, 6, mat, i, "shrub")
            return 0, "three pots with exposed soil and rooted shrub"
        if i in (42, 43):
            style = "shrub" if i == 42 else "flower"
            z = pot(m, 0, 0, 0.105, 0.143, mat)
            branch_cluster(m, 0, 0, z, 0.08, 0.073, 0.19, 6, mat, i, style)
            return 0, "small round terracotta flowering pot"
        z = pot(m, 0, 0, 0.165, 0.241, mat)
        branch_cluster(
            m, 0, 0, z, 0.152, 0.126, 0.322 if i != 45 else 0.407, 15, mat, i, "shrub"
        )
        return 0, "open round flowerpot with layered rooted stems and leaves"
    if group == "zhb9":
        style = "fern" if i in (102, 107) else "flower"
        if i in (96, 99, 101, 103):
            branch_cluster(m, 0, 0, 0, 0, 0, 0.6, 1, mat, i, "flower")
        else:
            branch_cluster(m, 0, 0, 0, 0.165, 0.128, 0.52, 7, mat, i, style)
        return 0, "rooted wild stems with finite leaves and attached blossoms"
    if i == 64:
        for x in (-0.122, 0.122):
            for y in (-0.102, 0.102):
                m.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0, 0.032, mat["wood"])
                m.segment(
                    (x, y, 0.014), (x * 0.85, y * 0.85, 0.177), 0.021, mat["wood"], 8
                )
        pot(m, 0, 0, 0.188, 0.276, mat, 0.149, filled=False)
        return 0, "wide open ceramic bowl supported on a wooden stand"
    z = pot(m, 0, 0, 0.112 if i < 58 else 0.15, 0.153, mat, filled=i != 65)
    if i != 65:
        branch_cluster(
            m,
            0,
            0,
            z,
            0.1,
            0.102,
            0.18 if i in (56, 58, 59, 66) else 0.397,
            9 if i != 52 else 3,
            mat,
            i,
            "fern" if i in (54, 57) else "shrub",
        )
    return (
        0,
        "indoor open pot and rooted broadleaf plant"
        if i != 65
        else "short open cylindrical planter",
    )


def mesh_ivy(m, mats, i):
    for x in (-0.402, 0.402):
        m.box(x - 0.017, x + 0.017, -0.097, -0.036, 0, 0.945, mats["wood"])
    m.box(-0.43, 0.43, -0.100, -0.030, 0.884, 0.956, mats["wood"])
    for j in range(12):
        x = -0.401 + j * 0.071
        base = (x, -0.047, 0.902)
        for k in range(7):
            next_point = (
                x + 0.021 * sin(k * 0.9 + j),
                -0.018 + 0.023 * sin(j + k),
                0.902 - k * 0.085 - (j % 4) * k * 0.01,
            )
            m.segment(base, next_point, 0.0075, mats["stem"], 7)
            left = (
                base[0] * 0.5 + next_point[0] * 0.5,
                base[1] * 0.5 + next_point[1] * 0.5,
                base[2] * 0.5 + next_point[2] * 0.5,
            )
            leaf(
                m,
                left,
                0.23 if k % 2 else 3.26,
                0.079,
                0.023,
                -0.038,
                mats[f"l{(j + k) % 3}"],
            )
            base = next_point


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    props = props.get("_SourceProperties", props)
    verify(name, props, values, image)
    group, num = name.rsplit("_", 1)
    i = int(num)
    if group == "ZDGardenStuff01" and 52 <= i <= 59:
        return bike(i, image, images)
    mats = palette(images, image, "garden", "")
    pigments(image, images, mats)
    if group == "zhb9":
        if i < 96:
            return lily(name, values, image, mats, images)
        relief = wild_relief(name, values, image, mats, images)
        if relief is not None:
            return relief
    m = Mesh()
    side, label = yard(m, i, group, mats)
    m = _fit(m.transformed(side * 270), measure(image, values))
    if group.startswith("ZDGarden") and (
        group.endswith("01") and i < 22 or group.endswith("02") and i >= 49
    ):
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(image, tuple(values[4:6]))
        finish_source_surfaces(m, canvas, images, f"willow_{name}_")
    return m, "Willowbrook " + label
