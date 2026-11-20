"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_light_0": (
        (488, 762, 67, 59, 61, 20, 128, 256),
        "2e6ed509da85b85509b1ae82418554f4688e71494d70218c934631b3d9fcf9af",
        "b7611fbfa46be11c77cc6d6d672e5c29f27250adce6dadda407e331b4e7e395a",
    ),
    "robin_light_1": (
        (597, 938, 64, 34, 64, 28, 128, 256),
        "ebc1387bbb126cdc2860923be37417518c3d27c2c8468ca5bc0789cf600b9935",
        "b7611fbfa46be11c77cc6d6d672e5c29f27250adce6dadda407e331b4e7e395a",
    ),
    "robin_light_10": (
        (773, 756, 64, 34, 0, 28, 128, 256),
        "c36ad0b01f72ea4a472a6b26de990113d591d8820e0f5678307cf971c29520a2",
        "7fe8e127e4615781fc85df20e237c4e62bc425e91258004846d890d5b670f656",
    ),
    "robin_light_11": (
        (955, 358, 66, 59, 0, 20, 128, 256),
        "b755b20f8ca42d94aa2148ddae3c12addaf7f2c4038a3db78867a6e2efd1ba09",
        "7fe8e127e4615781fc85df20e237c4e62bc425e91258004846d890d5b670f656",
    ),
    "robin_light_12": (
        (415, 618, 71, 198, 53, 21, 128, 256),
        "4f1a647a266057061bb50bc9fc9f79b8e3f3e34097132a4932d73a394b84f29d",
        "f6289013af9180af6ab04889479517192eef90dfac63b08bbac8773747949cbc",
    ),
    "robin_light_13": (
        (637, 520, 68, 200, 60, 19, 128, 256),
        "3fdaf99fb458746e45dc8826612f143816b28053aa01c9583b55246a6155d410",
        "c37e5b9823d60cb1b2967d592110f84cc76fa8d61bee7208f9200c425eee8a0c",
    ),
    "robin_light_14": (
        (493, 0, 95, 142, 9, 3, 128, 256),
        "86e826a360b8f90d8fe9c3b1cc808bb47225660c1b93bbb077f554df64094781",
        "a50db2e4b7a5b4235356f17aa52b827bb2279d0eb18e09b14a6d7c180fa87862",
    ),
    "robin_light_15": (
        (963, 145, 57, 93, 2, 54, 128, 256),
        "16d2593d9233963737a697dff6e0026abeefebb5dfe22f36945c8e8c0b263bd7",
        "e9e359fbb403db8cba6927b484e0c71f2cbe25d90f8307178750affd92bbed6e",
    ),
    "robin_light_16": (
        (839, 757, 61, 181, 15, 20, 128, 256),
        "7bc1c44ed4941ab68c8dab1ab45920c233b3621b05c56de2ef624677cfe5dab6",
        "7ca7f8109376d33c81d5d105f7a3bf1bed987589c00123375b193e806c123964",
    ),
    "robin_light_17": (
        (84, 825, 74, 181, 2, 20, 128, 256),
        "fa3a089871bbc5d16d216668cf2f138fbe447f41421b5c0e1edb3dd716c7fc7e",
        "b73b50472a204f9b451110aa4d45c00a22aa606a461a02a58a5f316568aa0391",
    ),
    "robin_light_18": (
        (248, 696, 74, 181, 2, 20, 128, 256),
        "94d669f9181a8f68dc04418c99cd7bb07120ce6d7e246257d8fd2c904cc72660",
        "8cba0e35696ac4114d8764e7170120d80605b047e0926f806e7eb3d82f30b72b",
    ),
    "robin_light_19": (
        (562, 714, 66, 173, 2, 28, 128, 256),
        "9673d8e116f4575985e2fb2de2048a7e0a67170ee01f5e06715300e03f26774d",
        "53faac488c45b533a7db6be3a9654831166e69c38bd974bdb46282159ca5e456",
    ),
    "robin_light_2": (
        (910, 589, 64, 34, 0, 28, 128, 256),
        "22a2ce11a6cbc9d81184f6cb953dec2ef0f95033e01ef14500101e92f519cc72",
        "dd6b8c8fab83c471143564236a98c6b1c5cad27fcfe0d406f80051d4a2d99714",
    ),
    "robin_light_20": (
        (590, 0, 95, 113, 3, 6, 128, 256),
        "e136eee091450f494b88f4e9f529962199f0a3c46490e17f7fb30cf87f265013",
        "c040313a2be7704135e57fc3f4a2028c68b622e9330b27115490024acddb603a",
    ),
    "robin_light_22": (
        (0, 46, 122, 137, 4, 65, 128, 256),
        "94ff875d7719c68cba9e18a5c2a80813d2eaed76835fc5dff8d213ac978054e8",
        "a38a87ecc31b4f6ac92ced7618b35882f955dc62895382181d550e3323981388",
    ),
    "robin_light_3": (
        (955, 297, 67, 59, 0, 20, 128, 256),
        "7bd614c5fcf16a574aa68de5a11c9be03d2cfb7d7f2c15b03d4a809cef4c9b90",
        "dd6b8c8fab83c471143564236a98c6b1c5cad27fcfe0d406f80051d4a2d99714",
    ),
    "robin_light_40": (
        (859, 940, 29, 72, 24, 48, 128, 256),
        "cc45b008edeba4e46fa32037f524179e666ca05efb685abb6f975a9b48ecb3d8",
        "998c8154fbf0350abdb4c0b8b46988e551bfa0a983b0f44a776199e334354766",
    ),
    "robin_light_41": (
        (949, 940, 29, 72, 73, 48, 128, 256),
        "05ad86271553ed86dadb2525f471e12b03f8d9889df51fc147bea4275df8f59b",
        "987bd9d6d631e5fa3bc4d3e9c8d0f150e9a90ae0a3291a8a107f7141f9e7cacb",
    ),
    "robin_light_42": (
        (726, 897, 32, 73, 22, 66, 128, 256),
        "4b60457fa0c592235f8fe7e2e6e9a16c97a8780e8efcafdefe2782d65ad36028",
        "dc84dc4def43ff6b08707f2fd7e99cd16eff411fc35f0953256a6aed260a4812",
    ),
    "robin_light_43": (
        (825, 940, 32, 73, 72, 66, 128, 256),
        "74cf097d9cf79a5f6402bac9a21196aaa576ec62108e68cc97bbe8cc4b388bba",
        "d4f21266424673336a418902591acf90db36f334977727b44de727a10093e7d1",
    ),
    "robin_light_44": (
        (955, 845, 43, 93, 12, 48, 128, 256),
        "ebe5d0e59a8e8561c5b4d9e42865036da65b5aee9d7a031c4161c9a755d71ede",
        "f5a9c812a7c177ca340abfbc1ee45f6d20c77465cf19f29bea4a5991364a1a70",
    ),
    "robin_light_45": (
        (902, 899, 45, 86, 69, 43, 128, 256),
        "d103ea2c62012b7b1f683499fa455bb782d5ba761e5d7b825b10e626b311b9f4",
        "ee53475f989fa377e35b0031d8ecf78e1b54c1d2a82558694a7cb211be142993",
    ),
    "robin_light_47": (
        (663, 939, 54, 74, 7, 50, 128, 256),
        "4a0ee9862e058f701c20d594a0af342cad378bfd26c5c4e03d89028f996d0b0d",
        "5c72b355761952a659daa12b02a542661ea08c429fc3efff2663ff8c8870fac8",
    ),
    "robin_light_8": (
        (562, 649, 68, 63, 60, 16, 128, 256),
        "12723682ec449727767fa9fdb01d3429e28f10630b6f3d0003c58c4a5cf366aa",
        "76df61483b53c7a5c80f60f27c278e8b3890fe1fd2661d834c4326ed97ff3f60",
    ),
    "robin_light_9": (
        (0, 0, 128, 44, 0, 28, 128, 256),
        "c15ba5ac751932fc9f4a2f1f5a507155a513fca36e5e779a3679dd7bba270f1f",
        "76df61483b53c7a5c80f60f27c278e8b3890fe1fd2661d834c4326ed97ff3f60",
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
