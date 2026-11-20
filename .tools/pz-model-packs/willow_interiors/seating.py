"""Closed Willowbrook seating, bedroom and table assemblies with source finish."""

from math import cos, sin, pi

from PIL import Image

from begonia_furniture import chamfer
from compare_furniture import source_grid_variants
from grid_layout import canonical_grid
from mesh_clip import partition
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces
from raccoon_seating_and_storage.stars_office_chair2 import cushion
from willow_cabinet import _fit, measure, palette

OWNER = "Willowbrook Bastion!"

TABLES = {
    "zhb6_34": "sideboard",
    "zhb7_54": "round",
    "zhb8_21": "checkered",
    "zhb9_55": "parquet",
    "zhb9_27": "console",
    "zhb9_41": "industrial",
    "zmeiya_5": "tea",
}
BEDS = {"zhb6_48": "tufted", "zhb7_13": "pillow", "zmeiya_32": "daybed"}
SEATS = {
    "zhb7_42": "tub_pillow",
    "zhb7_21": "pink",
    "zhb7_46": "spindle",
    "zhb7_50": "plywood",
    "zhb8_11": "bar",
    "zhb8_42": "tub",
    "zhb9_45": "white",
    "zhb9_37": "linen",
    "zmeiya_20": "formal",
    "zmeiya_6": "stool",
    "zmeiya_10": "mixed_wood",
}
from .source import SEATS as FURNITURE_COHORTS, SOURCE, validate_source

MEMBERS = {name: group for group in FURNITURE_COHORTS for name in group}
ROUTES = TABLES | BEDS | SEATS
NAMES = tuple(MEMBERS)
PROPS = {name: SOURCE[name][3] for name in MEMBERS}
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}


def leg(m, x, y, z, key, radius=0.032, splay=0.028):
    m.frustum(x, y, 0, radius * 0.83, radius, 0.045, key, 8)
    m.segment((x, y, 0.019), (x * (1 - splay), y * (1 - splay), z), radius, key, 8)


def arc_back(m, cx, cy, rx, ry, r0, r1, z0, z1, key, start=-pi * 0.14, end=pi * 1.14):
    shell = []
    for i in range(13):
        angle = start + (end - start) * i / 12
        u, v = cos(angle), -sin(angle)
        top = z1 - (z1 - z0) * 0.26 * abs(u) ** 3
        shell.append(
            (
                (cx + rx * r0 * u, cy + ry * r0 * v, z0),
                (cx + rx * r1 * u, cy + ry * r1 * v, z0),
                (cx + rx * r1 * u, cy + ry * r1 * v, top),
                (cx + rx * r0 * u, cy + ry * r0 * v, top - 0.018),
            )
        )
    m.face(shell[0][::-1], key)
    m.face(shell[-1], key)
    for a, b in zip(shell, shell[1:]):
        for j in range(4):
            k = (j + 1) % 4
            m.face([a[k], b[k], b[j], a[j]], key)


def tub(m, style, mat):
    z = 0.21
    rx = 0.465
    ry = 0.41
    for x in (-0.273, 0.273):
        for y in (-0.218, 0.211):
            leg(
                m,
                x,
                y,
                z + 0.024,
                mat["wood" if style == "tub_pillow" else "black"],
                radius=0.029,
            )
    m.ellipsoid(0, 0, z + 0.072, rx, ry, 0.124, mat["body"], 24, 8)
    arc_back(m, 0, 0, rx, ry, 0.78, 1.03, z + 0.071, 0.574, mat["body"])
    m.ellipsoid(0, 0.048, z + 0.149, 0.366, 0.305, 0.068, mat["trim"], 24, 8)
    if style == "tub_pillow":
        pillow = Mesh()
        cushion(
            pillow,
            -0.064,
            -0.176,
            0.298,
            0.15,
            0.405,
            0.507,
            mat["trim"],
            mat["trim"],
            bulge=0.017,
        )
        m.add(pillow.transformed(14))


