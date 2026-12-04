"""Source-verified Grapeseed family models."""

import json
from hashlib import sha256

from .geometry import FIXED, OWNER, make as make_geometry
from .source import SOURCE, verify_crop

NAMES = (*SOURCE, *FIXED)


def make(owner, name, props, values, image, images, source_art=None):
    if owner == OWNER and name in FIXED:
        return make_geometry(owner, name, props, values, image, images, source_art)
    if owner != OWNER or name not in SOURCE:
        return None
    encoded = json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Grapeseed properties changed: {name}")
    verify_crop(name, values, image)
    for member in (name,):
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Grapeseed art is required: {member}")
        verify_crop(member, *source_art[member])
    materials = {}
    mesh, description = make_geometry(
        owner, name, props, values, image, materials, source_art
    )
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
