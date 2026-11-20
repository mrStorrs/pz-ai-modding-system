"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_wasteland_104": (
        (693, 0, 100, 237, 27, 11, 128, 256),
        "00574108ac0cfc06a065f1beba6a79d7b25da22b27dbc646545b197c21d62a3f",
        "4ff5805ee7634863804c5e05bc2cf02423a61338103b838a31b6cbc0f4f2e003",
    ),
    "shisan_wasteland_105": (
        (480, 240, 89, 238, 16, 1, 128, 256),
        "078d13fa207809c913cdf07d6d71e2aa56a4f4754bbb2526d38d4e0507838554",
        "b6711b3bea32d6bdb5db3433eb369959a947a53289f528ba1a30b37cd48aa156",
    ),
    "shisan_wasteland_106": (
        (590, 205, 87, 238, 25, 1, 128, 256),
        "45eb3908185a7be03291988fdb2d786d0e3d7bc88227b00607989ccfe344b226",
        "8f0ffb3528cda9ddc163d3ddac55e3ae841fcbdd97c5e68cd61f50bd3b986eb5",
    ),
    "shisan_wasteland_107": (
        (487, 0, 101, 238, 1, 10, 128, 256),
        "0f69e96caefab897048d3690afea301c685ca9bd6c71a42b0e9943e70c31bf53",
        "8668dd80facf111fafb2071bf458e1110560248f0fb22f39ba3a91f53e68e520",
    ),
    "shisan_wasteland_108": (
        (329, 277, 100, 191, 24, 58, 128, 256),
        "20564103d6e08c0e05e60750e2d4f0a05a8462f80678e6b91f57b3587f75cec4",
        "76b0650ba794ac576c9a1da57b0487adafa44ebdfcbe99b1eb69333adfabd819",
    ),
    "shisan_wasteland_109": (
        (0, 214, 110, 199, 10, 48, 128, 256),
        "f02c1e54a9a3d81cd2f7b78cd2645045c020fb0d543317e0458460b5392dfba2",
        "7a9d7c95873e800271a45e884a50c9fe3329d03f28cd943bcb31126f6e2ade95",
    ),
    "shisan_wasteland_110": (
        (112, 229, 108, 193, 9, 52, 128, 256),
        "cd58b627f3a80edeec37d3bc2e9ca2ebb79018bbb2adc20ed2f2d14f38040c9d",
        "65ed6336ad8da4deb6aa65bbeadefc809f8a4c731911901524e0990e0099eae9",
    ),
    "shisan_wasteland_111": (
        (590, 0, 101, 203, 5, 48, 128, 256),
        "29db8d7edd627f3a24e5285b24fb93f86cedb35a5d22290d13852f615099299e",
        "adc052942a6993d47143a0fcdd8e74733a59ae76c1ed4b4f376bc43a6869bc99",
    ),
    "shisan_wasteland_116": (
        (679, 239, 66, 153, 40, 82, 128, 256),
        "8a666a9aefea5bb444a9fc54ff63b732607d60aa24b2617533fa10b0953f33a3",
        "11ab7a82468adbc5c9e32ace411fbb07e2db859616bf5314934ecfd40f8b03d0",
    ),
    "shisan_wasteland_117": (
        (747, 239, 66, 153, 22, 81, 128, 256),
        "adadbf13eeeb6e7816b93c57d8e0345e7674c622de29d132ab0498b0141a3b3a",
        "6a95ae20bec937c6c7bf3c1b3b412ee4c60eac0105e1a76a75b766eccc7823b2",
    ),
    "shisan_wasteland_120": (
        (222, 229, 105, 126, 15, 124, 128, 256),
        "9b4be76a3fdaf0bc91bb52832026080fdad01ac0e65a146fd14866055327cc8e",
        "4c3d533c495279922e2d07cd0263c479279baaeb20267ff7d1143e7fa1fe3a0c",
    ),
    "shisan_wasteland_121": (
        (373, 151, 105, 124, 12, 125, 128, 256),
        "ad403cef8759d1f2829fc2bfd3a0a339c7fae2e2f5b45bba1fe8477e6c2812d2",
        "57c148834816a486f89169636be2a46fa8aec4bccc1054e817f5d7c94b3a1225",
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
