"""Exact source routing for the reviewed Estate 39 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import bath_counter_mbcm
from . import bath_mbc
from . import bath_sink_mbcs
from . import bed_m3n2
from . import billiards
from . import cabinet_mfwe
from . import counter_lct
from . import counter_mct
from . import desk_m3t2
from . import furniture01_48
from . import furniture01_50
from . import furniture01_54
from . import furniture02_30
from . import furniture03_12
from . import furniture03_16
from . import furniture04_24
from . import furniture04_42
from . import light_speaker_cabinet
from . import light_vending_vm01
from . import miku_bed_mfwb
from . import pub_bar_table
from . import pub_chair
from . import shelves_fsbl
from . import wfm_locker

ROUTES = {
    **dict.fromkeys(
        (
            "robin_furniture02_0",
            "robin_furniture02_1",
            "robin_furniture02_2",
            "robin_furniture02_3",
        ),
        (
            bath_counter_mbcm.make,
            (
                "robin_furniture02_0",
                "robin_furniture02_1",
                "robin_furniture02_2",
                "robin_furniture02_3",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture02_10",
            "robin_furniture02_11",
            "robin_furniture02_8",
            "robin_furniture02_9",
        ),
        (
            bath_mbc.make,
            (
                "robin_furniture02_10",
                "robin_furniture02_11",
                "robin_furniture02_8",
                "robin_furniture02_9",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture02_4",
            "robin_furniture02_5",
            "robin_furniture02_6",
            "robin_furniture02_7",
        ),
        (
            bath_sink_mbcs.make,
            (
                "robin_furniture02_4",
                "robin_furniture02_5",
                "robin_furniture02_6",
                "robin_furniture02_7",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture02_56",
            "robin_furniture02_57",
            "robin_furniture02_58",
            "robin_furniture02_63",
        ),
        (
            bed_m3n2.make,
            (
                "robin_furniture02_56",
                "robin_furniture02_57",
                "robin_furniture02_58",
                "robin_furniture02_63",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_decoration01_22",), (billiards.make, ("robin_decoration01_22",))
    ),
    **dict.fromkeys(
        ("robin_furniture01_40", "robin_furniture01_41"),
        (cabinet_mfwe.make, ("robin_furniture01_40", "robin_furniture01_41")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture01_32",
            "robin_furniture01_33",
            "robin_furniture01_34",
            "robin_furniture01_35",
            "robin_furniture01_36",
            "robin_furniture01_37",
            "robin_furniture01_38",
            "robin_furniture01_39",
        ),
        (
            counter_lct.make,
            (
                "robin_furniture01_32",
                "robin_furniture01_33",
                "robin_furniture01_34",
                "robin_furniture01_35",
                "robin_furniture01_36",
                "robin_furniture01_37",
                "robin_furniture01_38",
                "robin_furniture01_39",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture01_56",
            "robin_furniture01_57",
            "robin_furniture01_58",
            "robin_furniture01_59",
            "robin_furniture01_60",
            "robin_furniture01_61",
            "robin_furniture01_62",
            "robin_furniture01_63",
        ),
        (
            counter_mct.make,
            (
                "robin_furniture01_56",
                "robin_furniture01_57",
                "robin_furniture01_58",
                "robin_furniture01_59",
                "robin_furniture01_60",
                "robin_furniture01_61",
                "robin_furniture01_62",
                "robin_furniture01_63",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture02_16",
            "robin_furniture02_17",
            "robin_furniture02_18",
            "robin_furniture02_19",
            "robin_furniture02_20",
            "robin_furniture02_21",
        ),
        (
            desk_m3t2.make,
            (
                "robin_furniture02_16",
                "robin_furniture02_17",
                "robin_furniture02_18",
                "robin_furniture02_19",
                "robin_furniture02_20",
                "robin_furniture02_21",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture01_48",), (furniture01_48.make, ("robin_furniture01_48",))
    ),
    **dict.fromkeys(
        ("robin_furniture01_50",), (furniture01_50.make, ("robin_furniture01_50",))
    ),
    **dict.fromkeys(
        ("robin_furniture01_54",), (furniture01_54.make, ("robin_furniture01_54",))
    ),
    **dict.fromkeys(
        ("robin_furniture02_30", "robin_furniture02_31"),
        (furniture02_30.make, ("robin_furniture02_30", "robin_furniture02_31")),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_12",
            "robin_furniture03_13",
            "robin_furniture03_14",
            "robin_furniture03_15",
        ),
        (
            furniture03_12.make,
            (
                "robin_furniture03_12",
                "robin_furniture03_13",
                "robin_furniture03_14",
                "robin_furniture03_15",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_16",
            "robin_furniture03_18",
            "robin_furniture03_20",
            "robin_furniture03_22",
        ),
        (
            furniture03_16.make,
            (
                "robin_furniture03_16",
                "robin_furniture03_18",
                "robin_furniture03_20",
                "robin_furniture03_22",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture04_24",
            "robin_furniture04_25",
            "robin_furniture04_26",
            "robin_furniture04_27",
        ),
        (
            furniture04_24.make,
            (
                "robin_furniture04_24",
                "robin_furniture04_25",
                "robin_furniture04_26",
                "robin_furniture04_27",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture04_42",
            "robin_furniture04_43",
            "robin_furniture04_44",
            "robin_furniture04_45",
        ),
        (
            furniture04_42.make,
            (
                "robin_furniture04_42",
                "robin_furniture04_43",
                "robin_furniture04_44",
                "robin_furniture04_45",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_38", "robin_furniture_light01_39"),
        (
            light_speaker_cabinet.make,
            ("robin_furniture_light01_38", "robin_furniture_light01_39"),
        ),
    ),
    **dict.fromkeys(
        ("robin_furniture_light01_0", "robin_furniture_light01_2"),
        (
            light_vending_vm01.make,
            ("robin_furniture_light01_0", "robin_furniture_light01_2"),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture01_0",
            "robin_furniture01_1",
            "robin_furniture01_2",
            "robin_furniture01_3",
            "robin_furniture01_4",
            "robin_furniture01_5",
            "robin_furniture01_6",
            "robin_furniture01_7",
        ),
        (
            miku_bed_mfwb.make,
            (
                "robin_furniture01_0",
                "robin_furniture01_1",
                "robin_furniture01_2",
                "robin_furniture01_3",
                "robin_furniture01_4",
                "robin_furniture01_5",
                "robin_furniture01_6",
                "robin_furniture01_7",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture01_20",
            "robin_furniture01_21",
            "robin_furniture01_22",
            "robin_furniture01_23",
        ),
        (
            pub_bar_table.make,
            (
                "robin_furniture01_20",
                "robin_furniture01_21",
                "robin_furniture01_22",
                "robin_furniture01_23",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_cooking01_24",
            "robin_cooking01_25",
            "robin_cooking01_26",
            "robin_cooking01_27",
        ),
        (
            pub_chair.make,
            (
                "robin_cooking01_24",
                "robin_cooking01_25",
                "robin_cooking01_26",
                "robin_cooking01_27",
            ),
        ),
    ),
    **dict.fromkeys(
        (
            "robin_furniture03_40",
            "robin_furniture03_42",
            "robin_furniture03_44",
            "robin_furniture03_48",
            "robin_furniture03_50",
            "robin_furniture03_52",
        ),
        (
            shelves_fsbl.make,
            (
                "robin_furniture03_40",
                "robin_furniture03_42",
                "robin_furniture03_44",
                "robin_furniture03_48",
                "robin_furniture03_50",
                "robin_furniture03_52",
            ),
        ),
    ),
    **dict.fromkeys(
        ("robin_decoration01_12", "robin_decoration01_13"),
        (wfm_locker.make, ("robin_decoration01_12", "robin_decoration01_13")),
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
