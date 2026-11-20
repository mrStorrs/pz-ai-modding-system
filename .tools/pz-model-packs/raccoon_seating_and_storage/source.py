"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd5_126": (
        (945, 0, 76, 120, 3, 112, 128, 256),
        "431615eea28357f981f53487229d0f615cfb8ccef0725b2e891ee90255b01de0",
        "02d358c34de7094c059c35f05f0a86be6c1ab4ffe3f1169613ec4ce7613afb0a",
    ),
    "shisan_rpd5_127": (
        (445, 508, 81, 114, 44, 138, 128, 256),
        "a91730f891434c1b0814d008eca84df4a6a799e2b5a3932982422cb65d7dae99",
        "59bea622104341d25e89474ac170e7b9060144cd1ab30576696b9dedfbf200ce",
    ),
    "shisan_rpd5_76": (
        (263, 784, 73, 105, 23, 136, 128, 256),
        "2f1ebcee1c9ce80f4b79f1f269d990476c0b9a54c75e246cf64cb4caf46deab6",
        "11e5e203114d0ff13784cd1996553a346b268a857cfef7c9bdf09f180f836254",
    ),
    "shisan_rpd6_108": (
        (884, 559, 78, 96, 24, 151, 128, 256),
        "e0fd26c3ef4ccb5d21cc495ff5c27f394e90b44856564bc438b674cd782b11ae",
        "6fd092d38dc59e36226a8b7eb89791bdd3b3e7a9ba058ef2e8e1fbd4add33288",
    ),
    "shisan_rpd6_109": (
        (687, 752, 80, 96, 25, 150, 128, 256),
        "3e52ba249b12f3bbb8014f4d1519de22b6e1abe6b2e66b2e035f0a436feaef7a",
        "5c0bb626babf08680707360ff2e7a947aa2d5d98a132a5f055fa8fcf68bf70bb",
    ),
    "shisan_rpd6_28": (
        (0, 482, 93, 166, 35, 79, 128, 256),
        "5b7649eea87c417acff4f79fec61fcb371b706cae40a4da7376c32fa9c02eef3",
        "16a06b633333fa2cb67b13e9848686c63da0547d0cc2b88a2145ea6ffee3bed7",
    ),
    "shisan_rpd6_29": (
        (846, 326, 94, 135, 18, 105, 128, 256),
        "39b4cafba183397a20e648577e0660a7bf7abf2ac14d1650eb38c0526c6a6fe5",
        "1799bc12410ae2c19026fd71f0aec39cb1d985f990f5fa9b5b5c915455af9e1a",
    ),
    "shisan_rpd6_30": (
        (95, 506, 93, 154, 14, 84, 128, 256),
        "b3cc66f63ef01e5bfca9026b8e633440829c42d87b23b595f2c5f9996afba165",
        "43cbc02a912c673ed703511e7be51b2e4b7b215fb52a1c6e81009e4a9af461a5",
    ),
    "shisan_rpd6_31": (
        (303, 473, 89, 140, 0, 104, 128, 256),
        "0f92be87b17411d297b4415685b5eaaeb59514fe97119afa485ee39fcd2e2fd5",
        "de838b7c194cb524aea112ba82551ec4d7dfc095cb67b734405b7ba474fe2594",
    ),
    "shisan_rpd6_40": (
        (903, 730, 63, 98, 47, 136, 128, 256),
        "2ce7f7beadf149c60321c7fc3dc3d1eb27ba2e7bb6a969436d8e1af37327dd7e",
        "6e317c44b1b10cf9a522f26aee3ee2c61cf9365a54090c094b90592520dc9edf",
    ),
    "shisan_rpd6_41": (
        (957, 155, 64, 98, 17, 135, 128, 256),
        "91ae810dde8e6d5d6a35012a1e77f9db8a8c0060643b93d2d6d5d095443275a0",
        "6ed5a3a4cfa2de6d572f10f9e5dff770fb97b18b8dfb92e443d4fbbd14c8db5d",
    ),
    "shisan_rpd6_42": (
        (0, 930, 62, 87, 17, 165, 128, 256),
        "1c43ce51cdbe95193fbba292541f66695b4290a1458e4e7185b934e4da75adbb",
        "9ac0ac6d8ec683c80b602849ff3a726d0bb2416a04f4478e30ccfe1c1c3a8882",
    ),
    "shisan_rpd6_43": (
        (725, 909, 62, 83, 45, 164, 128, 256),
        "6123d7a962fdc1ce152738dd473005feb04e5fc5f43478fd2f29a0b2cb9f2ba2",
        "31fdb22a45920e554d4e0617d5e4a10c551396bf3f708ae84a9e3f661047879b",
    ),
    "shisan_rpd7_40": (
        (90, 666, 80, 92, 26, 152, 128, 256),
        "4cd9ea80191271ddee5889581e9e854cf93fe4870fbee91a3aa113235af764d2",
        "3b567953741785eb5605003c7bfde300b486a012823d7f6c80b76f8398d8534e",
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
