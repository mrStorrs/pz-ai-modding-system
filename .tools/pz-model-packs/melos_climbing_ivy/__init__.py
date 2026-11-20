"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import vines

ROUTES = {
    "melos_tiles_gardencenter_vines_01_0": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_0",),
    ),
    "melos_tiles_gardencenter_vines_01_1": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_1",),
    ),
    "melos_tiles_gardencenter_vines_01_10": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_10",),
    ),
    "melos_tiles_gardencenter_vines_01_100": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_100",),
    ),
    "melos_tiles_gardencenter_vines_01_101": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_101",),
    ),
    "melos_tiles_gardencenter_vines_01_102": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_102",),
    ),
    "melos_tiles_gardencenter_vines_01_103": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_103",),
    ),
    "melos_tiles_gardencenter_vines_01_104": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_104",),
    ),
    "melos_tiles_gardencenter_vines_01_105": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_105",),
    ),
    "melos_tiles_gardencenter_vines_01_106": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_106",),
    ),
    "melos_tiles_gardencenter_vines_01_107": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_107",),
    ),
    "melos_tiles_gardencenter_vines_01_108": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_108",),
    ),
    "melos_tiles_gardencenter_vines_01_109": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_109",),
    ),
    "melos_tiles_gardencenter_vines_01_11": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_11",),
    ),
    "melos_tiles_gardencenter_vines_01_110": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_110",),
    ),
    "melos_tiles_gardencenter_vines_01_111": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_111",),
    ),
    "melos_tiles_gardencenter_vines_01_112": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_112",),
    ),
    "melos_tiles_gardencenter_vines_01_113": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_113",),
    ),
    "melos_tiles_gardencenter_vines_01_114": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_114",),
    ),
    "melos_tiles_gardencenter_vines_01_115": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_115",),
    ),
    "melos_tiles_gardencenter_vines_01_116": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_116",),
    ),
    "melos_tiles_gardencenter_vines_01_117": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_117",),
    ),
    "melos_tiles_gardencenter_vines_01_118": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_118",),
    ),
    "melos_tiles_gardencenter_vines_01_119": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_119",),
    ),
    "melos_tiles_gardencenter_vines_01_12": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_12",),
    ),
    "melos_tiles_gardencenter_vines_01_120": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_120",),
    ),
    "melos_tiles_gardencenter_vines_01_121": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_121",),
    ),
    "melos_tiles_gardencenter_vines_01_122": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_122",),
    ),
    "melos_tiles_gardencenter_vines_01_123": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_123",),
    ),
    "melos_tiles_gardencenter_vines_01_124": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_124",),
    ),
    "melos_tiles_gardencenter_vines_01_125": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_125",),
    ),
    "melos_tiles_gardencenter_vines_01_126": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_126",),
    ),
    "melos_tiles_gardencenter_vines_01_127": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_127",),
    ),
    "melos_tiles_gardencenter_vines_01_13": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_13",),
    ),
    "melos_tiles_gardencenter_vines_01_14": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_14",),
    ),
    "melos_tiles_gardencenter_vines_01_15": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_15",),
    ),
    "melos_tiles_gardencenter_vines_01_16": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_16",),
    ),
    "melos_tiles_gardencenter_vines_01_17": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_17",),
    ),
    "melos_tiles_gardencenter_vines_01_18": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_18",),
    ),
    "melos_tiles_gardencenter_vines_01_19": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_19",),
    ),
    "melos_tiles_gardencenter_vines_01_2": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_2",),
    ),
    "melos_tiles_gardencenter_vines_01_20": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_20",),
    ),
    "melos_tiles_gardencenter_vines_01_21": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_21",),
    ),
    "melos_tiles_gardencenter_vines_01_22": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_22",),
    ),
    "melos_tiles_gardencenter_vines_01_23": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_23",),
    ),
    "melos_tiles_gardencenter_vines_01_24": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_24",),
    ),
    "melos_tiles_gardencenter_vines_01_25": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_25",),
    ),
    "melos_tiles_gardencenter_vines_01_26": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_26",),
    ),
    "melos_tiles_gardencenter_vines_01_27": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_27",),
    ),
    "melos_tiles_gardencenter_vines_01_28": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_28",),
    ),
    "melos_tiles_gardencenter_vines_01_29": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_29",),
    ),
    "melos_tiles_gardencenter_vines_01_3": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_3",),
    ),
    "melos_tiles_gardencenter_vines_01_30": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_30",),
    ),
    "melos_tiles_gardencenter_vines_01_31": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_31",),
    ),
    "melos_tiles_gardencenter_vines_01_32": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_32",),
    ),
    "melos_tiles_gardencenter_vines_01_33": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_33",),
    ),
    "melos_tiles_gardencenter_vines_01_34": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_34",),
    ),
    "melos_tiles_gardencenter_vines_01_35": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_35",),
    ),
    "melos_tiles_gardencenter_vines_01_36": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_36",),
    ),
    "melos_tiles_gardencenter_vines_01_37": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_37",),
    ),
    "melos_tiles_gardencenter_vines_01_38": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_38",),
    ),
    "melos_tiles_gardencenter_vines_01_39": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_39",),
    ),
    "melos_tiles_gardencenter_vines_01_4": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_4",),
    ),
    "melos_tiles_gardencenter_vines_01_40": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_40",),
    ),
    "melos_tiles_gardencenter_vines_01_41": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_41",),
    ),
    "melos_tiles_gardencenter_vines_01_42": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_42",),
    ),
    "melos_tiles_gardencenter_vines_01_43": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_43",),
    ),
    "melos_tiles_gardencenter_vines_01_44": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_44",),
    ),
    "melos_tiles_gardencenter_vines_01_45": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_45",),
    ),
    "melos_tiles_gardencenter_vines_01_46": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_46",),
    ),
    "melos_tiles_gardencenter_vines_01_47": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_47",),
    ),
    "melos_tiles_gardencenter_vines_01_48": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_48",),
    ),
    "melos_tiles_gardencenter_vines_01_49": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_49",),
    ),
    "melos_tiles_gardencenter_vines_01_5": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_5",),
    ),
    "melos_tiles_gardencenter_vines_01_50": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_50",),
    ),
    "melos_tiles_gardencenter_vines_01_51": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_51",),
    ),
    "melos_tiles_gardencenter_vines_01_52": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_52",),
    ),
    "melos_tiles_gardencenter_vines_01_53": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_53",),
    ),
    "melos_tiles_gardencenter_vines_01_54": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_54",),
    ),
    "melos_tiles_gardencenter_vines_01_55": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_55",),
    ),
    "melos_tiles_gardencenter_vines_01_56": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_56",),
    ),
    "melos_tiles_gardencenter_vines_01_57": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_57",),
    ),
    "melos_tiles_gardencenter_vines_01_58": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_58",),
    ),
    "melos_tiles_gardencenter_vines_01_59": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_59",),
    ),
    "melos_tiles_gardencenter_vines_01_6": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_6",),
    ),
    "melos_tiles_gardencenter_vines_01_60": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_60",),
    ),
    "melos_tiles_gardencenter_vines_01_61": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_61",),
    ),
    "melos_tiles_gardencenter_vines_01_62": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_62",),
    ),
    "melos_tiles_gardencenter_vines_01_63": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_63",),
    ),
    "melos_tiles_gardencenter_vines_01_64": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_64",),
    ),
    "melos_tiles_gardencenter_vines_01_65": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_65",),
    ),
    "melos_tiles_gardencenter_vines_01_66": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_66",),
    ),
    "melos_tiles_gardencenter_vines_01_67": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_67",),
    ),
    "melos_tiles_gardencenter_vines_01_68": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_68",),
    ),
    "melos_tiles_gardencenter_vines_01_69": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_69",),
    ),
    "melos_tiles_gardencenter_vines_01_7": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_7",),
    ),
    "melos_tiles_gardencenter_vines_01_70": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_70",),
    ),
    "melos_tiles_gardencenter_vines_01_71": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_71",),
    ),
    "melos_tiles_gardencenter_vines_01_72": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_72",),
    ),
    "melos_tiles_gardencenter_vines_01_73": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_73",),
    ),
    "melos_tiles_gardencenter_vines_01_74": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_74",),
    ),
    "melos_tiles_gardencenter_vines_01_75": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_75",),
    ),
    "melos_tiles_gardencenter_vines_01_76": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_76",),
    ),
    "melos_tiles_gardencenter_vines_01_77": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_77",),
    ),
    "melos_tiles_gardencenter_vines_01_78": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_78",),
    ),
    "melos_tiles_gardencenter_vines_01_79": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_79",),
    ),
    "melos_tiles_gardencenter_vines_01_8": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_8",),
    ),
    "melos_tiles_gardencenter_vines_01_80": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_80",),
    ),
    "melos_tiles_gardencenter_vines_01_81": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_81",),
    ),
    "melos_tiles_gardencenter_vines_01_82": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_82",),
    ),
    "melos_tiles_gardencenter_vines_01_83": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_83",),
    ),
    "melos_tiles_gardencenter_vines_01_84": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_84",),
    ),
    "melos_tiles_gardencenter_vines_01_85": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_85",),
    ),
    "melos_tiles_gardencenter_vines_01_86": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_86",),
    ),
    "melos_tiles_gardencenter_vines_01_87": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_87",),
    ),
    "melos_tiles_gardencenter_vines_01_88": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_88",),
    ),
    "melos_tiles_gardencenter_vines_01_89": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_89",),
    ),
    "melos_tiles_gardencenter_vines_01_9": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_9",),
    ),
    "melos_tiles_gardencenter_vines_01_90": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_90",),
    ),
    "melos_tiles_gardencenter_vines_01_91": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_91",),
    ),
    "melos_tiles_gardencenter_vines_01_92": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_92",),
    ),
    "melos_tiles_gardencenter_vines_01_93": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_93",),
    ),
    "melos_tiles_gardencenter_vines_01_94": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_94",),
    ),
    "melos_tiles_gardencenter_vines_01_95": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_95",),
    ),
    "melos_tiles_gardencenter_vines_01_96": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_96",),
    ),
    "melos_tiles_gardencenter_vines_01_97": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_97",),
    ),
    "melos_tiles_gardencenter_vines_01_98": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_98",),
    ),
    "melos_tiles_gardencenter_vines_01_99": (
        vines.make,
        ("melos_tiles_gardencenter_vines_01_99",),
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
