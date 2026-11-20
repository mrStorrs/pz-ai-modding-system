"""Exact source routing for the reviewed Constown models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import black_canopy
from . import blue_striped_canopy
from . import constown_road_sign
from . import grey_canopy
from . import red_striped_canopy
from . import summer_tree_sign
from . import tv_antenna
from . import yellow_striped_canopy

ROUTES = {
    **dict.fromkeys(
        ("pineville_tiles_01_8", "pineville_tiles_01_9"),
        (black_canopy.make, ("pineville_tiles_01_8", "pineville_tiles_01_9")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_11", "pineville_tiles_03_21"),
        (blue_striped_canopy.make, ("pineville_tiles_03_11", "pineville_tiles_03_21")),
    ),
    **dict.fromkeys(
        ("pineville_signs_04_24", "pineville_signs_04_25"),
        (constown_road_sign.make, ("pineville_signs_04_24", "pineville_signs_04_25")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_10", "pineville_tiles_01_11"),
        (grey_canopy.make, ("pineville_tiles_01_10", "pineville_tiles_01_11")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_10", "pineville_tiles_03_22"),
        (red_striped_canopy.make, ("pineville_tiles_03_10", "pineville_tiles_03_22")),
    ),
    **dict.fromkeys(
        (
            "pineville_signs_03_20",
            "pineville_signs_03_21",
            "pineville_signs_03_22",
            "pineville_signs_03_23",
        ),
        (
            summer_tree_sign.make,
            (
                "pineville_signs_03_20",
                "pineville_signs_03_21",
                "pineville_signs_03_22",
                "pineville_signs_03_23",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_roofs_02_6",), (tv_antenna.make, ("pineville_roofs_02_6",))
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_13", "pineville_tiles_03_19"),
        (
            yellow_striped_canopy.make,
            ("pineville_tiles_03_13", "pineville_tiles_03_19"),
        ),
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Constown properties changed: {name}")
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Constown art is required: {member}")
        verify_crop(member, *source_art[member])
    material_fields = {}
    mesh, description = generator(
        owner, name, source_props, values, image, material_fields, source_art
    )
    images.update(
        {
            key: material_fields[key]
            for _, key, _ in mesh.faces
            if key in material_fields
        }
    )
    return mesh, description
