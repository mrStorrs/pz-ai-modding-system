"""Recessed, finite glass panes in the exact Melos rustic sash profiles."""

from collections import Counter
from statistics import median

from PIL import Image, ImageFilter

from havenfall_fanzong_wall_art import _components
from havenfall_windows.geometry import albedo, indexed_mask, solid, store
from model_geometry import Mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "melos_tiles_for_miles_pack" or not name.startswith(
        "melos_tiles_windows_03_"
    ):
        return None
    facing = "W" if "attachedW" in props else "N"
    alpha = image.getchannel("A")
    frame = _components(indexed_mask(alpha, lambda a: a >= 165))
    wood = [p[:3] for p in image.getdata() if p[3] >= 166]
    tint = tuple(round(median(p[i] for p in wood) * 0.75) for i in range(3))
    front = store(images, "melos_rustic_paint", albedo(image, lambda a: 255))
    trim = store(images, "melos_rustic_edges", Image.new("RGBA", (1, 1), (*tint, 255)))
    mesh = Mesh()
    for group in frame:
        solid(mesh, group, name, facing, values, *image.size, -0.442, -0.5, front, trim)

    opacity = Counter(a for a in alpha.getdata() if 45 <= a <= 145).most_common(1)[0][0]
    pane_mask = indexed_mask(alpha, lambda a: abs(a - opacity) <= 12)
    overlap = pane_mask.getchannel("A").filter(ImageFilter.MaxFilter(3))
    glass = _components(indexed_mask(overlap, lambda a: a > 0))
    pane = store(images, "melos_rustic_panes", albedo(image, lambda a: min(opacity, a)))
    seal = store(
        images,
        "melos_rustic_glass_edges",
        Image.new("RGBA", (1, 1), (79, 112, 125, opacity)),
    )
    for i, group in enumerate(glass):
        if len(group) >= 18:
            depth = -0.466 + i * 0.00019
            solid(
                mesh,
                group,
                name,
                facing,
                values,
                *image.size,
                depth,
                depth - 0.010,
                pane,
                seal,
            )
    return (
        mesh,
        "Weathered white rustic window with finite rails, stiles and individual recessed translucent panes.",
    )
