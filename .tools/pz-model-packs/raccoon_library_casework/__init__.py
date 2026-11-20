"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import library_high_bookshelf
from . import library_short_bookshelf
from . import library_slide_bookshelf

ROUTES = {
    **dict.fromkeys(
        (
            "shisan_rpd6_16",
            "shisan_rpd6_17",
            "shisan_rpd6_18",
            "shisan_rpd6_19",
            "shisan_rpd6_20",
            "shisan_rpd6_21",
        ),
        (
            library_high_bookshelf.make,
            (
                "shisan_rpd6_16",
                "shisan_rpd6_17",
                "shisan_rpd6_18",
                "shisan_rpd6_19",
                "shisan_rpd6_20",
                "shisan_rpd6_21",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_rpd6_22",
            "shisan_rpd6_23",
            "shisan_rpd6_24",
            "shisan_rpd6_25",
            "shisan_rpd6_26",
            "shisan_rpd6_27",
        ),
        (
            library_short_bookshelf.make,
            (
                "shisan_rpd6_22",
                "shisan_rpd6_23",
                "shisan_rpd6_24",
                "shisan_rpd6_25",
                "shisan_rpd6_26",
                "shisan_rpd6_27",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_12", "shisan_rpd6_13", "shisan_rpd6_14", "shisan_rpd6_15"),
        (
            library_slide_bookshelf.make,
            ("shisan_rpd6_12", "shisan_rpd6_13", "shisan_rpd6_14", "shisan_rpd6_15"),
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
