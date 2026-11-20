"""Exact Constown artwork and source properties for the selected families."""

from hashlib import sha256

SOURCE = {
    "pineville_containers_12": (
        (97, 774, 93, 194, 0, 43, 128, 256),
        "45a20ce3c81cbdfe43a811d067b68f17a7225675a9bce5acd730bc0a004b02eb",
        "9c92a8d022dfee5c16b6cfa3cdf1bb23f7f5bae2275977290952c3cf5bda09bb",
    ),
    "pineville_containers_13": (
        (206, 480, 94, 194, 33, 43, 128, 256),
        "1726b5c1d018fb7510964dc6d2936788761d53f65bfd94bdb1a561de086ba046",
        "af2d65e315251b4b3a53765db156a584ebc86a2b823707152aa519abcc3db353",
    ),
    "pineville_containers_14": (
        (97, 589, 95, 183, 33, 71, 128, 256),
        "c2e23c2a951527c4d4e12c5c6618c7007362cb22185ccc8710b8b5ece53d564d",
        "7f1b22ddeef00599be3ca8cc3b69563ad958d49e036a87a90c9ae9ecb259787d",
    ),
    "pineville_containers_15": (
        (289, 676, 93, 184, 0, 71, 128, 256),
        "d82b8782ba24ad780bbfd57e03d8ebe02a29264d027c18be58db77d063679f43",
        "8f03d5211ae662478dab8fe500d45149ec0ee891c6d0ea30d80ede5df35cd1cc",
    ),
    "pineville_containers_16": (
        (328, 288, 104, 190, 18, 55, 128, 256),
        "7ea221acdf30c16608637754cad83b5c56da2ef5a6330286a66e681932dcf6b5",
        "7647c82102c1bb21ad6eac1e1315833383f15d4823f3efb2b5ac9d6be655b4c8",
    ),
    "pineville_containers_17": (
        (476, 0, 104, 190, 4, 56, 128, 256),
        "40b58521ac5be57ac3d5f35d86766509401162cc22b1d519f9fb3aacaea90638",
        "bf3d2bf4bdc9b7bc619f0b2d17c3e64564d49886c78dd8681b77e6a50a3e9d46",
    ),
    "pineville_containers_18": (
        (900, 0, 104, 189, 1, 64, 128, 256),
        "af8328dab4428bde09efb396beb32bd6ae60ade6b6b23aeb2867bff93db01acd",
        "240d0150ae6ded972b38f81b64b9dd00d81fb60b913d2457ec77880f035aaa05",
    ),
    "pineville_containers_19": (
        (113, 206, 107, 189, 21, 65, 128, 256),
        "2a30a6e5901075b550a2bf55bfe0e92ef5e4b4309a82d90a866c697f81d92b81",
        "b683f2f41a0b22eacfc9cfee4e5c5c166f779d81092967d97cf1467afe30d33c",
    ),
    "pineville_containers_20": (
        (194, 676, 93, 194, 0, 43, 128, 256),
        "46b96c8c9dfb4c741519f1b3fe0dae3aad5e3916aaa321614300b1d43d448394",
        "d99fa1432b22731fb99a31dca50ace027d53dc9e832d6555583d19e549888b02",
    ),
    "pineville_containers_21": (
        (0, 775, 94, 194, 33, 43, 128, 256),
        "d3d54f3849be576b9b510b325e7c273c8104ed1d3c0eeafcacfb28bc145f95d8",
        "896bab01a288a4dce7ff2691ef5a711f4d9b7897e5b299a3b0e5e6faf9e84dec",
    ),
    "pineville_containers_22": (
        (109, 397, 95, 184, 33, 71, 128, 256),
        "c083a19d40dc13ed75cded96b98ffa8390033d2c44288b4f40d05022b3c45c1a",
        "23f1333778fcb96f20fd255ddfe656577957e84280ea0ce748665710ecf6fabb",
    ),
    "pineville_containers_23": (
        (493, 504, 93, 184, 0, 71, 128, 256),
        "7384fb037dce0e91a348235105ea425b73c9540ceff0e11bdd7246120caa7822",
        "4c3af80b2668ac8f039e092ca829e194b3872d3deb1b04217e45e970f6e6c755",
    ),
    "pineville_containers_32": (
        (434, 384, 104, 118, 3, 125, 128, 256),
        "e5f4640be83c84961d17f57fd35038bb91487d313755453b5d25959f3ac9a348",
        "c088d07d8ce4bedeca4cf890f61a4ed16925b306c4c2019cd9eef64f9cafe292",
    ),
    "pineville_containers_33": (
        (256, 0, 108, 117, 19, 126, 128, 256),
        "34f41072e57d68e1cbbcc8af5dc1031c4fdec3612767f878fe11c01a9030986e",
        "c805594c1d3c3f27b9c67dcdc2d2b4b6ee9e4e5f740db7247cd7a303f804651f",
    ),
    "pineville_containers_34": (
        (540, 384, 104, 118, 22, 136, 128, 256),
        "77002a6bd8a52db949a0061e4f50c15d65b1e84013af7c35fb88c1f18d1e6c74",
        "6bf7f225ee91782e5ef44f7f234b2b56d3a6226816d8b2da978d7f00232103d8",
    ),
    "pineville_containers_35": (
        (366, 0, 108, 117, 2, 135, 128, 256),
        "d03edec43349436669a7667591ca8a8f6310823c820486fbebb18eaaea058cc0",
        "75076eab14f2a2bb2c600085d0f2b72e591d292afcd0ad604ecb7d53ee8ff3f7",
    ),
    "pineville_containers_36": (
        (761, 506, 75, 117, 18, 130, 128, 256),
        "cf0782c9e7a87e8b4c71d02468bbed7199ad7ad4b1cc7148edb3e6dc16b9df52",
        "fb47db7c66d80532977ab728aeb334de6d85f356d3968b5da13456947bb9a377",
    ),
    "pineville_containers_37": (
        (681, 570, 78, 116, 32, 130, 128, 256),
        "88270b259c75c35cdfdd7c340a8b4e8be46debcde63eace5fd45143118cf1fbb",
        "5f8b940ae5ccbefade8f22809b79a9a88a7e692763558e04855f7888a040ca47",
    ),
    "pineville_containers_38": (
        (893, 423, 75, 117, 30, 120, 128, 256),
        "effb2e223270701eb0732af1489eeeda2f76441f7c11f7c06b4eda498e01ed33",
        "22fa32a32b4f5ae045689f0b428c34b8e83b007c74fc9bfa12808b9b9a818977",
    ),
    "pineville_containers_39": (
        (192, 872, 80, 117, 18, 120, 128, 256),
        "9cbed96a5744f74e9c9406ad7601d6be9dad18517101fe4a066e043e3bc99b0a",
        "28dab53476aaa8a62f1ca742ddef9bc492aadcbfda2b2f64d26216147e7db7dc",
    ),
    "pineville_containers_4": (
        (398, 504, 93, 194, 0, 44, 128, 256),
        "7c4318aba72b585d697c46905b226cdaa68b746201bc281c4af2f7ef1048d450",
        "d521fc03e003bedad3bfbc9ada150996cb6b861d880c4ac2e37b0b89f71e80f3",
    ),
    "pineville_containers_40": (
        (256, 119, 105, 167, 21, 77, 128, 256),
        "ed115b8b100aba552dd7326cd62b8e06e6dd599f608533dbb2df289f75ba442d",
        "3dbebdc5b73beef14568a924b11946119478a10aabb79c4641df692a4ff09edd",
    ),
    "pineville_containers_41": (
        (788, 192, 103, 155, 22, 89, 128, 256),
        "0b2d630b51062811dec0b2df5aadc94d73d7ad4b55a1b99f0809aef20086fe4b",
        "5f396421d45ee63047a819d055f4b87025541ba8981ec9c6a1a22e70cb094715",
    ),
    "pineville_containers_42": (
        (0, 0, 127, 153, 1, 91, 128, 256),
        "27171200307eb54223d7a115c4b4ad18bd59634c2d74890aeeb1fe353d457e39",
        "8979167536bca8a54d976c934ad4d706f50bffddebf86d11db8a8e844798b3dc",
    ),
    "pineville_containers_43": (
        (363, 119, 105, 167, 0, 77, 128, 256),
        "3387a120881213a58385b7919b77e5fc5795494ed49ff7776ec92cd202013545",
        "c673707636e4d6ac509e3987df3a05a27e75018bad93cb03c71d56df02223a41",
    ),
    "pineville_containers_44": (
        (0, 421, 102, 166, 1, 87, 128, 256),
        "f025711b6ac565497fdf6f042bfe7d8cb3492766e517b5b63770d4e7142bd5cc",
        "e3e2ecfbea572f24975559a787b4f44ffc3664932a8b5f621076ebac60e457c7",
    ),
    "pineville_containers_45": (
        (893, 192, 103, 155, 4, 98, 128, 256),
        "3efb9bd6cd78839305a169cafe500531af7873f5e238a94f4e25860a97c3e3f4",
        "12f0453b68f20f2c8a68de2fff7d9693ca880c93efd35d896c55fac05ad16315",
    ),
    "pineville_containers_46": (
        (788, 349, 103, 155, 21, 100, 128, 256),
        "4bcd20df06f90e554b7a7f4b344b153c5dfa6765a1b6d994198869082c91e64a",
        "2179ac4188168a3ae783b50edbe2e665df9d73ec7277e78c5aed4eae46e86ca2",
    ),
    "pineville_containers_47": (
        (0, 207, 104, 166, 23, 88, 128, 256),
        "cb57a2c7bc21e8afa643ee562617a8783cd75febd4345df7a7068b4a588b8720",
        "c178dc57c70e6ef30218105eee41aa86be54a7a8dbbed711a6da1da4f92ae652",
    ),
    "pineville_containers_5": (
        (302, 480, 94, 194, 33, 44, 128, 256),
        "243b954fe7ab33670b9778a4368a4eb94ffe9ac0e2d10f08c317dafc5b08b1f4",
        "722d20a7b2f718a95bb84578875e318c69a303bede0bbba81974337a81bb5545",
    ),
    "pineville_containers_6": (
        (0, 589, 95, 184, 33, 72, 128, 256),
        "d02e6fea6448b69a5832cb6f8a7ca1a390e407a39ead7c89429ec88a8168c910",
        "eca307868f29ba11d1845f3d4bdccb3c5c82e42249a500d8752f6d7866da61b5",
    ),
    "pineville_containers_7": (
        (646, 384, 93, 184, 0, 72, 128, 256),
        "e1c952c1dfd344cc97ecc3415ba06d3fd2390b047e06033dec2ab1c80b1593de",
        "773e84f7412b8148f2adb7a928fb8d0e7f44f41299559676b4c473683e28b3ea",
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
