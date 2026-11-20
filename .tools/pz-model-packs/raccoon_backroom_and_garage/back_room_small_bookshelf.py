"""A stocked three-tier rolling book cart built from source-projected parts."""

from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd7_73"
PREFIX = "back_room_small_bookshelf_"
R_FRONT = -0.05
R_BACK = -0.19
Q_LEFT = -0.835
Q_RIGHT = 0.79


def world(q, r, z):
    return ((q + r) * 0.5, (r - q) * 0.5, z)


def source_canvas(source_art):
    values, art = source_art[NAME]
    _, _, _, _, ox, oy, width, height = values
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (ox, oy))
    return canvas


def source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def sampled(images, key, source, rect, fallback, size=(64, 64)):
    if key not in images:
        crop = source.crop(rect).convert("RGBA")
        base = Image.new("RGBA", crop.size, fallback + (255,))
        base.alpha_composite(crop)
        images[key] = base.resize(size, Image.Resampling.BICUBIC)
    return key


def qbox(mesh, q0, q1, r0, r1, z0, z1, side, front=None, top=None):
    a, b, c, d = (
        world(q0, r0, z0),
        world(q1, r0, z0),
        world(q1, r1, z0),
        world(q0, r1, z0),
    )
    e, f, g, h = (
        world(q0, r0, z1),
        world(q1, r0, z1),
        world(q1, r1, z1),
        world(q0, r1, z1),
    )
    faces = [
        ((a, d, c, b), side),
        ((e, f, g, h), top or side),
        ((a, b, f, e), side),
        ((d, h, g, c), front or side),
        ((a, e, h, d), side),
        ((b, c, g, f), side),
    ]
    for points, material in faces:
        if material == front and front is not None:
            uv = [source_uv(point) for point in points]
        else:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        mesh.face(points, material, uv)


