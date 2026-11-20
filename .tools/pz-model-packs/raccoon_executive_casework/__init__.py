"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import back_room_bookshelf1
from . import back_room_boss_table
from . import stars_office_boss_desk1
from . import west_office_desk2

ROUTES = {
    **dict.fromkeys(
        ("shisan_rpd5_72", "shisan_rpd5_73", "shisan_rpd5_74", "shisan_rpd5_75"),
        (
            stars_office_boss_desk1.make,
            ("shisan_rpd5_72", "shisan_rpd5_73", "shisan_rpd5_74", "shisan_rpd5_75"),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_rpd6_112",
            "shisan_rpd6_113",
            "shisan_rpd6_114",
            "shisan_rpd6_115",
            "shisan_rpd6_116",
            "shisan_rpd6_117",
            "shisan_rpd6_118",
            "shisan_rpd6_119",
        ),
        (
            west_office_desk2.make,
            (
                "shisan_rpd6_112",
                "shisan_rpd6_113",
                "shisan_rpd6_114",
                "shisan_rpd6_115",
                "shisan_rpd6_116",
                "shisan_rpd6_117",
                "shisan_rpd6_118",
                "shisan_rpd6_119",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd7_62", "shisan_rpd7_63"),
        (back_room_bookshelf1.make, ("shisan_rpd7_62", "shisan_rpd7_63")),
    ),
    **dict.fromkeys(
        ("shisan_rpd7_64", "shisan_rpd7_65", "shisan_rpd7_66", "shisan_rpd7_67"),
        (
            back_room_boss_table.make,
            ("shisan_rpd7_64", "shisan_rpd7_65", "shisan_rpd7_66", "shisan_rpd7_67"),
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
