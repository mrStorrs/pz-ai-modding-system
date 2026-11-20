"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_resident_10": (
        (124, 0, 107, 248, 0, 8, 128, 256),
        "3cfe8e7d13c76617d60e77745afc48c57992e577ac5f3099c2a7914da2797140",
        "b95416227e0391b2b67bfa23ef51ae59455206503813b5fe1ab52321f66115a9",
    ),
    "shisan_resident_11": (
        (233, 96, 100, 228, 28, 0, 128, 256),
        "7ae797bf620b80e140ff3918e425f74a192dd7df651dac7a51e4215463958f95",
        "e2b3df0aab91b364f1603c033a34887f1055c8341d972a25387d124bf7423f9c",
    ),
    "shisan_resident_32": (
        (0, 355, 126, 108, 0, 148, 128, 256),
        "3cd586f6524cbe603122537be084a80c8e1ffb369225f3d451e10d7e2a4393b4",
        "d94f521781534f0188ad1cdcacd73780dac0e40e1cea230cc9fd414ebe11132b",
    ),
    "shisan_resident_33": (
        (364, 390, 101, 99, 25, 152, 128, 256),
        "3a4bf6862aeb6e6890acf0ce64370ead61ac0b0c748f1bb8528d2452a6bed4eb",
        "71b318f3f58b67f15c6a607844dcf4892ac0161d36c447329b9b13b6997d1a11",
    ),
    "shisan_resident_34": (
        (242, 653, 68, 103, 31, 149, 128, 256),
        "ce2fe65120db3e5a166be092567ca83df0f53201809505090d9b0e21e0a9eb04",
        "176e95087ec3387a06d91cf6477b689da6931d44166280757a72a7a47d94fd42",
    ),
    "shisan_resident_35": (
        (0, 700, 80, 104, 27, 149, 128, 256),
        "f4edc9aa8d01044dcce11d4cecc0f63e089b4d3df1865916fed4da297f20fc27",
        "9ed181903182050fe46d5101c34506efb237dc8611895a7a0a0eaf9b69992cfa",
    ),
    "shisan_resident_36": (
        (258, 368, 104, 106, 2, 146, 128, 256),
        "50794973738c547d79318862e1f324501b476c545b1a7f9796e006bd9ca04ad2",
        "70dbdcd746b72c20ad25425ee34a6b77c85958368e16f7365d475a1d0b8d4c2b",
    ),
    "shisan_resident_37": (
        (518, 0, 120, 103, 2, 150, 128, 256),
        "f4a2c95e48fac169720b5a8f864d342c2bfa59f3e5d836676e14f8a1b08822df",
        "73298770cb1afb71b3bd141b50296b8b5e8d1f8e2e909ef00a6fbafbfacdbca0",
    ),
    "shisan_resident_4": (
        (423, 236, 85, 216, 38, 19, 128, 256),
        "4855ca4d68316ae9f214d8e308c50f2b209293df1b00cd749ae3c416b187f1a3",
        "449a944c24bd5c3e81cfa3cb2f4b4449ae36a9a0d41fbcbad5c91fc76646af9a",
    ),
    "shisan_resident_5": (
        (335, 236, 86, 218, 36, 19, 128, 256),
        "a7ff3f0e2bd9e2ff3101fb5f08b0d9b390ebf657c442fc4c6f0a2327728b5278",
        "c015c44c0470cebb0d210e4162f821807689068d3eae8ccde664dce73ccd7730",
    ),
    "shisan_resident_6": (
        (117, 250, 86, 236, 4, 1, 128, 256),
        "ea4f1094bf57027bc42f34e6510b59f128cc7088eb6f93e1b5f1257c5c51536f",
        "62872fcfd6d9b912206047ed6fc6222c86dc778ff169ee2e86039881e90ff07f",
    ),
    "shisan_resident_7": (
        (597, 158, 79, 234, 10, 2, 128, 256),
        "d57821bb1d77fc211aef468087ec0f5395cefb73cc182b4b5702161089e0c94b",
        "5c33030db8cb9866bd731558a563e0c29221cc0a814b6f1eb89de6d3b2b95bb6",
    ),
    "shisan_resident_8": (
        (336, 0, 92, 234, 0, 0, 128, 256),
        "ebeee6a96e69d840c695ed680b7ee01ff85d565a8b3a1a7779e9286fce074b4e",
        "db733348112df0e0f44bf92d5e21a31327cee7e012265c5d4feb4aa978218096",
    ),
    "shisan_resident_9": (
        (0, 58, 115, 256, 13, 0, 128, 256),
        "5c8bc44eee6ba28b82a93a43f2808eb940e2bd7a6e7b7332ff89cc8f95b23834",
        "7774d693546a2ef176748cf02ae318d7a35e7c542683d2e6901c6031a27cd2c0",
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
