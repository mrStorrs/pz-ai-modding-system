"""Source-shaped yellow Raccoon City vending machine, offline geometry only."""

from PIL import Image, ImageEnhance, ImageOps
from model_geometry import Mesh

NAMES = ("shisan_furniture_1_86", "shisan_furniture_1_94")
PREFIX = "raccoon_vending_machine_"


def swatch(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def rectified(canvas, quad, size):
    # PIL's QUAD order is upper-left, lower-left, lower-right, upper-right.
    return canvas.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in quad for v in p),
        Image.Resampling.BICUBIC,
    )


def textures(images, source_art):
    if PREFIX + "yellow" in images:
        return
    s = Image.new("RGBA", (128, 256))
    v, im = source_art[NAMES[0]]
    s.paste(im, (v[4], v[5]))
    e = Image.new("RGBA", (128, 256))
    v, im = source_art[NAMES[1]]
    e.paste(im, (v[4], v[5]))
    # The larger lower side patch excludes the poster, cables and front hardware.
    patch = rectified(e, [(8, 177), (8, 214), (43, 233), (43, 196)], (48, 48))
    patch = ImageEnhance.Brightness(patch).enhance(1.22)
    patch = (
        patch.convert("RGB")
        .point(
            [min(255, round(i * gain)) for gain in (1.2, 1.35, 1.6) for i in range(256)]
        )
        .convert("RGBA")
    )
    patch = ImageEnhance.Contrast(patch).enhance(0.60)
    finish = Image.new("RGBA", (48, 192))
    for row in range(4):
        finish.paste(patch if row % 2 == 0 else ImageOps.flip(patch), (0, row * 48))
    images[PREFIX + "yellow"] = finish
    images[PREFIX + "roof"] = Image.blend(
        finish, Image.new("RGBA", finish.size, (213, 187, 28, 255)), 0.65
    )
    images[PREFIX + "poster"] = rectified(
        e, [(10, 116), (10, 164), (43, 183), (43, 133)], (100, 150)
    )
    images[PREFIX + "label"] = rectified(
        s, [(25, 188), (25, 201), (48, 212), (48, 200)], (100, 36)
    )
    images[PREFIX + "payment"] = rectified(
        s, [(84, 129), (84, 154), (95, 160), (95, 134)], (32, 70)
    )
    images[PREFIX + "small_label"] = rectified(
        s, [(64, 224), (64, 231), (74, 237), (74, 230)], (48, 28)
    )


def box(m, x0, x1, y0, y1, z0, z1, mat):
    first = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, mat)
    for i in range(first, len(m.faces)):
        p, c, _ = m.faces[i]
        m.faces[i] = (p, c, [(0, 1), (1, 1), (1, 0), (0, 0)])


