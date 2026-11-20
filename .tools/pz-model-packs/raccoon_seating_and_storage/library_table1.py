"""Source-matched two-cell library writing desk with lamp, papers and trestle supports."""

import math

from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "library_table1_"
NAMES = {f"shisan_rpd6_{i}" for i in range(28, 32)}
S_CELLS = [(0, 0), (1, 0)]
E_CELLS = [(0, 0), (0, 1)]


def source_canvas(source_art, name):
    values, art = source_art[name]
    _, _, width, height, ox, oy, original_w, original_h = values
    canvas = Image.new("RGBA", (original_w, original_h), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (ox, oy))
    return canvas


def sampled(images, key, image, crop, fallback, size=(64, 64), brighten=1.0):
    if key not in images:
        patch = image.crop(crop).convert("RGBA")
        pixels = [p[:3] for p in patch.getdata() if p[3] >= 128]
        if not pixels:
            images[key] = Image.new("RGBA", size, fallback + (255,))
        else:
            opaque = Image.new("RGBA", patch.size, fallback + (255,))
            opaque.alpha_composite(patch)
            opaque = (
                opaque.resize(size, Image.Resampling.BICUBIC)
                .convert("RGB")
                .convert("RGBA")
            )
            if brighten != 1.0:
                pixels = [
                    tuple(min(255, round(v * brighten)) for v in pixel[:3])
                    + (pixel[3],)
                    for pixel in opaque.getdata()
                ]
                opaque.putdata(pixels)
            images[key] = opaque
    return key


def color_material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (64, 64), color + (255,))
    return key


