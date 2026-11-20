"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import wall_hardware
from . import windows

ROUTES = {
    "melos_tiles_gardencenter_02_59": (
        wall_hardware.make,
        ("melos_tiles_gardencenter_02_59",),
    ),
    "melos_tiles_gardencenter_02_62": (
        wall_hardware.make,
        ("melos_tiles_gardencenter_02_62",),
    ),
    "melos_tiles_random_props_02_72": (
        wall_hardware.make,
        ("melos_tiles_random_props_02_72",),
    ),
    "melos_tiles_random_props_02_73": (
        wall_hardware.make,
        ("melos_tiles_random_props_02_73",),
    ),
    "melos_tiles_random_props_02_74": (
        wall_hardware.make,
        ("melos_tiles_random_props_02_74",),
    ),
    "melos_tiles_random_props_02_75": (
        wall_hardware.make,
        ("melos_tiles_random_props_02_75",),
    ),
    "melos_tiles_wall_deco_01_58": (
        wall_hardware.make,
        ("melos_tiles_wall_deco_01_58",),
    ),
    "melos_tiles_wall_deco_01_59": (
        wall_hardware.make,
        ("melos_tiles_wall_deco_01_59",),
    ),
    "melos_tiles_walls_detailing_04_0": (
        wall_hardware.make,
        ("melos_tiles_walls_detailing_04_0",),
    ),
    "melos_tiles_walls_detailing_04_3": (
        wall_hardware.make,
        ("melos_tiles_walls_detailing_04_3",),
    ),
    "melos_tiles_walls_en_newburbs_add_03_118": (
        wall_hardware.make,
        ("melos_tiles_walls_en_newburbs_add_03_118",),
    ),
    "melos_tiles_walls_en_newburbs_add_03_119": (
        wall_hardware.make,
        ("melos_tiles_walls_en_newburbs_add_03_119",),
    ),
    "melos_tiles_walls_en_newburbs_add_03_92": (
        wall_hardware.make,
        ("melos_tiles_walls_en_newburbs_add_03_92",),
    ),
    "melos_tiles_walls_en_newburbs_add_03_93": (
        wall_hardware.make,
        ("melos_tiles_walls_en_newburbs_add_03_93",),
    ),
    "melos_tiles_walls_vanilla_add_05_118": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_05_118",),
    ),
    "melos_tiles_walls_vanilla_add_05_119": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_05_119",),
    ),
    "melos_tiles_walls_vanilla_add_05_92": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_05_92",),
    ),
    "melos_tiles_walls_vanilla_add_05_93": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_05_93",),
    ),
    "melos_tiles_walls_vanilla_add_09_102": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_09_102",),
    ),
    "melos_tiles_walls_vanilla_add_09_103": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_09_103",),
    ),
    "melos_tiles_walls_vanilla_add_09_110": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_09_110",),
    ),
    "melos_tiles_walls_vanilla_add_09_111": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_09_111",),
    ),
    "melos_tiles_walls_vanilla_add_09_92": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_09_92",),
    ),
    "melos_tiles_walls_vanilla_add_09_93": (
        wall_hardware.make,
        ("melos_tiles_walls_vanilla_add_09_93",),
    ),
    "melos_tiles_windows_03_0": (windows.make, ("melos_tiles_windows_03_0",)),
    "melos_tiles_windows_03_1": (windows.make, ("melos_tiles_windows_03_1",)),
    "melos_tiles_windows_03_8": (windows.make, ("melos_tiles_windows_03_8",)),
    "melos_tiles_windows_03_9": (windows.make, ("melos_tiles_windows_03_9",)),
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
