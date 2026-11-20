"""Finite MA-DDR2 glass-front refrigerator for Estate 39."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture_light01_6", "robin_furniture_light01_7"}
CANONICAL = "robin_furniture_light01_7"
PREFIX = "estate_miku_ddr2_"
K = 78.383666


def _canvas(values, image):
    out = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return out


def _field(canvas, key, fallback, predicate=None):
    out = Image.new("RGBA", canvas.size, (*fallback, 255))
    src = canvas.load()
    dst = out.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = src[x, y]
            if a >= 32 and (predicate is None or predicate(x, y, r, g, b, a)):
                inv = 255 - a
                dst[x, y] = (
                    (r * a + fallback[0] * inv + 127) // 255,
                    (g * a + fallback[1] * inv + 127) // 255,
                    (b * a + fallback[2] * inv + 127) // 255,
                    255,
                )
    return out


def _uv(p):
    x, y, z = p
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _shell(
    mesh,
    x0,
    x1,
    y0,
    y1,
    z0,
    z1,
    wx0,
    wx1,
    wz0,
    wz1,
    door_x,
    back,
    plain,
    side,
    roof,
    front,
    trim,
    door,
    interior,
):
    # Closed carcass with a real glazed display aperture. The door occupies the
    # right front panel; only the left product bay opens into the cavity.
    for xa, xb in ((x0, wx0), (wx0, wx1), (wx1, door_x), (door_x, x1)):
        for za, zb in ((z0, wz0), (wz0, wz1), (wz1, z1)):
            if xa == wx0 and xb == wx1 and za == wz0 and zb == wz1:
                continue
            window_side = (xa == wx0 or xb == wx1) and za >= wz0 and zb <= wz1
            window_rail = xa == wx0 and xb == wx1 and (za == wz0 or zb == wz1)
            mat = (
                door
                if xa == door_x and xb == x1 and zb <= wz1
                else trim
                if window_side or window_rail or (xa == wx1 and xb == door_x)
                else front
            )
            mesh.face([(xa, y1, za), (xa, y1, zb), (xb, y1, zb), (xb, y1, za)], mat)
    xcuts = (x0, wx0, wx1, door_x, x1)
    zcuts = (z0, wz0, wz1, z1)
    for xa, xb in zip(xcuts, xcuts[1:]):
        for za, zb in zip(zcuts, zcuts[1:]):
            mesh.face([(xa, y0, za), (xb, y0, za), (xb, y0, zb), (xa, y0, zb)], back)
        mesh.face([(xa, y0, z1), (xb, y0, z1), (xb, y1, z1), (xa, y1, z1)], roof)
        mesh.face([(xa, y0, z0), (xa, y1, z0), (xb, y1, z0), (xb, y0, z0)], back)
    for za, zb in zip(zcuts, zcuts[1:]):
        mesh.face([(x0, y0, za), (x0, y0, zb), (x0, y1, zb), (x0, y1, za)], plain)
        mesh.face([(x1, y0, za), (x1, y1, za), (x1, y1, zb), (x1, y0, zb)], side)
    # Interior faces point into the cavity and meet its back wall.
    yb = y0 + 0.10
    mesh.face(
        [(wx0, y1, wz0), (wx0, y1, wz1), (wx0, yb, wz1), (wx0, yb, wz0)], interior
    )
    mesh.face(
        [(wx1, y1, wz0), (wx1, yb, wz0), (wx1, yb, wz1), (wx1, y1, wz1)], interior
    )
    mesh.face(
        [(wx0, y1, wz1), (wx1, y1, wz1), (wx1, yb, wz1), (wx0, yb, wz1)], interior
    )
    mesh.face(
        [(wx0, y1, wz0), (wx0, yb, wz0), (wx1, yb, wz0), (wx1, y1, wz0)], interior
    )
    mesh.face(
        [(wx0, yb, wz0), (wx0, yb, wz1), (wx1, yb, wz1), (wx1, yb, wz0)], interior
    )


def _bottle(
    mesh, x, y, zbase, height, rx, ry, body, cap, profile=(1, 0.95, 0.52, 0.52)
):
    levels = (
        (zbase, rx * profile[0]),
        (zbase + height * 0.65, rx * profile[1]),
        (zbase + height * 0.82, rx * profile[2]),
        (zbase + height, rx * profile[3]),
    )
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / 8),
                y + ry * (r / rx) * math.sin(i * math.tau / 8),
                z,
            )
            for i in range(8)
        ]
        for z, r in levels
    ]
    mesh.face(list(reversed(rings[0])), body)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([lower[i], lower[j], upper[j], upper[i]], body)
    mesh.face(rings[-1], cap)


def _mapped(mesh, keys):
    mesh.faces = [
        (points, keys.get(mat, mat), [_uv(p) for p in points] if mat in keys else uv)
        for points, mat, uv in mesh.faces
    ]


def _make_s(name, facing, canvas, images):
    key = lambda part: f"{PREFIX}{name}_{part}"
    mats = {
        p: key(p)
        for p in (
            "black",
            "plainblack",
            "side",
            "front",
            "teal",
            "trim",
            "glass",
            "interior",
            "product",
            "cap",
            "shelf",
            "base",
        )
    }
    black_px = lambda x, y, r, g, b, a: min(r, g, b) < 75
    teal_px = lambda x, y, r, g, b, a: g > r * 1.30 and g > b * 0.92 and g - r > 24
    purple_px = lambda x, y, r, g, b, a: r > b * 1.08 and b > g * 1.03 and r > 65
    images[mats["black"]] = _field(canvas, mats["black"], (27, 27, 26), black_px)
    dark = [
        (r, g, b)
        for r, g, b, a in canvas.getdata()
        if a >= 128 and min(r, g, b) < 65 and max(r, g, b) - min(r, g, b) < 35
    ]
    plain = (
        tuple(sorted(c[i] for c in dark)[len(dark) // 2] for i in range(3))
        if dark
        else (27, 27, 26)
    )
    images[mats["plainblack"]] = Image.new("RGBA", (8, 8), (*plain, 255))
    images[mats["side"]] = _field(
        canvas,
        mats["side"],
        (30, 30, 29),
        lambda x, y, r, g, b, a: (
            black_px(x, y, r, g, b, a) or teal_px(x, y, r, g, b, a)
        ),
    )
    images[mats["front"]] = _field(
        canvas,
        mats["front"],
        (30, 31, 30),
        lambda x, y, r, g, b, a: (
            teal_px(x, y, r, g, b, a)
            or min(r, g, b) < 90
            or (min(r, g, b) > 185 and max(r, g, b) - min(r, g, b) < 45)
        ),
    )
    images[mats["teal"]] = _field(canvas, mats["teal"], (31, 117, 112), teal_px)
    images[mats["trim"]] = _field(
        canvas,
        mats["trim"],
        (79, 174, 167),
        lambda x, y, r, g, b, a: teal_px(x, y, r, g, b, a) and max(r, g, b) > 110,
    )
    images[mats["glass"]] = Image.new("RGBA", (8, 8), (42, 139, 134, 72))
    images[mats["interior"]] = Image.new("RGBA", (8, 8), (35, 85, 82, 255))
    images[mats["product"]] = _field(
        canvas,
        mats["product"],
        (98, 143, 137),
        lambda x, y, r, g, b, a: (
            40 <= x <= 100 and 110 <= y <= 212 and not black_px(x, y, r, g, b, a)
        ),
    )
    images[mats["cap"]] = _field(
        canvas,
        mats["cap"],
        (105, 140, 137),
        lambda x, y, r, g, b, a: (
            purple_px(x, y, r, g, b, a) or (max(r, g, b) > 185 and min(r, g, b) > 95)
        ),
    )
    images[mats["shelf"]] = _field(canvas, mats["shelf"], (58, 126, 121), teal_px)
    images[mats["base"]] = _field(canvas, mats["base"], (35, 38, 37), black_px)

    mesh = Mesh()
    cx, cy = -0.03, -0.14
    width, depth, height = 0.90, 0.57, 1.52
    x0, x1 = cx - width / 2, cx + width / 2
    y0, y1 = cy - depth / 2, cy + depth / 2
    z0, z1 = 0, height
    wx0, wx1 = x0 + 0.09, cx + 0.02
    door_x = cx + 0.08
    wz0, wz1 = 0.32, 1.36
    _shell(
        mesh,
        x0,
        x1,
        y0,
        y1,
        z0,
        z1,
        wx0,
        wx1,
        wz0,
        wz1,
        door_x,
        mats["plainblack"],
        mats["side" if facing == "E" else "plainblack"],
        mats["side" if facing == "S" else "plainblack"],
        mats["black"],
        mats["front"],
        mats["trim"],
        mats["teal"],
        mats["interior"],
    )
    # Thin glass pane sits flush in the supported front frame.
    _box(
        mesh,
        (wx0 - 0.004, wx1 + 0.004, y1 - 0.001, y1 + 0.003, wz0 - 0.004, wz1 + 0.004),
        mats["glass"],
    )

    # Recessed display bay: supported shelf plates, finite stocked packages,
    # cans, two broad trays and the paired large lower containers.
    yb = y0 + 0.10
    yf = y1 - 0.075
    for z in (0.32, 0.63, 0.91, 1.19):
        _box(
            mesh,
            (wx0 + 0.018, wx1 - 0.018, yb + 0.015, yf, z - 0.018, z),
            mats["shelf"],
        )
        # Cleats penetrate the shell walls and meet the shelf undersides.
        for x in (wx0 - 0.002, wx1 - 0.020):
            _box(
                mesh,
                (x, x + 0.022, yb + 0.025, yf - 0.015, z - 0.038, z - 0.016),
                mats["interior"],
            )
        _box(
            mesh,
            (wx0 + 0.030, wx1 - 0.030, yb - 0.002, yb + 0.017, z - 0.038, z - 0.016),
            mats["interior"],
        )
    for x in (-0.305, -0.205, -0.105):
        _box(
            mesh,
            (x - 0.038, x + 0.038, yf - 0.075, yf - 0.018, 1.19, 1.31),
            mats["cap"],
        )
        _box(
            mesh,
            (x - 0.040, x + 0.040, yf - 0.078, yf - 0.015, 1.28, 1.31),
            mats["product"],
        )
    for x in (-0.32, -0.21, -0.10, 0.01):
        _bottle(
            mesh, x, yf - 0.05, 0.91, 0.23, 0.035, 0.038, mats["product"], mats["cap"]
        )
    for x in (-0.29, -0.12):
        _box(
            mesh,
            (x - 0.075, x + 0.075, yb + 0.035, yf - 0.02, 0.63, 0.745),
            mats["shelf"],
        )
        for z in (0.95, 1.01):
            _box(
                mesh,
                (
                    x - 0.069,
                    x + 0.069,
                    yf - 0.022,
                    yf - 0.012,
                    z - 0.323,
                    z - 0.32 + 0.012,
                ),
                mats["trim"],
            )
    for x in (-0.30, -0.13):
        _box(
            mesh,
            (x - 0.070, x + 0.070, yf - 0.065, yf - 0.018, 0.32, 0.56),
            mats["product"],
        )
        _box(
            mesh,
            (x - 0.073, x + 0.073, yf - 0.068, yf - 0.015, 0.53, 0.565),
            mats["cap"],
        )
        # Molded front handle/shoulder on each large jug.
        _box(
            mesh,
            (x - 0.025, x + 0.025, yf - 0.024, yf - 0.012, 0.38, 0.49),
            mats["interior"],
        )

    # Long curved molded handle on the opaque turquoise door, with two real
    # attachment pads and continuous contact at both ends.
    hy = y1 + 0.015
    pts = [
        (x1 - 0.075, hy, 0.20),
        (x1 - 0.095, hy + 0.012, 0.34),
        (x1 - 0.10, hy + 0.014, 0.70),
        (x1 - 0.09, hy + 0.012, 1.02),
        (x1 - 0.07, hy, 1.29),
    ]
    for z in (0.20, 1.29):
        _box(
            mesh,
            (x1 - 0.115, x1 - 0.055, y1 - 0.005, y1 + 0.025, z - 0.035, z + 0.035),
            mats["trim"],
        )
    for a, b in zip(pts, pts[1:]):
        mesh.segment(a, b, 0.018, mats["trim"], 8)
    # Door seams, hinge blocks and dark toe-kick are all finite, attached parts.
    for z in (0.18, 1.32):
        _box(
            mesh,
            (
                door_x - 0.015,
                door_x + 0.012,
                y1 - 0.005,
                y1 + 0.025,
                z - 0.03,
                z + 0.03,
            ),
            mats["base"],
        )
    _box(mesh, (x0, x1, y1 - 0.006, y1 + 0.018, 0.015, 0.065), mats["base"])
    for u in range(8):
        x = x0 + 0.055 + u * 0.105
        _box(
            mesh,
            (x - 0.008, x + 0.008, y1 + 0.014, y1 + 0.022, 0.025, 0.054),
            mats["trim"],
        )
    return mesh, mats


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (props.get("GroupName"), props.get("CustomName")) != (
        "Ro-Miku MA-DDR2",
        "Fridge",
    ) or props.get("Facing") not in ("S", "E"):
        raise ValueError(f"Unexpected DDR2 fridge metadata: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing {values}/{image.size}")
    if source_art is None or CANONICAL not in source_art:
        raise ValueError("Canonical S-facing source required")
    s_values, s_image = source_art[CANONICAL]
    s_canvas = _canvas(s_values, s_image)
    canvas = _canvas(values, image)
    build_canvas = s_canvas if props["Facing"] == "S" else canvas
    mesh, mats = _make_s(name, props["Facing"], build_canvas, images)
    if props["Facing"] == "E":
        mesh = mesh.transformed(270, dx=-0.015625, dy=-0.046875)
    _mapped(
        mesh,
        {
            mats[k]: mats[k]
            for k in (
                "black",
                "side",
                "front",
                "teal",
                "trim",
                "product",
                "cap",
                "shelf",
                "base",
            )
        },
    )
    description = "Floor-standing double-section MA-DDR2 fridge with an illuminated glazed stocked bay, turquoise full-height door and sculpted handle, ribbed dark casing and side 01 marking"
    return mesh, description
