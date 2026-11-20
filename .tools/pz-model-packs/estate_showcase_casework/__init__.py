"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import bath_wall_shelves
from . import desk_agm
from . import drawers_roca
from . import furniture01_52
from . import furniture03_08
from . import furniture03_24
from . import furniture03_32
from . import ribbed_locker
from . import wardrobe_vsw
from . import wsn_locker

ROUTES = {
    **dict.fromkeys(
        ("robin_furniture02_14", "robin_furniture02_15"),
        (bath_wall_shelves.make, ("robin_furniture02_14", "robin_furniture02_15")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture02_52",
            "robin_furniture02_53",
            "robin_furniture02_54",
            "robin_furniture02_55",
        ),
        (
            desk_agm.make,
            (
                "robin_furniture02_52",
                "robin_furniture02_53",
                "robin_furniture02_54",
                "robin_furniture02_55",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture01_24",
            "robin_furniture01_26",
            "robin_furniture01_28",
            "robin_furniture01_30",
        ),
        (
            drawers_roca.make,
            (
                "robin_furniture01_24",
                "robin_furniture01_26",
                "robin_furniture01_28",
                "robin_furniture01_30",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture01_52",), (furniture01_52.make, ("robin_furniture01_52",))
    ),
    **dict.fromkeys(
        ("robin_furniture03_10", "robin_furniture03_8"),
        (furniture03_08.make, ("robin_furniture03_10", "robin_furniture03_8")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_24",
            "robin_furniture03_26",
            "robin_furniture03_28",
            "robin_furniture03_30",
        ),
        (
            furniture03_24.make,
            (
                "robin_furniture03_24",
                "robin_furniture03_26",
                "robin_furniture03_28",
                "robin_furniture03_30",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_32",
            "robin_furniture03_33",
            "robin_furniture03_34",
            "robin_furniture03_35",
        ),
        (
            furniture03_32.make,
            (
                "robin_furniture03_32",
                "robin_furniture03_33",
                "robin_furniture03_34",
                "robin_furniture03_35",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_36",
            "robin_furniture03_38",
            "robin_furniture03_56",
            "robin_furniture03_58",
            "robin_furniture03_60",
            "robin_furniture03_62",
        ),
        (
            ribbed_locker.make,
            (
                "robin_furniture03_36",
                "robin_furniture03_38",
                "robin_furniture03_56",
                "robin_furniture03_58",
                "robin_furniture03_60",
                "robin_furniture03_62",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture01_16", "robin_furniture01_18"),
        (wardrobe_vsw.make, ("robin_furniture01_16", "robin_furniture01_18")),
    ),
    **dict.fromkeys(
        ("robin_decoration01_14", "robin_decoration01_15"),
        (wsn_locker.make, ("robin_decoration01_14", "robin_decoration01_15")),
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
