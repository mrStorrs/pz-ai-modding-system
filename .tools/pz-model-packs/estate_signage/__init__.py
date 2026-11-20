"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import robin_light_0
from . import robin_light_12
from . import robin_light_14
from . import robin_light_16
from . import robin_light_20
from . import robin_light_22
from . import robin_light_40
from . import robin_light_44
from . import robin_light_45
from . import robin_light_47
from . import robin_light_8

ROUTES = {
    **dict.fromkeys(
        ("robin_light_0", "robin_light_1", "robin_light_2", "robin_light_3"),
        (
            robin_light_0.make,
            ("robin_light_0", "robin_light_1", "robin_light_2", "robin_light_3"),
        ),
    ),
    **dict.fromkeys(
        ("robin_light_12", "robin_light_13"),
        (robin_light_12.make, ("robin_light_12", "robin_light_13")),
    ),
    **dict.fromkeys(
        ("robin_light_14", "robin_light_15"),
        (robin_light_14.make, ("robin_light_14", "robin_light_15")),
    ),
    **dict.fromkeys(
        ("robin_light_16", "robin_light_17", "robin_light_18", "robin_light_19"),
        (
            robin_light_16.make,
            ("robin_light_16", "robin_light_17", "robin_light_18", "robin_light_19"),
        ),
    ),
    **dict.fromkeys(("robin_light_20",), (robin_light_20.make, ("robin_light_20",))),
    **dict.fromkeys(("robin_light_22",), (robin_light_22.make, ("robin_light_22",))),
    **dict.fromkeys(
        ("robin_light_40", "robin_light_41", "robin_light_42", "robin_light_43"),
        (
            robin_light_40.make,
            ("robin_light_40", "robin_light_41", "robin_light_42", "robin_light_43"),
        ),
    ),
    **dict.fromkeys(("robin_light_44",), (robin_light_44.make, ("robin_light_44",))),
    **dict.fromkeys(("robin_light_45",), (robin_light_45.make, ("robin_light_45",))),
    **dict.fromkeys(("robin_light_47",), (robin_light_47.make, ("robin_light_47",))),
    **dict.fromkeys(
        ("robin_light_10", "robin_light_11", "robin_light_8", "robin_light_9"),
        (
            robin_light_8.make,
            ("robin_light_10", "robin_light_11", "robin_light_8", "robin_light_9"),
        ),
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Estate 39 properties changed: {name}")
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Estate 39 art is required: {member}")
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
