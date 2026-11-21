"""Low-poly pointed log sections for the Raccoon City perimeter."""

import math
from pathlib import Path

from PIL import Image

from match_semantics import art_hash
from model_geometry import Mesh
from source_assets import tiledefs

OWNER = "RaccoonCityB42"
PREFIX = "shisan_otherfurniture_"
HASHES = {
    0: "8e1290e397b5a066c05d5c81b5c7a4ce4e775c562c1eef3a6b1b8ca0606098ce",
    1: "48b83c948b09340f6db1e7debb6f65528cec6871c7af8033884a6cda79c962a1",
    2: "5f0b69c3efbc8d3cdac509232ce26d9c7d2fe995d4ca9c3b9025d73c80402828",
    3: "f0d618b6cb24e0a0ff56c2ac0cb3fa2e131db681be612475af936b73901d568e",
    26: "ebdadfe414c470d726ad31997c465ed8b18eb79366e303d21369bad8d6bb1db9",
    27: "b754da6f3d673bed92684c83da221b5f95bb8eda26df0c911814577b37a298c4",
}
NAMES = {f"{PREFIX}{index}": index for index in HASHES}
SOURCE_RUNS = {
    0: (("W", (8, 20, 32, 43, 55)),),
    1: (("N", (9, 21, 32, 44, 56)),),
    2: (("W", (10, 22, 34, 45, 57)), ("N", (69, 81, 92, 104, 116))),
    3: (("post", (10,)),),
    26: (("W", (10, 22, 34, 45, 57)),),
    27: (("N", (10, 22, 33, 45, 57)),),
}
PIXELS_PER_HEIGHT = 78.383666
RADIUS = 0.102


def catalogue_entries(report, owner):
    if owner != OWNER:
        return {}
    (source,) = (
        Path(entry["path"])
        for entry in report["tilefiles"]
        if entry["mod"] == owner and Path(entry["path"]).name == "shisantiles.tiles"
    )
    definitions = tiledefs(source)
    return {
        name: {"owner": owner, "properties": definitions[name], "tiledef": str(source)}
        for name in NAMES
    }


def post_finish(image, u, sign):
    pixels = image.load()
    vertical = [y for y in range(image.height) if pixels[u, y][3] >= 150]
    top, bottom = min(vertical), max(vertical)
    height = (bottom - top) / PIXELS_PER_HEIGHT
    texture = Image.new("RGBA", (13, 176))
    for row in range(texture.height):
        fraction = row / (texture.height - 1)
        spread = min(1.0, max(0.15, fraction * (bottom - top) / 19))
        for col in range(texture.width):
            dx = (col - 6) * spread
            x = max(0, min(image.width - 1, round(u + dx)))
            y = round(top + 2 + (bottom - top - 4) * fraction + sign * dx / 2)
            y = max(0, min(image.height - 1, y))
            color = pixels[x, y]
            if color[3] < 150:
                color = pixels[u, max(top, min(bottom, y))]
            texture.putpixel((col, row), (*color[:3], 255))
    return texture, height


def log(mesh, material, x, y, height, phase):
    angles = [phase + k * math.tau / 6 for k in range(6)]
    directions = [(math.cos(a), math.sin(a), 0) for a in angles]
    shoulder = height - 0.235
    ring = [(x + RADIUS * dx, y + RADIUS * dy) for dx, dy, _ in directions]
    tip = (x + 0.012, y - 0.012, height)
    uv_x = [0.5 + 0.345 * (dx - dy) for dx, dy, _ in directions]
    cut = (height - shoulder) / height
    mesh.face([(*p, 0) for p in reversed(ring)], material, [(0.5, 1)] * 6)
    for i in range(6):
        j = (i + 1) % 6
        low_a, low_b = (*ring[i], 0), (*ring[j], 0)
        high_a, high_b = (*ring[i], shoulder), (*ring[j], shoulder)
        u_a, u_b = uv_x[i], uv_x[j]
        mesh.face(
            (low_a, low_b, high_b, high_a),
            material,
            ((u_a, 1), (u_b, 1), (u_b, cut), (u_a, cut)),
            (directions[i], directions[j], directions[j], directions[i]),
        )
        mesh.face((high_a, high_b, tip), material, ((u_a, cut), (u_b, cut), (0.5, 0)))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    variant = NAMES[name]
    if art_hash(values, image) != HASHES[variant]:
        raise ValueError(f"Original palisade art changed: {name}")
    mesh = Mesh()
    for direction, centers in SOURCE_RUNS[variant]:
        for i, source_x in enumerate(centers):
            material = f"raccoon_palisade_{variant}_{direction}_{i}"
            sign = {"W": -1, "N": 1, "post": 0}[direction]
            images[material], height = post_finish(image, source_x, sign)
            if direction == "W":
                x, y, phase = -0.5, 0.4 - 0.2 * i, math.pi / 6
            elif direction == "N":
                x, y, phase = -0.4 + 0.2 * i, -0.5, 0
            else:
                x, y, phase = -0.5, -0.5, 0
            log(mesh, material, x, y, height, phase)
    return mesh, "Six-sided pointed timber logs with source bark and rope lashing"
