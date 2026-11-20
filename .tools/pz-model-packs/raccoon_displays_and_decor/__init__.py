"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import art_room_sculpture2
from . import art_room_sculpture3
from . import back_room_display_cabinet
from . import back_room_flowerpot2
from . import back_room_sculpture2
from . import directors_tiger
from . import directors_wolf
from . import folded_debris
from . import police_station_vending1
from . import police_station_vending3
from . import resident_cage

ROUTES = {
    **dict.fromkeys(
        ("shisan_resident_21",), (folded_debris.make, ("shisan_resident_21",))
    ),
    **dict.fromkeys(
        (
            "shisan_resident_40",
            "shisan_resident_41",
            "shisan_resident_42",
            "shisan_resident_43",
        ),
        (
            resident_cage.make,
            (
                "shisan_resident_40",
                "shisan_resident_41",
                "shisan_resident_42",
                "shisan_resident_43",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_rpd4_56",
            "shisan_rpd4_57",
            "shisan_rpd4_58",
            "shisan_rpd4_59",
            "shisan_rpd4_60",
            "shisan_rpd4_61",
        ),
        (
            directors_tiger.make,
            (
                "shisan_rpd4_56",
                "shisan_rpd4_57",
                "shisan_rpd4_58",
                "shisan_rpd4_59",
                "shisan_rpd4_60",
                "shisan_rpd4_61",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd4_64", "shisan_rpd4_65", "shisan_rpd4_66", "shisan_rpd4_67"),
        (
            directors_wolf.make,
            ("shisan_rpd4_64", "shisan_rpd4_65", "shisan_rpd4_66", "shisan_rpd4_67"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_56", "shisan_rpd6_57", "shisan_rpd6_58", "shisan_rpd6_59"),
        (
            police_station_vending1.make,
            ("shisan_rpd6_56", "shisan_rpd6_57", "shisan_rpd6_58", "shisan_rpd6_59"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_126", "shisan_rpd6_127"),
        (police_station_vending3.make, ("shisan_rpd6_126", "shisan_rpd6_127")),
    ),
    **dict.fromkeys(("shisan_rpd7_86",), (folded_debris.make, ("shisan_rpd7_86",))),
    **dict.fromkeys(("shisan_rpd7_87",), (folded_debris.make, ("shisan_rpd7_87",))),
    **dict.fromkeys(
        ("shisan_rpd7_24", "shisan_rpd7_25"),
        (art_room_sculpture2.make, ("shisan_rpd7_24", "shisan_rpd7_25")),
    ),
    **dict.fromkeys(
        ("shisan_rpd7_26",), (art_room_sculpture3.make, ("shisan_rpd7_26",))
    ),
    **dict.fromkeys(
        ("shisan_rpd7_75",), (back_room_display_cabinet.make, ("shisan_rpd7_75",))
    ),
    **dict.fromkeys(
        ("shisan_rpd7_71",), (back_room_flowerpot2.make, ("shisan_rpd7_71",))
    ),
    **dict.fromkeys(
        ("shisan_rpd7_69",), (back_room_sculpture2.make, ("shisan_rpd7_69",))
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
