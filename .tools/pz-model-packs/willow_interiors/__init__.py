"""Source-fitted furniture and original sculptural display figurines."""

from . import seating, figurine

NAMES = seating.NAMES + figurine.NAMES


def make(owner, name, props, values, image, images, source_art=None):
    if name in seating.MEMBERS:
        return seating.make(owner, name, props, values, image, images, source_art)
    return figurine.make(owner, name, props, values, image, images, source_art)
