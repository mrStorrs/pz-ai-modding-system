"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd6_64": (
        (758, 0, 101, 186, 27, 59, 128, 256),
        "e537b43fed42734971e0235c3269e5c3b14eb9b729752d13b384361dde755920",
        "a46b0d65b050ccfe2da2976b6f5b0a0b80361924e934df8f30e7ba8cd36ead33",
    ),
    "shisan_rpd6_65": (
        (112, 0, 110, 191, 18, 53, 128, 256),
        "d54832ae1f80e46c1d1fb63d95859626ae8c332ec6bab3d1d9a28a9d00bb5eb5",
        "220a3cddd3eb6b8782cddb2959da3fabdc2c21887fb2ce5ece9ca2c44c58590a",
    ),
    "shisan_rpd6_66": (
        (549, 183, 101, 189, 7, 54, 128, 256),
        "eaa51560b0583f4ddeae0678cbcd2e7c9ddf5b30003285dac17aece875162c0b",
        "a25a8c902b042cf61e66850a20c2842b43e3245ce2eb267b532ea3ad25ffb5f7",
    ),
    "shisan_rpd6_67": (
        (334, 174, 105, 180, 0, 64, 128, 256),
        "a2f506e2dd1c365b376bf9f204b4ab0cf5053f10403cd33546687e512f07ec9f",
        "ae81a26d048e291763e5f3c6a87e8964646624a49852c77f46de46f700a79f99",
    ),
    "shisan_rpd6_68": (
        (211, 473, 90, 210, 38, 29, 128, 256),
        "3fe99ddb655dbdca0f6c2d44bf410bb03ddc8a207f8bf9d2b17fd9b68db8cd83",
        "437a7c4bb9a771b9b8f1d9dea6de293a114a0c5ab8e5078085155b318f3ac947",
    ),
    "shisan_rpd6_69": (
        (303, 615, 87, 233, 32, 3, 128, 256),
        "69f974c5c86daf897b5759eb9e07e82c3003e32940993d4358b1f41937950a79",
        "2ef87403e9caba956feeefc4165673c74de29e5c27c9754b7210057f01e617e3",
    ),
    "shisan_rpd6_70": (
        (394, 494, 87, 229, 9, 6, 128, 256),
        "ea5235b3555f0c67265142f3c4c6b15eec7f78e5cbc01fcfd5ab66f65403ebed",
        "d9edc21028b343d3943e760f3eb85046d159ab5a10d07cac5edda62aaecbe121",
    ),
    "shisan_rpd6_71": (
        (661, 499, 84, 188, 5, 50, 128, 256),
        "66e6c755fe9f7373724ee9d4cbf9df7a4fd659a96ca263dcb245c71b381bf1af",
        "78450b41b2bb00d290060c573f8a36e940610a3a04976d2933ff60ed4137888f",
    ),
    "shisan_rpd6_72": (
        (654, 0, 102, 167, 26, 78, 128, 256),
        "22fa41d10566cd69705470f1c226102bc33cd5b9e3c9436c81e3ae5ee204d23c",
        "02d082a72a78241386846fc092efdb2d130361cdb4e5326a7df71a5995525198",
    ),
    "shisan_rpd6_73": (
        (224, 0, 108, 173, 20, 69, 128, 256),
        "90a4decdc6dc1a6af4ea25146d37dfa2206eddccffa6d7133a89bb50225ff74a",
        "6d8565b59d19fc1debfa2339ae584c9f521cd03cbd52033013faa83f1ca0a15c",
    ),
    "shisan_rpd6_74": (
        (334, 0, 108, 172, 2, 69, 128, 256),
        "3e0eeb8a8a7af37e729fcc38b9a50c9c048b9f70587b35e1417b0b1269954d45",
        "ce5fd7d9c76ef0bf8f336a8d0a2acb3a13b9f85ed401b05ccbaa2dabe4aba131",
    ),
    "shisan_rpd6_75": (
        (861, 0, 100, 153, 0, 92, 128, 256),
        "d470fc97d05fc124f1211a86589e4f29ccebae539e7e70f278f515fca48025b7",
        "2660f595cb8b3b51dfb81b5964b889fd531dfec72699f6444d8cab3d7a41d1cc",
    ),
    "shisan_rpd6_76": (
        (326, 356, 102, 109, 26, 136, 128, 256),
        "50351c8347562e275614052dbf9ad0ad3248cd20ce9152aecbee9bb9d5ead2e3",
        "4e379f015598870d16e85d1e27038dbd593b78874323d27f50e22a7dff4d751c",
    ),
    "shisan_rpd6_77": (
        (430, 387, 101, 105, 21, 138, 128, 256),
        "34c635dfb86aefcda4d9e31d9ddb32ad8640714b0dc59dde42a01c03b817f212",
        "fda64196fc297055b0a9982dea73d0d6b861eb2d2777bc54162a1803aa570680",
    ),
    "shisan_rpd6_78": (
        (0, 373, 104, 107, 6, 136, 128, 256),
        "a63b44cc7ead955ab547a5a11bbb1853eb05fa7fedfa349831a8c1cfad2f9816",
        "eefcd4f14cbef63d533f7b54539d7b75103a1b8d92a1a1d6574389206874ae66",
    ),
    "shisan_rpd6_79": (
        (654, 169, 101, 109, 0, 135, 128, 256),
        "76ffc1b30f38f8c1eaa07c51c9f27015346dcba6ea8b7ae2bc2e842c94a97601",
        "b84a4922ad5c2c0689f922ce1a7ac32e015e4781e2ce2d1ebc096e62495a8b52",
    ),
    "shisan_rpd6_80": (
        (444, 0, 103, 200, 25, 45, 128, 256),
        "df2a8e95e1c015c887f7555f576a27ea8a62f0697c73db0071d16587affa885f",
        "b607d2d733a06d1cb58d26c50950b72610232200bfd770b32334fdd4b1d0cac2",
    ),
    "shisan_rpd6_81": (
        (0, 0, 110, 200, 18, 44, 128, 256),
        "a6335280636e96e800989203cd093c8d8ebab34e4ea03088d25e5769158f5ed8",
        "42d1da1b20f019adf6bfb26d836faf4a75641f4872c96cfdbb7dee1de3ead153",
    ),
    "shisan_rpd6_82": (
        (112, 193, 107, 199, 0, 44, 128, 256),
        "2c96fb17574cdeaad1e537d1f4219facb1d113995474b50f5dc1b85faf2ec34f",
        "4b8db1ba136636644df8455bdea8d2cf7a02469e40adeccc1d86f70206a3d0be",
    ),
    "shisan_rpd6_83": (
        (441, 202, 102, 183, 0, 62, 128, 256),
        "51dfbd0a02a48d67e2c90fb88d11100b57e360c38bb8eae130083d6ec6116c81",
        "0cfdea49b38d0dd718f205691b0da22e60b1012cd52bbd3e12793676ae6fe979",
    ),
    "shisan_rpd6_84": (
        (224, 175, 107, 163, 3, 92, 128, 256),
        "e83946b6075adc2ed6e04b45c45eeb161fe0417c4c944a809d73f5a7defb2ef3",
        "5b4f4e1003e7ff9ecac8746dd33e9b767cadc305913e8eaf2cb1b1163011d6b9",
    ),
    "shisan_rpd6_85": (
        (549, 0, 103, 181, 0, 75, 128, 256),
        "9d121236b8fb61582e7f8b1544f2059d0da77c799f55e15dfe557f5f311aebca",
        "4d070a935e518b7f32cadbc75dd87486404c098d68ba78982e3396fbb92f0b5b",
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
