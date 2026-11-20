"""Exact source routing for the reviewed RaccoonCityB42 models."""

import json
from hashlib import sha256

from .source import SOURCE, verify_crop
from . import directors_office_sofa1
from . import directors_wall_cattle1
from . import directors_wall_cattle2
from . import directors_wall_sheep
from . import east_office_bookshelf1
from . import east_office_floor_lamp1
from . import garage_door_opener
from . import oxygen_cylinder1
from . import police_chair
from . import police_folding_chair
from . import police_station_coat_hanger
from . import reception_room_large_table1
from . import reception_room_table2
from . import stars_office_sundries
from . import wasteland_gravel_basin
from . import wasteland_stone_column
from . import wooden_fence3

ROUTES = {
    **dict.fromkeys(('shisan_otherfurniture_10', 'shisan_otherfurniture_11', 'shisan_otherfurniture_12', 'shisan_otherfurniture_13', 'shisan_otherfurniture_14', 'shisan_otherfurniture_15', 'shisan_otherfurniture_8', 'shisan_otherfurniture_9'), (wooden_fence3.make, ('shisan_otherfurniture_10', 'shisan_otherfurniture_11', 'shisan_otherfurniture_12', 'shisan_otherfurniture_13', 'shisan_otherfurniture_14', 'shisan_otherfurniture_15', 'shisan_otherfurniture_8', 'shisan_otherfurniture_9'))),
    **dict.fromkeys(('shisan_rpd2_88', 'shisan_rpd2_89', 'shisan_rpd2_90', 'shisan_rpd2_91', 'shisan_rpd2_92', 'shisan_rpd2_93', 'shisan_rpd2_94', 'shisan_rpd2_95'), (police_chair.make, ('shisan_rpd2_88', 'shisan_rpd2_89', 'shisan_rpd2_90', 'shisan_rpd2_91', 'shisan_rpd2_92', 'shisan_rpd2_93', 'shisan_rpd2_94', 'shisan_rpd2_95'))),
    **dict.fromkeys(('shisan_rpd4_12', 'shisan_rpd4_13', 'shisan_rpd4_14', 'shisan_rpd4_15'), (directors_office_sofa1.make, ('shisan_rpd4_12', 'shisan_rpd4_13', 'shisan_rpd4_14', 'shisan_rpd4_15'))),
    **dict.fromkeys(('shisan_rpd4_96', 'shisan_rpd4_97', 'shisan_rpd4_98', 'shisan_rpd4_99'), (police_folding_chair.make, ('shisan_rpd4_96', 'shisan_rpd4_97', 'shisan_rpd4_98', 'shisan_rpd4_99'))),
    **dict.fromkeys(('shisan_rpd4_104', 'shisan_rpd4_105'), (reception_room_table2.make, ('shisan_rpd4_104', 'shisan_rpd4_105'))),
    **dict.fromkeys(('shisan_rpd4_48', 'shisan_rpd4_49'), (directors_wall_cattle1.make, ('shisan_rpd4_48', 'shisan_rpd4_49'))),
    **dict.fromkeys(('shisan_rpd4_52', 'shisan_rpd4_53'), (directors_wall_cattle2.make, ('shisan_rpd4_52', 'shisan_rpd4_53'))),
    **dict.fromkeys(('shisan_rpd4_54', 'shisan_rpd4_55'), (directors_wall_sheep.make, ('shisan_rpd4_54', 'shisan_rpd4_55'))),
    **dict.fromkeys(('shisan_rpd5_36', 'shisan_rpd5_37', 'shisan_rpd5_38', 'shisan_rpd5_39', 'shisan_rpd5_40', 'shisan_rpd5_41'), (reception_room_large_table1.make, ('shisan_rpd5_36', 'shisan_rpd5_37', 'shisan_rpd5_38', 'shisan_rpd5_39', 'shisan_rpd5_40', 'shisan_rpd5_41'))),
    **dict.fromkeys(('shisan_rpd5_81',), (stars_office_sundries.make, ('shisan_rpd5_81',))),
    **dict.fromkeys(('shisan_rpd6_96',), (police_station_coat_hanger.make, ('shisan_rpd6_96',))),
    **dict.fromkeys(('shisan_rpd7_108',), (oxygen_cylinder1.make, ('shisan_rpd7_108',))),
    **dict.fromkeys(('shisan_rpd7_8', 'shisan_rpd7_9'), (east_office_bookshelf1.make, ('shisan_rpd7_8', 'shisan_rpd7_9'))),
    **dict.fromkeys(('shisan_rpd7_11',), (east_office_floor_lamp1.make, ('shisan_rpd7_11',))),
    **dict.fromkeys(('shisan_rpd7_102', 'shisan_rpd7_103'), (garage_door_opener.make, ('shisan_rpd7_102', 'shisan_rpd7_103'))),
    **dict.fromkeys(('shisan_wasteland_70',), (wasteland_stone_column.make, ('shisan_wasteland_70',))),
    **dict.fromkeys(('shisan_wasteland_96', 'shisan_wasteland_97'), (wasteland_gravel_basin.make, ('shisan_wasteland_96', 'shisan_wasteland_97'))),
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
