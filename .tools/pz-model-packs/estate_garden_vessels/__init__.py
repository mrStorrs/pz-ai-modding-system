"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import decoration01_36
from . import garden_pottery
from . import garden_pottery2
from . import garden_pottery_p01
from . import garden_table
from . import japanese_rock_garden
from . import light01_12
from . import robin_light_21
from . import robin_light_24
from . import robin_light_32
from . import robin_light_36
from . import robin_light_38
from . import robin_light_4
from . import robin_light_46

ROUTES = {
    **dict.fromkeys(
        (
            "robin_decoration01_36",
            "robin_decoration01_37",
            "robin_decoration01_38",
            "robin_decoration01_39",
        ),
        (
            decoration01_36.make,
            (
                "robin_decoration01_36",
                "robin_decoration01_37",
                "robin_decoration01_38",
                "robin_decoration01_39",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_garden01_40",
            "robin_garden01_41",
            "robin_garden01_46",
            "robin_garden01_47",
        ),
        (
            garden_pottery.make,
            (
                "robin_garden01_40",
                "robin_garden01_41",
                "robin_garden01_46",
                "robin_garden01_47",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_garden02_22", "robin_garden02_32", "robin_garden02_33"),
        (
            garden_pottery2.make,
            ("robin_garden02_22", "robin_garden02_32", "robin_garden02_33"),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_garden01_42",
            "robin_garden01_43",
            "robin_garden01_44",
            "robin_garden01_45",
        ),
        (
            garden_pottery_p01.make,
            (
                "robin_garden01_42",
                "robin_garden01_43",
                "robin_garden01_44",
                "robin_garden01_45",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_garden01_0",
            "robin_garden01_2",
            "robin_garden01_4",
            "robin_garden01_6",
        ),
        (
            garden_table.make,
            (
                "robin_garden01_0",
                "robin_garden01_2",
                "robin_garden01_4",
                "robin_garden01_6",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_garden02_0",
            "robin_garden02_1",
            "robin_garden02_10",
            "robin_garden02_11",
            "robin_garden02_12",
            "robin_garden02_13",
            "robin_garden02_14",
            "robin_garden02_15",
            "robin_garden02_16",
            "robin_garden02_17",
            "robin_garden02_18",
            "robin_garden02_19",
            "robin_garden02_2",
            "robin_garden02_20",
            "robin_garden02_21",
            "robin_garden02_3",
            "robin_garden02_4",
            "robin_garden02_5",
            "robin_garden02_6",
            "robin_garden02_7",
            "robin_garden02_8",
            "robin_garden02_9",
        ),
        (
            japanese_rock_garden.make,
            (
                "robin_garden02_0",
                "robin_garden02_1",
                "robin_garden02_10",
                "robin_garden02_11",
                "robin_garden02_12",
                "robin_garden02_13",
                "robin_garden02_14",
                "robin_garden02_15",
                "robin_garden02_16",
                "robin_garden02_17",
                "robin_garden02_18",
                "robin_garden02_19",
                "robin_garden02_2",
                "robin_garden02_20",
                "robin_garden02_21",
                "robin_garden02_3",
                "robin_garden02_4",
                "robin_garden02_5",
                "robin_garden02_6",
                "robin_garden02_7",
                "robin_garden02_8",
                "robin_garden02_9",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_12", "robin_furniture_light01_14"),
        (light01_12.make, ("robin_furniture_light01_12", "robin_furniture_light01_14")),
    ),
    **dict.fromkeys(("robin_light_21",), (robin_light_21.make, ("robin_light_21",))),
    **dict.fromkeys(
        ("robin_light_24", "robin_light_25", "robin_light_26", "robin_light_27"),
        (
            robin_light_24.make,
            ("robin_light_24", "robin_light_25", "robin_light_26", "robin_light_27"),
        ),
    ),
    **dict.fromkeys(
        ("robin_light_32", "robin_light_33", "robin_light_34", "robin_light_35"),
        (
            robin_light_32.make,
            ("robin_light_32", "robin_light_33", "robin_light_34", "robin_light_35"),
        ),
    ),
    **dict.fromkeys(
        ("robin_light_36", "robin_light_37"),
        (robin_light_36.make, ("robin_light_36", "robin_light_37")),
    ),
    **dict.fromkeys(
        ("robin_light_38", "robin_light_39"),
        (robin_light_38.make, ("robin_light_38", "robin_light_39")),
    ),
    **dict.fromkeys(
        ("robin_light_4", "robin_light_5", "robin_light_6", "robin_light_7"),
        (
            robin_light_4.make,
            ("robin_light_4", "robin_light_5", "robin_light_6", "robin_light_7"),
        ),
    ),
    **dict.fromkeys(("robin_light_46",), (robin_light_46.make, ("robin_light_46",))),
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
