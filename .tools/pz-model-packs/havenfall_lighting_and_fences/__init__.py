"""Build source-verified lights, barriers and the masonry well."""

import json
from hashlib import sha256

from .barriers import OWNER, make as barrier
from .lighting import make as light
from .well import make as well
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
        raise ValueError(
            f"Audited HavenFall lighting or fence fixture artwork changed: {name}"
        )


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
        raise ValueError(
            f"Audited HavenFall lighting or fence fixture properties changed: {name}"
        )
    if not source_art or name not in source_art:
        raise ValueError(f"Exact lighting or fence fixture art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    if name.startswith("HavenFall-lighting-01_"):
        generator = light
    elif name.rsplit("_", 1)[1] in {"16", "17", "18"}:
        generator = well
    else:
        generator = barrier
    mesh, description = generator(owner, name, original, values, image, materials)
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
