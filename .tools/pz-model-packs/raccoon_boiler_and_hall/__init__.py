"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import boiler_room_chair1
from . import boiler_room_device1
from . import boiler_room_device2
from . import boiler_room_device4
from . import boiler_room_device7
from . import boiler_room_office_desk
from . import boiler_room_sundries1
from . import boiler_room_table1
from . import friendship_hall_chair1
from . import friendship_hall_table1
from . import friendship_hall_table2
from . import friendship_hall_unicorn

ROUTES = {
    **dict.fromkeys(('shisan_rpd5_18',), (boiler_room_chair1.make, ('shisan_rpd5_18',))),
    **dict.fromkeys(('shisan_rpd5_0', 'shisan_rpd5_1', 'shisan_rpd5_2'), (boiler_room_device1.make, ('shisan_rpd5_0', 'shisan_rpd5_1', 'shisan_rpd5_2'))),
    **dict.fromkeys(('shisan_rpd5_3', 'shisan_rpd5_4', 'shisan_rpd5_5', 'shisan_rpd5_6'), (boiler_room_device2.make, ('shisan_rpd5_3', 'shisan_rpd5_4', 'shisan_rpd5_5', 'shisan_rpd5_6'))),
    **dict.fromkeys(('shisan_rpd5_20', 'shisan_rpd5_21'), (boiler_room_device4.make, ('shisan_rpd5_20', 'shisan_rpd5_21'))),
    **dict.fromkeys(('shisan_rpd5_26', 'shisan_rpd5_27'), (boiler_room_device7.make, ('shisan_rpd5_26', 'shisan_rpd5_27'))),
    **dict.fromkeys(('shisan_rpd5_16', 'shisan_rpd5_17'), (boiler_room_office_desk.make, ('shisan_rpd5_16', 'shisan_rpd5_17'))),
    **dict.fromkeys(('shisan_rpd5_14', 'shisan_rpd5_15'), (boiler_room_sundries1.make, ('shisan_rpd5_14', 'shisan_rpd5_15'))),
    **dict.fromkeys(('shisan_rpd5_28', 'shisan_rpd5_29'), (boiler_room_table1.make, ('shisan_rpd5_28', 'shisan_rpd5_29'))),
    **dict.fromkeys(('shisan_rpd5_46',), (friendship_hall_chair1.make, ('shisan_rpd5_46',))),
    **dict.fromkeys(('shisan_rpd5_44',), (friendship_hall_table1.make, ('shisan_rpd5_44',))),
    **dict.fromkeys(('shisan_rpd5_45',), (friendship_hall_table2.make, ('shisan_rpd5_45',))),
    **dict.fromkeys(('shisan_rpd5_42', 'shisan_rpd5_43'), (friendship_hall_unicorn.make, ('shisan_rpd5_42', 'shisan_rpd5_43'))),
}

NAMES = tuple(SOURCE)

def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in ROUTES:
        return None
    source_props = {key: value for key, value in props.items() if not key.startswith("_")}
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
    mesh, description = generator(owner, name, source_props, values, image, material_fields, {member: source_art[member] for member in members})
    images.update({key: material_fields[key] for _, key, _ in mesh.faces if key in material_fields})
    return mesh, description
