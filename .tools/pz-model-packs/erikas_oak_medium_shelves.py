"""Observed two-bay medium oak bookcase with joined source-shaped boards."""

from statistics import median
from PIL import Image
from erikas_white_shelves import build_bookcase

NAMES = {f"furniture_shelving_erika_01_{i}" for i in range(116, 120)}
FACINGS = {
    f"furniture_shelving_erika_01_{116+i}": f
    for i, f in enumerate(("S", "E", "W", "N"))
}
OFFSETS = {
    f"furniture_shelving_erika_01_{116+i}": p
    for i, p in enumerate(
        ((0, 0, 0), (-0.0234375, 0.0078125, 0), (0, 0, 0), (-0.015625, 0.015625, 0))
    )
}


def boxes():
    x0, x1 = -0.476, 0.476
    inner0, inner1 = -0.392, 0.392
    rear, back, front = -0.430, -0.290, 0.023
    return [
        (x0, inner0, rear, front, 0, 1.480),
        (inner1, x1, rear, front, 0, 1.480),
        (inner0, inner1, rear, front, 0, 0.105),
        (inner0, inner1, rear, front, 1.425, 1.480),
        (inner0, inner1, rear, back, 0.105, 1.425),
        (inner0, inner1, back, front, 0.700, 0.755),
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Erikas_Tiles" or name not in NAMES:
        return None
    if (
        props.get("Facing") != FACINGS[name]
        or props.get("GroupName") != "Oak"
        or props.get("CustomName") != "Medium Shelves"
    ):
        raise ValueError("Oak source identity changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four oak views required")
    v, im = source_art["furniture_shelving_erika_01_116"]
    full = Image.new("RGBA", (128, 256))
    full.alpha_composite(im, (v[4], v[5]))
    pixels = [q[:3] for q in full.crop((101, 127, 116, 214)).getdata() if q[3] >= 220]
    if not pixels:
        raise ValueError("No observed opaque oak side")
    fallback = tuple(
        min(255, round(median(q[i] for q in pixels) / 0.755)) for i in range(3)
    ) + (255,)
    m = build_bookcase(
        name,
        images,
        source_art,
        NAMES,
        OFFSETS,
        "erikas_oak_parent_",
        FACINGS,
        fallback,
        boxes(),
    )
    return (
        m,
        "Joined two-bay medium oak bookcase, one real central shelf, observed grain from all four facings, closed rear and finite grounded base; hidden construction inferred",
    )
