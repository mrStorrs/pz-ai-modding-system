"""HavenFall displaced furniture, slate boards and the eight-cell buffet."""

from hashlib import sha256

from .source import SOURCE
from .notice_boards import make as notice_boards
from .seating_debris import make as seating_debris
from .table_debris import make as table_debris
from .buffet import make as buffet

OWNER = "HavenFall"
GENERATORS = {
    "HavenFall-tables-01_56": notice_boards,
    "HavenFall-tables-01_57": notice_boards,
    "HavenFall-tables-01_58": notice_boards,
    "HavenFall-tables-01_59": notice_boards,
    "HavenFall-tables-01_16": seating_debris,
    "HavenFall-tables-01_17": seating_debris,
    "HavenFall-tables-01_18": seating_debris,
    "HavenFall-tables-01_19": seating_debris,
    "HavenFall-tables-01_20": seating_debris,
    "HavenFall-tables-01_21": seating_debris,
    "HavenFall-tables-01_22": seating_debris,
    "HavenFall-tables-01_23": seating_debris,
    "HavenFall-tables-01_44": seating_debris,
    "HavenFall-tables-01_45": seating_debris,
    "HavenFall-tables-01_46": seating_debris,
    "HavenFall-tables-01_47": seating_debris,
    "HavenFall-tables-01_52": seating_debris,
    "HavenFall-tables-01_53": seating_debris,
    "HavenFall-tables-01_54": seating_debris,
    "HavenFall-tables-01_55": seating_debris,
    "HavenFall-tables-01_9": table_debris,
    "HavenFall-tables-01_10": table_debris,
    "HavenFall-tables-01_13": table_debris,
    "HavenFall-tables-01_14": table_debris,
    "HavenFall-tables-01_15": table_debris,
    "HavenFall-tables-01_64": buffet,
    "HavenFall-tables-01_65": buffet,
    "HavenFall-tables-01_66": buffet,
    "HavenFall-tables-01_67": buffet,
    "HavenFall-tables-01_72": buffet,
    "HavenFall-tables-01_73": buffet,
    "HavenFall-tables-01_74": buffet,
    "HavenFall-tables-01_75": buffet,
}
NAMES = tuple(GENERATORS)


def verify_crop(name, values, image):
    packing, digest, _ = SOURCE[name]
    if (
        tuple(values) != packing
        or image.mode != "RGBA"
        or image.size != packing[2:4]
        or sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError(f"Audited HavenFall table artwork changed: {name}")


def make(owner, name, props, values, image, images, source_art=None):
    generator = GENERATORS.get(name)
    if owner != OWNER or generator is None:
        return None
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if original != SOURCE[name][2]:
        raise ValueError(f"Audited HavenFall table properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact furniture art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    materials = {}
    mesh, description = generator(owner, name, original, values, image, materials)
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
