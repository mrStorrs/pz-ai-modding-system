"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd2_19": (
        (600, 0, 88, 199, 8, 22, 128, 256),
        "078bc93e2f4d17f0fcb9049a9d1526ff9d51d9423c47ff4a112a85f75fd32225",
        "b8c97afc30d4d24e1cbc3ae8ae53da2d80f02c00390b759384ec5969fe79276f",
    ),
    "shisan_rpd2_53": (
        (688, 130, 87, 172, 29, 28, 128, 256),
        "86e183b9909065bd95da7d694ee46d9f42738eb1a9b41ab9d1cbacf7bddcba7d",
        "9df11e992cdfbf8abd30ac772d21ca97c39b90632283c5ace90c46f9b39d2383",
    ),
    "shisan_rpd5_88": (
        (808, 640, 55, 215, 58, 21, 128, 256),
        "1b2666289aff35b8fd8e398d23d6c242c9265580c80cc33bee021e35199ce603",
        "06935ebfc81ef349d79d5cc436e5e2d3e101c0aea9dee0570c1c64fd83aa7593",
    ),
    "shisan_rpd5_89": (
        (181, 690, 84, 208, 10, 31, 128, 256),
        "014687306e9626cc6d919ff9a58f3ff576bd1837a013242e2391add27eae398e",
        "8161f1762157b838de8b1215434c40e99d8b05527a29e036ee3de39e274e64ce",
    ),
    "shisan_rpd_44": (
        (455, 218, 46, 98, 51, 134, 128, 256),
        "411e7da3624c4ef6ef971eeea401c32ac5acdebf93d8004a5c0d6e6228359f8d",
        "cc27cd99e7d398efde49a40f8bd57f81d8d57f690a7cba4c747a090fad848d94",
    ),
    "shisan_rpd_45": (
        (715, 887, 48, 98, 34, 132, 128, 256),
        "8a59055d30051609f58651a139b9b69519678031b83cacf66c849e3ca4d92a88",
        "c7679d33ed6e398b40324a1068cb05daa921c3691d82aa63c7368d33c6f8168d",
    ),
    "shisan_rpd_46": (
        (880, 356, 46, 98, 51, 134, 128, 256),
        "ee3ec421ed52ca5e7824643e18deac8a737e91600ca8581b50caf8d3a5cba9a0",
        "2aa6b5c68192967c8ab609e46f9bd617d05419bc0d72b8233410470afbccb265",
    ),
    "shisan_rpd_47": (
        (765, 887, 48, 98, 34, 132, 128, 256),
        "b6e5a5155741f37d342e085d3165cd70519ef5acd01841035dc7477616632f8b",
        "439942f32ffc8e641960c8d2671e6ab06d56a1472a183f5b118fca7cf1c81a4f",
    ),
    "shisan_rpd_58": (
        (815, 860, 46, 96, 1, 42, 128, 256),
        "4e07822512ceb74f5530b2175128c8ccd2dd2f3aadb64b705342a206e238595f",
        "20d4ded93855629a54c3f2efefd4e92241322c339f3fac89780ad83a7fd2b3fb",
    ),
    "shisan_rpd_59": (
        (937, 811, 46, 96, 45, 20, 128, 256),
        "f7bece3243f64cb3120daa5970a7e13b7e4cb20db672a814a2ff8d752f359af0",
        "01916bd5bf99f3e000c0853576fb433499cc3e8563fc30fe407db15451314a5b",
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
