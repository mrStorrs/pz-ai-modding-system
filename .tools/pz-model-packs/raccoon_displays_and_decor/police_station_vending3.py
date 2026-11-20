"""Source-fitted 3D reconstruction of the police-station soda machine."""

import math
from PIL import Image
from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd6_126", "shisan_rpd6_127"}
P = "police_station_vending3_"
W, D = 0.92, 0.40625
Z0, Z1 = 0.0, 1.565
YF, YB = D / 2, -D / 2
X0, X1 = -W / 2, W / 2
PX0, PX1 = -0.46, 0.18
SLOT = (-0.305, -0.070, 0.33, 0.48)
ANCHOR = {
    "S": (-0.0078125, -0.3125),
    "E": (-0.2890625, 0.0),
}


def rgba(color):
    return tuple(color[:3]) + (255,)


def constant(images, key, color, size=(8, 8)):
    if key not in images:
        images[key] = Image.new("RGBA", size, rgba(color))
    return key


def orient(p, facing):
    x, y, z = p
    if facing == "E":
        x, y = y, -x
    dx, dy = ANCHOR[facing]
    return x + dx, y + dy, z


def project(p, facing):
    x, y, z = orient(p, facing)
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def src_pixel(values, image, u, v, fallback, suppress_color=False):
    x, y = int(math.floor(u - values[4])), int(math.floor(v - values[5]))
    if not (0 <= x < image.width and 0 <= y < image.height):
        return rgba(fallback)
    r, g, b, a = image.getpixel((x, y))
    if a == 0:
        return rgba(fallback)
    if suppress_color and (
        (r > g * 1.30 and r > b * 1.22 and r > 60)
        or (g > r * 1.20 and g > b * 1.30 and g > 65)
    ):
        return rgba(fallback)
    alpha = a / 255
    return (
        round(r * alpha + fallback[0] * (1 - alpha)),
        round(g * alpha + fallback[1] * (1 - alpha)),
        round(b * alpha + fallback[2] * (1 - alpha)),
        255,
    )


def projected_texture(
    images, source, facing, key, size, point, fallback, suppress_color=False
):
    values, image = source
    out = Image.new("RGBA", size)
    pix = out.load()
    for j in range(size[1]):
        for i in range(size[0]):
            u = (i + 0.5) / size[0]
            v = (j + 0.5) / size[1]
            pu, pv = project(point(u, v), facing)
            pix[i, j] = src_pixel(values, image, pu, pv, fallback, suppress_color)
    images[key] = out
    return key


def uv_front(x, z):
    return ((x - X0) / W, 1 - (z - Z0) / (Z1 - Z0))


def face(m, points, material, uvs):
    m.face(points, material, uvs)


def front_rect(xa, xb, ya, yb, za, zb):
    # +Y winding, with the texture's top edge at high Z.
    return [(xb, ya, za), (xa, ya, za), (xa, ya, zb), (xb, ya, zb)]


