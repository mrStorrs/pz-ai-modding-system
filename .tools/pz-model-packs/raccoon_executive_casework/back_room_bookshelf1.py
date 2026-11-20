"""Finite, source-shaped one-cell back-room bookshelf modules."""

import math

from PIL import Image

from model_geometry import Mesh

NAMES = {"shisan_rpd7_62", "shisan_rpd7_63"}
PREFIX = "back_room_bookshelf1_"
K = 78.383666
VARIANTS = {
    "shisan_rpd7_62": (0.9184, 0.451, 0.831, -0.0285625, -0.4325625),
    "shisan_rpd7_63": (0.9735, 0.4781, 0.84, -0.04725, -0.39825),
}


def _material(images, key, rgb):
    full = PREFIX + key
    if full not in images:
        images[full] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return full


def _source(images, name, source_art):
    key = PREFIX + "source_" + name
    if key not in images:
        values, art = source_art[name]
        pixels = [p[:3] for p in art.getdata() if p[3] > 200]
        wood = sorted(pixels, key=lambda p: sum(p))[max(0, len(pixels) // 6)]
        image = Image.new("RGBA", (128, 256), wood + (255,))
        image.alpha_composite(art, (values[4], values[5]))
        images[key] = image
    return key


def _texture_front_faces(
    mesh, material, scale_x, scale_y, height_scale, anchor_x, anchor_y, backboard_front
):
    for index, (points, old_material, old_uv) in enumerate(mesh.faces):
        a, b, c = points[:3]
        ab = tuple(b[j] - a[j] for j in range(3))
        ac = tuple(c[j] - a[j] for j in range(3))
        normal_y = ab[2] * ac[0] - ab[0] * ac[2]
        if normal_y <= 1e-9:
            continue
        uv = []
        for x, y, z in points:
            x = scale_x * x + anchor_x
            y = scale_y * (0.097 if index == backboard_front else y) + anchor_y
            z *= height_scale
            sx = 64 + 64 * (x + y)
            sy = 224 + 32 * (y - x) - K * z
            uv.append(
                (
                    max(0.5, min(126.5, sx - 0.5)) / 127,
                    max(0.5, min(254.5, sy - 0.5)) / 255,
                )
            )
        mesh.faces[index] = (points, material, uv)


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _book(mesh, x, y, z, width, height, color):
    _box(mesh, x, x + width, y - 0.012, y + 0.012, z, z + height, color)


def _leaning_book(mesh, x, y, z, width, height, lean, color):
    depth = 0.024
    p = [
        (x, y, z),
        (x + width, y, z),
        (x + width + lean, y, z + height),
        (x + lean, y, z + height),
        (x, y + depth, z),
        (x + width, y + depth, z),
        (x + width + lean, y + depth, z + height),
        (x + lean, y + depth, z + height),
    ]
    for face in (
        (p[0], p[4], p[5], p[1]),
        (p[3], p[2], p[6], p[7]),
        (p[0], p[3], p[7], p[4]),
        (p[1], p[5], p[6], p[2]),
        (p[0], p[1], p[2], p[3]),
        (p[4], p[7], p[6], p[5]),
    ):
        mesh.face(face, color)


def _arch(mesh, y, center_z, radius, material):
    n = 10
    arc = [
        (
            radius * math.cos(i * math.pi / n),
            y,
            center_z + radius * math.sin(i * math.pi / n),
        )
        for i in range(n + 1)
    ]
    for a, b in zip(arc, arc[1:]):
        mesh.segment(a, b, 0.022, material, 8)
    mesh.segment(
        (-radius, y + 0.003, 1.796),
        (-radius, y + 0.003, center_z + 0.008),
        0.022,
        material,
        8,
    )
    mesh.segment(
        (radius, y + 0.003, 1.796),
        (radius, y + 0.003, center_z + 0.008),
        0.022,
        material,
        8,
    )


def _books_row(mesh, x0, x1, y, z, count, height, palette):
    gap = 0.009
    width = (x1 - x0 - gap * (count - 1)) / count
    for i in range(count):
        h = height * (0.78 + (i * 7 % 5) * 0.055)
        color, _spine = palette[i % len(palette)]
        _book(mesh, x0 + i * (width + gap), y, z, width, h, color)


def _contents(mesh, name, mats):
    brown, gold, russet, red, paper, black, cream, sage = mats
    x0, x1 = -0.285, 0.285
    front = 0.047
    if name.endswith("62"):
        _books_row(
            mesh,
            x0,
            0.06,
            front,
            1.797,
            6,
            0.24,
            [(brown, gold), (russet, paper), (brown, cream), (black, gold)],
        )
        # Two small ceramic vessels among the rare objects on the upper shelf.
        mesh.frustum(-0.055, front - 0.012, 1.797, 0.058, 0.043, 0.20, cream, 10)
        mesh.frustum(0.105, front - 0.010, 1.797, 0.047, 0.036, 0.18, sage, 10)
        mesh.frustum(-0.055, front - 0.012, 2.001, 0.043, 0.050, 0.025, cream, 10)
        mesh.frustum(0.105, front - 0.010, 1.975, 0.037, 0.043, 0.023, sage, 10)
        _books_row(
            mesh,
            x0,
            x1,
            front,
            1.446,
            7,
            0.23,
            [(gold, brown), (red, russet), (brown, gold), (russet, paper)],
        )
        _books_row(
            mesh,
            x0,
            -0.02,
            front,
            1.076,
            5,
            0.14,
            [(paper, brown), (russet, gold), (brown, cream)],
        )
        _books_row(
            mesh,
            -0.01,
            x1,
            front,
            1.076,
            3,
            0.20,
            [(brown, sage), (black, gold), (brown, cream)],
        )
    else:
        _books_row(
            mesh,
            x0,
            x1,
            front,
            1.797,
            7,
            0.19,
            [(sage, black), (brown, gold), (gold, brown), (red, cream)],
        )
        _books_row(
            mesh,
            x0,
            x1,
            front,
            1.445,
            7,
            0.24,
            [(gold, brown), (russet, cream), (brown, gold), (black, sage)],
        )
        # The source has a pale squat object left of two leaning red books.
        mesh.ellipsoid(-0.21, front - 0.012, 1.135, 0.07, 0.035, 0.055, cream, 10, 4)
        mesh.ellipsoid(-0.08, front - 0.014, 1.113, 0.058, 0.03, 0.04, sage, 10, 4)
        _leaning_book(mesh, 0.075, front, 1.076, 0.092, 0.26, -0.040, red)
        _leaning_book(mesh, 0.178, front, 1.076, 0.085, 0.23, 0.035, russet)
        _book(mesh, 0.285, front, 1.076, 0.075, 0.17, gold)
        _books_row(
            mesh,
            x0,
            x1,
            front,
            0.715,
            7,
            0.22,
            [(sage, black), (brown, gold), (gold, brown), (russet, cream)],
        )


def _module(name, images, source_art):
    source = _source(images, name, source_art)
    scale_x, scale_y, height_scale, anchor_x, anchor_y = VARIANTS[name]
    wood = _material(images, "walnut", (67, 38, 19))
    edge = _material(images, "dark_walnut", (42, 24, 14))
    mid = _material(images, "walnut_edge", (91, 54, 26))
    basket = _material(images, "basket_dark", (28, 27, 20))
    mesh = Mesh()

    # A closed carcass behind the actual, open-front shelf bays.
    backboard_start = len(mesh.faces)
    _box(mesh, -0.405, 0.405, -0.120, -0.057, 0.14, 2.285, wood)
    backboard_front = backboard_start + 3
    # Full-height side stiles, with the narrow source-visible outer bevels.
    for x in (-0.405, 0.365):
        _box(mesh, x, x + 0.040, -0.075, 0.095, 0.105, 2.340, edge)
        _box(mesh, x + 0.010, x + 0.029, 0.092, 0.103, 0.16, 2.22, mid)

    # Continuous foot plinth and top cornice touch the floor and close the carcass.
    _box(mesh, -0.435, 0.435, -0.150, 0.125, 0.0, 0.115, edge)
    _box(mesh, -0.425, 0.425, -0.140, 0.112, 0.112, 0.168, mid)
    _box(mesh, -0.445, 0.445, -0.155, 0.130, 2.279, 2.340, edge)
    _box(mesh, -0.455, 0.455, -0.165, 0.140, 2.333, 2.395, mid)
    _box(mesh, -0.420, 0.420, -0.135, 0.110, 2.389, 2.425, edge)

    # Four real supported shelf boards create open upper bays and a low mesh bay.
    shelf_levels = (0.72, 1.08, 1.45, 1.80)
    for z in shelf_levels:
        _box(mesh, -0.370, 0.370, -0.064, 0.103, z - 0.035, z, edge)
        _box(mesh, -0.355, 0.355, 0.099, 0.115, z - 0.025, z - 0.008, mid)

    # Lower two raised cupboard leaves are real solids; their frame/inset is layered.
    for a, b in ((-0.350, -0.014), (0.014, 0.350)):
        _box(mesh, a, b, 0.091, 0.132, 0.158, 0.675, wood)
        # inset panel, four-sided frame and raised center field
        _box(mesh, a + 0.045, b - 0.045, 0.128, 0.145, 0.235, 0.605, mid)
        _box(mesh, a + 0.060, b - 0.060, 0.141, 0.148, 0.255, 0.585, wood)
    # Narrow meeting stile and small brass pulls.
    _box(mesh, -0.018, 0.018, 0.092, 0.140, 0.150, 0.700, edge)
    for x in (-0.045, 0.045):
        _box(
            mesh,
            x - 0.010,
            x + 0.010,
            0.129,
            0.165,
            0.415,
            0.445,
            _material(images, "aged_brass", (128, 97, 47)),
        )

    # The bottom open bay has real side support and repeated rods, not a dark painted cutout.
    _box(mesh, -0.355, 0.355, -0.055, 0.095, 0.705, 0.735, edge)
    for i in range(19):
        x = -0.337 + i * 0.0375
        _box(mesh, x, x + 0.007, 0.098, 0.119, 0.716, 0.960, basket)
    for z in (0.75, 0.945):
        _box(mesh, -0.355, 0.355, 0.096, 0.117, z, z + 0.008, basket)

    # Continuous shallow arch trim frames the topmost opening, as in both source sprites.
    _arch(mesh, 0.093, 2.040, 0.235, mid)
    # Closely spaced cross bars make the lower compartment a real mesh grille.
    for i in range(1, 6):
        z = 0.735 + i * 0.033
        _box(mesh, -0.355, 0.355, 0.111, 0.124, z, z + 0.006, basket)

    colors = [
        _material(images, "book_brown", (77, 45, 25)),
        _material(images, "book_gold", (142, 103, 43)),
        _material(images, "book_russet", (112, 57, 26)),
        _material(images, "book_red", (124, 39, 25)),
        _material(images, "book_paper", (165, 143, 100)),
        _material(images, "book_black", (39, 37, 29)),
        _material(images, "book_cream", (185, 164, 121)),
        _material(images, "book_sage", (87, 91, 54)),
    ]
    _contents(mesh, name, colors)

    _texture_front_faces(
        mesh,
        source,
        scale_x,
        scale_y,
        height_scale,
        anchor_x,
        anchor_y,
        backboard_front,
    )

    # Preserve the actual source-facing image colors on the front door fields.
    gx, gy = (0, 1) if name.endswith("62") else (0, 0)
    # In canonical space the cell shift for E is (-gy, gx); source-projection UVs use the shared whole origin.
    # The source texture is only assigned to backing; door wood remains actual opaque material.
    transformed = Mesh()
    for points, material, uv in mesh.faces:
        transformed.face(
            [
                (scale_x * x + anchor_x, scale_y * y + anchor_y, height_scale * z)
                for x, y, z in points
            ],
            material,
            uv,
        )
    return (
        transformed.transformed(270),
        "One-cell floor-supported walnut bookshelf with open backed bays, four bearing shelves, two paneled cupboard leaves, bottom grille and source-specific solid book/object contents; source pixels sampled onto actual front faces",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "Both original bookshelf variants are required for sampled finishes"
        )
    mesh, description = _module(name, images, source_art)
    return mesh, description
