"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import wasteland_discard_obstacle2
from . import wasteland_discard_tire1
from . import wasteland_rock1
from . import wasteland_rock2
from . import wasteland_rock3
from . import wasteland_rock4
from . import wasteland_wire_mesh_barbed2

ROUTES = {
    **dict.fromkeys(
        ("shisan_wasteland_64",), (wasteland_rock1.make, ("shisan_wasteland_64",))
    ),
    **dict.fromkeys(
        ("shisan_wasteland_65",), (wasteland_rock2.make, ("shisan_wasteland_65",))
    ),
    **dict.fromkeys(
        ("shisan_wasteland_66",), (wasteland_rock3.make, ("shisan_wasteland_66",))
    ),
    **dict.fromkeys(
        ("shisan_wasteland_67",), (wasteland_rock4.make, ("shisan_wasteland_67",))
    ),
    **dict.fromkeys(
        (
            "shisan_wasteland_32",
            "shisan_wasteland_33",
            "shisan_wasteland_34",
            "shisan_wasteland_35",
            "shisan_wasteland_36",
            "shisan_wasteland_37",
            "shisan_wasteland_38",
            "shisan_wasteland_39",
        ),
        (
            wasteland_discard_obstacle2.make,
            (
                "shisan_wasteland_32",
                "shisan_wasteland_33",
                "shisan_wasteland_34",
                "shisan_wasteland_35",
                "shisan_wasteland_36",
                "shisan_wasteland_37",
                "shisan_wasteland_38",
                "shisan_wasteland_39",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_wasteland_22", "shisan_wasteland_23"),
        (wasteland_discard_tire1.make, ("shisan_wasteland_22", "shisan_wasteland_23")),
    ),
    **dict.fromkeys(
        ("shisan_wasteland_57", "shisan_wasteland_58"),
        (
            wasteland_wire_mesh_barbed2.make,
            ("shisan_wasteland_57", "shisan_wasteland_58"),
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
