"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd5_47": (
        (336, 266, 24, 72, 64, 135, 128, 256),
        "d440ff7555fa82c57aa349745e7e5de049cc5747c620d87e5ad572b7a09dea3c",
        "0a3c279e0b47c61639110faea6c01af9c94a61501c6b5390dacfb0693cdd22ff",
    ),
    "shisan_rpd6_100": (
        (893, 0, 109, 160, 16, 88, 128, 256),
        "e64a0d6717da8d19f7d963bc79d8c60266eba791da575eabc2badf1b126e2565",
        "0c5db8e8aecb685cb5643f610a3f2b096e7542b1fcd48fdc65c9520c723cdb59",
    ),
    "shisan_rpd6_101": (
        (314, 487, 101, 128, 11, 116, 128, 256),
        "0ad05b60ee8d060c99fbf8d11c97653d0330c0477057d69357ca149fabd65516",
        "f5ec8d45883763faa42cc9b6a55aa2bd96d16382753fae92bfdc74a0fbe61e5c",
    ),
    "shisan_rpd6_102": (
        (773, 135, 109, 143, 9, 103, 128, 256),
        "5f41b9e7dd3f55a1f8d415d0daf6a090071ba5da19cff8482590f88dd348a55d",
        "1ccaac38e8c04ff7193435dcae592d9da27350d7ae7019b1bc80a213db35b338",
    ),
    "shisan_rpd6_103": (
        (210, 662, 98, 142, 7, 106, 128, 256),
        "f171c54e806c81450e062ea5a8d8dbab8bd19f56eac3845d412929981c8647bf",
        "07203c50c9ab10ff91102caeecbc1c0cec28f35fa630fa525ae4f9fe1c46a8f6",
    ),
    "shisan_rpd6_32": (
        (221, 340, 103, 131, 7, 125, 128, 256),
        "f3670abb5cc43a091a24ea71d83d31eb4615e813e4fcd796152475787264d79e",
        "449a73e1b7af7b9b50556e5d6616ce2fb68a42a390a0691fe6030182ffead8ec",
    ),
    "shisan_rpd6_33": (
        (0, 650, 93, 103, 0, 150, 128, 256),
        "5b8cdab99f3e16d0c47d068ac8c04771008a8951876b30e7191d4f0b2a5c6306",
        "42c87a030596d0eabba3ea5a080cfc908bd41146aeb8e79e2e4ad1336f9b589d",
    ),
    "shisan_rpd6_34": (
        (632, 388, 94, 109, 34, 143, 128, 256),
        "6b0e76fcd2138e0882135f221b163589f4f19d88dca039d5f517dc6c47b509eb",
        "d28d15da0cc71e4f3976344c2d8f5b02421e55304ba2ae13b98916d1ab542af5",
    ),
    "shisan_rpd6_35": (
        (106, 394, 103, 110, 19, 146, 128, 256),
        "7fa05424dcbdba61eb542e2874a273a31d833129a7e69219d5061e51d2d9aa03",
        "dcc414007825dee8aec8dbc70cd99eb066b33bdbae6866e0c400bc0f8afd3b60",
    ),
    "shisan_rpd6_36": (
        (757, 188, 95, 109, 33, 134, 128, 256),
        "66eff4729dcc398f9b3da815d7498714503d5b8d2b7d39a0c14bbd727b92d9a8",
        "a8c70da5d0ece6417eaa7bc026e379471c6bc7886fa374da2f35f5929a2cbb70",
    ),
    "shisan_rpd6_37": (
        (533, 387, 97, 119, 24, 120, 128, 256),
        "aa3572e248c72fc765bcffa18f43700b59332aa0eaa89caae8264f7ed9d2df75",
        "b7ecbc2b2c43bbe10e47c37cc710a1a5854d64c9ce4914c41fd1030aefc7da6a",
    ),
    "shisan_rpd6_38": (
        (652, 280, 96, 106, 8, 133, 128, 256),
        "2a72165996d1a3f889de622f53342c07d66800677d8980561c30f8f56f88ea52",
        "2c28fcdf8fa87de0e7227f2404360ccd2c05053b76c3ea87c0ae4a4d85c7285b",
    ),
    "shisan_rpd6_39": (
        (750, 299, 94, 139, 0, 103, 128, 256),
        "a06ec56ce3126f22b05fa3a9f21fa98506494470c0ee7e3b69ba27613f25a2c9",
        "95d74698f4ee99bfbd02f38b3a79e29a27c6adbfb70b3382a08b35a9543a7217",
    ),
    "shisan_rpd7_101": (
        (279, 435, 83, 68, 22, 172, 128, 256),
        "3b231efae6b8369100a79cd7bc38db9a0b9d26e415fc93a4f90539b92130577b",
        "99dc02efe508631908bb07ae9080134c2f29c24658dd362ca3a04ab7841549fe",
    ),
    "shisan_rpd7_74": (
        (364, 435, 78, 121, 23, 120, 128, 256),
        "a6360cdd5ae12429d2e6df11dd4d08c34ea5252de1f9fdcd255511f1923cd1b8",
        "938e6a234b3e7c7b5b2ac55806325366472f7ec1e25200164f0b64ea78c2abe0",
    ),
    "shisan_wasteland_16": (
        (573, 378, 94, 128, 14, 122, 128, 256),
        "2c9d72f4eb4d5a5fe26d1e0b9b643eb2976e801d50ec318ea1d80c66a8b6a40c",
        "10502151d3d0591c6487105b2e57417470f320598eb00f860929fa07ba8ba9a2",
    ),
    "shisan_wasteland_17": (
        (511, 0, 104, 160, 8, 94, 128, 256),
        "69eefeae1da599d2cb9fed9bbe5454a7628a311f599487a62f38bd0ae610287a",
        "7d487bcbf12606a4d941d3d181060ced04bcca1ebe53d5bf8f9f5fdbd47b84ab",
    ),
    "shisan_wasteland_18": (
        (0, 0, 128, 161, 0, 86, 128, 256),
        "ac5a2da7fe19f5cc5c4554c14627c7705c9b306a375e9fa2c92467ceb2d461c3",
        "eb9093fe4eee40fe4b3d3dc0557901531663ab3c89a853806ffb18479c41f1d2",
    ),
    "shisan_wasteland_19": (
        (124, 285, 108, 131, 11, 113, 128, 256),
        "5b1e64a0dafe51b244190ce134f351b6961f140cf7c61372144a8476f75ad687",
        "5af950aed71e4a23597d0deb677277dd00ce6967e50a5d085982a3e32224b245",
    ),
    "shisan_wasteland_20": (
        (826, 0, 98, 187, 24, 61, 128, 256),
        "8ec58bf7407cd6b69b9a7561a04b0e099e96ca00a47444fab6b845bd87c62dab",
        "6507821fa68ed3e0977af06b9e43415f9847fc1653e496b9a78e9637541c79a0",
    ),
    "shisan_wasteland_21": (
        (926, 0, 95, 158, 18, 94, 128, 256),
        "7e70f74bd6643673f726c4153edfaf8432373cd76301578984b3355f34184c4b",
        "58b750c6f455e47f0d760217eb9dcc4ec5ce6261822f6341ab66373231c0e1c7",
    ),
    "shisan_wasteland_60": (
        (471, 291, 100, 126, 26, 122, 128, 256),
        "9cbdaf92f48484ea991472aa61312384dbd3411d561fcc5b9f94dc357795f493",
        "c40503b3c793d59733c522f78fec8f3028cbe5051bca1bc32128c96b92e9c938",
    ),
    "shisan_wasteland_61": (
        (363, 252, 106, 142, 11, 104, 128, 256),
        "43490d5ec47fc674cc4f7932e4397d0b21cc468ba9970c05642aadb8e6b20d5a",
        "7ed04401334c80f54118ffdfbf22eec59af27f50bc8b58612c6a70d4f799b083",
    ),
    "shisan_wasteland_62": (
        (617, 0, 104, 145, 14, 102, 128, 256),
        "3c7778ab69081f71aa3f72c0b67df755d0f5d0517372074a6ef5edf6701d335d",
        "da2de2c4aab3ab4e992fc01b36faed3a0ae4c86dcf33edd804877e99a5f2a8c9",
    ),
    "shisan_wasteland_63": (
        (511, 162, 103, 127, 2, 121, 128, 256),
        "a955d58c80383384ab4d1e8bb4f45332bfd7a31bb3e959b3e4eabdea9a816022",
        "4ccebca1303cbbbc22cbb49eca63bfb49463b27f16b4198dd7efe5dbf8a53cb3",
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
