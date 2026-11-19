"""Source-matched finite computer models for the Community Tile Pack."""

import math
import hashlib
from PIL import Image

from model_geometry import Mesh


OWNER = "UnofficialMappersCommunityTilePack"
PREFIX = "community_computers_"
NAMES = {
    f"DylansRandomFurniture02_{i}"
    for i in (16, 17, 18, 19, 28, 29, 30, 31, 40, 41, 42, 43)
}
PROJECTION_K = 78.383666


def box(m, x0, x1, y0, y1, z0, z1, mat):
    first = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, mat)
    for i in range(first, len(m.faces)):
        points, material, _ = m.faces[i]
        m.faces[i] = (points, material, [(0, 1), (1, 1), (1, 0), (0, 0)])


def bevel_box(m, x0, x1, y0, y1, z0, z1, bevel, mat, steps=3):
    rings = []
    for z, inset in (
        (z0, bevel),
        (z0 + bevel * 0.55, 0),
        (z1 - bevel * 0.55, 0),
        (z1, bevel),
    ):
        rings.append(
            [
                (x0 + inset, y0 + inset, z),
                (x1 - inset, y0 + inset, z),
                (x1 - inset, y1 - inset, z),
                (x0 + inset, y1 - inset, z),
            ]
        )
    m.face(list(reversed(rings[0])), mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.face(rings[-1], mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for low, high in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            m.face(
                [low[i], low[j], high[j], high[i]],
                mat,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )


def colors(images, name, source, style):
    from statistics import median

    roles = (
        "shell",
        "trim",
        "shadow",
        "glass",
        "keys",
        "dark",
        "accent",
        "cable",
        "ports",
        "door",
    )
    mats = {role: PREFIX + name + "_" + role for role in roles}
    dark = [
        p[:3]
        for p in source.convert("RGBA").getdata()
        if p[3] >= 200 and max(p[:3]) < 120
    ]
    if not dark:
        raise ValueError("Missing original computer dark-surface samples")
    rgb = tuple(round(median(p[c] for p in dark)) for c in range(3))
    images[mats["glass"]] = Image.new("RGBA", (1, 1), rgb + (255,))
    _source_bases(images, mats, source, style)
    return mats


def keyboard(m, t, x0, x1, y0, y1, z, rows=4, cols=10, red=False):
    bevel_box(m, x0, x1, y0, y1, z, z + 0.055, 0.024, t["shell"])
    box(
        m,
        x0 + 0.035,
        x1 - 0.035,
        y0 + 0.025,
        y1 - 0.025,
        z + 0.055,
        z + 0.058,
        t["dark"],
    )
    gap = 0.025 if cols >= 11 else 0
    letter_cols = cols - 3 if cols >= 11 else cols
    kw = (x1 - x0 - 0.09 - gap) / cols
    kh = (y1 - y0 - 0.07) / rows
    for row in range(rows):
        for col in range(cols):
            if row == 0 and col in (4, 5, 6):
                continue
            span = 4 if row == 0 and col == 3 else 1
            xa = x0 + 0.045 + col * kw + (gap if col >= letter_cols else 0) + 0.004
            xb = xa + span * kw - 0.008
            ya = y0 + 0.035 + row * kh + 0.004
            yb = y0 + 0.035 + (row + 1) * kh - 0.004
            material = (
                t["accent"] if red and row == 0 and col == cols - 1 else t["keys"]
            )
            box(m, xa, xb, ya, yb, z + 0.057, z + 0.071, material)


# A continuous bezel avoids coincident seams between four closed rails.
def screen_frame(
    m,
    t,
    outer,
    inner,
    y_front,
    y_back,
    glass_front,
    glass_back,
    frame_key=None,
    glass_key=None,
):
    start = len(m.faces)
    x0, x1, z0, z1 = outer
    ix0, ix1, iz0, iz1 = inner
    outside = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    inside = [(ix0, iz0), (ix1, iz0), (ix1, iz1), (ix0, iz1)]
    frame = frame_key or t["trim"]

    def point(q, y):
        return (q[0], y, q[1])

    for i in range(4):
        j = (i + 1) % 4
        oa, ob = outside[i], outside[j]
        ia, ib = inside[i], inside[j]
        m.face(
            [
                point(oa, y_front),
                point(ob, y_front),
                point(ib, y_front),
                point(ia, y_front),
            ],
            frame,
        )
        m.face(
            [
                point(ia, y_back),
                point(ib, y_back),
                point(ob, y_back),
                point(oa, y_back),
            ],
            frame,
        )
        m.face(
            [
                point(oa, y_front),
                point(oa, y_back),
                point(ob, y_back),
                point(ob, y_front),
            ],
            frame,
        )
        m.face(
            [
                point(ia, y_front),
                point(ib, y_front),
                point(ib, y_back),
                point(ia, y_back),
            ],
            frame,
        )
    box(m, ix0, ix1, glass_front, glass_back, iz0, iz1, glass_key or t["glass"])
    m.computer_screen_faces = (start, len(m.faces))


def make_small(m, t):
    deck = Mesh()
    box(deck, -0.255, 0.255, -0.27, 0.26, 0, 0.105, t["shell"])
    deck.faces = [
        ([(x, y, 0.07 + 0.28 * (y + 0.27) if z > 0.1 else z) for x, y, z in ps], k, uv)
        for ps, k, uv in deck.faces
    ]
    m.add(deck)
    casing = Mesh()
    bevel_box(casing, -0.224, 0.224, -0.005, 0.21, 0.10, 0.77, 0.020, t["shell"])
    casing.faces = [
        (
            [
                (
                    x * (1 - (0.034 / 0.224) * (z - 0.10) / 0.67),
                    y + 0.04 * ((z - 0.10) / 0.67) * ((0.21 - y) / 0.215),
                    z,
                )
                for x, y, z in ps
            ],
            k,
            uv,
        )
        for ps, k, uv in casing.faces
    ]
    m.add(casing)
    front = Mesh()
    screen_frame(
        front,
        t,
        (-0.174, 0.174, 0.275, 0.665),
        (-0.139, 0.139, 0.31, 0.63),
        -0.016,
        -0.004,
        -0.010,
        -0.003,
        frame_key=t["trim"],
    )
    front.faces = [
        ([(x, y + 0.04 * (z - 0.10) / 0.67, z) for x, y, z in ps], k, uv)
        for ps, k, uv in front.faces
    ]
    m.add(front)
    keys = Mesh()
    keyboard(keys, t, -0.195, 0.195, -0.25, -0.045, 0.07, rows=3, cols=9)
    keys.faces = [
        ([(x, y, z + 0.28 * (y + 0.27)) for x, y, z in ps], k, uv)
        for ps, k, uv in keys.faces
    ]
    m.add(keys)


def make_desktop(m, t):
    bevel_box(m, -0.34, 0.34, -0.22, 0.23, 0, 0.24, 0.025, t["shell"])
    box(m, -0.30, 0.30, -0.222, -0.219, 0.055, 0.19, t["trim"])
    box(m, -0.12, 0.12, -0.224, -0.220, 0.12, 0.13, t["dark"])
    desktop_start = len(m.faces)
    bevel_box(m, -0.255, 0.255, -0.12, 0.16, 0.22, 0.82, 0.035, t["shell"])
    m.desktop_housing_faces = (desktop_start, len(m.faces))
    screen_frame(
        m,
        t,
        (-0.205, 0.205, 0.35, 0.72),
        (-0.166, 0.166, 0.39, 0.68),
        -0.145,
        -0.12,
        -0.137,
        -0.115,
        frame_key=t["trim"],
    )
    for z in (0.275, 0.30):
        box(m, 0.11, 0.205, -0.157, -0.119, z, z + 0.008, t["dark"])
    box(m, -0.22, -0.18, -0.155, -0.119, 0.27, 0.29, t["accent"])
    keyboard(m, t, -0.30, 0.30, -0.43, -0.24, 0, rows=4, cols=11)


def _ported_body(m, t):
    from raccoon_juke_box import triangulate

    casing = Mesh()
    bevel_box(casing, -0.36, 0.36, -0.30, 0.30, 0, 0.68, 0.035, t["shell"])
    top = casing.faces.pop(1)[0]
    rectangle = [(-0.24, -0.03), (-0.06, -0.03), (-0.06, 0.055), (-0.24, 0.055)]
    circle = [
        (
            0.17 + 0.043 * math.cos(i * math.tau / 20),
            -0.10 + 0.043 * math.sin(i * math.tau / 20),
        )
        for i in range(20)
    ]
    holes = [rectangle[::-1], circle[::-1]]
    poly, tris = triangulate([(x, y) for x, y, z in top], holes)
    for tri in tris:
        casing.face([(poly[i][0], poly[i][1], 0.68) for i in tri], t["shell"])
    for hole in holes:
        casing.face([(x, y, 0.64) for x, y in hole[::-1]], t["ports"])
        for a, b in zip(hole, hole[1:] + hole[:1]):
            casing.face(
                [
                    (a[0], a[1], 0.64),
                    (b[0], b[1], 0.64),
                    (b[0], b[1], 0.68),
                    (a[0], a[1], 0.68),
                ],
                t["ports"],
            )
    m.add(casing)


def make_dark_unit(m, t, variant):
    if variant == 28:
        _ported_body(m, t)
        screen_frame(
            m,
            t,
            (-0.255, 0.18, 0.14, 0.56),
            (-0.228, 0.15, 0.17, 0.53),
            -0.322,
            -0.299,
            -0.316,
            -0.298,
            frame_key=t["trim"],
            glass_key=t["door"],
        )
        vent_side(m, t, -0.365, 0, 0.1, 0.58, 11)
        for z in (0.075, 0.10):
            box(m, -0.27, 0.27, -0.324, -0.299, z, z + 0.009, t["dark"])
    else:
        bevel_box(m, -0.36, 0.36, -0.30, 0.30, 0, 0.68, 0.035, t["shell"])
        vent_top(m, t, -0.28, 0.28, -0.22, 0.22, 0.682, 13)
        vent_side(m, t, 0.365, 0, 0.1, 0.58, 12)


def vent_side(m, t, x, yc, z0, z1, count):
    sign = 1 if x > 0 else -1
    wall = sign * 0.36
    a, b = sorted((wall - sign * 0.004, wall + sign * 0.003))
    box(m, a, b, yc - 0.205, yc + 0.205, z0 - 0.012, z1 + 0.012, t["dark"])
    a, b = sorted((wall + sign * 0.002, wall + sign * 0.009))
    for i in range(count):
        z = z0 + (z1 - z0) * (i + 0.5) / count
        box(m, a, b, yc - 0.20, yc + 0.20, z - 0.003, z + 0.003, t["trim"])


def vent_top(m, t, x0, x1, y0, y1, z, count):
    box(m, x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, z - 0.002, z + 0.001, t["dark"])
    for i in range(count):
        x = x0 + (x1 - x0) * (i + 0.5) / count
        box(m, x - 0.0025, x + 0.0025, y0, y1, z + 0.001, z + 0.006, t["trim"])


def make_rear(m, t, variant):
    bevel_box(m, -0.30, 0.30, -0.24, 0.24, 0, 0.15, 0.025, t["shell"])
    bevel_box(m, -0.255, 0.255, -0.16, 0.17, 0.13, 0.78, 0.05, t["shell"])
    screen_frame(
        m,
        t,
        (-0.205, 0.205, 0.28, 0.68),
        (-0.17, 0.17, 0.31, 0.65),
        -0.178,
        -0.159,
        -0.172,
        -0.158,
    )
    box(m, -0.14, 0.14, -0.025, 0.055, 0.778, 0.782, t["dark"])
    for i in range(7):
        y = -0.018 + i * 0.011
        box(m, -0.125, 0.125, y, y + 0.003, 0.782, 0.785, t["trim"])
    box(m, -0.22, 0.22, 0.169, 0.18, 0.22, 0.24, t["trim"])
    keyboard(m, t, -0.30, 0.30, -0.43, -0.22, 0, rows=4, cols=11)
    m.segment((0.24, -0.25, 0.01), (0.30, -0.05, 0.01), 0.009, t["cable"], sides=8)
    m.segment((0.30, -0.05, 0.01), (0.24, 0.12, 0.01), 0.009, t["cable"], sides=8)


def make_modern(m, t, source, screen):
    bevel_box(m, -0.31, 0.31, -0.24, 0.24, 0, 0.16, 0.025, t["shell"])
    housing_start = len(m.faces)
    bevel_box(m, -0.255, 0.255, -0.13, 0.15, 0.14, 0.79, 0.038, t["shell"])
    screen_frame(
        m,
        t,
        (-0.205, 0.205, 0.31, 0.70),
        (-0.177, 0.177, 0.34, 0.675),
        -0.153,
        -0.13,
        -0.148,
        -0.125,
        frame_key=t["shadow"],
    )
    box(m, -0.222, -0.205, -0.153, -0.129, 0.29, 0.32, t["accent"])
    housing_front_end = len(m.faces)
    keyboard(m, t, -0.31, 0.31, -0.46, -0.21, 0, rows=5, cols=12, red=True)
    keyboard_end = len(m.faces)
    housing_rear_start = len(m.faces)
    box(m, -0.185, 0.185, 0.149, 0.151, 0.53, 0.615, t["dark"])
    for z in (0.542, 0.557, 0.572, 0.587, 0.602):
        box(m, -0.17, 0.17, 0.151, 0.155, z, z + 0.004, t["trim"])
    box(m, -0.20, 0.20, 0.149, 0.153, 0.205, 0.225, t["trim"])
    m.computer_housing_faces = list(range(housing_start, housing_front_end)) + list(
        range(housing_rear_start, len(m.faces))
    )
    bevel_box(m, 0.275, 0.355, -0.34, -0.22, 0, 0.006, 0.004, t["shell"])
    m.ellipsoid(0.315, -0.28, 0.033, 0.055, 0.09, 0.032, t["shell"], sides=12, rings=4)
    m.segment((0.315, -0.36, 0.008), (0.34, -0.42, 0.008), 0.008, t["cable"], sides=8)
    m.segment((0.34, -0.42, 0.008), (0.39, -0.37, 0.008), 0.008, t["cable"], sides=8)
    m.segment((0.39, -0.37, 0.008), (0.35, -0.25, 0.008), 0.008, t["cable"], sides=8)
    m.segment((0.35, -0.25, 0.008), (0.32, -0.24, 0.008), 0.008, t["cable"], sides=8)
    # Both source facings put the numeric keys and wired mouse on the right.
    for index in list(range(housing_front_end, keyboard_end)) + list(
        range(m.computer_housing_faces[-1] + 1, len(m.faces))
    ):
        points, material, uv = m.faces[index]
        m.faces[index] = (
            [(-x, y, z) for x, y, z in reversed(points)],
            material,
            list(reversed(uv)),
        )


def form(name):
    i = int(name.rsplit("_", 1)[1])
    if i in (16, 17):
        return "compact", "small"
    if i in (18, 19):
        return "beige", "desktop"
    if i in (28, 29):
        return "dark", "cube"
    if i in (30, 31):
        return "compact", "rear"
    return "modern", "modern"


def source_view_rotation(name, facing):
    i = int(name.rsplit("_", 1)[1])
    table = {
        16: ("E", 90),
        17: ("S", 180),
        18: ("N", 180),
        19: ("W", 90),
        28: ("S", 180),
        29: ("E", 90),
        30: ("N", 0),
        31: ("W", 270),
        40: ("E", 90),
        41: ("S", 180),
        42: ("N", 0),
        43: ("W", 270),
    }
    expected, rotation = table[i]
    if facing != expected:
        raise ValueError(
            f"{name} source facing changed: expected {expected}, got {facing}"
        )
    return rotation


def fit_source_bounds(mesh, source, values, name):
    restored = Image.new("RGBA", tuple(values[-2:]))
    restored.alpha_composite(source.convert("RGBA"), tuple(values[4:6]))
    bounds = restored.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    if bounds is None:
        raise ValueError("Source has no visible computer pixels")
    vertices = [p for ps, _, _ in mesh.faces for p in ps]
    us = [64 + 64 * (x - y) for x, y, z in vertices]
    x0, y0, x1, y1 = bounds
    scale_xy = (x1 - x0) / (max(us) - min(us))
    planar = [32 * scale_xy * (x + y) for x, y, z in vertices]
    heights = [PROJECTION_K * z for x, y, z in vertices]

    def span(scale):
        vv = [v - scale * z for v, z in zip(planar, heights)]
        return max(vv) - min(vv)

    # Height and footprint extrema occur at different depths in these assemblies.
    target = y1 - y0
    if span(0) > target:
        raise ValueError(f"{name} footprint exceeds the source height")
    low, high = 0.0, 1.0
    while span(high) < target:
        high *= 2
        if high > 16:
            raise ValueError(f"{name} has no finite source-height fit")
    for _ in range(45):
        mid = (low + high) / 2
        if span(mid) < target:
            low = mid
        else:
            high = mid
    scale_z = (low + high) / 2
    projected_u = [64 + scale_xy * (u - 64) for u in us]
    projected_v = [224 + v - scale_z * z for v, z in zip(planar, heights)]
    du = ((x0 + x1) - (min(projected_u) + max(projected_u))) / 128
    dv = ((y0 + y1) - (min(projected_v) + max(projected_v))) / 64
    dx, dy = (du + dv) / 2, (dv - du) / 2
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [(dx + scale_xy * x, dy + scale_xy * y, scale_z * z) for x, y, z in points],
            material,
            uv,
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All twelve original computer sources are required")
    original_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original_props != SOURCE[name]["properties"]
        or list(values) != SOURCE[name]["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE[name]["rgba_sha256"]
    ):
        raise ValueError(f"Original computer metadata/pixels changed: {name}")
    for source_name in sorted(NAMES):
        source_values, source_image = source_art[source_name]
        expected = SOURCE[source_name]
        if (
            list(source_values) != expected["values"]
            or source_image.mode != "RGBA"
            or hashlib.sha256(source_image.tobytes()).hexdigest()
            != expected["rgba_sha256"]
        ):
            raise ValueError(
                f"Original matching computer source changed: {source_name}"
            )
    style, kind = form(name)
    t = colors(images, name, source_art[name][1], style)
    m = Mesh()
    if kind == "small":
        make_small(m, t)
    elif kind == "desktop":
        make_desktop(m, t)
    elif kind == "cube":
        make_dark_unit(m, t, int(name.rsplit("_", 1)[1]))
    elif kind == "rear":
        make_rear(m, t, int(name.rsplit("_", 1)[1]))
    else:
        make_modern(m, t, source_art[name][1], int(name.rsplit("_", 1)[1]) in (40, 41))
    desktop_faces = getattr(m, "desktop_housing_faces", None)
    housing_faces = getattr(m, "computer_housing_faces", None)
    screen_faces = getattr(m, "computer_screen_faces", None)
    m = m.transformed(degrees=source_view_rotation(name, props["Facing"]))
    m = fit_source_bounds(m, source_art[name][1], values, name)
    # The companion placement repair restores the missing tabletop flag on 16–19.
    if "IsSurfaceOffset" in props and (
        "IsTableTop" in props or int(name.rsplit("_", 1)[1]) in (16, 17, 18, 19)
    ):
        base = float(props["Surface"]) / 96 * math.sqrt(6.0)
        shift = PROJECTION_K * base / 64
        m = m.transformed(dx=shift, dy=shift, dz=base)
    if name.endswith(("_18", "_19")):
        _fit_desktop_housing(m, name, desktop_faces)
    if housing_faces and name in SCREEN_MEASUREMENTS:
        _fit_modern_housing(m, t, housing_faces, name)
    if screen_faces and name in SCREEN_MEASUREMENTS:
        _align_screen(m, t, screen_faces, name)
    # Preserve the known startup display when this source exposes only the rear.
    if int(name.rsplit("_", 1)[1]) in (42, 43):
        images[t["glass"]] = _opposite_display(name, t, source_art)
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    finish_source_surfaces(
        m,
        canvas,
        images,
        PREFIX + name + "_finish_",
        uniform_materials={v for k, v in t.items() if k != "glass"},
        accept_source_pixel=_own_surface,
    )
    m.faces = [
        (ps, k, [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv)
        for ps, k, uv in m.faces
    ]
    return (
        m,
        f"{kind} computer from the exact {name} source: closed molded housing, own-finish panels and supported keyboard/controls",
    )


# Measured glass interiors; casing and controls must not become display pixels.
SCREEN_MEASUREMENTS = {
    "DylansRandomFurniture02_18": ((50, 123), (74, 135), (50, 100)),
    "DylansRandomFurniture02_19": ((51, 135), (74, 123), (51, 112)),
    "DylansRandomFurniture02_40": ((41, 152), (65, 140), (41, 134)),
    "DylansRandomFurniture02_41": ((38, 132), (62, 144), (38, 115)),
}


def _fit_desktop_housing(mesh, name, face_range):
    points = [p for ps, _, _ in mesh.faces[face_range[0] : face_range[1]] for p in ps]
    bottom = min(p[2] for p in points)
    top = max(p[2] for p in points)
    # Keep a flat physical roof above the measured glass instead of a floating bezel.
    extra = 7.5 / PROJECTION_K
    for index in range(*face_range):
        ps, material, uv = mesh.faces[index]
        mesh.faces[index] = (
            [(x, y, z + extra * (z - bottom) / (top - bottom)) for x, y, z in ps],
            material,
            uv,
        )


def _fit_modern_housing(mesh, mats, indices, name):
    import numpy as np

    points = np.array([p for i in indices for p in mesh.faces[i][0]])
    # The source front is wider and offset relative to its keyboard deck.
    horizontal = (
        np.array((1.0, 0.0, 0.0))
        if name.endswith("_41")
        else np.array((0.0, -1.0, 0.0))
    )
    center = (points.min(axis=0) + points.max(axis=0)) / 2
    width_scale = 1.26 if name.endswith("_41") else 1.12
    du, dv = (-6.0, 2.0) if name.endswith("_41") else (-5.0, -1.0)
    translation = np.array(((du / 64 + dv / 32) / 2, (dv / 32 - du / 64) / 2, 0.0))
    for i in indices:
        ps, material, uv = mesh.faces[i]
        result = []
        for point in ps:
            p = np.array(point)
            p += horizontal * ((p - center) @ horizontal) * (width_scale - 1)
            result.append(tuple(p + translation))
        mesh.faces[i] = (result, material, uv)


def _align_screen(mesh, mats, face_range, name):
    import numpy as np

    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    for points, material, _ in mesh.faces[face_range[0] : face_range[1]]:
        ps = np.array(points)
        normal = np.cross(ps[1] - ps[0], ps[2] - ps[0])
        if material == mats["glass"] and normal @ camera > 0 and abs(normal[2]) < 1e-8:
            break
    else:
        raise ValueError("Missing observed glass front")
    low = ps[ps[:, 2] == ps[:, 2].min()]
    us = 64 + 64 * (low[:, 0] - low[:, 1])
    origin = low[us.argmin()]
    horizontal = low[us.argmax()] - origin
    width = np.linalg.norm(horizontal)
    horizontal /= width
    height = np.ptp(ps[:, 2])
    bottom_left, bottom_right, top_left = map(np.array, SCREEN_MEASUREMENTS[name])
    px = 64 * (horizontal[0] - horizontal[1])
    py = 32 * (horizontal[0] + horizontal[1])
    old_u = 64 + 64 * (origin[0] - origin[1])
    old_v = 224 + 32 * (origin[0] + origin[1]) - PROJECTION_K * origin[2]
    offset_x = (bottom_left[0] - old_u) / px
    offset_z = (old_v + py * offset_x - bottom_left[1]) / PROJECTION_K
    scale_x = (bottom_right[0] - bottom_left[0]) / px / width
    scale_z = (bottom_left[1] - top_left[1]) / PROJECTION_K / height
    for index in range(*face_range):
        points, material, uv = mesh.faces[index]
        changed = []
        for point in points:
            p = np.array(point)
            t = (p - origin) @ horizontal
            p += horizontal * (offset_x + t * (scale_x - 1))
            p[2] += offset_z + (p[2] - origin[2]) * (scale_z - 1)
            changed.append(tuple(p))
        mesh.faces[index] = (changed, material, uv)
    if name.endswith(("_40", "_41")):
        lower = origin + horizontal * offset_x + np.array((0.0, 0.0, offset_z))
        pane_width = width * scale_x
        pane_height = height * scale_z
        front = normal / np.linalg.norm(normal)
        # Embedded right-hand controls are separate finite hardware, not screen paint.
        controls = Mesh()
        box(
            controls,
            pane_width + 0.025,
            pane_width + 0.070,
            -0.035,
            0.008,
            lower[2] + pane_height * 0.46,
            lower[2] + pane_height * 0.72,
            mats["trim"],
        )
        box(
            controls,
            pane_width + 0.025,
            pane_width + 0.080,
            -0.035,
            0.014,
            lower[2] + pane_height * 0.20,
            lower[2] + pane_height * 0.25,
            mats["dark"],
        )
        box(
            controls,
            pane_width + 0.055,
            pane_width + 0.075,
            -0.035,
            0.014,
            lower[2] - 0.045,
            lower[2] - 0.025,
            mats["accent"],
        )
        reverse = np.cross(horizontal, front)[2] < 0
        for points, material, uv in controls.faces:
            ps = [
                tuple(lower[:2] + horizontal[:2] * x + front[:2] * y) + (z,)
                for x, y, z in points
            ]
            mesh.face(
                ps[::-1] if reverse else ps, material, uv[::-1] if reverse else uv
            )


def _source_bases(images, mats, image, style):
    from statistics import median

    pixels = [p[:3] for p in image.convert("RGBA").getdata() if p[3] >= 200]
    gray = [p for p in pixels if max(p) - min(p) < 40]
    if not gray:
        raise ValueError("Computer has no original casing pixels")
    for role, key in mats.items():
        if role == "glass":
            continue
        if role == "ports":
            samples = [p for p in gray if max(p) < 55]
        elif role in ("shadow", "dark", "cable"):
            samples = [p for p in gray if max(p) < 130]
        elif role == "accent":
            samples = [
                p
                for p in pixels
                if p[0] > p[1] * 1.2 and p[0] > p[2] * 1.2 and p[0] > 90
            ]
        else:
            samples = [
                p
                for p in gray
                if (55 <= sum(p) / 3 <= 145 if style == "dark" else sum(p) / 3 > 140)
            ]
        if not samples:
            samples = gray
        rgb = tuple(round(median(p[c] for p in samples)) for c in range(3))
        images[key] = Image.new("RGBA", (1, 1), rgb + (255,))


def _own_surface(key, pixel):
    r, g, b, a = pixel
    if a < 128:
        return False
    if key.endswith("_glass"):
        return max(r, g, b) < 150 or (g > r * 1.2 and g > b * 1.08)
    if key.endswith(("_shell", "_trim", "_keys")):
        return max(r, g, b) - min(r, g, b) < 40 and max(r, g, b) > 55
    if key.endswith("_ports"):
        return max(r, g, b) < 90
    if key.endswith(("_shadow", "_dark", "_cable")):
        return max(r, g, b) < 155
    return True


def _opposite_display(name, mats, source_art):
    import numpy as np
    from nearest_pixels import nearest_pixels

    front_name = "DylansRandomFurniture02_" + ("40" if name.endswith("_42") else "41")
    values, source = source_art[front_name]
    reference = Mesh()
    make_modern(reference, mats, source, True)
    glass_face = None
    for index, (points, material, uv) in enumerate(reference.faces):
        if material != mats["glass"]:
            continue
        n = np.cross(np.array(points[1]) - points[0], np.array(points[2]) - points[0])
        if n[1] < 0:
            glass_face = index
            break
    if glass_face is None:
        raise ValueError("Missing source-facing display plane")
    reference_housing_faces = reference.computer_housing_faces
    reference_screen_faces = reference.computer_screen_faces
    facing = "E" if front_name.endswith("_40") else "S"
    reference = reference.transformed(degrees=source_view_rotation(front_name, facing))
    reference = fit_source_bounds(reference, source, values, front_name)
    base = 34 / 96 * math.sqrt(6.0)
    shift = PROJECTION_K * base / 64
    reference = reference.transformed(dx=shift, dy=shift, dz=base)
    _fit_modern_housing(reference, mats, reference_housing_faces, front_name)
    _align_screen(reference, mats, reference_screen_faces, front_name)
    quad = np.array(reference.faces[glass_face][0])

    def project(p):
        return np.array(
            (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - PROJECTION_K * p[2])
        )

    projected = np.array([project(p) for p in quad])
    width = max(2, math.ceil(np.linalg.norm(projected[1] - projected[0])))
    height = max(2, math.ceil(np.linalg.norm(projected[3] - projected[0])))
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(source, tuple(values[4:6]))
    seeds = {}
    for y in range(height):
        v = (y + 0.5) / height
        for x in range(width):
            u = (x + 0.5) / width
            point = (1 - v) * ((1 - u) * quad[3] + u * quad[2]) + v * (
                (1 - u) * quad[0] + u * quad[1]
            )
            screen = project(point)
            sx, sy = map(math.floor, screen)
            if 0 <= sx < 128 and 0 <= sy < 256:
                pixel = canvas.getpixel((sx, sy))
                if _own_surface("reference_glass", pixel):
                    seeds[x, y] = pixel[:3]
    if not seeds:
        raise ValueError("Reference startup display has no owned source pixels")
    nearest = nearest_pixels(list(seeds), width, height)
    normal = np.cross(quad[1] - quad[0], quad[2] - quad[0])
    normal /= np.linalg.norm(normal)
    shade = 0.65 + 0.35 * max(0, float(normal @ np.array((0.3, 0.4, 0.8660254))))
    result = Image.new("RGBA", (width, height))
    for y in range(height):
        for x in range(width):
            point = tuple(nearest[y * width + x])
            rgb = seeds[point]
            result.putpixel(
                (x, y), tuple(min(255, round(c * 0.8 / shade)) for c in rgb) + (255,)
            )
    return result


SOURCE = {
    "DylansRandomFurniture02_16": {
        "values": [696, 781, 52, 53, 50, 120, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Computer",
            "Facing": "E",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "PickUpWeight": "40",
            "Surface": "34",
        },
        "rgba_sha256": "548bd56a4c29f4129255a66d6d70d04c9d4efe3279e9e4a80cd8d0b57aa05ee1",
    },
    "DylansRandomFurniture02_17": {
        "values": [554, 917, 52, 54, 27, 120, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Computer",
            "Facing": "S",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "PickUpWeight": "40",
            "Surface": "34",
        },
        "rgba_sha256": "7105df2b5be8269b159e01ef1af18b14478015a63152b5bd42ae4d025f11e958",
    },
    "DylansRandomFurniture02_18": {
        "values": [211, 919, 90, 93, 18, 90, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Computer",
            "Facing": "N",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "PickUpWeight": "40",
            "Surface": "34",
        },
        "rgba_sha256": "96fbf1c58de72037a8d7bc1dffe44ff5541dd3edb8f2b0cc8f9b799823f98b52",
    },
    "DylansRandomFurniture02_19": {
        "values": [599, 541, 90, 93, 18, 90, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Computer",
            "Facing": "W",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "PickUpWeight": "40",
            "Surface": "34",
        },
        "rgba_sha256": "51238d10834d8096b5cc879c56deb8d6b0454d43ff951b7e21154831cd019706",
    },
    "DylansRandomFurniture02_28": {
        "values": [204, 473, 98, 99, 12, 87, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "S",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "Material2": "Mechanical",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "87ce43d96678d252ab14424d7f4c3949b869702c7eede8a146fd909d392d16f0",
    },
    "DylansRandomFurniture02_29": {
        "values": [204, 574, 95, 99, 16, 87, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "E",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "Material2": "Mechanical",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "42f610aef89baa0bb468d5e2adacde08ee5d2abc3d0cfa9aa717eea8b367afeb",
    },
    "DylansRandomFurniture02_30": {
        "values": [500, 463, 90, 66, 22, 117, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "N",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "Material2": "Mechanical",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "1f207eaf75b87cf877ab0a4de5eea1921d26974a2f1a78b6589c566c1110e698",
    },
    "DylansRandomFurniture02_31": {
        "values": [397, 512, 90, 67, 16, 115, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "W",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "Material2": "Mechanical",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "66035f1e3b2ab51b50db1f4684bd6d49bff9cac6ce177cf200e3c00eeb75ada5",
    },
    "DylansRandomFurniture02_40": {
        "values": [397, 581, 89, 77, 18, 105, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "E",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "045fc66489edf4c94d71742bc73e7c37c895c055f6ba8dc248f23eaab7d8ffe7",
    },
    "DylansRandomFurniture02_41": {
        "values": [186, 926, 82, 84, 18, 98, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "S",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "411dd584467184e67e3e97357cd0c5d378b7b1a52614fc26167fd420a291b4dd",
    },
    "DylansRandomFurniture02_42": {
        "values": [592, 465, 83, 72, 20, 112, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "N",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "3a15c39aa36578d6af356c444e99663447ae09494593ef25b1e9b0bf92e93ccb",
    },
    "DylansRandomFurniture02_43": {
        "values": [96, 913, 88, 76, 23, 107, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Computer",
            "Facing": "W",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "Material": "Electric",
            "PickUpWeight": "50",
            "Surface": "34",
            "solidtrans": "",
        },
        "rgba_sha256": "dabdfa6901efeeae48ff88eb19930446e794dd035c5457b57e08c5188ab69745",
    },
}
