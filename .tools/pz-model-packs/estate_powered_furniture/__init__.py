"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import light01_16
from . import light01_24
from . import light01_28
from . import light01_46
from . import light01_60
from . import light_arsenal_counter_h
from . import light_arsenal_shelves
from . import light_fridge_ddr1
from . import light_jukebox_m1t2
from . import light_msl_cabinet

ROUTES = {
    **dict.fromkeys(
        (
            "robin_furniture_light01_16",
            "robin_furniture_light01_17",
            "robin_furniture_light01_18",
            "robin_furniture_light01_19",
            "robin_furniture_light01_20",
            "robin_furniture_light01_21",
        ),
        (
            light01_16.make,
            (
                "robin_furniture_light01_16",
                "robin_furniture_light01_17",
                "robin_furniture_light01_18",
                "robin_furniture_light01_19",
                "robin_furniture_light01_20",
                "robin_furniture_light01_21",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture_light01_24",
            "robin_furniture_light01_25",
            "robin_furniture_light01_26",
            "robin_furniture_light01_27",
        ),
        (
            light01_24.make,
            (
                "robin_furniture_light01_24",
                "robin_furniture_light01_25",
                "robin_furniture_light01_26",
                "robin_furniture_light01_27",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture_light01_28",
            "robin_furniture_light01_29",
            "robin_furniture_light01_30",
            "robin_furniture_light01_31",
        ),
        (
            light01_28.make,
            (
                "robin_furniture_light01_28",
                "robin_furniture_light01_29",
                "robin_furniture_light01_30",
                "robin_furniture_light01_31",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_46", "robin_furniture_light01_47"),
        (light01_46.make, ("robin_furniture_light01_46", "robin_furniture_light01_47")),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_60", "robin_furniture_light01_61"),
        (light01_60.make, ("robin_furniture_light01_60", "robin_furniture_light01_61")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture_light01_42",
            "robin_furniture_light01_43",
            "robin_furniture_light01_44",
            "robin_furniture_light01_45",
        ),
        (
            light_arsenal_counter_h.make,
            (
                "robin_furniture_light01_42",
                "robin_furniture_light01_43",
                "robin_furniture_light01_44",
                "robin_furniture_light01_45",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_22", "robin_furniture_light01_23"),
        (
            light_arsenal_shelves.make,
            ("robin_furniture_light01_22", "robin_furniture_light01_23"),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_4", "robin_furniture_light01_5"),
        (
            light_fridge_ddr1.make,
            ("robin_furniture_light01_4", "robin_furniture_light01_5"),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_10", "robin_furniture_light01_11"),
        (
            light_jukebox_m1t2.make,
            ("robin_furniture_light01_10", "robin_furniture_light01_11"),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture_light01_32",
            "robin_furniture_light01_33",
            "robin_furniture_light01_34",
            "robin_furniture_light01_35",
        ),
        (
            light_msl_cabinet.make,
            (
                "robin_furniture_light01_32",
                "robin_furniture_light01_33",
                "robin_furniture_light01_34",
                "robin_furniture_light01_35",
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
        owner,
        name,
        source_props,
        values,
        image,
        material_fields,
        {member: source_art[member] for member in members},
    )
    images.update(
        {
            key: material_fields[key]
            for _, key, _ in mesh.faces
            if key in material_fields
        }
    )
    return mesh, description
