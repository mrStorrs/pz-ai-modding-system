"""Generate the sixteen original HavenFall freestanding and hanging counter families."""

from hashlib import sha256

from .source import PROPERTIES, SOURCE
from .light_corner import make as light_corner
from .light_straight import make as light_straight
from .dark_corner import make as dark_corner
from .dark_straight import make as dark_straight
from .oak_corner import make as oak_corner
from .oak_straight import make as oak_straight
from .hanging_dark import make as hanging_dark
from .hanging_worn import make as hanging_worn
from .hanging_oak import make as hanging_oak
from .stone_open_cubby import make as stone_open_cubby
from .dark_open_cubby import make as dark_open_cubby
from .oak_open_cubby import make as oak_open_cubby
from .hanging_oak_open import make as hanging_oak_open
from .hanging_worn_open import make as hanging_worn_open
from .hanging_dark_open import make as hanging_dark_open
from .square_worktops import make as square_worktops

OWNER = "HavenFall"
GENERATORS = {
    "HavenFall-conuters-01_11": light_straight,
    "HavenFall-conuters-01_13": light_straight,
    "HavenFall-conuters-01_15": light_straight,
    "HavenFall-conuters-01_9": light_straight,
    "HavenFall-conuters-01_17": dark_straight,
    "HavenFall-conuters-01_19": dark_straight,
    "HavenFall-conuters-01_21": dark_straight,
    "HavenFall-conuters-01_23": dark_straight,
    "HavenFall-conuters-01_25": oak_straight,
    "HavenFall-conuters-01_27": oak_straight,
    "HavenFall-conuters-01_29": oak_straight,
    "HavenFall-conuters-01_31": oak_straight,
    "HavenFall-conuters-01_48": stone_open_cubby,
    "HavenFall-conuters-01_50": stone_open_cubby,
    "HavenFall-conuters-01_52": dark_open_cubby,
    "HavenFall-conuters-01_54": dark_open_cubby,
    "HavenFall-conuters-01_56": oak_open_cubby,
    "HavenFall-conuters-01_58": oak_open_cubby,
    "HavenFall-conuters-01_72": square_worktops,
    "HavenFall-conuters-01_73": square_worktops,
    "HavenFall-conuters-01_74": square_worktops,
    "HavenFall-conuters-01_75": square_worktops,
    "HavenFall-conuters-01_10": light_corner,
    "HavenFall-conuters-01_12": light_corner,
    "HavenFall-conuters-01_14": light_corner,
    "HavenFall-conuters-01_8": light_corner,
    "HavenFall-conuters-01_16": dark_corner,
    "HavenFall-conuters-01_18": dark_corner,
    "HavenFall-conuters-01_20": dark_corner,
    "HavenFall-conuters-01_22": dark_corner,
    "HavenFall-conuters-01_24": oak_corner,
    "HavenFall-conuters-01_26": oak_corner,
    "HavenFall-conuters-01_28": oak_corner,
    "HavenFall-conuters-01_30": oak_corner,
    "HavenFall-conuters-01_32": hanging_dark,
    "HavenFall-conuters-01_33": hanging_dark,
    "HavenFall-conuters-01_34": hanging_dark,
    "HavenFall-conuters-01_35": hanging_worn,
    "HavenFall-conuters-01_36": hanging_worn,
    "HavenFall-conuters-01_37": hanging_worn,
    "HavenFall-conuters-01_40": hanging_oak,
    "HavenFall-conuters-01_41": hanging_oak,
    "HavenFall-conuters-01_42": hanging_oak,
    "HavenFall-conuters-01_60": hanging_oak_open,
    "HavenFall-conuters-01_62": hanging_oak_open,
    "HavenFall-conuters-01_64": hanging_worn_open,
    "HavenFall-conuters-01_66": hanging_worn_open,
    "HavenFall-conuters-01_68": hanging_dark_open,
    "HavenFall-conuters-01_70": hanging_dark_open,
}


NAMES = tuple(GENERATORS)


def validate_crop(name, values, image):
    packing, digest, _ = SOURCE[name]
    if (
        tuple(values) != packing
        or image.mode != "RGBA"
        or image.size != packing[2:4]
        or sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError(f"Audited HavenFall counter art changed: {name}")


def make(owner, name, props, values, image, images, source_art=None):
    generator = GENERATORS.get(name)
    if owner != OWNER or generator is None:
        return None
    original = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if original != PROPERTIES[SOURCE[name][2]]:
        raise ValueError(f"Audited HavenFall counter properties changed: {name}")
    validate_crop(name, values, image)
    family_art = {}
    for peer, peer_generator in GENERATORS.items():
        if peer_generator is generator:
            if not source_art or peer not in source_art:
                raise ValueError(f"Exact counter family art is required: {name}")
            family_art[peer] = source_art[peer]
            validate_crop(peer, *family_art[peer])
    local_images = {}
    mesh, description = generator(
        owner, name, original, values, image, local_images, family_art
    )
    images.update(
        {key: local_images[key] for _, key, _ in mesh.faces if key in local_images}
    )
    return mesh, description
