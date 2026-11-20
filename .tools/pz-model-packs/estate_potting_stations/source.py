"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_garden01_24": (
        (252, 115, 119, 114, 3, 139, 128, 256),
        "3badb7c38c6763337fc60b5ae0c511ac65480815f7d16ae4b092b229c342b600",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden01_25": (
        (0, 170, 119, 109, 3, 144, 128, 256),
        "2dc54b1f1f7b80b4108296b279f74df5cb7254b282fa0e3790174a6d5079842c",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden01_26": (
        (606, 155, 108, 104, 10, 144, 128, 256),
        "bdfb2ae82feff5459a93bd48c9fb8b57173634a158e8d915133144841d86bad2",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden01_27": (
        (240, 437, 91, 71, 14, 167, 128, 256),
        "41351df438591eddb432f3285516172e644a226838e897641de4533602944bbe",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden01_28": (
        (284, 587, 88, 109, 28, 139, 128, 256),
        "f2efdcc83388a7ba5287e7c2b099f213ad9c07ed0a286676ae3fb006d1a332d1",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden01_29": (
        (495, 155, 109, 184, 10, 64, 128, 256),
        "4f4ef508b0f5285814239e252f96c69e7fe0b6a922bbff00457fc89390a4526c",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden01_30": (
        (719, 0, 109, 164, 10, 84, 128, 256),
        "ec811f04f277cddc4ae2f82c6dcf0522ff096be71fd3d74c47fb4a5a9012b271",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden01_56": (
        (762, 359, 85, 129, 22, 105, 128, 256),
        "d697d58830fc06f7d1916bda33183f166441e252658684f0fb26d1634e80e16a",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden01_57": (
        (169, 629, 77, 105, 26, 134, 128, 256),
        "d008be498dc69eeffffb3293880115571f553621241f8b0d817ed90a161fe835",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden01_58": (
        (84, 633, 82, 115, 12, 126, 128, 256),
        "d99480373da175c73fe1fb38df5f4e4ce85888bbe872bd13d9df8f3e59674a05",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden01_59": (
        (160, 870, 69, 151, 29, 84, 128, 256),
        "0a7e62e41c28ec92251ea74f8a697ce891683a0e7525ab94b91c777a8c3cf8d7",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden01_60": (
        (491, 580, 69, 151, 46, 88, 128, 256),
        "9e0d99592f9c009c70b1297967b3341d1bf94759dfbd07d2f4b326640653b3f6",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden01_61": (
        (566, 496, 69, 151, 7, 88, 128, 256),
        "a4b72cac52ff239efecd34e7525786700eb5e1a28f7b2b06fd496a264f2d3f14",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden02_23": (
        (372, 0, 119, 109, 3, 144, 128, 256),
        "679e18ca0a9cc534c1dda7a23a21c3838bb7fe89d249eaa42221ebd859ca794a",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden02_29": (
        (487, 144, 95, 101, 17, 152, 128, 256),
        "d204af8d9bcdf9b83daddb68d00f640353d13a3d0a46f684c201c4d36a919448",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden02_30": (
        (240, 297, 111, 130, 7, 122, 128, 256),
        "3c7551046bee8010a418296326f8637dc78886c85fb11597672ad91916d2cfd9",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden02_31": (
        (875, 0, 88, 90, 28, 158, 128, 256),
        "3e8e037c405f3ab38cfbbf6b297e3a6037aa50115070bc990761108b0578aa42",
        "224199be2d27f6ab2f14f47a76413b53a6b78a6a08bf5c7adac03fb2101b8342",
    ),
    "robin_garden02_38": (
        (415, 509, 74, 107, 24, 131, 128, 256),
        "5e6adffe967493fb134164c611bd6f588da75e485cb6505a212e0d848fdce99e",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden02_39": (
        (0, 499, 83, 116, 22, 123, 128, 256),
        "42457f6e528b5f314da05524865c8e2d8d392a282c54ce6f407e4e1b7f86920f",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
    ),
    "robin_garden02_40": (
        (674, 322, 86, 114, 11, 127, 128, 256),
        "070f8f8b67ba78f59ad71e9553ff414b18bf8bcc1425aca919b37a7d7ed53e42",
        "13114f8348520e35445b63dffe9a428e8a5235a3d72cb7a179b60d94b7590a85",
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
