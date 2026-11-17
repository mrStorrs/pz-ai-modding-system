"""Empty glass exhibition case with a black plinth and original front emblem."""

import random
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv

NAMES = {f"shisan_furniture_4_{i}" for i in range(32, 36)}


def textures(images, values, image, source_art):
    tray = "ammo_exhibition_source_tray"
    logo = "ammo_exhibition_source_emblem"
    base = "ammo_exhibition_source_plinth"
    if tray in images:
        return tray, logo, base
    if source_art is None:
        raise ValueError("Glass exhibition case requires original source artwork")
    values, image = source_art["shisan_furniture_4_32"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(image, (values[4], values[5]))

    def point(x, y, z):
        return round(64 * (x - y) + 64), round(224 + 32 * (x + y) - 78.383666 * z)

    # Sample only visible silver grain, then distribute it without baked frame lines.
    grain = []
    for py in range(24):
        for px in range(32):
            rgba = c.getpixel(
                point(0.15 + 0.28 * px / 31, -0.10 + 0.20 * py / 23, 0.412)
            )
            if rgba[3] < 240:
                raise ValueError("Tray grain crosses original source alpha")
            grain.append(rgba[:3])
    rng = random.Random("ammo-exhibition-source-grain")
    t = Image.new("RGBA", (128, 96))
    for py in range(96):
        for px in range(128):
            rgba = grain[rng.randrange(len(grain))]
            t.putpixel(
                (px, py), tuple(min(255, round(v * 1.12 + 5)) for v in rgba) + (255,)
            )
    images[tray] = t
    t = Image.new("RGBA", (96, 64))
    for py in range(64):
        for px in range(96):
            rgba = c.getpixel(
                point(-0.265 + 0.53 * px / 95, 0.485, 0.292 - 0.245 * py / 63)
            )
            r, g, b, a = rgba
            t.putpixel(
                (px, py),
                (r, g, b, 255 if g > r * 1.10 and g > b * 0.92 and g > 20 else 0),
            )
    images[logo] = t
    patch = c.crop((46, 235, 52, 240))
    assert min(patch.getchannel("A").getdata()) > 200, "plinth patch outside art"
    patch.putalpha(255)
    images[base] = patch.resize((24, 20))
    return tray, logo, base


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = Mesh()
    tray, logo, base = textures(images, values, image, source_art)
    black = material(images, "ammo_exhibition_black_frame", (14, 20, 19))
    steel = material(images, "ammo_exhibition_silver_edges", (150, 166, 176))
    glass = material(images, "ammo_exhibition_glass", (148, 164, 177))
    images[glass].putalpha(44)
    x0, x1 = -0.50, 0.50
    y0, y1 = -0.265, 0.485
    m.box(x0, x1, y0, y1, 0, 0.400, base)
    m.box(x0 + 0.009, x1 - 0.009, y0 + 0.009, y1 - 0.009, 0.400, 0.414, tray)
    # Glass is finite volume with its own alpha, not a textured body proxy.
    m.box(x0 + 0.009, x0 + 0.019, y0 + 0.018, y1 - 0.018, 0.414, 0.914, glass)
    m.box(x1 - 0.019, x1 - 0.009, y0 + 0.018, y1 - 0.018, 0.414, 0.914, glass)
    m.box(x0 + 0.019, x1 - 0.019, y0 + 0.009, y0 + 0.019, 0.414, 0.914, glass)
    m.box(x0 + 0.019, x1 - 0.019, y1 - 0.019, y1 - 0.009, 0.414, 0.914, glass)
    m.box(x0 + 0.009, x1 - 0.009, y0 + 0.009, y1 - 0.009, 0.914, 0.918, glass)
    for x in (x0, x1 - 0.018):
        for y in (y0, y1 - 0.018):
            m.box(x, x + 0.018, y, y + 0.018, 0.400, 0.923, black)
    for z in (0.400, 0.914):
        for y in (y0, y1 - 0.018):
            m.box(x0, x1, y, y + 0.018, z, z + 0.009, steel)
        for x in (x0, x1 - 0.018):
            m.box(x, x + 0.018, y0 + 0.018, y1 - 0.018, z, z + 0.009, steel)
    # The small original emblem is the sole decoration on the source front base.
    m.face(
        [
            (-0.265, y1 + 0.0005, 0.047),
            (-0.265, y1 + 0.0005, 0.292),
            (0.265, y1 + 0.0005, 0.292),
            (0.265, y1 + 0.0005, 0.047),
        ],
        logo,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    for key in (base, black, steel, glass):
        planar_uv(m, key, 0.2)
    # Tray UVs are true horizontal coordinates to preserve the rectified finish.
    for j, (ps, mat, uv) in enumerate(m.faces):
        if mat == tray:
            m.faces[j] = (
                ps,
                mat,
                [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y, z in ps],
            )
    return (
        m.transformed({"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]),
        "Empty glass exhibition case: source silver tray, original green front emblem, black plinth and finite transparent glazing",
    )
