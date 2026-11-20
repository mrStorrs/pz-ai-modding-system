"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import garden_floriculture
from . import garden_floriculture2

ROUTES = {
    **dict.fromkeys(
        (
            "robin_garden01_24",
            "robin_garden01_25",
            "robin_garden01_26",
            "robin_garden01_27",
            "robin_garden01_28",
            "robin_garden01_29",
            "robin_garden01_30",
            "robin_garden01_56",
            "robin_garden01_57",
            "robin_garden01_58",
            "robin_garden01_59",
            "robin_garden01_60",
            "robin_garden01_61",
        ),
        (
            garden_floriculture.make,
            (
                "robin_garden01_24",
                "robin_garden01_25",
                "robin_garden01_26",
                "robin_garden01_27",
                "robin_garden01_28",
                "robin_garden01_29",
                "robin_garden01_30",
                "robin_garden01_56",
                "robin_garden01_57",
                "robin_garden01_58",
                "robin_garden01_59",
                "robin_garden01_60",
                "robin_garden01_61",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_garden02_23",
            "robin_garden02_29",
            "robin_garden02_30",
            "robin_garden02_31",
            "robin_garden02_38",
            "robin_garden02_39",
            "robin_garden02_40",
        ),
        (
            garden_floriculture2.make,
            (
                "robin_garden02_23",
                "robin_garden02_29",
                "robin_garden02_30",
                "robin_garden02_31",
                "robin_garden02_38",
                "robin_garden02_39",
                "robin_garden02_40",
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
