"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import wasteland_board_pile
from . import wasteland_display_armor
from . import wasteland_metal_tool_table2
from . import wasteland_refueling_pump

ROUTES = {
    **dict.fromkeys(
        ("shisan_wasteland_120", "shisan_wasteland_121"),
        (wasteland_board_pile.make, ("shisan_wasteland_120", "shisan_wasteland_121")),
    ),
    **dict.fromkeys(
        ("shisan_wasteland_116", "shisan_wasteland_117"),
        (
            wasteland_display_armor.make,
            ("shisan_wasteland_116", "shisan_wasteland_117"),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_108",
            "shisan_wasteland_109",
            "shisan_wasteland_110",
            "shisan_wasteland_111",
        ),
        (
            wasteland_metal_tool_table2.make,
            (
                "shisan_wasteland_108",
                "shisan_wasteland_109",
                "shisan_wasteland_110",
                "shisan_wasteland_111",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_104",
            "shisan_wasteland_105",
            "shisan_wasteland_106",
            "shisan_wasteland_107",
        ),
        (
            wasteland_refueling_pump.make,
            (
                "shisan_wasteland_104",
                "shisan_wasteland_105",
                "shisan_wasteland_106",
                "shisan_wasteland_107",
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
