"""Build source-verified HavenFall awnings and bookshelf door states."""

import json
from hashlib import sha256

from .awnings import OWNER, make as awning
from .door import make as door
from .source import SOURCE

NAMES = tuple(SOURCE)


def verify_crop(name, values, image):
    packing, digest, _ = SOURCE[name]
    if (
        tuple(values) != packing
        or image.mode != "RGBA"
        or image.size != packing[2:4]
        or sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError(f"Audited HavenFall awning or door artwork changed: {name}")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    encoded = json.dumps(original, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited HavenFall awning or door properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact awning or door art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    generator = awning if name.startswith("HavenFall-canopy-01_") else door
    mesh, description = generator(owner, name, original, values, image, materials)
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
