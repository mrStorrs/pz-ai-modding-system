"""Stepped and blue-water seafood displays with real basins, frames and labels."""

import math
import random
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer
from raccoon_bedroom import planar_uv
from raccoon_kitchen_tables import top_texture


def canvas(source_art, index):
    values, pixels = source_art[f"shisan_kitchen_{index}"]
    image = Image.new("RGBA", (128, 256))
    image.alpha_composite(pixels, (values[4], values[5]))
    return image


def plane(mesh, points, source, images, key, back=False, base=None):
    projected = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z) for x, y, z in points
    ]
    left, top = math.floor(min(x for x, y in projected)), math.floor(
        min(y for x, y in projected)
    )
    right, bottom = (
        math.ceil(max(x for x, y in projected)) + 1,
        math.ceil(max(y for x, y in projected)) + 1,
    )
    if key not in images:
        pixels = source.crop((left, top, right, bottom))
        if base is not None:
            opaque = Image.new("RGBA", pixels.size, base + (255,))
            opaque.alpha_composite(pixels)
            pixels = opaque
        images[key] = pixels
    uv = [
        ((x - left) / (right - left), (y - top) / (bottom - top)) for x, y in projected
    ]
    mesh.face(points, key, uv)
    if back:
        mesh.face(points[::-1], key, uv[::-1])


def water(images, key, source, x0, x1, y0, y1, z, saturated=False):
    if key not in images:
        source = source.copy()
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source.getpixel((x, y))
                if g < r * 1.02 or b < r * 1.12 or saturated and b < g * 1.25:
                    source.putpixel((x, y), (r, g, b, 0))
        top_texture(
            images,
            key,
            source,
            x0,
            x1,
            y0,
            y1,
            z,
            (22, 93, 188) if saturated else (57, 114, 156),
        )
    return key


def tiled(images):
    key = "raccoon_seafood_small_white_tiles"
    if key not in images:
        image = Image.new("RGBA", (96, 96))
        rng = random.Random(226)
        for y in range(96):
            for x in range(96):
                color = (187, 190, 183) if x % 8 == 0 or y % 8 == 0 else (211, 213, 205)
                n = rng.randrange(-2, 3)
                image.putpixel((x, y), tuple(c + n for c in color) + (255,))
        images[key] = image
    return key


def frame(mesh, x0, x1, y0, y1, bottom, top, steel):
    for x in (x0, x1):
        for y in (y0, y1):
            mesh.box(
                x - 0.005, x + 0.005, y - 0.005, y + 0.005, bottom, top + 0.005, steel
            )
    for y in (y0, y1):
        mesh.box(x0, x1, y - 0.005, y + 0.005, top - 0.005, top + 0.005, steel)
    for x in (x0, x1):
        mesh.box(x - 0.005, x + 0.005, y0, y1, top - 0.005, top + 0.005, steel)


def glass_box(mesh, images, x0, x1, y0, y1, bottom, top):
    key = "raccoon_seafood_clear_glass"
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), (155, 178, 177, 64))
    panels = [
        [(x0, y0, bottom), (x0, y0, top), (x1, y0, top), (x1, y0, bottom)],
        [(x0, y1, bottom), (x1, y1, bottom), (x1, y1, top), (x0, y1, top)],
        [(x0, y0, bottom), (x0, y1, bottom), (x0, y1, top), (x0, y0, top)],
        [(x1, y0, bottom), (x1, y0, top), (x1, y1, top), (x1, y1, bottom)],
    ]
    for points in panels:
        mesh.face(points, key)
        mesh.face(points[::-1], key)


def water_block(mesh, x0, x1, y0, y1, bottom, top, body, surface):
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, bottom, top, body)
    mesh.faces.pop(start + 1)
    mesh.face(
        [(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)],
        surface,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )


