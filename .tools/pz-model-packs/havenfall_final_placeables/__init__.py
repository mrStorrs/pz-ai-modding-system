"""Build verified HavenFall hides, sculptures, containers and debris."""

import json
from hashlib import sha256

from .hide_racks import OWNER, GROUPS, make as hide_rack
from .sculptures import make as sculpture
from .trash import make as trash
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
            f"Audited HavenFall ornament or debris artwork changed: {name}"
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
            f"Audited HavenFall ornament or debris properties changed: {name}"
        )
    if not source_art or name not in source_art:
        raise ValueError(f"Exact ornament or debris art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    number = int(name.rsplit("_", 1)[1])
    if name.startswith("HavenFall-trash-01_"):
        generator = trash
    elif number >= 41:
        generator = sculpture
    else:
        generator = hide_rack
        family = next((group for group in GROUPS if number in group), ())
        for value in family:
            tile = f"HavenFall-decorate-03_{value}"
            if tile not in source_art:
                raise ValueError(f"Exact neighboring hide artwork is required: {tile}")
            verify_crop(tile, *source_art[tile])
    mesh, description = generator(
        owner, name, original, values, image, materials, source_art
    )
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
