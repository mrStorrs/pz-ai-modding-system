"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import box_glc01
from . import box_glc02
from . import decoration01_0
from . import decoration01_10
from . import decoration01_16
from . import decoration01_23
from . import decoration01_26
from . import decoration01_46
from . import decoration01_48
from . import furniture01_46
from . import furniture04_22
from . import furniture04_46
from . import furniture04_47
from . import longyue_record_box
from . import sakura_record_box
from . import table_flower

ROUTES = {
    **dict.fromkeys(
        ("robin_furniture02_48", "robin_furniture02_49"),
        (box_glc01.make, ("robin_furniture02_48", "robin_furniture02_49")),
    ),
    **dict.fromkeys(
        ("robin_furniture02_50", "robin_furniture02_51"),
        (box_glc02.make, ("robin_furniture02_50", "robin_furniture02_51")),
    ),
    **dict.fromkeys(
        (
            "robin_decoration01_0",
            "robin_decoration01_1",
            "robin_decoration01_2",
            "robin_decoration01_3",
        ),
        (
            decoration01_0.make,
            (
                "robin_decoration01_0",
                "robin_decoration01_1",
                "robin_decoration01_2",
                "robin_decoration01_3",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_decoration01_10", "robin_decoration01_11"),
        (decoration01_10.make, ("robin_decoration01_10", "robin_decoration01_11")),
    ),
    **dict.fromkeys(
        ("robin_decoration01_16", "robin_decoration01_17"),
        (decoration01_16.make, ("robin_decoration01_16", "robin_decoration01_17")),
    ),
    **dict.fromkeys(
        ("robin_decoration01_23",), (decoration01_23.make, ("robin_decoration01_23",))
    ),
    **dict.fromkeys(
        ("robin_decoration01_26", "robin_decoration01_27"),
        (decoration01_26.make, ("robin_decoration01_26", "robin_decoration01_27")),
    ),
    **dict.fromkeys(
        ("robin_decoration01_46", "robin_decoration01_47"),
        (decoration01_46.make, ("robin_decoration01_46", "robin_decoration01_47")),
    ),
    **dict.fromkeys(
        (
            "robin_decoration01_48",
            "robin_decoration01_49",
            "robin_decoration01_50",
            "robin_decoration01_51",
        ),
        (
            decoration01_48.make,
            (
                "robin_decoration01_48",
                "robin_decoration01_49",
                "robin_decoration01_50",
                "robin_decoration01_51",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture01_46", "robin_furniture01_47"),
        (furniture01_46.make, ("robin_furniture01_46", "robin_furniture01_47")),
    ),
    **dict.fromkeys(
        ("robin_furniture04_22", "robin_furniture04_23"),
        (furniture04_22.make, ("robin_furniture04_22", "robin_furniture04_23")),
    ),
    **dict.fromkeys(
        ("robin_furniture04_46",), (furniture04_46.make, ("robin_furniture04_46",))
    ),
    **dict.fromkeys(
        ("robin_furniture04_47",), (furniture04_47.make, ("robin_furniture04_47",))
    ),
    **dict.fromkeys(
        ("robin_decoration01_8", "robin_decoration01_9"),
        (longyue_record_box.make, ("robin_decoration01_8", "robin_decoration01_9")),
    ),
    **dict.fromkeys(
        ("robin_decoration01_44", "robin_decoration01_45"),
        (sakura_record_box.make, ("robin_decoration01_44", "robin_decoration01_45")),
    ),
    **dict.fromkeys(
        ("robin_garden02_52",), (table_flower.make, ("robin_garden02_52",))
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
