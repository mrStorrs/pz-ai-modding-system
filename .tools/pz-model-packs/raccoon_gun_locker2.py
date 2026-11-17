"""Camouflaged single-cell glazed gun locker with true storage compartments."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_2_96", "shisan_furniture_2_97"}
PREFIX = "raccoon_gun_locker2_"


def textures(images, values, image, source_art):
    key = PREFIX + "camouflage"
    if key not in images:
        if source_art and "shisan_furniture_2_96" in source_art:
            values, image = source_art["shisan_furniture_2_96"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(image, (values[4], values[5]))
        texture = Image.new("RGBA", (96, 192))
        for v in range(192):
            for u in range(96):
                y = -0.37 + 0.67 * u / 95
                z = 2.07 - 1.96 * v / 191
                x = 0.455
                px, py = 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z
                rgb = canvas.getpixel((round(px), round(py)))[:3]
                texture.putpixel((u, v), rgb + (255,))
        images[key] = texture
        roof = Image.new("RGBA", (96, 96))
        for v in range(96):
            for u in range(96):
                x = -0.37 + 0.77 * u / 95
                y = -0.37 + 0.68 * v / 95
                z = 2.12
                px, py = 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z
                rgb = canvas.getpixel((round(px), round(py)))[:3]
                roof.putpixel((u, v), rgb + (255,))
        images[PREFIX + "roof_camouflage"] = roof
        label = Image.new("RGBA", (96, 72))
        for v in range(72):
            for u in range(96):
                x = -0.38 + 0.40 * u / 95
                z = 2.03 - 0.37 * v / 71
                y = 0.36
                px, py = 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z
                rgb = canvas.getpixel((round(px), round(py)))[:3]
                if min(rgb) > 184 and max(rgb) - min(rgb) < 24:
                    label.putpixel((u, v), rgb + (255,))
        images[PREFIX + "insignia"] = label
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    camo = textures(images, values, image, source_art)
    inside = PREFIX + "inside_camouflage"
    if inside not in images:
        images[inside] = ImageEnhance.Brightness(images[camo]).enhance(0.72)
    trim = material(images, PREFIX + "frame", (141, 145, 110))
    steel = material(images, PREFIX + "handle", (133, 144, 142))
    glass = material(images, PREFIX + "glass", (181, 195, 176))
    images[glass].putalpha(35)
    m = Mesh()
    x0, x1 = -0.42, 0.455
    y0, y1 = -0.42, 0.36
    h = 2.12
    # Rear, floor, roof and outer sides form a closed-shell cabinet around open bays.
    m.box(x0, x1, y0, y0 + 0.035, 0, h, camo)
    points, _, uv = m.faces[-3]
    m.faces[-3] = (points, inside, uv)
    m.box(x0, x1, y0 + 0.035, y1, 0, 0.045, camo)
    m.box(x0, x1, y0 + 0.035, y1, h - 0.035, h, camo)
    ps, _, uv = m.faces[-5]
    m.faces[-5] = (ps, PREFIX + "roof_camouflage", uv)
    m.box(x0, x0 + 0.033, y0 + 0.035, y1, 0.045, h - 0.035, camo)
    m.box(x1 - 0.033, x1, y0 + 0.035, y1, 0.045, h - 0.035, camo)
    # Narrow right compartment, four shelves; the broad left bay stays empty.
    m.box(0.17, 0.195, y0 + 0.035, y1, 0.045, h - 0.035, camo)
    for z in (0.39, 0.75, 1.11, 1.47, 1.83):
        m.box(0.195, x1 - 0.033, y0 + 0.035, y1, z, z + 0.025, camo)
    m.box(x0 + 0.033, 0.17, y0 + 0.035, y1, 0.30, 0.328, camo)
    # Thin metal front frame supports a nearly transparent access door.
    for a, b in ((x0, x0 + 0.019), (x1 - 0.019, x1)):
        m.box(a, b, y1, y1 + 0.014, 0, h, trim)
    for z in (0, h - 0.019):
        m.box(x0 + 0.019, x1 - 0.019, y1, y1 + 0.014, z, z + 0.019, trim)
    m.box(x0 + 0.019, x1 - 0.019, y1 + 0.001, y1 + 0.004, 0.019, h - 0.019, glass)
    # Left latch and its short stand-off mount have finite faces.
    m.box(x0 + 0.025, x0 + 0.097, y1 + 0.014, y1 + 0.027, 0.90, 1.085, steel)
    m.box(x0 + 0.041, x0 + 0.070, y1 + 0.027, y1 + 0.055, 0.922, 1.065, steel)
    planar_uv(m, camo, 0.1)
    planar_uv(m, inside, 0.1)
    for i, (points, key, uv) in enumerate(m.faces):
        if (
            key in (camo, inside)
            and max(p[2] for p in points) - min(p[2] for p in points) > 1e-8
        ):
            m.faces[i] = (points, key, [(u, 1 - v) for u, v in uv])
    planar_uv(m, PREFIX + "roof_camouflage", 0.1)
    for i, (ps, key, uv) in enumerate(m.faces):
        if key not in (camo, inside, PREFIX + "roof_camouflage"):
            m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.face(
        [
            (-0.38, y1 + 0.006, 1.66),
            (-0.38, y1 + 0.006, 2.03),
            (0.02, y1 + 0.006, 2.03),
            (0.02, y1 + 0.006, 1.66),
        ],
        PREFIX + "insignia",
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    return (
        orient(m, props),
        "Camouflaged gun locker with empty tall bay, narrow five-level shelf column, source insignia and glazed access door",
    )
