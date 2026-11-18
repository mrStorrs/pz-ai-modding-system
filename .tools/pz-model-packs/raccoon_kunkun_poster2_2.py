"""Original three-cell KunKun Poster2-2 on supported full-storey paper."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_poster_10", "shisan_poster_11", "shisan_poster_12"}
PREFIX = "kunkun_poster2_2_"
HEIGHT = 2.4494896
BACK = -0.5
FRONT = -0.499


def print_field(source_art):
    source = Image.new("RGBA", (320, 352))
    for i, name in enumerate(
        ("shisan_poster_10", "shisan_poster_11", "shisan_poster_12")
    ):
        values, image = source_art[name]
        source.alpha_composite(image, (values[4] + 64 * i, values[5] + 32 * i))
    output = Image.new("RGBA", (193, 193))

    def sample(x, y):
        x0, y0 = math.floor(x), math.floor(y)
        samples = []
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            pixel = source.getpixel((x0 + dx, y0 + dy))
            weight = (1 - abs(x - x0 - dx)) * (1 - abs(y - y0 - dy)) * pixel[3] / 255
            samples.append((pixel, weight))
        total = sum(w for p, w in samples)
        if not total:
            raise ValueError("Missing original Poster2-2 print")
        return tuple(
            min(255, round(sum(p[k] * w for p, w in samples) / total / 0.79))
            for k in range(3)
        ) + (255,)

    for y in range(193):
        for x in range(193):
            xx = min(191.75, x)
            yy = min(191.75, y)
            output.putpixel((x, y), sample(60 + xx, 2 + 0.5 * xx + yy))
    return output


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    key = PREFIX + "print"
    paper = PREFIX + "paper"
    if key not in images:
        if source_art is None:
            raise ValueError("All three original poster sections are required")
        images[key] = print_field(source_art)
        images[paper] = Image.new("RGBA", (4, 4), (215, 213, 204, 255))
    i = int(name.rsplit("_", 1)[1]) - 10
    x0, x1 = -0.5, 0.5
    z0, z1 = 0, HEIGHT
    u0, u1 = i / 3, (i + 1) / 3
    m = Mesh()
    m.face(
        [(x0, FRONT, z0), (x0, FRONT, z1), (x1, FRONT, z1), (x1, FRONT, z0)],
        key,
        [(u0, 1), (u0, 0), (u1, 0), (u1, 1)],
    )
    m.face([(x0, BACK, z0), (x1, BACK, z0), (x1, BACK, z1), (x0, BACK, z1)], paper)
    m.face([(x0, BACK, z0), (x0, FRONT, z0), (x1, FRONT, z0), (x1, BACK, z0)], paper)
    m.face([(x0, BACK, z1), (x1, BACK, z1), (x1, FRONT, z1), (x0, FRONT, z1)], paper)
    if i == 0:
        m.face(
            [(x0, BACK, z0), (x0, BACK, z1), (x0, FRONT, z1), (x0, FRONT, z0)], paper
        )
    if i == 2:
        m.face(
            [(x1, BACK, z0), (x1, FRONT, z0), (x1, FRONT, z1), (x1, BACK, z1)], paper
        )
    return (
        m,
        "Original KunKun Poster2-2 photograph on1mm supported north-wall paper, three exclusive metre-wide sections, floor0/full storey; original q-reference print displacement documented separately",
    )
