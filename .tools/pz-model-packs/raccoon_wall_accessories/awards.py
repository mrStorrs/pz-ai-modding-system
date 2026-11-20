"""Source-fitted plaques and hanging items on the Stars office wall."""

from statistics import median

from PIL import Image, ImageFilter

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_windows.geometry import store
from model_geometry import Mesh

NAMES = {f"shisan_rpd5_{i}" for i in (50, 51, 52, 53)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props["Facing"]
    paint = store(images, "raccoon_award_face", finish(image, facing))
    colors = [color for color in image.getdata() if color[3] > 180]
    color = tuple(round(median(p[i] for p in colors) * 0.53) for i in range(3))
    edge = store(images, "raccoon_award_edge", Image.new("RGBA", (1, 1), (*color, 255)))
    silhouette = image.copy()
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 100 else 0)
    silhouette.putalpha(
        alpha.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    )
    mesh = Mesh()
    groups = _components(silhouette)
    for group in groups:
        bottom = max(y for _, y in group)
        tall = bottom - min(y for _, y in group) > image.height * 0.32
        hanging = bottom > image.height * 0.76 and tall
        thickness = 0.109 if hanging else 0.041
        add_panel(
            mesh,
            (group,),
            name,
            values,
            facing,
            -0.5 + thickness,
            -0.5,
            paint,
            edge,
            image.size,
        )
    return (
        mesh,
        "Wall-seated certificates and plaques with deeper relief for the hanging office accessories",
    )
