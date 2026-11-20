"""Build source-verified HavenFall seating, freezer cases, and shop signs."""

import json
from hashlib import sha256

from .seating_and_freezer import OWNER, make as furniture
from .signs import make as sign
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
        raise ValueError(f"Audited HavenFall shop fixture artwork changed: {name}")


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
        raise ValueError(f"Audited HavenFall shop fixture properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact shop fixture art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    generator = sign if name.startswith("HavenFall-signs-01_") else furniture
    mesh, description = generator(owner, name, original, values, image, materials)
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
