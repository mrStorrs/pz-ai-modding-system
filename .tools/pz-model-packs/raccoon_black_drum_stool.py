"""Black round drum throne with a real open folding tripod, without source shadow."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv
from raccoon_bar_stool import metal_finish

NAMES = {"shisan_furniture_5_69", "shisan_furniture_5_77"}


def finish(images, name, values, image):
    key = "black_drum_stool_" + name + "_upholstery"
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    patch = canvas.crop((59, 159, 70, 165))
    assert min(patch.getchannel("A").getdata()) > 240, "seat finish includes alpha"
    color = patch.resize((1, 1)).getpixel((0, 0))
    tex = Image.new("RGBA", (64, 64), color)
    cx = values[4] + values[2] / 2
    cy = values[5] + 10.5
    for iy in range(64):
        for ix in range(64):
            x = (ix / 63 - 0.5) * 0.454
            y = (iy / 63 - 0.5) * 0.454
            if x * x + y * y > 0.227**2:
                continue
            sample = canvas.getpixel(
                (round(cx + 64 * (x - y)), round(cy + 32 * (x + y)))
            )
            if (
                sample[3] >= 240
                and sample[2] >= sample[1] * 1.01
                and sample[2] >= sample[0] * 1.05
            ):
                tex.putpixel((ix, iy), sample)
    images[key] = tex
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    top = finish(images, name, values, image)
    side = material(images, "black_drum_stool_black_side", (12, 14, 17))
    steel = material(images, "black_drum_stool_chrome", (164, 169, 158))
    shade = material(images, "black_drum_stool_sleeve", (125, 131, 121))
    rubber = material(images, "black_drum_stool_rubber_feet", (19, 21, 19))
    m = Mesh()
    sides = 32
    rings = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in ((0.225, 0.638), (0.247, 0.655), (0.247, 0.727), (0.227, 0.752))
    ]
    m.face(rings[0][::-1], side)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], side)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([(0, 0, 0.760), rings[-1][i], rings[-1][j]], top)
    # Telescope, seat mounting collar and the small observed height clamp.
    m.frustum(0, 0, 0.067, 0.020, 0.020, 0.325, shade, 10)
    m.frustum(0, 0, 0.360, 0.016, 0.016, 0.285, steel, 10)
    m.frustum(0, 0, 0.605, 0.034, 0.034, 0.030, shade, 10)
    m.frustum(0, 0, 0.235, 0.027, 0.027, 0.035, steel, 10)
    m.box(-0.034, -0.016, -0.009, 0.009, 0.440, 0.472, shade)
    for degrees in (34, 143, 263):
        a = math.radians(degrees)
        x, y = 0.225 * math.cos(a), 0.225 * math.sin(a)
        m.segment((0, 0, 0.259), (x * 0.96, y * 0.96, 0.024), 0.008, steel, 6)
        m.segment((0, 0, 0.105), (x * 0.80, y * 0.80, 0.063), 0.0055, steel, 5)
        m.frustum(x, y, 0, 0.019, 0.017, 0.025, rubber, 8)
    for key in (top, side, steel, shade, rubber):
        planar_uv(m, key, 0.15)
    metal_finish(m, images, steel)
    m = m.transformed(dx=0.020, dy=-0.012)
    return (
        m.transformed(0 if props["Facing"] == "S" else 270),
        "Round black drum throne, source upholstery, telescoping chrome stem and open folding tripod with three rubber feet",
    )
