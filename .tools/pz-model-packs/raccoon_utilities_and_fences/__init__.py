"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import police_station_air_conditioner
from . import police_station_vending2
from . import wasteland_barbed_pillar
from . import wasteland_wire_mesh_barbed1
from . import wasteland_wire_mesh_corner
from . import west_office_table

ROUTES = {
    **dict.fromkeys(
        ("shisan_rpd6_124", "shisan_rpd6_125"),
        (police_station_air_conditioner.make, ("shisan_rpd6_124", "shisan_rpd6_125")),
    ),
    **dict.fromkeys(
        ("shisan_rpd6_60", "shisan_rpd6_61", "shisan_rpd6_62", "shisan_rpd6_63"),
        (
            police_station_vending2.make,
            ("shisan_rpd6_60", "shisan_rpd6_61", "shisan_rpd6_62", "shisan_rpd6_63"),
        ),
    ),
    **dict.fromkeys(("shisan_rpd6_91",), (west_office_table.make, ("shisan_rpd6_91",))),
    **dict.fromkeys(
        ("shisan_wasteland_102",),
        (wasteland_wire_mesh_corner.make, ("shisan_wasteland_102",)),
    ),
    **dict.fromkeys(
        ("shisan_wasteland_103",),
        (wasteland_barbed_pillar.make, ("shisan_wasteland_103",)),
    ),
    **dict.fromkeys(
        ("shisan_wasteland_56", "shisan_wasteland_59"),
        (
            wasteland_wire_mesh_barbed1.make,
            ("shisan_wasteland_56", "shisan_wasteland_59"),
        ),
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited RaccoonCityB42 properties changed: {name}")
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(f"Exact RaccoonCityB42 art is required: {member}")
        verify_crop(member, *source_art[member])
    material_fields = {}
    mesh, description = generator(
        owner,
        name,
        source_props,
        values,
        image,
        material_fields,
        {member: source_art[member] for member in members},
    )
    images.update(
        {
            key: material_fields[key]
            for _, key, _ in mesh.faces
            if key in material_fields
        }
    )
    return mesh, description
