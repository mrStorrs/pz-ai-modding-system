"""Exact original melos_tiles_for_miles_pack crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "melos_tiles_gardencenter_01_32": (
        (517, 0, 125, 57, 3, 182, 128, 256),
        "402eb075fae139da4640be3537aa57fb5d11f21bf64ad1bec63a73d2f98deae2",
        "ac2c800d4cce6196f81faaa240ebb3aafd22147ab8357eaef872b5b184b305aa",
    ),
    "melos_tiles_gardencenter_01_33": (
        (260, 135, 128, 61, 0, 177, 128, 256),
        "88a889b5979c5282814d0fef6af09fdc91ca865c676cb131a8b65d185afd0f08",
        "ca22f8c5324ff02f4810f7d50323b7efd33aa74024e7f3cdbd76afd14e9253cf",
    ),
    "melos_tiles_gardencenter_01_34": (
        (385, 392, 115, 98, 0, 137, 128, 256),
        "4ea96e9658463cee8dd39c40a2761d506fbd9e6d8dfe5ac7d3a07482ec6cab2c",
        "23636f691d2118377412ed7156af0e865866d09dc21caf81abdc8b97acac36f9",
    ),
    "melos_tiles_gardencenter_01_35": (
        (859, 278, 101, 57, 17, 177, 128, 256),
        "aed93f83fb3d4f886f76d9f8fa04f4bb91f47699632c4b592b310541212e3222",
        "10ec4ef66607f14305830912daac13bef2dd395e104095927b3a8172d36bf2b2",
    ),
    "melos_tiles_gardencenter_01_40": (
        (90, 512, 88, 59, 19, 177, 128, 256),
        "d079861028718f367ee2d69e4caa79e39542e9739024e3de99fe350c197cf22c",
        "390cda7ab066d5a09e546f1134e3009d9c9337898d7e3cf99aeb3b4a48bc8278",
    ),
    "melos_tiles_gardencenter_01_41": (
        (643, 123, 117, 63, 0, 192, 128, 256),
        "1f32a7e2e3867f2274378ffbeda928ceb17b7f6fdeab3d8f089a4a4b1fb61817",
        "31ac973ce43388d20dc2d7c3523ab531a541c1de7d2d1a3758c6b3afe45dbda5",
    ),
    "melos_tiles_gardencenter_01_42": (
        (80, 942, 60, 45, 33, 190, 128, 256),
        "4a3139d1506c12979f79a921761c8e060c27c91414827cfd63f9dc01c4f23956",
        "99052fe24b393637a4dc96a32b002bb25346816075c3d9650245607fea3778c8",
    ),
    "melos_tiles_gardencenter_02_10": (
        (982, 153, 38, 114, 85, 118, 128, 256),
        "14895476b5a0a29e7f2f0e1683d748b93c69baf8bbd04e01ac6c9d766075981a",
        "d31ccdeb8a3a846a666bb41ea62c6324d8e048c05b9f04d96936b67eb05edba4",
    ),
    "melos_tiles_gardencenter_02_11": (
        (884, 780, 38, 114, 85, 118, 128, 256),
        "ecd7202cdaf069bdaaca82f71f52c23e7085e0e3eabfd85474e6d4bc5f587b71",
        "d48ca8627ea874a8b7869f6953d3d2f0252c3151947a972768b70b46f1b80a04",
    ),
    "melos_tiles_gardencenter_02_24": (
        (106, 799, 101, 85, 9, 162, 128, 256),
        "1e858b3961d25cf2eb80fa9a5df6e2011d529dbfa649d622947ddb9e2535388c",
        "2cf364b4990b1c628c1f6cc4c5fe75e0f9ca56ed9ccb08c652682a07b1a0be9d",
    ),
    "melos_tiles_gardencenter_02_25": (
        (105, 886, 99, 108, 11, 142, 128, 256),
        "207a237ee95aad98e31a9c29e493b499ad1a69836cda446a81a6999bf7982470",
        "fcc37c6264680cf683bd6eb4721898633177f316798d645447dc0fc26bc900c0",
    ),
    "melos_tiles_gardencenter_02_26": (
        (318, 760, 98, 85, 17, 163, 128, 256),
        "bfb8416deb2054af4bde4c4fcafb05ee485982772e8bd8e32f0545c1a599334a",
        "58ba2ebcb05877e63ddc6c0bdc2c9ec26b5ec379a6ab0fa908bb6f805a793db6",
    ),
    "melos_tiles_gardencenter_02_27": (
        (540, 542, 97, 248, 23, 0, 128, 256),
        "0711dd977ccc211260480f33b844956c82b62b5c81e451994e12a46d9655c144",
        "bc1edd621a9800acd5d5d7f95b1f532667867ab0a9a23c462f2e722019208b0c",
    ),
    "melos_tiles_gardencenter_02_6": (
        (267, 500, 78, 227, 50, 1, 128, 256),
        "f781ae45b1b01b915ddf6049beb5fe2d695b216f1a80129d171d7155e9223103",
        "32245e62618e9cfba3294fe178fab93251562179b4ba37f4def2024761cd0a0e",
    ),
    "melos_tiles_gardencenter_02_7": (
        (347, 705, 65, 108, 0, 145, 128, 256),
        "c333d7e13dec18a8290c72e05d389f2cc45e03195df71771de615cfc968f0748",
        "22ae5943f62f635ccd9b4ce11926b2ec08d2500c77546fa3384bde7ebed12d51",
    ),
    "melos_tiles_gardencenter_plants_01_0": (
        (961, 242, 51, 50, 15, 126, 128, 256),
        "abce5be9b73ed4aad3d945c7d33b93f25e8218ba41c29bcd39a9e5dce5e237f5",
        "5ebfd4718e0182a81767397e3cfb0485443c59e88319a02f33aeab2ba190e514",
    ),
    "melos_tiles_gardencenter_plants_01_1": (
        (951, 502, 51, 50, 60, 126, 128, 256),
        "1898ae5b05e040b89c0189abcdb8720a1f75ef46c9ff2ca530f28091504fe35b",
        "abf7523a57133992e8ed0fe343d8fccd7d62318c2b35c031e2e665ed1f21d3e1",
    ),
    "melos_tiles_gardencenter_plants_01_2": (
        (507, 968, 51, 50, 15, 166, 128, 256),
        "0548a7720122e14f152bb5c9db442894570d09bfb13907ae3df2f524f765eeaf",
        "a9d75584218e0e1f1239d456f667d8977dda57d628ed0a25c572860940f27d84",
    ),
    "melos_tiles_gardencenter_plants_01_20": (
        (684, 776, 73, 81, 5, 95, 128, 256),
        "16bb75c742ddbdb24f0cea7e78eaaeebe5d234625a88ba9a5aa27aa1b4240c39",
        "4d48fba93bc5d7fa8fdcd260780449fc287fd3091c2c85af29946cb5fa2f60a2",
    ),
    "melos_tiles_gardencenter_plants_01_21": (
        (684, 687, 78, 87, 48, 95, 128, 256),
        "38d59ebf2d4c61371aa59b396bbbab466a4da01c4b4c870796866f282124bbbb",
        "5d9eae88161b1069aad10fa3689c72dfa85dd8a8e5116906af6b10d22cca9416",
    ),
    "melos_tiles_gardencenter_plants_01_22": (
        (340, 940, 78, 81, 0, 135, 128, 256),
        "e96c202ed6427bb6a573b96bb81913535609536f8fd286a6df397a897a8e97b8",
        "ae199ff63e65a89ea2dda579f08ac2f2c64f71450b0678a507b98c108a5ee887",
    ),
    "melos_tiles_gardencenter_plants_01_23": (
        (593, 882, 73, 81, 48, 135, 128, 256),
        "8bf79fd1da668426fb8edb4a58eb6bea8ab2d7c91d644672e8ba71790472aebf",
        "53ca14a87caa0423ddf8a531c7ef3b349e0f5bba44aeebd6d66e60038c2c5433",
    ),
    "melos_tiles_gardencenter_plants_01_3": (
        (668, 942, 51, 50, 60, 166, 128, 256),
        "1898ae5b05e040b89c0189abcdb8720a1f75ef46c9ff2ca530f28091504fe35b",
        "d9c868906d24e0c18d8a4b1cbc6392d4a5825491b45a5ce791785e84841f7454",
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
