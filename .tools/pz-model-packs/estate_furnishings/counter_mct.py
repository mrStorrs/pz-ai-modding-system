from . import media_counter

NAMES = {f"robin_furniture01_{index}" for index in range(56, 64)}


def make(owner, name, props, values, image, images, source_art=None):
    if name in NAMES:
        return media_counter.make(owner, name, props, values, image, images, source_art)
    return None
