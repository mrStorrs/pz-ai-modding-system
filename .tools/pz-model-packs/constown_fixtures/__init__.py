"""Exact source routing for the reviewed Constown models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import ananez_g130
from . import ananez_g131
from . import ananez_s666
from . import grey_floor_lamp
from . import industry_fixture
from . import portable_barrier
from . import red_floor_lamp
from . import shopping_cart
from . import strip_stand
from . import strip_stand_stairs
from . import valutech_mdl13h

ROUTES = {
    **dict.fromkeys(
        ("pineville_tiles_03_34", "pineville_tiles_03_35"),
        (ananez_g130.make, ("pineville_tiles_03_34", "pineville_tiles_03_35")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_32", "pineville_tiles_03_33"),
        (ananez_g131.make, ("pineville_tiles_03_32", "pineville_tiles_03_33")),
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_36", "pineville_tiles_03_37"),
        (ananez_s666.make, ("pineville_tiles_03_36", "pineville_tiles_03_37")),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_03_25",
            "pineville_tiles_03_27",
            "pineville_tiles_03_29",
            "pineville_tiles_03_31",
        ),
        (
            grey_floor_lamp.make,
            (
                "pineville_tiles_03_25",
                "pineville_tiles_03_27",
                "pineville_tiles_03_29",
                "pineville_tiles_03_31",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_industry_40",), (industry_fixture.make, ("pineville_industry_40",))
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_03_54",
            "pineville_tiles_03_55",
            "pineville_tiles_03_62",
            "pineville_tiles_03_63",
        ),
        (
            portable_barrier.make,
            (
                "pineville_tiles_03_54",
                "pineville_tiles_03_55",
                "pineville_tiles_03_62",
                "pineville_tiles_03_63",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_03_24",
            "pineville_tiles_03_26",
            "pineville_tiles_03_28",
            "pineville_tiles_03_30",
        ),
        (
            red_floor_lamp.make,
            (
                "pineville_tiles_03_24",
                "pineville_tiles_03_26",
                "pineville_tiles_03_28",
                "pineville_tiles_03_30",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_03_48",
            "pineville_tiles_03_49",
            "pineville_tiles_03_50",
            "pineville_tiles_03_51",
        ),
        (
            shopping_cart.make,
            (
                "pineville_tiles_03_48",
                "pineville_tiles_03_49",
                "pineville_tiles_03_50",
                "pineville_tiles_03_51",
            ),
        ),
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_9",), (strip_stand.make, ("pineville_tiles_03_9",))
    ),
    **dict.fromkeys(
        ("pineville_tiles_03_8",), (strip_stand_stairs.make, ("pineville_tiles_03_8",))
    ),
    **dict.fromkeys(
        (
            "pineville_tiles_03_38",
            "pineville_tiles_03_39",
            "pineville_tiles_03_46",
            "pineville_tiles_03_47",
        ),
        (
            valutech_mdl13h.make,
            (
                "pineville_tiles_03_38",
                "pineville_tiles_03_39",
                "pineville_tiles_03_46",
                "pineville_tiles_03_47",
            ),
        ),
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
