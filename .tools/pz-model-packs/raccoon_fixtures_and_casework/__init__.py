"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import art_room_cabinet
from . import library_small_bookshelf
from . import stars_office_cart
from . import toilet_cleaning_cabinet
from . import west_office_safe

ROUTES = {
    **dict.fromkeys(("shisan_rpd5_80",), (stars_office_cart.make, ("shisan_rpd5_80",))),
    **dict.fromkeys(
        ("shisan_rpd6_44", "shisan_rpd6_45"),
        (library_small_bookshelf.make, ("shisan_rpd6_44", "shisan_rpd6_45")),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_123",), (toilet_cleaning_cabinet.make, ("shisan_rpd6_123",))
    ),
    **dict.fromkeys(
        ("shisan_rpd6_104", "shisan_rpd6_105", "shisan_rpd6_106", "shisan_rpd6_107"),
        (
            west_office_safe.make,
            (
                "shisan_rpd6_104",
                "shisan_rpd6_105",
                "shisan_rpd6_106",
                "shisan_rpd6_107",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd7_42", "shisan_rpd7_43"),
        (art_room_cabinet.make, ("shisan_rpd7_42", "shisan_rpd7_43")),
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
