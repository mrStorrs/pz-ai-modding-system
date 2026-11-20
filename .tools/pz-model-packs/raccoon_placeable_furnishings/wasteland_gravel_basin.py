"""Build the two source orientations of a hollow yellow gravel skip."""

from pathlib import Path
from PIL import Image

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
from model_geometry import Mesh

NAMES = {"shisan_wasteland_96", "shisan_wasteland_97"}
PREFIX = "wasteland_gravel_basin_"


def _mat(images, name, color):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(color) + (255,))
    return key


def _basin(mesh, paint, inside, edge, outer_patch, inner_patch, variant):
    n = 8

    def loop(hx, hy, cut, z):
        return [
            (-hx + cut, -hy, z),
            (hx - cut, -hy, z),
            (hx, -hy + cut, z),
            (hx, hy - cut, z),
            (hx - cut, hy, z),
            (-hx + cut, hy, z),
            (-hx, hy - cut, z),
            (-hx, -hy + cut, z),
        ]

    ob = loop(0.36, 0.33, 0.06, 0.055)
    ot = loop(0.50, 0.45, 0.075, 0.44)
    it = loop(0.455, 0.405, 0.065, 0.415)
    ib = loop(0.295, 0.255, 0.045, 0.125)
    for i in range(n):
        j = (i + 1) % n
        outer_mark = 6 if variant == 96 else 2
        inner_mark = 0 if variant == 96 else 2
        mesh.face(
            [ob[i], ob[j], ot[j], ot[i]],
            outer_patch if i == outer_mark else paint,
            [(0, 0), (1, 0), (1, 1), (0, 1)] if i == outer_mark else None,
        )
        mesh.face([ot[i], ot[j], it[j], it[i]], edge)
        mesh.face(
            [it[i], it[j], ib[j], ib[i]],
            inner_patch if i == inner_mark else inside,
            [(0, 0), (1, 0), (1, 1), (0, 1)] if i == inner_mark else None,
        )
    mesh.face(list(reversed(ob)), paint)
    mesh.face(ib, inside)


def _sampled_yellow(images, source_art):
    key = PREFIX + "weathered_yellow_paint"
    if key in images:
        return key
    art = source_art["shisan_wasteland_96"][1]
    tile = art.crop((56, 62, 90, 90)).resize((32, 32), Image.Resampling.BILINEAR)
    base = Image.new("RGBA", tile.size, (134, 94, 20, 255))
    base.alpha_composite(tile)
    tile = base
    images[key] = tile
    return key


def _scale_xy(mesh, factor):
    scaled = Mesh()
    for points, material, uv in mesh.faces:
        scaled.face([(x * factor, y * factor, z) for x, y, z in points], material, uv)
    return scaled


def _hazard(images, paint, position):
    key = PREFIX + f"red_white_hazard_{position:.2f}"
    if key in images:
        return key
    tile = paint.resize((32, 32), Image.Resampling.BILINEAR)
    px = tile.load()
    for y in range(8, 24):
        center = round(position * 31)
        for x in range(center - 1, center + 2):
            if (y + (x - 16) // 2) % 12 < 6:
                px[x, y] = (149, 44, 33, 255)
            else:
                px[x, y] = (192, 177, 131, 255)
    images[key] = tile
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if (
        props.get("Facing") != "S"
        or props.get("GroupName") != "Gravel"
        or props.get("CustomName") != "Basin"
        or props.get("container") != "stoneshelves"
    ):
        raise ValueError("Gravel basin metadata changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both exact basin source facings are required")
    paint = _sampled_yellow(images, source_art)
    inside = _mat(images, "interior_shadow", (111, 79, 28))
    edge = _mat(images, "folded_rim", (177, 132, 48))
    outer = _hazard(images, images[paint], 0.10)
    inner = _hazard(images, images[paint], 0.30 if name.endswith("_96") else 0.75)
    mesh = Mesh()
    _basin(mesh, paint, inside, edge, outer, inner, int(name.rsplit("_", 1)[1]))
    feet = _mat(images, "support_feet", (130, 95, 33))
    for x in (-0.325, 0.325):
        for y in (-0.29, 0.29):
            mesh.box(x - 0.055, x + 0.055, y - 0.055, y + 0.055, 0, 0.095, feet)
    if name == "shisan_wasteland_97":
        mesh = mesh.transformed(180)
    mesh = _scale_xy(mesh, 1.10).transformed(dx=-0.04, dy=-0.04)
    return (
        mesh,
        "Open tapered steel gravel basin with sampled yellow paint, folded rim, empty deep interior, two source-placed hazard stripes and four grounded supports",
    )