def front(m, x0, x1, y, z0, z1, mat):
    m.face(
        [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)],
        mat,
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Vending machine requires both original source views")
    textures(images, source_art)
    yellow = PREFIX + "yellow"
    black = swatch(images, "black", (17, 18, 15))
    blue = swatch(images, "blue", (44, 48, 115))
    dark = swatch(images, "inside", (37, 44, 49))
    shelf = swatch(images, "shelf", (118, 130, 152))
    white = swatch(images, "white", (185, 189, 170))
    m = Mesh()
    # Structural carcass closes the rear, roof and sides around recessed front bays.
    box(m, -0.45, 0.45, -0.36, 0.30, 0, 0.16, black)
    box(m, -0.45, 0.45, -0.36, -0.31, 0.12, 1.77, yellow)
    box(m, -0.45, -0.40, -0.31, 0.36, 0.12, 1.77, yellow)
    box(m, 0.40, 0.45, -0.31, 0.36, 0.12, 1.77, yellow)
    box(m, -0.40, 0.40, -0.31, 0.36, 1.70, 1.77, PREFIX + "roof")
    box(m, -0.40, 0.40, -0.31, 0.36, 0.10, 0.16, yellow)
    box(m, -0.40, 0.40, -0.31, 0.36, 0.40, 0.59, yellow)
    box(m, -0.40, -0.34, -0.31, 0.36, 0.59, 1.70, yellow)
    box(m, 0.15, 0.40, -0.31, 0.36, 0.59, 1.70, yellow)
    # A genuinely recessed display holds shelves and individual packs behind grille bars.
    box(m, -0.34, 0.15, -0.06, -0.035, 0.59, 1.70, dark)
    box(m, -0.34, 0.15, -0.035, 0.355, 0.59, 0.62, shelf)
    for z in (0.85, 1.12, 1.39):
        box(m, -0.34, 0.15, -0.035, 0.33, z, z + 0.022, shelf)
    colors = [
        swatch(images, "pack_" + str(i), rgb)
        for i, rgb in enumerate(
            [
                (103, 117, 142),
                (178, 168, 149),
                (69, 93, 123),
                (130, 135, 165),
                (101, 105, 100),
            ]
        )
    ]
    for row, z in enumerate((0.62, 0.872, 1.142, 1.412)):
        for col in range(4):
            x = -0.31 + col * 0.113
            mat = colors[(row * 3 + col) % len(colors)]
            box(m, x, x + 0.078, 0.13, 0.26, z, z + 0.16, mat)
            front(m, x + 0.009, x + 0.069, 0.261, z + 0.04, z + 0.085, white)
    for x in (-0.35, -0.255, -0.16, -0.065, 0.03, 0.125, 0.17):
        box(m, x - 0.008, x + 0.008, 0.365, 0.386, 0.59, 1.70, blue)
    for z in (0.59, 1.70):
        box(m, -0.36, 0.18, 0.362, 0.386, z - 0.008, z + 0.008, blue)
    # Delivery recess has a floor, rear and jambs; its opening remains unobstructed.
    box(m, -0.40, -0.35, -0.31, 0.36, 0.16, 0.40, yellow)
    box(m, 0.06, 0.40, -0.31, 0.36, 0.16, 0.40, yellow)
    box(m, -0.35, 0.06, -0.16, -0.13, 0.16, 0.40, black)
    box(m, -0.35, 0.06, -0.13, 0.36, 0.16, 0.19, black)
    box(m, -0.35, 0.06, -0.13, 0.36, 0.37, 0.40, yellow)
    front(m, -0.34, 0.05, 0.361, 0.43, 0.565, PREFIX + "label")
    front(m, 0.26, 0.39, 0.361, 0.15, 0.23, PREFIX + "small_label")
    # Payment housing, roof puck, reader and hanging cable are separate closed volumes.
    box(m, 0.225, 0.395, 0.36, 0.435, 0.82, 1.28, yellow)
    front(m, 0.245, 0.375, 0.436, 0.85, 1.25, PREFIX + "payment")
    box(m, 0.265, 0.32, 0.437, 0.459, 0.89, 0.98, black)
    for z in (1.12, 1.18):
        box(m, 0.344, 0.367, 0.438, 0.455, z, z + 0.025, white)
    box(m, 0.20, 0.29, 0.361, 0.39, 0.49, 0.56, black)
    m.frustum(-0.18, -0.14, 1.77, 0.115, 0.115, 0.035, black, 16)
    m.frustum(-0.18, -0.14, 1.805, 0.115, 0.10, 0.018, black, 16)
    path = [
        (-0.10, -0.12, 1.79),
        (0.14, -0.10, 1.79),
        (0.35, -0.08, 1.79),
        (0.40, 0.15, 1.79),
        (0.39, 0.35, 1.66),
        (0.37, 0.39, 1.46),
        (0.36, 0.40, 1.31),
    ]
    for a, b in zip(path, path[1:]):
        m.segment(a, b, 0.012, black, 6)
    reader = Mesh()
    box(reader, 0.22, 0.43, 0.37, 0.47, 1.47, 1.57, black)
    m.add(reader)
    box(m, 0.228, 0.25, 0.471, 0.475, 1.49, 1.515, white)
    red = swatch(images, "reader_led", (189, 42, 32))
    box(m, 0.228, 0.266, 0.475, 0.479, 1.478, 1.499, red)
    box(m, 0.236, 0.259, 0.479, 0.481, 1.483, 1.494, white)
    cable = [
        (0.29, 0.43, 1.47),
        (0.33, 0.46, 1.25),
        (0.35, 0.46, 0.70),
        (0.32, 0.46, 0.62),
        (0.27, 0.46, 0.63),
        (0.25, 0.46, 0.74),
        (0.25, 0.45, 0.83),
    ]
    for a, b in zip(cable, cable[1:]):
        m.segment(a, b, 0.009, black, 6)
    # The E reference reveals this side poster; it belongs on the same physical side.
    part = Mesh()
    front(part, -0.26, 0.27, 0.451, 0.70, 1.40, PREFIX + "poster")
    m.add(part.transformed(90))
    if props.get("Facing") == "E":
        m = m.transformed(270)
    return (
        m.transformed(dx=0.08, dy=-0.02),
        "Yellow weathered vending cabinet with recessed stock bay, barred front, delivery opening and cabled payment reader",
    )
