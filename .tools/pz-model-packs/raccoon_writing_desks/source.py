"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd5_104": (
        (0, 243, 124, 147, 4, 103, 128, 256),
        "f7ced9778af9e18bad4c1072fb10cae6ed2c656bf996109d1c577ae0e7372273",
        "5ea757daeca5db9839a8f879788b025e02be6fc027685557f1518fbf39f66afa",
    ),
    "shisan_rpd5_105": (
        (387, 0, 122, 151, 6, 105, 128, 256),
        "0a3240ff8c6b636f4efb78b9fd96f97d97e2b5f2b83a7e086ee642f0752f33c6",
        "a408d5187504db94d1f062741132240b4d1821bd8c925f3e6bfa4152cef50dbe",
    ),
    "shisan_rpd5_106": (
        (126, 273, 121, 152, 0, 104, 128, 256),
        "bff73b2cc62f5e9f619725860709545fd0daa94dac4101a5dea585504302e848",
        "be86f8eb6cb345beb17d7313e5f9d7bf877beb59b3d36ff586ec28b0f496c75d",
    ),
    "shisan_rpd5_107": (
        (130, 0, 127, 147, 1, 102, 128, 256),
        "386e2ec8547c851af2c5fd2c71021aefb72ab0693bd7888b0fdc8bbbf314c8ef",
        "bbf3849b9dd6f63e2ec7ed20ec15f9aa84c9549d14ee99e013a0fab2c32cb524",
    ),
    "shisan_rpd5_108": (
        (130, 149, 123, 122, 4, 134, 128, 256),
        "b5da232ea91bae1c2a0416f781daf75279da351332169c8ce9e8e5b365e5e34e",
        "2a08df29f6075761bb211875f19cc643e168dac3d0cc8bcebb8514327f2a5058",
    ),
    "shisan_rpd5_109": (
        (502, 188, 112, 127, 16, 129, 128, 256),
        "f3132df90575f8d53b89652abc4592bc3d1458d569bfe1bd72526fbba7d94ced",
        "22ecb486d6db91df411314e69b802dec00a0737816899e7e182ac4e50f3b2d84",
    ),
    "shisan_rpd7_0": (
        (647, 159, 114, 146, 3, 110, 128, 256),
        "eb04f480a5cefa034349f1ac77c888f0a9f994a1c8d5a6f05ece2fb4b9d616fc",
        "af166fabe68683666ccee32aabf03735dbaf2e9db2287254c33e2485ce6309fe",
    ),
    "shisan_rpd7_1": (
        (260, 0, 128, 177, 0, 79, 128, 256),
        "6e4752b93147bbadcc12f773bb65e2525268b0db85d9329b23f9cc5f6ed3a9d0",
        "ddb8c6d878fe91e5cb2238df3e77a34b57cca2b499e8be240f61475739f9aa55",
    ),
    "shisan_rpd7_2": (
        (519, 0, 126, 178, 2, 78, 128, 256),
        "d04562edb871b17c7fb17225d09616c5b323659628081268b86ecc148fd0795f",
        "cf54120cf10a2859a446ce2734af57ef38c5610ff0950acd548f8fe2858cd96e",
    ),
    "shisan_rpd7_3": (
        (0, 351, 128, 153, 0, 102, 128, 256),
        "823668a5340538818c0e313dd4e2950ac2657108a66a06cd4316f33a387c2fe1",
        "ecb885169cf67bc6e441d3d11926cd5b3efd859971a28324b3842e5e3415afe7",
    ),
    "shisan_rpd7_4": (
        (519, 180, 122, 155, 6, 100, 128, 256),
        "4c022a475f394f810d3dee16103583e9620ace45db9db6d20c82fff7ab461264",
        "b05fa50a4ab5544b5d00fdb33d747f893020db7f0a070b59a5d3521b8f9f493f",
    ),
    "shisan_rpd7_5": (
        (260, 179, 128, 153, 0, 103, 128, 256),
        "dc81e819a58eeea68c2426df9136de6cec0bbcd6dabc8d0a272f046afa69cfa1",
        "08fdf707b5a183ebe118564d7d59a020821e593b6d894d3314ec5517dd5779f4",
    ),
    "shisan_rpd7_6": (
        (647, 0, 124, 157, 4, 99, 128, 256),
        "77b7ceb6ab89e7533c8f547ab0ad8107e2ad8be1e81f6d92a4f0a60a7dd7aeb5",
        "f9e89d7ac6bd61488f958c80dbaee915c0e27d02107aad9f0b36399f5ad7c212",
    ),
    "shisan_rpd7_7": (
        (517, 337, 114, 146, 14, 110, 128, 256),
        "90b69655f931e98d677177c382b59e61cb683fa66c110af10e1532746b271fe9",
        "c44008a37e222729129ad3c7fad357bed62b20d9928eff58366eefd4b775a880",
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
