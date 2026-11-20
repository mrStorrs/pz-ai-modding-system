"""Exact original Constown crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "pineville_roofs_02_6": (
        (780, 448, 107, 124, 16, 120, 128, 256),
        "bfe05e1bdfa211a05e23832d909ab4b99efb2e710e6fc465473e58664c8a2129",
        "d838fd01a7fda3e19f26a3939b1b6ca40c65f10bf70810b556080094c31ef66e",
    ),
    "pineville_signs_03_20": (
        (559, 507, 62, 150, 10, 44, 128, 256),
        "f3b355d744f37d7c4afe01e10cc99893f263c5fedc69c76378e6c6f9a2dc2c67",
        "26449ac6f8e333ff4be0232023582d9784664a5548f95a9619c307922bb66e61",
    ),
    "pineville_signs_03_21": (
        (0, 759, 63, 181, 8, 45, 128, 256),
        "9a3751c28b5a88f4f447b015db87232817fa4d6f3b1cfdf9f6b18b596d5d6181",
        "3cd89bc45f56113113c4a8f53e50fee2c743e1f5ef7f42a3ee87cd068f25b3cc",
    ),
    "pineville_signs_03_22": (
        (196, 823, 62, 152, 7, 46, 128, 256),
        "781c0a439f1091beb0e2cf3843d81fd4da6a2a6ffbd9939d7d30cdea194cd985",
        "d35b21ab83c85521bc379e7006ab103a2727645ae64a62406c8271e026873537",
    ),
    "pineville_signs_03_23": (
        (428, 130, 66, 176, 5, 54, 128, 256),
        "eee3e379ed385efaa9665699abf45966b8e4b95239f041947373c569cbdbabd8",
        "a5e1dca7c56ba86c78adf2c619f1b27dc43c29dcb0bedd3f6406b2ef17652ef4",
    ),
    "pineville_signs_04_24": (
        (262, 750, 62, 219, 8, 34, 128, 256),
        "820d9bc16bb7bf3b37e2e90121b6d08fa70de4f7941fcaf7ffd8292415809c99",
        "175b450f13dcbcedf40e2c81ec1e77a74e9fd74661b8ade8de782c86e71fcb65",
    ),
    "pineville_signs_04_25": (
        (75, 130, 70, 205, 6, 35, 128, 256),
        "7524f32ac85ec264650e999d25e83d7c001a969bc478c170f0a13b238220e287",
        "fe8ef46192d07aeda4656d72d411406522b9ce0ef96ffa26318a5affc735b7c3",
    ),
    "pineville_tiles_01_10": (
        (386, 246, 114, 91, 14, 5, 128, 256),
        "eef4ed86a3ac1647b104fc09392d6a2b3225558f16d1f8593af7c7e3d7f8d099",
        "5ab2ac2b1f7ff2b373d39803590d236022b1dbdaa07df3a9a615c4998396b29e",
    ),
    "pineville_tiles_01_11": (
        (504, 0, 112, 251, 0, 5, 128, 256),
        "5e9e60e004be4c10597b9897f94cd4a59cbee5f2412ebb64345054394325d5f6",
        "c079435c79ba0d05e5bb7ddd7555fa6b1fd1d6e585efd24d3701c2f5e5eb0f2b",
    ),
    "pineville_tiles_01_8": (
        (129, 413, 114, 92, 14, 4, 128, 256),
        "62a4e1933d7dff4f0cf3eec8034456d8cb88e5a823c9bfad1a0cc6bcb74ae855",
        "ec50a37b003b54f4371490e205c71b76f69be049c33f4148a92bc2c7a4548b66",
    ),
    "pineville_tiles_01_9": (
        (618, 0, 112, 92, 0, 4, 128, 256),
        "8cf47b1bacdcc77ce79217d4173215f64c7ae1c968c3697fe4e32335b9184ba3",
        "d1922187db87c2adfff1384bcb314db57ac5570966ab4dac8c809222ded03c1d",
    ),
    "pineville_tiles_03_10": (
        (520, 101, 127, 251, 1, 0, 128, 256),
        "512886ebd554bbb824b339253d1794f58013b4688a7202a0c86d0758384e58ee",
        "e7ce566da5bba43c5281d6030d0b6a600d3458cc9c7abeb3d73db70c0f047cbb",
    ),
    "pineville_tiles_03_11": (
        (0, 0, 128, 251, 0, 0, 128, 256),
        "b162d1506288427f4a0e626bbb0eba033b13f52d499f1991ff4077c6e68148b7",
        "88ae7dce98cf36c81f375588b96c63650b38eb613c6be650b1b28647c31d7609",
    ),
    "pineville_tiles_03_13": (
        (260, 0, 128, 251, 0, 0, 128, 256),
        "08c0fc4778aee16218a4f37286e10fe52177fed6716fa9975506f2fe4dc9b3d8",
        "86857b5c9820097bc18321d2e89ede4a40e6bd9a0d34635150fe589239372823",
    ),
    "pineville_tiles_03_19": (
        (260, 366, 128, 99, 0, 0, 128, 256),
        "6174b05b71f04cb150e886bf4f9206eac79f6463730d09678cccc05f153c509b",
        "95514068ad829f413063c65b0f7177d41e541723916c01d0c945bb5fb6809e91",
    ),
    "pineville_tiles_03_21": (
        (390, 101, 128, 99, 0, 0, 128, 256),
        "11d1c27bb8b0f9c358510e8c7fb632f1555a2685e8baaaa550b782a20a37e869",
        "907b1367be4e5087de51ee143475493e2a1434bb937a38b129c5ac5daf2a686b",
    ),
    "pineville_tiles_03_22": (
        (650, 0, 127, 99, 0, 0, 128, 256),
        "de614e4cb8ef46c9a511c12a11842b9932ac951b575e5638bc8b608f9673cbea",
        "8c535cfd0a6b7154c17fb6f426fc606489b59bb3fdcad82dee40895513370ae4",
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
