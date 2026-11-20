"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_wasteland_22": (
        (445, 831, 66, 76, 24, 173, 128, 256),
        "bc13372ba3cb15c01a4a5f73431177d237ff11b5f3876eae89b32f83293432d6",
        "8e599579a3e7e5e1f73b2143674c8392c16cee0aeb560f26c1e2fb8d97842bb0",
    ),
    "shisan_wasteland_23": (
        (0, 747, 91, 81, 31, 156, 128, 256),
        "236ff665535e0a01bef2030f80d91d14a5d8bba23961441f22b3c2684c3fab0e",
        "3f474f1fc9d33102e74d90fe07b360a81bffd7cc62e176ec6cfd5baa77e95d85",
    ),
    "shisan_wasteland_32": (
        (844, 902, 48, 112, 17, 142, 128, 256),
        "8163bf183a81e0614de1615d54f6dfd56618becc7dd7f4c5bf22ff7d1dcc2a91",
        "eb82d471e1a219fea35dba1d74ae6cf7f3e23843932f9317ee5dd492321b2f81",
    ),
    "shisan_wasteland_33": (
        (715, 622, 65, 134, 1, 117, 128, 256),
        "55e00955405c4eb5422ac3cc74be0a969a1c09b6efa5cae9abb25bb6a9c08677",
        "7002a5023820602b3046ee165d782989cfe4b1de6b0fea16b1f9b0c8eab1eb23",
    ),
    "shisan_wasteland_34": (
        (557, 641, 66, 139, 2, 113, 128, 256),
        "acba33caf3b9af7844a4d69ef26499aa000ca4bf87dd216f15aa1dc08fbccf10",
        "9aa22cf6185c5052e738bf1e1c099c59da36a6ec574ce1e473b608be53ade6dc",
    ),
    "shisan_wasteland_35": (
        (294, 732, 75, 132, 4, 105, 128, 256),
        "a8632ef7ac219abbce859d9a669639cb34497f1f37b4a4fbb0b7ffa76d52a491",
        "3bae5133a55838bec1e9703e7979df31ea069a6fed4f1da4ac50c92a2e68c2d1",
    ),
    "shisan_wasteland_36": (
        (566, 508, 73, 131, 54, 108, 128, 256),
        "1d35d04f1fdca020609ac208115cb7bdd3ee2f719fc3eb2be15c422d938da68a",
        "a9ddb8e292ca1515dced54e32bb21593ddcc07d26821235359df9375afe51888",
    ),
    "shisan_wasteland_37": (
        (625, 735, 64, 144, 63, 112, 128, 256),
        "bf103fedb1dae8c5f0d4286f27aecac8234f30270c0903abeb2ca3e1d317d160",
        "6000536980bfa41640cfebed08c51fe8182527abfb30ccc8c46174c1fa73f692",
    ),
    "shisan_wasteland_38": (
        (691, 758, 61, 135, 63, 117, 128, 256),
        "79fdcc4272a634d3c11b6fbf4abe5ebd6b09b6007f6b34d461fed5545475d07b",
        "5e92cc5486db79022a962b554a61cf033b0e031ff01a121c652205498323911c",
    ),
    "shisan_wasteland_39": (
        (631, 881, 51, 111, 60, 142, 128, 256),
        "ff634e413bfa33da233b33ac6e3eca23698eff92ab7ed4a2672df2fa9c427bd4",
        "08c245c7f74ce8ac990e4a66d784fe456dae9870cc4583506e2ccf0679b9cd11",
    ),
    "shisan_wasteland_57": (
        (723, 0, 101, 231, 27, 11, 128, 256),
        "65678437f145b10045303456e6db160ed6b57136234d3faa69f4a9767d863a79",
        "b27fb691d4d15bee6e1aaa56400864daedff0d70b2401c00ab17b971eef41a19",
    ),
    "shisan_wasteland_58": (
        (617, 147, 100, 229, 0, 12, 128, 256),
        "705881882723a30230d9372505b98acad16204c93e8e47b89f5ed0407c271941",
        "bbe360d5f8118ac36a364754e559d64448f62959331519bc75e8c5080b1a99a9",
    ),
    "shisan_wasteland_64": (
        (363, 396, 93, 89, 17, 156, 128, 256),
        "cd09ab1af90eba1c7c073febbbc4fa8516d8c88a34be93a694e8599ca36dc32a",
        "c8ad213dafd005c190de3022ed43baa207910fda9f4e363e120fc5d92def011e",
    ),
    "shisan_wasteland_65": (
        (0, 956, 74, 58, 26, 192, 128, 256),
        "239afdf9745accc76bd9f8c47ba5d7d8f62a79c01c9cbfdd87ba472a81098f85",
        "6d2bcfb2a92e422e66cda9eb138cceaa7b78c2acebc65061327e1bdc4a65ca3a",
    ),
    "shisan_wasteland_66": (
        (0, 893, 79, 61, 18, 180, 128, 256),
        "df031a6dbd5680b3ec9559e6b8f955f91f526e6aee8096d537fda32e19c83e83",
        "b7dab9c8b135c229d8b001990c20669c74008a45c178c81ef47b06ce6d90b6d5",
    ),
    "shisan_wasteland_67": (
        (0, 830, 88, 61, 26, 182, 128, 256),
        "27fac5c88fdc872dc4dca4531e129ca18af8598cc24fbc50cd8c30c0361f3879",
        "7cc1a14e403752ad25764e9d76478ac563399b070986c4e4617fcbeccaa7afde",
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