def blue_case(props, images, source_art):
    mesh = Mesh()
    source = canvas(source_art, 48)
    white = material(images, "raccoon_blue_case_ivory", (233, 233, 225))
    trim = material(images, "raccoon_blue_case_panel_trim", (220, 221, 211))
    steel = material(images, "raccoon_blue_case_frame", (75, 86, 78))
    gray = material(images, "raccoon_blue_case_footer", (129, 132, 121))
    black = material(images, "raccoon_blue_case_black_rim", (25, 26, 23))
    blue = material(images, "raccoon_blue_case_water_body", (63, 103, 171))
    mesh.box(-0.50, 0.50, -0.50, 0.50, 0, 0.035, gray)
    chamfer(mesh, -0.495, 0.495, -0.495, 0.495, 0.035, 0.49, 0.012, white)
    for x in (-0.48, 0.445):
        mesh.box(x, x + 0.035, -0.48, 0.48, 0.49, 0.58, black)
    for y in (-0.48, 0.445):
        mesh.box(-0.48, 0.48, y, y + 0.035, 0.49, 0.58, black)
    surface = water(
        images,
        "raccoon_blue_case_surface",
        source,
        -0.44,
        0.44,
        -0.44,
        0.44,
        0.71,
        saturated=True,
    )
    water_block(mesh, -0.44, 0.44, -0.44, 0.44, 0.50, 0.71, blue, surface)
    frame(mesh, -0.49, 0.49, -0.49, 0.49, 0.58, 0.842, steel)
    for side in (-1, 1):
        y = side * 0.496
        for x in (-0.425, 0.415):
            mesh.box(x, x + 0.010, y - 0.002, y + 0.002, 0.085, 0.445, trim)
        for z in (0.085, 0.435):
            mesh.box(-0.425, 0.425, y - 0.002, y + 0.002, z, z + 0.010, trim)
        x = side * 0.496
        for y in (-0.425, 0.415):
            mesh.box(x - 0.002, x + 0.002, y, y + 0.010, 0.085, 0.445, trim)
        for z in (0.085, 0.435):
            mesh.box(x - 0.002, x + 0.002, -0.425, 0.425, z, z + 0.010, trim)
    glass_box(mesh, images, -0.489, 0.489, -0.489, 0.489, 0.58, 0.842)
    plane(
        mesh,
        [
            (0.19, 0.503, 0.53),
            (0.19, 0.503, 0.553),
            (0.41, 0.503, 0.553),
            (0.41, 0.503, 0.53),
        ],
        source,
        images,
        "raccoon_blue_case_yellow_label",
    )
    return orient(mesh, props)


def stepped_case(props, images, source_art):
    mesh = Mesh()
    source = canvas(source_art, 36)
    tile = tiled(images)
    steel = material(images, "raccoon_stepped_case_frame", (115, 128, 118))
    red = material(images, "raccoon_stepped_case_red_cap", (99, 47, 48))
    dark = material(images, "raccoon_stepped_case_wood_edge", (67, 43, 41))
    blue = material(images, "raccoon_stepped_case_water_body", (88, 141, 158))
    mesh.box(-0.60, 0.45, -0.50, 0.25, 0, 0.35, tile)
    for x in (-0.60, 0.415):
        mesh.box(x, x + 0.035, -0.50, -0.17, 0.35, 0.70, tile)
    mesh.box(-0.60, 0.45, -0.50, -0.465, 0.35, 0.70, tile)
    planar_uv(mesh, tile, 1)
    surface = water(
        images, "raccoon_stepped_case_water", source, -0.56, 0.41, -0.465, 0.21, 0.40
    )
    water_block(mesh, -0.56, 0.41, -0.465, 0.21, 0.35, 0.40, blue, surface)
    wood_source = source.copy()
    for y in range(wood_source.height):
        for x in range(wood_source.width):
            r, g, b, a = wood_source.getpixel((x, y))
            if r < g * 1.05 or g < b * 1.05:
                wood_source.putpixel((x, y), (r, g, b, 0))
    timber = top_texture(
        images,
        "raccoon_stepped_case_wood_top",
        wood_source,
        -0.615,
        0.465,
        -0.51,
        -0.15,
        0.73,
        (113, 95, 78),
    )
    chamfer(mesh, -0.615, 0.465, -0.51, -0.15, 0.70, 0.73, 0.010, timber)
    planar_uv(mesh, timber, 0.5)
    mesh.box(-0.615, 0.465, -0.16, -0.15, 0.685, 0.70, dark)
    mesh.box(-0.625, 0.475, -0.54, -0.42, 1.04, 1.08, red)
    frame(mesh, -0.595, 0.445, -0.495, -0.17, 0.73, 1.04, steel)
    frame(mesh, -0.595, 0.445, -0.17, 0.245, 0.35, 0.62, steel)
    glass_box(mesh, images, -0.595, 0.445, -0.49, -0.17, 0.73, 1.04)
    glass_box(mesh, images, -0.595, 0.445, -0.17, 0.245, 0.35, 0.62)
    mesh = orient(mesh, props)
    if props.get("Facing") == "E":
        # The mirrored E artwork keeps the body's -0.075 center on the other axis.
        mesh = mesh.transformed(dy=-0.15)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_kitchen_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if index not in (36, 37, 48, 49, 52, 53):
        return None
    if source_art is None:
        raise ValueError("Seafood displays require their matching packed reference art")
    if index in (52, 53):
        other_values, other_image = source_art[f"shisan_kitchen_{index-4}"]
        if (
            values[2:] != other_values[2:]
            or image.size != other_image.size
            or image.tobytes() != other_image.tobytes()
        ):
            raise ValueError(
                "Showcase3 artwork differs from Showcase2; review its model separately"
            )
    if index in (36, 37):
        return (
            stepped_case(props, images, source_art),
            "Raccoon reference stepped tiled seafood tank with wood ledge and red cap",
        )
    return (
        blue_case(props, images, source_art),
        "Raccoon reference blue-water display with open basin, glass frames and source label",
    )
