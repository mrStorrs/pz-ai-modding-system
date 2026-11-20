"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import debris
from . import records

ROUTES = {
    "melos_tiles_junk_01_0": (debris.make, ("melos_tiles_junk_01_0",)),
    "melos_tiles_junk_01_1": (debris.make, ("melos_tiles_junk_01_1",)),
    "melos_tiles_junk_01_2": (debris.make, ("melos_tiles_junk_01_2",)),
    "melos_tiles_junk_01_28": (debris.make, ("melos_tiles_junk_01_28",)),
    "melos_tiles_junk_01_29": (debris.make, ("melos_tiles_junk_01_29",)),
    "melos_tiles_junk_01_3": (debris.make, ("melos_tiles_junk_01_3",)),
    "melos_tiles_junk_01_30": (debris.make, ("melos_tiles_junk_01_30",)),
    "melos_tiles_junk_01_31": (debris.make, ("melos_tiles_junk_01_31",)),
    "melos_tiles_junk_01_32": (debris.make, ("melos_tiles_junk_01_32",)),
    "melos_tiles_junk_01_5": (debris.make, ("melos_tiles_junk_01_5",)),
    "melos_tiles_random_props_01_16": (
        records.make,
        ("melos_tiles_random_props_01_16",),
    ),
    "melos_tiles_random_props_01_17": (
        records.make,
        ("melos_tiles_random_props_01_17",),
    ),
    "melos_tiles_random_props_01_18": (
        records.make,
        ("melos_tiles_random_props_01_18",),
    ),
    "melos_tiles_random_props_01_19": (
        records.make,
        ("melos_tiles_random_props_01_19",),
    ),
    "melos_tiles_random_props_01_60": (
        records.make,
        ("melos_tiles_random_props_01_60",),
    ),
    "melos_tiles_random_props_01_61": (
        records.make,
        ("melos_tiles_random_props_01_61",),
    ),
    "melos_tiles_random_props_01_62": (
        records.make,
        ("melos_tiles_random_props_01_62",),
    ),
    "melos_tiles_random_props_01_63": (
        records.make,
        ("melos_tiles_random_props_01_63",),
    ),
    "melos_tiles_random_props_01_68": (
        records.make,
        ("melos_tiles_random_props_01_68",),
    ),
    "melos_tiles_random_props_01_69": (
        records.make,
        ("melos_tiles_random_props_01_69",),
    ),
    "melos_tiles_random_props_01_70": (
        records.make,
        ("melos_tiles_random_props_01_70",),
    ),
    "melos_tiles_random_props_01_71": (
        records.make,
        ("melos_tiles_random_props_01_71",),
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "melos_tiles_for_miles_pack" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(
            f"Audited melos_tiles_for_miles_pack properties changed: {name}"
        )
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(
                f"Exact melos_tiles_for_miles_pack art is required: {member}"
            )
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
