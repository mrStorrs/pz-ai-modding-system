"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import black_corner_counter
from . import black_middle_counter
from . import lab_corner_counter
from . import lab_middle_counter
from . import lab_sink
from . import pub_corner_counter
from . import pub_middle_counter
from . import white_corner_counter
from . import white_middle_counter
from . import white_sink_counter
from . import white_wall_counter

ROUTES = {
    **dict.fromkeys(
        (
            "robin_cooking01_10",
            "robin_cooking01_12",
            "robin_cooking01_14",
            "robin_cooking01_8",
        ),
        (
            black_corner_counter.make,
            (
                "robin_cooking01_10",
                "robin_cooking01_12",
                "robin_cooking01_14",
                "robin_cooking01_8",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_11",
            "robin_cooking01_13",
            "robin_cooking01_15",
            "robin_cooking01_9",
        ),
        (
            black_middle_counter.make,
            (
                "robin_cooking01_11",
                "robin_cooking01_13",
                "robin_cooking01_15",
                "robin_cooking01_9",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_0",
            "robin_cooking01_2",
            "robin_cooking01_4",
            "robin_cooking01_6",
        ),
        (
            lab_corner_counter.make,
            (
                "robin_cooking01_0",
                "robin_cooking01_2",
                "robin_cooking01_4",
                "robin_cooking01_6",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_1",
            "robin_cooking01_3",
            "robin_cooking01_5",
            "robin_cooking01_7",
        ),
        (
            lab_middle_counter.make,
            (
                "robin_cooking01_1",
                "robin_cooking01_3",
                "robin_cooking01_5",
                "robin_cooking01_7",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_cooking01_54", "robin_cooking01_55"),
        (lab_sink.make, ("robin_cooking01_54", "robin_cooking01_55")),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_16",
            "robin_cooking01_18",
            "robin_cooking01_20",
            "robin_cooking01_22",
        ),
        (
            pub_corner_counter.make,
            (
                "robin_cooking01_16",
                "robin_cooking01_18",
                "robin_cooking01_20",
                "robin_cooking01_22",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_17",
            "robin_cooking01_19",
            "robin_cooking01_21",
            "robin_cooking01_23",
        ),
        (
            pub_middle_counter.make,
            (
                "robin_cooking01_17",
                "robin_cooking01_19",
                "robin_cooking01_21",
                "robin_cooking01_23",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_40",
            "robin_cooking01_42",
            "robin_cooking01_44",
            "robin_cooking01_46",
        ),
        (
            white_corner_counter.make,
            (
                "robin_cooking01_40",
                "robin_cooking01_42",
                "robin_cooking01_44",
                "robin_cooking01_46",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_41",
            "robin_cooking01_43",
            "robin_cooking01_45",
            "robin_cooking01_47",
        ),
        (
            white_middle_counter.make,
            (
                "robin_cooking01_41",
                "robin_cooking01_43",
                "robin_cooking01_45",
                "robin_cooking01_47",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_48",
            "robin_cooking01_49",
            "robin_cooking01_50",
            "robin_cooking01_51",
        ),
        (
            white_sink_counter.make,
            (
                "robin_cooking01_48",
                "robin_cooking01_49",
                "robin_cooking01_50",
                "robin_cooking01_51",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_cooking01_52", "robin_cooking01_53"),
        (white_wall_counter.make, ("robin_cooking01_52", "robin_cooking01_53")),
    ),
}

NAMES = tuple(SOURCE)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ROUTES:
        return None
    source_props = {
        key: value for key, value in props.items() if not key.startswith("_")
    }
    encoded = json.dumps(source_props, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited Estate 39 properties changed: {name}")
    verify_crop(name, values, image)
    generator, members = ROUTES[name]
    for member in members:
        if not source_art or member not in source_art:
            raise ValueError(f"Exact Estate 39 art is required: {member}")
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