def solid_sofa(m, w, d, style, mat):
    x0, x1 = -0.5, w - 0.5
    y0, y1 = -0.5, d - 0.5
    floor = 0.13 if style != "pink" else 0.159
    for x in (x0 + 0.135, x1 - 0.137):
        for y in (y0 + 0.143, y1 - 0.161):
            leg(
                m,
                x,
                y,
                floor + 0.057,
                mat["wood" if style == "white" else "black"],
                radius=0.028,
            )
    chamfer(
        m,
        x0 + 0.032,
        x1 - 0.032,
        y0 + 0.037,
        y1 - 0.054,
        floor,
        0.37,
        0.079,
        mat["body"],
    )
    cushion(
        m,
        (x0 + x1) / 2,
        y0 + 0.119,
        w - 0.107,
        0.169,
        0.335,
        0.752,
        mat["body"],
        mat["trim"],
        0.017,
    )
    for x in (x0 + 0.105, x1 - 0.105):
        cushion(
            m,
            x,
            (y0 + y1) / 2,
            0.157,
            d - 0.13,
            0.322,
            0.506,
            mat["body"],
            mat["trim"],
            0.016,
        )
    num = max(1, round(w))
    seat_width = (w - 0.37) / num
    for i in range(num):
        x = x0 + 0.185 + (i + 0.5) * seat_width
        cushion(
            m,
            x,
            y0 + 0.534,
            seat_width - 0.015,
            0.64,
            0.345,
            0.474,
            mat["body"],
            mat["trim"],
            0.024,
        )
        if style in ("white", "linen"):
            cushion(
                m,
                x,
                y0 + 0.244,
                seat_width - 0.015,
                0.176,
                0.451,
                0.684,
                mat["trim"],
                mat["white"],
                0.025,
            )
    if style == "linen":
        cushion(
            m,
            x0 + 0.298,
            y0 + 0.315,
            0.24,
            0.116,
            0.471,
            0.685,
            mat["glass"],
            mat["glass"],
            0.014,
        )


