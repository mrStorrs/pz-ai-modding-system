"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd2_120": (
        (100, 725, 95, 211, 31, 30, 128, 256),
        "b09900a6e1f73599f2dab3bb2dfb64a14748441e87758c3d6bfb4553acba49f2",
        "8aa71914cf8cd636969d8be9f83bdfd40d2be052fc5dc5b9f366dee594a408c0",
    ),
    "shisan_rpd2_121": (
        (214, 643, 95, 210, 3, 30, 128, 256),
        "688a009bd29ad93af7c072adb5071366205029725d7704ac6ee3e585baf5bbb6",
        "b34ba814faa4c67914fbdfcd59c16453cbe956cb17618d8d93b2e157662c75a5",
    ),
    "shisan_rpd2_85": (
        (0, 172, 114, 113, 0, 137, 128, 256),
        "5db81b20bbe18ee40e18f49ba72e8bdf819afc7c7422c682453b96ffe9a209dc",
        "14bf20423a53d246c072ed4562b52e0f5cdad0bfe936f97597dd0cd22d223c4c",
    ),
    "shisan_rpd2_86": (
        (365, 120, 115, 112, 12, 138, 128, 256),
        "b411497cd63610b7c2968c80aa850d0ac604ca017d3497b484bb9f1716ab0b39",
        "bd31f2b9be4e3003efea41caa71df75baf37edebdc0010ce8836f0b7d02e6cd3",
    ),
    "shisan_rpd5_100": (
        (387, 153, 113, 186, 15, 62, 128, 256),
        "171f9b3dd0a5be7dd06df5cee5d28c44c5092061578ebe5a59efac8bab879821",
        "7bb3e382740ebf0226a2cd7eccef0ebfbdcc651d6696eeb8f67c63727965e816",
    ),
    "shisan_rpd5_101": (
        (511, 0, 113, 186, 0, 62, 128, 256),
        "6c3e8879005ab79b87faba98268bdc703fc51a2b3eccfe43ec0924376fa431a4",
        "b6047819a6bd47725229e3ac9415e91613d72c4d87cf6943957669c4bcf7dcdf",
    ),
    "shisan_rpd5_102": (
        (626, 0, 113, 176, 0, 80, 128, 256),
        "4713f589b0a53b00f287e14457c4b1d18c3b7ee18dbf2fa0f1012086d953184c",
        "5a622ea76d47953b2f8c8fcd98112e82e3b6f2d98ce867fefd0566c1ce29398f",
    ),
    "shisan_rpd5_103": (
        (255, 243, 114, 176, 14, 80, 128, 256),
        "fe84ba0063f9a5b0708fb2ed8338aa6ccd6af220a78697305b6688110dbb43c6",
        "b7810d4eb806a5b04473cc2603bc5af68f9fc239e48b11fad7308da0e9813b6a",
    ),
    "shisan_rpd5_96": (
        (741, 0, 102, 196, 26, 43, 128, 256),
        "2c062c145db12404cce49cda1027880542a0d3678ec761b2ec27f99b94537470",
        "76bdcf544bcf6f2e9b103446a21f269a41f54f2ac418ea7e1a3ad49adb050d14",
    ),
    "shisan_rpd5_97": (
        (502, 317, 95, 176, 5, 68, 128, 256),
        "404913e338e5353adcad4bc2e8fd08e5b6c0b57029847dad592b1176db01b6f7",
        "3367b881d52aba88a47a2194c858da1cf1b09fe7a012037223dd6fef06df7760",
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
