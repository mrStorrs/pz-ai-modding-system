"""Tapered, open-top Short Plastic Bin variants from Community Tile Pack art."""

import math

from PIL import Image

from model_geometry import Mesh
from raccoon_the_ring import fit_reference
from open_container_finishes import finish_open_container


OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"trash_containers_tk_01_{i}" for i in range(4, 8)}
PREFIX = "community_short_plastic_bins_"
CAMERA = (0.52, 0.69, 0.50)
ROTATION = {"S": 0, "E": 270}


def _median_color(pixels, fallback=(80, 80, 80)):
    pixels = list(pixels)
    if not pixels:
        return fallback
    return tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))


def _source_assets(name, values, source, images):
    variant = name.rsplit("_", 1)[1]
    art_key = PREFIX + variant + "_source"
    body_key = PREFIX + variant + "_body"
    rim_key = PREFIX + variant + "_rim"
    inside_key = PREFIX + variant + "_inside"
    floor_key = PREFIX + variant + "_floor"
    if art_key not in images:
        body_pixels = [
            p[:3]
            for y in range(source.height)
            for x in range(source.width)
            if y >= 22 and source.getpixel((x, y))[3] >= 224
            for p in (source.getpixel((x, y)),)
        ]
        rim_pixels = [
            p[:3]
            for y in range(min(18, source.height))
            for x in range(source.width)
            if (p := source.getpixel((x, y)))[3] >= 224
            and max(p[:3]) - min(p[:3]) <= (20 if variant in ("6", "7") else 70)
        ]
        cavity_pixels = [
            p[:3]
            for y in range(2, min(24, source.height))
            for x in range(5, source.width - 5)
            if (p := source.getpixel((x, y)))[3] >= 224
        ]
        body = _median_color(body_pixels)
        rim = _median_color(rim_pixels, body)
        cavity = _median_color(cavity_pixels, tuple(max(0, c // 2) for c in body))
        floor = tuple(
            round(c * (0.72 if variant in ("4", "5") else 0.76)) for c in cavity
        )

        canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
        canvas.alpha_composite(source.convert("RGBA"), (values[4], values[5]))
        pixels = canvas.load()
        for y in range(canvas.height):
            for x in range(canvas.width):
                r, g, b, a = pixels[x, y]
                if a < 255:
                    pixels[x, y] = (
                        round(r * a / 255 + body[0] * (255 - a) / 255),
                        round(g * a / 255 + body[1] * (255 - a) / 255),
                        round(b * a / 255 + body[2] * (255 - a) / 255),
                        255,
                    )
                else:
                    pixels[x, y] = (r, g, b, 255)
        images[art_key] = canvas
        for key, color in (
            (body_key, body),
            (rim_key, rim),
            (inside_key, cavity),
            (floor_key, floor),
        ):
            images[key] = Image.new("RGBA", (8, 8), (*color, 255))
    return art_key, body_key, rim_key, inside_key, floor_key


def _ring(hx, hy, z, cut):
    return [
        (-hx + cut, -hy, z),
        (hx - cut, -hy, z),
        (hx, -hy + cut, z),
        (hx, hy - cut, z),
        (hx - cut, hy, z),
        (-hx + cut, hy, z),
        (-hx, hy - cut, z),
        (-hx, -hy + cut, z),
    ]


def _shell(keys):
    _, body, rim, inside, floor = keys
    mesh = Mesh()
    outer_bottom = _ring(0.185, 0.100, 0.0, 0.009)
    outer_neck = _ring(0.220, 0.127, 0.382, 0.013)
    outer_lip_lower = _ring(0.225, 0.133, 0.410, 0.014)
    outer_lip_top = _ring(0.225, 0.133, 0.425, 0.014)
    inner_lip_top = _ring(0.207, 0.115, 0.425, 0.011)
    inner_lip_lower = _ring(0.203, 0.111, 0.412, 0.010)
    inner_bottom = _ring(0.165, 0.080, 0.045, 0.007)
    rings = (
        (outer_bottom, body),
        (outer_neck, body),
        (outer_lip_lower, rim),
        (outer_lip_top, rim),
        (inner_lip_top, rim),
        (inner_lip_lower, inside),
        (inner_bottom, inside),
    )
    mesh.face(outer_bottom[::-1], body)
    for (lower, _), (upper, material) in zip(rings, rings[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.face(inner_bottom, floor)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError(f"{name} requires its exact source art")
    source_values, source = source_art[name]
    if tuple(source_values) != tuple(values):
        raise ValueError(f"{name} source metadata differs from the audited sprite")
    keys = _source_assets(name, values, source, images)
    facing = props.get("Facing")
    if facing not in ROTATION:
        raise ValueError(f"Unsupported bin facing: {facing}")
    mesh = _shell(keys).transformed(ROTATION[facing])
    mesh = fit_reference(mesh, values, image)
    finish_open_container(mesh, keys[0], keys[1], keys[3], values, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds the triangle budget")
    color = "yellow" if name.endswith(("4", "5")) else "charcoal"
    return (
        mesh,
        f"Short tapered open-top {color} plastic bin with hollow interior, thick rolled rim and molded bottom",
    )
