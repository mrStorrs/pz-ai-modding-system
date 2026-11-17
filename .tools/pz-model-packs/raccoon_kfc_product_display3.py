"""Original KFC yellow product advertisement display with finite black wall-mounted frame."""

from PIL import Image
from model_geometry import Mesh

P = "kfc_product_display3_"
NAMES = {"shisan_kfc_42"}
BACK = -0.5
FRONT = -0.45
Y0 = -0.540859375
Y1 = 0.453359375
TOP = 2.389442114993703
BOTTOM = 1.7863415574362136
RAIL = 0.018
FRONT_SHADE = 0.65 + 0.35 * 0.3
GAIN = 1 / FRONT_SHADE


def finishes(images, values, image):
    if P + "art" not in images:
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(image, (values[4], values[5]))
        # The source is a planar printed advertisement, not modeled food in a cabinet.
        y0, y1 = Y0 + RAIL - 0.002, Y1 - RAIL + 0.002
        z0, z1 = BOTTOM + RAIL - 0.002, TOP - RAIL + 0.002
        px = 64 + 64 * (FRONT - 0.002 - y1)
        py = 224 + 32 * (FRONT - 0.002 + y1) - 78.383666 * z1
        width = 64 * (y1 - y0)
        height = 78.383666 * (z1 - z0)
        art = canvas.transform(
            (128, 96),
            Image.Transform.AFFINE,
            (width / 128, 0, px, -width * 0.5 / 128, height / 96, py),
            Image.Resampling.BICUBIC,
        )
        art.putalpha(255)
        art = art.point(
            [min(255, round(i * GAIN)) for i in range(256)] * 3 + list(range(256))
        )
        images[P + "art"] = art
        images[P + "black"] = Image.new(
            "RGBA",
            (8, 8),
            tuple(round(c * GAIN) for c in canvas.getpixel((5, 50))[:3]) + (255,),
        )
        images[P + "edge"] = Image.new(
            "RGBA",
            (8, 8),
            tuple(
                round(c / (0.65 + 0.35 * 0.8660254))
                for c in canvas.getpixel((20, 27))[:3]
            )
            + (255,),
        )
        images[P + "rear"] = Image.new("RGBA", (8, 8), (13, 13, 12, 255))


def rect(x, y0, y1, z0, z1):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    finishes(images, values, image)
    m = Mesh()
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    outer = rect(FRONT, Y0, Y1, BOTTOM, TOP)
    inner = rect(FRONT, Y0 + RAIL, Y1 - RAIL, BOTTOM + RAIL, TOP - RAIL)
    rear_outer = rect(BACK, Y0, Y1, BOTTOM, TOP)
    rear_inner = rect(BACK, Y0 + RAIL, Y1 - RAIL, BOTTOM + RAIL, TOP - RAIL)
    for i in range(4):
        j = (i + 1) % 4
        m.face([outer[i], outer[j], inner[j], inner[i]], P + "black", uv)
        m.face(
            [rear_outer[j], rear_outer[i], rear_inner[i], rear_inner[j]], P + "rear", uv
        )
        m.face(
            [outer[j], outer[i], rear_outer[i], rear_outer[j]],
            P + ("edge" if i == 2 else "black"),
            uv,
        )
        m.face([inner[i], inner[j], rear_inner[j], rear_inner[i]], P + "black", uv)
    board = Mesh()
    y0, y1 = Y0 + RAIL - 0.002, Y1 - RAIL + 0.002
    z0, z1 = BOTTOM + RAIL - 0.002, TOP - RAIL + 0.002
    board.box(BACK + 0.002, FRONT - 0.002, y0, y1, z0, z1, P + "rear")
    for ps, key, coords in board.faces:
        if all(abs(p[0] - (FRONT - 0.002)) < 1e-8 for p in ps):
            coords = [((y1 - p[1]) / (y1 - y0), (z1 - p[2]) / (z1 - z0)) for p in ps]
            key = P + "art"
        m.face(ps, key, coords)
    return (
        m,
        "Original yellow KFC bucket-meal advertisement in finite black frame, west-wall contact X-0.5 and inset printed display board",
    )
