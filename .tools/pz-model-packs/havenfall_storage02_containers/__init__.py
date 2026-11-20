"""Source-owned HavenFall containers, intact original bindings."""

from hashlib import sha256

from .wicker_basket import make as wicker_basket
from .galvanized_pail import make as galvanized_pail
from .porcelain_urn import make as porcelain_urn
from .braced_crate import make as braced_crate
from .strapped_crate import make as strapped_crate
from .burlap_sacks import make as burlap_sacks
from .tool_case import make as tool_case

OWNER = "HavenFall"
GENERATORS = {
    "HavenFall-Storage-02_24": wicker_basket,
    "HavenFall-Storage-02_26": galvanized_pail,
    "HavenFall-Storage-02_30": porcelain_urn,
    "HavenFall-Storage-02_32": braced_crate,
    "HavenFall-Storage-02_33": strapped_crate,
    "HavenFall-Storage-02_34": strapped_crate,
    "HavenFall-Storage-02_35": strapped_crate,
    "HavenFall-Storage-02_36": strapped_crate,
    "HavenFall-Storage-02_37": burlap_sacks,
    "HavenFall-Storage-02_38": burlap_sacks,
    "HavenFall-Storage-02_40": tool_case,
    "HavenFall-Storage-02_41": tool_case,
    "HavenFall-Storage-02_42": tool_case,
    "HavenFall-Storage-02_43": tool_case,
}
NAMES = tuple(GENERATORS)
SOURCE = {
    "HavenFall-Storage-02_24": (
        (739, 952, 45, 53, 41, 182, 128, 256),
        "3dd919619594918dd7892245c880f8e23b4dfca50ffca87b1e75043800132e91",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "S",
            "GroupName": "ESHF_fish01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_26": (
        (628, 428, 87, 207, 0, 27, 128, 256),
        "0e422340fad1b5f400754bde903024ee1d766d3c63644384ecefc4b57a09724b",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "S",
            "GroupName": "ESHF_fruit01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_30": (
        (367, 878, 83, 94, 22, 147, 128, 256),
        "55e1848913caee3b7eb3b643856f8cce89ef37707162a273adaf46f97032faeb",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "S",
            "GroupName": "ESHF_rice01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "PickUpWeight": "20",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_32": (
        (599, 85, 109, 125, 8, 129, 128, 256),
        "ad1522f45e36b7c9c1aaaa2c16a6b40bf3936dc9db02768dd58178d36ef1abd6",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "S",
            "GroupName": "ESHF_milwooden02",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "IsTable": "",
            "PickUpWeight": "20",
            "Surface": "35",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_33": (
        (0, 921, 88, 76, 25, 170, 128, 256),
        "58a49a2e1085d87056495eca7253cc482249979bf933a719748ca9a52e03c478",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "S",
            "GroupName": "ESHF_milwooden01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "IsTable": "",
            "PickUpWeight": "20",
            "Surface": "14",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_34": (
        (93, 889, 88, 76, 15, 170, 128, 256),
        "6605626c9dfee88d0966e48eba34b5f0fd1c9636cf9d4711c470d3395304315b",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "E",
            "GroupName": "ESHF_milwooden01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "IsTable": "",
            "PickUpWeight": "20",
            "Surface": "14",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_35": (
        (279, 677, 88, 76, 13, 177, 128, 256),
        "6de6dcc7fbab8d9be08cd1fdacf51ec64224b9a6cd1598a4969589018a36b3c3",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "N",
            "GroupName": "ESHF_milwooden01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "IsTable": "",
            "PickUpWeight": "20",
            "Surface": "14",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_36": (
        (279, 755, 88, 76, 27, 177, 128, 256),
        "403e349b3e1a6936e95129915a9d07ddbbf254723ddbd3a5c393683775087e14",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "W",
            "GroupName": "ESHF_milwooden01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "IsTable": "",
            "PickUpWeight": "20",
            "Surface": "14",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_37": (
        (114, 186, 112, 110, 6, 142, 128, 256),
        "2a004b20a6f2dd9410dcfd889c0204174e102dc572832e8c3980072a62457bed",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "bag",
            "Facing": "S",
            "GroupName": "ESHF_gunny01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "IsTable": "",
            "PickUpWeight": "20",
            "Surface": "26",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_38": (
        (0, 400, 110, 109, 9, 146, 128, 256),
        "b3030eb42c19d817bcb7c27f1a79e6a6f7ab517fbe97a4a864ff90fbb7788314",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "bag",
            "Facing": "E",
            "GroupName": "ESHF_gunny01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "IsTable": "",
            "PickUpWeight": "20",
            "Surface": "26",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_40": (
        (557, 255, 39, 37, 12, 191, 128, 256),
        "637397cc9a605ca8b6c018f73a6ca278c3fa390ac805281cd6a37440ab18c321",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "E",
            "GroupName": "ESHF_miltool01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_41": (
        (557, 294, 39, 37, 77, 191, 128, 256),
        "518f481f7dcca9473218001e8b90535815bec41a08af874ba6d00f7dc79bb8ce",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "S",
            "GroupName": "ESHF_miltool01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_42": (
        (557, 333, 39, 37, 56, 214, 128, 256),
        "637397cc9a605ca8b6c018f73a6ca278c3fa390ac805281cd6a37440ab18c321",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "W",
            "GroupName": "ESHF_miltool01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_43": (
        (557, 372, 39, 37, 33, 214, 128, 256),
        "518f481f7dcca9473218001e8b90535815bec41a08af874ba6d00f7dc79bb8ce",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "N",
            "GroupName": "ESHF_miltool01",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "container": "crate",
            "solidtrans": "",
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
        raise ValueError(f"Audited HavenFall container properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact HavenFall container artwork is required: {name}")
    for record, crop in ((values, image), source_art[name]):
        if (
            tuple(record) != metadata
            or crop.mode != "RGBA"
            or crop.size != metadata[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall container artwork changed: {name}")
    return generator(owner, name, cleaned, values, image, images, source_art)
