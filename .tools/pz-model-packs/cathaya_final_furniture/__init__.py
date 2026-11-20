"""Build the final audited Cathaya porcelain fixtures and display props."""

import json
from hashlib import sha256

from . import (
    bathroom,
    body_bag,
    command_block,
    corpse1,
    corpse2,
    corpse3,
    display_skeleton,
    head1,
    plastic_hazmat,
    skulls1,
    skulls2,
)
from .source import SOURCE, verify_crop

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = tuple(SOURCE)
FURNITURE = {
    (0, 1): plastic_hazmat.make,
    (2, 3): display_skeleton.make,
    (4, 5): skulls1.make,
    (6, 7): skulls2.make,
    tuple(range(8, 16)): bathroom.make,
    (24, 25): corpse1.make,
    (26, 27): corpse2.make,
    (28, 29): corpse3.make,
    (30, 31): head1.make,
    (32, 33, 34, 35): body_bag.make,
    (36, 37): command_block.make,
}
GENERATORS = {
    index: (family, make) for family, make in FURNITURE.items() for index in family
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
        raise ValueError(f"Audited Cathaya furniture properties changed: {name}")
    verify_crop(name, values, image)
    family, generator = GENERATORS[int(name.rsplit("_", 1)[1])]
    for index in family:
        member = f"cathaya_furniture_03_{index}"
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Cathaya furniture art is required: {member}")
        verify_crop(member, *source_art[member])
    materials = {}
    mesh, description = generator(
        owner, name, original, values, image, materials, source_art
    )
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