def add_case(m, mats, front_tex):
    zlo, zhi = 0.044, Z1 - 0.017
    sx0, sx1, sz0, sz1 = SLOT
    xcuts = sorted(set((X0, PX0, sx0, sx1, PX1, X1)))
    zcuts = (zlo, sz0, sz1, zhi)
    for xa, xb in zip(xcuts, xcuts[1:]):
        for za, zb in zip(zcuts, zcuts[1:]):
            back = [(xa, YB, za), (xb, YB, za), (xb, YB, zb), (xa, YB, zb)]
            face(m, back, mats["back"], [(0, 1), (1, 1), (1, 0), (0, 0)])
            if xa >= sx0 and xb <= sx1 and za >= sz0 and zb <= sz1:
                continue
            mat = front_tex if xa >= PX0 and xb <= PX1 else mats["front_dark"]
            points = front_rect(xa, xb, YF, YF, za, zb)
            face(m, points, mat, [uv_front(x, z) for x, y, z in points])

        top = [(xa, YB, zhi), (xb, YB, zhi), (xb, YF, zhi), (xa, YF, zhi)]
        bottom = [(xa, YF, zlo), (xb, YF, zlo), (xb, YB, zlo), (xa, YB, zlo)]
        face(m, top, mats["top"], [(0, 1), (1, 1), (1, 0), (0, 0)])
        face(m, bottom, mats["bottom"], [(0, 1), (1, 1), (1, 0), (0, 0)])

    for za, zb in zip(zcuts, zcuts[1:]):
        face(
            m,
            [(X0, YF, za), (X0, YB, za), (X0, YB, zb), (X0, YF, zb)],
            mats["left"],
            [
                (0, (Z1 - za) / (Z1 - 0.035)),
                (1, (Z1 - za) / (Z1 - 0.035)),
                (1, (Z1 - zb) / (Z1 - 0.035)),
                (0, (Z1 - zb) / (Z1 - 0.035)),
            ],
        )
        face(
            m,
            [(X1, YB, za), (X1, YF, za), (X1, YF, zb), (X1, YB, zb)],
            mats["right"],
            [
                (1, (Z1 - za) / (Z1 - 0.035)),
                (0, (Z1 - za) / (Z1 - 0.035)),
                (0, (Z1 - zb) / (Z1 - 0.035)),
                (1, (Z1 - zb) / (Z1 - 0.035)),
            ],
        )

    # Interior faces turn the cut through the front panel into a deep, closed recess.
    back_y = YF - 0.105
    points = front_rect(sx0, sx1, back_y, back_y, sz0, sz1)
    face(m, points, mats["slot_back"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    # Left cavity wall, +X inward-facing normal.
    face(
        m,
        [(sx0, back_y, sz0), (sx0, YF, sz0), (sx0, YF, sz1), (sx0, back_y, sz1)],
        mats["slot_side"],
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    # Right cavity wall, -X inward-facing normal.
    face(
        m,
        [(sx1, YF, sz0), (sx1, back_y, sz0), (sx1, back_y, sz1), (sx1, YF, sz1)],
        mats["slot_side"],
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    # Lower and upper cavity reveals point into the opening.
    face(
        m,
        [(sx0, back_y, sz0), (sx1, back_y, sz0), (sx1, YF, sz0), (sx0, YF, sz0)],
        mats["slot_side"],
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    face(
        m,
        [(sx0, YF, sz1), (sx1, YF, sz1), (sx1, back_y, sz1), (sx0, back_y, sz1)],
        mats["slot_side"],
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )


def add_bevel_box(m, bounds, color, uv=(0, 1)):
    x0, x1, y0, y1, z0, z1 = bounds
    # A low bevel around the cap avoids a paper-thin lid and leaves a real top surface.
    bevel = 0.018
    lower = [
        (x0 + bevel, y0 + bevel, z1 - 0.035),
        (x1 - bevel, y0 + bevel, z1 - 0.035),
        (x1 - bevel, y1 - bevel, z1 - 0.035),
        (x0 + bevel, y1 - bevel, z1 - 0.035),
    ]
    upper = [
        (x0, y0, z1 - 0.018),
        (x1, y0, z1 - 0.018),
        (x1, y1, z1 - 0.018),
        (x0, y1, z1 - 0.018),
    ]
    top = [
        (x0 + bevel, y0 + bevel, z1),
        (x1 - bevel, y0 + bevel, z1),
        (x1 - bevel, y1 - bevel, z1),
        (x0 + bevel, y1 - bevel, z1),
    ]
    m.face(lower[::-1], color)
    for i in range(4):
        j = (i + 1) % 4
        m.face([lower[i], lower[j], upper[j], upper[i]], color)
        m.face([upper[i], upper[j], top[j], top[i]], color)
    m.face(top, color, [(0, 1), (1, 1), (1, 0), (0, 0)])


def solid_box(m, x0, x1, y0, y1, z0, z1, material):
    part = Mesh()
    part.box(x0, x1, y0, y1, z0, z1, material)
    m.add(part)


def button_shell(m, key, edge, x0, x1, y0, y1, z0, z1):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    m.face([a, d, c, b], edge)
    m.face([e, f, g, h], edge)
    m.face([a, b, f, e], edge)
    m.face([d, h, g, c], key, [(0, 1), (0, 0), (1, 0), (1, 1)])
    m.face([a, e, h, d], edge)
    m.face([b, c, g, f], edge)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in ANCHOR or name.endswith("_126") != (facing == "S"):
        raise ValueError(f"Unexpected source facing for {name}: {facing}")
    sources = source_art or {name: (values, image)}
    src = sources[name]
    m = Mesh()
    mats = {}
    graphite = (29, 33, 36)
    mats["back"] = constant(images, P + "back", (25, 29, 32))
    if facing == "E":
        mats["left"] = projected_texture(
            images,
            src,
            facing,
            P + name + "_left_side",
            (48, 128),
            lambda u, v: (X0, YF - u * D, Z1 - v * (Z1 - 0.035)),
            graphite,
            suppress_color=True,
        )
        mats["right"] = constant(images, P + name + "_hidden_side", graphite)
    else:
        mats["left"] = constant(images, P + name + "_hidden_side", graphite)
        mats["right"] = projected_texture(
            images,
            src,
            facing,
            P + name + "_right_side",
            (48, 128),
            lambda u, v: (X1, YF - u * D, Z1 - v * (Z1 - 0.035)),
            graphite,
            suppress_color=True,
        )
    mats["top"] = projected_texture(
        images,
        src,
        facing,
        P + name + "_top",
        (96, 48),
        lambda u, v: (X0 + u * W, YF - v * D, Z1 - 0.017),
        graphite,
    )
    mats["bottom"] = constant(images, P + "bottom", (17, 20, 21))
    mats["front_dark"] = constant(images, P + "front_dark", (24, 27, 29))
    mats["slot_back"] = constant(images, P + "slot_back", (9, 11, 12))
    mats["slot_side"] = constant(images, P + "slot_side", (15, 17, 18))
    front_tex = projected_texture(
        images,
        src,
        facing,
        P + name + "_front",
        (96, 192),
        lambda u, v: (X0 + u * W, YF, Z1 - v * (Z1 - Z0)),
        graphite,
    )

    add_case(m, mats, front_tex)

    # Separate dark keypad fascia and seven physical controls, sampled from source pixels.
    bezel = constant(images, P + "bezel", (20, 23, 24))
    solid_box(m, 0.175, 0.455, YF, YF + 0.006, 0.36, 1.43, bezel)
    button_rows = [
        (1.285, (132, 43, 27)),
        (1.065, (153, 129, 30)),
        (0.940, (85, 83, 76)),
        (0.823, (139, 120, 32)),
        (0.745, (100, 100, 94)),
        (0.695, (132, 116, 27)),
        (0.610, (72, 70, 63)),
    ]
    for i, (z, color) in enumerate(button_rows):
        key = projected_texture(
            images,
            src,
            facing,
            P + name + f"_button_{i}",
            (16, 16),
            lambda u, v, z=z: (0.337 + u * 0.088, YF + 0.023, z + 0.034 - v * 0.068),
            color,
        )
        # Buttons meet the fascia at YF + .006 and remain fully above its face.
        button_shell(
            m, key, bezel, 0.337, 0.425, YF + 0.006, YF + 0.023, z - 0.034, z + 0.034
        )

    # The smaller plinth closes as its own grounded support and bears directly on the case.
    base = constant(images, P + "base", (18, 21, 22))
    solid_box(m, X0 + 0.012, X1 - 0.012, YB + 0.012, YF - 0.012, 0.0, 0.044, base)

    cap = projected_texture(
        images,
        src,
        facing,
        P + name + "_cap",
        (96, 48),
        lambda u, v: (
            X0 + 0.02 + u * (W - 0.04),
            YF - 0.02 - v * (D - 0.04),
            Z1 + 0.018,
        ),
        graphite,
    )
    add_bevel_box(m, (X0, X1, YB, YF, Z1 - 0.012, Z1 + 0.018), cap)

    # Face order and mesh are authored in a common S basis; E art is a real 270-degree turn.
    turn = 0 if facing == "S" else 270
    dx, dy = ANCHOR[facing]
    return m.transformed(turn, dx=dx, dy=dy), (
        "Steel soda vending cabinet with source-mapped front print, separate "
        "control fascia and buttons, a recessed pickup opening, beveled charcoal cap, "
        "and a grounded contact plinth"
    )
