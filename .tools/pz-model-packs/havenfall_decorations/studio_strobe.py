"""Physical studio strobe with source-measured tripod and supported flash head."""

from PIL import Image
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {"HavenFall-decorate-01_87", "HavenFall-decorate-01_95"}
PREFIX = "havenfall_measured_studio_flash_"
K = 78.383666


def point(u, v, z, reversed_source):
    if reversed_source:
        u = 126 - u
        v += 3.4
    difference = (u - 64) / 64
    depth = (v - 224 + K * z) / 32
    return ((depth + difference) / 2, (depth - difference) / 2, z)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    mirror = name.endswith("_95")
    palette = {
        "tube": (60, 65, 70),
        "steel": (125, 129, 131),
        "housing": (70, 84, 94),
        "lens": (194, 205, 211),
        "reflector": (175, 183, 193),
        "rubber": (43, 46, 48),
    }
    for key, color in palette.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*color, 255))
    mesh = Mesh()
    p = lambda u, v, z: point(u, v, z, mirror)

    def rod(a, b, width, material, sides=8):
        mesh.segment(a, b, width, PREFIX + material, sides=sides)

    mast = p(59.3, 223, 0.014)
    hub = (mast[0], mast[1], 0.503)
    tip = (mast[0], mast[1], 1.328)
    rod(mast, hub, 0.018, "tube")
    rod(hub, tip, 0.019, "steel")
    rod((mast[0], mast[1], 0.78), tip, 0.013, "steel")
    for at, width in ((0.487, 0.029), (0.905, 0.027), (1.315, 0.029)):
        rod(
            (mast[0], mast[1], at - 0.023),
            (mast[0], mast[1], at + 0.026),
            width,
            "housing",
        )
    for u, v, t in ((34.6, 216.7, 0.53), (99.4, 220.6, 0.57), (48.2, 241.9, 0.48)):
        foot = p(u, v, 0.017)
        rod(hub, foot, 0.013, "tube")
        brace = tuple(a + (b - a) * t for a, b in zip(hub, foot))
        rod((mast[0], mast[1], 0.030), brace, 0.0095, "steel", 6)
        x, y, _ = foot
        mesh.box(
            x - 0.020, x + 0.020, y - 0.020, y + 0.020, 0, 0.037, PREFIX + "rubber"
        )

    rear = p(49.8, 100.7, 1.535)
    middle = p(69.2, 113.3, 1.433)
    front = p(83.7, 122.8, 1.404)
    rod(rear, middle, 0.051, "housing", 12)
    rod(middle, front, 0.047, "tube", 11)
    for a, b, width, material in (
        ((48.0, 99.5, 1.537), (51.5, 101.7, 1.526), 0.073, "steel"),
        ((77.5, 118.0, 1.412), (82.1, 121.0, 1.399), 0.059, "reflector"),
        ((82.6, 121.9, 1.400), (85.5, 123.6, 1.392), 0.045, "housing"),
        ((66.0, 111.2, 1.457), (76.0, 116.5, 1.424), 0.059, "lens"),
    ):
        rod(p(*a), p(*b), width, material, 10)
    rod(tip, p(60.1, 112.7, 1.438), 0.021, "housing")
    mesh.ellipsoid(*p(58.3, 118.5, 1.354), 0.027, 0.025, 0.023, PREFIX + "steel", 8, 3)
    return (
        mesh,
        "Studio flash with a source-measured three-foot stand, telescoping mast, and real supported lens housing",
    )
