"""Finite wall signs and posters with the exact Melos surface artwork."""

from statistics import median

from PIL import Image, ImageFilter

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_wall_foliage.geometry import connected_edges
from havenfall_windows.geometry import store
from model_geometry import Mesh


OWNER = "melos_tiles_for_miles_pack"
WARNING_SIGNS = {6, 7, 14, 15, 30, 31, 38, 39, 46, 47, 119, 127}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER:
        return None
    wallpaper = name.startswith("melos_tiles_walls_special_03_")
    facing = "S" if wallpaper else props["Facing"]
    if facing not in {"E", "S"}:
        raise ValueError(f"Unobserved Melos print orientation for {name}")
    number = int(name.rsplit("_", 1)[1])
    sign = name.startswith("melos_tiles_shop_signs_02_")
    letters = sign and (85 <= number <= 87 or 93 <= number <= 111)
    shallow = not sign or number in WARNING_SIGNS
    thickness = 0.012 if shallow else (0.074 if letters else 0.046)
    ink = [pixel for pixel in image.getdata() if pixel[3] >= 128]
    tint = tuple(
        max(12, min(99, round(median(p[channel] for p in ink) * 0.47)))
        for channel in range(3)
    )
    painted = store(images, "melos_original_ink", finish(image, facing))
    backing = store(images, "melos_print_back", Image.new("RGBA", (1, 1), (*tint, 255)))
    mesh = Mesh()
    shape = image
    if wallpaper:
        shape = image.copy()
        mask = (
            image.getchannel("A")
            .filter(ImageFilter.MaxFilter(5))
            .filter(ImageFilter.MinFilter(5))
        )
        shape.putalpha(mask)
    add_panel(
        mesh,
        (connected_edges(shape) if wallpaper else _components(shape)),
        name,
        values,
        facing,
        -0.5 + thickness,
        -0.5,
        painted,
        backing,
        image.size,
    )
    if not mesh.faces or mesh.triangles() > 1500:
        raise ValueError(f"Melos printed surface exceeds the mesh budget: {name}")
    if letters:
        return (
            mesh,
            "Extruded wall lettering with open character gaps, original ink and a finite rear surface.",
        )
    if shallow:
        return (
            mesh,
            "Wall-seated paper or thin stock with an opaque backing and the original print.",
        )
    return (
        mesh,
        "Raised sign case with an original printed face and fitted wall-side backing.",
    )
