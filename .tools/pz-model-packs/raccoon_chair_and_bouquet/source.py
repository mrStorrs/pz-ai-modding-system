"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd6_46": (
        (182, 854, 86, 131, 2, 125, 128, 256),
        "d01e91222a0f6e15e11d1e39a2767ad073731dc18d4003ab536ff5406a325663",
        "de4b03e2ead43c9b9919309250c1ca5d29e81d0d5ecfca54ee95b829b68dec38",
    ),
    "shisan_rpd6_47": (
        (95, 662, 90, 129, 38, 127, 128, 256),
        "9c657d75087244ffd17a2ea3d338cec569492639f8e4d476caf4018bef57da5a",
        "9a1d9ab43291dd40479de0bee77bd75657e6326e64ddf5115b3127fd1a9ffb97",
    ),
    "shisan_rpd6_51": (
        (963, 0, 59, 101, 32, 140, 128, 256),
        "db83ebf08667adb570222e7c677bb84d8fc62ea45df40d7c337e60913a9787b5",
        "84d2935a948c3512d92c9aa1304bd7ffce17742732913b5139488ef0afa5500e",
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
        raise ValueError(f"Audited Constown artwork changed: {name}")
