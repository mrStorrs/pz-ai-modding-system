"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import curtains

ROUTES = {
    "melos_tiles_curtains_04_0": (curtains.make, ("melos_tiles_curtains_04_0",)),
    "melos_tiles_curtains_04_1": (curtains.make, ("melos_tiles_curtains_04_1",)),
    "melos_tiles_curtains_04_10": (curtains.make, ("melos_tiles_curtains_04_10",)),
    "melos_tiles_curtains_04_104": (curtains.make, ("melos_tiles_curtains_04_104",)),
    "melos_tiles_curtains_04_105": (curtains.make, ("melos_tiles_curtains_04_105",)),
    "melos_tiles_curtains_04_106": (curtains.make, ("melos_tiles_curtains_04_106",)),
    "melos_tiles_curtains_04_107": (curtains.make, ("melos_tiles_curtains_04_107",)),
    "melos_tiles_curtains_04_11": (curtains.make, ("melos_tiles_curtains_04_11",)),
    "melos_tiles_curtains_04_112": (curtains.make, ("melos_tiles_curtains_04_112",)),
    "melos_tiles_curtains_04_113": (curtains.make, ("melos_tiles_curtains_04_113",)),
    "melos_tiles_curtains_04_114": (curtains.make, ("melos_tiles_curtains_04_114",)),
    "melos_tiles_curtains_04_115": (curtains.make, ("melos_tiles_curtains_04_115",)),
    "melos_tiles_curtains_04_12": (curtains.make, ("melos_tiles_curtains_04_12",)),
    "melos_tiles_curtains_04_120": (curtains.make, ("melos_tiles_curtains_04_120",)),
    "melos_tiles_curtains_04_121": (curtains.make, ("melos_tiles_curtains_04_121",)),
    "melos_tiles_curtains_04_122": (curtains.make, ("melos_tiles_curtains_04_122",)),
    "melos_tiles_curtains_04_123": (curtains.make, ("melos_tiles_curtains_04_123",)),
    "melos_tiles_curtains_04_13": (curtains.make, ("melos_tiles_curtains_04_13",)),
    "melos_tiles_curtains_04_14": (curtains.make, ("melos_tiles_curtains_04_14",)),
    "melos_tiles_curtains_04_15": (curtains.make, ("melos_tiles_curtains_04_15",)),
    "melos_tiles_curtains_04_16": (curtains.make, ("melos_tiles_curtains_04_16",)),
    "melos_tiles_curtains_04_17": (curtains.make, ("melos_tiles_curtains_04_17",)),
    "melos_tiles_curtains_04_18": (curtains.make, ("melos_tiles_curtains_04_18",)),
    "melos_tiles_curtains_04_19": (curtains.make, ("melos_tiles_curtains_04_19",)),
    "melos_tiles_curtains_04_2": (curtains.make, ("melos_tiles_curtains_04_2",)),
    "melos_tiles_curtains_04_24": (curtains.make, ("melos_tiles_curtains_04_24",)),
    "melos_tiles_curtains_04_25": (curtains.make, ("melos_tiles_curtains_04_25",)),
    "melos_tiles_curtains_04_26": (curtains.make, ("melos_tiles_curtains_04_26",)),
    "melos_tiles_curtains_04_27": (curtains.make, ("melos_tiles_curtains_04_27",)),
    "melos_tiles_curtains_04_3": (curtains.make, ("melos_tiles_curtains_04_3",)),
    "melos_tiles_curtains_04_32": (curtains.make, ("melos_tiles_curtains_04_32",)),
    "melos_tiles_curtains_04_33": (curtains.make, ("melos_tiles_curtains_04_33",)),
    "melos_tiles_curtains_04_34": (curtains.make, ("melos_tiles_curtains_04_34",)),
    "melos_tiles_curtains_04_35": (curtains.make, ("melos_tiles_curtains_04_35",)),
    "melos_tiles_curtains_04_36": (curtains.make, ("melos_tiles_curtains_04_36",)),
    "melos_tiles_curtains_04_37": (curtains.make, ("melos_tiles_curtains_04_37",)),
    "melos_tiles_curtains_04_38": (curtains.make, ("melos_tiles_curtains_04_38",)),
    "melos_tiles_curtains_04_39": (curtains.make, ("melos_tiles_curtains_04_39",)),
    "melos_tiles_curtains_04_40": (curtains.make, ("melos_tiles_curtains_04_40",)),
    "melos_tiles_curtains_04_41": (curtains.make, ("melos_tiles_curtains_04_41",)),
    "melos_tiles_curtains_04_42": (curtains.make, ("melos_tiles_curtains_04_42",)),
    "melos_tiles_curtains_04_43": (curtains.make, ("melos_tiles_curtains_04_43",)),
    "melos_tiles_curtains_04_44": (curtains.make, ("melos_tiles_curtains_04_44",)),
    "melos_tiles_curtains_04_45": (curtains.make, ("melos_tiles_curtains_04_45",)),
    "melos_tiles_curtains_04_46": (curtains.make, ("melos_tiles_curtains_04_46",)),
    "melos_tiles_curtains_04_47": (curtains.make, ("melos_tiles_curtains_04_47",)),
    "melos_tiles_curtains_04_48": (curtains.make, ("melos_tiles_curtains_04_48",)),
    "melos_tiles_curtains_04_49": (curtains.make, ("melos_tiles_curtains_04_49",)),
    "melos_tiles_curtains_04_50": (curtains.make, ("melos_tiles_curtains_04_50",)),
    "melos_tiles_curtains_04_51": (curtains.make, ("melos_tiles_curtains_04_51",)),
    "melos_tiles_curtains_04_56": (curtains.make, ("melos_tiles_curtains_04_56",)),
    "melos_tiles_curtains_04_57": (curtains.make, ("melos_tiles_curtains_04_57",)),
    "melos_tiles_curtains_04_58": (curtains.make, ("melos_tiles_curtains_04_58",)),
    "melos_tiles_curtains_04_59": (curtains.make, ("melos_tiles_curtains_04_59",)),
    "melos_tiles_curtains_04_64": (curtains.make, ("melos_tiles_curtains_04_64",)),
    "melos_tiles_curtains_04_65": (curtains.make, ("melos_tiles_curtains_04_65",)),
    "melos_tiles_curtains_04_66": (curtains.make, ("melos_tiles_curtains_04_66",)),
    "melos_tiles_curtains_04_67": (curtains.make, ("melos_tiles_curtains_04_67",)),
    "melos_tiles_curtains_04_72": (curtains.make, ("melos_tiles_curtains_04_72",)),
    "melos_tiles_curtains_04_73": (curtains.make, ("melos_tiles_curtains_04_73",)),
    "melos_tiles_curtains_04_74": (curtains.make, ("melos_tiles_curtains_04_74",)),
    "melos_tiles_curtains_04_75": (curtains.make, ("melos_tiles_curtains_04_75",)),
    "melos_tiles_curtains_04_8": (curtains.make, ("melos_tiles_curtains_04_8",)),
    "melos_tiles_curtains_04_80": (curtains.make, ("melos_tiles_curtains_04_80",)),
    "melos_tiles_curtains_04_81": (curtains.make, ("melos_tiles_curtains_04_81",)),
    "melos_tiles_curtains_04_82": (curtains.make, ("melos_tiles_curtains_04_82",)),
    "melos_tiles_curtains_04_83": (curtains.make, ("melos_tiles_curtains_04_83",)),
    "melos_tiles_curtains_04_88": (curtains.make, ("melos_tiles_curtains_04_88",)),
    "melos_tiles_curtains_04_89": (curtains.make, ("melos_tiles_curtains_04_89",)),
    "melos_tiles_curtains_04_9": (curtains.make, ("melos_tiles_curtains_04_9",)),
    "melos_tiles_curtains_04_90": (curtains.make, ("melos_tiles_curtains_04_90",)),
    "melos_tiles_curtains_04_91": (curtains.make, ("melos_tiles_curtains_04_91",)),
    "melos_tiles_curtains_04_96": (curtains.make, ("melos_tiles_curtains_04_96",)),
    "melos_tiles_curtains_04_97": (curtains.make, ("melos_tiles_curtains_04_97",)),
    "melos_tiles_curtains_04_98": (curtains.make, ("melos_tiles_curtains_04_98",)),
    "melos_tiles_curtains_04_99": (curtains.make, ("melos_tiles_curtains_04_99",)),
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
