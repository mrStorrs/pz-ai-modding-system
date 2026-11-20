"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_resident_14": (
        (199, 813, 64, 207, 37, 3, 128, 256),
        "6c126526f5416f36d05b0abe28de0e71060ac5aa5649e90ae0160bc1fd1a4b5f",
        "909fb51fc8609a31935909d1c629957d04882a2b4ab67a71c191bf77ca66e7b0",
    ),
    "shisan_resident_15": (
        (733, 774, 62, 212, 35, 3, 128, 256),
        "626b05c0e95ca249e80ce0a79d4b0effcf463ad9f43beb79dbea351e90e59ce9",
        "55182a0630a8193f5fdd498c3cdc3472fa38934667f77f25e22fa3bfc74ef684",
    ),
    "shisan_resident_16": (
        (205, 377, 76, 50, 24, 196, 128, 256),
        "7948352d9392384a74a6977f5ac0029f9e1e52919821591ffb9b0b0eb921e17a",
        "3221f2b8b762c0a515bd94c35636b21c7fc548b2bfc4fff9f8b476d2bfaef5c9",
    ),
    "shisan_resident_17": (
        (205, 326, 83, 49, 25, 191, 128, 256),
        "897432c238b81a90ff40b02e8e79baf96df2dd68f7d108e42b70024efe2304d3",
        "40d0dc7a761323000dac6637a01a597b388dfd8353335aa08ed721cb75a8f2cb",
    ),
    "shisan_resident_18": (
        (0, 0, 122, 56, 2, 175, 128, 256),
        "48f51212fc0f28f4b0edb793deb4b2c65fc51a6e14c5aa01450ce164cf768ba3",
        "33f7cc2bf343c5a1cdb0ff907e339a2b0c93945101eceb4d617b3fa6a014d52c",
    ),
    "shisan_resident_19": (
        (0, 414, 85, 60, 25, 182, 128, 256),
        "80fbd4e8b6f78aa3cd4ab3b061d323d26645f5d59ffc5fb33f2309b1d107c0c6",
        "8702e03c90ba27236841945fa6987ae6e8abc878b84eee9b8d2b0848dea58e65",
    ),
    "shisan_resident_20": (
        (828, 367, 90, 76, 19, 170, 128, 256),
        "980cccb294f7d6c03aaf8ee1ccc31dfd619a28aa5b675c9d3dac63e192136fce",
        "c3fd91386e4622148e5747cd7644c26d64737ee29bf0961dfb139c193b68f581",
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
