"""Conference room two-cell table, board, files and floor fan."""

import math
import random
from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "conference_table2_"
NAMES = {
    "shisan_rpd6_68": ((0, 0), "S"),
    "shisan_rpd6_69": ((1, 0), "S"),
    "shisan_rpd6_70": ((0, 1), "E"),
    "shisan_rpd6_71": ((0, 0), "E"),
}
S_CELLS = ((0, 0), (1, 0))
E_CELLS = ((0, 0), (0, 1))


def texture(images, key, color, size=(32, 32), variation=3):
    key = PREFIX + key
    if key in images:
        return key
    rng = random.Random(key)
    im = Image.new("RGBA", size)
    pixels = []
    for _ in range(size[0] * size[1]):
        n = rng.randrange(-variation, variation + 1)
        pixels.append(tuple(max(0, min(255, c + n)) for c in color) + (255,))
    im.putdata(pixels)
    images[key] = im
    return key


def tabletop_texture(images, art):
    key = PREFIX + "tabletop"
    if key not in images:
        source = whole_source(art, "S")
        patch = source.crop((158, 199, 176, 206)).convert("RGBA")
        if min(pixel[3] for pixel in patch.getdata()) < 240:
            samples = [
                pixel[:3]
                for _values, image in art.values()
                for pixel in image.getdata()
                if pixel[3] > 240 and min(pixel[:3]) > 180
            ]
            rgb = (
                tuple(
                    sum(pixel[i] for pixel in samples) // max(len(samples), 1)
                    for i in range(3)
                )
                if samples
                else (218, 218, 207)
            )
            patch = Image.new("RGBA", (18, 7), rgb + (255,))
        patch = patch.resize((128, 64), Image.Resampling.BICUBIC)
        patch.putdata([(r, g, b, 255) for r, g, b, _a in patch.getdata()])
        images[key] = patch
    return key


def whole_source(art, facing="S"):
    names = (
        ("shisan_rpd6_68", "shisan_rpd6_69")
        if facing == "S"
        else (
            "shisan_rpd6_70",
            "shisan_rpd6_71",
        )
    )
    canvas = Image.new("RGBA", (256, 288), (0, 0, 0, 0))
    positions = {
        "shisan_rpd6_68": (0, 0),
        "shisan_rpd6_69": (64, 32),
        "shisan_rpd6_70": (-64, 32),
        "shisan_rpd6_71": (0, 0),
    }
    for name in names:
        if name not in art:
            continue
        values, image = art[name]
        dx, dy = positions[name]
        canvas.alpha_composite(image, (values[4] + dx, values[5] + dy))
    return canvas


def board_print(images, art):
    key = PREFIX + "board_print"
    if key in images:
        return key
    src = whole_source(art, "S")
    width, height = 144, 96
    tl, tr, bl = (72, 54), (139, 77), (72, 114)
    ux, uy = (tr[0] - tl[0]) / (width - 1), (tr[1] - tl[1]) / (width - 1)
    vx, vy = (bl[0] - tl[0]) / (height - 1), (bl[1] - tl[1]) / (height - 1)
    coefficients = (ux, vx, tl[0], uy, vy, tl[1])
    im = src.transform(
        (width, height),
        Image.Transform.AFFINE,
        coefficients,
        resample=Image.Resampling.BICUBIC,
    ).convert("RGBA")
    pixels = []
    for r, g, b, a in im.getdata():
        pixels.append((r, g, b, 255 if a else 0))
    im.putdata(pixels)
    images[key] = im
    return key


def set_face_uv(mesh, index, material, uv):
    points, _old_material, _old_uv = mesh.faces[index]
    mesh.faces[index] = (points, material, uv)


def table_prism(mesh, x0, x1, y0, y1, z0, z1, top, edge):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]
    for index, points in enumerate(faces):
        material = top if index == 1 else edge
        if index == 1:
            uv = [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y, _z in points]
            mesh.face(points, material, uv)
        else:
            mesh.face(points, material)


def face_y(mesh, y, x0, x1, z0, z1, material, uv=None):
    points = [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)]
    if uv is None:
        uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
    mesh.face(points, material, uv)


