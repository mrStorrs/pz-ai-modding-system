"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_resident_21": (
        (635, 164, 100, 54, 7, 192, 128, 256),
        "243ef27c16d5bed7605a054f7120abb7eb64456bb319f9a26369459cdab7fbd6",
        "91fd1ad2dbafaff3808edeb3074f576a1799d012db6c41e28ca521ea1d647c68",
    ),
    "shisan_resident_40": (
        (640, 0, 111, 162, 13, 94, 128, 256),
        "6d569bef2cfefbfbd1d60230575c40ed218d17e13069203025273cdfe44bcc43",
        "8ba4b7803f761c688a5af1448cefadbd94ca6d90d5402950a1886afc357c2c83",
    ),
    "shisan_resident_41": (
        (518, 105, 115, 166, 2, 89, 128, 256),
        "2aa94f12379c5ea677cee3c14a880e6d9f147f59503013d594fa5cd84edf88b7",
        "dfd85d6ae6440ad99fee3e5a9fd32d3352353cfd2285f03b7311531cfa7384ae",
    ),
    "shisan_resident_42": (
        (388, 227, 119, 161, 5, 89, 128, 256),
        "b5fdd444148816d2906fe6d9859d79ddc187f32e682c2db9b165f09d8244490e",
        "1720ad2afa30ef9de7871991ebe9a46448d67828ec208554037dd099241cf50e",
    ),
    "shisan_resident_43": (
        (753, 0, 110, 162, 3, 94, 128, 256),
        "53b4082693f081f1ba285ba3827dbd57077215984e7e28ca645e082f94088a01",
        "5d23997f6594e1bed118fd25c62bfd67355f1511f1a73a846938cbf0775216f2",
    ),
    "shisan_rpd4_56": (
        (260, 0, 122, 161, 6, 89, 128, 256),
        "1968e5e2fe5f0cf2ae2587d96ba126a7d460fc41b46be5d44d5e31c25966a6c3",
        "3924edf7abd69e67859cb85e88739ecf8be3484a5a3553f5e57c3f663e9dfcfe",
    ),
    "shisan_rpd4_57": (
        (311, 506, 92, 169, 36, 87, 128, 256),
        "98fb8bb5d9cdd753d795f2ee6916d61cbc114fb31517d4c219b3b039abe0cffc",
        "dc6d855219a021957fde0f0f253e1c58566d64730677657c719ec636ddc04aa7",
    ),
    "shisan_rpd4_58": (
        (405, 474, 85, 181, 28, 75, 128, 256),
        "75c31786c5a2160ef5d2092678114c2d4b4446ddd780ee3782954c6b1a9e2ec1",
        "34be6da700ef31c2cc5ac71a92bd03b31b30cfee03ede77d77fb0502e56502ad",
    ),
    "shisan_rpd4_59": (
        (304, 677, 78, 115, 15, 141, 128, 256),
        "4050846e10c74734b792cb2631569e3daa734ec0173d759eab6e23321dea105d",
        "ea1954fe63cab18bb7e2623edb5569388045d91e1748989cb4aabb9414a1150f",
    ),
    "shisan_rpd4_60": (
        (110, 406, 100, 234, 0, 22, 128, 256),
        "fef5f24024003407089e22ea6ac898198f57084849425442b31a4a1c27517689",
        "024291461a3dce83e2ee30024525084e2d929bce5da11ec189004a28518bfd67",
    ),
    "shisan_rpd4_61": (
        (130, 0, 128, 135, 0, 114, 128, 256),
        "c1b5ce258a33a1a59ab58ee939ee7567500de4c374300768ee7ebc33913c420e",
        "74dc6306c5a07ce3df3c6845b9080de73d4a3f78f6e97f80629d346ece6923d1",
    ),
    "shisan_rpd4_64": (
        (116, 305, 107, 99, 13, 135, 128, 256),
        "a4385c04702a7d9ca8fefdec79f1c8961736830c3923d3c810c926854731094c",
        "a0005ceb46ec4235900b877faf34168523df82b51e1224c388aba893fb163bc8",
    ),
    "shisan_rpd4_65": (
        (574, 445, 75, 87, 30, 163, 128, 256),
        "714477283cc469c2bafcac568f9564d2f63fb49bbbe270e18efecb40f3ddf303",
        "5079c07b085fcbd46fa050d8053670b3915b364957b2856f29bd135b2bda26d2",
    ),
    "shisan_rpd4_66": (
        (632, 929, 56, 87, 44, 161, 128, 256),
        "d7cb3687d11841fb44080ec00d3cdbae2ae1a22b28926b162192595730706ab5",
        "2ea4a7134061494e92f7de15146a98c28eae71dfb62fd949724f03b7cc9a79e3",
    ),
    "shisan_rpd4_67": (
        (191, 797, 77, 112, 12, 135, 128, 256),
        "c873cd7b3cad59a4021417204f287046423e6265494952e9548480eb6aa14e9e",
        "f4c869350b92ff645133d795a4293bb39fedbb2f8b7da5c0ca9a8ea3f3a8faaf",
    ),
    "shisan_rpd6_126": (
        (869, 389, 88, 168, 39, 68, 128, 256),
        "1ceba96f094d7954b725c7b3d3ef9288c2a094f7405f0241109d0634c507de48",
        "e20811fce3316cb2e8992062406907d42fd2e7f7a05690bb7ddb6be3593d7221",
    ),
    "shisan_rpd6_127": (
        (498, 785, 88, 168, 1, 69, 128, 256),
        "b2d2ba1463e4b1350d9927808ba24527e12762f734eedeae74f66f3351b48537",
        "0ace1733c43c8c89dcf62f0705382260faa9d3515a29555b7ec636de26c44b51",
    ),
    "shisan_rpd6_56": (
        (0, 755, 90, 173, 38, 64, 128, 256),
        "9a89d35baf7a99556d7e787ecac54d33c5a35c3c0dc67d79e4a12e6399c7ae4b",
        "13fb200202fce3b5fa062cfb9e1f3ed03dbd9c348af0786389bd1b490097e671",
    ),
    "shisan_rpd6_57": (
        (483, 508, 87, 172, 1, 64, 128, 256),
        "945869aab1a5a0c894ed32b212454889d78f0547365d5423ef24fddf8a99484f",
        "226b5ea45b2f4a2888b461526c53070306e7ee9a8f5b68daaa81fb0b7888a9bc",
    ),
    "shisan_rpd6_58": (
        (572, 508, 87, 170, 1, 86, 128, 256),
        "5d2cfe0d5fbfb821b0ca7b813f920402bf2aa36fc2a6888d314c4987ee144961",
        "f644b5b08b040432686127d15079ae78e936f22c925803ac3d9214cbcc2d1aa8",
    ),
    "shisan_rpd6_59": (
        (861, 155, 94, 169, 34, 87, 128, 256),
        "57dbe7378c89d9bd6b40dd709c11c60d9201ae313a65ad37f7baaf17b14ed4c0",
        "59a0da9f6a1f10194ce0ae69938e1d326af9d57bb59ea2cf7fa248d349b7922b",
    ),
    "shisan_rpd7_24": (
        (417, 533, 93, 226, 30, 16, 128, 256),
        "44326b44f226401ccd0d873c3bf8aca5c1f628162e3e7ed73004b43c0ef78bb2",
        "14e64779fef31e60f96c9ece3a5d5aebb0d159042e4efbf7549934759c335d8f",
    ),
    "shisan_rpd7_25": (
        (729, 233, 93, 218, 7, 24, 128, 256),
        "4875191733cf507dcdcb3895c48d5c3140de93ef8d9fdfe586f4bbef3bd111f1",
        "e38171f5689eac5609e1949363e346588483d28d909f20f7906ef766953da915",
    ),
    "shisan_rpd7_26": (
        (406, 929, 40, 62, 52, 173, 128, 256),
        "337ad5cbadac24d6f94ba3683e63be8985ab3d5e1bb6fbc78359598c45f22ff6",
        "9deedeeb73b5efd0283350f7c77242304ac6cb62317cc600174edc17c6fd7fc7",
    ),
    "shisan_rpd7_69": (
        (919, 761, 42, 109, 42, 143, 128, 256),
        "72566bcb3e430dbc41f812de0538cd137675c027e86c88c4dbb0f9f5e5e11547",
        "262bfce618ea486a81b2a4f674c4c8352d3ad7d4bd416b804a4ea8757f230795",
    ),
    "shisan_rpd7_71": (
        (988, 330, 34, 102, 28, 114, 128, 256),
        "3cf238e0ad1c73344e54c69dbc965d30ca5ef6346bf0dfb31771ea12a5bf79e2",
        "eef18199605f37cde9f4bbf5f66ff054e301feb8e918382ed096871039bd4b09",
    ),
    "shisan_rpd7_75": (
        (851, 818, 58, 155, 8, 89, 128, 256),
        "96abc0ca653ba0dd37c2d230df80422c7820e6227314ac8f29999188fd67b908",
        "5368ba71586b20b51b0f24671724819f09f4f1650f9da57658b529b48df12933",
    ),
    "shisan_rpd7_86": (
        (87, 760, 72, 63, 27, 179, 128, 256),
        "738fc0176f61e123e0af499f29bc3bc48b1f6d255fcb529b74c3ea10a50a7ca4",
        "5848019f982387dd47c8b05c77736961452254808961e0a592b5e4bd3d8e085c",
    ),
    "shisan_rpd7_87": (
        (279, 505, 79, 70, 24, 182, 128, 256),
        "d70982107185bf9a6e702c7cb5c673019b11988fc78c5dbb2ab021207acdd7fb",
        "6b846da475270f870f90f28c2658808a7fb2bc758258692f9de728d5226f5daa",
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
