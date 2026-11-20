"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_resident_30": (
        (959, 0, 63, 118, 36, 116, 128, 256),
        "2db8a05a582703f4e3603e98eda2d1e09f57f493c7ac1b1a0c18649acdd180bd",
        "129584b2a8112ed432d15f46693841ffded0047e6b0e0946a92caffeee2f1b15",
    ),
    "shisan_rpd3_80": (
        (230, 487, 91, 212, 1, 24, 128, 256),
        "626ce237f9fe339fb0c64518662a9518dfc9c5006143d1f7ac8f81d8cdebba12",
        "60cf85af04482ca098fe1d7ec5f9f386a4a2fc6effff2e577c2e8d9718a00469",
    ),
    "shisan_rpd3_81": (
        (609, 780, 62, 222, 28, 11, 128, 256),
        "b3a63a621b7e356f3367d808b85e65727d789c04f48a72e2d7577efb08799ef1",
        "8f82f56ba305ce20b0f154b9e86dcf55df21299551a674a063cf3df464293e18",
    ),
    "shisan_rpd3_82": (
        (391, 824, 66, 185, 26, 49, 128, 256),
        "f5bf811a66063888757cdd95ad5a04a7a8f558f6961d4423ab389d50a464394d",
        "b3576554ad3d2f6d969f317c14fd2c63fff639dcecd379d2f27bf24000f9630c",
    ),
    "shisan_rpd3_83": (
        (758, 639, 62, 172, 28, 62, 128, 256),
        "b8d249c4478dd1a60f3bfd05f8c75ac4520058467190f3973d9a9c63e199fe6b",
        "463c15a2634ac9f7e3fc5f6627ed0562fcadb9c12ed0ea4ef2362ae6a21a174b",
    ),
    "shisan_rpd4_62": (
        (799, 605, 66, 143, 55, 97, 128, 256),
        "0c90df13a4d0de625d4f743ed9afc8752c3b0e9420fbcf3e5567f50e847b7a1c",
        "e17f88b677bffeb6ddaf45f3980fc8577801260e52a848fa430489c90e59713d",
    ),
    "shisan_rpd4_63": (
        (889, 400, 71, 205, 14, 48, 128, 256),
        "f67586a9ea120a07d903d4e2cee5094a4839bf311b975a5b524d566ce4eed633",
        "6cbff783295ab1edc9ddc160bc9adf48732549d4a8d7ae47c79875faa7028f3b",
    ),
    "shisan_rpd7_20": (
        (105, 506, 103, 225, 12, 25, 128, 256),
        "7fa6b6ec6280360b04b123bde955d4a06959b7e4e4514faa03f7409610ac7e3c",
        "bcfd19b821307b96fa2d8432847fd2559173d96c22a5145b6a5501f9765d5132",
    ),
    "shisan_rpd7_21": (
        (884, 162, 104, 225, 13, 26, 128, 256),
        "11798a1424a2873a7b824cc23e3aadd9c3cd549b4258b84fc9215616d0e7cfb4",
        "920c4e4ba0f9c16806e686f9d7ea4bfb08872ad53ca552df6e8132351261c588",
    ),
    "shisan_rpd7_22": (
        (0, 506, 103, 226, 12, 24, 128, 256),
        "3bcf600f5ff52835c094f488486b5774d7c035d25422c4111f2381996d275c47",
        "7b98c99d84e2cecf8a936dba27055b8a34b569469899cd01a299977d7009458f",
    ),
    "shisan_rpd7_23": (
        (763, 280, 104, 227, 14, 23, 128, 256),
        "f72f6c7612d3e0babe952f690bbbe3693f2d0561b2999b6fff6c4987b70bdf56",
        "1cbc4a17397fdf598bd35279cd888d70500ea3c3d98b2acbc99915373b12fda7",
    ),
    "shisan_rpd7_27": (
        (112, 917, 42, 67, 43, 179, 128, 256),
        "104f9ef00a304aeb0eabb764c2397dfd749c7a90d8b03eac8a0f3115a488947d",
        "25edc8598275436fadb2e6f0711f0f332c8a9f946a2f938e6af7df009f5e61fe",
    ),
    "shisan_rpd7_68": (
        (768, 841, 60, 123, 31, 127, 128, 256),
        "ae4b8b67c06c5c60918e0bc556e1c80821e6bf03305c5df86cc919c7d36ccbf6",
        "f59a588cb0fe88256ddb36cf4f7de6bfb93247c3e538641c8f4332c7e1da810d",
    ),
    "shisan_rpd7_70": (
        (784, 453, 34, 102, 74, 137, 128, 256),
        "7d049b0c7102c8ac20bdf50da71425f2fa447fc18551a17e83cbd43ce4b9b695",
        "0f76bf2641dd50c890b013cf66b3125e75e85f1764fd1feaf9180406b92912e7",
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
