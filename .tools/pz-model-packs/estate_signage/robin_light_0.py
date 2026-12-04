"""Colored finish of the Estate 39 wall-mounted globe string."""

from .robin_light_8 import make as build_globe_string

NAMES = frozenset(f"robin_light_{index}" for index in range(4))


def make(owner, name, props, values, image, images, source_art=None):
    if name not in NAMES:
        return None
    return build_globe_string(owner, name, props, values, image, images, source_art)
