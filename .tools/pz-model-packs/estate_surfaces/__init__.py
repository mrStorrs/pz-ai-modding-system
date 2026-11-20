"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import printed_surfaces
from . import robin_0
from . import robin_16
from . import robin_20
from . import robin_28
from . import robin_4
from . import robin_40
from . import robin_44
from . import robin_48
from . import robin_54
from . import robin_56
from . import robin_8

ROUTES = {
    "robin_14": (printed_surfaces.make, ("robin_14",)),
    "robin_15": (printed_surfaces.make, ("robin_15",)),
    "robin_22": (printed_surfaces.make, ("robin_22",)),
    "robin_23": (printed_surfaces.make, ("robin_23",)),
    "robin_24": (printed_surfaces.make, ("robin_24",)),
    "robin_25": (printed_surfaces.make, ("robin_25",)),
    "robin_26": (printed_surfaces.make, ("robin_26",)),
    "robin_27": (printed_surfaces.make, ("robin_27",)),
    "robin_30": (printed_surfaces.make, ("robin_30",)),
    "robin_31": (printed_surfaces.make, ("robin_31",)),
    "robin_32": (printed_surfaces.make, ("robin_32",)),
    "robin_33": (printed_surfaces.make, ("robin_33",)),
    "robin_34": (printed_surfaces.make, ("robin_34",)),
    "robin_35": (printed_surfaces.make, ("robin_35",)),
    "robin_36": (printed_surfaces.make, ("robin_36",)),
    "robin_37": (printed_surfaces.make, ("robin_37",)),
    "robin_38": (printed_surfaces.make, ("robin_38",)),
    "robin_39": (printed_surfaces.make, ("robin_39",)),
    "robin_52": (printed_surfaces.make, ("robin_52",)),
    "robin_53": (printed_surfaces.make, ("robin_53",)),
    "robin_rugs01_0": (printed_surfaces.make, ("robin_rugs01_0",)),
    "robin_rugs01_1": (printed_surfaces.make, ("robin_rugs01_1",)),
    "robin_rugs01_10": (printed_surfaces.make, ("robin_rugs01_10",)),
    "robin_rugs01_11": (printed_surfaces.make, ("robin_rugs01_11",)),
    "robin_rugs01_12": (printed_surfaces.make, ("robin_rugs01_12",)),
    "robin_rugs01_13": (printed_surfaces.make, ("robin_rugs01_13",)),
    "robin_rugs01_14": (printed_surfaces.make, ("robin_rugs01_14",)),
    "robin_rugs01_15": (printed_surfaces.make, ("robin_rugs01_15",)),
    "robin_rugs01_16": (printed_surfaces.make, ("robin_rugs01_16",)),
    "robin_rugs01_17": (printed_surfaces.make, ("robin_rugs01_17",)),
    "robin_rugs01_18": (printed_surfaces.make, ("robin_rugs01_18",)),
    "robin_rugs01_19": (printed_surfaces.make, ("robin_rugs01_19",)),
    "robin_rugs01_2": (printed_surfaces.make, ("robin_rugs01_2",)),
    "robin_rugs01_20": (printed_surfaces.make, ("robin_rugs01_20",)),
    "robin_rugs01_21": (printed_surfaces.make, ("robin_rugs01_21",)),
    "robin_rugs01_22": (printed_surfaces.make, ("robin_rugs01_22",)),
    "robin_rugs01_23": (printed_surfaces.make, ("robin_rugs01_23",)),
    "robin_rugs01_24": (printed_surfaces.make, ("robin_rugs01_24",)),
    "robin_rugs01_25": (printed_surfaces.make, ("robin_rugs01_25",)),
    "robin_rugs01_26": (printed_surfaces.make, ("robin_rugs01_26",)),
    "robin_rugs01_27": (printed_surfaces.make, ("robin_rugs01_27",)),
    "robin_rugs01_28": (printed_surfaces.make, ("robin_rugs01_28",)),
    "robin_rugs01_29": (printed_surfaces.make, ("robin_rugs01_29",)),
    "robin_rugs01_3": (printed_surfaces.make, ("robin_rugs01_3",)),
    "robin_rugs01_30": (printed_surfaces.make, ("robin_rugs01_30",)),
    "robin_rugs01_31": (printed_surfaces.make, ("robin_rugs01_31",)),
    "robin_rugs01_32": (printed_surfaces.make, ("robin_rugs01_32",)),
    "robin_rugs01_33": (printed_surfaces.make, ("robin_rugs01_33",)),
    "robin_rugs01_34": (printed_surfaces.make, ("robin_rugs01_34",)),
    "robin_rugs01_35": (printed_surfaces.make, ("robin_rugs01_35",)),
    "robin_rugs01_36": (printed_surfaces.make, ("robin_rugs01_36",)),
    "robin_rugs01_37": (printed_surfaces.make, ("robin_rugs01_37",)),
    "robin_rugs01_4": (printed_surfaces.make, ("robin_rugs01_4",)),
    "robin_rugs01_40": (printed_surfaces.make, ("robin_rugs01_40",)),
    "robin_rugs01_41": (printed_surfaces.make, ("robin_rugs01_41",)),
    "robin_rugs01_42": (printed_surfaces.make, ("robin_rugs01_42",)),
    "robin_rugs01_43": (printed_surfaces.make, ("robin_rugs01_43",)),
    "robin_rugs01_44": (printed_surfaces.make, ("robin_rugs01_44",)),
    "robin_rugs01_45": (printed_surfaces.make, ("robin_rugs01_45",)),
    "robin_rugs01_48": (printed_surfaces.make, ("robin_rugs01_48",)),
    "robin_rugs01_49": (printed_surfaces.make, ("robin_rugs01_49",)),
    "robin_rugs01_5": (printed_surfaces.make, ("robin_rugs01_5",)),
    "robin_rugs01_50": (printed_surfaces.make, ("robin_rugs01_50",)),
    "robin_rugs01_51": (printed_surfaces.make, ("robin_rugs01_51",)),
    "robin_rugs01_8": (printed_surfaces.make, ("robin_rugs01_8",)),
    "robin_rugs01_9": (printed_surfaces.make, ("robin_rugs01_9",)),
    **dict.fromkeys(
        ("robin_0", "robin_1", "robin_2", "robin_3"),
        (robin_0.make, ("robin_0", "robin_1", "robin_2", "robin_3")),
    ),
    **dict.fromkeys(
        ("robin_16", "robin_17", "robin_18", "robin_19"),
        (robin_16.make, ("robin_16", "robin_17", "robin_18", "robin_19")),
    ),
    **dict.fromkeys(
        ("robin_20", "robin_21"), (robin_20.make, ("robin_20", "robin_21"))
    ),
    **dict.fromkeys(
        ("robin_28", "robin_29"), (robin_28.make, ("robin_28", "robin_29"))
    ),
    **dict.fromkeys(
        ("robin_4", "robin_5", "robin_6", "robin_7"),
        (robin_4.make, ("robin_4", "robin_5", "robin_6", "robin_7")),
    ),
    **dict.fromkeys(
        ("robin_40", "robin_41"), (robin_40.make, ("robin_40", "robin_41"))
    ),
    **dict.fromkeys(
        ("robin_44", "robin_45", "robin_46", "robin_47"),
        (robin_44.make, ("robin_44", "robin_45", "robin_46", "robin_47")),
    ),
    **dict.fromkeys(
        ("robin_48", "robin_49", "robin_50", "robin_51"),
        (robin_48.make, ("robin_48", "robin_49", "robin_50", "robin_51")),
    ),
    **dict.fromkeys(
        ("robin_54", "robin_55"), (robin_54.make, ("robin_54", "robin_55"))
    ),
    **dict.fromkeys(
        ("robin_56", "robin_57", "robin_58", "robin_59"),
        (robin_56.make, ("robin_56", "robin_57", "robin_58", "robin_59")),
    ),
    **dict.fromkeys(
        ("robin_10", "robin_11", "robin_12", "robin_13", "robin_8", "robin_9"),
        (
            robin_8.make,
            ("robin_10", "robin_11", "robin_12", "robin_13", "robin_8", "robin_9"),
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
        owner, name, source_props, values, image, material_fields, source_art
    )
    images.update(
        {
            key: material_fields[key]
            for _, key, _ in mesh.faces
            if key in material_fields
        }
    )
    return mesh, description
