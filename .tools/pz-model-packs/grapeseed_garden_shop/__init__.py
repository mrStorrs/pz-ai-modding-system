"""Source-verified Grapeseed family models."""

import json
from hashlib import sha256

from .geometry import OWNER, make as make_geometry
from .source import SOURCE, verify_crop

NAMES = tuple(SOURCE)

DARK_PLANTERS = tuple(f"location_garden_goods_01_{i}" for i in range(24,30))
SOURCE_MEMBERS = {
    **dict.fromkeys(DARK_PLANTERS, DARK_PLANTERS),
    **{f"location_garden_goods_01_{i}": (f"location_garden_goods_01_{i}", "location_garden_goods_01_10") for i in (32,33,34)},
    "location_garden_goods_01_40": tuple(f"location_garden_goods_01_{i}" for i in (40,41,23)),
    "location_garden_goods_01_41": tuple(f"location_garden_goods_01_{i}" for i in (40,41,23,10,12)),
    "location_garden_goods_01_38": tuple(f"location_garden_goods_01_{i}" for i in (38,39,40)),
    "location_garden_goods_01_39": tuple(f"location_garden_goods_01_{i}" for i in (38,39,23)),
    "location_garden_goods_01_15": ("location_garden_goods_01_13", "location_garden_goods_01_15"),
    'location_garden_goods_01_48': ('location_garden_goods_01_49', 'location_garden_goods_01_48'),
    'location_garden_goods_01_49': ('location_garden_goods_01_49', 'location_garden_goods_01_48'),
    'location_garden_goods_01_50': ('location_garden_goods_01_50', 'location_garden_goods_01_51'),
    'location_garden_goods_01_51': ('location_garden_goods_01_50', 'location_garden_goods_01_51'),
    'location_garden_goods_01_52': ('location_garden_goods_01_53', 'location_garden_goods_01_52'),
    'location_garden_goods_01_53': ('location_garden_goods_01_53', 'location_garden_goods_01_52'),
    'location_garden_goods_01_54': ('location_garden_goods_01_54', 'location_garden_goods_01_55'),
    'location_garden_goods_01_55': ('location_garden_goods_01_54', 'location_garden_goods_01_55'),
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    encoded = json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Grapeseed properties changed: {name}")
    verify_crop(name, values, image)
    for member in SOURCE_MEMBERS.get(name, (name,)):
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Grapeseed art is required: {member}")
        verify_crop(member, *source_art[member])
    materials = {}
    mesh, description = make_geometry(
        owner, name, props, values, image, materials, source_art
    )
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
