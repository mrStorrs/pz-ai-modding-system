"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import police_roadblocks
from . import wasteland_anti_theft_wall
from . import wasteland_discard_obstacle1
from . import wasteland_discard_obstacle3
from . import wasteland_discard_obstacle4
from . import wasteland_discard_obstacle5
from . import wasteland_discard_obstacle6
from . import wasteland_interrogation_chair1
from . import wasteland_prison_torch

ROUTES = {
    **dict.fromkeys(
        ("shisan_rpd7_116", "shisan_rpd7_117", "shisan_rpd7_118", "shisan_rpd7_119"),
        (
            police_roadblocks.make,
            (
                "shisan_rpd7_116",
                "shisan_rpd7_117",
                "shisan_rpd7_118",
                "shisan_rpd7_119",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_48",
            "shisan_wasteland_49",
            "shisan_wasteland_50",
            "shisan_wasteland_51",
        ),
        (
            wasteland_anti_theft_wall.make,
            (
                "shisan_wasteland_48",
                "shisan_wasteland_49",
                "shisan_wasteland_50",
                "shisan_wasteland_51",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_24",
            "shisan_wasteland_25",
            "shisan_wasteland_26",
            "shisan_wasteland_27",
            "shisan_wasteland_28",
            "shisan_wasteland_29",
            "shisan_wasteland_30",
            "shisan_wasteland_31",
        ),
        (
            wasteland_discard_obstacle1.make,
            (
                "shisan_wasteland_24",
                "shisan_wasteland_25",
                "shisan_wasteland_26",
                "shisan_wasteland_27",
                "shisan_wasteland_28",
                "shisan_wasteland_29",
                "shisan_wasteland_30",
                "shisan_wasteland_31",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_40",
            "shisan_wasteland_41",
            "shisan_wasteland_42",
            "shisan_wasteland_43",
            "shisan_wasteland_44",
            "shisan_wasteland_45",
            "shisan_wasteland_46",
            "shisan_wasteland_47",
        ),
        (
            wasteland_discard_obstacle3.make,
            (
                "shisan_wasteland_40",
                "shisan_wasteland_41",
                "shisan_wasteland_42",
                "shisan_wasteland_43",
                "shisan_wasteland_44",
                "shisan_wasteland_45",
                "shisan_wasteland_46",
                "shisan_wasteland_47",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_0",
            "shisan_wasteland_1",
            "shisan_wasteland_2",
            "shisan_wasteland_3",
        ),
        (
            wasteland_discard_obstacle4.make,
            (
                "shisan_wasteland_0",
                "shisan_wasteland_1",
                "shisan_wasteland_2",
                "shisan_wasteland_3",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_4",
            "shisan_wasteland_5",
            "shisan_wasteland_6",
            "shisan_wasteland_7",
        ),
        (
            wasteland_discard_obstacle5.make,
            (
                "shisan_wasteland_4",
                "shisan_wasteland_5",
                "shisan_wasteland_6",
                "shisan_wasteland_7",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_10",
            "shisan_wasteland_11",
            "shisan_wasteland_8",
            "shisan_wasteland_9",
        ),
        (
            wasteland_discard_obstacle6.make,
            (
                "shisan_wasteland_10",
                "shisan_wasteland_11",
                "shisan_wasteland_8",
                "shisan_wasteland_9",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_wasteland_118", "shisan_wasteland_119"),
        (
            wasteland_interrogation_chair1.make,
            ("shisan_wasteland_118", "shisan_wasteland_119"),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_112",
            "shisan_wasteland_113",
            "shisan_wasteland_114",
            "shisan_wasteland_115",
        ),
        (
            wasteland_prison_torch.make,
            (
                "shisan_wasteland_112",
                "shisan_wasteland_113",
                "shisan_wasteland_114",
                "shisan_wasteland_115",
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
