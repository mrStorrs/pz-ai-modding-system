"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd2_103": (
        (115, 395, 110, 99, 0, 146, 128, 256),
        "35c4ed349d09723f77818179ba1fa44357a51937385db74fad41b2236c7a82c5",
        "6d0212e94355960bdc7544ca26f84e869fb54b16a223c6f5ac3e6bc19d0fe7b2",
    ),
    "shisan_rpd2_116": (
        (248, 0, 116, 116, 12, 134, 128, 256),
        "1c92f45173dfeed28c9c36a147844918528e355f883873638d31798e04f4c014",
        "46b744e083cbe75ea4b6a3e2203b5905737e0830037398751ad1f8e2e39eac20",
    ),
    "shisan_rpd2_117": (
        (366, 0, 115, 118, 0, 132, 128, 256),
        "b0ab90a5bfe758f920eacc847616b2216f1444c18110cb0aedd5f6df30987fb1",
        "489192805343db92bf976be8c2404f08c7548ab7914abd059dc4d70d15f5fb93",
    ),
    "shisan_rpd2_118": (
        (0, 53, 116, 117, 0, 139, 128, 256),
        "21d7dad472460c525c7ff8a24adfeaf147b8dddf6b328ae8d3a1b5078e515cd2",
        "be948eb4b14748ab1abd4561a0b838eaf670315eb4fdf86f78a1e4ab42311b03",
    ),
    "shisan_rpd2_119": (
        (248, 118, 115, 116, 13, 140, 128, 256),
        "9579dcf6258bb1e295aa555c985a12e418f9066045e1eb855895372f810dab04",
        "b415f13821988868dca062c8d198bcc9151cb653e5580878d453c3fcbd446ccd",
    ),
    "shisan_rpd2_83": (
        (589, 0, 103, 95, 24, 148, 128, 256),
        "e9bce97e52b3f3d5239093ef4d0c38e13ddca803143b950f44a5cd103bd6b26d",
        "b9949cf9679845dd2022d617b17fd381cd985f85361645f42b5ef7eb158743e6",
    ),
    "shisan_rpd2_84": (
        (483, 0, 104, 108, 0, 147, 128, 256),
        "e274fe1dd052c05cdbf4feb41216d963efd42257690390bbc5130a05f88ebfbc",
        "cb7407b6679c758dabf69d6d323e6bc44eab8ca453f32c1704f64fa6e1e9be53",
    ),
    "shisan_rpd2_96": (
        (880, 0, 83, 182, 22, 66, 128, 256),
        "11f1888d1b485a06d688429a267c0d000fb31840cd04d94f92c53d0727d366ac",
        "f7985de7300f04cda3c34d1257c85fde557e001cfd956e00c1997bc0003af617",
    ),
    "shisan_rpd2_97": (
        (482, 221, 90, 181, 14, 67, 128, 256),
        "9ba97dda25f0f036a536e29d595fb89fcc2fef6570b095f4c54ebd18c22816ae",
        "7f0544e936d55645a486a3bec9644b5963ffa5e9b0a24de52edf3283e8d6d164",
    ),
    "shisan_rpd6_92": (
        (643, 307, 104, 84, 23, 160, 128, 256),
        "803583718d6f3ef4843ca277cbaa3373175e692b931eda869c146cfffea44377",
        "1ade6bc28911ac49cc673efa9b3982a43e74d185851f10a46682b2acf71200b9",
    ),
    "shisan_rpd6_93": (
        (390, 882, 81, 102, 12, 153, 128, 256),
        "5ddf4dc12ba9b14a1b20c8f9119e6c9a8b41ae3fa38b106b1326c87db7fd039d",
        "d8dce2c375420c38c9cc5d667d3854d037e970208c5f143f7e3d0735821597be",
    ),
    "shisan_rpd6_94": (
        (103, 813, 97, 117, 22, 126, 128, 256),
        "f2615d0e4aaedce1ab4ddebedc5e5b8f1262fb37d7eee6924f291fabd9ad868a",
        "097835561fa347983b300ffa3a566cb09c292168e93082c7ea2c08d2c7f8773b",
    ),
    "shisan_rpd6_95": (
        (605, 752, 80, 105, 10, 145, 128, 256),
        "82d13dd59cd6ee3e7bf9ecccfbd6227fc7499c97a9f62ab0e8b991d08c8b7b87",
        "79698cbb44a38c3897a28c7ab32d417747c37e371599872faf58cc3605129626",
    ),
    "shisan_rpd7_109": (
        (910, 684, 58, 159, 17, 93, 128, 256),
        "cdd4859fbf9b94bc47e8999ba3a477da9026f40607329492469df707c7181210",
        "7863380d452ea1b67d0a427fcd57c449828ea9c3ebb5b519112c1c5cefecdfb4",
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
