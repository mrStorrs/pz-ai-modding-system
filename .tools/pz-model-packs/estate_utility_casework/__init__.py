"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import bath_wall_shower
from . import furniture04_00
from . import furniture04_08
from . import furniture04_16
from . import furniture04_32
from . import furniture04_40
from . import furniture04_53
from . import spa_bench

ROUTES = {
    **dict.fromkeys(
        ("robin_furniture02_12", "robin_furniture02_13"),
        (bath_wall_shower.make, ("robin_furniture02_12", "robin_furniture02_13")),
    ),
    **dict.fromkeys(
        ("robin_furniture04_0", "robin_furniture04_1", "robin_furniture04_2"),
        (
            furniture04_00.make,
            ("robin_furniture04_0", "robin_furniture04_1", "robin_furniture04_2"),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture04_10", "robin_furniture04_8", "robin_furniture04_9"),
        (
            furniture04_08.make,
            ("robin_furniture04_10", "robin_furniture04_8", "robin_furniture04_9"),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture04_16",
            "robin_furniture04_17",
            "robin_furniture04_18",
            "robin_furniture04_19",
        ),
        (
            furniture04_16.make,
            (
                "robin_furniture04_16",
                "robin_furniture04_17",
                "robin_furniture04_18",
                "robin_furniture04_19",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture04_32",
            "robin_furniture04_33",
            "robin_furniture04_34",
            "robin_furniture04_35",
        ),
        (
            furniture04_32.make,
            (
                "robin_furniture04_32",
                "robin_furniture04_33",
                "robin_furniture04_34",
                "robin_furniture04_35",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture04_40", "robin_furniture04_41"),
        (furniture04_40.make, ("robin_furniture04_40", "robin_furniture04_41")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture04_53",
            "robin_furniture04_54",
            "robin_furniture04_55",
            "robin_furniture04_61",
            "robin_furniture04_62",
            "robin_furniture04_63",
        ),
        (
            furniture04_53.make,
            (
                "robin_furniture04_53",
                "robin_furniture04_54",
                "robin_furniture04_55",
                "robin_furniture04_61",
                "robin_furniture04_62",
                "robin_furniture04_63",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture04_36",
            "robin_furniture04_37",
            "robin_furniture04_38",
            "robin_furniture04_39",
        ),
        (
            spa_bench.make,
            (
                "robin_furniture04_36",
                "robin_furniture04_37",
                "robin_furniture04_38",
                "robin_furniture04_39",
            ),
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
