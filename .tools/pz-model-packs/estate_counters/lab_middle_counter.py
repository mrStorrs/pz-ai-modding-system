"""Finite source-shaped model for the Ro-Miku lab middle counter."""

import math

from PIL import Image
from model_geometry import Mesh


PREFIX = "estate_lab_middle_counter_"
NAMES = {
    "robin_cooking01_1",
    "robin_cooking01_3",
    "robin_cooking01_5",
    "robin_cooking01_7",
}
K = 78.383666
FACING = {"S": 0, "E": 270, "N": 180, "W": 90}
SCREEN_ANCHOR_PX = {"S": (0, 0), "E": (-4, 0), "N": (-5, 4), "W": (4, 3)}

# Source S corners: (59,125), (123,156), (86,175), (22,143).
X0, X1 = -0.484, 0.516
Y0, Y1 = -0.406, 0.172
Z0, ZTOP = 0.12, 0.90
BODY_X0, BODY_X1 = X0 + 0.025, X1 - 0.025
BODY_Y0, BODY_Y1 = Y0 + 0.025, Y1 - 0.025
BODY_TOP = 0.84
LOWER_OPENING = 0.30
PANEL_X0, PANEL_X1 = BODY_X0 + 0.06, BODY_X1 - 0.06
PANEL_Z0, PANEL_Z1 = 0.44, 0.78


def project(x, y, z):
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def pixel(image, x, y):
    ix = max(0, min(image.width - 1, math.floor(x + 0.5)))
    iy = max(0, min(image.height - 1, math.floor(y + 0.5)))
    return image.getpixel((ix, iy))


def full_source(art, name):
    values, image = art[name]
    canvas = Image.new("RGBA", (values[6], values[7]))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def make_top_texture(src):
    colors = []
    for y in range(128, 143):
        for x in range(40, 90):
            c = src.getpixel((x, y))
            if c[3] > 200 and min(c[:3]) > 185 and max(c[:3]) - min(c[:3]) < 18:
                colors.append(c[:3])
    color = tuple(round(sum(c[i] for c in colors) / len(colors)) for i in range(3))
    return Image.new("RGBA", (16, 16), color + (255,))


def flat_source_texture(src, bounds, fallback=(153, 155, 155)):
    x0, y0, x1, y1 = bounds
    colors = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = src.getpixel((x, y))
            if (
                c[3] > 200
                and 90 <= c[0] <= 220
                and 90 <= c[1] <= 220
                and 90 <= c[2] <= 220
                and max(c[:3]) - min(c[:3]) < 20
            ):
                colors.append(c[:3])
    color = (
        tuple(round(sum(c[i] for c in colors) / len(colors)) for i in range(3))
        if colors
        else fallback
    )
    return Image.new("RGBA", (16, 16), color + (255,))


def make_door_texture(src, x0, x1, z0, z1, y):
    out = Image.new("RGBA", (128, 64), (14, 18, 18, 255))
    for j in range(out.height):
        for i in range(out.width):
            x = x0 + (i + 0.5) / out.width * (x1 - x0)
            z = z1 - (j + 0.5) / out.height * (z1 - z0)
            sx, sy = project(x, y, z)
            color = pixel(src, sx, sy)
            if color[3] > 160 and max(color[:3]) < 85:
                out.putpixel((i, j), color[:3] + (255,))
    return out


def put_box(m, bounds, mats, uv_modes=None):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, mats.get("all", PREFIX + "steel"))
    uv_modes = uv_modes or {}
    for side, material in mats.items():
        if side == "all":
            continue
        index = (
            start
            + {"bottom": 0, "top": 1, "back": 2, "front": 3, "left": 4, "right": 5}[
                side
            ]
        )
        points, _, _ = m.faces[index]
        if side == "top":
            uv = [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in points]
        elif side == "front":
            uv = [((p[0] - x0) / (x1 - x0), (z1 - p[2]) / (z1 - z0)) for p in points]
        elif side == "back":
            uv = [((p[0] - x0) / (x1 - x0), (z1 - p[2]) / (z1 - z0)) for p in points]
        elif side in ("left", "right"):
            uv = [((p[1] - y0) / (y1 - y0), (z1 - p[2]) / (z1 - z0)) for p in points]
        else:
            uv = [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in points]
        if uv_modes.get(side) == "flip_u":
            uv = [(1 - u, v) for u, v in uv]
        m.faces[index] = (points, material, uv)


def face(m, points, material, uv=None):
    m.face(points, material, uv)


def mapped_face(m, points, material, uv):
    m.face(points, material, [uv(p) for p in points])