def wood_seat(m, style, mat):
    tall = style == "bar"
    is_stool = style == "stool"
    height = 0.72 if tall else 0.442 if not is_stool else 0.32
    w = 0.57 if tall else 0.65 if not is_stool else 0.34
    d = 0.54 if tall else 0.59 if not is_stool else 0.35
    finish = mat["black"] if style == "plywood" else mat["wood"]
    post = 0.022 if is_stool else 0.027
    for x in (-w * 0.43, w * 0.43):
        for y in (-d * 0.43, d * 0.43):
            leg(m, x, y, height + 0.018, finish, post, 0.085)
    if style == "plywood":
        cushion(
            m,
            0,
            0,
            w,
            d,
            height - 0.036,
            height + 0.054,
            mat["black"],
            mat["black"],
            0.019,
        )
        arc_back(
            m, 0, 0, w * 0.58, d * 0.64, 0.78, 1.0, height - 0.02, 0.797, mat["wood"]
        )
    elif style == "spindle":
        cushion(
            m,
            0,
            0,
            w,
            d,
            height - 0.028,
            height + 0.041,
            mat["wood"],
            mat["white"],
            0.012,
        )
        for x in (-0.275, -0.184, -0.093, 0, 0.093, 0.184, 0.275):
            y = -0.247 + 0.85 * x * x
            m.segment(
                (x * 0.88, y + 0.020, height - 0.012),
                (x, y - 0.051, 0.813 - 2 * x * x),
                0.016,
                mat["wood"],
                8,
            )
        for i in range(10):
            a = (i - 5) * 0.061
            b = (i - 4) * 0.061
            m.segment(
                (a, -0.298 + 0.90 * a * a, 0.81 - 2 * a * a),
                (b, -0.298 + 0.90 * b * b, 0.81 - 2 * b * b),
                0.024,
                mat["wood"],
                8,
            )
        for x in (-0.29, 0.29):
            m.segment(
                (x, 0.235, height - 0.028), (x, -0.186, 0.655), 0.019, mat["wood"], 8
            )
    else:
        chamfer(
            m,
            -w / 2,
            w / 2,
            -d / 2,
            d / 2,
            height - 0.061,
            height + 0.011,
            0.039,
            mat["wood"],
        )
        if not is_stool:
            cushion(
                m,
                0,
                0.004,
                w - 0.05,
                d - 0.063,
                height - 0.009,
                height + 0.058,
                mat["body"],
                mat["trim"],
                0.019,
            )
        if not is_stool:
            top = height + (0.33 if tall else 0.37)
            for x in (-w * 0.43, w * 0.43):
                m.segment(
                    (x, -d * 0.43, height - 0.1),
                    (x, -d * 0.54, top),
                    0.023,
                    mat["wood"],
                    8,
                )
            for i in range(5):
                x = w * (i - 2) * 0.15
                m.segment(
                    (x, -d * 0.42, height + 0.019),
                    (x, -d * 0.52, top - 0.014),
                    0.014,
                    mat["wood"],
                    8,
                )
            m.box(
                -w * 0.485,
                w * 0.485,
                -d * 0.58,
                -d * 0.50,
                top - 0.052,
                top + 0.012,
                mat["wood"],
            )
            if style == "formal":
                for x in (-w * 0.42, w * 0.42):
                    m.segment(
                        (x, 0.24, height),
                        (x, 0.19, height + 0.225),
                        0.019,
                        mat["wood"],
                        8,
                    )
                    m.segment(
                        (x, 0.203, height + 0.209),
                        (x, -0.26, height + 0.24),
                        0.019,
                        mat["wood"],
                        8,
                    )
    for y in (-d * 0.40, d * 0.40):
        m.segment(
            (-w * 0.425, y, height * 0.47),
            (w * 0.425, y, height * 0.47),
            0.014,
            finish,
            8,
        )


def bed(m, w, d, style, mat):
    x0, x1, y0, y1 = -0.5, w - 0.5, -0.5, d - 0.5
    for x in (x0 + 0.09, x1 - 0.09):
        for y in (y0 + 0.105, y1 - 0.104):
            leg(m, x, y, 0.238, mat["wood" if style == "daybed" else "black"], 0.029)
    chamfer(
        m,
        x0 + 0.026,
        x1 - 0.026,
        y0 + 0.029,
        y1 - 0.031,
        0.17,
        0.392,
        0.038,
        mat["body"] if style == "daybed" else mat["white"],
    )
    cushion(
        m,
        (x0 + x1) / 2,
        (y0 + y1) / 2,
        w - 0.13,
        d - 0.12,
        0.363,
        0.521,
        mat["trim"],
        mat["white"],
        0.016,
    )
    if style == "daybed":
        for x in (x0 + 0.065, x1 - 0.115):
            m.box(x, x + 0.053, y0 + 0.079, y1 - 0.07, 0.321, 0.68, mat["wood"])
        m.box(x0 + 0.067, x1 - 0.071, y0 + 0.035, y0 + 0.105, 0.28, 0.774, mat["body"])
        m.box(x0 + 0.058, x1 - 0.062, y0 + 0.032, y0 + 0.117, 0.755, 0.805, mat["trim"])
        return
    cushion(
        m,
        (x0 + x1) / 2,
        y0 + 0.068,
        w - 0.05,
        0.126,
        0.275,
        1.026,
        mat["body"],
        mat["trim"],
        0.014,
    )
    for x in (x0 + 0.102, x1 - 0.105):
        m.box(x - 0.037, x + 0.037, y0 + 0.034, y0 + 0.103, 0.147, 0.949, mat["steel"])
    if d > 1.15:
        cushion(
            m,
            (x0 + x1) / 2,
            (y0 + y1) / 2 + 0.135,
            w - 0.108,
            d - 0.48,
            0.503,
            0.577,
            mat["glass"],
            mat["glass"],
            0.012,
        )
        pillows = max(1, round(w))
        for i in range(pillows):
            px = x0 + (i + 0.5) * w / pillows
            cushion(
                m,
                px,
                y0 + 0.261,
                w / pillows - 0.15,
                0.345,
                0.513,
                0.642,
                mat["white"],
                mat["white"],
                0.025,
            )
            if style == "pillow":
                cushion(
                    m,
                    px,
                    y0 + 0.318,
                    w / pillows - 0.44,
                    0.246,
                    0.578,
                    0.696,
                    mat["glass"],
                    mat["glass"],
                    0.015,
                )


