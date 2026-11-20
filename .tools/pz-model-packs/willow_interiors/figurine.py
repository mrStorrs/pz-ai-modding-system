"""Original painted figurines for decoration slots mislabeled as furniture."""

from begonia_furniture import chamfer, extrude_yz
from compare_furniture import source_grid_variants
from grid_layout import canonical_grid
from mesh_clip import partition
from model_geometry import Mesh
from raccoon_figurines.original_figurines import _figure, _palette
from willow_cabinet import _fit, measure

OWNER = "Willowbrook Bastion!"

ORIGINALS = {
    "zhb6_16": ("coat", "lean", (95, 116, 132), (40, 34, 35), (53, 56, 60)),
    "zhb6_19": ("jacket", "portrait", (124, 62, 50), (103, 69, 44), (57, 69, 83)),
    "zhb6_25": ("jacket", "stool", (66, 94, 114), (99, 97, 118), (113, 96, 68)),
    "zhb6_8": ("long", "satchel", (57, 106, 106), (88, 67, 52), (86, 105, 89)),
    "zhb6_7": ("jacket", "lean", (104, 59, 66), (55, 37, 36), (64, 72, 85)),
    "zhb6_6": ("apron", "portrait", (105, 83, 77), (52, 61, 45), (151, 147, 110)),
    "zhb6_62": ("jacket", "lean", (63, 76, 104), (125, 108, 110), (120, 97, 75)),
    "zhb7_4": ("coat", "hatter", (75, 75, 108), (83, 56, 91), (64, 70, 50)),
    "zhb7_38": ("jacket", "satchel", (68, 67, 122), (40, 50, 60), (84, 96, 93)),
    "zhb7_0": ("long", "portrait", (51, 76, 107), (104, 112, 128), (72, 98, 116)),
    "zhb7_40": ("coat", "satchel", (55, 95, 84), (91, 77, 64), (116, 126, 98)),
    "zhb7_8": ("long", "hatter", (101, 67, 122), (94, 48, 99), (185, 141, 117)),
    "zhb7_39": ("long", "portrait", (65, 84, 119), (67, 56, 74), (157, 150, 129)),
    "zhb8_60": ("jacket", "dance", (132, 91, 46), (60, 50, 45), (68, 87, 84)),
    "zhb8_56": ("apron", "dance", (117, 126, 67), (80, 93, 61), (131, 107, 138)),
    "zhb8_52": ("jacket", "dance", (140, 104, 61), (118, 98, 64), (45, 74, 83)),
    "zhb8_48": ("dress", "lean", (120, 62, 62), (152, 94, 62), (66, 98, 72)),
    "zhb8_46": ("jacket", "portrait", (74, 88, 130), (94, 81, 49), (95, 68, 59)),
    "zhb9_4": ("coat", "dance", (50, 107, 125), (69, 89, 88), (84, 90, 99)),
    "zhb9_0": ("jacket", "portrait", (63, 79, 130), (117, 84, 55), (72, 102, 118)),
    "zhb9_8": ("dress", "satchel", (153, 90, 99), (89, 96, 99), (111, 109, 83)),
}
from .source import DISPLAY_FIGURES, SOURCE, validate_source

MEMBERS = {name: group for group in DISPLAY_FIGURES for name in group}
NAMES = tuple(MEMBERS)
PROPS = {name: SOURCE[name][3] for name in MEMBERS}
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}


INSERTS = {"zhb7_0", "zhb7_1", "zhb7_2", "zhb7_4", "zhb7_5", "zhb7_6", "zhb6_18"}


def display_insert(mesh, name, mats):
    if name == "zhb6_18":
        chamfer(mesh, -0.158, 0.165, -0.19, 0.18, 0, 0.056, 0.018, mats["sole"])
        mesh.segment(
            (-0.124, -0.096, 0.043), (0.124, 0.082, 0.721), 0.043, mats["metal"], 10
        )
        mesh.segment(
            (-0.026, -0.02, 0.300), (0.105, 0.093, 0.508), 0.026, mats["brass"], 8
        )
        return
    mesh.box(-0.24, 0.23, -0.102, 0.123, 0, 0.034, mats["sole"])
    if name in {"zhb7_4", "zhb7_5", "zhb7_6"}:
        for offset in (-0.16, 0.022, 0.144):
            mesh.segment(
                (offset * 0.35, 0.007, 0.03),
                (offset, -0.08, 0.287),
                0.025,
                mats["wood"],
                8,
            )
            mesh.segment(
                (offset, -0.08, 0.269),
                (offset + 0.085, 0.01, 0.522),
                0.023,
                mats["brass"],
                8,
            )
            mesh.ellipsoid(
                offset + 0.059, -0.005, 0.473, 0.081, 0.029, 0.089, mats["cloth"], 12, 5
            )
    else:
        for offset in (-0.16, 0.0, 0.16):
            extrude_yz(
                mesh,
                offset - 0.074,
                offset + 0.078,
                [
                    (-0.108, 0.018),
                    (0.093, 0.018),
                    (0.164, 0.479),
                    (0.14, 0.599),
                    (-0.065, 0.648),
                    (-0.125, 0.513),
                ],
                mats["cloth"],
            )
            mesh.segment(
                (offset, -0.067, 0.60), (offset, 0.12, 0.573), 0.016, mats["metal"], 8
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in MEMBERS:
        return None
    p = props.get("_SourceProperties", props)
    validate_source(name, p, values, image, MEMBERS[name], source_art)
    facing = p.get("Facing", "S")
    group = MEMBERS[name]
    anchor = group[0]
    style, mode, coat, hair, bottom = ORIGINALS[anchor]
    if name == "zhb6_5":
        mode = "portrait"
    mates = {
        n: {"properties": PROPS[n]}
        for n in group
        if PROPS[n].get("Facing", "S") == facing and "SpriteGridPos" in PROPS[n]
    }
    chosen = (
        [name]
        if "SpriteGridPos" not in p
        else next(g for g in source_grid_variants(list(mates), mates) if name in g)
    )
    positions = {
        n: tuple(map(int, PROPS[n].get("SpriteGridPos", "0,0").split(",")))
        for n in chosen
    }
    m = Mesh()
    mats = _palette(images, "willow_" + anchor, coat, hair, bottom)
    if name in INSERTS:
        display_insert(m, name, mats)
    else:
        _figure(m, style, mode, mats)
    args = dict(p, _GridCells=tuple(positions.values()))
    _, canonical = canonical_grid(args)
    ox = sum(x for x, y in canonical) / len(canonical)
    oy = sum(y for x, y in canonical) / len(canonical)
    m = m.transformed(dx=ox, dy=oy).transformed(ROTATION[facing])
    boxes = []
    for n, (x, y) in positions.items():
        if n == name:
            v, im = values, image
        else:
            v, im = source_art[n]
        l, t, r, b = measure(im, v)
        boxes.append(
            (l + 64 * (x - y), t + 32 * (x + y), r + 64 * (x - y), b + 32 * (x + y))
        )
    limits = tuple(
        func(r[i] for r in boxes) for i, func in enumerate((min, min, max, max))
    )
    m = _fit(m, limits)
    x, y = positions[name]
    m = partition(m.transformed(dx=-x, dy=-y), args)
    label = (
        "Original Willowbrook sculpted accessory on a shallow display base"
        if name in INSERTS
        else "Original Willowbrook painted display figurine with distinct clothing and accessories"
    )
    return m, label
