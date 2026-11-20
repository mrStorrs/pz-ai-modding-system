"""Two presentations of the standing timber Gatehouse sign."""

from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from model_geometry import Mesh

NAMES = {"shisan_resident_28", "shisan_resident_29"}
K = 78.383666


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    paint = f"{name}_wood_grain"
    matte = f"{name}_worn_edges"
    images[paint] = finish(image, "S")
    images[matte] = Image.new("RGBA", (1, 1), (85, 69, 50, 255))
    profile = image.copy()
    profile.putalpha(image.getchannel("A").point(lambda a: 255 if a >= 112 else 0))
    groups = _components(profile)
    bottom = max(y for points in groups for _, y in points) + 1
    feet = [x for points in groups for x, y in points if y >= bottom - 3]
    center = (max(feet) + min(feet)) / 2 + values[4]
    offset = (bottom + values[5] - 224 - (center - 64) * 0.5) / 64
    room = Mesh()
    add_panel(
        room,
        groups,
        name,
        values,
        "S",
        offset + 0.006,
        offset - 0.075,
        paint,
        matte,
        image.size,
    )
    x = offset + (center - 64) / 64
    root = Mesh()
    root.box(x - 0.041, x + 0.041, offset - 0.071, offset + 0.008, 0, 0.071, matte)
    room.add(root)
    return (
        room,
        "Standing wood post with source-shaped signboard and original painted text on a finite face",
    )
