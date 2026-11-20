"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import art_room_sculpture1
from . import art_room_sculpture4
from . import back_room_flowerpot1
from . import back_room_sculpture1
from . import directors_deer
from . import police_decoration5
from . import resident_owl

ROUTES = {
    **dict.fromkeys(
        ("shisan_resident_30",), (resident_owl.make, ("shisan_resident_30",))
    ),
    **dict.fromkeys(
        ("shisan_rpd3_80", "shisan_rpd3_81", "shisan_rpd3_82", "shisan_rpd3_83"),
        (
            police_decoration5.make,
            ("shisan_rpd3_80", "shisan_rpd3_81", "shisan_rpd3_82", "shisan_rpd3_83"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd4_62", "shisan_rpd4_63"),
        (directors_deer.make, ("shisan_rpd4_62", "shisan_rpd4_63")),
    ),
    **dict.fromkeys(
        ("shisan_rpd7_20", "shisan_rpd7_21", "shisan_rpd7_22", "shisan_rpd7_23"),
        (
            art_room_sculpture1.make,
            ("shisan_rpd7_20", "shisan_rpd7_21", "shisan_rpd7_22", "shisan_rpd7_23"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd7_27",), (art_room_sculpture4.make, ("shisan_rpd7_27",))
    ),
    **dict.fromkeys(
        ("shisan_rpd7_70",), (back_room_flowerpot1.make, ("shisan_rpd7_70",))
    ),
    **dict.fromkeys(
        ("shisan_rpd7_68",), (back_room_sculpture1.make, ("shisan_rpd7_68",))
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
