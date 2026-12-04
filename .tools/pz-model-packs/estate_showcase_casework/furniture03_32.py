"""Source-shaped corrugated Miku MB-LT counter and stocked display bay."""

import random

from PIL import Image

from model_geometry import Mesh

PREFIX = "estate_furniture03_32_"


def material(images, key, rgb, grain=2):
    name = PREFIX + key
    if name not in images:
        image = Image.new("RGBA", (32, 32))
        rng = random.Random(name)
        for y in range(image.height):
            for x in range(image.width):
                change = rng.randrange(-grain, grain + 1)
                image.putpixel(
                    (x, y),
                    tuple(max(0, min(255, value + change)) for value in rgb) + (255,),
                )
        images[name] = image
    return name


def prism_xz(mesh, outline, y0, y1, front, side=None):
    side = side or front
    back = [(x, y0, z) for x, z in outline]
    face = [(x, y1, z) for x, z in outline]
    mesh.face(back, front)
    mesh.face(face[::-1], front)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([back[i], face[i], face[j], back[j]], side)


def faced_box(mesh, x0, x1, y0, y1, z0, z1, front, edge, top=None):
    top = top or edge
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    mesh.face((a, d, c, b), edge)
    mesh.face((e, f, g, h), top)
    mesh.face((a, b, f, e), edge)
    mesh.face((d, h, g, c), front)
    mesh.face((a, e, h, d), edge)
    mesh.face((b, c, g, f), edge)


