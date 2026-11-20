"""Finite rolling SGT-MT workshop counter and two source facings."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture03_54", "robin_furniture03_55"}
PREFIX = "estate_furniture03_54_"
BOUNDS = {
    "robin_furniture03_54": (-0.4065, 0.2115, -0.4312, 0.4976),
    "robin_furniture03_55": (-0.4334067, 0.4956067, -0.4066603, 0.2116603),
}


def solid(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def source_uv(point, values):
    x, y, z = point
    sx = 64 + 64 * (x - y)
    sy = 224 + 32 * (x + y) - 78.383666 * z
    _, _, w, h, ox, oy, _, _ = values
    u = (sx - ox - 0.5) / max(1, w - 1)
    v = (sy - oy - 0.5) / max(1, h - 1)
    if not -0.03 <= u <= 1.03 or not -0.03 <= v <= 1.03:
        raise ValueError(f"Source projection outside art crop: {point} -> {(u, v)}")
    return max(0.0, min(1.0, u)), max(0.0, min(1.0, v))


def box(mesh, bounds, material, source_faces=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for local_index, source in (source_faces or {}).items():
        points, _, _ = mesh.faces[start + local_index]
        mesh.faces[start + local_index] = (points, source, [(0.5, 0.5)] * len(points))


def prism(mesh, x0, x1, y0, y1, z0, z1, bevel, side, source_top):
    ring0 = [
        (x0 + bevel, y0),
        (x1 - bevel, y0),
        (x1, y0 + bevel),
        (x1, y1 - bevel),
        (x1 - bevel, y1),
        (x0 + bevel, y1),
        (x0, y1 - bevel),
        (x0, y0 + bevel),
    ]
    inset = 0.004
    ring1 = [
        (x0 + bevel + inset, y0 + inset),
        (x1 - bevel - inset, y0 + inset),
        (x1 - inset, y0 + bevel + inset),
        (x1 - inset, y1 - bevel - inset),
        (x1 - bevel - inset, y1 - inset),
        (x0 + bevel + inset, y1 - inset),
        (x0 + inset, y1 - bevel - inset),
        (x0 + inset, y0 + bevel + inset),
    ]
    mesh.face([(x, y, z0) for x, y in reversed(ring0)], side)
    mesh.face([(x, y, z1) for x, y in ring1], source_top, [(0.5, 0.5)] * 8)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face(
            [
                (ring0[i][0], ring0[i][1], z0),
                (ring0[j][0], ring0[j][1], z0),
                (ring1[j][0], ring1[j][1], z1),
                (ring1[i][0], ring1[i][1], z1),
            ],
            side,
        )


def map_source_faces(mesh, values, sources):
    for i, (points, material, _) in enumerate(mesh.faces):
        if material in sources:
            mesh.faces[i] = (points, material, [source_uv(p, values) for p in points])


def lattice(mesh, q0, q1, z0, z1, fixed_axis, fixed_value, side_axis, color):
    qwidth, zheight = q1 - q0, z1 - z0
    step = 0.083

    def point(q, z):
        return (q, fixed_value, z) if side_axis == "y" else (fixed_value, q, z)

    d = -zheight
    while d <= qwidth:
        a, b = max(0.0, -d), min(qwidth, zheight - d)
        if b > a:
            mesh.segment(
                point(q0 + a, z0 + a + d), point(q0 + b, z0 + b + d), 0.0018, color, 6
            )
        d += step
    d = 0.0
    while d <= qwidth + zheight:
        a, b = max(0.0, d - zheight), min(qwidth, d)
        if b > a:
            mesh.segment(
                point(q0 + a, z0 - a + d), point(q0 + b, z0 - b + d), 0.0018, color, 6
            )
        d += step


def grounded_wheel(mesh, cx, cy, axis, radius, material):
    profile = [
        (
            radius * math.cos(math.tau * (i + 0.5) / 12),
            radius * (math.sin(math.tau * (i + 0.5) / 12) + math.cos(math.pi / 12)),
        )
        for i in range(12)
    ]
    if axis == "y":
        low = [(cx - t, cy - 0.021, max(0, round(z, 10))) for t, z in profile]
        high = [(x, cy + 0.021, z) for x, _, z in low]
    else:
        low = [(cx - 0.021, cy + t, max(0, round(z, 10))) for t, z in profile]
        high = [(cx + 0.021, y, z) for _, y, z in low]
    mesh.face(low[::-1], material)
    mesh.face(high, material)
    for i in range(len(low)):
        j = (i + 1) % len(low)
        mesh.face([low[i], low[j], high[j], high[i]], material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "Counter"
        or props.get("GroupName") != "Ro-Miku SGT-MT"
    ):
        raise ValueError(f"Unexpected source identity for {name}")
    source_keys = {
        "front": PREFIX + name + "_front_source",
        "side": PREFIX + name + "_side_source",
        "top": PREFIX + name + "_top_source",
    }
    for role, exposure in (("front", 1.25), ("side", 1.0), ("top", 1.08)):
        key = source_keys[role]
        if key not in images:
            source_image = image.convert("RGBA").copy()
            if exposure != 1.0:
                table = [min(255, round(c * exposure)) for c in range(256)]
                rgb = source_image.convert("RGB").point(table * 3)
                rgb.putalpha(source_image.getchannel("A"))
                source_image = rgb
            images[key] = source_image
    teal = solid(images, "teal", (33, 112, 107))
    bright = solid(images, "top-bright-metal", (205, 205, 205))
    edge = solid(images, "dark-metal", (75, 72, 71))
    steel = solid(images, "caster-steel", (138, 134, 133))
    rubber = solid(images, "caster-rubber", (39, 40, 39))

    x0, x1, y0, y1 = BOUNDS[name]
    post = 0.046
    z_wheel, z_rail, z_body0, z_body1, z_cap, z_top = (
        0.038,
        0.12,
        0.161,
        0.765,
        0.79,
        0.8749,
    )
    front_axis = "x" if name.endswith("_54") else "y"
    side_axis = "y" if front_axis == "x" else "x"
    f = x1 - post if front_axis == "x" else y1 - post
    s = y1 - post if side_axis == "y" else x1 - post
    source_front_face = 5 if front_axis == "x" else 3
    source_side_face = 3 if side_axis == "y" else 5
    m = Mesh()

    # Closed cabinet body. Source-projected artwork stays on the actual front,
    # top and vented side surfaces, with all hidden faces opaque.
    box(
        m,
        (
            x0 + post - 0.002,
            x1 - post + 0.002,
            y0 + post - 0.002,
            y1 - post + 0.002,
            z_body0 - 0.005,
            z_body1,
        ),
        teal,
        {
            source_front_face: source_keys["front"],
            source_side_face: source_keys["side"],
        },
    )

    # Corner posts and lower perimeter rails transfer the cabinet load to four casters.
    for x in (x0, x1 - post):
        for y in (y0, y1 - post):
            box(m, (x, x + post, y, y + post, z_rail, z_cap), teal)
    box(m, (x0 + post - 0.001, x1 - post + 0.001, y0, y0 + post, z_rail, 0.16), teal)
    box(m, (x0 + post - 0.001, x1 - post + 0.001, y1 - post, y1, z_rail, 0.16), teal)
    box(m, (x0, x0 + post, y0 + post - 0.001, y1 - post + 0.001, z_rail, 0.16), teal)
    box(m, (x1 - post, x1, y0 + post - 0.001, y1 - post + 0.001, z_rail, 0.16), teal)

    # Two white pull bars and their short mounting posts sit on the source-facing drawer plane.
    if front_axis == "x":
        a, b = y0 + post + 0.085, y1 - post - 0.085

        def pull(z):
            for y in (a, b):
                m.segment((f + 0.000, y, z), (f + 0.024, y, z), 0.006, bright, 8)
            m.segment((f + 0.024, a, z), (f + 0.024, b, z), 0.009, bright, 10)

        for z in (0.625, 0.485):
            pull(z)
        for z in (0.435, 0.575):
            box(
                m,
                (f + 0.001, f + 0.003, a - 0.04, b + 0.04, z - 0.002, z + 0.002),
                edge,
            )
    else:
        a, b = x0 + post + 0.085, x1 - post - 0.085

        def pull(z):
            for x in (a, b):
                m.segment((x, f + 0.000, z), (x, f + 0.024, z), 0.006, bright, 8)
            m.segment((a, f + 0.024, z), (b, f + 0.024, z), 0.009, bright, 10)

        for z in (0.625, 0.485):
            pull(z)
        for z in (0.435, 0.575):
            box(
                m,
                (a - 0.04, b + 0.04, f + 0.001, f + 0.003, z - 0.002, z + 0.002),
                edge,
            )

    # A dark inset panel and crosshatched metal mesh reproduce the source vent side.
    q0, q1 = (
        (x0 + post + 0.018, x1 - post - 0.018)
        if side_axis == "y"
        else (y0 + post + 0.018, y1 - post - 0.018)
    )
    pz0, pz1 = 0.205, 0.695
    if side_axis == "y":
        lattice(m, q0, q1, pz0, pz1, "y", s + 0.0029, "y", edge)
    else:
        lattice(m, q0, q1, pz0, pz1, "x", s + 0.0029, "x", edge)

    prism(m, x0, x1, y0, y1, z_cap - 0.004, z_top, 0.018, edge, source_keys["top"])

    # Four caster wheels have steel forks and bearing supports and touch Z=0.
    wheel_r = 0.038
    corners = (
        (x0 + wheel_r, y0 + wheel_r),
        (x1 - wheel_r, y0 + wheel_r),
        (x0 + wheel_r, y1 - wheel_r),
        (x1 - wheel_r, y1 - wheel_r),
    )
    for i, (cx, cy) in enumerate(corners):
        box(
            m,
            (cx - 0.024, cx + 0.024, cy - 0.024, cy + 0.024, 0.065, z_rail + 0.004),
            steel,
        )
        if i % 2 == 0:
            grounded_wheel(m, cx, cy, "y", wheel_r, rubber)
            m.segment(
                (cx, cy - 0.024, z_wheel), (cx, cy + 0.024, z_wheel), 0.012, steel, 8
            )
            for dy in (-0.024, 0.024):
                m.segment(
                    (cx - 0.024, cy + dy, 0.042),
                    (cx + 0.024, cy + dy, 0.042),
                    0.006,
                    steel,
                    8,
                )
        else:
            grounded_wheel(m, cx, cy, "x", wheel_r, rubber)
            m.segment(
                (cx - 0.024, cy, z_wheel), (cx + 0.024, cy, z_wheel), 0.012, steel, 8
            )
            for dx in (-0.024, 0.024):
                m.segment(
                    (cx + dx, cy - 0.024, 0.042),
                    (cx + dx, cy + 0.024, 0.042),
                    0.006,
                    steel,
                    8,
                )
        m.segment((cx, cy, z_rail + 0.005), (cx, cy, 0.065), 0.008, steel, 8)

    map_source_faces(m, values, set(source_keys.values()))
    desc = "Teal rolling workshop tool counter with two handled drawers, dark perforated side, chamfered metal cap, four joined caster supports and grounded wheels"
    return m, desc
