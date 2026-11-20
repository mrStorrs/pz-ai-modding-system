"""Route validated Cathaya Valley fixtures to their geometry and finish builders."""

import json
from hashlib import sha256

from . import crates, ground_props, helicopter, signs, storage
from .source import SOURCE, verify_crop

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = tuple(SOURCE)
GENERATORS = {
    name: module.make
    for module in (crates, ground_props, helicopter, signs, storage)
    for name in module.NAMES
}
ASSEMBLIES = (
    (42, 43),
    (44, 45),
    (50, 51),
    (52, 53),
    (72, 73),
    (114, 115),
    (116, 117),
)
SOURCE_MEMBERS = {
    f"cathaya_furniture_01_{index}": tuple(
        f"cathaya_furniture_01_{n}" for n in ensemble
    )
    for ensemble in ASSEMBLIES
    for index in ensemble
}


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
        raise ValueError(f"Audited Cathaya fixture properties changed: {name}")
    verify_crop(name, values, image)
    for member in SOURCE_MEMBERS.get(name, (name,)):
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Cathaya fixture art is required: {member}")
        verify_crop(member, *source_art[member])
    materials = {}
    mesh, description = GENERATORS[name](
        owner, name, original, values, image, materials, source_art
    )
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