def build_counter(images, reverse_stock=False):
    mesh = Mesh()
    black = material(images, "paint_black", (41, 39, 37), 3)
    roof_black = material(images, "roof_black", (55, 53, 51), 2)
    rib_side_dark = material(images, "rib_side_dark", (64, 62, 59), 2)
    rib_side_light = material(images, "rib_side_highlight", (174, 168, 162), 2)
    rib_top_dark = material(images, "rib_top_dark", (50, 49, 47), 2)
    rib_top_light = material(images, "rib_top_highlight", (145, 140, 136), 2)
    cream = material(images, "rear_cream", (252, 246, 238), 2)
    teal = material(images, "rear_teal", (60, 190, 184), 2)
    bolt = material(images, "fastener", (36, 34, 33), 1)
    fascia = material(images, "fascia", (174, 168, 162), 2)
    slot = material(images, "slot", (35, 34, 32), 1)
    shelf = material(images, "display_shelf", (92, 43, 43), 2)
    maroon = material(images, "binder_red", (117, 39, 54), 2)
    tan = material(images, "book_tan", (165, 112, 75), 3)
    blue = material(images, "book_teal", (38, 96, 94), 2)
    paper = material(images, "pages", (174, 168, 162), 2)
    pale = material(images, "label_pale", (202, 194, 184), 2)
    binder_edge = material(images, "binder_edge", (75, 42, 43), 2)
    book_edge = material(images, "book_edge", (116, 82, 64), 2)
    device_edge = material(images, "device_edge", (60, 79, 78), 2)
    stock = Mesh()

    # One compact floor-standing carcass; its upper front is genuinely open.
    x0, x1 = -0.36, 0.36
    y0, y1 = -0.34, 0.34
    zbase, zfascia, zbay, zroof = 0.0, 0.16, 0.22, 0.62
    join = 0.0
    inner_x0, inner_x1 = x0 + 0.06 - join, x1 - 0.06 + join
    for x in (x0, x1 - 0.038):
        mesh.box(x, x + 0.038, y0, y1, 0, 0.075, black)
    mesh.box(x0, x1, y0, y1, 0.075, 0.095, black)
    mesh.box(x0, x0 + 0.06, y0, y1, 0.095, zroof - 0.044, black)
    mesh.box(x1 - 0.06, x1, y0, y1, 0.095, zroof - 0.044, black)
    mesh.box(inner_x0, inner_x1, y0, y0 + 0.045 + join, 0.095, zroof - 0.044, black)
    mesh.box(inner_x0, inner_x1, y1 - 0.045 - join, y1, 0.095, zfascia, black)
    mesh.box(
        inner_x0,
        inner_x1,
        y0 + 0.045 - join,
        y1 - 0.045 + join,
        zbase + 0.095,
        zbay,
        black,
    )
    mesh.box(x0, x1, y0, y1, zroof - 0.044, zroof, roof_black)

    # The lower white drawer/fascia and its long black recessed pull.
    mesh.box(x0 + 0.055, x1 - 0.055, y1, y1 + 0.018, zbase + 0.09, zfascia, fascia)
    mesh.box(-0.18, 0.18, y1 + 0.019, y1 + 0.025, 0.112, 0.126, slot)
    mesh.box(-0.205, -0.18, y1 + 0.018, y1 + 0.024, 0.108, 0.130, slot)
    mesh.box(0.18, 0.205, y1 + 0.018, y1 + 0.024, 0.108, 0.130, slot)

    # Open, supported display bay with one real shelf and a dark inner back.
    mesh.box(-0.29, 0.29, y0 + 0.045, y0 + 0.065, zbay, zroof - 0.045, black)
    mesh.box(-0.29, 0.29, y0 + 0.055, y1 - 0.045, zbay, zbay + 0.025, shelf)
    # The source shows a small set of upright books or packaged stock, resting
    # on the shelf. Their hidden backs stay restrained and fully opaque.
    prism_xz(
        stock,
        [(-0.245, 0.245), (-0.195, 0.245), (-0.195, 0.515), (-0.245, 0.515)],
        0.185,
        0.315,
        maroon,
        binder_edge,
    )
    prism_xz(
        stock,
        [(-0.190, 0.245), (-0.135, 0.245), (-0.135, 0.500), (-0.190, 0.500)],
        0.175,
        0.310,
        maroon,
        binder_edge,
    )
    prism_xz(
        stock,
        [(-0.110, 0.245), (0.005, 0.245), (0.022, 0.485), (-0.095, 0.515)],
        0.170,
        0.290,
        tan,
        book_edge,
    )
    # A thick teal/gray magazine stack or small counter device is distinct
    # from the tan upright volume and remains supported by the same shelf.
    faced_box(stock, 0.030, 0.245, 0.175, 0.302, 0.245, 0.435, paper, device_edge, pale)
    stock.box(0.130, 0.178, 0.303, 0.312, 0.300, 0.392, blue)
    stock.box(0.030, 0.245, 0.303, 0.309, 0.385, 0.430, pale)
    stock.box(0.030, 0.245, 0.175, 0.302, 0.434, 0.452, pale)
    stock.box(0.030, 0.245, 0.302, 0.308, 0.307, 0.326, paper)
    stock.box(0.030, 0.245, 0.302, 0.308, 0.265, 0.284, pale)
    stock.box(0.030, 0.245, 0.170, 0.180, 0.245, 0.260, maroon)
    if reverse_stock:
        for points, key, uv in stock.faces:
            mesh.face(
                [
                    (-x * 1.10, y - 0.055, 0.245 + (z - 0.245) * 0.90)
                    for x, y, z in points[::-1]
                ],
                key,
                uv[::-1],
            )
    else:
        for points, key, uv in stock.faces:
            mesh.face(
                [
                    (x * 1.10, y - 0.055, 0.245 + (z - 0.245) * 0.90)
                    for x, y, z in points
                ],
                key,
                uv,
            )

    # Corrugated sides: raised continuous vertical ribs, not a painted plane.
    for i in range(13):
        y = -0.30 + i * 0.05
        mesh.box(
            x0 - 0.011,
            x0,
            y - 0.008,
            y + 0.008,
            0.13,
            0.38,
            rib_side_light,
        )
        mesh.box(
            x1,
            x1 + 0.011,
            y - 0.008,
            y + 0.008,
            0.13,
            0.38,
            rib_side_light,
        )

    for x in (x0 - 0.011, x1 - 0.001):
        for z in (0.41, 0.476, 0.542, 0.601):
            mesh.box(
                x, x + 0.012, y0 + 0.01, y1 - 0.01, z - 0.005, z + 0.005, rib_side_light
            )

    # Repeated shallow ridges follow the long direction across the top panel.
    for i in range(12):
        x = -0.325 + i * 0.059
        mesh.box(
            x - 0.007,
            x + 0.007,
            -0.327,
            0.327,
            zroof,
            zroof + 0.012,
            rib_top_light,
        )

    # Opposite face is the source's pale inset service panel with a teal frame
    # and four dark corner fixings. All pieces touch the rear wall.
    rear_y = y0 + 0.002
    panel_x0, panel_x1 = -0.285, 0.285
    panel_z0, panel_z1 = 0.205, 0.525
    mesh.box(panel_x0, panel_x1, rear_y - 0.009, rear_y, panel_z0, panel_z1, cream)
    mesh.box(
        panel_x0 - 0.025,
        panel_x1 + 0.025,
        rear_y - 0.018,
        rear_y - 0.002,
        panel_z0 - 0.022,
        panel_z0 + 0.006,
        teal,
    )
    mesh.box(
        panel_x0 - 0.025,
        panel_x1 + 0.025,
        rear_y - 0.018,
        rear_y - 0.002,
        panel_z1 - 0.006,
        panel_z1 + 0.022,
        teal,
    )
    mesh.box(
        panel_x0 - 0.025,
        panel_x0 + 0.006,
        rear_y - 0.018,
        rear_y - 0.002,
        panel_z0,
        panel_z1,
        teal,
    )
    mesh.box(
        panel_x1 - 0.006,
        panel_x1 + 0.025,
        rear_y - 0.018,
        rear_y - 0.002,
        panel_z0,
        panel_z1,
        teal,
    )
    for x in (panel_x0 + 0.018, panel_x1 - 0.018):
        for z in (panel_z0 + 0.022, panel_z1 - 0.022):
            mesh.box(
                x - 0.009,
                x + 0.009,
                rear_y - 0.019,
                rear_y - 0.004,
                z - 0.009,
                z + 0.009,
                bolt,
            )

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {
        f"robin_furniture03_{i}" for i in range(32, 36)
    }:
        return None
    base = build_counter(images, reverse_stock=(name == "robin_furniture03_32"))
    reference = source_art["robin_furniture03_33"][1]
    for key, box in {
        "paint_black": (56, 83, 60, 88),
        "fascia": (39, 66, 42, 68),
        "binder_red": (11, 32, 14, 40),
        "book_tan": (24, 38, 28, 41),
        "pages": (42, 46, 47, 49),
        "book_teal": (31, 45, 34, 47),
        "display_shelf": (40, 57, 44, 59),
        "rib_side_highlight": (75, 58, 76, 63),
        "rib_top_highlight": (36, 15, 37, 16),
    }.items():
        patch = reference.crop(box)
        if patch.getchannel("A").getextrema()[0] == 255:
            images[PREFIX + key] = patch
    mesh = Mesh()
    for points, key, uv in base.faces:
        mesh.face(
            [(x * 1.15, y * 0.697, z * (48 / 78.383666) / 0.632) for x, y, z in points],
            key,
            uv,
        )
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    mesh = mesh.transformed(rotation)
    # Pixel-center fit from the opaque source bounds. The four authored views
    # carry different local tile anchors, which are retained in model space.
    anchors = {
        "robin_furniture03_32": (-0.1953125, -0.0234375),
        "robin_furniture03_33": (-0.0390625, -0.1796875),
        "robin_furniture03_34": (0.1171875, -0.0234375),
        "robin_furniture03_35": (-0.0390625, 0.1328125),
    }
    dx, dy = anchors[name]
    mesh = mesh.transformed(dx=dx, dy=dy)
    return (
        mesh,
        "Corrugated black counter with open stocked display, supported shelf, lower pull fascia and opposite pale teal-framed service panel.",
    )
