"""Four-corner thin printed sheets for Cathaya's vintage Poster9 art."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_02_28", "cathaya_furniture_02_29"}
PREFIX = "cathaya_poster9_"
WALL = -0.5
SURFACE = -0.499
BACKING_RGB = (218, 211, 185)
PRINT_GAIN = {"cathaya_furniture_02_28": 1.17, "cathaya_furniture_02_29": 1.12}
EXPECTED = {
    "cathaya_furniture_02_28": ([1992, 1700, 35, 88, 16, 78, 128, 256], "attachedW"),
    "cathaya_furniture_02_29": ([1789, 1919, 35, 88, 77, 78, 128, 256], "attachedN"),
}
CORNERS = {
    "cathaya_furniture_02_28": [(-1, 16.882), (36, -1.618), (36, 70.618), (-1, 89.118)],
    "cathaya_furniture_02_29": [(-1, -1.618), (36, 16.882), (36, 89.118), (-1, 70.618)],
}


def padded_texture(image, gain):
    padded = Image.new("RGBA", (image.width + 6, image.height + 6))
    padded.paste(image, (3, 3))
    rgb = padded.convert("RGB").point(lambda c: min(255, round(c * gain)))
    rgb.putalpha(padded.getchannel("A"))
    return rgb


def world_point(pixel, values, west):
    px = pixel[0] + values[4]
    py = pixel[1] + values[5]
    offset = (px - 64) / 64
    if west:
        x, y = SURFACE, SURFACE - offset
    else:
        x, y = SURFACE + offset, SURFACE
    z = (224 + 32 * (x + y) - py) / 78.383666
    return (x, y, z)


def source_uv(pixel, image):
    return ((pixel[0] + 2.5) / (image.width + 5), (pixel[1] + 2.5) / (image.height + 5))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected_values, attachment = EXPECTED[name]
    if list(values) != expected_values or attachment not in props:
        raise ValueError(f"Source packing or attachment changed for {name}")
    west = attachment == "attachedW"
    front_key = PREFIX + name + "_print"
    backing_key = PREFIX + name + "_backing"
    gain = PRINT_GAIN[name]
    images.setdefault(front_key, padded_texture(image, gain))
    images.setdefault(backing_key, Image.new("RGBA", (8, 8), BACKING_RGB + (255,)))
    corners = CORNERS[name]
    front = [world_point(p, values, west) for p in corners]
    back = [(WALL, p[1], p[2]) if west else (p[0], WALL, p[2]) for p in front]
    uvs = [source_uv(p, image) for p in corners]
    mesh = Mesh()
    mesh.face([front[0], front[1], front[2]], front_key, [uvs[0], uvs[1], uvs[2]])
    mesh.face([front[0], front[2], front[3]], front_key, [uvs[0], uvs[2], uvs[3]])
    mesh.face([back[2], back[1], back[0]], backing_key, [uvs[2], uvs[1], uvs[0]])
    mesh.face([back[3], back[2], back[0]], backing_key, [uvs[3], uvs[2], uvs[0]])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [front[j], front[i], back[i], back[j]],
            backing_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    description = (
        f"Four-corner finite printed sheet, no frame; 0.001-unit thickness, "
        f"exact backing plane {WALL}, {gain:.2f} per-facing print gain, "
        f"inferred opaque reverse {BACKING_RGB}, {mesh.triangles()} triangles"
    )
    return mesh, description
