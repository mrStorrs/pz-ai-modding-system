"""Exact source routing for the reviewed Constown models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import black_clothes_rack
from . import black_table
from . import metal_rack_containers
from . import old_bed
from . import old_black_couch
from . import old_wheelchair
from . import round_table
from . import stacked_hay_chair

ROUTES = {
    **dict.fromkeys(
        (
            "pineville_tiles_02_32",
            "pineville_tiles_02_33",
            "pineville_tiles_02_34",
            "pineville_tiles_02_35",
        ),
        (
            black_clothes_rack.make,
            (
                "pineville_tiles_02_32",
                "pineville_tiles_02_33",
                "pineville_tiles_02_34",
                "pineville_tiles_02_35",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_3",), (black_table.make, ("pineville_tiles_02_3",))
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_48", "pineville_tiles_02_49"),
        (
            metal_rack_containers.make,
            ("pineville_tiles_02_48", "pineville_tiles_02_49"),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_02_60",
            "pineville_tiles_02_61",
            "pineville_tiles_02_62",
            "pineville_tiles_02_63",
        ),
        (
            old_bed.make,
            (
                "pineville_tiles_02_60",
                "pineville_tiles_02_61",
                "pineville_tiles_02_62",
                "pineville_tiles_02_63",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_02_24",
            "pineville_tiles_02_25",
            "pineville_tiles_02_26",
            "pineville_tiles_02_27",
            "pineville_tiles_02_28",
            "pineville_tiles_02_29",
            "pineville_tiles_02_30",
            "pineville_tiles_02_31",
        ),
        (
            old_black_couch.make,
            (
                "pineville_tiles_02_24",
                "pineville_tiles_02_25",
                "pineville_tiles_02_26",
                "pineville_tiles_02_27",
                "pineville_tiles_02_28",
                "pineville_tiles_02_29",
                "pineville_tiles_02_30",
                "pineville_tiles_02_31",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_18", "pineville_tiles_02_19"),
        (old_wheelchair.make, ("pineville_tiles_02_18", "pineville_tiles_02_19")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_4",), (round_table.make, ("pineville_tiles_02_4",))
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_78", "pineville_tiles_01_79"),
        (stacked_hay_chair.make, ("pineville_tiles_01_78", "pineville_tiles_01_79")),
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
        owner, name, props, values, image, material_fields, source_art
    )
    images.update(
        {
            key: material_fields[key]
            for _, key, _ in mesh.faces
            if key in material_fields
        }
    )
    return mesh, description
