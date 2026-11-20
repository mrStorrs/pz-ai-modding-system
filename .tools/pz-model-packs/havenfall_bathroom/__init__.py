"""Source-shaped HavenFall planted porcelain fixtures and medicine cabinets."""

from hashlib import sha256

from .source import SOURCE
from havenfall_storage01_furniture.paint import paint_observed_faces
from .vine_toilet import make as vine_toilet
from .planted_toilet import make as planted_toilet
from .wall_toilet import make as wall_toilet
from .mirror_cabinet import make as mirror_cabinet
from .deluxe_bathtubs import make as deluxe_bathtubs
from .plumbed_shower import make as plumbed_shower
from .pedestal_sink import make as pedestal_sink
from .wall_sink import make as wall_sink

OWNER = "HavenFall"
GENERATORS = {
    "HavenFall-bathroom-01_20": mirror_cabinet,
    "HavenFall-bathroom-01_21": mirror_cabinet,
    "HavenFall-bathroom-01_22": mirror_cabinet,
    "HavenFall-bathroom-01_23": mirror_cabinet,
    "HavenFall-bathroom-01_40": pedestal_sink,
    "HavenFall-bathroom-01_41": pedestal_sink,
    "HavenFall-bathroom-01_44": pedestal_sink,
    "HavenFall-bathroom-01_45": pedestal_sink,
    "HavenFall-bathroom-01_10": vine_toilet,
    "HavenFall-bathroom-01_11": vine_toilet,
    "HavenFall-bathroom-01_8": vine_toilet,
    "HavenFall-bathroom-01_9": vine_toilet,
    "HavenFall-bathroom-01_16": wall_toilet,
    "HavenFall-bathroom-01_17": wall_toilet,
    "HavenFall-bathroom-01_18": wall_toilet,
    "HavenFall-bathroom-01_19": wall_toilet,
    "HavenFall-bathroom-01_42": wall_sink,
    "HavenFall-bathroom-01_43": wall_sink,
    "HavenFall-bathroom-01_46": wall_sink,
    "HavenFall-bathroom-01_47": wall_sink,
    "HavenFall-bathroom-01_12": planted_toilet,
    "HavenFall-bathroom-01_13": planted_toilet,
    "HavenFall-bathroom-01_14": planted_toilet,
    "HavenFall-bathroom-01_15": planted_toilet,
    "HavenFall-bathroom-01_30": plumbed_shower,
    "HavenFall-bathroom-01_31": plumbed_shower,
    "HavenFall-bathroom-01_24": deluxe_bathtubs,
    "HavenFall-bathroom-01_25": deluxe_bathtubs,
    "HavenFall-bathroom-01_26": deluxe_bathtubs,
    "HavenFall-bathroom-01_27": deluxe_bathtubs,
    "HavenFall-bathroom-01_32": deluxe_bathtubs,
    "HavenFall-bathroom-01_33": deluxe_bathtubs,
    "HavenFall-bathroom-01_34": deluxe_bathtubs,
    "HavenFall-bathroom-01_35": deluxe_bathtubs,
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
        raise ValueError(f"Audited HavenFall bathroom artwork changed: {name}")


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
        raise ValueError(f"Audited HavenFall bathroom properties changed: {name}")
    verify_crop(name, values, image)
    family = {}
    for peer, generator in GENERATORS.items():
        if generator is generate:
            if not source_art or peer not in source_art:
                raise ValueError(f"Exact bathroom source art is required: {name}")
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
