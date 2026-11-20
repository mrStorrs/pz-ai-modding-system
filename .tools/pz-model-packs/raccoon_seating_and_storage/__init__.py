"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import art_room_platform
from . import library_chair1
from . import library_table1
from . import police_station_toolbox
from . import stars_office_chair1
from . import stars_office_chair2
from . import stars_office_chair3

ROUTES = {
    **dict.fromkeys(
        ("shisan_rpd5_76",), (stars_office_chair1.make, ("shisan_rpd5_76",))
    ),
    **dict.fromkeys(
        ("shisan_rpd5_126",), (stars_office_chair2.make, ("shisan_rpd5_126",))
    ),
    **dict.fromkeys(
        ("shisan_rpd5_127",), (stars_office_chair3.make, ("shisan_rpd5_127",))
    ),
    **dict.fromkeys(
        ("shisan_rpd6_40", "shisan_rpd6_41", "shisan_rpd6_42", "shisan_rpd6_43"),
        (
            library_chair1.make,
            ("shisan_rpd6_40", "shisan_rpd6_41", "shisan_rpd6_42", "shisan_rpd6_43"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_28", "shisan_rpd6_29", "shisan_rpd6_30", "shisan_rpd6_31"),
        (
            library_table1.make,
            ("shisan_rpd6_28", "shisan_rpd6_29", "shisan_rpd6_30", "shisan_rpd6_31"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_108", "shisan_rpd6_109"),
        (police_station_toolbox.make, ("shisan_rpd6_108", "shisan_rpd6_109")),
    ),
    **dict.fromkeys(("shisan_rpd7_40",), (art_room_platform.make, ("shisan_rpd7_40",))),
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
