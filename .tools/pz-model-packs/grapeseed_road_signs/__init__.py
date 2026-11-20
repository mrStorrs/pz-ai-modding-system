"""Source-verified Grapeseed family models."""

import json
from hashlib import sha256

from .geometry import OWNER, make as make_geometry
from .source import SOURCE, verify_crop

NAMES = tuple(SOURCE)

SOURCE_MEMBERS = {
    "grapeseed_deco_01_16": ("grapeseed_deco_01_17", "grapeseed_deco_01_16"),
    "grapeseed_deco_01_17": ("grapeseed_deco_01_17", "grapeseed_deco_01_16"),
    "grapeseed_deco_01_18": ("grapeseed_deco_01_19", "grapeseed_deco_01_18"),
    "grapeseed_deco_01_19": ("grapeseed_deco_01_19", "grapeseed_deco_01_18"),
    "grapeseed_deco_01_24": ("grapeseed_deco_01_25", "grapeseed_deco_01_24"),
    "grapeseed_deco_01_25": ("grapeseed_deco_01_25", "grapeseed_deco_01_24"),
    "location_gas_paperco_01_44": (
        "location_gas_paperco_01_44",
        "location_gas_paperco_01_45",
    ),
    "location_gas_paperco_01_45": (
        "location_gas_paperco_01_44",
        "location_gas_paperco_01_45",
    ),
    "location_gas_paperco_01_61": (
        "location_gas_paperco_01_62",
        "location_gas_paperco_01_61",
    ),
    "location_gas_paperco_01_62": (
        "location_gas_paperco_01_62",
        "location_gas_paperco_01_61",
    ),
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