def cap_shell(m, mats):
    # The body and worktop share one exterior shell; the overhang is a real ledge.
    face(
        m,
        [
            (BODY_X0, BODY_Y0, LOWER_OPENING),
            (BODY_X0, BODY_Y1, LOWER_OPENING),
            (BODY_X1, BODY_Y1, LOWER_OPENING),
            (BODY_X1, BODY_Y0, LOWER_OPENING),
        ],
        mats["bottom"],
    )
    mapped_face(
        m,
        [
            (BODY_X0, BODY_Y0, LOWER_OPENING),
            (BODY_X1, BODY_Y0, LOWER_OPENING),
            (BODY_X1, BODY_Y0, BODY_TOP),
            (BODY_X0, BODY_Y0, BODY_TOP),
        ],
        mats["rear"],
        lambda p: (
            (p[0] - BODY_X0) / (BODY_X1 - BODY_X0),
            (BODY_TOP - p[2]) / (BODY_TOP - Z0),
        ),
    )
    mapped_face(
        m,
        [
            (BODY_X0, BODY_Y1, LOWER_OPENING),
            (BODY_X0, BODY_Y1, BODY_TOP),
            (BODY_X1, BODY_Y1, BODY_TOP),
            (BODY_X1, BODY_Y1, LOWER_OPENING),
        ],
        mats["front"],
        lambda p: (
            (p[0] - BODY_X0) / (BODY_X1 - BODY_X0),
            (BODY_TOP - p[2]) / (BODY_TOP - Z0),
        ),
    )
    mapped_face(
        m,
        [
            (BODY_X0, BODY_Y0, LOWER_OPENING),
            (BODY_X0, BODY_Y0, BODY_TOP),
            (BODY_X0, BODY_Y1, BODY_TOP),
            (BODY_X0, BODY_Y1, LOWER_OPENING),
        ],
        mats["left"],
        lambda p: (
            (p[1] - BODY_Y0) / (BODY_Y1 - BODY_Y0),
            (BODY_TOP - p[2]) / (BODY_TOP - Z0),
        ),
    )
    mapped_face(
        m,
        [
            (BODY_X1, BODY_Y0, LOWER_OPENING),
            (BODY_X1, BODY_Y1, LOWER_OPENING),
            (BODY_X1, BODY_Y1, BODY_TOP),
            (BODY_X1, BODY_Y0, BODY_TOP),
        ],
        mats["right"],
        lambda p: (
            (p[1] - BODY_Y0) / (BODY_Y1 - BODY_Y0),
            (BODY_TOP - p[2]) / (BODY_TOP - Z0),
        ),
    )

    # Exposed horizontal overhang ring at the cabinet shoulder.
    face(
        m,
        [
            (BODY_X0, BODY_Y0, BODY_TOP),
            (X0, Y0, BODY_TOP),
            (X1, Y0, BODY_TOP),
            (BODY_X1, BODY_Y0, BODY_TOP),
        ][::-1],
        mats["edge"],
    )
    face(
        m,
        [
            (BODY_X0, BODY_Y1, BODY_TOP),
            (BODY_X1, BODY_Y1, BODY_TOP),
            (X1, Y1, BODY_TOP),
            (X0, Y1, BODY_TOP),
        ][::-1],
        mats["edge"],
    )
    face(
        m,
        [
            (BODY_X0, BODY_Y0, BODY_TOP),
            (BODY_X0, BODY_Y1, BODY_TOP),
            (X0, Y1, BODY_TOP),
            (X0, Y0, BODY_TOP),
        ][::-1],
        mats["edge"],
    )
    face(
        m,
        [
            (BODY_X1, BODY_Y0, BODY_TOP),
            (X1, Y0, BODY_TOP),
            (X1, Y1, BODY_TOP),
            (BODY_X1, BODY_Y1, BODY_TOP),
        ][::-1],
        mats["edge"],
    )

    # Worktop perimeter and finite pale top.
    face(
        m,
        [(X0, Y0, BODY_TOP), (X0, Y0, ZTOP), (X0, Y1, ZTOP), (X0, Y1, BODY_TOP)],
        mats["edge"],
    )
    face(
        m,
        [(X1, Y0, BODY_TOP), (X1, Y1, BODY_TOP), (X1, Y1, ZTOP), (X1, Y0, ZTOP)],
        mats["edge"],
    )
    face(
        m,
        [(X0, Y0, BODY_TOP), (X1, Y0, BODY_TOP), (X1, Y0, ZTOP), (X0, Y0, ZTOP)],
        mats["edge"],
    )
    face(
        m,
        [(X0, Y1, BODY_TOP), (X0, Y1, ZTOP), (X1, Y1, ZTOP), (X1, Y1, BODY_TOP)],
        mats["edge"],
    )
    face(
        m,
        [
            (X0, Y0, ZTOP),
            (X1, Y0, ZTOP),
            (X1, Y1, ZTOP),
            (X0, Y1, ZTOP),
        ],
        mats["top"],
        [
            (0, 0),
            (1, 0),
            (1, 1),
            (0, 1),
        ],
    )


