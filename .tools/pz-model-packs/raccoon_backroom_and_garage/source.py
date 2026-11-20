"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd7_110": (
        (384, 0, 120, 177, 3, 79, 128, 256),
        "70f3b8d673dbabebb10a9e7b98ffab24dbe1280d31d005a37ac4d31d8def0140",
        "f4d6809eb2c0d6f80d41627384d1b8aa3da246c998b1fc14c158af6f37e20bbb",
    ),
    "shisan_rpd7_111": (
        (506, 0, 108, 190, 1, 66, 128, 256),
        "aa27d3073e2999a778a38ff0f58adbe1d108c161ea95259d5ef62eea1af33546",
        "9e63d23a0e6d2d3af59dd9fae4bbf49619f091ab5d6105ce78579341725b99a4",
    ),
    "shisan_rpd7_112": (
        (243, 443, 99, 182, 21, 61, 128, 256),
        "f4de3820b615147c6dc53e7f17f43697095ed354ae2bfbe08b40f6caf0d62c38",
        "4d627993d6d8635421c3a211db72f64c7efb374c50ec32d24dc3f201b23dc55b",
    ),
    "shisan_rpd7_113": (
        (726, 0, 106, 182, 21, 56, 128, 256),
        "6077111c6433eda08c7c2c0ccfc67c7112e791cf693332062ec022eaf287c2ff",
        "47fd1824e93238c87c332cb233c871f7f2fc1b2639025d666c66ee48cee7a505",
    ),
    "shisan_rpd7_114": (
        (362, 314, 109, 190, 0, 56, 128, 256),
        "1996807ea6b5dbe1d37586f2041f8c5229fad9acb7020e907e53432f03827209",
        "5e026c26778ce6e952887dc1b369b3aa0daa3514afde852293bbc00864e9c29e",
    ),
    "shisan_rpd7_115": (
        (200, 627, 87, 162, 12, 83, 128, 256),
        "e867d19efe44370c92859dddbc201ac84fec33163a9c5e26a4ef2fa1b975c3e2",
        "b748a23351a4b24ca338d6658026baea0f9f37ec0fcb772fced7e25d310d2e51",
    ),
    "shisan_rpd7_73": (
        (390, 0, 125, 120, 3, 106, 128, 256),
        "4bb3a891ebfaa9f4a80adcb43c239f8eb6619094676082cbb3eba571e9340d13",
        "891be86327c0e231e7a3c5fbd6fe34bb0194a53ca31b37a9468b3fc35e89a21d",
    ),
    "shisan_rpd7_76": (
        (784, 700, 65, 139, 63, 96, 128, 256),
        "021725517abd67a8dd227ac0c97839fa944c27a3f36459c22aef11717cc8a74a",
        "6d63ecdbe2031cb871d90ec641ccf9c312e98e4b9b4116e41e295eb6cfaa7328",
    ),
    "shisan_rpd7_77": (
        (875, 0, 95, 130, 11, 126, 128, 256),
        "db0d7b3045f1850c5f960ae74879d4f93e7c8dc3863c48da8657b9ec2f44bff5",
        "d19442725ea9cdf973740fa3d5378bad763b1cfecd0e080fafaa6131cfc2971d",
    ),
    "shisan_rpd7_78": (
        (189, 468, 88, 109, 1, 144, 128, 256),
        "85276cf61a3be5a603e30696f9bb1f80d67b63a01c1399614b0da3c58914d86f",
        "351c3471e5292f9934e7b7f14db9fe05fc3e000dc266f6916434df9e3fb083a0",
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
