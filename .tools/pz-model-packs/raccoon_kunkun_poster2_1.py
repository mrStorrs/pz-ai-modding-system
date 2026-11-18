"""Original two-cell KunKun print on finite paper at the actual north wall."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_poster_8", "shisan_poster_9"}
PREFIX = "kunkun_poster2_1_"
HEIGHT = 2.4494896
BACK = -0.5
FRONT = -0.499


def print_field(source_art):
    whole = Image.new("RGBA", (256, 288))
    for i, name in enumerate(("shisan_poster_8", "shisan_poster_9")):
        values, image = source_art[name]
        whole.alpha_composite(image, (values[4] + 64 * i, values[5] + 32 * i))
    output = Image.new("RGBA", (129, 193))

    def sample(x, y):
        x0, y0 = math.floor(x), math.floor(y)
        samples = []
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            pixel = whole.getpixel((x0 + dx, y0 + dy))
            weight = (1 - abs(x - x0 - dx)) * (1 - abs(y - y0 - dy)) * pixel[3] / 255
            samples.append((pixel, weight))
        total = sum(w for p, w in samples)
        if not total:
            raise ValueError("Missing original poster print")
        return tuple(
            min(255, round(sum(p[k] * w for p, w in samples) / total / 0.79))
            for k in range(3)
        ) + (255,)

    for y in range(193):
        for x in range(129):
            xx = min(127.75, x)
            yy = min(191.75, y)
            output.putpixel((x, y), sample(60 + xx, 2 + 0.5 * xx + yy))
    return output


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    key = PREFIX + "print"
    plain = PREFIX + "paper"
    if key not in images:
        if source_art is None:
            raise ValueError("Both original poster sections are required")
        images[key] = print_field(source_art).transpose(Image.Transpose.ROTATE_90)
        images[plain] = Image.new("RGBA", (4, 4), (215, 213, 204, 255))
    index = 0 if name == "shisan_poster_8" else 1
    x0, x1 = -0.5, 0.5
    z0, z1 = 0, HEIGHT
    u0, u1 = index / 2, (index + 1) / 2
    m = Mesh()
    # The original split is exclusive; the shared paper edge has no internal cap.
    m.face(
        [(x0, FRONT, z0), (x0, FRONT, z1), (x1, FRONT, z1), (x1, FRONT, z0)],
        key,
        [(1, 1 - u0), (0, 1 - u0), (0, 1 - u1), (1, 1 - u1)],
    )
    m.face([(x0, BACK, z0), (x1, BACK, z0), (x1, BACK, z1), (x0, BACK, z1)], plain)
    m.face([(x0, BACK, z0), (x0, FRONT, z0), (x1, FRONT, z0), (x1, BACK, z0)], plain)
    m.face([(x0, BACK, z1), (x1, BACK, z1), (x1, FRONT, z1), (x0, FRONT, z1)], plain)
    if index == 0:
        m.face(
            [(x0, BACK, z0), (x0, BACK, z1), (x0, FRONT, z1), (x0, FRONT, z0)], plain
        )
    else:
        m.face(
            [(x1, BACK, z0), (x1, FRONT, z0), (x1, FRONT, z1), (x1, BACK, z1)], plain
        )
    return (
        m,
        "Original KunKun printed mural, two exclusive paper sections;1mm finite unframed sheet, actual north-wall contact, original2m width/storey height; source UV-reference displacement documented.",
    )
