"""Source-fitted Willowbrook fixtures, equipment, and garden placeables."""

from . import equipment, garden, powered

MODELS = {
    name: model.make for model in (equipment, garden, powered) for name in model.NAMES
}


def make(owner, name, props, values, image, images, source_art=None):
    build = MODELS.get(name)
    if build is None:
        return None
    return build(owner, name, props, values, image, images, source_art)
