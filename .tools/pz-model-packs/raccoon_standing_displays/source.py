"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_resident_28": (
        (77, 819, 66, 201, 28, 28, 128, 256),
        "1310be398daff7056a60e0fc2880e90bf8b9c4a25ee0e4b5ecad8d2eeccce711",
        "35333e500f3e7d19cd642ce0edc158daedbe94d7625122558ecbe0b8c79ab4e4",
    ),
    "shisan_resident_29": (
        (400, 491, 68, 200, 41, 28, 128, 256),
        "bb0c18d494c1692e5d5f2d03225f8bd5c20faa611d5baa96036d3fecff8ef3a3",
        "35333e500f3e7d19cd642ce0edc158daedbe94d7625122558ecbe0b8c79ab4e4",
    ),
    "shisan_rpd5_64": (
        (663, 423, 69, 167, 31, 67, 128, 256),
        "31b87c03ae283696feb7918104ea5c69a2632ee21fcc6ca9dd9a4f83f168a04d",
        "9023a89def5dfc9276fb92d9a4de5116f0cab33f345bbe5ee4625420a06c9cd0",
    ),
    "shisan_rpd5_65": (
        (90, 509, 86, 188, 36, 54, 128, 256),
        "de6373623c9f6d4a4aa9825439029ca3c8e3553f3ec3c3263d003ed6ae28011b",
        "84db013fdb3f820864d47f8812cfb78e3c63d0f49a5bc09d3d6bce89b52d3634",
    ),
    "shisan_rpd5_66": (
        (178, 643, 83, 185, 7, 56, 128, 256),
        "aebbf6979958f74c0eb820315a50485321244770e932591dcf0bb40fa0237e3e",
        "2bcdaa207b1abea40fe1ce2d3a643ed661f71f373d348f3e3e4e4429ff99df97",
    ),
    "shisan_rpd5_67": (
        (441, 638, 70, 167, 26, 66, 128, 256),
        "47d4bb8145b07411cbdca36787524be391787a3f9059d5fbe3bc12bf510bcf83",
        "776e879a0b107a21fea7e6d8785d87213e4e0c23a2877cc4c103140fc97e0761",
    ),
    "shisan_rpd6_52": (
        (187, 685, 88, 167, 6, 83, 128, 256),
        "65836cc17313ffa9778437d0b28b492aa1cb4ce401ffeae9c1487f67f266929e",
        "91cdc2f0c9294f46541da79f466841f0c1a390328161b2e144fa54d47f1bd5f8",
    ),
    "shisan_rpd6_53": (
        (92, 793, 88, 178, 9, 78, 128, 256),
        "4698010f4d5236d8a9b26bac5637cbcfb9cd6b278dd88da7d13b7fe7e10235d6",
        "0e51c7e84c325f11660a8c3a550b0d5c6d08cd66ca5e0209b72c9e3e05d41faa",
    ),
    "shisan_rpd6_54": (
        (483, 682, 86, 180, 31, 76, 128, 256),
        "e77e004f0f9c3ccc3016678b5c1dfa186f22a770c53bbd0f67ee6dc1741ce6e9",
        "82318e68f88fdc1931772fe7895ffdef74263e90925673d90639bdcb1b3329c0",
    ),
    "shisan_rpd6_55": (
        (0, 202, 108, 169, 20, 81, 128, 256),
        "6971605b320ee884336c6c6470370c3e378f93bc18b8e9f203947a03356c99fa",
        "8ece3917d0121e2a41ddfc8528fb7e44a9b5b4e02298105dc763557c9c1320dc",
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
