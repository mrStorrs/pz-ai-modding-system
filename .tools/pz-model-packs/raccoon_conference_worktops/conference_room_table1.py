"""Two-cell Conference Room table, presentation board, and source-visible contents."""

from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "conference_room_table1_"
TABLE_LIFT = 0.17
NAMES = {f"shisan_rpd6_{index}" for index in range(64, 68)}
S_CELLS = [(0, 0), (1, 0)]
E_CELLS = [(0, 0), (0, 1)]
S_GRID = {"shisan_rpd6_64": (0, 0), "shisan_rpd6_65": (1, 0)}
E_GRID = {"shisan_rpd6_66": (0, 1), "shisan_rpd6_67": (0, 0)}


def sampled(images, key, image, crop, fallback=(76, 57, 39), brighten=1.0):
    if key not in images:
        source = image.crop(crop).convert("RGBA")
        pixels = [p[:3] for p in source.getdata() if p[3] >= 128]
        color = (
            tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))
            if pixels
            else fallback
        )
        color = tuple(min(235, round(value * brighten)) for value in color)
        images[key] = Image.new("RGBA", (64, 64), color + (255,))
    return key


def sampled_patch(images, key, image, crop, fallback=(76, 57, 39)):
    if key not in images:
        src = image.crop(crop).convert("RGBA")
        base = Image.new("RGBA", src.size, fallback + (255,))
        base.alpha_composite(src)
        images[key] = base.resize((64, 64), Image.Resampling.BICUBIC)
    return key


def board_material(images, source_art):
    key = PREFIX + "source_rectified_whiteboard"
    if key in images:
        return key
    canvas = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    for name, (gx, gy) in sorted(S_GRID.items(), key=lambda item: sum(item[1])):
        values, art = source_art[name]
        _, _, _, _, ox, oy, width, height = values
        tile = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        tile.alpha_composite(art.convert("RGBA"), (ox, oy))
        canvas.alpha_composite(tile, (128 + 64 * (gx - gy), 32 * (gx + gy)))
    # Board interior quadrilateral in the original two-cell S camera, inset from its frame.
    rectified = canvas.transform(
        (128, 96),
        Image.Transform.QUAD,
        (207, 69, 207, 133, 287, 163, 288, 101),
        resample=Image.Resampling.BICUBIC,
    ).convert("RGBA")
    opaque = Image.new("RGBA", rectified.size, (224, 222, 208, 255))
    opaque.alpha_composite(rectified)
    images[key] = opaque
    return key


