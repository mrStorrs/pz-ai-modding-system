"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import back_room_platform
from . import garage_oil_tank
from . import library_table2
from . import stars_office_musical_instrument1
from . import wasteland_discard_bench
from . import wasteland_discard_obstacle7
from . import west_office_boss_desk2

ROUTES = {
    **dict.fromkeys(
        ("shisan_rpd5_47",),
        (stars_office_musical_instrument1.make, ("shisan_rpd5_47",)),
    ),
    **dict.fromkeys(
        (
            "shisan_rpd6_32",
            "shisan_rpd6_33",
            "shisan_rpd6_34",
            "shisan_rpd6_35",
            "shisan_rpd6_36",
            "shisan_rpd6_37",
            "shisan_rpd6_38",
            "shisan_rpd6_39",
        ),
        (
            library_table2.make,
            (
                "shisan_rpd6_32",
                "shisan_rpd6_33",
                "shisan_rpd6_34",
                "shisan_rpd6_35",
                "shisan_rpd6_36",
                "shisan_rpd6_37",
                "shisan_rpd6_38",
                "shisan_rpd6_39",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_100", "shisan_rpd6_101", "shisan_rpd6_102", "shisan_rpd6_103"),
        (
            west_office_boss_desk2.make,
            (
                "shisan_rpd6_100",
                "shisan_rpd6_101",
                "shisan_rpd6_102",
                "shisan_rpd6_103",
            ),
        ),
    ),
    **dict.fromkeys(("shisan_rpd7_101",), (garage_oil_tank.make, ("shisan_rpd7_101",))),
    **dict.fromkeys(
        ("shisan_rpd7_74",), (back_room_platform.make, ("shisan_rpd7_74",))
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_60",
            "shisan_wasteland_61",
            "shisan_wasteland_62",
            "shisan_wasteland_63",
        ),
        (
            wasteland_discard_bench.make,
            (
                "shisan_wasteland_60",
                "shisan_wasteland_61",
                "shisan_wasteland_62",
                "shisan_wasteland_63",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_16",
            "shisan_wasteland_17",
            "shisan_wasteland_18",
            "shisan_wasteland_19",
            "shisan_wasteland_20",
            "shisan_wasteland_21",
        ),
        (
            wasteland_discard_obstacle7.make,
            (
                "shisan_wasteland_16",
                "shisan_wasteland_17",
                "shisan_wasteland_18",
                "shisan_wasteland_19",
                "shisan_wasteland_20",
                "shisan_wasteland_21",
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
