"""HavenFall dress forms, arcade cabinets, planting beds and studio props."""

from hashlib import sha256

from .source import SOURCE
from havenfall_storage01_furniture.paint import paint_observed_faces
from .planting_box_soil import make as planting_box_soil
from .planting_box_empty import make as planting_box_empty
from .planting_box_seedlings import make as planting_box_seedlings
from .planting_box_low import make as planting_box_low
from .planting_box_vines import make as planting_box_vines
from .planting_box_trellises import make as planting_box_trellises
from .golden_figures import make as golden_figures
from .book_stack import make as book_stack
from .umbrella_lamp import make as umbrella_lamp
from .small_tripod import make as small_tripod
from .studio_strobe import make as studio_strobe
from .dress_forms import make as dress_forms
from .costume_dolls import make as costume_dolls
from .arcade_blue import make as arcade_blue
from .arcade_red import make as arcade_red
from .pinball_green import make as pinball_green
from .flower_vases import make as flower_vases

OWNER = "HavenFall"
GENERATORS = {
    "HavenFall-decorate-01_80": book_stack,
    "HavenFall-decorate-01_100": dress_forms,
    "HavenFall-decorate-01_101": dress_forms,
    "HavenFall-decorate-01_88": dress_forms,
    "HavenFall-decorate-01_89": dress_forms,
    "HavenFall-decorate-01_90": dress_forms,
    "HavenFall-decorate-01_91": dress_forms,
    "HavenFall-decorate-01_92": dress_forms,
    "HavenFall-decorate-01_93": dress_forms,
    "HavenFall-decorate-01_94": dress_forms,
    "HavenFall-decorate-01_96": dress_forms,
    "HavenFall-decorate-01_97": dress_forms,
    "HavenFall-decorate-01_98": dress_forms,
    "HavenFall-decorate-01_99": dress_forms,
    "HavenFall-decorate-01_117": flower_vases,
    "HavenFall-decorate-01_118": flower_vases,
    "HavenFall-decorate-01_116": golden_figures,
    "HavenFall-decorate-01_69": golden_figures,
    "HavenFall-decorate-01_104": arcade_blue,
    "HavenFall-decorate-01_105": arcade_blue,
    "HavenFall-decorate-01_106": arcade_blue,
    "HavenFall-decorate-01_107": arcade_blue,
    "HavenFall-decorate-01_110": arcade_blue,
    "HavenFall-decorate-01_108": arcade_red,
    "HavenFall-decorate-01_109": arcade_red,
    "HavenFall-decorate-01_111": arcade_red,
    "HavenFall-decorate-01_112": pinball_green,
    "HavenFall-decorate-01_113": pinball_green,
    "HavenFall-decorate-01_114": pinball_green,
    "HavenFall-decorate-01_115": pinball_green,
    "HavenFall-decorate-01_48": planting_box_seedlings,
    "HavenFall-decorate-01_49": planting_box_seedlings,
    "HavenFall-decorate-01_50": planting_box_seedlings,
    "HavenFall-decorate-01_51": planting_box_low,
    "HavenFall-decorate-01_52": planting_box_low,
    "HavenFall-decorate-01_53": planting_box_low,
    "HavenFall-decorate-01_46": planting_box_soil,
    "HavenFall-decorate-01_54": planting_box_soil,
    "HavenFall-decorate-01_55": planting_box_soil,
    "HavenFall-decorate-01_56": planting_box_vines,
    "HavenFall-decorate-01_57": planting_box_vines,
    "HavenFall-decorate-01_58": planting_box_vines,
    "HavenFall-decorate-01_59": planting_box_trellises,
    "HavenFall-decorate-01_60": planting_box_trellises,
    "HavenFall-decorate-01_61": planting_box_trellises,
    "HavenFall-decorate-01_47": planting_box_empty,
    "HavenFall-decorate-01_62": planting_box_empty,
    "HavenFall-decorate-01_63": planting_box_empty,
    "HavenFall-decorate-01_83": umbrella_lamp,
    "HavenFall-decorate-01_84": umbrella_lamp,
    "HavenFall-decorate-01_85": small_tripod,
    "HavenFall-decorate-01_86": small_tripod,
    "HavenFall-decorate-01_87": studio_strobe,
    "HavenFall-decorate-01_95": studio_strobe,
    "HavenFall-decorate-01_102": costume_dolls,
    "HavenFall-decorate-01_103": costume_dolls,
}

NAMES = tuple(GENERATORS)


def verify_crop(name, values, image):
    dimensions, digest, _ = SOURCE[name]
    if (
        tuple(values) != dimensions
        or image.mode != "RGBA"
        or image.size != dimensions[2:4]
        or sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError(f"Audited HavenFall decorative artwork changed: {name}")


def make(owner, name, props, values, image, images, source_art=None):
    generate = GENERATORS.get(name)
    if owner != OWNER or generate is None:
        return None
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if original != SOURCE[name][2]:
        raise ValueError(f"Audited HavenFall decorative properties changed: {name}")
    verify_crop(name, values, image)
    family = {}
    for peer, generator in GENERATORS.items():
        if generator is generate:
            if not source_art or peer not in source_art:
                raise ValueError(f"Exact decorative source art is required: {name}")
            family[peer] = source_art[peer]
            verify_crop(peer, *family[peer])
    materials = {}
    mesh, description = generate(
        owner, name, original, values, image, materials, family
    )
    opaque = {
        key
        for key, im in materials.items()
        if im.convert("RGBA").getchannel("A").getextrema() == (255, 255)
    }
    paint_observed_faces(mesh, name, values, image, materials, opaque)
    images.update({key: materials[key] for _, key, _ in mesh.faces if key in materials})
    return mesh, description
