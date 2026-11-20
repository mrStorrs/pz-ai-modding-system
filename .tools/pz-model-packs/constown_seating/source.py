"""Exact original Constown crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "pineville_tiles_01_78": (
        (386, 0, 122, 92, 5, 161, 128, 256),
        "966d74f9a025892a1aad22577a62910c75a47bc367922233c8168c9f5c72218f",
        "cee9b4842c7cb42cf8bf1bda071e2ad3fe54cb102bd4a007390d1fe631d8de22",
    ),
    "pineville_tiles_01_79": (
        (0, 232, 120, 92, 1, 160, 128, 256),
        "cbd1d293d5e7f05c51da7e0185bae531d67f889a2c96080c2986f68a3c84ca66",
        "5cacf80e1eb19bb9344d2d95ca48e39841f440e212553f10b18519d79016865a",
    ),
    "pineville_tiles_02_18": (
        (291, 714, 80, 97, 19, 142, 128, 256),
        "4bd27a989b2c19c2c80fd0556e99dac2f80699fd88354bc00da61ef6f80827ae",
        "f36ab97a219abfc172ffe40b5889858331a8fc416c6dee70a9076eda5e198210",
    ),
    "pineville_tiles_02_19": (
        (576, 436, 80, 97, 26, 142, 128, 256),
        "660423d1c1ecd929891e58ce11f0c017ebb7540dcaa32312b3f988cf8153aa00",
        "75683c0ba6f5bc1604fa7071cc3cb9c4b4fc09ca9031fce0060c738d2c7ed722",
    ),
    "pineville_tiles_02_24": (
        (599, 212, 107, 105, 17, 148, 128, 256),
        "f6559afa220077299953f9e73982ec2c976d3f3c11fbdc04d5ceaf425eacdb2c",
        "633618074fc20ee465efc25e6608f4b02cdbdf0a4fecddce17b1d6e6e9cf96a3",
    ),
    "pineville_tiles_02_25": (
        (242, 325, 112, 113, 2, 135, 128, 256),
        "1a8183dc2586b689ea4b53e4c5a0a0171b6632e4b9728e16347f43361634c224",
        "6fff2dc6f892c2e1cf77a5461557d85de22b7276ae8042e0e96292fd2f9c978d",
    ),
    "pineville_tiles_02_26": (
        (121, 361, 117, 112, 11, 135, 128, 256),
        "dd1583e3bbf368adc241e5393160b42f6f7b2d4fecb4f7d4779474f5916b3a0d",
        "ed065a8f2a9d213322c33cff4de845d0ed89c26d417cacd9a021f1754b8c676a",
    ),
    "pineville_tiles_02_27": (
        (510, 0, 109, 105, 0, 147, 128, 256),
        "57208c1c487dc40be7b8b75ceadde76ac9aac9589c483b2c03400d489c695322",
        "d932602def14e63890dbe5deed5df22082a53e59e0031695f2cdd2e5483d9474",
    ),
    "pineville_tiles_02_28": (
        (376, 209, 110, 99, 16, 150, 128, 256),
        "6d50ccdd051645b84a1a0a96c6aadd5c33d29047cac0ce2e98da44f04d901627",
        "176e2dd7a20954cee722cd3607e08740193ec2fe7ed474f99c98344a04039682",
    ),
    "pineville_tiles_02_29": (
        (615, 107, 108, 103, 4, 152, 128, 256),
        "b2d0d1dbaa27c5db9284385b0fe0dbe2c9bf2b020000515ba033a36fbac02ca2",
        "63d0fb57c527a958f4828a0dd061b2f2c5ecc5faa591565f784e006b60bece36",
    ),
    "pineville_tiles_02_3": (
        (257, 209, 117, 114, 1, 137, 128, 256),
        "e53d537db48e063105d0ec15d75473d7528f1215f0c000fa92ab95864d2edbc3",
        "e09e0860654743d69effabbaa15c91cb9f1560a13430de76125f3f97b10ef93d",
    ),
    "pineville_tiles_02_30": (
        (504, 107, 109, 103, 13, 152, 128, 256),
        "18ec26fd959208120412cc6a7c33f271a92b50d6efa92baa030171aa7ad1d948",
        "dccd23c8c921549f7a663308b3a6f21898e07779538da0f193e7710493c421f2",
    ),
    "pineville_tiles_02_31": (
        (621, 0, 109, 99, 0, 149, 128, 256),
        "e71b642af4959123b8da767c8fbb1dbae1cc8397e56d895160579afc4f6e2429",
        "0b5b5a0831cbec2458799755c203b65877890f961039b94b5c24f1e8247a6a07",
    ),
    "pineville_tiles_02_32": (
        (279, 813, 79, 136, 23, 113, 128, 256),
        "79c3ba686ecf8b64c5dc5f3749e7b270933e880849bf0d2666477fb8d6d1d032",
        "e86929ad6ec20c14da79b802953f3c3b5678bbb3d847010b92b5d721f75b19c4",
    ),
    "pineville_tiles_02_33": (
        (946, 95, 75, 133, 28, 116, 128, 256),
        "acac2caf15091d48dbb506c00598a2cae70b6518e7b972824b4132eb06018591",
        "18929769b81d1dbd4fe6d1cebfbbd2f601a68430f4c1b9e90d29034ec189f802",
    ),
    "pineville_tiles_02_34": (
        (658, 437, 73, 133, 25, 116, 128, 256),
        "031a34ff5f74e33275a2dc5bfa02e79e624f5ddaf58495e6e486ad1f34100624",
        "bcabe2218f2cff4b895771f4b5862b338696fcecaf68884dcb12df7ab79b2e59",
    ),
    "pineville_tiles_02_35": (
        (389, 664, 79, 137, 26, 112, 128, 256),
        "f547b790b24ff978bfc6024f92c6bd3a1f0d52b17adcc7c40bda07f6266dd643",
        "becac76afcaec076872f961bd84f15802440ff6fbbb25185777446037a3431dc",
    ),
    "pineville_tiles_02_4": (
        (467, 310, 107, 116, 5, 133, 128, 256),
        "f7a2bf7f06c744c5a9933931a78040fd3694b34df9d864b5b4ffc3a4ac549b85",
        "939ffc82c933ff09de9115701930e994838fbc3c8670bc40c69f6e928ceb5b3d",
    ),
    "pineville_tiles_02_48": (
        (99, 477, 96, 153, 16, 96, 128, 256),
        "6361b8258388048e2dd66fcb47408ff59126fa392ce2d6a4a85267f77c32af32",
        "b4211797136290833726b07724be7ae834febcf2a7993da90f7936ea3c726ad4",
    ),
    "pineville_tiles_02_49": (
        (0, 594, 96, 153, 14, 95, 128, 256),
        "09dd335b260f9c9012e9cf6b94d30fed1d1237c363140bf954a5cfca43eb14c6",
        "1fe5e73a1806578172d8df2f0ae9e69d1b355e75ec7a2c6a6588dc6a02c5eff1",
    ),
    "pineville_tiles_02_60": (
        (122, 255, 118, 104, 6, 152, 128, 256),
        "f5105234bb3290b7ff2e96369d8bd596a5640a052448c1930f8a6cf9f2a4ae1c",
        "c443db85d6ba4d7396201e4bb259b63d5a663fee308d7b6364565557f7f5cfc2",
    ),
    "pineville_tiles_02_61": (
        (258, 98, 122, 109, 2, 147, 128, 256),
        "936d884bada8fdb6ac9f1d2b580e0aa04ec4e4e5616c5e6c290f3f511967d201",
        "7cb46b337a672cc79e0eef4d7505269f0a139ffd48b6125753169167fe1b4538",
    ),
    "pineville_tiles_02_62": (
        (382, 98, 120, 109, 4, 147, 128, 256),
        "a3630fd282d5cf613e52254485cd85593df5a537a510ceb403b2adcf1b8d01d5",
        "b99735df499919377c9bc9c6d8084f0ef94caa0eadc7f678c4e12ff5a960dbef",
    ),
    "pineville_tiles_02_63": (
        (0, 326, 119, 103, 0, 152, 128, 256),
        "ae397fd3dd0631f78e08fd7fe2a433b652c0deafaea54220f0c831508951fc30",
        "b70bd9317ca224f2cbef076c99692984adae2743f91ac395d75ed47e9c981345",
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
