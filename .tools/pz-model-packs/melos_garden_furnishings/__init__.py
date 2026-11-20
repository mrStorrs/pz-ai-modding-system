"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import garden

ROUTES = {
    "melos_tiles_gardencenter_01_32": (
        garden.make,
        ("melos_tiles_gardencenter_01_32",),
    ),
    "melos_tiles_gardencenter_01_33": (
        garden.make,
        ("melos_tiles_gardencenter_01_33",),
    ),
    "melos_tiles_gardencenter_01_34": (
        garden.make,
        ("melos_tiles_gardencenter_01_34",),
    ),
    "melos_tiles_gardencenter_01_35": (
        garden.make,
        ("melos_tiles_gardencenter_01_35",),
    ),
    "melos_tiles_gardencenter_01_40": (
        garden.make,
        ("melos_tiles_gardencenter_01_40",),
    ),
    "melos_tiles_gardencenter_01_41": (
        garden.make,
        ("melos_tiles_gardencenter_01_41",),
    ),
    "melos_tiles_gardencenter_01_42": (
        garden.make,
        ("melos_tiles_gardencenter_01_42",),
    ),
    "melos_tiles_gardencenter_02_10": (
        garden.make,
        ("melos_tiles_gardencenter_02_10",),
    ),
    "melos_tiles_gardencenter_02_11": (
        garden.make,
        ("melos_tiles_gardencenter_02_11",),
    ),
    "melos_tiles_gardencenter_02_24": (
        garden.make,
        ("melos_tiles_gardencenter_02_24",),
    ),
    "melos_tiles_gardencenter_02_25": (
        garden.make,
        ("melos_tiles_gardencenter_02_25",),
    ),
    "melos_tiles_gardencenter_02_26": (
        garden.make,
        ("melos_tiles_gardencenter_02_26",),
    ),
    "melos_tiles_gardencenter_02_27": (
        garden.make,
        ("melos_tiles_gardencenter_02_27",),
    ),
    "melos_tiles_gardencenter_02_6": (garden.make, ("melos_tiles_gardencenter_02_6",)),
    "melos_tiles_gardencenter_02_7": (garden.make, ("melos_tiles_gardencenter_02_7",)),
    "melos_tiles_gardencenter_plants_01_0": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_0",),
    ),
    "melos_tiles_gardencenter_plants_01_1": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_1",),
    ),
    "melos_tiles_gardencenter_plants_01_2": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_2",),
    ),
    "melos_tiles_gardencenter_plants_01_20": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_20",),
    ),
    "melos_tiles_gardencenter_plants_01_21": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_21",),
    ),
    "melos_tiles_gardencenter_plants_01_22": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_22",),
    ),
    "melos_tiles_gardencenter_plants_01_23": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_23",),
    ),
    "melos_tiles_gardencenter_plants_01_3": (
        garden.make,
        ("melos_tiles_gardencenter_plants_01_3",),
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
