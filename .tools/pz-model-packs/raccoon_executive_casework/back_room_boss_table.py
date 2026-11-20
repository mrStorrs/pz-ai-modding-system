"""Two-cell carved executive desk with separately authored desktop contents."""

from __future__ import annotations
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = tuple(f"shisan_rpd7_{i}" for i in range(64, 68))
PREFIX = "back_room_boss_table"
TOP = 1.218

# Crop boxes are source-space regions confirmed to contain wood on each section.
TOP_WOOD = {
    "shisan_rpd7_64": (80, 170, 92, 178),
    "shisan_rpd7_65": (80, 170, 92, 178),
    "shisan_rpd7_66": (80, 170, 92, 178),
    "shisan_rpd7_67": (80, 170, 92, 178),
}
PANEL_WOOD = {
    "shisan_rpd7_64": (18, 201, 28, 218),
    "shisan_rpd7_65": (81, 196, 91, 216),
    "shisan_rpd7_66": (42, 198, 52, 216),
    "shisan_rpd7_67": (96, 192, 105, 210),
}


def _full(art, sprite):
    values, trim = art[sprite]
    image = Image.new("RGBA", (128, 256), (112, 48, 17, 255))
    image.alpha_composite(trim, (values[4], values[5]))
    return image


def _sample(images, art, key, sprite, box, size=(16, 16)):
    name = f"{PREFIX}_{key}_{sprite}"
    if name in images:
        return name
    patch = _full(art, sprite).crop(box).convert("RGBA")
    pixels = patch.load()
    opaque = [
        pixels[x, y][:3]
        for y in range(patch.height)
        for x in range(patch.width)
        if pixels[x, y][3] > 200
    ]
    avg = (
        tuple(sum(c[i] for c in opaque) // len(opaque) for i in range(3))
        if opaque
        else (116, 53, 21)
    )
    for y in range(patch.height):
        for x in range(patch.width):
            r, g, b, a = pixels[x, y]
            if a < 255:
                pixels[x, y] = (*avg, 255)
    images[name] = patch.resize(size, Image.Resampling.BILINEAR)
    return name


def _solid(images, key, rgb, size=(16, 16)):
    name = f"{PREFIX}_{key}"
    if name not in images:
        images[name] = Image.new("RGBA", size, (*rgb, 255))
    return name


def _materials(images, art, sprite):
    return {
        "top": _sample(
            images, art, "polished_top", "shisan_rpd7_65", TOP_WOOD["shisan_rpd7_65"]
        ),
        "wood": _sample(images, art, "cabinet_wood", sprite, PANEL_WOOD[sprite]),
        "edge": _solid(images, "dark_edge", (54, 22, 13)),
        "trim": _solid(images, "mahogany_trim", (84, 35, 16)),
        "gold": _solid(images, "brass", (168, 117, 45)),
        "gold_hi": _solid(images, "brass_highlight", (207, 159, 77)),
        "metal": _solid(images, "desk_set_metal", (91, 91, 85)),
        "metal_hi": _solid(images, "desk_set_highlight", (126, 126, 118)),
        "recess": _solid(images, "deep_recess", (39, 27, 18)),
        "paper": _solid(images, "paper", (222, 212, 180)),
        "paper_shadow": _solid(images, "paper_edge", (171, 150, 117)),
        "book_red": _solid(images, "book_oxblood", (76, 20, 23)),
        "book_blue": _solid(images, "book_blue", (31, 46, 73)),
        "book_green": _solid(images, "book_green", (54, 73, 42)),
        "book_tan": _solid(images, "book_tan", (147, 93, 44)),
        "pot": _solid(images, "plant_pot", (105, 49, 25)),
        "soil": _solid(images, "plant_soil", (48, 32, 19)),
        "leaf": _solid(images, "plant_leaf", (36, 71, 31)),
        "leaf_hi": _solid(images, "plant_leaf_highlight", (68, 100, 39)),
        "white": _solid(images, "porcelain", (218, 214, 200)),
        "coffee": _solid(images, "coffee", (86, 52, 31)),
        "ink": _solid(images, "ink", (40, 39, 30)),
        "glass": _solid(images, "glass", (156, 109, 59)),
    }


def _box(mesh, bounds, material, omit=()):
    x0, x1, y0, y1, z0, z1 = bounds
    if x1 - x0 <= 0 or y1 - y0 <= 0 or z1 - z0 <= 0:
        raise ValueError(("invalid box", bounds))
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ((a, d, c, b), "xy", "bottom"),
        ((e, f, g, h), "xy", "top"),
        ((a, b, f, e), "xz", "ymin"),
        ((d, h, g, c), "xz", "ymax"),
        ((a, e, h, d), "yz", "xmin"),
        ((b, c, g, f), "yz", "xmax"),
    ]
    for pts, plane, side in faces:
        if side in omit:
            continue
        if plane == "xy":
            uv = [((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0)) for p in pts]
        elif plane == "xz":
            uv = [((p[0] - x0) / (x1 - x0), (p[2] - z0) / (z1 - z0)) for p in pts]
        else:
            uv = [((p[1] - y0) / (y1 - y0), (p[2] - z0) / (z1 - z0)) for p in pts]
        mesh.face(pts, material, uv)


