"""Source-verified Grapeseed store fixtures and tabletop props."""

import json
from hashlib import sha256

from .geometry import OWNER, make as make_geometry
from .source import SOURCE, verify_crop

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    encoded = json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Grapeseed properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact Grapeseed art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    mesh, description = make_geometry(owner, name, props, values, image, materials)
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
