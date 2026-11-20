"""Exact original Constown crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "pineville_signs_01_16": (
        (713, 847, 51, 46, 68, 22, 128, 256),
        "a48d25fc88f543ed46e5597295c38c39b8b857862dbb3ab3df8f28abe9bd3bf9",
        "f2d0f249c89f6779a4a3689d1559cebfbddcf244c008ab68e10e4a64eb7b237d",
    ),
    "pineville_signs_01_17": (
        (263, 857, 63, 62, 3, 16, 128, 256),
        "1bf18198683bbba882ce15b1a7d7a40ce1eb259eb7adb314fd63d5f636f60ac7",
        "3c3d54dc3db95d115445c631c25e9effbb32f768265bc8a6f1a7cdddfe6fa23e",
    ),
    "pineville_signs_01_18": (
        (357, 384, 77, 70, 2, 4, 128, 256),
        "318cb547c30adb5a268061da51211fd67b762c0216a45a7367dbadae1fd587c4",
        "4d35b089c69d179666916fe5fba94e918026462d0b5285b533985e4491eccdcd",
    ),
    "pineville_signs_01_22": (
        (474, 283, 37, 39, 72, 77, 128, 256),
        "ebe356cb7cd07294c81c37cb9e15bad05e89281e284d5b1009ad05fb01a70400",
        "7077182a7418729d1e524e61cc2d23b18bfa599d09d3c3ed2aa2bbbbfbb6cd0e",
    ),
    "pineville_signs_01_7": (
        (436, 384, 36, 39, 17, 81, 128, 256),
        "35a921c913a89fcddd41964505556d7ccf30b78286d96c307d79e7c0c4592452",
        "d822ec7de02ea1344ec6149bee4005871e1e4feb59136d3e13b1ac2bfa012d29",
    ),
    "pineville_signs_02_14": (
        (768, 771, 52, 73, 66, 68, 128, 256),
        "c8ba32f24e79dad42c944382c60c52b6e97d27d1d8f45efd30202f299a476fc8",
        "bda9df0c58510165a6a87b06840fdd4c94794290faad54e9bd510b4f3ed6f420",
    ),
    "pineville_signs_02_15": (
        (713, 772, 53, 73, 6, 68, 128, 256),
        "cc5262a89588c9df91b832e7e766930437eca29d40b2f72e96a9aa83344e0b09",
        "f7683021d35018ff0cafa9fbd7de576fbe9c1628a8817018ca09da335b92e0b4",
    ),
    "pineville_signs_03_10": (
        (0, 0, 97, 128, 29, 111, 128, 256),
        "eaad6ed3d20dd408e2af8ec73029b35a6da6e452abb463bef6c7b4373202dc79",
        "7337f982da645380819350f5e2a96acf985a7e0c9705dfa2c1952c31a218711f",
    ),
    "pineville_signs_03_11": (
        (99, 0, 97, 128, 29, 111, 128, 256),
        "8ecc303cbc6e0c62479e2241b851b453fc765749702e5bff2d1bec34239a43d0",
        "5d7aec1a252244041b13db813344a1cd6078f49ce3a3cd65f10c340f4650170e",
    ),
    "pineville_signs_03_12": (
        (198, 0, 97, 128, 28, 111, 128, 256),
        "3109e9840f9e97f48a7255501cf4c72b58332478244afaa47b5f534cf8102cb0",
        "a70be128cdf19e40b89748ac45f618e7436098bcd7e8e5ee44525056055210ea",
    ),
    "pineville_signs_03_29": (
        (392, 844, 61, 114, 61, 133, 128, 256),
        "74d4594ef36260e039c917cbeb713c1d1ac623ff6df4b13596455d8518f32b20",
        "f9b0c1c6bd1e5ebf9595c80438e8c2b3088cf652d31550687f241934040bb36b",
    ),
    "pineville_signs_03_30": (
        (131, 766, 63, 114, 58, 112, 128, 256),
        "257486858e360fe526ebc32aa3214f51ca625f95d2ba874aff7fb3064203c8c9",
        "de46faf1b52925ab6db6abbb3155749b49bbee1cd7065628ee281a1f81e582f5",
    ),
    "pineville_signs_03_31": (
        (130, 882, 62, 124, 57, 91, 128, 256),
        "91275703002bb7b9776c9ed6d97cbc18f7f441efb6e7f1477d67c62f860d6114",
        "249ecb4e96ad2a92927b3d835c336977c8322f977851fbac850fb7abfe2e3618",
    ),
    "pineville_signs_03_32": (
        (0, 130, 73, 241, 30, 6, 128, 256),
        "3fb2d114b5e62ea1dba3d73fdf91e3e22ebd6a0d1ee4e8794030ba6cf860c58e",
        "b8b848e0884579f934c542a90d3aeaf2505287b9e3e773664234ff6d60230222",
    ),
    "pineville_signs_03_5": (
        (749, 613, 58, 101, 66, 125, 128, 256),
        "8429a41d68ce8559d562938e7e91ea3e0e582f1fe4a7af409f961145cb831fd3",
        "5a556cd1910f069149d6bc04e29c3dd83973fe80d322c9e6e7f200fae3fc65c2",
    ),
    "pineville_signs_03_6": (
        (694, 338, 64, 107, 60, 119, 128, 256),
        "24671706966f1408c7c7aa54d7ed4dc76f2a476bee22a0acbd20f7cd100b2876",
        "17bc3401a8612ba97887c37ccc82212dd586e6229012aac998d4e68075b83d98",
    ),
    "pineville_signs_03_7": (
        (603, 720, 60, 103, 60, 118, 128, 256),
        "f5039d8cfdae38de81f54f1e3d4ffe008d711dc238330a99a4125711442a9e12",
        "7ec3bc736ce1b8b52ffb13892c09b280f1bf9147edb8f197f24c2902d2f99881",
    ),
    "pineville_signs_03_8": (
        (297, 0, 97, 128, 30, 111, 128, 256),
        "13d925b2a29a2b7effce2ae3a3bc708b79db6f61cdc6beb01620633ca12c5fa8",
        "c2541a59c1185b9e571657e3f7ac9269989fb80fc00cf1ec701f0b00079e742f",
    ),
    "pineville_signs_03_9": (
        (396, 0, 97, 128, 30, 111, 128, 256),
        "5179fc1277774d70528060937dbb6ef6be2a04c204237f9d37d3557707075349",
        "d8b424ef73303b6222daa2a14333d54445bf58b2dd58f5db41307afa7a6b8bf2",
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
