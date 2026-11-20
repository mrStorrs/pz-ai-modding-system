"""Exact source routing for the reviewed Constown models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import carhartt_sign
from . import e_sign
from . import hardware_store_sign
from . import keep_out_sign
from . import l_sign
from . import m_sign
from . import monkey_business_sign
from . import o_sign
from . import open_sign
from . import red_thread_sign
from . import starshine_vhs_sign
from . import t_sign

ROUTES = {
    **dict.fromkeys(
        ("pineville_signs_01_17", "pineville_signs_01_18"),
        (carhartt_sign.make, ("pineville_signs_01_17", "pineville_signs_01_18")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_11",), (e_sign.make, ("pineville_signs_03_11",))
    ),
    **dict.fromkeys(
        ("pineville_signs_03_32",),
        (hardware_store_sign.make, ("pineville_signs_03_32",)),
    ),
    **dict.fromkeys(
        ("pineville_signs_02_14", "pineville_signs_02_15"),
        (keep_out_sign.make, ("pineville_signs_02_14", "pineville_signs_02_15")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_12",), (l_sign.make, ("pineville_signs_03_12",))
    ),
    **dict.fromkeys(
        ("pineville_signs_03_8",), (m_sign.make, ("pineville_signs_03_8",))
    ),
    **dict.fromkeys(
        ("pineville_signs_01_16",),
        (monkey_business_sign.make, ("pineville_signs_01_16",)),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_9",), (o_sign.make, ("pineville_signs_03_9",))
    ),
    **dict.fromkeys(
        ("pineville_signs_01_22", "pineville_signs_01_7"),
        (open_sign.make, ("pineville_signs_01_22", "pineville_signs_01_7")),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_29", "pineville_signs_03_30", "pineville_signs_03_31"),
        (
            red_thread_sign.make,
            ("pineville_signs_03_29", "pineville_signs_03_30", "pineville_signs_03_31"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_5", "pineville_signs_03_6", "pineville_signs_03_7"),
        (
            starshine_vhs_sign.make,
            ("pineville_signs_03_5", "pineville_signs_03_6", "pineville_signs_03_7"),
        ),
    ),
    **dict.fromkeys(
        ("pineville_signs_03_10",), (t_sign.make, ("pineville_signs_03_10",))
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Constown properties changed: {name}")
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Constown art is required: {member}")
        verify_crop(member, *source_art[member])
    material_fields = {}
    mesh, description = generator(
        owner, name, source_props, values, image, material_fields, source_art
    )
    images.update(
        {
            key: material_fields[key]
            for _, key, _ in mesh.faces
            if key in material_fields
        }
    )
    return mesh, description
