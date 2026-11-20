"""Two-cell East District office desk with drawer pedestal and source-matched desktop gear."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
PREFIX = "east_office_desk3_"
NAMES = {f"shisan_rpd7_{i}" for i in range(8)}
TABLE_IDS = {"shisan_rpd7_0", "shisan_rpd7_2", "shisan_rpd7_5", "shisan_rpd7_7"}
TOP = 1.55
VHALF = 0.36


def _rgb(art, test, default):
    p = []
    for _, im in art.values():
        for r, g, b, a in im.convert("RGBA").getdata():
            if a > 100 and test(r, g, b):
                p.append((r, g, b))
    if not p:
        return default
    return tuple(sorted(q[i] for q in p)[len(p) // 2] for i in range(3))


def _materials(art, images):
    wood = _rgb(
        art,
        lambda r, g, b: r > g * 1.15 and g > b * 1.05 and 35 < r < 190,
        (123, 70, 35),
    )
    woodlight = _rgb(
        art, lambda r, g, b: r > g * 1.16 and g > b * 1.1 and r > 100, (164, 96, 47)
    )
    cream = _rgb(
        art, lambda r, g, b: r > 150 and g > 125 and b > 80 and r < 240, (207, 190, 144)
    )
    colors = {
        "wood": wood,
        "woodlight": woodlight,
        "darkwood": tuple(int(c * 0.52) for c in wood),
        "edge": tuple(int(c * 0.72) for c in wood),
        "brass": _rgb(
            art,
            lambda r, g, b: r > g * 1.15 and g > b * 1.15 and r > 100,
            (174, 124, 55),
        ),
        "paper": _rgb(
            art, lambda r, g, b: r > 180 and g > 170 and b > 145, (214, 208, 182)
        ),
        "cream": cream,
        "blue": _rgb(
            art, lambda r, g, b: b > r * 1.12 and b > g * 1.02 and b > 45, (49, 62, 109)
        ),
        "bluegray": _rgb(
            art,
            lambda r, g, b: b > r * 1.08 and b > g * 1.01 and 45 < b < 180,
            (83, 104, 119),
        ),
        "black": _rgb(art, lambda r, g, b: r < 62 and g < 64 and b < 65, (31, 31, 28)),
        "filepage": (211, 192, 151),
    }
    keys = {n: PREFIX + n for n in colors}
    if all(k in images for k in keys.values()):
        return keys
    for n, c in colors.items():
        images[keys[n]] = Image.new("RGBA", (8, 8), c + (255,))
    # A bounded source-grain swatch from a surface-dominant warm wood patch.
    best, bscore = None, 0
    for _, im in sorted(art.items()):
        src = im[1].convert("RGBA")
        if src.width < 8 or src.height < 8:
            continue
        px = src.load()
        for y in range(0, src.height - 7, 8):
            for x in range(0, src.width - 7, 8):
                score = sum(
                    1
                    for yy in range(y, y + 8)
                    for xx in range(x, x + 8)
                    if (
                        lambda q: q[3] > 140
                        and q[0] > q[1] * 1.14
                        and q[1] > q[2] * 1.05
                        and 35 < q[0] < 185
                    )(px[xx, yy])
                )
                if score > bscore:
                    bscore, best = score, src.crop((x, y, x + 8, y + 8))
    if best is not None and bscore >= 40:
        base = colors["wood"]
        tex = Image.new("RGBA", (16, 16))
        src = best.load()
        dst = tex.load()
        for y in range(16):
            for x in range(16):
                q = src[x // 2, y // 2]
                dst[x, y] = tuple(
                    round(base[i] * 0.8 + q[i] * 0.2) for i in range(3)
                ) + (255,)
        images[keys["wood"]] = tex
    return keys


def _world(f, u, v, z):
    v += 0.75
    if f == "S":
        return (u, v, z)
    if f == "E":
        return (v, 2 - u, z)
    if f == "N":
        return (2 - u, 1.5 - v, z)
    if f == "W":
        return (1.5 - v, u, z)
    raise ValueError("unknown desk facing " + f)


# Fitted once against the composed source silhouettes and shared by offset variants.
SOURCE_PLACEMENT = {
    "S": (0.92476, 1.32, 0.60733, -0.55741, -1.15702),
    "E": (1.31175, 0.92464, 0.53229, -1.20878, -0.62170),
    "N": (0.91002, 1.32, 0.66445, -0.42496, -1.00651),
    "W": (1.20841, 0.89884, 0.62712, -1.05053, -0.46321),
}


def _map_mesh(local, facing):
    sx, sy, sz, dx, dy = SOURCE_PLACEMENT[facing]
    mesh = Mesh()
    for points, material, uv in local.faces:
        world_points = [_world(facing, *point) for point in points]
        mesh.face(
            [(x * sx + dx, y * sy + dy, z * sz) for x, y, z in world_points],
            material,
            uv,
        )
    return mesh


def _box(a, b, c, d, z0, z1, mat):
    m = Mesh()
    m.box(a, b, c, d, z0, z1, mat)
    return m


def _beam(a, b, r, mat):
    m = Mesh()
    m.segment(a, b, r, mat, sides=8)
    return m


def _local_box(m, a, b, c, d, z0, z1, mat):
    m.add(_box(a, b, c, d, z0, z1, mat))


def _local_beam(m, a, b, r, mat):
    m.add(_beam(a, b, r, mat))


def _top_slab(u0, u1, M):
    m = Mesh()
    v0, v1 = -VHALF, VHALF
    z0, z1 = TOP - 0.06, TOP
    low = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0)]
    high = [(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
    m.face(list(reversed(low)), M["edge"])
    m.face(high, M["wood"], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        j = (i + 1) % 4
        m.face([low[i], low[j], high[j], high[i]], M["edge"])
    return m


def _surface_panel(m, u0, u1, v0, v1, z0, z1, mat):
    # Closed board slab, intentionally separated a fraction above the desk finish.
    m.add(_box(u0, u1, v0, v1, z0, z1, mat))


def _phone(f, u, v, M):
    m = Mesh()
    # Weighted cream telephone base and sloped dial panel.
    m.add(
        _box(
            u - 0.11,
            u + 0.11,
            v - 0.075,
            v + 0.075,
            TOP - 0.004,
            TOP + 0.065,
            M["cream"],
        )
    )
    m.add(
        _box(
            u - 0.078,
            u + 0.078,
            v - 0.050,
            v + 0.050,
            TOP + 0.061,
            TOP + 0.073,
            M["woodlight"],
        )
    )
    # Dial plate and rotary finger holes.
    m.add(
        _box(
            u - 0.044,
            u + 0.044,
            v - 0.033,
            v + 0.033,
            TOP + 0.070,
            TOP + 0.077,
            M["brass"],
        )
    )
    for k in range(8):
        a = k * math.tau / 8
        cx = u + 0.026 * math.cos(a)
        cy = v + 0.019 * math.sin(a)
        m.add(_beam((cx, cy, TOP + 0.076), (cx, cy, TOP + 0.080), 0.003, M["black"]))
    # Handset rests on two raised hooks; the ends are separate receiver cups.
    m.add(
        _beam(
            (u - 0.14, v + 0.08, TOP + 0.11),
            (u + 0.14, v + 0.08, TOP + 0.11),
            0.017,
            M["cream"],
        )
    )
    for dx in (-0.14, 0.14):
        m.add(
            _beam(
                (u + dx, v + 0.08, TOP + 0.051),
                (u + dx, v + 0.08, TOP + 0.125),
                0.025,
                M["cream"],
            )
        )
    # Cord curls down from the left receiver and returns to the body.
    points = [
        (u - 0.14, v + 0.08, TOP + 0.08),
        (u - 0.18, v + 0.08, TOP + 0.055),
        (u - 0.14, v + 0.08, TOP + 0.035),
        (u - 0.18, v + 0.08, TOP + 0.015),
        (u - 0.14, v + 0.08, TOP + 0.005),
        (u - 0.08, v + 0.06, TOP + 0.02),
    ]
    for a, b in zip(points, points[1:]):
        m.add(_beam(a, b, 0.006, M["black"]))
    return m


def _clipboard(u, v, M):
    m = Mesh()
    _surface_panel(
        m,
        u - 0.155,
        u + 0.155,
        v - 0.105,
        v + 0.105,
        TOP - 0.003,
        TOP + 0.027,
        M["blue"],
    )
    m.add(
        _box(
            u - 0.125,
            u + 0.125,
            v - 0.083,
            v + 0.083,
            TOP + 0.025,
            TOP + 0.033,
            M["paper"],
        )
    )
    # Two visible paper corners and a top-edge metal clip.
    m.add(
        _box(
            u - 0.11, u + 0.09, v - 0.07, v + 0.05, TOP + 0.031, TOP + 0.037, M["paper"]
        )
    )
    m.add(
        _box(
            u - 0.025,
            u + 0.025,
            v + 0.078,
            v + 0.100,
            TOP + 0.032,
            TOP + 0.046,
            M["brass"],
        )
    )
    return m


def _papers(u, v, M):
    m = Mesh()
    for du, dv, w, h, z, mat in [
        (-0.01, 0, 0.14, 0.10, 0.010, "paper"),
        (0.035, 0.01, 0.11, 0.08, 0.016, "paper"),
        (-0.035, -0.015, 0.07, 0.06, 0.022, "filepage"),
    ]:
        m.add(
            _box(
                u + du - w / 2,
                u + du + w / 2,
                v + dv - h / 2,
                v + dv + h / 2,
                TOP + z - 0.012,
                TOP + z + 0.006,
                M[mat],
            )
        )
    return m


def _books(u, v, M, side="u", height_scale=1.0):
    m = Mesh()
    for i, (w, h, c) in enumerate(
        (
            (0.065, 0.39, "woodlight"),
            (0.070, 0.46, "filepage"),
            (0.058, 0.42, "bluegray"),
            (0.074, 0.50, "paper"),
            (0.064, 0.44, "wood"),
        )
    ):
        du = (i - 2) * 0.068
        uu = u + du
        vv = v
        # Vertical binders/books form real boxes with pale page edges and contrasting spines.
        h *= height_scale
        m.add(
            _box(
                uu - w / 2, uu + w / 2, vv - 0.12, vv + 0.12, TOP - 0.006, TOP + h, M[c]
            )
        )
        m.add(
            _box(
                uu - w * 0.32,
                uu + w * 0.32,
                vv + 0.116,
                vv + 0.124,
                TOP + 0.04,
                TOP + h - 0.025,
                M["filepage"],
            )
        )
        m.add(
            _beam(
                (uu - w * 0.30, vv + 0.126, TOP + 0.10),
                (uu + w * 0.30, vv + 0.126, TOP + 0.10),
                0.006,
                M["brass"],
            )
        )
    # Blue book laid against the upright row, angled but finite.
    m.add(
        _box(
            u - 0.16, u + 0.17, v - 0.18, v - 0.08, TOP - 0.003, TOP + 0.095, M["blue"]
        )
    )
    m.add(
        _box(
            u - 0.13,
            u + 0.14,
            v - 0.083,
            v - 0.071,
            TOP + 0.03,
            TOP + 0.085,
            M["filepage"],
        )
    )
    return m


def _standing_file(u, v, M):
    m = Mesh()
    m.add(
        _box(
            u - 0.13,
            u + 0.13,
            v - 0.085,
            v + 0.085,
            TOP - 0.003,
            TOP + 0.60,
            M["darkwood"],
        )
    )
    # The source shows one tall dark file with exposed pale page edges at its crown.
    m.add(
        _box(
            u - 0.11,
            u + 0.11,
            v - 0.075,
            v + 0.075,
            TOP + 0.60,
            TOP + 0.625,
            M["filepage"],
        )
    )
    for i in range(4):
        m.add(
            _box(
                u - 0.11,
                u + 0.11,
                v - 0.072 + i * 0.036,
                v - 0.054 + i * 0.036,
                TOP + 0.621,
                TOP + 0.632,
                M["paper"],
            )
        )
    return m


def _tray(u, v, M):
    m = Mesh()
    x0, x1 = u - 0.16, u + 0.16
    y0, y1 = v - 0.12, v + 0.12
    z0, z1 = TOP - 0.005, TOP + 0.14
    t = 0.022
    # Open-top inbox with a dark base and four connected finite walls.
    m.add(
        _box(
            x0 + 0.003,
            x1 - 0.003,
            y0 + 0.003,
            y1 - 0.003,
            z0 + 0.002,
            z0 + t,
            M["black"],
        )
    )
    m.add(_box(x0, x1, y0, y0 + t, z0 - 0.001, z1 + 0.002, M["black"]))
    m.add(_box(x0, x1, y1 - t, y1, z0 - 0.002, z1 - 0.001, M["black"]))
    m.add(
        _box(
            x0,
            x0 + t,
            y0 + t - 0.003,
            y1 - t + 0.003,
            z0 + 0.003,
            z1 + 0.001,
            M["black"],
        )
    )
    m.add(
        _box(
            x1 - t,
            x1,
            y0 + t - 0.003,
            y1 - t + 0.003,
            z0 + 0.003,
            z1 + 0.001,
            M["black"],
        )
    )
    m.add(
        _box(
            x0 + t + 0.01,
            x1 - t - 0.01,
            y0 + t + 0.01,
            y1 - t - 0.01,
            z0 + t - 0.003,
            z0 + t + 0.012,
            M["paper"],
        )
    )
    m.add(
        _box(
            x0 + t + 0.02,
            x1 - t - 0.02,
            y0 + t + 0.02,
            y1 - t - 0.02,
            z0 + t + 0.010,
            z0 + t + 0.021,
            M["paper"],
        )
    )
    return m


def _table_section(f, cell, M, name):
    u0, u1 = float(cell), float(cell + 1)
    m = _top_slab(u0 + 0.004, u1 - 0.004, M)
    # Under-top apron and a closed stretcher frame.
    for v in (-0.30, 0.30):
        m.add(
            _beam(
                (u0 + 0.025, v, TOP - 0.083),
                (u1 - 0.025, v, TOP - 0.083),
                0.035,
                M["darkwood"],
            )
        )
    m.add(
        _beam(
            (u0 + 0.06, -0.29, TOP - 0.100),
            (u0 + 0.06, 0.29, TOP - 0.100),
            0.028,
            M["wood"],
        )
    )
    m.add(
        _beam(
            (u1 - 0.06, -0.29, TOP - 0.100),
            (u1 - 0.06, 0.29, TOP - 0.100),
            0.028,
            M["wood"],
        )
    )
    # Four square corner posts and a low rail form the open rectangular frame
    # visible on the return section; the source has no crossed trestle braces.
    for u in (u0 + 0.10, u1 - 0.10):
        for v in (-0.285, 0.285):
            m.add(
                _box(
                    u - 0.035,
                    u + 0.035,
                    v - 0.035,
                    v + 0.035,
                    0,
                    TOP - 0.051,
                    M["woodlight"],
                )
            )
    for v in (-0.285, 0.285):
        m.add(_beam((u0 + 0.084, v, 0.22), (u1 - 0.084, v, 0.22), 0.024, M["wood"]))
    for u in (u0 + 0.10, u1 - 0.10):
        m.add(_beam((u, -0.299, 0.221), (u, 0.299, 0.221), 0.024, M["wood"]))
    # Desktop equipment varies by source cell variant.
    if name == "shisan_rpd7_7":
        m.add(_books(cell + 0.185, 0.11, M, height_scale=0.8))
        m.add(_clipboard(cell + 0.66, -0.31, M))
        m.add(_phone(f, cell + 0.44, 0.20, M))
    elif name == "shisan_rpd7_2":
        m.add(_standing_file(0.62, -0.32, M))
        m.add(_clipboard(0.35, 0.03, M))
        m.add(_phone(f, 0.12, -0.33, M))
        m.add(
            _beam(
                (0.63, -0.09, TOP + 0.005),
                (0.80, -0.09, TOP + 0.005),
                0.006,
                M["bluegray"],
            )
        )
    else:
        m.add(_clipboard(0.42, -0.02, M))
        m.add(_phone(f, 0.73, 0.04, M))
        m.add(_papers(0.70, -0.20, M))
    return m


def _cabinet_section(f, cell, M, name):
    u0, u1 = float(cell), float(cell + 1)
    m = _top_slab(u0 + 0.004, u1 - 0.004, M)
    x0, x1 = u0 + 0.12, u1 - 0.12
    y0, y1 = -0.30, 0.30
    z0, z1 = 0.035, TOP - 0.04
    # Full wood pedestal shell carries the desktop at its cabinet end.
    m.add(_box(x0, x1, y0, y1, z0, z1, M["wood"]))
    m.add(_box(x0 - 0.025, x1 + 0.025, y0 - 0.025, y1 + 0.025, 0, 0.09, M["darkwood"]))
    # Three inset drawer faces on both visible long sides.
    for side in (-1, 1):
        face = y1 - 0.004 if side > 0 else y0 + 0.004
        for zlo, zhi in ((0.27, 0.62), (0.67, 1.02), (1.07, 1.42)):
            ya, yb = (face, face + 0.014) if side > 0 else (face - 0.014, face)
            m.add(_box(x0 + 0.025, x1 - 0.025, ya, yb, zlo, zhi, M["woodlight"]))
            yy = yb + 0.006 if side > 0 else ya - 0.006
            m.add(
                _beam(
                    (u0 + 0.42, yy, (zlo + zhi) / 2),
                    (u0 + 0.58, yy, (zlo + zhi) / 2),
                    0.012,
                    M["brass"],
                )
            )
    # Framed side panel and restrained bevel rails.
    for x in (x0 + 0.018, x1 - 0.018):
        m.add(
            _box(
                x - 0.018,
                x + 0.018,
                y0 - 0.018,
                y1 + 0.018,
                0.12,
                TOP - 0.16,
                M["woodlight"],
            )
        )
    # Cabinet top content: real open paper tray and upright files/binders.
    if name in ("shisan_rpd7_1", "shisan_rpd7_3", "shisan_rpd7_4", "shisan_rpd7_6"):
        m.add(_tray(u0 + 0.34, 0.02, M))
        m.add(_books(u0 + 0.72, -0.02, M))
        if name == "shisan_rpd7_4":
            m.add(_phone(f, u0 + 0.78, 0.20, M))
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    art = source_art or {name: (values, image)}
    M = _materials(art, images)
    f = props.get("Facing", "S")
    cell = {
        "shisan_rpd7_0": 0,
        "shisan_rpd7_1": 1,
        "shisan_rpd7_2": 0,
        "shisan_rpd7_3": 1,
        "shisan_rpd7_4": 1,
        "shisan_rpd7_5": 0,
        "shisan_rpd7_6": 1,
        "shisan_rpd7_7": 1,
    }[name]
    local = (
        _table_section(f, cell, M, name)
        if name in TABLE_IDS
        else _cabinet_section(f, cell, M, name)
    )
    # Per-facing world basis and source grid subtraction preserve exact tile ownership.
    mesh = _map_mesh(local, f)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds triangle budget: {mesh.triangles()}")
    return (
        mesh,
        "two-cell East Office wooden desk with drawer pedestal, trestle return, telephone, clipboard, loose paper, inbox and upright office files",
    )
