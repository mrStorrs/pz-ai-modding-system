"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import original_figurines

ROUTES = {
    **dict.fromkeys(
        ("shisan_bar_113",), (original_figurines.make, ("shisan_bar_113",))
    ),
    **dict.fromkeys(
        ("shisan_bar_114",), (original_figurines.make, ("shisan_bar_114",))
    ),
    **dict.fromkeys(
        ("shisan_bar_116",), (original_figurines.make, ("shisan_bar_116",))
    ),
    **dict.fromkeys(
        ("shisan_bar_112",), (original_figurines.make, ("shisan_bar_112",))
    ),
    **dict.fromkeys(
        ("shisan_bar_115",), (original_figurines.make, ("shisan_bar_115",))
    ),
    **dict.fromkeys(
        (
            "shisan_furniture_5_32",
            "shisan_furniture_5_33",
            "shisan_furniture_5_34",
            "shisan_furniture_5_35",
        ),
        (
            original_figurines.make,
            (
                "shisan_furniture_5_32",
                "shisan_furniture_5_33",
                "shisan_furniture_5_34",
                "shisan_furniture_5_35",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_furniture_5_40",
            "shisan_furniture_5_41",
            "shisan_furniture_5_42",
            "shisan_furniture_5_43",
        ),
        (
            original_figurines.make,
            (
                "shisan_furniture_5_40",
                "shisan_furniture_5_41",
                "shisan_furniture_5_42",
                "shisan_furniture_5_43",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_furniture_5_44",
            "shisan_furniture_5_45",
            "shisan_furniture_5_46",
            "shisan_furniture_5_47",
        ),
        (
            original_figurines.make,
            (
                "shisan_furniture_5_44",
                "shisan_furniture_5_45",
                "shisan_furniture_5_46",
                "shisan_furniture_5_47",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "shisan_furniture_5_48",
            "shisan_furniture_5_49",
            "shisan_furniture_5_50",
            "shisan_furniture_5_51",
        ),
        (
            original_figurines.make,
            (
                "shisan_furniture_5_48",
                "shisan_furniture_5_49",
                "shisan_furniture_5_50",
                "shisan_furniture_5_51",
            ),
        ),
    ),
    **dict.fromkeys(
        ("shisan_resident_48",), (original_figurines.make, ("shisan_resident_48",))
    ),
    **dict.fromkeys(
        ("shisan_resident_49",), (original_figurines.make, ("shisan_resident_49",))
    ),
    **dict.fromkeys(
        ("shisan_resident_58",), (original_figurines.make, ("shisan_resident_58",))
    ),
    **dict.fromkeys(
        ("shisan_resident_59",), (original_figurines.make, ("shisan_resident_59",))
    ),
    **dict.fromkeys(
        ("shisan_resident_57",), (original_figurines.make, ("shisan_resident_57",))
    ),
    **dict.fromkeys(
        ("shisan_resident_53",), (original_figurines.make, ("shisan_resident_53",))
    ),
    **dict.fromkeys(
        ("shisan_resident_50",), (original_figurines.make, ("shisan_resident_50",))
    ),
    **dict.fromkeys(
        ("shisan_resident_51",), (original_figurines.make, ("shisan_resident_51",))
    ),
    **dict.fromkeys(
        ("shisan_resident_52",), (original_figurines.make, ("shisan_resident_52",))
    ),
    **dict.fromkeys(
        ("shisan_resident_56",), (original_figurines.make, ("shisan_resident_56",))
    ),
    **dict.fromkeys(
        ("shisan_resident_54",), (original_figurines.make, ("shisan_resident_54",))
    ),
    **dict.fromkeys(
        ("shisan_resident_55",), (original_figurines.make, ("shisan_resident_55",))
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
