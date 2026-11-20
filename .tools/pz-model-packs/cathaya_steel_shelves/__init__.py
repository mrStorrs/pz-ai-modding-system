"""Build the exact audited Cathaya Valley steel shelving variants."""

import json
from hashlib import sha256

from .geometry import NAMES, OWNER, make as make_geometry
from .source import SOURCE, verify_crop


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
        raise ValueError(f"Audited Cathaya shelf properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact Cathaya shelf art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    return make_geometry(owner, name, original, values, image, images, source_art)
