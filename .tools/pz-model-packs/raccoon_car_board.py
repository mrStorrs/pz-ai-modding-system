"""Tilted freestanding timber chalkboard preserving the continuous source car drawing."""

from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_4_{i}" for i in (4, 5, 6, 7)}


def mat(images, name, rgb):
    key = "car_drawing_board_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        p, k, u = m.faces[i]
        m.faces[i] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def textures(images, art):
    if "car_drawing_board_car_art" in images:
        return
    whole = Image.new("RGBA", (256, 320))
    for i in (4, 5):
        v, im = art[f"shisan_furniture_4_{i}"]
        g = i - 4
        whole.alpha_composite(im, (v[4] + 64 * g, v[5] + 32 * g))
    patch = Image.new("RGBA", (256, 160))
    # Inset corners exclude the wooden frame and support feet from the drawing.
    tl, tr, br, bl = (47, 95), (155, 148), (147, 226), (40, 170)
    for j in range(160):
        v = j / 159
        for i in range(256):
            u = i / 255
            x = (1 - v) * (tl[0] * (1 - u) + tr[0] * u) + v * (
                bl[0] * (1 - u) + br[0] * u
            )
            y = (1 - v) * (tl[1] * (1 - u) + tr[1] * u) + v * (
                bl[1] * (1 - u) + br[1] * u
            )
            p = whole.getpixel((round(x), round(y)))
            if p[3] < 200:
                raise ValueError(
                    "Drawing-board art rectification crossed source transparency"
                )
            patch.putpixel((i, j), p[:3] + (255,))
    images["car_drawing_board_car_art"] = patch
    v, im = art["shisan_furniture_4_5"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    p = c.crop((91, 208, 93, 218))
    if min(p.getchannel("A").getdata()) < 200:
        raise ValueError("Drawing-board wood crop crosses source margins")
    p = p.point(lambda q: min(255, round(q * 1.35 + 15)))
    p.putalpha(255)
    images["car_drawing_board_source_wood"] = p.resize(
        (16, 64), Image.Resampling.BICUBIC
    )


def front_y(z):
    return -0.020 - (z - 0.460) * 0.120 / 1.020


def board_box(m, x0, x1, z0, z1, y0, y1, key):
    p = Mesh()
    box(p, x0, x1, y0, y1, z0, z1, key)
    for ps, k, uv in p.faces:
        m.face([(x, y + front_y(z), z) for x, y, z in ps], k, uv)


def whole(images, art):
    textures(images, art)
    m = Mesh()
    wood = "car_drawing_board_source_wood"
    back = mat(images, "back", (53, 49, 39))
    black = mat(images, "chalk", (23, 25, 23))
    board_box(m, -0.45, 1.35, 0.46, 1.48, -0.028, 0, back)
    board_box(m, -0.418, 1.318, 0.492, 1.448, -0.003, 0.001, black)
    # The source face is thin planar art on a genuinely thick supported panel.
    ps = [
        (1.318, front_y(0.492) + 0.002, 0.492),
        (-0.418, front_y(0.492) + 0.002, 0.492),
        (-0.418, front_y(1.448) + 0.002, 1.448),
        (1.318, front_y(1.448) + 0.002, 1.448),
    ]
    m.face(ps, "car_drawing_board_car_art", [(1, 1), (0, 1), (0, 0), (1, 0)])
    for x0, x1 in ((-0.45, -0.418), (1.318, 1.35)):
        board_box(m, x0, x1, 0.46, 1.48, -0.034, 0.008, wood)
    for z0, z1 in ((0.46, 0.492), (1.448, 1.48)):
        board_box(m, -0.418, 1.318, z0, z1, -0.034, 0.008, wood)
    # Twin long T-feet and slightly raked uprights carry the panel.
    for x in (-0.462, 1.362):
        box(m, x - 0.020, x + 0.020, -0.44, 0.28, 0, 0.035, wood)
        p = Mesh()
        box(p, x - 0.018, x + 0.018, -0.065, -0.025, 0.035, 1.45, wood)
        for ps, k, uv in p.faces:
            m.face([(a, y - 0.130 * z / 1.480, z) for a, y, z in ps], k, uv)
        box(m, x - 0.023, x + 0.023, -0.112, -0.045, 0.505, 0.545, wood)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Car drawing board needs its original continuous car art")
    m = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if props["Facing"] == "S":
        m = m.transformed(dx=-gx)
        cells = [(0, 0), (1, 0)]
    else:
        m = m.transformed(270, dy=1).transformed(dy=-gy)
        cells = [(0, 0), (0, 1)]
    return (
        partition(m, dict(props, _GridCells=cells)),
        "Freestanding tilted wooden chalkboard with continuous original white sports-car drawing, finite rear/frame, twin uprights and grounded T-feet",
    )
