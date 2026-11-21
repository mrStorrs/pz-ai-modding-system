"""Short-partition Estate 39 Ro-MG ASR-H and ASR-R workbenches."""

from estate_tabletop.light_arsenal_counter_s import build_counter


NAMES = {
    f"robin_furniture_light01_{index}": family
    for index, family in ((42, "R"), (43, "R"), (44, "H"), (45, "H"))
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    return build_counter(name, props, values, image, images, NAMES[name])
