"""Source-mapped RF-BS02 shelving in its original south facing."""

from PIL import Image
from model_geometry import Mesh
from estate_straight_bookcases import build, full_canvas


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_furniture01_54":
        return None
    if (
        props.get("Facing") != "S"
        or props.get("GroupName") != "Ro-PZ RF-BS02"
        or tuple(values[6:]) != (128, 256)
    ):
        raise ValueError(name)
    src = (
        full_canvas(values, image)
        .transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        .transform(
            (128, 256),
            Image.Transform.AFFINE,
            (1, 0, 2, 0, 1, 2),
            Image.Resampling.NEAREST,
        )
    )
    base = build(src, images, name + "_")
    mesh = Mesh()
    for points, key, uv in base.faces:
        mesh.face(
            [(y + 0.0078125, x + 0.0546875, z) for x, y, z in points[::-1]],
            key,
            uv[::-1],
        )
    return (
        mesh,
        "Three south-facing wood shelves above a recessed toe kick with a framed wood back.",
    )