def extruded_front(m, polygon, y0, y1, material):
    # Polygon points are ordered around the visible X/Z plane.
    front = [(x, y1, z) for x, z in polygon]
    back = [(x, y0, z) for x, z in polygon]
    face(m, front[::-1], material)
    face(m, back, material)
    for i in range(len(polygon)):
        j = (i + 1) % len(polygon)
        face(m, [back[i], front[i], front[j], back[j]], material)


def front_ring(m, outer, inner, y0, y1, material):
    ox0, ox1, oz0, oz1 = outer
    ix0, ix1, iz0, iz1 = inner
    out = [(ox0, oz0), (ox0, oz1), (ox1, oz1), (ox1, oz0)]
    inn = [(ix0, iz0), (ix0, iz1), (ix1, iz1), (ix1, iz0)]
    segments = [
        [out[0], out[1], inn[1], inn[0]],
        [out[1], out[2], inn[2], inn[1]],
        [out[2], out[3], inn[3], inn[2]],
        [out[3], out[0], inn[0], inn[3]],
    ]
    for poly in segments:
        face(m, [(x, y1, z) for x, z in poly], material)
        face(m, [(x, y0, z) for x, z in poly[::-1]], material)
    for loop, inner_wall in ((out, False), (inn, True)):
        for i in range(4):
            j = (i + 1) % 4
            a, b = loop[i], loop[j]
            if inner_wall:
                points = [
                    (a[0], y0, a[1]),
                    (a[0], y1, a[1]),
                    (b[0], y1, b[1]),
                    (b[0], y0, b[1]),
                ]
            else:
                points = [
                    (a[0], y0, a[1]),
                    (b[0], y0, b[1]),
                    (b[0], y1, b[1]),
                    (a[0], y1, a[1]),
                ]
            face(m, points, material)


def panel(m, src, images):
    y = BODY_Y1
    outer_x0, outer_x1 = PANEL_X0, PANEL_X1
    outer_z0, outer_z1 = PANEL_Z0, PANEL_Z1
    metal = PREFIX + "panel_metal"
    teal = PREFIX + "panel_teal"
    dark = PREFIX + "panel_dark"
    grip = PREFIX + "grip"
    put_box(
        m,
        (outer_x0, outer_x1, y - 0.005, y + 0.018, outer_z0, outer_z1),
        {"all": metal},
    )
    bw, bh = 0.042, 0.040
    ix0, ix1 = outer_x0 + bw, outer_x1 - bw
    iz0, iz1 = outer_z0 + bh, outer_z1 - bh
    front_ring(
        m,
        (outer_x0, outer_x1, outer_z0, outer_z1),
        (ix0, ix1, iz0, iz1),
        y + 0.014,
        y + 0.030,
        teal,
    )
    field_x0, field_x1 = ix0 + 0.006, ix1 - 0.006
    field_z0, field_z1 = iz0 + 0.005, iz1 - 0.005
    if PREFIX + "ribbed_field" not in images:
        images[PREFIX + "ribbed_field"] = make_door_texture(
            src, field_x0, field_x1, field_z0, field_z1, y + 0.03
        )
    put_box(
        m,
        (field_x0, field_x1, y + 0.016, y + 0.035, field_z0, field_z1),
        {
            "front": PREFIX + "ribbed_field",
            "all": dark,
        },
    )

    # The reference shows narrow diagonal corrugations across the dark inset.
    slope = -0.35
    width = 0.012
    cmin = field_z0 + slope * field_x1
    cmax = field_z1 + slope * field_x0
    for index in range(8):
        c = cmin + (index + 0.55) / 8 * (cmax - cmin)
        candidates = []
        for x in (field_x0, field_x1):
            z = c - slope * x
            if field_z0 < z < field_z1:
                candidates.append((x, z))
        for z in (field_z0, field_z1):
            x = (c - z) / slope
            if field_x0 < x < field_x1:
                candidates.append((x, z))
        if len(candidates) < 2:
            continue
        a, b = candidates[0], candidates[1]
        length = math.dist(a, b)
        nx, nz = -(b[1] - a[1]) / length * width / 2, (b[0] - a[0]) / length * width / 2
        poly = [
            (a[0] - nx, a[1] - nz),
            (b[0] - nx, b[1] - nz),
            (b[0] + nx, b[1] + nz),
            (a[0] + nx, a[1] + nz),
        ]
        extruded_front(m, poly, y + 0.034, y + 0.041, PREFIX + "rib")

    # A small pale pull with a teal inset sits toward the right end of the grille.
    hx0, hx1 = field_x1 - 0.15, field_x1 - 0.035
    hz0, hz1 = field_z0 + 0.045, field_z0 + 0.12
    handle_poly = [
        (hx0 + 0.015, hz0),
        (hx1, hz0 + 0.012),
        (hx1 - 0.008, hz1),
        (hx0, hz1 - 0.008),
    ]
    extruded_front(m, handle_poly, y + 0.032, y + 0.060, teal)
    inner = [
        (hx0 + 0.018, hz0 + 0.012),
        (hx1 - 0.018, hz0 + 0.022),
        (hx1 - 0.024, hz1 - 0.018),
        (hx0 + 0.018, hz1 - 0.026),
    ]
    extruded_front(m, inner, y + 0.059, y + 0.070, grip)


