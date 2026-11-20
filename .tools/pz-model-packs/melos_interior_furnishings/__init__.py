"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import interiors

ROUTES = {
    "melos_tiles_appliances_01_20": (interiors.make, ("melos_tiles_appliances_01_20",)),
    "melos_tiles_appliances_01_21": (interiors.make, ("melos_tiles_appliances_01_21",)),
    "melos_tiles_appliances_01_22": (interiors.make, ("melos_tiles_appliances_01_22",)),
    "melos_tiles_appliances_01_23": (interiors.make, ("melos_tiles_appliances_01_23",)),
    "melos_tiles_castle_01_24": (interiors.make, ("melos_tiles_castle_01_24",)),
    "melos_tiles_castle_01_25": (interiors.make, ("melos_tiles_castle_01_25",)),
    "melos_tiles_castle_01_26": (interiors.make, ("melos_tiles_castle_01_26",)),
    "melos_tiles_castle_01_27": (interiors.make, ("melos_tiles_castle_01_27",)),
    "melos_tiles_castle_01_28": (interiors.make, ("melos_tiles_castle_01_28",)),
    "melos_tiles_castle_01_29": (interiors.make, ("melos_tiles_castle_01_29",)),
    "melos_tiles_castle_01_30": (interiors.make, ("melos_tiles_castle_01_30",)),
    "melos_tiles_castle_01_31": (interiors.make, ("melos_tiles_castle_01_31",)),
    "melos_tiles_furniture_counters_01_112": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_112",),
    ),
    "melos_tiles_furniture_counters_01_113": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_113",),
    ),
    "melos_tiles_furniture_counters_01_114": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_114",),
    ),
    "melos_tiles_furniture_counters_01_115": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_115",),
    ),
    "melos_tiles_furniture_counters_01_116": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_116",),
    ),
    "melos_tiles_furniture_counters_01_117": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_117",),
    ),
    "melos_tiles_furniture_counters_01_118": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_118",),
    ),
    "melos_tiles_furniture_counters_01_119": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_119",),
    ),
    "melos_tiles_furniture_counters_01_121": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_121",),
    ),
    "melos_tiles_furniture_counters_01_123": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_123",),
    ),
    "melos_tiles_furniture_counters_01_125": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_125",),
    ),
    "melos_tiles_furniture_counters_01_127": (
        interiors.make,
        ("melos_tiles_furniture_counters_01_127",),
    ),
    "melos_tiles_furniture_seating_01_24": (
        interiors.make,
        ("melos_tiles_furniture_seating_01_24",),
    ),
    "melos_tiles_furniture_seating_01_25": (
        interiors.make,
        ("melos_tiles_furniture_seating_01_25",),
    ),
    "melos_tiles_furniture_seating_01_26": (
        interiors.make,
        ("melos_tiles_furniture_seating_01_26",),
    ),
    "melos_tiles_furniture_seating_01_27": (
        interiors.make,
        ("melos_tiles_furniture_seating_01_27",),
    ),
    "melos_tiles_furniture_seating_02_48": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_48",),
    ),
    "melos_tiles_furniture_seating_02_49": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_49",),
    ),
    "melos_tiles_furniture_seating_02_50": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_50",),
    ),
    "melos_tiles_furniture_seating_02_51": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_51",),
    ),
    "melos_tiles_furniture_seating_02_52": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_52",),
    ),
    "melos_tiles_furniture_seating_02_53": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_53",),
    ),
    "melos_tiles_furniture_seating_02_54": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_54",),
    ),
    "melos_tiles_furniture_seating_02_55": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_55",),
    ),
    "melos_tiles_furniture_seating_02_96": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_96",),
    ),
    "melos_tiles_furniture_seating_02_97": (
        interiors.make,
        ("melos_tiles_furniture_seating_02_97",),
    ),
    "melos_tiles_furniture_storage_01_10": (
        interiors.make,
        ("melos_tiles_furniture_storage_01_10",),
    ),
    "melos_tiles_furniture_storage_01_11": (
        interiors.make,
        ("melos_tiles_furniture_storage_01_11",),
    ),
    "melos_tiles_furniture_storage_01_8": (
        interiors.make,
        ("melos_tiles_furniture_storage_01_8",),
    ),
    "melos_tiles_furniture_storage_01_9": (
        interiors.make,
        ("melos_tiles_furniture_storage_01_9",),
    ),
    "melos_tiles_furniture_storage_02a_116": (
        interiors.make,
        ("melos_tiles_furniture_storage_02a_116",),
    ),
    "melos_tiles_furniture_storage_02a_117": (
        interiors.make,
        ("melos_tiles_furniture_storage_02a_117",),
    ),
    "melos_tiles_furniture_storage_02a_118": (
        interiors.make,
        ("melos_tiles_furniture_storage_02a_118",),
    ),
    "melos_tiles_furniture_storage_02a_119": (
        interiors.make,
        ("melos_tiles_furniture_storage_02a_119",),
    ),
    "melos_tiles_furniture_storage_02a_125": (
        interiors.make,
        ("melos_tiles_furniture_storage_02a_125",),
    ),
    "melos_tiles_furniture_storage_02a_126": (
        interiors.make,
        ("melos_tiles_furniture_storage_02a_126",),
    ),
    "melos_tiles_furniture_tables_01_18": (
        interiors.make,
        ("melos_tiles_furniture_tables_01_18",),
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
