"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import stars_office_cabinet1
from . import stars_office_lockers
from . import stars_office_lockers1
from . import stars_office_table1

ROUTES = {
    **dict.fromkeys(
        ("shisan_rpd5_60", "shisan_rpd5_61", "shisan_rpd5_62", "shisan_rpd5_63"),
        (
            stars_office_cabinet1.make,
            ("shisan_rpd5_60", "shisan_rpd5_61", "shisan_rpd5_62", "shisan_rpd5_63"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd5_77", "shisan_rpd5_78", "shisan_rpd5_79"),
        (
            stars_office_lockers.make,
            ("shisan_rpd5_77", "shisan_rpd5_78", "shisan_rpd5_79"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd5_90", "shisan_rpd5_91"),
        (stars_office_lockers1.make, ("shisan_rpd5_90", "shisan_rpd5_91")),
    ),
    **dict.fromkeys(
        ("shisan_rpd5_68", "shisan_rpd5_69", "shisan_rpd5_70", "shisan_rpd5_71"),
        (
            stars_office_table1.make,
            ("shisan_rpd5_68", "shisan_rpd5_69", "shisan_rpd5_70", "shisan_rpd5_71"),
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