def legs(m):
    steel = PREFIX + "leg"
    size = 0.043
    inset = 0.035
    put_box(
        m,
        (BODY_X0 + 0.038, BODY_X1 - 0.038, BODY_Y0 + 0.007, BODY_Y0 + 0.030,
         0.034, LOWER_OPENING + 0.015),
        {
            "all": PREFIX + "body_rear",
        },
    )
    for x in (BODY_X0 + inset, BODY_X1 - inset - size):
        for y in (BODY_Y0 + 0.003, BODY_Y1 - inset - size):
            put_box(
                m, (x, x + size, y, y + size, 0.0, LOWER_OPENING + 0.025), {"all": steel}
            )


def build(owner, name, props, values, image, images, source_art):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in FACING:
        raise ValueError(f"Unexpected facing for {name}: {facing!r}")
    if source_art is None or "robin_cooking01_5" not in source_art:
        raise ValueError(
            "All original source facings are required for surface sampling"
        )

    source_south = full_source(source_art, "robin_cooking01_5")
    source_north = full_source(source_art, "robin_cooking01_1")
    mats = {
        "top": PREFIX + "worktop",
        "edge": PREFIX + "edge",
        "front": PREFIX + "body_front",
        "rear": PREFIX + "body_rear",
        "left": PREFIX + "body_left",
        "right": PREFIX + "body_side",
        "bottom": PREFIX + "body_rear",
    }
    if mats["top"] not in images:
        images[mats["top"]] = make_top_texture(source_south)
    if mats["front"] not in images:
        images[mats["front"]] = flat_source_texture(source_north, (20, 180, 65, 220))
    body_side = PREFIX + "body_side"
    if body_side not in images:
        images[body_side] = flat_source_texture(source_south, (96, 176, 118, 207))
    if mats["left"] not in images:
        images[mats["left"]] = flat_source_texture(source_south, (96, 176, 118, 207))
    if mats["rear"] not in images:
        # Opposite sides are the same pale galvanized finish; use a clean source
        # side sample rather than mirror the front-mounted grille onto the back.
        images[mats["rear"]] = flat_source_texture(source_north, (20, 180, 65, 220))
    for key, color in {
        "edge": (137, 140, 141, 255),
        "panel_metal": (104, 110, 111, 255),
        "panel_teal": (13, 118, 118, 255),
        "panel_dark": (13, 17, 17, 255),
        "rib": (27, 32, 32, 255),
        "grip": (205, 224, 220, 255),
        "leg": (136, 140, 140, 255),
    }.items():
        mat = PREFIX + key
        if mat not in images:
            images[mat] = Image.new("RGBA", (16, 16), color)

    mesh = Mesh()
    cap_shell(mesh, mats)
    legs(mesh)
    panel(mesh, source_south, images)
    du, dv = SCREEN_ANCHOR_PX[facing]
    dx = (du / 64 + dv / 32) / 2
    dy = (dv / 32 - du / 64) / 2
    mesh = mesh.transformed(degrees=FACING[facing], dx=dx, dy=dy)
    return (
        mesh,
        "Estate 39 Ro-Miku lab counter: finite 1.0 by 0.58 tile body, sampled pale steel worktop, four feet, and one recessed teal-framed ribbed front panel with a pale pull; source-facing rotation "
        + facing,
    )


def make(owner, name, props, values, image, images, source_art=None):
    return build(owner, name, props, values, image, images, source_art)
