"""Build the four source-mapped sections of the RMSGT wall graphic."""

from model_geometry import Mesh
from PIL import Image

OWNER = "Estate 39"
NAMES = tuple(f"robin_light_{index}" for index in range(32, 36))
PREFIX = "estate_robin_light_32_"
WALL = -0.5
SURFACE = -0.495
CAMERA_K = 78.383666


PADDING = 12


def _padded_art(name, artwork):
    index = NAMES.index(name)
    data, image = artwork[name]
    width, height = image.size
    origin = (index * 64 + data[4], index * 32 + data[5])
    padded = Image.new("RGBA", (width + 2 * PADDING, height + 2 * PADDING))
    # Neighboring strokes must continue across the atlas gutter at lower mip levels.
    for i, section in enumerate(NAMES):
        values, tile = artwork[section]
        x = PADDING + i * 64 + values[4] - origin[0]
        y = PADDING + i * 32 + values[5] - origin[1]
        padded.paste(tile, (x, y))
    return padded


def _point(u, v):
    y = SURFACE
    x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / CAMERA_K
    return x, y, z


def _uv(px, py, width, height):
    return (px + PADDING - 0.5) / (width + 2 * PADDING - 1), (py + PADDING - 0.5) / (
        height + 2 * PADDING - 1
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") != "S" or props.get("attachedN") is None:
        raise ValueError(f"Unexpected facing or attachment for {name}: {props}")
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    if (canvas_w, canvas_h) != (128, 256) or image.size != (width, height):
        raise ValueError(f"Unexpected packed source dimensions for {name}: {values}")

    pixels = image.convert("RGBA")
    if pixels.getchannel("A").getbbox() is None:
        raise ValueError(f"Source art is empty for {name}")
    art_key = PREFIX + name + "_art"
    images.setdefault(art_key, _padded_art(name, source_art))

    # The transparent print has no visible frame or backing in the source.
    # Its rear edge contacts the native north-wall plane at y=-0.5.
    x0, y0 = 0.0, 0.0
    x1, y1 = float(width), float(height)
    uv = [
        _uv(x0, y0, width, height),
        _uv(x1, y0, width, height),
        _uv(x1, y1, width, height),
        _uv(x0, y1, width, height),
    ]
    front = [
        _point(ox + x0, oy + y0),
        _point(ox + x1, oy + y0),
        _point(ox + x1, oy + y1),
        _point(ox + x0, oy + y1),
    ]
    back = [(x, WALL, z) for x, _, z in front]
    mesh = Mesh()
    # This ordering faces +Y, toward the room; the rear face closes the sheet.
    mesh.face(front, art_key, uv)
    mesh.face(list(reversed(back)), art_key, list(reversed(uv)))
    for index in range(4):
        nxt = (index + 1) % 4
        mesh.face(
            [front[index], back[index], back[nxt], front[nxt]],
            art_key,
            [uv[index], uv[index], uv[nxt], uv[nxt]],
        )

    wall_contact = min(point[1] for point in back)
    if abs(wall_contact - WALL) > 1e-9:
        raise ValueError(f"{name} misses its wall support plane: {wall_contact}")
    return (
        mesh,
        "thin transparent source-printed wall sign section contacting attachedN wall plane",
    )
