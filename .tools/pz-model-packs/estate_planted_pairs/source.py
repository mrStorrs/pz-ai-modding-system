"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_garden01_48": (
        (0, 656, 93, 147, 35, 95, 128, 256),
        "359e224953e64d533b708f105d6f4af025e19d7770bca8f21ff128721a8b3227",
        "cffdb5e5b1ef944102e3e2c05778e71b7e170ff306642b3b4bc453354910e000",
    ),
    "robin_garden01_49": (
        (98, 555, 94, 149, 2, 84, 128, 256),
        "40cc41cf0fdcd197ebecc016261543ba946d65f6a25b4816fcbe3d59000cc2c3",
        "4edca86047a0a5ed01c5c0fea4b9b8b577b277d406092259417bd873608d5897",
    ),
    "robin_garden01_50": (
        (374, 587, 86, 203, 37, 38, 128, 256),
        "58185d1b8998334ed96dc707070a06c4b09651bf8a957d5814e2573339f494ee",
        "29c05d39d00cca14fc41080668860a829250f3b4747a995d4675ecf71b2d53e4",
    ),
    "robin_garden01_51": (
        (462, 491, 85, 204, 3, 38, 128, 256),
        "afffeab64dffc8b40a7770c8393b9346ffcef5044e4e1b388dc41b69468e8eb4",
        "90b71436801eb3920dc5e32443c4b8fcb753b238e516749754b55781d11c701c",
    ),
    "robin_garden01_52": (
        (635, 626, 76, 140, 33, 107, 128, 256),
        "0980b50cd0ddbe0500aa65d907caa917aa68e8be128c51c3f92954ea5f3a61ce",
        "ea60ee40b8086361093e8b30070bb8a5fcd5e6f366c30390eaa6a5b2d9bc2db9",
    ),
    "robin_garden01_53": (
        (544, 727, 76, 140, 17, 107, 128, 256),
        "7faac123388e9251949afa5419ed3098b989a4edbdfb19058225866e59cfe19d",
        "27802b37c2734f222ffe2f47eb30ba0e098175157d608fc3d5c88251900d7c5b",
    ),
    "robin_garden02_34": (
        (337, 498, 76, 140, 33, 107, 128, 256),
        "e8ab4eb5a71ba78840012c717ef0521446aa8086fc5ab68a7ab2292748e3c364",
        "4c0c4b605a54d8d9546cf4ce666b3afadce09d2fe35c26b88a4152f8d574a4a8",
    ),
    "robin_garden02_35": (
        (0, 853, 76, 140, 17, 107, 128, 256),
        "c1f3d657798d4cb253629f059e620dcbad6f01add6b2c3cf96f27721575d5417",
        "1d80ba65031cfdd7a2e942973be3c2794f6ce04920054564cf46ea2013e713df",
    ),
    "robin_garden02_36": (
        (781, 154, 86, 203, 37, 38, 128, 256),
        "2263c41f96b03beabee28510a53c03b3d561fd1a09724a48a8bfed223daa3863",
        "685af0890def3a434b39cee6582f143bcba9324c023f900b18acc10139a2be1d",
    ),
    "robin_garden02_37": (
        (875, 92, 86, 203, 3, 38, 128, 256),
        "fc66e6a79460850829cab49a2c33291705f9bcfd3c5bf8d97f2bc82847a6f233",
        "639fc3d43b56718dbb33607bfb53f2a45223a3ced8e75dd5076075b54d315318",
    ),
    "robin_garden02_41": (
        (463, 823, 66, 128, 28, 115, 128, 256),
        "7df4b4e0f2fafefb336d6d121fed2a91e55cf37af602295d53e80fc8180df81b",
        "9eeac920463d511dfecc49b34dda0056be209db808e6e491c6bc36657ff905e6",
    ),
    "robin_garden02_42": (
        (776, 490, 66, 128, 32, 115, 128, 256),
        "050b9fa24b46fe3e89922c4966217aba19452469a85c1ba15394e61cf5b08bc1",
        "f311916b4f7e54f9f9052bdbca31dfa9fa0f52604ae045f46d94fa144149e0e0",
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
