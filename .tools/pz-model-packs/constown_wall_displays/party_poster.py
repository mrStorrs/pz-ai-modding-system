"""Source-fitted, wall-contacted party posters."""

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
POSTERS = {
    "pineville_tiles_01_68": {
        "facing": "E",
        "corners": ((9, 112), (45, 93), (52, 164), (10, 183)),
    },
    "pineville_tiles_01_69": {
        "facing": "S",
        "corners": ((82, 98), (115, 117), (117, 172), (77, 153)),
    },
}
MATERIAL_PREFIX = "constown_party_poster_"
WALL = -0.5
THICKNESS = 0.02


def _canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _median(pixels):
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))


def _texture(source, fallback):
    pixels = [
        p[:3]
        for p in source.getdata()
        if p[3] >= 220 and min(p[:3]) > 85 and max(p[:3]) - min(p[:3]) < 75
    ]
    if not pixels:
        raise ValueError("Poster source has no opaque paper-finish samples")
    paper = _median(pixels)
    opaque = Image.new("RGBA", source.size, paper + (255,))
    opaque.alpha_composite(source)
    opaque.putalpha(Image.new("L", source.size, 255))
    edge_pixels = [
        source.getpixel((x, y))[:3]
        for x in range(source.width)
        for y in range(source.height)
        if source.getpixel((x, y))[3] >= 220 and max(source.getpixel((x, y))[:3]) < 170
    ]
    edge = _median(edge_pixels) if edge_pixels else fallback
    return opaque, edge, paper


def _world(pixel, facing, plane):
    u, v = pixel
    if facing == "S":
        y = plane
        x = y + (u - 64) / 64
    else:
        x = plane
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / 78.383666
    return (x, y, z)


def _uv(pixel):
    x, y = pixel
    return ((x - 0.5) / 127, (y - 0.5) / 255)


def _part(mesh, points, material, uv):
    mesh.face(points, material, uv)


def _poster(mesh, facing, corners, texture_key, edge_key, back_key):
    front_plane = WALL + THICKNESS
    front = [_world(p, facing, front_plane) for p in corners]
    back = [_world(p, facing, WALL) for p in corners]
    uv = [_uv(p) for p in corners]
    _part(mesh, front, texture_key, uv)
    _part(mesh, list(reversed(back)), back_key, [(0, 0), (0, 1), (1, 1), (1, 0)])
    for index in range(4):
        nxt = (index + 1) % 4
        edge_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        _part(
            mesh, [front[nxt], front[index], back[index], back[nxt]], edge_key, edge_uv
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in POSTERS:
        return None
    spec = POSTERS[name]
    if props.get("Facing") != spec["facing"] or props.get("MoveType") != "WallObject":
        raise ValueError(f"Unexpected poster facing or mounting metadata for {name}")
    texture_key = MATERIAL_PREFIX + "print_" + name
    edge_key = MATERIAL_PREFIX + "edge_" + name
    back_key = MATERIAL_PREFIX + "back_" + name
    if texture_key not in images:
        source = _canvas(values, image)
        print_texture, edge, paper = _texture(source, (115, 99, 81))
        images[texture_key] = print_texture
        images[edge_key] = Image.new("RGBA", (8, 8), edge + (255,))
        images[back_key] = Image.new("RGBA", (8, 8), paper + (255,))
    mesh = Mesh()
    _poster(mesh, spec["facing"], spec["corners"], texture_key, edge_key, back_key)
    return (
        mesh,
        f"Finite printed party poster with {spec['facing']}-wall board thickness and rear contact at -0.5",
    )
