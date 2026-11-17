"""Original KFC food display in a finite recessed west-wall frame."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh

PREFIX = "kfc_product_display7_"
NAMES = {"shisan_kfc_46"}
K = 78.383666
BACK = -0.5
FRONT = -0.453125
RECESS = 0.003
Y0 = -0.5625
Y1 = 0.44140625
TOP = 185.75 / K
BOTTOM = 138 / K
RAIL_Y = 0.03125
RAIL_Z = 2 / K
GAIN = 1 / (0.65 + 0.35 * 0.3)


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - K * z)


def rect(x, y0, y1, z0, z1):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


def face(m, ps, key, uv=None):
    m.face(ps, key, uv or [(0.5, 0.5)] * len(ps))


def finishes(images, values, image):
    if PREFIX + "art" in images:
        return
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    y0, y1 = Y0 + RAIL_Y, Y1 - RAIL_Y
    z0, z1 = BOTTOM + RAIL_Z, TOP - RAIL_Z
    px, py = project((FRONT - RECESS, y1, z1))
    width = 64 * (y1 - y0)
    height = K * (z1 - z0)
    im = canvas.transform(
        (128, 96),
        Image.Transform.AFFINE,
        (width / 127, 0, px, -width * 0.5 / 127, height / 95, py),
        Image.Resampling.BICUBIC,
    )
    im.putalpha(255)
    images[PREFIX + "art"] = ImageEnhance.Brightness(im).enhance(GAIN)
    # Samples come from the physical rails/top edge, not from the food artwork.
    images[PREFIX + "frame"] = Image.new(
        "RGBA", (4, 4), canvas.getpixel((7, 55))[:3] + (255,)
    )
    images[PREFIX + "edge"] = Image.new(
        "RGBA", (4, 4), canvas.getpixel((32, 23))[:3] + (255,)
    )
    images[PREFIX + "rear"] = Image.new("RGBA", (4, 4), (11, 12, 12, 255))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    finishes(images, values, image)
    m = Mesh()
    back = rect(BACK, Y0, Y1, BOTTOM, TOP)
    body = rect(FRONT - 0.004, Y0, Y1, BOTTOM, TOP)
    outer = rect(FRONT, Y0 + 0.003, Y1 - 0.003, BOTTOM + 0.003, TOP - 0.003)
    inner = rect(FRONT, Y0 + RAIL_Y, Y1 - RAIL_Y, BOTTOM + RAIL_Z, TOP - RAIL_Z)
    photo = rect(
        FRONT - RECESS, Y0 + RAIL_Y, Y1 - RAIL_Y, BOTTOM + RAIL_Z, TOP - RAIL_Z
    )
    face(m, back[::-1], PREFIX + "rear")
    for i in range(4):
        j = (i + 1) % 4
        face(m, [body[j], body[i], back[i], back[j]], PREFIX + "edge")
        face(m, [outer[j], outer[i], body[i], body[j]], PREFIX + "edge")
        face(m, [outer[i], outer[j], inner[j], inner[i]], PREFIX + "frame")
        face(m, [inner[i], inner[j], photo[j], photo[i]], PREFIX + "frame")
    face(m, photo, PREFIX + "art", [(1, 1), (0, 1), (0, 0), (1, 0)])
    out = Mesh()
    for ps, key, uv in m.faces:
        for i in range(1, len(ps) - 1):
            out.face([ps[0], ps[i], ps[i + 1]], key, [uv[0], uv[i], uv[i + 1]])
    return (
        out,
        "Original chicken/food product print in a closed finite beveled black wall frame with actual recessed picture surface and rear mounting plane X-0.5",
    )
