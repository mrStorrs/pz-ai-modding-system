"""The second magazine-rack family shares verified identical reference artwork."""

from raccoon_magazine_entertainment import make as display

NAMES = {f"shisan_furniture_2_{i}" for i in range(56, 60)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Shared rack requires both verified source artwork families")
    for index in range(48, 52):
        original = source_art.get(f"shisan_furniture_2_{index}")
        alias = source_art.get(f"shisan_furniture_2_{index+8}")
        if original is None or alias is None:
            raise ValueError("Shared rack requires all four original and alias facings")
        a, x = original
        b, y = alias
        if a[2:] != b[2:] or x.size != y.size or x.tobytes() != y.tobytes():
            raise ValueError(f"Rack artwork diverged: {index} versus {index+8}")
    index = int(name.rsplit("_", 1)[1]) - 8
    return display(
        owner,
        f"shisan_furniture_2_{index}",
        props,
        values,
        image,
        images,
        {"shisan_furniture_2_48": source_art["shisan_furniture_2_56"]},
    )
