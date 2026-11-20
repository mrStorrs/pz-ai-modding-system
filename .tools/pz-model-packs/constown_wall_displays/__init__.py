"""Exact source routing for the reviewed Constown models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import ak_moulage
from . import basement_bar_sign
from . import colt_python_moulage
from . import crow_skull_painting
from . import cuckoo_painting
from . import deer_killed_deer_painting
from . import double_barrel_moulage
from . import flaming_fingers_sign
from . import gas_mask_painting
from . import goat_god_painting
from . import hardware_sign
from . import hound_pig_painting
from . import hypocrite_mask_painting
from . import iwbs_painting
from . import iwbs_shirt
from . import keys_toy_paintings
from . import liquor_market_sign
from . import medical_sign
from . import metal_handcuffs
from . import minimarket_sign
from . import no_second_chance_painting
from . import ohne_finger_painting
from . import old_tire_sign
from . import one_century_painting
from . import party_poster
from . import post_office_sign
from . import purple_snake
from . import rise_shine_painting
from . import rogers_sign
from . import small_gas_mask_painting
from . import target_artwork
from . import two_skateboards
from . import two_skateboards_02
from . import uzi_moulage

ROUTES = {
    **dict.fromkeys(
        ("pineville_tiles_01_24", "pineville_tiles_01_25"),
        (ak_moulage.make, ("pineville_tiles_01_24", "pineville_tiles_01_25")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_13", "pineville_signs_03_14", "pineville_signs_03_15"),
        (
            basement_bar_sign.make,
            ("pineville_signs_03_13", "pineville_signs_03_14", "pineville_signs_03_15"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_14", "pineville_tiles_01_15"),
        (colt_python_moulage.make, ("pineville_tiles_01_14", "pineville_tiles_01_15")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_6", "pineville_tiles_02_7"),
        (crow_skull_painting.make, ("pineville_tiles_02_6", "pineville_tiles_02_7")),
    ),
    **dict.fromkeys(
        ("pineville_artworks_8", "pineville_artworks_9"),
        (cuckoo_painting.make, ("pineville_artworks_8", "pineville_artworks_9")),
    ),
    **dict.fromkeys(
        ("pineville_artworks_18", "pineville_artworks_19"),
        (
            deer_killed_deer_painting.make,
            ("pineville_artworks_18", "pineville_artworks_19"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_4", "pineville_tiles_01_5"),
        (double_barrel_moulage.make, ("pineville_tiles_01_4", "pineville_tiles_01_5")),
    ),
    **dict.fromkeys(
        (
            "pineville_signs_03_52",
            "pineville_signs_03_53",
            "pineville_signs_03_54",
            "pineville_signs_03_55",
        ),
        (
            flaming_fingers_sign.make,
            (
                "pineville_signs_03_52",
                "pineville_signs_03_53",
                "pineville_signs_03_54",
                "pineville_signs_03_55",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_artworks_4", "pineville_artworks_5"),
        (gas_mask_painting.make, ("pineville_artworks_4", "pineville_artworks_5")),
    ),
    **dict.fromkeys(
        ("pineville_artworks_16", "pineville_artworks_17"),
        (goat_god_painting.make, ("pineville_artworks_16", "pineville_artworks_17")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_33", "pineville_signs_03_34", "pineville_signs_03_35"),
        (
            hardware_sign.make,
            ("pineville_signs_03_33", "pineville_signs_03_34", "pineville_signs_03_35"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_14", "pineville_tiles_02_15"),
        (hound_pig_painting.make, ("pineville_tiles_02_14", "pineville_tiles_02_15")),
    ),
    **dict.fromkeys(
        ("pineville_artworks_2", "pineville_artworks_3"),
        (
            hypocrite_mask_painting.make,
            ("pineville_artworks_2", "pineville_artworks_3"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_artworks_14", "pineville_artworks_15"),
        (iwbs_painting.make, ("pineville_artworks_14", "pineville_artworks_15")),
    ),
    **dict.fromkeys(
        ("pineville_artworks_22", "pineville_artworks_23"),
        (iwbs_shirt.make, ("pineville_artworks_22", "pineville_artworks_23")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_20", "pineville_tiles_02_21"),
        (keys_toy_paintings.make, ("pineville_tiles_02_20", "pineville_tiles_02_21")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_56", "pineville_signs_03_57"),
        (liquor_market_sign.make, ("pineville_signs_03_56", "pineville_signs_03_57")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_58", "pineville_signs_03_59"),
        (medical_sign.make, ("pineville_signs_03_58", "pineville_signs_03_59")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_1",), (metal_handcuffs.make, ("pineville_tiles_01_1",))
    ),
    **dict.fromkeys(
        (
            "pineville_signs_03_60",
            "pineville_signs_03_61",
            "pineville_signs_03_62",
            "pineville_signs_03_63",
        ),
        (
            minimarket_sign.make,
            (
                "pineville_signs_03_60",
                "pineville_signs_03_61",
                "pineville_signs_03_62",
                "pineville_signs_03_63",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_22", "pineville_tiles_02_23"),
        (
            no_second_chance_painting.make,
            ("pineville_tiles_02_22", "pineville_tiles_02_23"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_artworks_12", "pineville_artworks_13"),
        (ohne_finger_painting.make, ("pineville_artworks_12", "pineville_artworks_13")),
    ),
    **dict.fromkeys(
        (
            "pineville_signs_03_16",
            "pineville_signs_03_17",
            "pineville_signs_03_18",
            "pineville_signs_03_19",
        ),
        (
            old_tire_sign.make,
            (
                "pineville_signs_03_16",
                "pineville_signs_03_17",
                "pineville_signs_03_18",
                "pineville_signs_03_19",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_artworks_0", "pineville_artworks_1"),
        (one_century_painting.make, ("pineville_artworks_0", "pineville_artworks_1")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_68", "pineville_tiles_01_69"),
        (party_poster.make, ("pineville_tiles_01_68", "pineville_tiles_01_69")),
    ),
    **dict.fromkeys(
        (
            "pineville_signs_03_48",
            "pineville_signs_03_49",
            "pineville_signs_03_50",
            "pineville_signs_03_51",
        ),
        (
            post_office_sign.make,
            (
                "pineville_signs_03_48",
                "pineville_signs_03_49",
                "pineville_signs_03_50",
                "pineville_signs_03_51",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_49",), (purple_snake.make, ("pineville_tiles_01_49",))
    ),
    **dict.fromkeys(
        ("pineville_artworks_20", "pineville_artworks_21"),
        (rise_shine_painting.make, ("pineville_artworks_20", "pineville_artworks_21")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_36", "pineville_signs_03_37", "pineville_signs_03_38"),
        (
            rogers_sign.make,
            ("pineville_signs_03_36", "pineville_signs_03_37", "pineville_signs_03_38"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_artworks_10", "pineville_artworks_11"),
        (
            small_gas_mask_painting.make,
            ("pineville_artworks_10", "pineville_artworks_11"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_0",), (target_artwork.make, ("pineville_tiles_02_0",))
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_1", "pineville_tiles_02_13"),
        (two_skateboards.make, ("pineville_tiles_02_1", "pineville_tiles_02_13")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_02_2",), (two_skateboards_02.make, ("pineville_tiles_02_2",))
    ),
    **dict.fromkeys(
        ("pineville_tiles_01_12", "pineville_tiles_01_13"),
        (uzi_moulage.make, ("pineville_tiles_01_12", "pineville_tiles_01_13")),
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
