"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import surface

ROUTES = {
    **dict.fromkeys(
        (
            "shisan_poster_40",
            "shisan_poster_41",
            "shisan_poster_42",
            "shisan_poster_43",
        ),
        (
            surface.make,
            (
                "shisan_poster_40",
                "shisan_poster_41",
                "shisan_poster_42",
                "shisan_poster_43",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_poster_44", "shisan_poster_45"),
        (surface.make, ("shisan_poster_44", "shisan_poster_45")),
    ),
    **dict.fromkeys(
        ("shisan_poster_46", "shisan_poster_47"),
        (surface.make, ("shisan_poster_46", "shisan_poster_47")),
    ),
    **dict.fromkeys(
        ("shisan_poster_48", "shisan_poster_49"),
        (surface.make, ("shisan_poster_48", "shisan_poster_49")),
    ),
    **dict.fromkeys(
        ("shisan_poster_50", "shisan_poster_51"),
        (surface.make, ("shisan_poster_50", "shisan_poster_51")),
    ),
    **dict.fromkeys(
        ("shisan_rpd_40", "shisan_rpd_41", "shisan_rpd_42", "shisan_rpd_43"),
        (
            surface.make,
            ("shisan_rpd_40", "shisan_rpd_41", "shisan_rpd_42", "shisan_rpd_43"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd_66", "shisan_rpd_67"),
        (surface.make, ("shisan_rpd_66", "shisan_rpd_67")),
    ),
    **dict.fromkeys(
        ("shisan_rpd5_10", "shisan_rpd5_11", "shisan_rpd5_8", "shisan_rpd5_9"),
        (
            surface.make,
            ("shisan_rpd5_10", "shisan_rpd5_11", "shisan_rpd5_8", "shisan_rpd5_9"),
        ),
    ),
    **dict.fromkeys(
        ("shisan_rpd5_56", "shisan_rpd5_57", "shisan_rpd5_58", "shisan_rpd5_59"),
        (
            surface.make,
            ("shisan_rpd5_56", "shisan_rpd5_57", "shisan_rpd5_58", "shisan_rpd5_59"),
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
