"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import resident_props

ROUTES = {
    **dict.fromkeys(
        ("shisan_resident_16", "shisan_resident_17"),
        (resident_props.make, ("shisan_resident_16", "shisan_resident_17")),
    ),
    **dict.fromkeys(
        ("shisan_resident_18", "shisan_resident_19"),
        (resident_props.make, ("shisan_resident_18", "shisan_resident_19")),
    ),
    **dict.fromkeys(
        ("shisan_resident_20",), (resident_props.make, ("shisan_resident_20",))
    ),
    **dict.fromkeys(
        ("shisan_resident_14", "shisan_resident_15"),
        (resident_props.make, ("shisan_resident_14", "shisan_resident_15")),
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
