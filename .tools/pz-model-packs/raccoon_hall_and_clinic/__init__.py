"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import badge_box
from . import hall_table1
from . import hall_table2
from . import medical_screen
from . import oxygen_cylinder2
from . import police_station_sofa

ROUTES = {
    **dict.fromkeys(("shisan_rpd2_103",), (hall_table2.make, ("shisan_rpd2_103",))),
    **dict.fromkeys(
        ("shisan_rpd2_96", "shisan_rpd2_97"),
        (medical_screen.make, ("shisan_rpd2_96", "shisan_rpd2_97")),
    ),
    **dict.fromkeys(
        ("shisan_rpd2_116", "shisan_rpd2_117", "shisan_rpd2_118", "shisan_rpd2_119"),
        (
            badge_box.make,
            (
                "shisan_rpd2_116",
                "shisan_rpd2_117",
                "shisan_rpd2_118",
                "shisan_rpd2_119",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd2_83", "shisan_rpd2_84"),
        (hall_table1.make, ("shisan_rpd2_83", "shisan_rpd2_84")),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_92", "shisan_rpd6_93", "shisan_rpd6_94", "shisan_rpd6_95"),
        (
            police_station_sofa.make,
            ("shisan_rpd6_92", "shisan_rpd6_93", "shisan_rpd6_94", "shisan_rpd6_95"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd7_109",), (oxygen_cylinder2.make, ("shisan_rpd7_109",))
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
