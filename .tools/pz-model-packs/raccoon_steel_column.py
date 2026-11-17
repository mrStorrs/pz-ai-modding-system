"""Rusty open-section structural columns with real splice plates and fasteners."""

import math
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_4_14", "shisan_furniture_4_15"}
PREFIX = "steel_column_"


def bolt(mesh, x, y, z, radius, depth, key, sides):
    rings = [
        [
            (
                x + radius * math.cos(i * math.tau / sides),
                yy,
                z + radius * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ]
        for yy in (y, y + depth)
    ]
    mesh.face(rings[0], key, [(0.5, 0.5)] * sides)
    mesh.face(rings[1][::-1], key, [(0.5, 0.5)] * sides)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [rings[0][i], rings[1][i], rings[1][j], rings[0][j]], key, [(0.5, 0.5)] * 4
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    rust = PREFIX + "source_rust"
    if rust not in images:
        art = source_art.get("shisan_furniture_4_14") if source_art else None
        reference = art[1] if art else image
        # E has mirrored flange layout, so its fallback crop uses the left flange.
        crop = (54, 45, 69, 185) if art or name.endswith("_14") else (8, 45, 23, 185)
        patch = reference.crop(crop).convert("RGBA")
        if min(patch.getchannel("A").getdata()) < 240:
            raise ValueError("Rust crop crosses transparent source margin")
        images[rust] = patch
    edge = PREFIX + "worn_edges"
    if edge not in images:
        reference = source_art["shisan_furniture_4_14"][1] if source_art else image
        patch = reference.crop(
            (42, 44, 43, 190)
            if source_art or name.endswith("_14")
            else (36, 44, 39, 190)
        ).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Column edge crop crosses source alpha")
        images[edge] = patch
    plate = material(images, PREFIX + "splice_plates", (86, 52, 42))
    washer = material(images, PREFIX + "washers", (76, 79, 71))
    steel = material(images, PREFIX + "hex_heads", (144, 145, 135))
    m = Mesh()
    h = 2.69
    # Two wide flanges and the narrow central web leave both channels physically open.
    for x in (-0.30, 0.275):
        m.box(x, x + 0.025, -0.30, 0.30, 0, h, rust)
        for offset in (-3, -4, -5):
            ps, _, uv = m.faces[offset]
            m.faces[offset] = (ps, edge, uv)
    m.box(-0.275, 0.275, -0.014, 0.014, 0, h, rust)
    for z0, z1 in ((0.055, 0.575), (h - 0.575, h - 0.055)):
        m.box(-0.265, 0.265, 0.014, 0.039, z0, z1, plate)
        ps, _, uv = m.faces[-5]
        m.faces[-5] = (ps, edge, uv)
        for z in (z0 + 0.095, (z0 + z1) / 2, z1 - 0.095):
            bx = -0.145 if props.get("Facing") == "S" else 0.145
            bolt(m, bx, 0.039, z, 0.038, 0.009, washer, 12)
            bolt(m, bx, 0.048, z, 0.029, 0.029, steel, 6)
    planar_uv(m, rust, 0.1)
    for i, (ps, key, uv) in enumerate(m.faces):
        if key == edge:
            m.faces[i] = (ps, key, [(0.5, 1 - z / h) for x, y, z in ps])
        elif key != rust:
            m.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    rotation = 0 if props.get("Facing") == "S" else 270
    dx, dy = (0.11, 0.13) if rotation == 0 else (0.16, 0.10)
    return (
        m.transformed(rotation, dx=dx, dy=dy),
        "Rusty steel I-section upright with two splice plates and six raised hex-head bolts",
    )
