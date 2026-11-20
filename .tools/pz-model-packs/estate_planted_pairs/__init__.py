"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import planted

ROUTES = {
    **dict.fromkeys(
        (
            "robin_garden01_48",
            "robin_garden01_49",
            "robin_garden01_50",
            "robin_garden01_51",
            "robin_garden01_52",
            "robin_garden01_53",
            "robin_garden02_34",
            "robin_garden02_35",
            "robin_garden02_36",
            "robin_garden02_37",
            "robin_garden02_41",
            "robin_garden02_42",
        ),
        (
            planted.make,
            (
                "robin_garden01_48",
                "robin_garden01_49",
                "robin_garden01_50",
                "robin_garden01_51",
                "robin_garden01_52",
                "robin_garden01_53",
                "robin_garden02_34",
                "robin_garden02_35",
                "robin_garden02_36",
                "robin_garden02_37",
                "robin_garden02_41",
                "robin_garden02_42",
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
