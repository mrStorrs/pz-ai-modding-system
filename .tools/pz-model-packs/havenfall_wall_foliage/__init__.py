"""Build compact wall climbing foliage from verified HavenFall artwork."""

import json
from hashlib import sha256

from .geometry import OWNER, make as generator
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
        raise ValueError(f"Audited HavenFall wall foliage artwork changed: {name}")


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
        raise ValueError(f"Audited HavenFall wall foliage properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact wall foliage art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    mesh, description = generator(owner, name, original, values, image, materials)
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