def table(m, w, d, style, mat):
    x0, x1, y0, y1 = -0.5, w - 0.5, -0.5, d - 0.5
    if style == "round":
        cx = (x0 + x1) / 2
        m.frustum(cx, 0, 0, 0.242, 0.197, 0.065, mat["wood"], 14)
        m.frustum(cx, 0, 0.055, 0.066, 0.075, 0.605, mat["wood"], 12)
        for j in range(4):
            a = j * pi / 2
            m.segment(
                (cx + 0.30 * cos(a), 0.30 * sin(a), 0.044),
                (cx, 0.0, 0.215),
                0.029,
                mat["wood"],
                8,
            )
        top = Mesh()
        top.frustum(0, 0, 0.646, 0.79, 0.802, 0.057, mat["white"], 32)
        for points, key, uv in top.faces:
            m.face([(cx + x, y * 0.64, z) for x, y, z in points], key, uv)
        return
    plain = style in ("tea", "checkered")
    height = 0.72 if plain or style == "console" else 0.53
    for x in (x0 + 0.122, x1 - 0.129):
        for y in (y0 + 0.121, y1 - 0.127):
            leg(
                m,
                x,
                y,
                height - 0.018,
                mat["wood"] if plain else mat["black"],
                0.025 if plain else 0.033,
            )
    for y in (y0 + 0.110, y1 - 0.151):
        m.box(
            x0 + 0.11,
            x1 - 0.11,
            y,
            y + 0.046,
            height - 0.112,
            height - 0.018,
            mat["body"],
        )
    if not plain:
        for x in (x0 + 0.068, x1 - 0.135):
            m.box(
                x, x + 0.069, y0 + 0.083, y1 - 0.089, 0.135, height - 0.021, mat["body"]
            )
        m.box(
            x0 + 0.089,
            x1 - 0.11,
            y0 + 0.069,
            y0 + 0.121,
            0.135,
            height - 0.018,
            mat["inside"],
        )
        m.box(x0 + 0.097, x1 - 0.107, y0 + 0.09, y1 - 0.086, 0.133, 0.176, mat["body"])
        if style in ("industrial", "sideboard", "console"):
            m.box(
                x0 + 0.102,
                x1 - 0.114,
                y0 + 0.109,
                y1 - 0.112,
                0.29,
                0.337,
                mat["inside"],
            )
        if style in ("parquet", "sideboard", "console"):
            amount = max(1, round(w))
            for j in range(amount):
                u = x0 + 0.103 + j * (w - 0.215) / amount
                v = x0 + 0.097 + (j + 1) * (w - 0.215) / amount
                m.box(
                    u,
                    v,
                    y1 - 0.127,
                    y1 - 0.078,
                    0.171,
                    height - 0.023,
                    mat["wood"] if style == "parquet" else mat["white"],
                )
                m.box(
                    v - 0.077,
                    v - 0.035,
                    y1 - 0.084,
                    y1 - 0.056,
                    0.26,
                    0.285,
                    mat["steel"],
                )
    chamfer(
        m,
        x0 + 0.022,
        x1 - 0.024,
        y0 + 0.022,
        y1 - 0.026,
        height - 0.058,
        height,
        0.035,
        mat["wood" if style != "checkered" else "white"],
    )
    if style == "checkered":
        for y in (y0 + 0.013, y1 - 0.044):
            m.box(
                x0 + 0.022,
                x1 - 0.022,
                y,
                y + 0.030,
                height - 0.126,
                height - 0.003,
                mat["white"],
            )
        for x in (x0 + 0.013, x1 - 0.044):
            m.box(
                x,
                x + 0.031,
                y0 + 0.023,
                y1 - 0.023,
                height - 0.126,
                height - 0.004,
                mat["white"],
            )
    if style == "console":
        m.box(
            x0 + 0.045,
            x1 - 0.048,
            y0 + 0.028,
            y0 + 0.065,
            height - 0.029,
            height + 0.147,
            mat["wood"],
        )
        for i in range(5):
            x = x1 - 0.33 + i * 0.045
            m.box(
                x,
                x + 0.042,
                y0 + 0.061,
                y0 + 0.207,
                height - 0.008,
                height + 0.128 + (i % 3) * 0.029,
                mat["glass" if i % 2 else "trim"],
            )


