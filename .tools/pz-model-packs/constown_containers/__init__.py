"""Source-verified Constown family models."""

import json
from hashlib import sha256

from .geometry import OWNER, make as make_geometry
from .source import SOURCE, verify_crop

NAMES = tuple(SOURCE)

SOURCE_MEMBERS = {
    "pineville_containers_40": ("pineville_containers_40", "pineville_containers_41"),
    "pineville_containers_41": ("pineville_containers_40", "pineville_containers_41"),
    "pineville_containers_42": ("pineville_containers_43", "pineville_containers_42"),
    "pineville_containers_43": ("pineville_containers_43", "pineville_containers_42"),
    "pineville_containers_44": ("pineville_containers_44", "pineville_containers_45"),
    "pineville_containers_45": ("pineville_containers_44", "pineville_containers_45"),
    "pineville_containers_46": ("pineville_containers_47", "pineville_containers_46"),
    "pineville_containers_47": ("pineville_containers_47", "pineville_containers_46"),
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Constown properties changed: {name}")
    verify_crop(name, values, image)
    for member in SOURCE_MEMBERS.get(name, (name,)):
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Constown art is required: {member}")
        verify_crop(member, *source_art[member])
    materials = {}
    mesh, description = make_geometry(
        owner, name, props, values, image, materials, source_art
    )
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
