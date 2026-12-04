"""Source-mapped RF-BE01 bookcase."""

from estate_straight_bookcases import build, full_canvas

NAME = "robin_furniture01_48"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != NAME:
        return None
    if props.get("Facing") != "E":
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(
            f"Unexpected source canvas dimensions for {name}: {values[6:8]}"
        )
    if source_art is None or name not in source_art:
        raise ValueError("The assigned full source art is required")
    return (
        build(full_canvas(values, image), images, name + "_"),
        "Three wood shelves on a recessed toe kick with a framed wood backing and directional source finish.",
    )