def placement(name, props):
    if name in ("zhb9_57", "zhb9_58"):
        return dict(props, Facing="E")
    return props


def _chosen(name, props):
    group = MEMBERS[name]
    if "SpriteGridPos" not in props:
        return {name: (0, 0)}
    facing = props.get("Facing", "S")
    candidates = {
        n: {"properties": placement(n, PROPS[n])}
        for n in group
        if "SpriteGridPos" in PROPS[n]
        and placement(n, PROPS[n]).get("Facing", "S") == facing
    }
    chosen = next(
        g for g in source_grid_variants(list(candidates), candidates) if name in g
    )
    return {n: tuple(map(int, PROPS[n]["SpriteGridPos"].split(","))) for n in chosen}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in MEMBERS:
        return None
    original = props.get("_SourceProperties", props)
    validate_source(name, original, values, image, MEMBERS[name], source_art)
    p = placement(name, original)
    slots = _chosen(name, p)
    g = dict(p, _GridCells=tuple(slots.values()))
    _, canonical = canonical_grid(g)
    xs, ys = zip(*canonical)
    ox, oy = min(xs), min(ys)
    width, depth = max(xs) - ox + 1, max(ys) - oy + 1
    deg = ROTATION[p.get("Facing", "S")]
    anchor = MEMBERS[name][0]
    style = ROUTES[anchor]
    mats = palette(images, source_art[anchor][1], style, "")
    mesh = Mesh()
    if anchor in TABLES:
        table(mesh, width, depth, style, mats)
    elif anchor in BEDS or anchor == "zmeiya_10" and int(name.rsplit("_", 1)[1]) >= 32:
        bed(mesh, width, depth, "daybed" if anchor == "zmeiya_10" else style, mats)
    elif style in ("tub_pillow", "tub"):
        tub(mesh, style, mats)
    elif style in ("pink", "white", "linen"):
        solid_sofa(mesh, width, depth, style, mats)
    else:
        wood_seat(mesh, style, mats)
    mesh = mesh.transformed(dx=ox, dy=oy).transformed(deg)
    boxes = []
    for n, (x, y) in slots.items():
        vx, im = source_art[n]
        l, t, r, b = measure(im, vx)
        boxes.append(
            (l + 64 * (x - y), t + 32 * (x + y), r + 64 * (x - y), b + 32 * (x + y))
        )
    limits = (
        min(t[0] for t in boxes),
        min(t[1] for t in boxes),
        max(t[2] for t in boxes),
        max(t[3] for t in boxes),
    )
    mesh = _fit(mesh, limits)
    x, y = slots[name]
    mesh = partition(mesh.transformed(dx=-x, dy=-y), g)
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    finish_source_surfaces(mesh, canvas, images, f"willow_{name}_")
    return (
        mesh,
        f"Willowbrook {style.replace('_', ' ')} furniture with closed fittings and source finishes",
    )