def oriented_box(
    mesh, base, axis_u, axis_n, u0, u1, n0, n1, z0, z1, material, print_face=None
):
    def p(u, n, z):
        return (
            base[0] + axis_u[0] * u + axis_n[0] * n,
            base[1] + axis_u[1] * u + axis_n[1] * n,
            base[2] + z,
        )

    faces = (
        [p(u0, n0, z0), p(u0, n1, z0), p(u1, n1, z0), p(u1, n0, z0)],
        [p(u0, n0, z1), p(u1, n0, z1), p(u1, n1, z1), p(u0, n1, z1)],
        [p(u0, n0, z0), p(u1, n0, z0), p(u1, n0, z1), p(u0, n0, z1)],
        [p(u0, n1, z0), p(u0, n1, z1), p(u1, n1, z1), p(u1, n1, z0)],
        [p(u0, n0, z0), p(u0, n0, z1), p(u0, n1, z1), p(u0, n1, z0)],
        [p(u1, n0, z0), p(u1, n1, z0), p(u1, n1, z1), p(u1, n0, z1)],
    )
    for index, points in enumerate(faces):
        if print_face and index == 3:
            mesh.face(points, print_face, [(0, 1), (0, 0), (1, 0), (1, 1)])
        else:
            mesh.face(points, material)


def adjust_e_board(mesh):
    moving = {
        PREFIX + "board_print",
        PREFIX + "cork",
        PREFIX + "board_wood",
        PREFIX + "board_support",
        PREFIX + "board_wire",
    }
    center_x, bottom_z = 0.16, 1.1215
    adjusted = []
    for points, material, uv in mesh.faces:
        if material in {PREFIX + "tabletop", PREFIX + "table_edge"}:
            adjusted.append(
                ([(1.4 + 1.1125 * (x - 1.4), y, z) for x, y, z in points], material, uv)
            )
            continue
        if material not in moving:
            adjusted.append((points, material, uv))
            continue
        result = []
        for x, y, z in points:
            original_z = z
            if material != PREFIX + "board_wire" or original_z <= 1.98:
                x = center_x + 1.35 * (x - center_x) + 0.10
                z = bottom_z + 1.10 * (z - bottom_z)
            if material == PREFIX + "board_wire" and original_z > 1.98:
                z = original_z + 0.32
            result.append((x, y, z))
        adjusted.append((result, material, uv))
    mesh.faces = adjusted


def fan_ring(mesh, cx, cy, cz, radius, tube, material, sides=24, rings=6):
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        row = []
        for j in range(rings):
            phi = j * math.tau / rings
            rr = radius + tube * math.cos(phi)
            row.append(
                (
                    cx + rr * math.cos(theta),
                    cy + tube * math.sin(phi),
                    cz + rr * math.sin(theta),
                )
            )
        rows.append(row)
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(rings):
            nj = (j + 1) % rings
            mesh.face([rows[i][j], rows[i][nj], rows[ni][nj], rows[ni][j]], material)


def polygon_xz(mesh, points, front_y, thickness, material):
    """Extrude a convex clockwise-in-XZ fan blade as a closed shell."""
    ordered = list(points)
    area = sum(
        ordered[i][0] * ordered[(i + 1) % len(ordered)][1]
        - ordered[(i + 1) % len(ordered)][0] * ordered[i][1]
        for i in range(len(ordered))
    )
    if area > 0:
        ordered.reverse()
    front = [(x, front_y, z) for x, z in ordered]
    back = [(x, front_y - thickness, z) for x, z in ordered]
    mesh.face(front, material)
    mesh.face(back[::-1], material)
    for i in range(len(ordered)):
        j = (i + 1) % len(ordered)
        mesh.face([front[i], back[i], back[j], front[j]], material)


def fan_blade(mesh, cx, cz, angle, front_y, material):
    outline = []
    for radius, phi in ((0.035, -0.22), (0.145, 0.25), (0.13, 0.70), (0.035, 0.35)):
        theta = angle + phi
        outline.append((cx + radius * math.cos(theta), cz + radius * math.sin(theta)))
    polygon_xz(mesh, outline, front_y, 0.012, material)