def tube(mesh, start, end, radius, material, sides=8):
    before = len(mesh.faces)
    mesh.segment(start, end, radius, material, sides=sides)
    for index in range(before, len(mesh.faces)):
        points, mat, _ = mesh.faces[index]
        if len(points) == 4:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else:
            uv = [(0.5, 0.5) for _ in points]
        mesh.faces[index] = (points, mat, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("verified Back Room Small bookshelf source is required")
    if (
        props.get("Facing") != "S"
        or props.get("CustomName") != "Small bookshelf"
        or props.get("container") != "shelves"
    ):
        raise ValueError("unexpected Small bookshelf metadata")

    source = source_canvas(source_art)
    art = PREFIX + "source_pixel_center_projection"
    if art not in images:
        images[art] = source
    wood_side = sampled(
        images, PREFIX + "wood_grain", source, (28, 135, 42, 142), (77, 44, 24)
    )
    wood_top = sampled(
        images, PREFIX + "wood_top", source, (32, 126, 48, 130), (105, 72, 43)
    )
    wood_dark = sampled(
        images, PREFIX + "wood_dark", source, (22, 151, 36, 158), (56, 33, 20)
    )
    metal = sampled(
        images, PREFIX + "chrome_tube", source, (9, 119, 14, 188), (178, 177, 164)
    )
    rubber = sampled(
        images, PREFIX + "rubber_wheel", source, (58, 212, 70, 222), (30, 29, 27)
    )
    hub = sampled(
        images, PREFIX + "caster_hub", source, (61, 216, 67, 220), (109, 106, 96)
    )
    pages = sampled(
        images, PREFIX + "book_pages", source, (30, 184, 46, 188), (181, 151, 91)
    )
    pale = sampled(
        images, PREFIX + "book_spines", source, (71, 118, 77, 127), (196, 176, 123)
    )
    ochre = sampled(
        images, PREFIX + "ochre_books", source, (84, 183, 91, 189), (164, 112, 49)
    )
    red = sampled(
        images, PREFIX + "red_folder", source, (65, 153, 87, 159), (143, 65, 37)
    )

    mesh = Mesh()

    # Three open-front shelves with real thickness and a sampled upper finish.
    decks = ((1.063, 1.191), (0.630, 0.783), (0.273, 0.413))
    for bottom, top in decks:
        qbox(mesh, -0.76, 0.76, R_BACK, R_FRONT, bottom, top, wood_side, art, wood_top)

    # Narrow wood cheek blocks tie the shelf ends together without closing the bays.
    qbox(
        mesh,
        -0.823,
        -0.735,
        R_BACK + 0.008,
        R_FRONT - 0.008,
        0.29,
        1.18,
        wood_dark,
        wood_dark,
        wood_dark,
    )
    qbox(
        mesh,
        0.69,
        0.807,
        R_BACK + 0.008,
        R_FRONT - 0.008,
        0.29,
        1.18,
        wood_dark,
        wood_dark,
        wood_dark,
    )

    # Continuous rounded steel uprights at the four corners of the cart frame.
    for q in (Q_LEFT, Q_RIGHT):
        tube(mesh, world(q, R_BACK, 0.055), world(q, R_BACK, 1.377), 0.020, metal, 8)
        tube(mesh, world(q, R_FRONT, 0.055), world(q, R_FRONT, 1.434), 0.020, metal, 8)
    for q in (Q_LEFT, Q_RIGHT):
        tube(mesh, world(q, R_BACK, 1.363), world(q, R_FRONT, 1.420), 0.014, metal, 8)
        tube(
            mesh,
            world(q, R_BACK + 0.004, 0.083),
            world(q, R_FRONT - 0.004, 0.083),
            0.018,
            metal,
            8,
        )
    for r in (R_BACK, R_FRONT):
        tube(
            mesh,
            world(Q_LEFT - 0.003, r, 0.086),
            world(Q_RIGHT + 0.003, r, 0.086),
            0.018,
            metal,
            8,
        )

    # The image shows three distinct grounded caster positions: one at either end
    # of the rear base and one larger wheel centered below the front crossbar.
    casters = (
        (-0.68, R_BACK, 0.060, 0.054),
        (0.67, R_BACK, 0.060, 0.054),
        (0.0, R_FRONT, 0.080, 0.064),
    )
    for q, r, radius, axle in casters:
        x, y, _ = world(q, r, radius)
        mesh.box(x - 0.027, x + 0.027, y - 0.027, y + 0.027, 0, 0.022, rubber)
        a, b = world(q, r - axle / 2, radius), world(q, r + axle / 2, radius)
        tube(mesh, a, b, radius, rubber, 12)
        tube(
            mesh,
            world(q, r - axle / 2 - 0.004, radius),
            world(q, r - axle / 2 + 0.004, radius),
            radius * 0.27,
            hub,
            8,
        )
        tube(
            mesh,
            world(q, r + axle / 2 - 0.004, radius),
            world(q, r + axle / 2 + 0.004, radius),
            radius * 0.27,
            hub,
            8,
        )
        tube(mesh, world(q, r, radius * 1.6), world(q, r, 0.082), 0.012, metal, 6)

    # Top tier: a small upright volume on the left and the source-visible cream row.
    for q0, q1, height in (
        (-0.54, -0.44, 0.040),
        (-0.45, -0.34, 0.078),
        (-0.35, -0.23, 0.118),
    ):
        qbox(
            mesh,
            q0,
            q1,
            R_BACK + 0.06,
            R_FRONT - 0.025,
            1.187,
            1.191 + height,
            ochre,
            art,
            pale,
        )
    qbox(
        mesh,
        -0.22,
        -0.10,
        R_BACK + 0.025,
        R_FRONT - 0.025,
        1.187,
        1.285,
        ochre,
        art,
        pale,
    )
    top_start, book_width, gap = -0.07, 0.067, 0.006
    heights = (
        0.145,
        0.153,
        0.142,
        0.156,
        0.149,
        0.156,
        0.151,
        0.148,
        0.154,
        0.146,
        0.151,
    )
    for index, height in enumerate(heights):
        q0 = top_start + index * (book_width + gap)
        qbox(
            mesh,
            q0,
            q0 + book_width,
            R_BACK + 0.075,
            R_FRONT - 0.018,
            1.187,
            1.191 + height - 0.04,
            pale,
            art,
            pages if index % 3 else ochre,
        )

    # Middle bay: low horizontal volumes, a short upright stack, and a red file.
    for index, (q0, width, height) in enumerate(
        ((-0.75, 0.148, 0.14), (-0.598, 0.166, 0.138), (-0.428, 0.173, 0.136))
    ):
        qbox(
            mesh,
            q0,
            q0 + width,
            R_BACK + 0.03,
            R_FRONT - 0.02,
            0.779,
            0.783 + height,
            pages if index % 2 == 0 else pale,
            art,
            pale,
        )
    for index, q0 in enumerate((-0.25, -0.18, -0.11)):
        qbox(
            mesh,
            q0,
            q0 + 0.065,
            R_BACK + 0.025,
            R_FRONT - 0.02,
            0.779,
            0.98 - index * 0.012,
            ochre if index != 1 else pale,
            art,
            pale,
        )
    qbox(
        mesh,
        0.02,
        0.38,
        R_BACK + 0.035,
        R_FRONT - 0.016,
        0.779,
        0.82,
        pages,
        art,
        pages,
    )
    qbox(mesh, 0.05, 0.35, R_BACK + 0.03, R_FRONT - 0.018, 0.815, 0.85, red, art, red)

    # Lower bay: a continuous row of individually supported warm-colored spines.
    lower_books = ((-0.75, -0.50, 0.09), (-0.496, -0.29, 0.09), (-0.286, -0.04, 0.09))
    for index, (q0, q1, height) in enumerate(lower_books):
        qbox(
            mesh,
            q0,
            q1,
            R_BACK + 0.06,
            R_FRONT - 0.018,
            0.408,
            0.413 + height,
            pages,
            art,
            pale,
        )
    right_start, right_width, right_gap = -0.02, 0.091, 0.008
    right_heights = (0.115, 0.12, 0.12, 0.115, 0.12, 0.115, 0.11)
    for index, height in enumerate(right_heights):
        q0 = right_start + index * (right_width + right_gap)
        qbox(
            mesh,
            q0,
            q0 + right_width,
            R_BACK + 0.06,
            R_FRONT - 0.018,
            0.408,
            0.413 + height,
            ochre,
            art,
            pale,
        )

    return (
        mesh,
        "three-tier open-front rolling bookshelf with sampled wood shelves, cream/ochre book rows, middle-bay red file, chrome corner frame and grounded casters",
    )
