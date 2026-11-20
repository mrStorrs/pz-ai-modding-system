"""Audited HavenFall storage and market props using original tile IDs."""

from hashlib import sha256

from .wooden_crate import make as wooden_crate
from .fallen_storage import make as fallen_storage
from .loose_produce import make as loose_produce
from .paper_carton import make as paper_carton
from .music_displays import make as music_displays
from .ride_on_car import make as ride_on_car

OWNER = "HavenFall"
GENERATORS = {
    "HavenFall-Storage-01_32": wooden_crate,
    "HavenFall-Storage-01_48": fallen_storage,
    "HavenFall-Storage-01_49": fallen_storage,
    "HavenFall-Storage-01_50": fallen_storage,
    "HavenFall-Storage-01_51": fallen_storage,
    "HavenFall-Storage-01_52": fallen_storage,
    "HavenFall-Storage-01_53": fallen_storage,
    "HavenFall-Storage-01_54": fallen_storage,
    "HavenFall-Storage-01_55": fallen_storage,
    "HavenFall-Storage-01_56": loose_produce,
    "HavenFall-Storage-01_57": loose_produce,
    "HavenFall-Storage-01_80": paper_carton,
    "HavenFall-Storage-01_82": music_displays,
    "HavenFall-Storage-01_83": music_displays,
    "HavenFall-Storage-01_84": music_displays,
    "HavenFall-Storage-01_85": ride_on_car,
}
NAMES = tuple(GENERATORS)
SOURCE = {
    "HavenFall-Storage-01_32": (
        (621, 0, 110, 103, 8, 153, 128, 256),
        "9e1ec1583b951ac12ae8e085ea85b434f701038f58500186aea3a125d87ec260",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "ESHF_Vegetable_Crate01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsPaintable": "",
            "IsStackable": "",
            "IsTable": "",
            "Material": "Wood",
            "Material2": "Nails",
            "PaintingType": "crates",
            "PickUpWeight": "20",
            "Surface": "21",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_48": (
        (130, 219, 118, 116, 6, 138, 128, 256),
        "5c032429815b72da1bc52a44fec6123cce9cbfa1548b414dd79e086cec03a7a6",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_49": (
        (389, 0, 118, 118, 6, 138, 128, 256),
        "2227d78c76e9316601a1dcbcffe2554dd9c3d32ca7ba43ae1a0809d84914d00d",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_50": (
        (388, 120, 118, 118, 4, 138, 128, 256),
        "154f2890c3b8f385c3d1b1707c0456e7c21c0e773bc8671685ee5444d83bd862",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_51": (
        (0, 230, 118, 118, 4, 138, 128, 256),
        "4901525d4cfb7b2ba160b4a1e1993bb5b46be317e1430e6e2c912629085c7cf5",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_52": (
        (260, 0, 127, 109, 1, 131, 128, 256),
        "91930e1483c185b56ba10fb30ed1a2366168ef5869c5b3cc65a82779de25d2ff",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_53": (
        (130, 114, 128, 103, 0, 132, 128, 256),
        "3e46d1e237371111e5dea7861bc21e5953d11b34e37c2cca91c3673188e39bf5",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_54": (
        (130, 0, 128, 112, 0, 142, 128, 256),
        "915bbe8535ce8c7bb4b9aeba38d504dacc7910330f0690b255936c017be4c2cb",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_55": (
        (260, 111, 126, 113, 1, 140, 128, 256),
        "74c3daf28f301a8494032dfc6facf471b527dd87f6deb3c134a24dc14b6c365d",
        {
            "BlocksPlacement": "",
            "CustomName": "ESHF_Vegetable fall 01",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "20",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_56": (
        (581, 788, 78, 41, 5, 195, 128, 256),
        "6608fe74d38f7f2f7f1d6e8a0ea6a14a7aa0d9438cdfa71c13f1df8e00d5b670",
        {
            "CustomName": "ESHF_Vegetable fall 02",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
        },
    ),
    "HavenFall-Storage-01_57": (
        (816, 743, 66, 237, 58, 0, 128, 256),
        "c0adfe4676084f7d23d28cfc16983cf4f9b7fb361ee0d97dc06f3e92be1fe17a",
        {
            "CustomName": "ESHF_Vegetable fall 02",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
        },
    ),
    "HavenFall-Storage-01_80": (
        (951, 91, 68, 77, 40, 172, 128, 256),
        "a9af149ad2a3ed1e6999a254ecc7002324f92f56578c60ea193311ce68cd2b85",
        {
            "ContainerCapacity": "100",
            "CustomName": "ESHF_recordCrate01",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "10",
            "container": "crate",
        },
    ),
    "HavenFall-Storage-01_82": (
        (340, 429, 103, 76, 9, 169, 128, 256),
        "3c106486d9b72734cc6ee380eb5113c389566b6339c2afd62f3be6ce56e62483",
        {
            "CustomName": "ESHF_recordDEC01",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "10",
        },
    ),
    "HavenFall-Storage-01_83": (
        (452, 878, 79, 68, 24, 175, 128, 256),
        "b7ceef1e2a936973dda4d88d59fccd77df7b2dd8c43d5a9d24c1a6505927856c",
        {
            "CustomName": "ESHF_recordDEC01",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "10",
        },
    ),
    "HavenFall-Storage-01_84": (
        (452, 948, 68, 58, 25, 172, 128, 256),
        "2bc0d60b626084fb2a61abdd60a0e106fc294d9fe22b720a5da5d5ad011257ff",
        {
            "CustomName": "ESHF_recordDEC01",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "10",
        },
    ),
    "HavenFall-Storage-01_85": (
        (0, 615, 92, 79, 18, 170, 128, 256),
        "db81118be97c0259e26391ae0e9f9a6fec8b65f5f101a3e6dc2ecc7123051678",
        {
            "CustomName": "ESHF_toycar01",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "PickUpWeight": "10",
        },
    ),
}


def make(owner, name, props, values, image, images, source_art=None):
    generator = GENERATORS.get(name)
    if owner != OWNER or generator is None:
        return None
    cleaned = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    metadata, digest, expected = SOURCE[name]
    if cleaned != expected:
        raise ValueError(f"Audited HavenFall market props changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact HavenFall market artwork is required: {name}")
    for record, crop in ((values, image), source_art[name]):
        if (
            tuple(record) != metadata
            or crop.mode != "RGBA"
            or crop.size != metadata[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall market artwork changed: {name}")
    return generator(owner, name, cleaned, values, image, images, source_art)
