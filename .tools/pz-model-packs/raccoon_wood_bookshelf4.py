"""Light oak glazed two-door bookcase with source-observed asymmetric contents."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_the_ring import fit_reference

NAMES = {"shisan_furniture_5_20", "shisan_furniture_5_21"}
PREFIX = "wood_bookshelf4_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb, alpha=255):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return key


def project(p, values):
    x, y, z = p
    x += 0.008
    y -= 0.258
    return 64 * (x - y) + 64 - values[4], 224 + 32 * (x + y) - 78.383666 * z - values[5]


def finish(pixels, values, points, size):
    coords = [project(p, values) for p in points]
    out = pixels.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in coords for v in p),
        Image.Resampling.BICUBIC,
    ).convert("RGBA")
    if out.getchannel("A").getextrema()[0] < 240:
        raise ValueError("wood finish crossed source silhouette")
    out.putalpha(255)
    return out


def finish_uv(m, start, key, topkey=None):
    for i in range(start, len(m.faces)):
        ps, k, _ = m.faces[i]
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        normal = max(range(3), key=lambda j: abs(n[j]))
        if normal == 2:
            uv = [((x + 0.475) / 0.95, (y + 0.215) / 0.43) for x, y, z in ps]
            k = topkey or k
        elif normal == 1:
            uv = [((x + 0.475) / 0.95, 1 - z / 1.72) for x, y, z in ps]
        else:
            uv = [((0.215 - y) / 0.43, 1 - z / 1.72) for x, y, z in ps]
        m.faces[i] = (ps, k, uv)


def box(m, x0, x1, y0, y1, z0, z1, key, topkey=None):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    finish_uv(m, start, key, topkey)


def carcase(m, wood, top, shelf):
    def ring(x0, x1, z0, z1, r):
        return [
            (x0 + r, z0),
            (x1 - r, z0),
            (x1, z0 + r),
            (x1, z1 - r),
            (x1 - r, z1),
            (x0 + r, z1),
            (x0, z1 - r),
            (x0, z0 + r),
        ]

    outer = ring(-0.475, 0.475, 0.080, 1.720, 0.016)
    inner = ring(-0.435, 0.435, 0.133, 1.675, 0.004)
    start = len(m.faces)
    for i in range(8):
        j = (i + 1) % 8
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        rear = lambda q: (q[0], -0.215, q[1])
        front = lambda q: (q[0], 0.215, q[1])
        m.face([front(a), front(c), front(d), front(b)], wood)
        m.face([rear(a), rear(b), rear(d), rear(c)], wood)
        m.face([rear(a), front(a), front(b), rear(b)], top if i in (0, 4) else wood)
        m.face([rear(c), rear(d), front(d), front(c)], shelf if i == 0 else wood)
    finish_uv(m, start, wood)


def plainbox(m, x0, x1, y0, y1, z0, z1, key):
    i = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    m.faces[i:] = [(ps, mat, UV) for ps, mat, _ in m.faces[i:]]


def book(m, x, y, z, w, h, key, pages, lean=0):
    part = Mesh()
    plainbox(part, -w / 2, -w / 2 + 0.004, -0.073, 0.073, 0, h, key)
    plainbox(part, w / 2 - 0.004, w / 2, -0.073, 0.073, 0, h, key)
    plainbox(
        part, -w / 2 + 0.004, w / 2 - 0.004, -0.068, 0.068, 0.006, h - 0.006, pages
    )
    plainbox(part, -w / 2, w / 2, 0.069, 0.076, 0, h, key)
    plainbox(
        part, -w * 0.29, w * 0.29, 0.076, 0.077, 0.055, min(h - 0.025, 0.130), pages
    )
    part.faces = [
        ([(a + lean * c + x, b + y, c + z) for a, b, c in ps], k, uv)
        for ps, k, uv in part.faces
    ]
    m.add(part)


def flatbook(m, x, y, z, w, d, key, pages, turn=0):
    part = Mesh()
    plainbox(part, -w / 2, w / 2, -d / 2, d / 2, 0, 0.004, key)
    plainbox(part, -w / 2, w / 2, -d / 2, d / 2, 0.018, 0.022, key)
    plainbox(
        part,
        -w / 2 + 0.004,
        w / 2 - 0.004,
        -d / 2 + 0.002,
        d / 2 - 0.002,
        0.004,
        0.018,
        pages,
    )
    m.add(part.transformed(turn, dx=x, dy=y, dz=z))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Glazed bookcase requires original source finish")
    wood = PREFIX + "oak"
    top = PREFIX + "oak_top"
    inside = PREFIX + "interior"
    if wood not in images:
        sample_values, sample_image = (
            source_art["shisan_furniture_5_20"]
            if source_art and "shisan_furniture_5_20" in source_art
            else (values, image)
        )
        images[wood] = finish(
            sample_image,
            sample_values,
            [
                (0.455, 0.175, 1.665),
                (0.455, 0.175, 0.240),
                (0.455, -0.175, 0.240),
                (0.455, -0.175, 1.665),
            ],
            (64, 128),
        )
        images[top] = finish(
            sample_image,
            sample_values,
            [
                (-0.42, -0.17, 1.70),
                (-0.42, 0.17, 1.70),
                (0.42, 0.17, 1.70),
                (0.42, -0.17, 1.70),
            ],
            (64, 32),
        )
        images[inside] = Image.blend(
            images[wood], Image.new("RGBA", images[wood].size, (55, 44, 30, 255)), 0.46
        )
    shelf = PREFIX + "shelf_finish"
    if shelf not in images:
        sv, si = source_art["shisan_furniture_5_20"]
        images[shelf] = finish(
            si,
            sv,
            [
                (-0.40, -0.10, 1.437),
                (-0.40, 0.14, 1.437),
                (-0.05, 0.14, 1.437),
                (-0.05, -0.10, 1.437),
            ],
            (48, 48),
        )
    glass = material(images, "glass", (124, 137, 137), 60)
    brass = material(images, "brass", (181, 166, 104))
    pages = material(images, "pages", (174, 176, 161))
    white = material(images, "white_book", (169, 171, 157))
    black = material(images, "black_book", (46, 53, 50))
    blue = material(images, "blue_book", (45, 64, 69))
    red = material(images, "red_book", (102, 57, 43))
    olive = material(images, "olive_book", (75, 74, 51))
    grey = material(images, "grey_containers", (80, 89, 85))
    label = material(images, "labels", (163, 175, 168))
    beige = material(images, "beige_object", (119, 105, 72))
    m = Mesh()
    # Four short feet support the closed oak carcase, which remains open at front.
    for x in (-0.402, 0.402):
        for y in (-0.155, 0.155):
            box(m, x - 0.025, x + 0.025, y - 0.026, y + 0.026, 0, 0.098, wood)
    carcase(m, wood, top, shelf)
    back_start = len(m.faces)
    box(m, -0.435, 0.435, -0.215, -0.185, 0.133, 1.675, wood, top)
    for i in range(back_start, len(m.faces)):
        ps, k, uv = m.faces[i]
        if all(abs(p[1] + 0.185) < 1e-8 for p in ps):
            m.faces[i] = (ps, inside, uv)
    for z in (0.432, 0.759, 1.086, 1.413):
        box(m, -0.435, 0.435, -0.180, 0.192, z, z + 0.024, wood, shelf)
    # Two finite glass-pane doors with separate stiles, rails and mounted pulls.
    for x0, x1 in ((-0.469, -0.429), (-0.023, -0.002), (0.002, 0.023), (0.429, 0.469)):
        box(m, x0, x1, 0.215, 0.243, 0.130, 1.681, wood, top)
    for x0, x1 in ((-0.429, -0.023), (0.023, 0.429)):
        box(m, x0, x1, 0.215, 0.243, 0.130, 0.166, wood, top)
        box(m, x0, x1, 0.215, 0.243, 1.644, 1.681, wood, top)
        plainbox(m, x0 + 0.001, x1 - 0.001, 0.226, 0.231, 0.166, 1.644, glass)
    for x in (-0.044, 0.044):
        for z in (0.907, 1.027):
            m.segment((x, 0.241, z), (x, 0.267, z), 0.006, brass, 6)
        m.segment((x, 0.267, 0.907), (x, 0.267, 1.027), 0.006, brass, 6)
    stock_start = len(m.faces)
    # Uppermost bay is mostly empty; only the source's upper-right spines show.
    for x, w, h, k in (
        (0.245, 0.032, 0.145, black),
        (0.284, 0.036, 0.160, blue),
        (0.327, 0.035, 0.152, white),
    ):
        book(m, x, -0.04, 1.437, w, h, k, pages)
    # Second bay: upright black/white books at left, two labelled grey containers.
    for x, w, h, k in (
        (-0.345, 0.035, 0.263, black),
        (-0.300, 0.027, 0.271, white),
        (-0.260, 0.039, 0.260, black),
        (-0.210, 0.040, 0.252, white),
        (-0.160, 0.040, 0.215, white),
    ):
        book(m, x, 0.016, 1.110, w, h, k, pages)
    for x in (0.160, 0.285):
        m.frustum(x, 0.015, 1.110, 0.043, 0.043, 0.145, grey, 10)
        plainbox(m, x - 0.025, x + 0.025, 0.057, 0.060, 1.180, 1.227, label)
    # Third bay has a splayed stack and a leaning black binder, as observed.
    for i, (turn, k, w) in enumerate(
        ((-18, black, 0.255), (12, red, 0.245), (-8, black, 0.258))
    ):
        flatbook(m, -0.245, 0.005, 0.783 + i * 0.022, w, 0.146, k, pages, turn)
    # The upper open volume is shallowly sculpted with actual page halves.
    for side in (-1, 1):
        part = Mesh()
        plainbox(part, 0, 0.108, -0.065, 0.065, 0, 0.012, pages)
        part.faces = [
            (
                [(side * x, y, z + abs(x) * 0.16) for x, y, z in ps][
                    :: (-1 if side == -1 else 1)
                ],
                k,
                uv[:: (-1 if side == -1 else 1)],
            )
            for ps, k, uv in part.faces
        ]
        m.add(part.transformed(dx=-0.23, dy=0.015, dz=0.849))
    flatbook(m, 0.105, -0.020, 0.783, 0.195, 0.13, olive, pages, -5)
    book(m, 0.335, 0.017, 0.783, 0.040, 0.255, black, pages, lean=0.20)
    # Fourth bay: left empty, right stacked books and upright pale volumes.
    flatbook(m, 0.075, -0.025, 0.456, 0.197, 0.145, olive, pages, -3)
    flatbook(m, 0.075, -0.025, 0.478, 0.185, 0.140, black, pages, 3)
    for x, w, h, k in (
        (0.225, 0.036, 0.254, black),
        (0.267, 0.034, 0.262, white),
        (0.307, 0.032, 0.250, white),
        (0.347, 0.035, 0.246, black),
    ):
        book(m, x, 0.008, 0.456, w, h, k, pages)
    # Bottom bay: left book group and the source's small beige rounded object.
    for x, w, h, k in (
        (-0.342, 0.042, 0.252, blue),
        (-0.291, 0.033, 0.245, black),
        (-0.248, 0.037, 0.260, black),
        (-0.202, 0.040, 0.256, white),
        (-0.155, 0.039, 0.238, white),
    ):
        book(m, x, 0.012, 0.133, w, h, k, pages)
    m.ellipsoid(0.285, 0.018, 0.163, 0.061, 0.052, 0.030, beige, 12, 6)
    m.faces[stock_start:] = [
        ([(x, y + 0.08, z) for x, y, z in ps], key, uv)
        for ps, key, uv in m.faces[stock_start:]
    ]
    turn = {"S": 0, "E": 270}[props["Facing"]]
    return (
        fit_reference(
            m.transformed(dx=0.008, dy=-0.258).transformed(turn), values, image
        ),
        "Light oak two-glass-door bookcase on short feet, five bays with observed asymmetric books, labelled containers and beige object",
    )
