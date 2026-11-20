"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import potted

ROUTES = {
    "melos_tiles_gardencenter_plants_02_10": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_10",),
    ),
    "melos_tiles_gardencenter_plants_02_11": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_11",),
    ),
    "melos_tiles_gardencenter_plants_02_12": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_12",),
    ),
    "melos_tiles_gardencenter_plants_02_13": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_13",),
    ),
    "melos_tiles_gardencenter_plants_02_14": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_14",),
    ),
    "melos_tiles_gardencenter_plants_02_15": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_15",),
    ),
    "melos_tiles_gardencenter_plants_02_26": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_26",),
    ),
    "melos_tiles_gardencenter_plants_02_27": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_27",),
    ),
    "melos_tiles_gardencenter_plants_02_28": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_28",),
    ),
    "melos_tiles_gardencenter_plants_02_29": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_29",),
    ),
    "melos_tiles_gardencenter_plants_02_30": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_30",),
    ),
    "melos_tiles_gardencenter_plants_02_31": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_31",),
    ),
    "melos_tiles_gardencenter_plants_02_32": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_32",),
    ),
    "melos_tiles_gardencenter_plants_02_33": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_33",),
    ),
    "melos_tiles_gardencenter_plants_02_34": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_34",),
    ),
    "melos_tiles_gardencenter_plants_02_35": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_35",),
    ),
    "melos_tiles_gardencenter_plants_02_36": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_36",),
    ),
    "melos_tiles_gardencenter_plants_02_37": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_37",),
    ),
    "melos_tiles_gardencenter_plants_02_38": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_38",),
    ),
    "melos_tiles_gardencenter_plants_02_5": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_5",),
    ),
    "melos_tiles_gardencenter_plants_02_6": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_6",),
    ),
    "melos_tiles_gardencenter_plants_02_7": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_7",),
    ),
    "melos_tiles_gardencenter_plants_02_8": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_8",),
    ),
    "melos_tiles_gardencenter_plants_02_84": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_84",),
    ),
    "melos_tiles_gardencenter_plants_02_85": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_85",),
    ),
    "melos_tiles_gardencenter_plants_02_86": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_86",),
    ),
    "melos_tiles_gardencenter_plants_02_87": (
        potted.make,
        ("melos_tiles_gardencenter_plants_02_87",),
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
