"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import conference_room_table1
from . import conference_room_table2
from . import conference_room_table3
from . import conference_room_table4
from . import conference_room_table5

ROUTES = {
    **dict.fromkeys(
        ("shisan_rpd6_64", "shisan_rpd6_65", "shisan_rpd6_66", "shisan_rpd6_67"),
        (
            conference_room_table1.make,
            ("shisan_rpd6_64", "shisan_rpd6_65", "shisan_rpd6_66", "shisan_rpd6_67"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_68", "shisan_rpd6_69", "shisan_rpd6_70", "shisan_rpd6_71"),
        (
            conference_room_table2.make,
            ("shisan_rpd6_68", "shisan_rpd6_69", "shisan_rpd6_70", "shisan_rpd6_71"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_72", "shisan_rpd6_73", "shisan_rpd6_74", "shisan_rpd6_75"),
        (
            conference_room_table3.make,
            ("shisan_rpd6_72", "shisan_rpd6_73", "shisan_rpd6_74", "shisan_rpd6_75"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_76", "shisan_rpd6_77", "shisan_rpd6_78", "shisan_rpd6_79"),
        (
            conference_room_table4.make,
            ("shisan_rpd6_76", "shisan_rpd6_77", "shisan_rpd6_78", "shisan_rpd6_79"),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_rpd6_80",
            "shisan_rpd6_81",
            "shisan_rpd6_82",
            "shisan_rpd6_83",
            "shisan_rpd6_84",
            "shisan_rpd6_85",
        ),
        (
            conference_room_table5.make,
            (
                "shisan_rpd6_80",
                "shisan_rpd6_81",
                "shisan_rpd6_82",
                "shisan_rpd6_83",
                "shisan_rpd6_84",
                "shisan_rpd6_85",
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
