"""Observed dark-wood bookcase with three supported open storage bays."""

from statistics import median
from PIL import Image
from erikas_white_shelves import build_bookcase

NAMES = {f"furniture_shelving_erika_01_{i}" for i in range(4)}
FACINGS = {
    f"furniture_shelving_erika_01_{i}": f for i, f in enumerate(("S", "E", "W", "N"))
}
OFFSETS = {
    f"furniture_shelving_erika_01_{i}": p
    for i, p in enumerate(
        ((0, 0, 0), (-0.0234375, 0.0078125, 0), (0, 0, 0), (-0.015625, 0.015625, 0))
    )
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Erikas_Tiles" or name not in NAMES:
        return None
    if (
        props.get("Facing") != FACINGS[name]
        or props.get("GroupName") != "Dark"
        or props.get("CustomName") != "Shelves"
    ):
        raise ValueError("Dark shelf source changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four dark-wood views required")
    v, im = source_art["furniture_shelving_erika_01_0"]
    full = Image.new("RGBA", (128, 256))
    full.alpha_composite(im, (v[4], v[5]))
    crop = full.crop((102, 94, 116, 190))
    pixels = [q[:3] for q in crop.getdata() if q[3] >= 220]
    if not pixels:
        raise ValueError("No observed outer-side dark wood")
    fallback = tuple(
        min(255, round(median(q[i] for q in pixels) / 0.755)) for i in range(3)
    ) + (255,)
    m = build_bookcase(
        name,
        images,
        source_art,
        NAMES,
        OFFSETS,
        "erikas_dark_parent_",
        FACINGS,
        fallback,
    )
    return (
        m,
        "Joined dark-wood bookcase with three real bays, source-observed interior and rear grain, finite floor support; hidden rear construction inferred",
    )
