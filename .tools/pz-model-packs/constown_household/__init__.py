"""Exact source routing for the reviewed Constown models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import c13_microscope
from . import grey_coffee_machine
from . import ice_fridge
from . import light_grey_drawers1
from . import light_grey_drawers2
from . import low_toilet
from . import old_grey_shelves
from . import small_military_chest
from . import stacked_military_chests
from . import valutech_vinyl_player
from . import vhs_camera

ROUTES = {
    **dict.fromkeys(
        ("pineville_table_tiles_01_0",),
        (c13_microscope.make, ("pineville_table_tiles_01_0",)),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_02_68",
            "pineville_tiles_02_69",
            "pineville_tiles_02_70",
            "pineville_tiles_02_71",
        ),
        (
            grey_coffee_machine.make,
            (
                "pineville_tiles_02_68",
                "pineville_tiles_02_69",
                "pineville_tiles_02_70",
                "pineville_tiles_02_71",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_40", "pineville_tiles_03_41"),
        (ice_fridge.make, ("pineville_tiles_03_40", "pineville_tiles_03_41")),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_02_52",
            "pineville_tiles_02_53",
            "pineville_tiles_02_54",
            "pineville_tiles_02_55",
        ),
        (
            light_grey_drawers1.make,
            (
                "pineville_tiles_02_52",
                "pineville_tiles_02_53",
                "pineville_tiles_02_54",
                "pineville_tiles_02_55",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_02_44",
            "pineville_tiles_02_45",
            "pineville_tiles_02_46",
            "pineville_tiles_02_47",
        ),
        (
            light_grey_drawers2.make,
            (
                "pineville_tiles_02_44",
                "pineville_tiles_02_45",
                "pineville_tiles_02_46",
                "pineville_tiles_02_47",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_01_51",
            "pineville_tiles_01_52",
            "pineville_tiles_01_53",
            "pineville_tiles_01_54",
        ),
        (
            low_toilet.make,
            (
                "pineville_tiles_01_51",
                "pineville_tiles_01_52",
                "pineville_tiles_01_53",
                "pineville_tiles_01_54",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_02_36",
            "pineville_tiles_02_37",
            "pineville_tiles_02_38",
            "pineville_tiles_02_39",
        ),
        (
            old_grey_shelves.make,
            (
                "pineville_tiles_02_36",
                "pineville_tiles_02_37",
                "pineville_tiles_02_38",
                "pineville_tiles_02_39",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_42", "pineville_tiles_02_43"),
        (small_military_chest.make, ("pineville_tiles_02_42", "pineville_tiles_02_43")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_50", "pineville_tiles_02_51"),
        (
            stacked_military_chests.make,
            ("pineville_tiles_02_50", "pineville_tiles_02_51"),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_table_tiles_01_1",
            "pineville_table_tiles_01_2",
            "pineville_table_tiles_01_3",
            "pineville_table_tiles_01_4",
        ),
        (
            valutech_vinyl_player.make,
            (
                "pineville_table_tiles_01_1",
                "pineville_table_tiles_01_2",
                "pineville_table_tiles_01_3",
                "pineville_table_tiles_01_4",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_01_64",
            "pineville_tiles_01_65",
            "pineville_tiles_01_66",
            "pineville_tiles_01_67",
        ),
        (
            vhs_camera.make,
            (
                "pineville_tiles_01_64",
                "pineville_tiles_01_65",
                "pineville_tiles_01_66",
                "pineville_tiles_01_67",
            ),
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
