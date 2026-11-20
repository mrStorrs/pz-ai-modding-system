"""Exact source routing for the reviewed melos_tiles_for_miles_pack models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import wall_prints

ROUTES = {
    "melos_tiles_shop_signs_02_0": (wall_prints.make, ("melos_tiles_shop_signs_02_0",)),
    "melos_tiles_shop_signs_02_1": (wall_prints.make, ("melos_tiles_shop_signs_02_1",)),
    "melos_tiles_shop_signs_02_10": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_10",),
    ),
    "melos_tiles_shop_signs_02_100": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_100",),
    ),
    "melos_tiles_shop_signs_02_101": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_101",),
    ),
    "melos_tiles_shop_signs_02_102": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_102",),
    ),
    "melos_tiles_shop_signs_02_103": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_103",),
    ),
    "melos_tiles_shop_signs_02_104": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_104",),
    ),
    "melos_tiles_shop_signs_02_105": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_105",),
    ),
    "melos_tiles_shop_signs_02_106": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_106",),
    ),
    "melos_tiles_shop_signs_02_107": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_107",),
    ),
    "melos_tiles_shop_signs_02_108": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_108",),
    ),
    "melos_tiles_shop_signs_02_109": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_109",),
    ),
    "melos_tiles_shop_signs_02_11": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_11",),
    ),
    "melos_tiles_shop_signs_02_110": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_110",),
    ),
    "melos_tiles_shop_signs_02_111": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_111",),
    ),
    "melos_tiles_shop_signs_02_119": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_119",),
    ),
    "melos_tiles_shop_signs_02_12": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_12",),
    ),
    "melos_tiles_shop_signs_02_127": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_127",),
    ),
    "melos_tiles_shop_signs_02_13": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_13",),
    ),
    "melos_tiles_shop_signs_02_14": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_14",),
    ),
    "melos_tiles_shop_signs_02_15": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_15",),
    ),
    "melos_tiles_shop_signs_02_16": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_16",),
    ),
    "melos_tiles_shop_signs_02_17": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_17",),
    ),
    "melos_tiles_shop_signs_02_18": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_18",),
    ),
    "melos_tiles_shop_signs_02_19": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_19",),
    ),
    "melos_tiles_shop_signs_02_2": (wall_prints.make, ("melos_tiles_shop_signs_02_2",)),
    "melos_tiles_shop_signs_02_20": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_20",),
    ),
    "melos_tiles_shop_signs_02_21": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_21",),
    ),
    "melos_tiles_shop_signs_02_22": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_22",),
    ),
    "melos_tiles_shop_signs_02_23": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_23",),
    ),
    "melos_tiles_shop_signs_02_24": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_24",),
    ),
    "melos_tiles_shop_signs_02_25": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_25",),
    ),
    "melos_tiles_shop_signs_02_26": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_26",),
    ),
    "melos_tiles_shop_signs_02_27": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_27",),
    ),
    "melos_tiles_shop_signs_02_28": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_28",),
    ),
    "melos_tiles_shop_signs_02_29": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_29",),
    ),
    "melos_tiles_shop_signs_02_3": (wall_prints.make, ("melos_tiles_shop_signs_02_3",)),
    "melos_tiles_shop_signs_02_30": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_30",),
    ),
    "melos_tiles_shop_signs_02_31": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_31",),
    ),
    "melos_tiles_shop_signs_02_32": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_32",),
    ),
    "melos_tiles_shop_signs_02_33": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_33",),
    ),
    "melos_tiles_shop_signs_02_34": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_34",),
    ),
    "melos_tiles_shop_signs_02_35": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_35",),
    ),
    "melos_tiles_shop_signs_02_36": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_36",),
    ),
    "melos_tiles_shop_signs_02_37": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_37",),
    ),
    "melos_tiles_shop_signs_02_38": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_38",),
    ),
    "melos_tiles_shop_signs_02_39": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_39",),
    ),
    "melos_tiles_shop_signs_02_4": (wall_prints.make, ("melos_tiles_shop_signs_02_4",)),
    "melos_tiles_shop_signs_02_40": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_40",),
    ),
    "melos_tiles_shop_signs_02_41": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_41",),
    ),
    "melos_tiles_shop_signs_02_42": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_42",),
    ),
    "melos_tiles_shop_signs_02_43": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_43",),
    ),
    "melos_tiles_shop_signs_02_44": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_44",),
    ),
    "melos_tiles_shop_signs_02_45": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_45",),
    ),
    "melos_tiles_shop_signs_02_46": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_46",),
    ),
    "melos_tiles_shop_signs_02_47": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_47",),
    ),
    "melos_tiles_shop_signs_02_48": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_48",),
    ),
    "melos_tiles_shop_signs_02_49": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_49",),
    ),
    "melos_tiles_shop_signs_02_5": (wall_prints.make, ("melos_tiles_shop_signs_02_5",)),
    "melos_tiles_shop_signs_02_50": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_50",),
    ),
    "melos_tiles_shop_signs_02_51": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_51",),
    ),
    "melos_tiles_shop_signs_02_52": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_52",),
    ),
    "melos_tiles_shop_signs_02_53": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_53",),
    ),
    "melos_tiles_shop_signs_02_54": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_54",),
    ),
    "melos_tiles_shop_signs_02_55": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_55",),
    ),
    "melos_tiles_shop_signs_02_56": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_56",),
    ),
    "melos_tiles_shop_signs_02_57": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_57",),
    ),
    "melos_tiles_shop_signs_02_58": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_58",),
    ),
    "melos_tiles_shop_signs_02_59": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_59",),
    ),
    "melos_tiles_shop_signs_02_6": (wall_prints.make, ("melos_tiles_shop_signs_02_6",)),
    "melos_tiles_shop_signs_02_60": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_60",),
    ),
    "melos_tiles_shop_signs_02_61": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_61",),
    ),
    "melos_tiles_shop_signs_02_62": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_62",),
    ),
    "melos_tiles_shop_signs_02_63": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_63",),
    ),
    "melos_tiles_shop_signs_02_64": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_64",),
    ),
    "melos_tiles_shop_signs_02_65": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_65",),
    ),
    "melos_tiles_shop_signs_02_66": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_66",),
    ),
    "melos_tiles_shop_signs_02_67": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_67",),
    ),
    "melos_tiles_shop_signs_02_68": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_68",),
    ),
    "melos_tiles_shop_signs_02_69": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_69",),
    ),
    "melos_tiles_shop_signs_02_7": (wall_prints.make, ("melos_tiles_shop_signs_02_7",)),
    "melos_tiles_shop_signs_02_70": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_70",),
    ),
    "melos_tiles_shop_signs_02_71": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_71",),
    ),
    "melos_tiles_shop_signs_02_72": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_72",),
    ),
    "melos_tiles_shop_signs_02_73": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_73",),
    ),
    "melos_tiles_shop_signs_02_74": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_74",),
    ),
    "melos_tiles_shop_signs_02_75": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_75",),
    ),
    "melos_tiles_shop_signs_02_76": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_76",),
    ),
    "melos_tiles_shop_signs_02_77": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_77",),
    ),
    "melos_tiles_shop_signs_02_78": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_78",),
    ),
    "melos_tiles_shop_signs_02_79": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_79",),
    ),
    "melos_tiles_shop_signs_02_8": (wall_prints.make, ("melos_tiles_shop_signs_02_8",)),
    "melos_tiles_shop_signs_02_80": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_80",),
    ),
    "melos_tiles_shop_signs_02_81": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_81",),
    ),
    "melos_tiles_shop_signs_02_82": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_82",),
    ),
    "melos_tiles_shop_signs_02_83": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_83",),
    ),
    "melos_tiles_shop_signs_02_84": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_84",),
    ),
    "melos_tiles_shop_signs_02_85": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_85",),
    ),
    "melos_tiles_shop_signs_02_86": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_86",),
    ),
    "melos_tiles_shop_signs_02_87": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_87",),
    ),
    "melos_tiles_shop_signs_02_88": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_88",),
    ),
    "melos_tiles_shop_signs_02_89": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_89",),
    ),
    "melos_tiles_shop_signs_02_9": (wall_prints.make, ("melos_tiles_shop_signs_02_9",)),
    "melos_tiles_shop_signs_02_90": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_90",),
    ),
    "melos_tiles_shop_signs_02_91": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_91",),
    ),
    "melos_tiles_shop_signs_02_92": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_92",),
    ),
    "melos_tiles_shop_signs_02_93": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_93",),
    ),
    "melos_tiles_shop_signs_02_94": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_94",),
    ),
    "melos_tiles_shop_signs_02_95": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_95",),
    ),
    "melos_tiles_shop_signs_02_96": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_96",),
    ),
    "melos_tiles_shop_signs_02_97": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_97",),
    ),
    "melos_tiles_shop_signs_02_98": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_98",),
    ),
    "melos_tiles_shop_signs_02_99": (
        wall_prints.make,
        ("melos_tiles_shop_signs_02_99",),
    ),
    "melos_tiles_wall_deco_02_118": (
        wall_prints.make,
        ("melos_tiles_wall_deco_02_118",),
    ),
    "melos_tiles_wall_deco_02_119": (
        wall_prints.make,
        ("melos_tiles_wall_deco_02_119",),
    ),
    "melos_tiles_wall_deco_03_38": (wall_prints.make, ("melos_tiles_wall_deco_03_38",)),
    "melos_tiles_wall_deco_03_39": (wall_prints.make, ("melos_tiles_wall_deco_03_39",)),
    "melos_tiles_walls_special_03_20": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_20",),
    ),
    "melos_tiles_walls_special_03_21": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_21",),
    ),
    "melos_tiles_walls_special_03_22": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_22",),
    ),
    "melos_tiles_walls_special_03_23": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_23",),
    ),
    "melos_tiles_walls_special_03_28": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_28",),
    ),
    "melos_tiles_walls_special_03_29": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_29",),
    ),
    "melos_tiles_walls_special_03_30": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_30",),
    ),
    "melos_tiles_walls_special_03_31": (
        wall_prints.make,
        ("melos_tiles_walls_special_03_31",),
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
