"""Source-fitted Willowbrook fixtures, equipment, and garden placeables."""

from math import sqrt

from . import equipment, garden, powered

MODELS = {
    name: model.make for model in (equipment, garden, powered) for name in model.NAMES
}


def make(owner, name, props, values, image, images, source_art=None):
    build = MODELS.get(name)
    if build is None:
        return None
    result = build(owner, name, props, values, image, images, source_art)
    if result is None:
        return None
    mesh, description = result
    original = props.get("_SourceProperties", props)
    if {"IsTableTop", "IsSurfaceOffset"} <= original.keys():
        # Keep the authored floor anchor after Zomboid subtracts the sprite's Surface.
        height = int(original.get("Surface", "0"))
        if height:
            mesh = mesh.transformed(dz=height * sqrt(6) / 96)
    return mesh, description
