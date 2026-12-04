"""Mirrored drawer layout of the MF-D02 dresser."""

from PIL import Image
from . import drawers_mfd01 as dresser
from model_geometry import Mesh

FACING = {"robin_furniture01_12": "E", "robin_furniture01_14": "S"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in FACING:
        return None
    if (
        props.get("GroupName") != "Ro-Miku MF-D02"
        or props.get("CustomName") != "Drawers"
        or props.get("Facing") != FACING[name]
    ):
        raise ValueError(f"Unexpected MF-D02 metadata for {name}")
    donor = "robin_furniture01_10" if FACING[name] == "E" else "robin_furniture01_8"
    mirrored = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if mirrored.tobytes() != source_art[donor][1].tobytes():
        raise ValueError(f"The reflected drawer layout has changed for {name}")
    replica, description = dresser.make(
        owner,
        donor,
        dict(props, GroupName="Ro-Miku MF-D01", Facing=dresser.FACING[donor]),
        dresser.VALUES[donor],
        mirrored,
        images,
        source_art,
    )
    result = Mesh()
    for points, key, uv in replica.faces:
        result.face(
            [(y - 1.5 / 64, x + 1.5 / 64, z) for x, y, z in reversed(points)],
            key,
            uv[::-1],
        )
    return result, description