def box(mesh, bounds, material):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for i in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        mesh.faces[i] = (points, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def sloped_deck(mesh, c, x0, x1, yback, yfront, zback, zfront, thickness):
    top = [
        (x0, yback, zback),
        (x1, yback, zback),
        (x1, yfront, zfront),
        (x0, yfront, zfront),
    ]
    bottom = [(x, y, z - thickness) for x, y, z in top]
    mesh.face(top, c["deck"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    mesh.face(bottom[::-1], c["wood_side"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [top[j], top[i], bottom[i], bottom[j]],
            c["wood_side"],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def prism_yz(mesh, x0, x1, yz, material):
    front = [(x0, y, z) for y, z in yz]
    back = [(x1, y, z) for y, z in yz]
    mesh.face(front, material)
    mesh.face(back[::-1], material)
    for i in range(len(yz)):
        j = (i + 1) % len(yz)
        mesh.face([front[i], back[i], back[j], front[j]], material)


def square_beam(mesh, start, end, radius, material):
    direction = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in direction))
    axis = [v / length for v in direction]
    ref = (0, 1, 0) if abs(axis[1]) < 0.9 else (1, 0, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ul = math.sqrt(sum(v * v for v in u))
    u = tuple(v / ul for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for center in (start, end):
        rings.append(
            [
                tuple(center[k] + radius * (su * u[k] + sv * v[k]) for k in range(3))
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[1], material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], material)


def page(mesh, material, x, y, zback, zfront, width, depth, angle=0, ink_material=None):
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    corners = []
    for u, v in (
        (-width / 2, -depth / 2),
        (width / 2, -depth / 2),
        (width / 2, depth / 2),
        (-width / 2, depth / 2),
    ):
        xx = x + u * ca - v * sa
        yy = y + u * sa + v * ca
        z = zback + (zfront - zback) * ((yy - (y - depth / 2)) / depth)
        corners.append((xx, yy, z + 0.006))
    bottom = [(xx, yy, zz - 0.006) for xx, yy, zz in corners]
    mesh.face(corners, material, [(0, 1), (1, 1), (1, 0), (0, 0)])
    mesh.face(bottom[::-1], material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([corners[j], corners[i], bottom[i], bottom[j]], material)
    if ink_material:
        cx = x - width * 0.15
        cy = y + depth * 0.08
        zz = zback + (zfront - zback) * ((cy - (y - depth / 2)) / depth) + 0.009
        box(
            mesh,
            (cx - 0.035, cx + 0.015, cy - 0.035, cy + 0.015, zz, zz + 0.003),
            ink_material,
        )


def lamp(mesh, c, x, y, z):
    mesh.frustum(x, y, z, 0.18, 0.145, 0.035, c["lamp_base"], 16)
    mesh.torus(x, y, z + 0.038, 0.13, 0.012, c["lamp_trim"], 16, 4)
    # The source's thin stem, bent upper arm and broad green shade are one supported fixture.
    mesh.segment((x, y, z + 0.035), (x, y, z + 0.27), 0.012, c["lamp_metal"], 10)
    mesh.segment(
        (x, y, z + 0.255), (x + 0.10, y + 0.015, z + 0.36), 0.011, c["lamp_metal"], 10
    )
    mesh.segment(
        (x + 0.10, y + 0.015, z + 0.36),
        (x + 0.13, y + 0.015, z + 0.42),
        0.012,
        c["lamp_metal"],
        10,
    )

    def ring(height, radius):
        return [
            (
                x + 0.13 + radius * math.cos(i * math.tau / 12),
                y + 0.015 + radius * 0.61 * math.sin(i * math.tau / 12),
                z + height,
            )
            for i in range(12)
        ]

    outside = [
        ring(height, radius)
        for height, radius in (
            (0.295, 0.175),
            (0.326, 0.171),
            (0.382, 0.136),
            (0.421, 0.064),
        )
    ]
    inside = [
        ring(height, radius)
        for height, radius in (
            (0.295, 0.157),
            (0.330, 0.150),
            (0.385, 0.110),
            (0.403, 0.045),
        )
    ]
    mesh.face(outside[-1], c["shade"])
    mesh.face(inside[-1][::-1], c["shade_inner"])
    for i in range(12):
        j = (i + 1) % 12
        mesh.face(
            [outside[0][j], outside[0][i], inside[0][i], inside[0][j]], c["shade_inner"]
        )
        for low, high in zip(outside, outside[1:]):
            mesh.face([low[i], low[j], high[j], high[i]], c["shade"])
        for low, high in zip(inside, inside[1:]):
            mesh.face([low[j], low[i], high[i], high[j]], c["shade_inner"])


def fountain_pen(mesh, c, x, y, z, length=0.11):
    sides = 8
    r = 0.009
    lower = [
        (
            x + r * math.cos(i * math.tau / sides),
            y + r * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]
    upper = [(px, py, z + length) for px, py, _ in lower]
    mesh.face(lower[::-1], c["pen_blue"])
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lower[i], lower[j], upper[j], upper[i]], c["pen_blue"])
    tip = (x, y, z + length + 0.025)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([upper[i], upper[j], tip], c["pen_tip"])


def desk(images, source_art):
    s28 = source_canvas(source_art, "shisan_rpd6_28")
    s29 = source_canvas(source_art, "shisan_rpd6_29")
    c = {
        "deck": sampled(
            images,
            PREFIX + "source_polished_desktop",
            s28,
            (40, 137, 54, 151),
            (101, 56, 27),
            brighten=1.12,
        ),
        "wood_side": sampled(
            images,
            PREFIX + "source_desk_side",
            s29,
            (90, 134, 96, 140),
            (78, 38, 18),
            brighten=1.35,
        ),
        "wood_dark": sampled(
            images, PREFIX + "source_dark_edge", s28, (20, 171, 29, 179), (61, 34, 18)
        ),
        "paper": sampled(
            images, PREFIX + "source_pages", s28, (82, 154, 96, 166), (229, 224, 203)
        ),
        "shade": sampled(
            images, PREFIX + "source_green_lamp", s28, (72, 90, 98, 107), (151, 230, 67)
        ),
        "shade_inner": color_material(images, PREFIX + "shade_lining", (184, 224, 118)),
        "lamp_base": sampled(
            images, PREFIX + "source_lamp_base", s28, (71, 112, 90, 123), (91, 52, 28)
        ),
        "lamp_trim": sampled(
            images, PREFIX + "source_lamp_rim", s28, (72, 117, 91, 121), (121, 77, 38)
        ),
        "lamp_metal": sampled(
            images, PREFIX + "source_lamp_stem", s28, (80, 108, 84, 117), (120, 104, 66)
        ),
        "pen_blue": sampled(
            images, PREFIX + "source_blue_pen", s29, (84, 105, 90, 115), (52, 83, 128)
        ),
        "pen_tip": color_material(images, PREFIX + "pen_metal_tip", (148, 157, 160)),
        "ink": color_material(images, PREFIX + "ink_mark", (31, 30, 26)),
    }
    m = Mesh()
    # Long, forward-sloped writing surface with a solid wood core.
    x0, x1 = -0.48, 1.48
    yback, yfront = -0.43, 0.43
    zback, zfront = 1.34, 1.13
    thick = 0.075
    sloped_deck(m, c, x0, x1, yback, yfront, zback, zfront, thick)
    # Raised back book rail and a low front paper stop.
    zrail = zback
    box(
        m,
        (x0, x1, yback - 0.025, yback + 0.035, zrail - 0.012, zrail + 0.14),
        c["wood_side"],
    )
    box(
        m,
        (
            x0 + 0.04,
            x1 - 0.04,
            yfront - 0.025,
            yfront + 0.018,
            zfront - 0.005,
            zfront + 0.055,
        ),
        c["wood_dark"],
    )
    # Solid side cheeks carry the inclined top and connect its underside to the trestles.
    yz = [
        (yback + 0.02, zback - thick),
        (yfront - 0.025, zfront - thick),
        (yfront - 0.08, 0.66),
        (yback + 0.10, 0.72),
    ]
    prism_yz(m, -0.43, -0.34, yz, c["wood_side"])
    prism_yz(m, 1.34, 1.43, yz, c["wood_side"])
    # Four splayed legs; the end trestles have crossbars and diagonal knee braces.
    for xc in (-0.37, 1.37):
        for side in (-1, 1):
            yt = side * 0.30
            yb = side * 0.37
            x = xc + side * 0.045
            square_beam(m, (x, yb, 0.027), (xc, yt, 0.72), 0.042, c["wood_dark"])
            box(
                m,
                (x - 0.026, x + 0.026, yb - 0.025, yb + 0.025, 0, 0.044),
                c["wood_dark"],
            )
        square_beam(m, (xc, -0.35, 0.27), (xc, 0.35, 0.27), 0.035, c["wood_side"])
        square_beam(m, (xc, -0.37, 0.13), (xc, 0.37, 0.13), 0.025, c["wood_dark"])
        square_beam(m, (xc, -0.29, 0.19), (xc, 0.27, 0.53), 0.028, c["wood_side"])
    # Long under-top rails tie both trestles and leave an open writing/knee space.
    for y in (-0.31, 0.29):
        box(m, (-0.35, 1.35, y - 0.025, y + 0.025, 0.72, 0.79), c["wood_dark"])

    def top_z(y):
        return zback - 0.21 * (y - yback) / (0.86)

    # Two loose sheets conform to the inclined desk; one retains the source's dark writing mark.
    page(
        m,
        c["paper"],
        0.46,
        0.105,
        top_z(0.105 - 0.15),
        top_z(0.105 + 0.15),
        0.35,
        0.30,
        angle=-5,
        ink_material=c["ink"],
    )
    page(
        m,
        c["paper"],
        1.06,
        0.12,
        top_z(0.12 - 0.145),
        top_z(0.12 + 0.145),
        0.34,
        0.29,
        angle=-7,
    )
    # Lamp weighted base meets the rear desktop and its green shade sits above the rail.
    ly = -0.245
    lz = top_z(ly)
    lamp(m, c, -0.12, ly, lz)
    # Fountain pens/caddy visible at the rear edge and one pen lying near the front lip.
    pen_x, pen_y = 1.22, -0.27
    pen_z = top_z(pen_y)
    mesh_base_z = pen_z
    m.frustum(pen_x, pen_y, mesh_base_z, 0.035, 0.028, 0.055, c["lamp_base"], 10)
    fountain_pen(m, c, pen_x, pen_y, mesh_base_z + 0.04, 0.11)
    lie_x, lie_y = 0.20, 0.30
    lie_z = top_z(lie_y) + 0.006
    m.segment(
        (lie_x, lie_y, lie_z),
        (lie_x + 0.15, lie_y + 0.015, lie_z - 0.036),
        0.009,
        c["pen_blue"],
        8,
    )
    fitted = Mesh()
    for i, (points, material, uv) in enumerate(m.faces):
        mapped = [(0.5 + 0.76 * (x - 0.5), 0.76 * y, z) for x, y, z in points]
        normals = m.face_normals.get(i)
        if normals:
            raw = [(nx / 0.76, ny / 0.76, nz) for nx, ny, nz in normals]
            normals = [
                tuple(v / math.sqrt(sum(q * q for q in n)) for v in n) for n in raw
            ]
        fitted.face(mapped, material, uv, normals)
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Library Table1 requires all four verified source sprites")
    whole_s = desk(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    facing = props.get("Facing")
    if facing == "S":
        cells, whole = S_CELLS, whole_s
    elif facing == "E":
        cells, whole = E_CELLS, whole_s.transformed(-90, dx=0, dy=1)
    else:
        raise ValueError(f"Unexpected Library Table1 facing {facing!r}")
    local = whole.transformed(dx=-gx, dy=-gy)
    relative = [(x - gx, y - gy) for x, y in cells]
    section = partition(local, {"SpriteGridPos": "0,0", "_GridCells": relative})
    return (
        section,
        "exclusive source-grid section of the two-cell sloped library writing desk and accessories",
    )
