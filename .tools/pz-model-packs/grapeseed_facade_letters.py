"""Fixed storefront and sheriff emblems in the original map's wall orientations."""

from PIL import Image, ImageFilter
from statistics import median
from nearest_pixels import nearest_pixels
from grapeseed_letter_signs.geometry import traced

D = "grapeseed_deco_01_"
G = "location_garden_goods_01_"
W = "grapeseed_wall_art_01_"
# Color cutoffs separate the painted front from its visible raised casing.
DESIGNS = (
    ("A.F. Daniels", D, range(26, 31), False, 0.015, lambda r, g, b: g < 80),
    (
        "Steel & Stain",
        D,
        range(36, 39),
        False,
        0.042,
        lambda r, g, b: r < 150 and r - g < 32,
    ),
    ("The Amanda Lou", D, range(48, 54), False, 0.055, lambda r, g, b: r < 75),
    ("Stone Swizzle", D, (55, 54), True, 0.115, lambda r, g, b: r < 75),
    ("Grapeseed Library", D, range(56, 63), False, 0.038, lambda r, g, b: r < 162),
    ("The Cabbage Patch", G, (7, 0, 1, 2, 3, 4), False, 0.085, lambda r, g, b: g < 82),
    ("Sheriff shield", W, (28,), True, 0.014, lambda r, g, b: False),
    ("Sheriff shield", W, (29,), False, 0.014, lambda r, g, b: False),
)
BY_NAME = {spec[1] + str(n): spec for spec in DESIGNS for n in spec[2]}
NAMES = tuple(BY_NAME)


def make(owner, name, props, values, image, images, source_art=None):
    label, _, _, west, thickness, side = BY_NAME[name]
    mesh, _ = traced(
        name,
        values,
        image,
        images,
        west,
        thickness,
        side,
        0.70 if label in ("A.F. Daniels", "Sheriff shield") else 1.0,
    )
    # Carry the local return finish around strokes without dragging the logo onto the back.
    seeds = []
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            casing = (
                side(r, g, b)
                if label != "Sheriff shield"
                else 7 <= r <= 40 and max(r, g, b) - min(r, g, b) < 8
            )
            if a >= 200 and casing:
                seeds.append((x, y))
    if seeds:
        neutral = tuple(
            median(ch) for ch in zip(*(image.getpixel(p)[:3] for p in seeds))
        )
        field = Image.new("RGBA", image.size)
        field.putdata(
            [
                tuple(
                    round(base + 0.25 * (v - base))
                    for base, v in zip(neutral, image.getpixel(p))
                )
                + (255,)
                for p in nearest_pixels(seeds, *image.size)
            ]
        )
        field.thumbnail((24, 24), Image.Resampling.BOX)
        images[name + "_return"] = field.filter(ImageFilter.GaussianBlur(0.7))
    return (
        mesh,
        label
        + " wall-mounted cutout with original painted face, aged backing and solid returns",
    )
