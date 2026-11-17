"""Preserve separate gun-case families whose original S/E artwork is identical."""

from raccoon_hazard_case import make as rack

PAIRS = {
    f"shisan_furniture_3_{i}": f"shisan_furniture_3_{92+i%2}"
    for i in (80, 81, 84, 85, 88, 89)
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in PAIRS:
        return None
    if source_art is None:
        raise ValueError("Shared hazard rack requires original artwork")
    base = int(name.rsplit("_", 1)[1]) // 2 * 2
    for index in (base, base + 1):
        alias = f"shisan_furniture_3_{index}"
        original = PAIRS[alias]
        if alias not in source_art or original not in source_art:
            raise ValueError("Shared hazard rack requires both original facings")
        a, x = source_art[alias]
        b, y = source_art[original]
        if a[2:] != b[2:] or x.size != y.size or x.tobytes() != y.tobytes():
            raise ValueError("Hazard rack artwork diverged: " + alias)
    return rack(owner, PAIRS[name], props, values, image, images, source_art)