def box(mesh, bounds, material):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for index in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[index]
        mesh.faces[index] = (points, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def material_set(images, art):
    table = art["shisan_rpd6_64"][1]
    board = art["shisan_rpd6_64"][1]
    lamp = art["shisan_rpd6_64"][1]
    books = art["shisan_rpd6_67"][1]
    return {
        "wood": sampled_patch(
            images, PREFIX + "source_tabletop", table, (4, 98, 20, 114), (91, 49, 27)
        ),
        "wood_edge": sampled(
            images,
            PREFIX + "source_table_edge",
            table,
            (20, 134, 34, 145),
            (55, 39, 27),
        ),
        "steel": sampled(
            images, PREFIX + "source_steel", table, (10, 137, 19, 157), (82, 83, 80)
        ),
        "steel_dark": sampled(
            images, PREFIX + "source_dark_steel", table, (6, 157, 16, 168), (48, 48, 45)
        ),
        "board": board_material(images, art),
        "board_frame": sampled(
            images, PREFIX + "source_board_frame", board, (46, 0, 53, 10), (58, 61, 59)
        ),
        "case": sampled(
            images,
            PREFIX + "source_open_case",
            art["shisan_rpd6_64"][1],
            (25, 83, 33, 91),
            (48, 44, 38),
        ),
        "case_lining": sampled(
            images,
            PREFIX + "source_case_lining",
            art["shisan_rpd6_64"][1],
            (27, 87, 32, 91),
            (69, 51, 38),
        ),
        "paper": sampled(
            images, PREFIX + "source_paper", table, (60, 116, 70, 122), (214, 211, 195)
        ),
        "folder": sampled(
            images, PREFIX + "source_folder", table, (57, 95, 67, 101), (105, 119, 98)
        ),
        "book_red": sampled(
            images, PREFIX + "source_book_red", books, (54, 104, 64, 110), (101, 46, 42)
        ),
        "book_blue": sampled(
            images, PREFIX + "source_book_blue", books, (43, 112, 50, 117), (47, 70, 94)
        ),
        "pages": sampled(
            images,
            PREFIX + "source_book_pages",
            books,
            (47, 111, 62, 115),
            (215, 206, 174),
        ),
        "lamp": sampled(
            images,
            PREFIX + "source_desk_lamp",
            lamp,
            (80, 90, 85, 96),
            (210, 209, 196),
            1.45,
        ),
        "lamp_inner": sampled(
            images,
            PREFIX + "source_lamp_interior",
            lamp,
            (85, 96, 89, 101),
            (157, 151, 136),
            1.25,
        ),
        "bottle": sampled(
            images,
            PREFIX + "source_water_bottle",
            table,
            (50, 68, 55, 77),
            (39, 80, 129),
        ),
        "metal": sampled(
            images,
            PREFIX + "source_metal_details",
            table,
            (14, 140, 18, 160),
            (105, 108, 104),
        ),
        "coaster": sampled(
            images, PREFIX + "source_coaster", table, (30, 106, 37, 111), (148, 125, 77)
        ),
        "gold": sampled(
            images,
            PREFIX + "source_gold_object",
            table,
            (68, 110, 73, 116),
            (163, 108, 45),
        ),
        "ink": sampled(
            images, PREFIX + "source_ink", board, (67, 71, 77, 76), (174, 59, 49)
        ),
    }


def cylinder_between(
    mesh, start, end, r0, r1, material, sides=12, cap0=True, cap1=True
):
    direction = [end[i] - start[i] for i in range(3)]
    length = sum(v * v for v in direction) ** 0.5
    direction = [v / length for v in direction]
    ref = (1, 0, 0) if abs(direction[0]) < 0.85 else (0, 1, 0)
    u = (
        direction[1] * ref[2] - direction[2] * ref[1],
        direction[2] * ref[0] - direction[0] * ref[2],
        direction[0] * ref[1] - direction[1] * ref[0],
    )
    norm = sum(v * v for v in u) ** 0.5
    u = tuple(v / norm for v in u)
    v = (
        direction[1] * u[2] - direction[2] * u[1],
        direction[2] * u[0] - direction[0] * u[2],
        direction[0] * u[1] - direction[1] * u[0],
    )
    lower, upper = [], []
    for i in range(sides):
        angle = i * 6.283185307179586 / sides
        lower.append(
            tuple(
                start[k]
                + r0
                * (
                    u[k] * __import__("math").cos(angle)
                    + v[k] * __import__("math").sin(angle)
                )
                for k in range(3)
            )
        )
        upper.append(
            tuple(
                end[k]
                + r1
                * (
                    u[k] * __import__("math").cos(angle)
                    + v[k] * __import__("math").sin(angle)
                )
                for k in range(3)
            )
        )
    if cap0:
        mesh.face(lower[::-1], material)
    if cap1:
        mesh.face(upper, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def paper(mesh, x, y, z, width, depth, material, angle=0):
    sheet = Mesh()
    box(sheet, (-width / 2, width / 2, -depth / 2, depth / 2, 0, 0.008), material)
    mesh.add(sheet.transformed(angle, dx=x, dy=y, dz=z))


def book(mesh, c, x, y, z, width, depth, height, cover, angle=0):
    layer = Mesh()
    box(layer, (-width / 2, width / 2, -depth / 2, depth / 2, 0, height), c["pages"])
    box(
        layer,
        (
            -width / 2 - 0.008,
            width / 2 + 0.008,
            -depth / 2 - 0.008,
            depth / 2 + 0.008,
            height - 0.015,
            height + 0.008,
        ),
        cover,
    )
    box(
        layer,
        (
            -width / 2 - 0.008,
            width / 2 + 0.008,
            -depth / 2 - 0.008,
            depth / 2 + 0.008,
            -0.008,
            0.012,
        ),
        cover,
    )
    mesh.add(layer.transformed(angle, dx=x, dy=y, dz=z))


def board(mesh, c):
    # Rigid framed whiteboard; printed/pinned face is sampled from the original source art.
    x0, x1, y0, y1, z0, z1 = -0.36, 1.36, -0.43, -0.35, 0.90 + TABLE_LIFT, 1.83
    box(mesh, (x0, x1, y0, y1, z0, z1), c["board_frame"])
    # Whiteboard graphic faces the S camera (+Y); inset inside a visible metal surround.
    box(
        mesh,
        (x0 + 0.055, x1 - 0.055, y1 - 0.006, y1 + 0.006, z0 + 0.085, z1 - 0.070),
        c["board"],
    )
    # Two struts are bolted into the board frame and meet the desktop at their feet.
    for x in (-0.20, 1.20):
        cylinder_between(
            mesh,
            (x, -0.15, 0.875 + TABLE_LIFT),
            (x, -0.37, 1.10),
            0.018,
            0.018,
            c["steel"],
            8,
        )
        box(
            mesh,
            (
                x - 0.055,
                x + 0.055,
                -0.22,
                -0.10,
                0.895 + TABLE_LIFT,
                0.914 + TABLE_LIFT,
            ),
            c["steel"],
        )
    # Full-width pen tray with three captured markers; the tray joins both lower rails.
    box(
        mesh,
        (x0 + 0.03, x1 - 0.03, y1 - 0.007, y1 + 0.09, z0 + 0.018, z0 + 0.060),
        c["steel_dark"],
    )
    for x, material in ((0.10, c["ink"]), (0.54, c["metal"]), (0.98, c["ink"])):
        cylinder_between(
            mesh,
            (x, y1 + 0.025, z0 + 0.065),
            (x + 0.20, y1 + 0.025, z0 + 0.065),
            0.009,
            0.009,
            material,
            8,
        )


def briefcase(mesh, c):
    x0, x1, y0, y1 = -0.37, 0.02, -0.30, 0.10
    z0, z1 = 0.93 + TABLE_LIFT, 1.14 + TABLE_LIFT
    t = 0.028

    def corners(a, b, c, d, z):
        return [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]

    foot = corners(x0, x1, y0, y1, z0)
    lip = corners(x0, x1, y0, y1, z1)
    inner = corners(x0 + t, x1 - t, y0 + t, y1 - t, z1)
    base = corners(x0 + t, x1 - t, y0 + t, y1 - t, z0 + 0.036)
    mesh.face(foot[::-1], c["case"])
    mesh.face(base, c["case_lining"])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([foot[i], foot[j], lip[j], lip[i]], c["case"])
        mesh.face([lip[i], lip[j], inner[j], inner[i]], c["case"])
        mesh.face([inner[i], inner[j], base[j], base[i]], c["case_lining"])
    box(
        mesh,
        (
            x0 + t + 0.006,
            x1 - t - 0.006,
            y0 + t + 0.006,
            y1 - t - 0.007,
            z0 + 0.032,
            z0 + 0.048,
        ),
        c["paper"],
    )
    # The source shows the briefcase lid held open behind the raised side walls.
    box(mesh, (x0, x1, y0 - 0.018, y0 + 0.012, z1 - 0.008, z1 + 0.185), c["case"])
    box(
        mesh,
        (x0 + 0.018, x1 - 0.018, y0 + 0.009, y0 + 0.019, z1 + 0.012, z1 + 0.166),
        c["case_lining"],
    )
    cylinder_between(
        mesh,
        (x0 + 0.035, y0 + 0.013, z1 - 0.006),
        (x1 - 0.035, y0 + 0.013, z1 - 0.006),
        0.012,
        0.012,
        c["metal"],
        8,
    )
    box(mesh, (x0, x1, y1 - 0.01, y1 + 0.018, z1 - 0.012, z1 + 0.015), c["metal"])
    box(
        mesh,
        (x0 + 0.12, x0 + 0.27, y0 - 0.024, y0 + 0.004, z0 + 0.07, z0 + 0.105),
        c["metal"],
    )


def bottle(mesh, c, x, y, z):
    mesh.frustum(x, y, z, 0.043, 0.032, 0.105, c["bottle"], 12)
    mesh.frustum(x, y, z + 0.105, 0.018, 0.014, 0.036, c["bottle"], 10)
    mesh.frustum(x, y, z + 0.141, 0.016, 0.016, 0.018, c["metal"], 10)


def desk_lamp(mesh, c):
    x, y, z = 0.36, 0.02, 0.93 + TABLE_LIFT
    mesh.ellipsoid(x, y, z + 0.022, 0.072, 0.078, 0.025, c["lamp"], 12, 5)
    cylinder_between(
        mesh, (x, y, z + 0.035), (x, y, 1.18 + TABLE_LIFT), 0.014, 0.014, c["lamp"], 10
    )
    cylinder_between(
        mesh,
        (x, y, 1.16 + TABLE_LIFT),
        (0.56, y + 0.02, 1.37 + TABLE_LIFT),
        0.012,
        0.011,
        c["lamp"],
        10,
    )
    cylinder_between(
        mesh,
        (0.56, y + 0.02, 1.37 + TABLE_LIFT),
        (0.64, y + 0.02, 1.30 + TABLE_LIFT),
        0.013,
        0.013,
        c["lamp"],
        10,
    )
    # Open lower shade: the wide rim sits below the narrowed neck and faces down toward the table.
    cylinder_between(
        mesh,
        (0.64, y + 0.02, 1.30 + TABLE_LIFT),
        (0.71, y + 0.02, 1.20 + TABLE_LIFT),
        0.025,
        0.076,
        c["lamp"],
        12,
    )


def conference_table(images, source_art):
    m = Mesh()
    c = material_set(images, source_art)
    # Dark stained two-cell top, thin lip, and real steel legs/rails.
    box(
        m,
        (-0.52, 1.52, -0.52, 0.52, 0.84 + TABLE_LIFT, 0.90 + TABLE_LIFT),
        c["wood_edge"],
    )
    box(m, (-0.50, 1.50, -0.50, 0.50, 0.90 + TABLE_LIFT, 0.935 + TABLE_LIFT), c["wood"])
    for x in (-0.43, 1.43):
        for y in (-0.43, 0.43):
            box(
                m,
                (x - 0.022, x + 0.022, y - 0.022, y + 0.022, 0.0, 0.84 + TABLE_LIFT),
                c["steel"],
            )
    # High side stretchers and lower end braces leave a clear central knee opening.
    for y in (-0.43, 0.39):
        box(
            m,
            (-0.43, 1.43, y, y + 0.04, 0.70 + TABLE_LIFT, 0.75 + TABLE_LIFT),
            c["steel_dark"],
        )
        box(m, (-0.43, 1.43, y, y + 0.04, 0.10, 0.14), c["steel"])
    for x in (-0.43, 1.39):
        box(m, (x, x + 0.04, -0.41, 0.41, 0.10, 0.14), c["steel"])
    # Small corner gussets connect the top frame to each leg.
    for x in (-0.43, 1.39):
        for y in (-0.43, 0.39):
            box(
                m,
                (
                    x - 0.035,
                    x + 0.075,
                    y - 0.025,
                    y + 0.065,
                    0.75 + TABLE_LIFT,
                    0.84 + TABLE_LIFT,
                ),
                c["steel"],
            )

    board(m, c)
    briefcase(m, c)
    bottle(m, c, -0.18, 0.25, 0.935 + TABLE_LIFT)
    # Green document folder underneath the lamp, with pale page edges visible.
    box(
        m,
        (0.06, 0.43, -0.15, 0.18, 0.935 + TABLE_LIFT, 0.960 + TABLE_LIFT),
        c["folder"],
    )
    box(
        m,
        (0.075, 0.42, -0.14, 0.17, 0.960 + TABLE_LIFT, 0.971 + TABLE_LIFT),
        c["paper"],
    )
    desk_lamp(m, c)

    # Bronze-rimmed round coaster/ashtray at the front-left table corner.
    m.frustum(-0.28, -0.31, 0.935 + TABLE_LIFT, 0.083, 0.083, 0.012, c["coaster"], 16)
    m.frustum(-0.28, -0.31, 0.947 + TABLE_LIFT, 0.070, 0.064, 0.009, c["metal"], 16)
    # Three stacked hardcover books at the right half; their colored covers wrap real volumes.
    book(m, c, 0.90, -0.05, 0.935 + TABLE_LIFT, 0.47, 0.34, 0.045, c["folder"], 3)
    book(m, c, 0.91, -0.04, 0.988 + TABLE_LIFT, 0.43, 0.31, 0.050, c["book_blue"], -2)
    book(m, c, 0.92, -0.03, 1.046 + TABLE_LIFT, 0.38, 0.27, 0.045, c["book_red"], -4)
    # Loose sheets are individually supported on the table with small offsets and rotations.
    for x, y, z, a in (
        (1.22, -0.30, 0.935 + TABLE_LIFT, 12),
        (1.31, -0.18, 0.939 + TABLE_LIFT, -9),
        (1.16, -0.05, 0.943 + TABLE_LIFT, 6),
        (1.36, 0.07, 0.935 + TABLE_LIFT, -14),
        (0.95, 0.29, 0.939 + TABLE_LIFT, 9),
        (1.25, 0.28, 0.944 + TABLE_LIFT, -5),
    ):
        paper(m, x, y, z - 0.012, 0.19, 0.15, c["paper"], a)
    # A small upright ochre marker/pen from the source remains bounded and grounded on the top.
    m.frustum(0.55, -0.23, 0.935 + TABLE_LIFT, 0.018, 0.016, 0.095, c["gold"], 8)
    # The source projection shows a shallower, narrower footprint than a full two-unit box.
    # Compress X/Y around the shared cell boundary and preserve the metadata grid origin.
    fitted = Mesh()
    for index, (points, material, uv) in enumerate(m.faces):
        mapped = [(0.5 + 0.8 * (x - 0.5), 0.8 * y, z) for x, y, z in points]
        normals = m.face_normals.get(index)
        if normals:
            transformed = [(nx / 0.8, ny / 0.8, nz) for nx, ny, nz in normals]
            lengths = [sum(v * v for v in n) ** 0.5 for n in transformed]
            normals = [
                tuple(v / length for v in n) for n, length in zip(transformed, lengths)
            ]
        fitted.face(mapped, material, uv, normals)
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "Conference Room Table1 requires all four verified source sprites"
        )
    whole_s = conference_table(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    facing = props.get("Facing")
    if facing == "S":
        cells = S_CELLS
        whole = whole_s
    elif facing == "E":
        cells = E_CELLS
        whole = whole_s.transformed(-90, dx=0, dy=1)
    else:
        raise ValueError(f"Unexpected Conference Room Table1 facing {facing!r}")
    local = whole.transformed(dx=-gx, dy=-gy)
    relative_cells = [(x - gx, y - gy) for x, y in cells]
    section = partition(local, {"SpriteGridPos": "0,0", "_GridCells": relative_cells})
    return (
        section,
        "exclusive source-grid section of the presentation-board conference table and its visible contents",
    )
