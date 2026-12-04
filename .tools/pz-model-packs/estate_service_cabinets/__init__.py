"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import drawers_mfd01
from . import drawers_mfd02
from . import furniture03_00
from . import furniture03_01
from . import furniture03_46
from . import furniture04_48
from . import light01_56
from . import light01_58
from . import light_csl_cabinet
from . import light_fridge_ddr2
from . import light_table_madt
from . import pallet_glpg
from . import shelves_cpw
from . import wardrobe_mec

ROUTES = {
    **dict.fromkeys(
        ("robin_furniture01_10", "robin_furniture01_8"),
        (drawers_mfd01.make, ("robin_furniture01_10", "robin_furniture01_8")),
    ),
    **dict.fromkeys(
        ("robin_furniture01_12", "robin_furniture01_14"),
        (drawers_mfd02.make, ("robin_furniture01_8", "robin_furniture01_10", "robin_furniture01_12", "robin_furniture01_14")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_0",
            "robin_furniture03_2",
            "robin_furniture03_4",
            "robin_furniture03_6",
        ),
        (
            furniture03_00.make,
            (
                "robin_furniture03_0",
                "robin_furniture03_2",
                "robin_furniture03_4",
                "robin_furniture03_6",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_1",
            "robin_furniture03_3",
            "robin_furniture03_5",
            "robin_furniture03_7",
        ),
        (
            furniture03_01.make,
            (
                "robin_furniture03_1",
                "robin_furniture03_3",
                "robin_furniture03_5",
                "robin_furniture03_7",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture03_46", "robin_furniture03_47"),
        (furniture03_46.make, ("robin_furniture03_46", "robin_furniture03_47")),
    ),
    **dict.fromkeys(
        ("robin_furniture04_48", "robin_furniture04_49"),
        (furniture04_48.make, ("robin_furniture04_48", "robin_furniture04_49")),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_56", "robin_furniture_light01_57"),
        (light01_56.make, ("robin_furniture_light01_56", "robin_furniture_light01_57")),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_58", "robin_furniture_light01_59"),
        (light01_58.make, ("robin_furniture_light01_58", "robin_furniture_light01_59")),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_36", "robin_furniture_light01_37"),
        (
            light_csl_cabinet.make,
            ("robin_furniture_light01_36", "robin_furniture_light01_37"),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_6", "robin_furniture_light01_7"),
        (
            light_fridge_ddr2.make,
            ("robin_furniture_light01_6", "robin_furniture_light01_7"),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture_light01_48",
            "robin_furniture_light01_49",
            "robin_furniture_light01_50",
            "robin_furniture_light01_51",
        ),
        (
            light_table_madt.make,
            (
                "robin_furniture_light01_48",
                "robin_furniture_light01_49",
                "robin_furniture_light01_50",
                "robin_furniture_light01_51",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture02_38", "robin_furniture02_39"),
        (pallet_glpg.make, ("robin_furniture02_38", "robin_furniture02_39")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture02_24",
            "robin_furniture02_26",
            "robin_furniture02_28",
            "robin_furniture02_32",
            "robin_furniture02_34",
            "robin_furniture02_36",
        ),
        (
            shelves_cpw.make,
            (
                "robin_furniture02_24",
                "robin_furniture02_26",
                "robin_furniture02_28",
                "robin_furniture02_32",
                "robin_furniture02_34",
                "robin_furniture02_36",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture01_42", "robin_furniture01_44"),
        (wardrobe_mec.make, ("robin_furniture01_42", "robin_furniture01_44")),
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Estate 39 properties changed: {name}")
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Estate 39 art is required: {member}")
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
