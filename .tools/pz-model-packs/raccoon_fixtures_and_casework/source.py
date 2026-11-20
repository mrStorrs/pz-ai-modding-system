"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd5_80": (
        (692, 385, 72, 111, 33, 129, 128, 256),
        "7640b8395ef73004324b59651167250e7a66a03588c3c519e9266fd18346c6b8",
        "0dbda1cff11d30791cbf4d35d1a82c93c9a355c0c0ddf063fb920d402b57b45e",
    ),
    "shisan_rpd6_104": (
        (310, 757, 92, 119, 31, 121, 128, 256),
        "b869e4f1e7a18f61970921953b3af02d05abbbb2cd6df81177f6122b566cf968",
        "ae435f9fc67bbb38238d6b854f6c8858fb543f116c72a57c8d7cb31e16a4eb25",
    ),
    "shisan_rpd6_105": (
        (404, 761, 92, 119, 5, 121, 128, 256),
        "0c02e1d32eee43edb5d1ed691887aa0e7b7c5cf268dd9bd92ef4e838b624e25a",
        "ee7f6fd06ac5474823ead64a146a79086ae7a0d8eb094dfe5ce27482b21c2597",
    ),
    "shisan_rpd6_106": (
        (297, 878, 91, 119, 6, 134, 128, 256),
        "f5a58730fb5df99b2c5f4748989bcf42826cc67901052cee49dae903c0ffb948",
        "02ff1e54f750eda8033aa07c373d7ad7e2ef90f5396f45d33cea01e555b0d9c5",
    ),
    "shisan_rpd6_107": (
        (512, 663, 91, 120, 30, 134, 128, 256),
        "c8530ade039afd4cf3a1838ebf7dc58ca42f611a06737e9c4b37a4aae4ddc108",
        "fd0640bc8ad1c49ffee1e9b26f52f2ed4ea9373eb62afcc73209b6abf8a47b86",
    ),
    "shisan_rpd6_123": (
        (314, 617, 94, 138, 13, 114, 128, 256),
        "c8eb6a6b489443f237d34ea2670cb2653f081e3e5d7a221e67e6d8e94f4e8406",
        "38a14ddefe37678aad67355c488df87ea821b13e511db76211436cb7d749faf1",
    ),
    "shisan_rpd6_44": (
        (903, 623, 67, 105, 49, 123, 128, 256),
        "399b1de564f16fb871d86f321aebdcb7937ab00a0608f3c2230d9621c427ff55",
        "b9274b0668ada6391b23c99121c7df71562716521b61ea1bbd3ca434e6d7f08f",
    ),
    "shisan_rpd6_45": (
        (739, 802, 66, 105, 13, 124, 128, 256),
        "1e7dc48bcb6aac13b56d6621157c10d8708cf03091411973ce401dfae6208e64",
        "be6a4aa8327db2f3532eccb0e7ef244dc9204d5897bd2328f9efe8d46c057fcf",
    ),
    "shisan_rpd7_42": (
        (270, 579, 74, 189, 29, 67, 128, 256),
        "aa100812496209075064e641da6b88c8f161a2e2ad0378ba635edee488190a9f",
        "31e3db0986cf370044f0dee51b9cee85e2933ffb48742ad097815621ad774a9e",
    ),
    "shisan_rpd7_43": (
        (0, 740, 85, 198, 0, 57, 128, 256),
        "cc5d63ce81fae40dfdb90ae05ff5f62b00513fdbb0c20f1cfb62bd7af916eba1",
        "94579503da78dfbf19588ec95383d58034f500ad9f35f36a8ad8c4e6ec4b2e3c",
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
