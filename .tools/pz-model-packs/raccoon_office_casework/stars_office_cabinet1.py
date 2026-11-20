"""Source-shaped four-cell Stars office cabinet and countertop fixtures."""

from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition


PREFIX = "stars_office_cabinet1_"
NAMES = {f"shisan_rpd5_{index}" for index in range(60, 64)}
GRID = [(0, index) for index in range(4)]
PANEL_REFERENCE = "shisan_rpd5_61"


def texture(images, key, image, box=None, background=(66, 35, 22)):
    if key in images:
        return key
    sample = image.crop(box) if box else image.copy()
    sample = sample.convert("RGBA")
    opaque = Image.new("RGBA", sample.size, background + (255,))
    opaque.alpha_composite(sample)
    images[key] = opaque.resize((64, 64), Image.Resampling.BICUBIC)
    return key


def opaque_source(images, key, image):
    if key not in images:
        images[key] = image.convert("RGBA").copy()
    return key


def box(mesh, bounds, material, uv=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for index in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[index]
        if uv is not None and index == start + 1:
            coords = uv
        else:
            coords = [(0, 1), (1, 1), (1, 0), (0, 0)]
        mesh.faces[index] = (points, key, list(coords))


def bar(mesh, x0, x1, y0, y1, z0, z1, material):
    box(mesh, (x0, x1, y0, y1, z0, z1), material)


def front_panel(mesh, source_material, source_values, cell_y, x, y0, y1, z0, z1):
    _, _, width, height, ox, oy, _, _ = source_values
    points = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
    uv = []
    for px, py, pz in points:
        local_y = py - cell_y
        u = (64 * (px - local_y) + 64 - ox) / width
        v = (224 + 32 * (px + local_y) - 78.383666 * pz - oy) / height
        uv.append((u, v))
    slab = Mesh()
    slab.box(x - 0.017, x + 0.006, y0, y1, z0, z1, source_material)
    for ps, key, tex in slab.faces:
        if all(abs(p[0] - x - 0.006) < 1e-6 for p in ps):
            tex = uv
        mesh.face(ps, key, tex)


def relief_door(mesh, cell_y, materials, source_values, panel_material):
    y0, y1 = cell_y - 0.39, cell_y + 0.39
    lower, upper = 0.15, 0.86
    face_x = 0.255
    bar(mesh, 0.235, 0.305, y0, y1, lower, lower + 0.065, materials["wood_edge"])
    bar(mesh, 0.235, 0.305, y0, y1, upper - 0.065, upper, materials["wood_edge"])
    bar(
        mesh,
        0.235,
        0.305,
        y0,
        y0 + 0.065,
        lower + 0.06,
        upper - 0.06,
        materials["wood_edge"],
    )
    bar(
        mesh,
        0.235,
        0.305,
        y1 - 0.065,
        y1,
        lower + 0.06,
        upper - 0.06,
        materials["wood_edge"],
    )

    panel_y0, panel_y1 = cell_y - 0.32, cell_y + 0.32
    panel_z0, panel_z1 = 0.22, 0.79
    # The original panel image is mapped by the exact source projection onto a finite inset.
    front_panel(
        mesh,
        panel_material,
        source_values,
        cell_y,
        face_x,
        panel_y0,
        panel_y1,
        panel_z0,
        panel_z1,
    )
    bar(
        mesh,
        0.247,
        0.283,
        panel_y0 - 0.002,
        panel_y1 + 0.002,
        panel_z0 - 0.018,
        panel_z0 + 0.003,
        materials["darkwood"],
    )
    bar(
        mesh,
        0.247,
        0.284,
        panel_y0 - 0.003,
        panel_y1 + 0.003,
        panel_z1 - 0.004,
        panel_z1 + 0.018,
        materials["wood_edge"],
    )
    bar(
        mesh,
        0.244,
        0.282,
        panel_y0 - 0.018,
        panel_y0 + 0.002,
        panel_z0,
        panel_z1,
        materials["wood_edge"],
    )
    bar(
        mesh,
        0.243,
        0.282,
        panel_y1 - 0.002,
        panel_y1 + 0.018,
        panel_z0,
        panel_z1,
        materials["wood_edge"],
    )
    # Small brass pulls meet the panel rails and remain finite from every facing.
    mesh.segment(
        (0.251, cell_y, 0.57), (0.335, cell_y, 0.57), 0.018, materials["brass"], 8
    )
    mesh.ellipsoid(0.342, cell_y, 0.57, 0.022, 0.026, 0.026, materials["brass"], 8, 4)


def octagonal_top(mesh, x0, x1, y0, y1, z0, z1, wood, edge):
    def ring(a, b, cut, z):
        return [
            (a + cut, b, z),
            (x1 - cut, b, z),
            (x1, b + cut, z),
            (x1, y1 - cut, z),
            (x1 - cut, y1, z),
            (a + cut, y1, z),
            (a, y1 - cut, z),
            (a, b + cut, z),
        ]

    profiles = (
        ring(x0, y0, 0.07, z0),
        ring(x0 - 0.035, y0 - 0.035, 0.075, z0 + 0.055),
        ring(x0 - 0.012, y0 - 0.012, 0.06, z1 - 0.025),
        ring(x0, y0, 0.055, z1),
    )
    mesh.face(profiles[0][::-1], wood)
    for idx, (lower, upper) in enumerate(zip(profiles, profiles[1:])):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face(
                [lower[i], lower[j], upper[j], upper[i]], edge if idx == 1 else wood
            )
    uv = [((p[1] - y0) / (y1 - y0), (p[0] - x0) / (x1 - x0)) for p in profiles[-1]]
    mesh.face(profiles[-1], wood, uv)


def stand(mesh, materials, x, y, gold_detail=False, ring_z=1.91):
    # White tapered weight, a stained post, and the observed open metal loop.
    mesh.frustum(x, y, 0.0, 0.155, 0.135, 0.37, materials["stand_white"], 12)
    collar_z = ring_z - 0.13
    mesh.frustum(x, y, 0.34, 0.031, 0.024, collar_z - 0.34, materials["stand_wood"], 10)
    mesh.frustum(x, y, collar_z, 0.031, 0.024, 0.10, materials["brass"], 10)
    for side in (-1, 1):
        mesh.segment(
            (x, y, ring_z - 0.047),
            (x + side * 0.157, y, ring_z),
            0.011,
            materials["stand_metal"],
            6,
        )
    mesh.torus(x, y, ring_z, 0.16, 0.011, materials["stand_metal"], 20, 6)
    if gold_detail:
        box(
            mesh,
            (x - 0.10, x + 0.10, y - 0.105, y + 0.105, 1.18, 1.47),
            materials["gold_fixture"],
        )


def book(mesh, materials, x, y, z, width, depth, height, cover, angle=0):
    center = Mesh()
    box(
        center,
        (-width / 2, width / 2, -depth / 2, depth / 2, 0, height),
        materials["paper"],
    )
    box(
        center,
        (
            -width / 2 - 0.009,
            width / 2 + 0.009,
            -depth / 2 - 0.009,
            depth / 2 + 0.009,
            height - 0.018,
            height,
        ),
        cover,
    )
    box(
        center,
        (
            -width / 2 - 0.009,
            width / 2 + 0.009,
            -depth / 2 - 0.009,
            depth / 2 + 0.009,
            0,
            0.012,
        ),
        cover,
    )
    mesh.add(center.transformed(angle, dx=x, dy=y, dz=z))


def picture(mesh, materials, x, y, z, photo):
    half_width, height, thick = 0.19, 0.44, 0.035
    box(
        mesh,
        (x, x + thick, y - half_width, y + half_width, z, z + height),
        materials["frame_ivory"],
    )
    # Inset photograph faces the cabinet's east-facing front.
    panel = Mesh()
    panel.box(
        x + thick - 0.004,
        x + thick + 0.003,
        y - half_width + 0.035,
        y + half_width - 0.035,
        z + 0.045,
        z + height - 0.04,
        materials["frame_ivory"],
    )
    for ps, key, coords in panel.faces:
        if all(abs(q[0] - x - thick - 0.003) < 1e-7 for q in ps):
            key = photo
            coords = [(0, 1), (1, 1), (1, 0), (0, 0)]
        mesh.face(ps, key, coords)


def plant(mesh, materials, x, y, z):
    mesh.frustum(x, y, z, 0.095, 0.074, 0.14, materials["pot"], 10)
    mesh.frustum(x, y, z + 0.137, 0.074, 0.060, 0.025, materials["pot_rim"], 10)
    mesh.ellipsoid(x, y, z + 0.169, 0.060, 0.053, 0.025, materials["soil"], 8, 4)
    for i, (dx, dy, dz, rx, ry, rz) in enumerate(
        (
            (-0.16, 0.00, 0.20, 0.12, 0.055, 0.035),
            (0.14, 0.00, 0.24, 0.12, 0.055, 0.035),
            (0.00, -0.16, 0.27, 0.055, 0.12, 0.035),
            (0.00, 0.15, 0.22, 0.055, 0.12, 0.035),
            (-0.09, -0.08, 0.36, 0.10, 0.055, 0.035),
            (0.09, 0.08, 0.39, 0.10, 0.055, 0.035),
            (0.00, 0.00, 0.48, 0.045, 0.045, 0.065),
        )
    ):
        mesh.segment(
            (x, y, z + 0.18),
            (x + dx * 0.42, y + dy * 0.42, z + dz),
            0.009,
            materials["leaf_stem"],
            6,
        )
        leaf = Mesh()
        leaf.ellipsoid(
            0, 0, 0, rx, ry, rz, materials["leaf_light" if i % 3 == 0 else "leaf"], 8, 4
        )
        mesh.add(leaf.transformed(0, dx=x + dx * 0.70, dy=y + dy * 0.70, dz=z + dz))


def materials_for(images, source_art):
    _, wood_reference = source_art[PANEL_REFERENCE]
    _, desk_reference = source_art["shisan_rpd5_60"]
    _, contents_reference = source_art["shisan_rpd5_62"]
    panel_values = source_art[PANEL_REFERENCE][0]
    return {
        "wood": texture(
            images,
            PREFIX + "sampled_wood",
            wood_reference,
            (48, 5, 78, 27),
            (74, 39, 24),
        ),
        "wood_edge": texture(
            images,
            PREFIX + "sampled_edge",
            wood_reference,
            (31, 79, 52, 98),
            (90, 47, 28),
        ),
        "darkwood": texture(
            images,
            PREFIX + "sampled_darkwood",
            wood_reference,
            (18, 116, 37, 142),
            (52, 25, 15),
        ),
        "panel": opaque_source(images, PREFIX + "source_panel", wood_reference),
        "panel_values": panel_values,
        "paper": texture(
            images,
            PREFIX + "sampled_paper",
            desk_reference,
            (40, 35, 64, 51),
            (210, 208, 191),
        ),
        "photo": texture(
            images,
            PREFIX + "source_photo",
            desk_reference,
            (49, 9, 69, 39),
            (127, 119, 94),
        ),
        "book_tan": texture(
            images,
            PREFIX + "sampled_book_tan",
            contents_reference,
            (41, 13, 73, 35),
            (161, 126, 83),
        ),
        "book_red": texture(
            images,
            PREFIX + "sampled_book_red",
            contents_reference,
            (50, 30, 80, 50),
            (106, 49, 33),
        ),
        "pot": texture(
            images,
            PREFIX + "sampled_pot",
            contents_reference,
            (23, 21, 39, 49),
            (57, 41, 28),
        ),
        "pot_rim": texture(
            images,
            PREFIX + "sampled_pot_rim",
            contents_reference,
            (23, 21, 39, 49),
            (82, 65, 43),
        ),
        "soil": texture(
            images,
            PREFIX + "sampled_soil",
            contents_reference,
            (25, 23, 40, 34),
            (45, 36, 24),
        ),
        "leaf": texture(
            images,
            PREFIX + "sampled_leaf",
            contents_reference,
            (3, 2, 27, 27),
            (28, 51, 27),
        ),
        "leaf_light": texture(
            images,
            PREFIX + "sampled_leaf_light",
            contents_reference,
            (7, 1, 31, 24),
            (52, 76, 35),
        ),
        "leaf_stem": texture(
            images,
            PREFIX + "sampled_leaf_stem",
            contents_reference,
            (12, 3, 30, 30),
            (38, 57, 30),
        ),
        "brass": texture(
            images,
            PREFIX + "sampled_brass",
            desk_reference,
            (21, 27, 37, 47),
            (143, 111, 52),
        ),
        "gold_fixture": texture(
            images,
            PREFIX + "sampled_gold_fixture",
            desk_reference,
            (20, 29, 39, 49),
            (150, 115, 54),
        ),
        "frame_ivory": texture(
            images,
            PREFIX + "sampled_frame",
            desk_reference,
            (43, 1, 75, 30),
            (176, 151, 103),
        ),
        "stand_white": texture(
            images,
            PREFIX + "sampled_stand_white",
            desk_reference,
            (3, 118, 27, 158),
            (221, 220, 203),
        ),
        "stand_wood": texture(
            images,
            PREFIX + "sampled_stand_wood",
            desk_reference,
            (13, 63, 26, 109),
            (95, 51, 30),
        ),
        "stand_metal": texture(
            images,
            PREFIX + "sampled_stand_metal",
            desk_reference,
            (6, 9, 28, 20),
            (130, 132, 121),
        ),
    }


def whole_mesh(images, source_art):
    m = Mesh()
    c = materials_for(images, source_art)
    wood, edge, dark = c["wood"], c["wood_edge"], c["darkwood"]
    # A four-cell walnut carcass with a continuous overhanging, beveled top.
    box(m, (-0.58, 0.255, -0.5, 3.5, 0.105, 0.92), wood)
    octagonal_top(m, -0.63, 0.33, -0.56, 3.56, 0.89, 1.02, wood, edge)
    bar(m, -0.60, 0.28, -0.54, 3.54, 0.08, 0.16, dark)
    bar(m, -0.61, 0.29, -0.53, 3.53, 0.14, 0.20, edge)

    # Divided, recessed carved fronts; the clean middle source supplies the original door relief.
    for gy in range(4):
        relief_door(m, gy, c, c["panel_values"], c["panel"])
        y = gy - 0.465
        m.frustum(0.14, y, 0.0, 0.069, 0.055, 0.16, dark, 8)
        if gy == 3:
            m.frustum(0.14, 3.465, 0.0, 0.069, 0.055, 0.16, dark, 8)
        # Fine vertical stile separates neighboring cabinet doors without a false open seam.
        bar(m, 0.24, 0.31, gy - 0.493, gy - 0.43, 0.18, 0.88, edge)
        bar(m, 0.24, 0.31, gy + 0.43, gy + 0.495, 0.18, 0.88, edge)

    # The source shows a pale writing pad over the two leftmost cabinet cells.
    box(m, (-0.50, 0.08, 2.20, 3.44, 1.015, 1.043), c["paper"])
    bar(m, -0.50, 0.08, 2.20, 2.23, 1.041, 1.052, edge)
    bar(m, -0.50, 0.08, 3.41, 3.44, 1.041, 1.052, edge)
    picture(m, c, -0.23, 3.12, 1.04, c["photo"])

    # Mid-cabinet contents: a small potted plant and three distinct stacked books.
    plant(m, c, -0.23, 1.0, 1.016)
    book(m, c, -0.19, 1.16, 1.016, 0.34, 0.25, 0.045, c["book_red"], -8)
    book(m, c, -0.19, 1.17, 1.058, 0.31, 0.23, 0.045, c["book_tan"], 6)
    book(m, c, -0.18, 1.18, 1.101, 0.28, 0.21, 0.038, c["book_red"], -3)

    # Matching loop-topped floor stands appear at both ends; the left one has the gold fitting.
    stand(m, c, 0.32, 0.03, ring_z=2.03)
    stand(m, c, 0.17, 3.30, gold_detail=True, ring_z=1.68)
    return m, c


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Stars office cabinet requires all four verified source cells")
    whole, _materials = whole_mesh(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    local = whole.transformed(dx=-gx, dy=-gy)
    local_cells = [(0, grid_y - gy) for _, grid_y in GRID]
    section = partition(local, {"SpriteGridPos": "0,0", "_GridCells": local_cells})
    return (
        section,
        "one exclusive section of the four-cell carved walnut cabinet with original top contents and end stands",
    )