def build(images, art):
    board = board_print(images, art)
    tabletop = tabletop_texture(images, art)
    table_edge = texture(images, "table_edge", (197, 197, 185), (32, 32), 3)
    steel = texture(images, "warm_steel", (156, 143, 111), (24, 24), 4)
    dark_steel = texture(images, "fan_steel", (168, 173, 165), (24, 24), 4)
    board_support = texture(images, "board_support", (156, 143, 111), (24, 24), 4)
    board_wire = texture(images, "board_wire", (112, 116, 110), (16, 16), 2)
    black = texture(images, "tray_black", (18, 19, 17), (24, 24), 2)
    tray_trim = texture(images, "tray_trim", (117, 102, 68), (16, 16), 2)
    paper = texture(images, "paper", (207, 201, 180), (32, 32), 2)
    book_colors = [
        texture(images, "binder_%02d" % i, rgb, (20, 32), 3)
        for i, rgb in enumerate(
            (
                (107, 89, 47),
                (197, 184, 144),
                (48, 73, 105),
                (161, 158, 137),
                (87, 96, 81),
                (93, 39, 33),
                (38, 47, 44),
            )
        )
    ]
    wood = texture(images, "board_wood", (136, 86, 46), (32, 32), 4)
    cork = texture(images, "cork", (151, 124, 83), (32, 32), 3)
    fan_base = texture(images, "fan_base", (75, 111, 112), (32, 32), 4)
    fan_blade_mat = texture(images, "fan_blades", (186, 184, 167), (24, 24), 3)
    ink = texture(images, "paper_edges", (168, 165, 148), (16, 16), 2)

    mesh = Mesh()
    # Table frame occupies two world cells along X; the narrow end rails support
    # the top without blocking the visible fan below it.
    table_prism(mesh, -0.20, 1.40, -0.45, 0.15, 0.755, 0.805, tabletop, table_edge)
    for x in (-0.12, 1.30):
        for y in (-0.36, 0.06):
            mesh.box(x - 0.019, x + 0.019, y - 0.019, y + 0.019, 0, 0.756, steel)
    # The board is a framed, supported vertical plane with the actual printed
    # sheets sampled from the two source sections.
    board_bl = (-0.2875, -0.4125, 1.1215)
    board_u = (0.9833, -0.1828)
    board_n = (0.1828, 0.9833)
    board_length, board_height = 0.898, 0.7655
    oriented_box(
        mesh,
        board_bl,
        board_u,
        board_n,
        0,
        board_length,
        -0.040,
        0,
        0,
        board_height,
        cork,
        board,
    )
    oriented_box(
        mesh,
        board_bl,
        board_u,
        board_n,
        -0.045,
        board_length + 0.045,
        -0.009,
        0.058,
        board_height - 0.007,
        board_height + 0.045,
        wood,
    )
    oriented_box(
        mesh,
        board_bl,
        board_u,
        board_n,
        -0.045,
        board_length + 0.045,
        -0.008,
        0.056,
        -0.045,
        0.007,
        wood,
    )
    oriented_box(
        mesh,
        board_bl,
        board_u,
        board_n,
        -0.045,
        0,
        -0.010,
        0.061,
        0.003,
        board_height - 0.003,
        wood,
    )
    oriented_box(
        mesh,
        board_bl,
        board_u,
        board_n,
        board_length,
        board_length + 0.045,
        -0.010,
        0.061,
        0.003,
        board_height - 0.003,
        wood,
    )
    # Rear stays join the board to the tabletop; the fine top wires are source-visible.
    for u in (0.143, board_length - 0.128):
        top = (
            board_bl[0] + board_u[0] * u - board_n[0] * 0.025,
            board_bl[1] + board_u[1] * u - board_n[1] * 0.025,
            board_bl[2] + 0.02,
        )
        foot = (top[0] + board_n[0] * 0.093, top[1] + board_n[1] * 0.093, 0.795)
        mesh.segment(foot, top, 0.012, board_support, 6)
    apex = (-0.016, -0.75, 2.15)
    for u in (0, board_length):
        corner = (
            board_bl[0] + board_u[0] * u,
            board_bl[1] + board_u[1] * u,
            board_bl[2] + board_height,
        )
        mesh.segment(corner, apex, 0.003, board_wire, 5)

    # Individual upright conference binders retain separate spines and gaps.
    binder_x = (-0.223, -0.118, -0.009, 0.101, 0.210, 0.319)
    binder_width = (0.09, 0.10, 0.105, 0.10, 0.11, 0.09)
    binder_height = (0.42, 0.45, 0.39, 0.46, 0.41, 0.44)
    for i, (x, w, h) in enumerate(zip(binder_x, binder_width, binder_height)):
        y0, y1 = -0.24, -0.07
        z0 = 0.800
        mesh.box(x - w / 2, x + w / 2, y0, y1, z0, z0 + h, book_colors[i])
        # Narrow raised spine bands match the vertical white/gold label marks.
        mesh.box(
            x - w * 0.38,
            x + w * 0.38,
            y1 - 0.002,
            y1 + 0.006,
            z0 + h * 0.68,
            z0 + h * 0.88,
            paper,
        )
        mesh.box(
            x - w * 0.45,
            x + w * 0.45,
            y1 - 0.002,
            y1 + 0.006,
            z0 + 0.015,
            z0 + 0.035,
            ink,
        )

    mesh.box(0.38, 0.77, -0.304, -0.045, 0.8, 1.134, paper)
    for j in range(1, 7):
        z = 0.823 + j * 0.041
        mesh.box(0.398, 0.754, -0.048, -0.042, z, z + 0.003, ink)
    mesh.box(0.36, 0.79, -0.315, -0.299, 0.799, 1.13, paper)

    # Three open letter trays keep their interior openings and paper supports.
    tx0, tx1, ty0, ty1 = 0.84, 1.26, -0.285, 0.075
    for level in range(3):
        z = 0.800 + level * 0.105
        floor_z = z + 0.018
        mesh.box(tx0, tx1, ty0, ty1, z, floor_z, black)
        wall = 0.018
        mesh.box(tx0, tx1, ty0, ty0 + wall, floor_z - 0.003, z + 0.086, black)
        mesh.box(tx0, tx1, ty1 - wall, ty1, floor_z - 0.002, z + 0.086, black)
        mesh.box(
            tx0,
            tx0 + wall,
            ty0 + wall - 0.003,
            ty1 - wall + 0.003,
            floor_z - 0.004,
            z + 0.089,
            black,
        )
        mesh.box(
            tx1 - wall,
            tx1,
            ty0 + wall - 0.003,
            ty1 - wall + 0.003,
            floor_z - 0.004,
            z + 0.089,
            black,
        )
        # Bright lip is a physical rail around each open tray.
        for y in (ty0 + 0.002, ty1 - 0.014):
            mesh.box(tx0, tx1, y, y + 0.012, z + 0.076, z + 0.084, tray_trim)

    for x in (tx0 + 0.012, tx1 - 0.012):
        for y in (ty0 + 0.012, ty1 - 0.012):
            mesh.box(x - 0.010, x + 0.010, y - 0.009, y + 0.009, 0.793, 1.10, black)

    # A low, floor-standing fan with a stable pedestal, motor, blades and cage.
    fx, fy, fz = 0.09, -0.37, 0.35
    mesh.box(fx - 0.058, fx + 0.058, fy - 0.038, fy + 0.038, 0, 0.028, fan_base)
    mesh.ellipsoid(fx, fy, 0.035, 0.10, 0.06, 0.035, fan_base, 16, 4)
    mesh.segment((fx, fy, 0.063), (fx, fy, 0.32), 0.020, fan_base, 10)
    mesh.segment((fx, fy, 0.26), (fx, -0.11, fz), 0.022, fan_base, 10)
    # Motor projects forward into the vertical cage.
    mesh.segment((fx, -0.135, fz), (fx, 0.02, fz), 0.055, fan_base, 12)
    mesh.segment((fx, 0.008, fz), (fx, 0.069, fz), 0.026, fan_base, 10)
    fan_ring(mesh, fx, 0.053, fz, 0.14, 0.007, dark_steel)
    fan_ring(mesh, fx, 0.055, fz, 0.11, 0.004, dark_steel)
    fan_ring(mesh, fx, 0.055, fz, 0.066, 0.003, dark_steel)
    for i in range(12):
        theta = i * math.tau / 12
        mesh.segment(
            (fx + 0.019 * math.cos(theta), 0.056, fz + 0.019 * math.sin(theta)),
            (fx + 0.138 * math.cos(theta), 0.056, fz + 0.136 * math.sin(theta)),
            0.0035,
            dark_steel,
            4,
        )
    for i in range(4):
        fan_blade(mesh, fx, fz, i * math.tau / 4, 0.068, fan_blade_mat)
    mesh.ellipsoid(fx, 0.074, fz, 0.032, 0.013, 0.032, steel, 12, 4)

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "Table2"
        or props.get("GroupName") != "Conference Room"
    ):
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    art = source_art or {name: (values, image)}
    mesh = build(images, art)
    facing = NAMES[name][1]
    if facing == "E":
        adjust_e_board(mesh)
        mesh = mesh.transformed(-90, dy=1)
    cells = E_CELLS if facing == "E" else S_CELLS
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    mesh = partition(mesh, dict(props, _GridCells=cells))
    return (
        mesh,
        "Conference Room Table2: framed pinned board, binder and file contents, two-cell table, and floor fan",
    )