def _cylinder(mesh, cx, cy, z0, z1, r0, r1, mat, sides=12, caps=True):
    low = [
        (
            cx + r0 * math.cos(i * math.tau / sides),
            cy + r0 * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    high = [
        (
            cx + r1 * math.cos(i * math.tau / sides),
            cy + r1 * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    if caps:
        mesh.face(low[::-1], mat)
        mesh.face(high, mat)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([low[i], low[j], high[j], high[i]], mat)


def _ellipsoid(mesh, x, y, z, rx, ry, rz, mat, sides=12, rings=6):
    mesh.ellipsoid(x, y, z, rx, ry, rz, mat, sides, rings)


def _vessel(mesh, cx, cy, z0, z1, rb, rt, wall, outer, inside, mat, sides=12):
    bottom = [
        (
            cx + rb * math.cos(i * math.tau / sides),
            cy + rb * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    rim0 = [
        (
            cx + rt * math.cos(i * math.tau / sides),
            cy + rt * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    rin = [
        (
            cx + (rt - wall) * math.cos(i * math.tau / sides),
            cy + (rt - wall) * math.sin(i * math.tau / sides),
            z1 - 0.012,
        )
        for i in range(sides)
    ]
    innerbottom = [
        (
            cx + (rb - wall) * math.cos(i * math.tau / sides),
            cy + (rb - wall) * math.sin(i * math.tau / sides),
            z0 + 0.018,
        )
        for i in range(sides)
    ]
    mesh.face(bottom[::-1], outer)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom[i], bottom[j], rim0[j], rim0[i]], outer)
        mesh.face([rim0[i], rim0[j], rin[j], rin[i]], mat)
        mesh.face([rin[i], rin[j], innerbottom[j], innerbottom[i]], inside)
    mesh.face(innerbottom, inside)


def _leaf(mesh, base, tip, width, mat):
    dx, dy, dz = (tip[i] - base[i] for i in range(3))
    length = math.hypot(dx, dy)
    if length < 1e-5:
        return
    px, py = -dy / length * width, dx / length * width
    mid = tuple(base[i] + 0.52 * (tip[i] - base[i]) for i in range(3))
    verts = [
        base,
        (mid[0] + px, mid[1] + py, mid[2]),
        tip,
        (mid[0] - px, mid[1] - py, mid[2]),
    ]
    back = [(x, y, z - 0.006) for x, y, z in verts]
    mesh.face(verts[::-1], mat)
    mesh.face(back, mat)
    for i in range(4):
        mesh.face([verts[i], verts[(i + 1) % 4], back[(i + 1) % 4], back[i]], mat)


def _rect_prism(mesh, cx, cy, w, h, z0, z1, mat, angle=0):
    c, s = math.cos(angle), math.sin(angle)
    local = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    xy = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in local]
    low = [(x, y, z0) for x, y in xy]
    high = [(x, y, z1) for x, y in xy]
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mesh.face(low[::-1], mat, uv[::-1])
    mesh.face(high, mat, uv)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([low[i], low[j], high[j], high[i]], mat, [uv[i], uv[j], uv[j], uv[i]])


def _desk_structure(mesh, m, index):
    # Two fitted cabinet carcasses meet at the original shared tile edge.
    body_x = (0.06, 0.998) if index == 0 else (0.002, 0.94)
    _box(mesh, (body_x[0], body_x[1], 0.07, 0.93, 0.075, 1.095), m["wood"])
    foot_x = (0.025, 0.996) if index == 0 else (0.004, 0.975)
    _box(mesh, (foot_x[0], foot_x[1], 0.865, 0.955, 0, 0.125), m["trim"])
    if index == 0:
        _box(mesh, (0.026, 0.105, 0.135, 0.870, 0, 0.123), m["trim"])
    else:
        _box(mesh, (0.895, 0.973, 0.135, 0.870, 0, 0.123), m["trim"])
    # Four vertical carved corner posts make the join and floor support explicit.
    post_x = (
        ((0.045, 0.09, False), (0.971, 0.993, True))
        if index == 0
        else ((0.009, 0.031, True), (0.91, 0.955, False))
    )
    for x, post_end, inner in post_x:
        y0, y1 = (0.91, 0.94) if inner else (0.88, 0.935)
        band = x - 0.002 if inner else x - 0.006
        band_end = post_end + 0.002 if inner else post_end + 0.006
        _box(mesh, (x, post_end, y0, y1, 0.045, 1.13), m["trim"])
        _box(mesh, (band, band_end, y0 - 0.002, y1 + 0.002, 0.91, 0.94), m["gold"])
    # Upper apron rails and inset cabinet panels on both long faces.
    for y0, y1 in ((0.91, 0.965),):
        _box(mesh, (0.07, 0.93, y0, y1, 1.005, 1.115), m["trim"])
    for face_y in (0.91,):
        outward = face_y < 0.1
        panel_y = (0.026, 0.071) if outward else (0.925, 0.974)
        _box(mesh, (0.15, 0.85, panel_y[0], panel_y[1], 0.21, 0.91), m["wood"])
        for x in (0.12, 0.84):
            _box(
                mesh,
                (x, x + 0.04, panel_y[0] - 0.006, panel_y[1] + 0.006, 0.17, 0.95),
                m["trim"],
            )
        for z in (0.17, 0.91):
            _box(
                mesh,
                (
                    0.12,
                    0.88,
                    panel_y[0] - 0.008,
                    panel_y[1] + 0.005,
                    z + 0.002,
                    z + 0.041,
                ),
                m["trim"],
            )
        # The oval brass badge is a raised, bounded fitting on the inset panel.
        cy = 0.018 if outward else 0.970
        _ellipsoid(mesh, 0.5, cy, 0.56, 0.095, 0.018, 0.145, m["gold"], 12, 6)
        _ellipsoid(
            mesh,
            0.5,
            cy + (0.018 if outward else -0.018),
            0.56,
            0.064,
            0.008,
            0.106,
            m["trim"],
            12,
            6,
        )
        _ellipsoid(
            mesh,
            0.5,
            cy + (0.027 if outward else -0.027),
            0.56,
            0.022,
            0.007,
            0.052,
            m["gold_hi"],
            10,
            5,
        )
    # End faces receive a framed panel only at the two actual outer ends.
    if index == 0:
        end_x = 0.025
        inward = 0.071
        xlo, xhi = 0.015, 0.035
    else:
        end_x = 0.975
        inward = 0.929
        xlo, xhi = 0.965, 0.985
    if index in (0, 1):
        _box(
            mesh,
            (min(end_x, inward), max(end_x, inward), 0.16, 0.84, 0.20, 0.93),
            m["wood"],
        )
        xmid = 0.028 if index == 0 else 0.972
        for z in (0.16, 0.91):
            _box(mesh, (xlo, xhi, 0.138, 0.861, z, z + 0.038), m["trim"])
        for y in (0.14, 0.82):
            _box(mesh, (xlo - 0.002, xhi - 0.002, y, y + 0.04, 0.162, 0.948), m["trim"])
        _ellipsoid(mesh, xmid, 0.5, 0.56, 0.018, 0.10, 0.15, m["gold"], 12, 6)
        _ellipsoid(
            mesh,
            xmid + (0.018 if index == 0 else -0.018),
            0.5,
            0.56,
            0.008,
            0.065,
            0.105,
            m["trim"],
            12,
            6,
        )
    # Raised mouldings around the top and a continuous beveled wood slab.
    _box(mesh, (0.015, 0.985, 0.015, 0.985, 1.08, 1.15), m["trim"])
    _box(mesh, (0.003, 0.997, 0, 1, 1.145, 1.218), m["top"])
    # Thin brass pinstripe sits on the front and exterior end aprons.
    _box(mesh, (0.08, 0.92, 0.016, 0.026, 1.104, 1.115), m["gold"])
    if index == 0:
        _box(mesh, (0.016, 0.027, 0.12, 0.88, 1.104, 1.115), m["gold"])
    else:
        _box(mesh, (0.973, 0.984, 0.12, 0.88, 1.104, 1.115), m["gold"])


def _paper(mesh, m, x, y, z, w, h, angle=0):
    # Finite stacked leaves with small edge and cover thickness.
    for i in range(3):
        _rect_prism(
            mesh,
            x,
            y,
            w,
            h,
            z + i * 0.004 - 0.004,
            z + i * 0.004 + 0.002,
            m["paper_shadow"],
            angle,
        )
    _rect_prism(mesh, x, y, w * 0.96, h * 0.96, z + 0.007, z + 0.018, m["paper"], angle)
    # Sparse ruled marks are shallow but physically bounded.
    for i in range(3):
        xx = -w * 0.28 + i * w * 0.20
        yy = -h * 0.245
        c, s = math.cos(angle), math.sin(angle)
        px = x + xx * c - yy * s
        py = y + xx * s + yy * c
        _rect_prism(
            mesh,
            px,
            py,
            w * 0.12,
            h * 0.025,
            z + 0.016,
            z + 0.021,
            m["paper_shadow"],
            angle,
        )


def _book(mesh, m, x, y, z, w, h, thick, cover, angle=0, standing=False):
    if standing:
        # Books sit upright in their wooden organizer and remain individual volumes.
        _box(mesh, (x, x + w, y, y + thick, z, z + h), cover)
        _box(
            mesh,
            (
                x + 0.006,
                x + w - 0.006,
                y + thick * 0.48,
                y + thick,
                z + 0.012,
                z + h - 0.012,
            ),
            m["paper"],
        )
        _box(
            mesh,
            (
                x - 0.003,
                x + 0.009,
                y - 0.002,
                y + thick + 0.006,
                z + 0.002,
                z + h - 0.002,
            ),
            m["trim"],
        )
        return
    _box(mesh, (x, x + w, y, y + h, z, z + thick * 0.36), cover)
    _box(
        mesh,
        (
            x + 0.015,
            x + w - 0.015,
            y + 0.012,
            y + h - 0.012,
            z + thick * 0.30,
            z + thick * 0.72,
        ),
        m["paper"],
    )
    _box(mesh, (x, x + w, y, y + h, z + thick * 0.72, z + thick), cover)
    _box(
        mesh,
        (x - 0.003, x + 0.017, y - 0.004, y + h + 0.003, z - 0.002, z + thick + 0.003),
        m["trim"],
    )


def _organizer(mesh, m, index, facing):
    # Open desk sorter with individual upright files/books and loose papers.
    x0, x1 = 0.28, 0.74
    y0, y1 = 0.70, 0.94
    z = TOP
    _box(
        mesh,
        (x0 - 0.002, x1 + 0.001, y0 - 0.003, y1 + 0.002, z - 0.006, z + 0.026),
        m["book_tan"],
    )
    _box(
        mesh,
        (x0, x0 + 0.022, y0 - 0.003, y1 + 0.002, z - 0.003, z + 0.201),
        m["book_tan"],
    )
    _box(
        mesh,
        (x1 - 0.022, x1, y0 - 0.002, y1 + 0.003, z - 0.002, z + 0.202),
        m["book_tan"],
    )
    rack_height = 0.94 if facing == "S" else 0.31
    _box(
        mesh,
        (x0 - 0.001, x1 + 0.002, y1 - 0.023, y1 + 0.004, z - 0.003, z + rack_height),
        m["book_tan"],
    )
    for k, (xx, height, cover) in enumerate(
        (
            (0.30, 0.22, m["book_red"]),
            (0.38, 0.27, m["book_blue"]),
            (0.46, 0.24, m["paper_shadow"]),
            (0.54, 0.30, m["book_green"]),
            (0.62, 0.25, m["book_red"]),
        )
    ):
        if facing == "S":
            height += 0.63
        _book(mesh, m, xx, 0.92, z + 0.015, 0.07, height, 0.028, cover, standing=True)
    # A splayed blue ledger and two supported flat books are visible in the reference.
    _book(mesh, m, 0.12, 0.43, TOP, 0.26, 0.18, 0.050, m["book_blue"])
    _paper(mesh, m, 0.17, 0.68, TOP + 0.002, 0.27, 0.17, angle=-0.12)
    _book(mesh, m, 0.60, 0.45, TOP, 0.18, 0.14, 0.038, m["book_red"])
    _cylinder(mesh, 0.78, 0.72, TOP, 1.275, 0.052, 0.045, m["ink"], 12)
    _cylinder(mesh, 0.78, 0.72, 1.275, 1.282, 0.044, 0.042, m["ink"], 12)
    _cylinder(mesh, 0.78, 0.72, 1.277, 1.278, 0.027, 0.027, m["gold"], 12)


def _plant_and_papers(mesh, m):
    cx, cy = 0.86, 0.74
    base = TOP
    top = 1.39
    _vessel(
        mesh,
        cx,
        cy,
        base - 0.005,
        top,
        0.055,
        0.078,
        0.010,
        m["pot"],
        m["soil"],
        m["trim"],
        12,
    )
    _cylinder(mesh, cx, cy, top - 0.04, top - 0.027, 0.064, 0.064, m["soil"], 12)
    mesh.torus(cx, cy, top, 0.075, 0.009, m["gold"], 12, 4)
    # Multiple joined stems support broad finite leaves above the open pot.
    crown = (cx, cy, top - 0.041)
    tips = [
        (0.72, 0.72, 1.72),
        (0.76, 0.60, 1.66),
        (0.90, 0.56, 1.75),
        (1.00, 0.66, 1.69),
        (0.98, 0.82, 1.74),
        (0.87, 0.90, 1.68),
        (0.73, 0.84, 1.67),
    ]
    for j, tip in enumerate(tips):
        mesh.segment(
            crown,
            (cx + (tip[0] - cx) * 0.56, cy + (tip[1] - cy) * 0.56, top + 0.127),
            0.012,
            m["leaf_hi"],
            6,
        )
        _leaf(
            mesh,
            (cx + (tip[0] - cx) * 0.42, cy + (tip[1] - cy) * 0.42, top + 0.102),
            tip,
            0.040 if j % 2 else 0.048,
            m["leaf"] if j % 2 else m["leaf_hi"],
        )
    _paper(mesh, m, 0.24, 0.77, TOP + 0.002, 0.22, 0.15, angle=0.14)
    _paper(mesh, m, 0.30, 0.70, TOP + 0.025, 0.20, 0.14, angle=0.04)
    _book(mesh, m, 0.19, 0.48, TOP, 0.22, 0.16, 0.042, m["book_tan"])
    # The source's metal in-tray is visible on both sides of this desktop.
    tx, ty = 0.15, 0.32
    tw, th = 0.36, 0.22
    _box(
        mesh,
        (tx - tw / 2, tx + tw / 2, ty - th / 2, ty + th / 2, TOP - 0.004, TOP + 0.032),
        m["metal"],
    )
    _box(
        mesh,
        (
            tx - tw / 2,
            tx + tw / 2,
            ty - th / 2,
            ty - th / 2 + 0.012,
            TOP + 0.029,
            TOP + 0.075,
        ),
        m["metal_hi"],
    )
    _box(
        mesh,
        (
            tx - tw / 2,
            tx - tw / 2 + 0.012,
            ty - th / 2 + 0.004,
            ty + th / 2 - 0.002,
            TOP + 0.027,
            TOP + 0.075,
        ),
        m["metal_hi"],
    )
    _box(
        mesh,
        (
            tx + tw / 2 - 0.012,
            tx + tw / 2,
            ty - th / 2 + 0.004,
            ty + th / 2 - 0.002,
            TOP + 0.027,
            TOP + 0.075,
        ),
        m["metal_hi"],
    )
    _paper(mesh, m, tx, ty, TOP + 0.034, tw * 0.78, th * 0.58, angle=-0.04)
    mesh.segment(
        (tx - 0.10, ty + 0.02, TOP + 0.052),
        (tx + 0.09, ty + 0.05, TOP + 0.052),
        0.006,
        m["ink"],
        6,
    )
    # Porcelain cup, real hollow mouth, supported saucer, and attached handle.
    cupx, cupy = 0.35, 0.04
    _cylinder(mesh, cupx, cupy, TOP, TOP + 0.013, 0.082, 0.082, m["white"], 16)
    _vessel(
        mesh,
        cupx,
        cupy,
        TOP + 0.009,
        1.34,
        0.048,
        0.062,
        0.009,
        m["white"],
        m["coffee"],
        m["white"],
        16,
    )
    _cylinder(mesh, cupx, cupy, 1.298, 1.316, 0.056, 0.044, m["coffee"], 16)
    pts = []
    for i in range(9):
        a = math.pi / 2 + i * math.pi / 8
        pts.append(
            (cupx + 0.066 + 0.042 * math.cos(a), cupy, 1.285 + 0.044 * math.sin(a))
        )
    for a, b in zip(pts, pts[1:]):
        mesh.segment(a, b, 0.010, m["white"], 6)
    # Small oval dish and a finite writing instrument support the source clutter.
    _cylinder(mesh, 0.62, 0.05, TOP, TOP + 0.014, 0.080, 0.080, m["white"], 16)
    _cylinder(mesh, 0.62, 0.05, TOP + 0.011, TOP + 0.024, 0.054, 0.054, m["recess"], 16)
    mesh.segment(
        (0.26, 0.54, TOP + 0.008), (0.42, 0.56, TOP + 0.008), 0.008, m["book_blue"], 6
    )


def _build_tile(art, images, sprite, index, facing):
    m = _materials(images, art, sprite)
    mesh = Mesh()
    _desk_structure(mesh, m, index)
    if index == 0:
        _organizer(mesh, m, index, facing)
    else:
        _plant_and_papers(mesh, m)
    return mesh


def _section_coordinates(mesh, index):
    out = Mesh()
    x0 = 0.05 if index == 0 else 0.0
    x1 = 1.0 if index == 0 else 0.95
    for points, material, uv in mesh.faces:
        mapped = []
        for x, y, z in points:
            xx = x0 + (x1 - x0) * x
            yy = 0.05 + 0.9 * y
            mapped.append((xx, yy, 0.65 * z))
        out.face(mapped, material, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("source_art is required to recover the desk finishes")
    index = 0 if name in ("shisan_rpd7_64", "shisan_rpd7_66") else 1
    mesh = _section_coordinates(
        _build_tile(source_art, images, name, index, props["Facing"]), index
    )
    if props["Facing"] == "E":
        mesh = mesh.transformed(-90, dy=1)
    elif props["Facing"] != "S":
        raise ValueError("unexpected Boss table facing " + str(props.get("Facing")))
    mesh = mesh.transformed(dx=-0.5, dy=-0.5)
    return (
        mesh,
        "Two-cell carved red-mahogany executive desk; section %d of a source-matched organizer/book or potted-plant/paper layout"
        % index,
    )
