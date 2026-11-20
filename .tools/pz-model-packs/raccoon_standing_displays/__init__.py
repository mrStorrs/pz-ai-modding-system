"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import conference_room_blackboard1
from . import resident_gatehouse_sign
from . import stars_office_blackboard1

ROUTES = {
    **dict.fromkeys(
        ("shisan_resident_28", "shisan_resident_29"),
        (resident_gatehouse_sign.make, ("shisan_resident_28", "shisan_resident_29")),
    ),
    **dict.fromkeys(
        ("shisan_rpd5_64", "shisan_rpd5_65", "shisan_rpd5_66", "shisan_rpd5_67"),
        (
            stars_office_blackboard1.make,
            ("shisan_rpd5_64", "shisan_rpd5_65", "shisan_rpd5_66", "shisan_rpd5_67"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_52", "shisan_rpd6_53", "shisan_rpd6_54", "shisan_rpd6_55"),
        (
            conference_room_blackboard1.make,
            ("shisan_rpd6_52", "shisan_rpd6_53", "shisan_rpd6_54", "shisan_rpd6_55"),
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
