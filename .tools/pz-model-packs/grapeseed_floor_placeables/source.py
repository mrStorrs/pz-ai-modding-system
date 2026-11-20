"""Exact Grapeseed pallet, tire, and drum artwork and property signatures."""

from hashlib import sha256

SOURCE = {
    "location_gas_paperco_01_11": (
        (833, 481, 68, 102, 28, 141, 128, 256),
        "2ecc7dcd568bb456d95c9bf3da1ece600b293386233648ac947bb8d32449d2ec",
        "4d9438186ee3a50e80423cb66e1bdff9d13943655d6a681ee74e98363dc45e04",
    ),
    "location_gas_paperco_01_12": (
        (683, 667, 68, 102, 28, 141, 128, 256),
        "8459924ad1eccce85b50a204a8699f17c7c0fe94d04e1b028449a3fc3ce2ed16",
        "4d9438186ee3a50e80423cb66e1bdff9d13943655d6a681ee74e98363dc45e04",
    ),
    "location_gas_paperco_01_13": (
        (891, 0, 123, 102, 1, 153, 128, 256),
        "a200f20213061ce506dbd88517263e3a94b8e8b1095cbd0614b01f1921ed8561",
        "c6254000cf461e3c56dc94a45073643e667378ffbba5db101172df911d884daa",
    ),
    "location_gas_paperco_01_14": (
        (635, 247, 123, 128, 1, 127, 128, 256),
        "e0d45d86d72abaa531927dbc6c6c0647ef1bb8f0499b6327f0088ab0ac8a185b",
        "7d3b22edf39a2cd1b96511b689ea616975d3082926f4375514f34dd1c5fb793a",
    ),
    "location_gas_paperco_01_15": (
        (641, 0, 123, 245, 1, 10, 128, 256),
        "2b074f75265daa654067ec0298983f908c5a3d02ead2c2e033073099f7238e75",
        "f3b3469460c6d8050f3bc0342387a9207ee9053bbe9a8849b23598fe45ea4d09",
    ),
    "location_gas_paperco_01_32": (
        (257, 500, 82, 113, 20, 131, 128, 256),
        "a2d2aa1416ff2087cf19c6914a636186b7c0afa731a3cabb04c081b33336f545",
        "b4379ac826012789e0d8c3e587078ee6fed2f59c9d1b1b21b6054b7168209bc9",
    ),
    "location_gas_paperco_01_33": (
        (0, 453, 85, 115, 19, 130, 128, 256),
        "30293dca4569df60f4e261ee673a1ab1084f5c081d769e187136899cba6ed3e3",
        "b4379ac826012789e0d8c3e587078ee6fed2f59c9d1b1b21b6054b7168209bc9",
    ),
    "location_gas_paperco_01_34": (
        (895, 352, 89, 115, 14, 128, 128, 256),
        "560a7efe25d71bf0254412b7ee3b5583fff2ba87a05453c3145274387ba4cf2c",
        "b4379ac826012789e0d8c3e587078ee6fed2f59c9d1b1b21b6054b7168209bc9",
    ),
    "location_gas_paperco_01_35": (
        (0, 694, 83, 93, 19, 150, 128, 256),
        "d35f73e953ded2db5f1fe7338bc3ed7f90ae6965773149f7c62984b259ea35a0",
        "fc617415f9c8848047d459e8cef2577010f253624c8409753e5f85dc57d0c4b1",
    ),
    "location_gas_paperco_01_36": (
        (934, 0, 86, 93, 16, 150, 128, 256),
        "d4bd8e6dae3826c70aa7d02b5a622707165a1b69dff6cbd3ad666417572fd65d",
        "fc617415f9c8848047d459e8cef2577010f253624c8409753e5f85dc57d0c4b1",
    ),
    "location_gas_paperco_01_37": (
        (85, 636, 83, 92, 19, 151, 128, 256),
        "60e47b633dea403be96a2c8fe9e44bd9ee616065261b526ffc9c46815642adf3",
        "fc617415f9c8848047d459e8cef2577010f253624c8409753e5f85dc57d0c4b1",
    ),
    "location_gas_paperco_01_5": (
        (766, 0, 123, 154, 1, 101, 128, 256),
        "03fff3265e9fbade8a09a11be2cd141f10f4faa22e22d2d50de0f0dc8b9630cf",
        "e15c99303914a73d9e1814277d8022a8e25bf6dc57946578ae62bc7ed2e9aad3",
    ),
    "location_gas_paperco_01_6": (
        (0, 391, 123, 115, 1, 140, 128, 256),
        "8b54244f86392e7577c61b525bb6c97589350de006539c7cdb0eda6d6c038152",
        "f36d5ea864253522f7ef69d60c2056221d88e1efe8b9a449f9ff0a626a2708af",
    ),
    "location_gas_paperco_01_7": (
        (510, 133, 123, 206, 1, 49, 128, 256),
        "194825c080b5af7732ab0fb520cec05a8b716827e3337a0a8fd1ce89ca6e15d2",
        "992ecff58a31005c8b9954742115a43df2b81673a0a130cf0d64245a3b66ae5d",
    ),
}


def verify_crop(name, values, image):
    packing, digest, _ = SOURCE[name]
    if (
        tuple(values) != packing
        or image.mode != "RGBA"
        or image.size != packing[2:4]
        or sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError(f"Audited Grapeseed artwork changed: {name}")
