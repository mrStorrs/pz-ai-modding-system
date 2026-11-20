"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import resident_furnishings

ROUTES = {
    **dict.fromkeys(
        (
            "shisan_resident_4",
            "shisan_resident_5",
            "shisan_resident_6",
            "shisan_resident_7",
        ),
        (
            resident_furnishings.make,
            (
                "shisan_resident_4",
                "shisan_resident_5",
                "shisan_resident_6",
                "shisan_resident_7",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_resident_10",
            "shisan_resident_11",
            "shisan_resident_8",
            "shisan_resident_9",
        ),
        (
            resident_furnishings.make,
            (
                "shisan_resident_10",
                "shisan_resident_11",
                "shisan_resident_8",
                "shisan_resident_9",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_resident_32",
            "shisan_resident_33",
            "shisan_resident_34",
            "shisan_resident_35",
            "shisan_resident_36",
            "shisan_resident_37",
        ),
        (
            resident_furnishings.make,
            (
                "shisan_resident_32",
                "shisan_resident_33",
                "shisan_resident_34",
                "shisan_resident_35",
                "shisan_resident_36",
                "shisan_resident_37",
            ),
        ),
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited RaccoonCityB42 properties changed: {name}")
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(f"Exact RaccoonCityB42 art is required: {member}")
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
