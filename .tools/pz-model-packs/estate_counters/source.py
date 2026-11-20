"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_cooking01_0": (
        (130, 0, 127, 120, 0, 136, 128, 256),
        "3ba2b72f88f0490ef08705b4f4b8c635acf086e2ac7008261108965e1a262760",
        "132f9a6a1a247472477020089a5cee22331e423d81c4b503c77a7dd2b8c22fcb",
    ),
    "robin_cooking01_1": (
        (130, 122, 127, 120, 0, 136, 128, 256),
        "39cbf596933b6430e5e1803e6398d7f49ef2b99d4d325c2f027250ea21e66f3f",
        "9d42ba25b4f560008c3174d3292baca2629bbd7a7545cd34506eea814e732e71",
    ),
    "robin_cooking01_10": (
        (604, 123, 105, 131, 0, 124, 128, 256),
        "c9cb4d0f006cfc6dc2a5253d1b26285544e051fee5723aa2ded0a1f19cc660fa",
        "89b9b1596bc44cf3e331bb3d41aa666dce7f9b81080e615bb03ca4b81a82e62b",
    ),
    "robin_cooking01_11": (
        (487, 279, 105, 120, 1, 125, 128, 256),
        "8f36c5405388675dc46ee678bb096a71f4f3e51acf4245f44ec2fcc7e5e725fb",
        "b0438d6913ae0310c4b8e057ba3a5475c49ea16bdcfc94e28f6465f00ea6b141",
    ),
    "robin_cooking01_12": (
        (259, 121, 124, 121, 1, 125, 128, 256),
        "03f7fd7144a29af2a763f98763f54b20781595f67446765fa085feee3dff7f3c",
        "66420c259fef15b7005aadcf33af7cbe6e18a31cc104a29294dda6682317e408",
    ),
    "robin_cooking01_13": (
        (820, 0, 105, 120, 20, 125, 128, 256),
        "94528d3855f88fdd8c2c2bcab6609296f870623a88d7210c7db44adee16f4d2a",
        "a70edb24b49f7512aa87db5223b1e48d01c92d5f9612fe79288984c372c5c77f",
    ),
    "robin_cooking01_14": (
        (385, 133, 107, 130, 20, 125, 128, 256),
        "550f3ecfae7c5d1640155ad2290f4ca752c4b32a8724f9cba962a11b33708cf2",
        "67dc7e66b9049977d5ef9506d161851d0c18487f9e662221fdea06c3a4cae7f2",
    ),
    "robin_cooking01_15": (
        (710, 265, 104, 119, 23, 136, 128, 256),
        "fb1074350cd8cb0953406bd3e849558e451e4a4ab83f3b4cc9c27f2d1b232bbe",
        "45b322f8110b570e6be4e141a89aebe46acf87ea9e22734a00a5d3da15e7e052",
    ),
    "robin_cooking01_16": (
        (0, 145, 126, 143, 0, 112, 128, 256),
        "40930569d53401d55fac6c204c9e12361ee89286c503aa00fcc73c70517e4135",
        "d2e84c05ec9bbb84567f00abf2613a199e2bab1d5ab45afc26533e8c9f6eba5d",
    ),
    "robin_cooking01_17": (
        (0, 0, 128, 143, 0, 112, 128, 256),
        "e34e04c448fdd5890e0390e7351b9f368e2ee768fbfd6b03b568662e54d58c56",
        "2f545f77fd2a41fa1bbedc080298c3ee4946a1685014c140e46c295512e7505b",
    ),
    "robin_cooking01_18": (
        (604, 256, 104, 155, 0, 100, 128, 256),
        "d945110f6093a2f1cabcb66ed9c303eb63b7cbbb75cf601cc659b32771dae464",
        "4210e1f470fa355c6536b932475f525f8227637bf7f8c63debe543e76beb70e5",
    ),
    "robin_cooking01_19": (
        (0, 411, 103, 143, 1, 101, 128, 256),
        "3d6a8f26989647af32c101dcdc8775e02d5c076b9a1d813bbf39dcf97ad2383f",
        "4efce4734a665c28deefbcf78f9c7319a442ccfccf6e9011daa1177e8755fa06",
    ),
    "robin_cooking01_2": (
        (379, 265, 106, 131, 0, 125, 128, 256),
        "a5105235d0735464d0ac43798b1a01a7dc895f48012070cb73c2bcfd16784a70",
        "f437b7b92c955ab74cbdab3435a26bc4d4ee043cdf06e71ffd72e04ead061cde",
    ),
    "robin_cooking01_20": (
        (128, 244, 124, 145, 0, 101, 128, 256),
        "de51c1425c9ac5bb81804665f053c59ef0686d555a32dee3ca41f9584a2e4235",
        "a20ff4af2e2f223f0cdf81ebc673ba6bbae26d2d2a0610275e87217e749ded1b",
    ),
    "robin_cooking01_21": (
        (254, 367, 106, 143, 18, 101, 128, 256),
        "9e50b4ba530a52bd032d627689ad453071dc35a835e06c0c2a9bd1e6ca9175f0",
        "ac07656463a91c538f0e295131777f73576d7f1509b4b2140accfe279baef98e",
    ),
    "robin_cooking01_22": (
        (497, 123, 105, 154, 21, 101, 128, 256),
        "1d334143a7eaf2720034d3fe1516e167a50d0fd1a3b20cdcd8582152d15d77e3",
        "491e718503f34d2cce9ca429d313376ee3ba44fa53818e23bafb695c3a4a9518",
    ),
    "robin_cooking01_23": (
        (713, 0, 105, 143, 21, 112, 128, 256),
        "a062741ddacccbbc15779451b02c8fd965c14656d3c276070128c2f11ed47892",
        "c8cd12c3fa149b6256c067dd1bfaa86f56c7a37aa55e6ecae02d1d94e92a2ca6",
    ),
    "robin_cooking01_3": (
        (497, 0, 106, 121, 2, 125, 128, 256),
        "d91184691eababc0869f3f41ad2c8cd9e15f5ebd96ab1510e237d4ee4af98c13",
        "899b5bdceb39598a8a034756ed59f9e2d4c1b9f1d75bc6998b9dddb1cb42e01e",
    ),
    "robin_cooking01_4": (
        (254, 244, 123, 121, 2, 125, 128, 256),
        "3304f286280d1f99ac52bb5d42906224e9f9dc4b8c690cb5834aaebb41a90de2",
        "934ba23367b514b9e3bce00340c3c9f35a1e685340389d7ecccb06bd580ecabe",
    ),
    "robin_cooking01_40": (
        (259, 0, 126, 119, 1, 136, 128, 256),
        "8eace6ebcb8d598fde7a19cb310eb6e36e9c315fe212822fec5c10a01537b42a",
        "6406cad0486e474e1cb0f98b486cb824e737c783977e84d5e3f54218adf93501",
    ),
    "robin_cooking01_41": (
        (0, 119, 127, 119, 0, 136, 128, 256),
        "50f32d38892904511df19a153dc20f09235d4c0818772387fcf8395e14c56421",
        "277d1ed7d0ad7f0175889556655c6653020942e1d58a7e23e9b29e70e3abf9c6",
    ),
    "robin_cooking01_42": (
        (490, 367, 105, 131, 0, 124, 128, 256),
        "631422b79b3f6187aaec8da22ef8475484f289563907e5aa1514badbcdc747f8",
        "13b6a5734045dab3c61eb118a64bb6dfb465bb24f28e97921eb76043ed8f94ff",
    ),
    "robin_cooking01_43": (
        (749, 132, 105, 120, 1, 125, 128, 256),
        "dcda0a6472dacb8bd5f15d689057416bb17e3c2a36def636dc2afb88267364b0",
        "f30b415ffcf744cdaa0eab7986e7801ed14772628382376dcac01912433c9de0",
    ),
    "robin_cooking01_44": (
        (127, 309, 124, 121, 1, 125, 128, 256),
        "6304a10be8c1e9e2b51159efe960a8d241de217c3957c48952afa7d0f8e14f8e",
        "5277e925a6d853762a3838fb47987054812fa8aa18b8c68dc4c05008974522e4",
    ),
    "robin_cooking01_45": (
        (597, 367, 105, 120, 20, 125, 128, 256),
        "d580fb8d7e62f4439de0cad2df8e5425750fb9577966c6318e591a98be7cb97c",
        "ba23c40835f711391785ca00174eae445403b854a50ad56d5ac35c03df25acb9",
    ),
    "robin_cooking01_46": (
        (755, 0, 107, 130, 20, 125, 128, 256),
        "882ea862ed5cebaa675d817da2c72481daca10c5b41bd4b7e9ec15b554b39904",
        "fab34b763de3ba432db3417101bc663cd5e9edbb7f75d78baf2866fa7ee16152",
    ),
    "robin_cooking01_47": (
        (232, 469, 104, 119, 23, 136, 128, 256),
        "0a7226baa0e0739fb53bfddca46dcb3c768ec474d28244e2630144b5c1de3090",
        "f79ea959ed0274261ca59524938df0bbf90db4b71c366f7d1cb6e776517283c1",
    ),
    "robin_cooking01_48": (
        (856, 241, 104, 255, 0, 0, 128, 256),
        "3a0f0b8207c73d6fa4531923b1df04407add75c07c3daff92f431fc60fb4ceca",
        "9577a4308155b58d1beac6a6ae143d50f3c989df6c62c16979ea3a506d68b7f7",
    ),
    "robin_cooking01_49": (
        (0, 492, 104, 132, 1, 112, 128, 256),
        "e3293f8d7da24e6ba4074a86c5b2ac12038e93a9a2e551499042c342f67ecd3c",
        "a6db9cf3f0b662cd9a7af8251207094463ccc966adff237bcc9585dce7f68d77",
    ),
    "robin_cooking01_5": (
        (605, 0, 106, 121, 18, 125, 128, 256),
        "bd4590553b7eef9064a0351aaaab8b5946a65f9e2795d752bd821d095b00584a",
        "2caec38a804e07a571fe10512366620cbba5d81f156dd4dbcfc0aa49a499f4e9",
    ),
    "robin_cooking01_50": (
        (126, 432, 104, 132, 21, 112, 128, 256),
        "f0be0334af7c8b87c2fe6628d7cc628fee3fd16c84b2ae5d6579a8d4f25180a9",
        "b1c68885fabf47315cca5e9e5c0e4ccdafc0897339e8cfe0ab97ccc8f5945533",
    ),
    "robin_cooking01_51": (
        (0, 626, 104, 125, 22, 130, 128, 256),
        "72b08a1a666509191ba1d134909ff6bf2a3ce0fb39caf68ad6e2a80e3b553a74",
        "ad3eb48a3eef2d61b16350bf975feb5e64ebc41875e14dca83d40bcea96eef6a",
    ),
    "robin_cooking01_52": (
        (0, 753, 101, 100, 25, 0, 128, 256),
        "c596613c01a34b2ac6b2785800f3420fb883737a744d7a353c750d51e6f8f8a6",
        "42076c15ec085f6162123a3b5b2a719f48b14f433e640c5fd86d4b7cf5c35095",
    ),
    "robin_cooking01_53": (
        (106, 687, 101, 100, 0, 0, 128, 256),
        "5364ca765e79bb8959077864c739cb429f948c1960bbea46aa46a10f3b63fc45",
        "04db233449b83434be6a046d87d49685e20592bcb8fb7e6f9b1007c4d010a864",
    ),
    "robin_cooking01_54": (
        (855, 498, 75, 117, 10, 118, 128, 256),
        "b8811d1f7d058c83552339a33102d5ae7aba07260e66edc4fccf798b7d0109b2",
        "9feb93ad3efbe9081c8cf91c0aa61729fccae4b02ed7e7b0f68e0b98f69154e4",
    ),
    "robin_cooking01_55": (
        (932, 498, 75, 117, 41, 118, 128, 256),
        "b4bfd533b6665c2c24a997fde542d2811ece9b58fca1fadee62f77eaeed19248",
        "bc2012b101c7a3cd025750c14d89899aa6ef53dc0fdc6651070f9757f657071b",
    ),
    "robin_cooking01_6": (
        (388, 0, 107, 131, 20, 125, 128, 256),
        "6a1fa2d6d4e9b7d8d4b0811e1f07a7801eba68f0a983fcf663ee074092498dd2",
        "5cbeda69c435ed3d75f21c7e8979cd543be972c454c561fc97949b7b7bff892c",
    ),
    "robin_cooking01_7": (
        (0, 556, 103, 120, 24, 136, 128, 256),
        "a7f5d4dd22160b402c9914aaf57dc40c27d99c907cfd825fbb9984a5bd9d3a56",
        "995e02995c8a9542ad4755b30a988fa50572db3db867b299317c6024c2ebd1f6",
    ),
    "robin_cooking01_8": (
        (0, 290, 126, 119, 1, 136, 128, 256),
        "97d7a9758aeb0010334665ffd2402dc6d7fb4d95993e3db5333c6214fd8300b8",
        "60fd9c4e79a64cf052538bb29d37036f627763999d677dce97c9f1a2fefefd9b",
    ),
    "robin_cooking01_9": (
        (259, 0, 127, 119, 0, 136, 128, 256),
        "6cb2036d0b716adf695189eb94c11598193de3eb3f2d6aa920144641595d0909",
        "6f713cca903c776bea58eba024e8c3128a3b9cc752f9eafb3fb5c800b0879d9c",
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
