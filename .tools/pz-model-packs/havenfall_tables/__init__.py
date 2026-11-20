"""Support the original HavenFall molded chairs, pedestal tables, wine cart, and hammock."""

from hashlib import sha256

from .source import SOURCE
from .plastic_chairs import make as plastic_chairs
from .round_tables import make as round_tables
from .wine_cart import make as wine_cart
from .hammock import make as hammock

OWNER = "HavenFall"
GENERATORS = {
    "HavenFall-tables-01_24": plastic_chairs,
    "HavenFall-tables-01_25": plastic_chairs,
    "HavenFall-tables-01_26": plastic_chairs,
    "HavenFall-tables-01_27": plastic_chairs,
    "HavenFall-tables-01_28": plastic_chairs,
    "HavenFall-tables-01_29": plastic_chairs,
    "HavenFall-tables-01_30": plastic_chairs,
    "HavenFall-tables-01_31": plastic_chairs,
    "HavenFall-tables-01_32": plastic_chairs,
    "HavenFall-tables-01_33": plastic_chairs,
    "HavenFall-tables-01_34": plastic_chairs,
    "HavenFall-tables-01_35": plastic_chairs,
    "HavenFall-tables-01_36": plastic_chairs,
    "HavenFall-tables-01_37": plastic_chairs,
    "HavenFall-tables-01_38": plastic_chairs,
    "HavenFall-tables-01_39": plastic_chairs,
    "HavenFall-tables-01_40": plastic_chairs,
    "HavenFall-tables-01_41": plastic_chairs,
    "HavenFall-tables-01_42": plastic_chairs,
    "HavenFall-tables-01_43": plastic_chairs,
    "HavenFall-tables-01_48": plastic_chairs,
    "HavenFall-tables-01_49": plastic_chairs,
    "HavenFall-tables-01_50": plastic_chairs,
    "HavenFall-tables-01_51": plastic_chairs,
    "HavenFall-tables-01_0": round_tables,
    "HavenFall-tables-01_8": round_tables,
    "HavenFall-tables-01_11": round_tables,
    "HavenFall-tables-01_12": round_tables,
    "HavenFall-tables-01_68": wine_cart,
    "HavenFall-tables-01_69": wine_cart,
    "HavenFall-tables-01_80": hammock,
    "HavenFall-tables-01_81": hammock,
    "HavenFall-tables-01_82": hammock,
    "HavenFall-tables-01_83": hammock,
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
