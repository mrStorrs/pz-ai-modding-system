"""Source-matched splayed wooden stool for HavenFall ESHF_flowershopwooden2."""

from PIL import Image

from match_semantics import art_hash
from model_geometry import Mesh

PREFIX = "hf_wallvines02_62_"
SPRITES = {
    "HavenFall-f_wallvines-02_62": (
        "S",
        "12dd9dcd20767b15c1236fff87e1d81cda0d622fbfaa0bc2075c2150c0593688",
    ),
    "HavenFall-f_wallvines-02_63": (
        "E",
        "7fdd3b9f121cd064db579866fd12ba9b52069087b5d365f28d4a7f75c06f1891",
    ),
}
PALETTE = {
    "top_light": (196, 166, 130),
    "top": (182, 148, 112),
    "top_dark": (158, 126, 92),
    "leg_light": (174, 142, 106),
    "leg": (160, 128, 92),
    "leg_dark": (128, 102, 76),
    "brace": (126, 98, 72),
}


def _material(images, name):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), (*PALETTE[name], 255))
    return key


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _leg(mesh, sx, sy, material):
    z_top = 0.398
    top_xy = 0.153
    foot_xy = 0.195
    top_r = 0.039
    foot_r = 0.030
    bottom = []
    top = []
    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        bottom.append((sx * foot_xy + dx * foot_r, sy * foot_xy + dy * foot_r, 0.0))
        top.append((sx * top_xy + dx * top_r, sy * top_xy + dy * top_r, z_top))
    mesh.face(list(reversed(bottom)), material)
    mesh.face(top, material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def _stool(facing):
    mesh = Mesh()
    mats = {name: PREFIX + name for name in PALETTE}
    plank_edges = (-0.19, -0.095, 0.0, 0.095, 0.19)
    plank_materials = (mats["top_light"], mats["top"], mats["top_dark"], mats["top"])
    for i, (lo, hi) in enumerate(zip(plank_edges, plank_edges[1:])):
        gap = 0.002
        _box(mesh, (-0.19, 0.19, lo + gap, hi - gap, 0.398, 0.463), plank_materials[i])

    for sx in (-1, 1):
        for sy in (-1, 1):
            _leg(mesh, sx, sy, mats["leg"] if sx == sy else mats["leg_dark"])

    apron_z0, apron_z1 = 0.338, 0.398
    apron_edge = 0.15
    apron_half = 0.026
    _box(
        mesh,
        (
            -apron_edge,
            apron_edge,
            -apron_edge - apron_half,
            -apron_edge + apron_half,
            apron_z0,
            apron_z1,
        ),
        mats["leg_dark"],
    )
    _box(
        mesh,
        (
            -apron_edge,
            apron_edge,
            apron_edge - apron_half,
            apron_edge + apron_half,
            apron_z0,
            apron_z1,
        ),
        mats["leg"],
    )
    _box(
        mesh,
        (
            -apron_edge - apron_half,
            -apron_edge + apron_half,
            -apron_edge,
            apron_edge,
            apron_z0,
            apron_z1,
        ),
        mats["leg"],
    )
    _box(
        mesh,
        (
            apron_edge - apron_half,
            apron_edge + apron_half,
            -apron_edge,
            apron_edge,
            apron_z0,
            apron_z1,
        ),
        mats["leg_dark"],
    )

    rail_z0, rail_z1 = 0.145, 0.195
    rail_pos = 0.197
    rail_half = 0.024
    _box(
        mesh,
        (
            -rail_pos,
            rail_pos,
            -rail_pos - rail_half,
            -rail_pos + rail_half,
            rail_z0,
            rail_z1,
        ),
        mats["brace"],
    )
    _box(
        mesh,
        (
            -rail_pos,
            rail_pos,
            rail_pos - rail_half,
            rail_pos + rail_half,
            rail_z0,
            rail_z1,
        ),
        mats["brace"],
    )
    _box(
        mesh,
        (
            -rail_pos - rail_half,
            -rail_pos + rail_half,
            -rail_pos,
            rail_pos,
            rail_z0,
            rail_z1,
        ),
        mats["brace"],
    )
    _box(
        mesh,
        (
            rail_pos - rail_half,
            rail_pos + rail_half,
            -rail_pos,
            rail_pos,
            rail_z0,
            rail_z1,
        ),
        mats["brace"],
    )

    if facing == "E":
        rotated = Mesh()
        for points, material, uv in mesh.faces:
            rotated.face([(-p[1], p[0], p[2]) for p in points], material, uv)
        mesh = rotated
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in SPRITES:
        return None
    facing, expected_hash = SPRITES[name]
    if tuple(values[-2:]) != (128, 256) or tuple(values[2:4]) != (56, 64):
        raise ValueError(f"Unexpected source packing for {name}")
    if (
        props.get("Facing"),
        props.get("GroupName"),
        props.get("CustomName"),
        props.get("Surface"),
    ) != (facing, "ESHF_flowershopwooden2", "seat", "10"):
        raise ValueError(f"Unexpected source metadata for {name}")
    if art_hash(values, image) != expected_hash:
        raise ValueError(f"Restored source artwork changed for {name}")
    for material in PALETTE:
        _material(images, material)
    mesh = _stool(facing)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}")
    return (
        mesh,
        f"Four-leg splayed wooden stool with four top boards, apron rails, and a lower stretcher ring; Facing={facing}.",
    )
