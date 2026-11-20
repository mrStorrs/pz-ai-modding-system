"""Build source-verified Pert's Party Tiles furniture and floor props."""

import json
from hashlib import sha256

from .figures import make as figure
from .props import OWNER, make as prop
from .source import SOURCE, verify_crop

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    original = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    encoded = json.dumps(original, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Pert's Party Tiles properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact Pert's Party Tiles art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    generator = figure if name.startswith("pert_halloween_02_") else prop
    mesh, description = generator(
        owner, name, original, values, image, materials, source_art
    )
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
