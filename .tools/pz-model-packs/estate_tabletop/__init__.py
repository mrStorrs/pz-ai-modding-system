"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import curtain_furniture02
from . import decoration01_18
from . import decoration01_24
from . import decoration01_28
from . import decoration01_30
from . import decoration01_4
from . import decoration01_40
from . import furniture03_54
from . import furniture04_28
from . import furniture04_56
from . import light01_62
from . import light_arsenal_counter_s
from . import light_jukebox_m1t1
from . import robin_light_28
from . import robin_stair01_16

ROUTES = {
    **dict.fromkeys(
        (
            "robin_furniture02_40",
            "robin_furniture02_41",
            "robin_furniture02_42",
            "robin_furniture02_43",
            "robin_furniture02_44",
            "robin_furniture02_45",
            "robin_furniture02_46",
            "robin_furniture02_47",
        ),
        (
            curtain_furniture02.make,
            (
                "robin_furniture02_40",
                "robin_furniture02_41",
                "robin_furniture02_42",
                "robin_furniture02_43",
                "robin_furniture02_44",
                "robin_furniture02_45",
                "robin_furniture02_46",
                "robin_furniture02_47",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_decoration01_18",
            "robin_decoration01_19",
            "robin_decoration01_20",
            "robin_decoration01_21",
        ),
        (
            decoration01_18.make,
            (
                "robin_decoration01_18",
                "robin_decoration01_19",
                "robin_decoration01_20",
                "robin_decoration01_21",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_decoration01_24", "robin_decoration01_25"),
        (decoration01_24.make, ("robin_decoration01_24", "robin_decoration01_25")),
    ),
    **dict.fromkeys(
        ("robin_decoration01_28", "robin_decoration01_29"),
        (decoration01_28.make, ("robin_decoration01_28", "robin_decoration01_29")),
    ),
    **dict.fromkeys(
        ("robin_decoration01_30", "robin_decoration01_31"),
        (decoration01_30.make, ("robin_decoration01_30", "robin_decoration01_31")),
    ),
    **dict.fromkeys(
        (
            "robin_decoration01_4",
            "robin_decoration01_5",
            "robin_decoration01_6",
            "robin_decoration01_7",
        ),
        (
            decoration01_4.make,
            (
                "robin_decoration01_4",
                "robin_decoration01_5",
                "robin_decoration01_6",
                "robin_decoration01_7",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_decoration01_40",
            "robin_decoration01_41",
            "robin_decoration01_42",
            "robin_decoration01_43",
        ),
        (
            decoration01_40.make,
            (
                "robin_decoration01_40",
                "robin_decoration01_41",
                "robin_decoration01_42",
                "robin_decoration01_43",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture03_54", "robin_furniture03_55"),
        (furniture03_54.make, ("robin_furniture03_54", "robin_furniture03_55")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture04_28",
            "robin_furniture04_29",
            "robin_furniture04_30",
            "robin_furniture04_31",
        ),
        (
            furniture04_28.make,
            (
                "robin_furniture04_28",
                "robin_furniture04_29",
                "robin_furniture04_30",
                "robin_furniture04_31",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture04_56", "robin_furniture04_57"),
        (furniture04_56.make, ("robin_furniture04_56", "robin_furniture04_57")),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_62", "robin_furniture_light01_63"),
        (light01_62.make, ("robin_furniture_light01_62", "robin_furniture_light01_63")),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_40", "robin_furniture_light01_41"),
        (
            light_arsenal_counter_s.make,
            ("robin_furniture_light01_40", "robin_furniture_light01_41"),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_8", "robin_furniture_light01_9"),
        (
            light_jukebox_m1t1.make,
            ("robin_furniture_light01_8", "robin_furniture_light01_9"),
        ),
    ),
    **dict.fromkeys(
        ("robin_light_28", "robin_light_29"),
        (robin_light_28.make, ("robin_light_28", "robin_light_29")),
    ),
    **dict.fromkeys(
        (
            "robin_stair01_16",
            "robin_stair01_17",
            "robin_stair01_18",
            "robin_stair01_19",
            "robin_stair01_20",
            "robin_stair01_24",
            "robin_stair01_25",
            "robin_stair01_26",
            "robin_stair01_27",
            "robin_stair01_28",
            "robin_stair01_48",
            "robin_stair01_49",
            "robin_stair01_50",
            "robin_stair01_51",
            "robin_stair01_52",
            "robin_stair01_56",
            "robin_stair01_57",
            "robin_stair01_58",
            "robin_stair01_59",
            "robin_stair01_60",
        ),
        (
            robin_stair01_16.make,
            (
                "robin_stair01_16",
                "robin_stair01_17",
                "robin_stair01_18",
                "robin_stair01_19",
                "robin_stair01_20",
                "robin_stair01_24",
                "robin_stair01_25",
                "robin_stair01_26",
                "robin_stair01_27",
                "robin_stair01_28",
                "robin_stair01_48",
                "robin_stair01_49",
                "robin_stair01_50",
                "robin_stair01_51",
                "robin_stair01_52",
                "robin_stair01_56",
                "robin_stair01_57",
                "robin_stair01_58",
                "robin_stair01_59",
                "robin_stair01_60",
            ),
        ),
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
