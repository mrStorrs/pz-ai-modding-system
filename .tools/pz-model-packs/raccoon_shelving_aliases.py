"""Separate furniture IDs with source-verified identical shelving artwork."""

from raccoon_supermarket_shelves3 import make as timber
from raccoon_supermarket_shelves5 import make as steel

PAIRS = {
    "shisan_furniture_2_24": "shisan_furniture_2_6",
    "shisan_furniture_2_25": "shisan_furniture_2_7",
    "shisan_furniture_2_32": "shisan_furniture_2_28",
    "shisan_furniture_2_33": "shisan_furniture_2_29",
    "shisan_furniture_2_36": "shisan_furniture_2_28",
    "shisan_furniture_2_37": "shisan_furniture_2_29",
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in PAIRS:
        return None
    if source_art is None:
        raise ValueError("Aliased shelves require both source families")
    targets = (
        (24, 25)
        if name in {"shisan_furniture_2_24", "shisan_furniture_2_25"}
        else (32, 33, 36, 37)
    )
    for index in targets:
        alias = f"shisan_furniture_2_{index}"
        original = PAIRS[alias]
        if alias not in source_art or original not in source_art:
            raise ValueError("Aliased shelves require every original facing")
        a, x = source_art[alias]
        b, y = source_art[original]
        if a[2:] != b[2:] or x.size != y.size or x.tobytes() != y.tobytes():
            raise ValueError("Shelving artwork diverged: " + alias)
    fn = timber if name in {"shisan_furniture_2_24", "shisan_furniture_2_25"} else steel
    return fn(owner, PAIRS[name], props, values, image, images, source_art)
