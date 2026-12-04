"""Matched finite signs and wall displays with source artwork on physical faces."""

import math

from PIL import Image
from havenfall_storage01_furniture.paint import paint_observed_faces

from . import (
    caution_sign,
    double_knives,
    gunstore_paper,
    radioactive_sign,
    warning_block1,
)

OWNER = "Cathaya Valley 2.0 B42 version"
GENERATORS = {
    36: double_knives.make,
    37: double_knives.make,
    47: caution_sign.make,
    48: warning_block1.make,
    49: warning_block1.make,
    72: radioactive_sign.make,
    73: radioactive_sign.make,
    74: gunstore_paper.make,
    75: gunstore_paper.make,
}
NAMES = tuple(f"cathaya_furniture_01_{i}" for i in GENERATORS)
FITS = {
    72: (1.149, 0.893, 1, 0.032, 0, -0.018, -0.04095),
    73: (1.016, 0.985, 1, -0.065, 0, 0.02925, 0),
}
# Prints already rectified at source exposure; the 1.21-1.27 lift clips their
# red channel and turns the warm source yellow lemon.
SOURCE_EXPOSURE = {48, 49}


def recolor(texture, factor):
    rgba = texture.convert("RGBA")
    tone = [min(255, round(i * factor)) for i in range(256)]
    bands = rgba.split()
    return Image.merge(
        "RGBA", (*(channel.point(tone) for channel in bands[:3]), bands[3])
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    number = int(name.rsplit("_", 1)[1])
    materials = {}
    m, label = GENERATORS[number](
        owner, name, props, values, image, materials, source_art
    )
    if number in FITS:
        sx, sy, sz, dx, dy, lean_x, lean_y = FITS[number]
        m.faces = [
            (
                [
                    (x * sx + dx + z * lean_x, y * sy + dy + z * lean_y, z * sz)
                    for x, y, z in ps
                ],
                key,
                uv,
            )
            for ps, key, uv in m.faces
        ]
        for index, normals in m.face_normals.items():
            moved = []
            for x, y, z in normals:
                x, y = x / sx, y / sy
                z = (z - x * lean_x - y * lean_y) / sz
                length = math.sqrt(x * x + y * y + z * z)
                moved.append((x / length, y / length, z / length))
            m.face_normals[index] = moved
        paint_observed_faces(m, name, values, image, materials)
    elif number not in SOURCE_EXPOSURE:
        for key, texture in materials.items():
            if "source_" in key or "print" in key or key.endswith("_face"):
                materials[key] = recolor(
                    texture, 1.21 if props["Facing"] == "S" else 1.27
                )
    images.update(materials)
    return m, label
