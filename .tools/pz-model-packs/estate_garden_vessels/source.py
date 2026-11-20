"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_decoration01_36": (
        (512, 0, 122, 225, 6, 0, 128, 256),
        "73938fe968367546e73ce74182ef9346dbdadd53e7de768028d2b4026c2cf143",
        "b7c2ddf395fa6a6dd680020bd7b008fadb94867a3e09ee8ac292b78b26e853e9",
    ),
    "robin_decoration01_37": (
        (480, 810, 77, 204, 3, 22, 128, 256),
        "67eee1911a7e846e277e55cc03d961f79e76967c91909ce7192ea4bacfc70f94",
        "077523d25a774ae06a22e019073726f3c6bdd2ea863ed51a592dad6b95101e11",
    ),
    "robin_decoration01_38": (
        (645, 626, 77, 204, 46, 22, 128, 256),
        "299a72ea07aa2acccc605330cf3ef70a0ab8c8646fb83e7198fc8ff13f4084d0",
        "952d927287a7eb6e147c38476d961cedfc3c06cceb5fbbd190671b0397e26683",
    ),
    "robin_decoration01_39": (
        (724, 753, 69, 225, 59, 0, 128, 256),
        "757a27b99d115fb0b261a1b343f9050222cecf79aa623306f34c7befc90ea112",
        "1b6993f6fb752b17b7abefe0f059a3a038ebb691da15679deecffc4123aa139b",
    ),
    "robin_furniture_light01_12": (
        (0, 701, 105, 196, 5, 50, 128, 256),
        "6a4c68b1774dde57ffd091eb6ec511defbb3a8a45a3c0e8e5e9709458548b982",
        "aae77c17e02f4d77e15a9e7ce2efe5bf7165952439f0b559609853d750d25322",
    ),
    "robin_furniture_light01_14": (
        (218, 575, 105, 196, 16, 50, 128, 256),
        "1d0adb37f524a55017ae80aeb1f92f868c26b7966df9347412cb90dbdfb9651a",
        "7893e75a5e3c2d56d9222fd87be98d487317b625a39e9d8e37b73084e15a5af5",
    ),
    "robin_garden01_0": (
        (495, 0, 110, 153, 6, 97, 128, 256),
        "122eed5f75b4907decbc33dad10557c9489f2361e376a044cf3c6457854060b3",
        "326b4e78c3bc134c07e87043733f4e61cae89cb15b7a1a88e2ab212fb83c51be",
    ),
    "robin_garden01_2": (
        (830, 0, 100, 148, 6, 103, 128, 256),
        "bb5537d4a55af60f30c3ec3c9e1ceac9a1fba46f4f723a49e90de9d89235b54e",
        "03bbf1891ec3513df5ba06007c690aabac41fa7c165d22d8a6291f9d92444d02",
    ),
    "robin_garden01_4": (
        (476, 341, 100, 148, 20, 103, 128, 256),
        "83897140a4cbe92b53c0928c6d45c83fe253be39360d9940e712569136831615",
        "cc3541558aa21b13cb97e7c11e107c40857773bc8a35b8f5bbeba3caec19b8c6",
    ),
    "robin_garden01_40": (
        (549, 508, 84, 126, 13, 119, 128, 256),
        "b7c0961e90d813a1a806806ecc386e6a680a39b6674826bfdc70d1bf544805ac",
        "4a1bff2d5dcb21b269c0f090b36a8b82941114cb618e26fc230a361d666455a9",
    ),
    "robin_garden01_41": (
        (717, 473, 79, 96, 26, 153, 128, 256),
        "71d33ac221ad1ecf25b672d2a8a3fcfc4d4f65391d0ddb12f5b00ea337964ff4",
        "4a1bff2d5dcb21b269c0f090b36a8b82941114cb618e26fc230a361d666455a9",
    ),
    "robin_garden01_42": (
        (975, 659, 47, 87, 9, 150, 128, 256),
        "a515a2c1d298e12b194994d4490176e453b51f6ce218381adcb2fc0a5b02fb57",
        "bc837ca9963ffd4366b1de3fb541528a3785f5478443e797a572f217571cd37e",
    ),
    "robin_garden01_43": (
        (974, 748, 47, 87, 38, 139, 128, 256),
        "bbe9c9f347ef3b1d5f455722a6b749e69e1329c6f95e902c5ff9884996e77e46",
        "ef06d230c685927e8470d7ede8f2b8990d0dea7bde3623f0ddfeb93b69b3f4bd",
    ),
    "robin_garden01_44": (
        (867, 883, 47, 87, 70, 150, 128, 256),
        "36f1bcd60043f47e15c4336f95e011b8e9852b5767ba01c003e8b0f0f8adc1c7",
        "31929556734dbccb341a28e4877e06869d2ea770f24ff1a0ecb76d5939a1183b",
    ),
    "robin_garden01_45": (
        (916, 862, 47, 87, 39, 164, 128, 256),
        "50709acc100db97ff4af58b377ca259e28f7f17d1fe9aa5588d1686a165a762a",
        "9340f1c47df5c21847d8c0a640babc4b415a97b3315b321d1ebf2e6a002f501a",
    ),
    "robin_garden01_46": (
        (830, 150, 98, 187, 25, 55, 128, 256),
        "a8c92aa1b3a66d69fd7dfb85625439cb16190824a869cd0c42d2ab8bf39b6309",
        "4a1bff2d5dcb21b269c0f090b36a8b82941114cb618e26fc230a361d666455a9",
    ),
    "robin_garden01_47": (
        (0, 415, 96, 171, 27, 64, 128, 256),
        "ce69dd2ee7d19df79fda121e2fa1607b790ba1f6248e641edf92481e28bbc41e",
        "4a1bff2d5dcb21b269c0f090b36a8b82941114cb618e26fc230a361d666455a9",
    ),
    "robin_garden01_6": (
        (607, 0, 110, 153, 10, 97, 128, 256),
        "588d272a444dc6e9d75613315fe3276663888f33e489ee9c15983b7005944728",
        "7630b32aa1fbf350df91e8b979e45f1b9ca295f27c7045bb501cbc9d71b99af8",
    ),
    "robin_garden02_0": (
        (0, 437, 105, 60, 12, 183, 128, 256),
        "da4f3d537a9d532a2479db1a2f144fea7a2cceefdbc9eacdfd13f3f8b2b81ba4",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_1": (
        (353, 332, 105, 106, 14, 137, 128, 256),
        "f58b10344d6e7ff354e3e803154c3298ff8519753a9c6f1c6daba76438e4b947",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_10": (
        (687, 82, 92, 99, 16, 139, 128, 256),
        "c84c8571d94d386cdab2665b100bd52321020e11114153fe893786b3df705a59",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_11": (
        (963, 116, 58, 27, 29, 203, 128, 256),
        "d1567eee762fd2888fb01fbdaa4a0311b0ca770a994ff693123404ff2487d892",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_12": (
        (214, 440, 100, 61, 9, 191, 128, 256),
        "18f21dd46fead51e1dd887d5cd3ab7e88417fd7fc83767f99ea91eb67eebe48d",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_13": (
        (488, 733, 68, 27, 39, 202, 128, 256),
        "8f509d210c6eaf38b963680400ec8c84cdb10653d6954c4ecb01746a0c9df0f3",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_14": (
        (326, 650, 74, 29, 27, 206, 128, 256),
        "af12ddeec314a85272fa95ccbcb2776dc56c3e2e8ecb9275b7e5e2da8561eac5",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_15": (
        (963, 240, 53, 50, 33, 195, 128, 256),
        "cc4a2ce7dcc15bbd53409962b67429ae9a486aea23a77cd3611ea8eef81531c8",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_16": (
        (638, 354, 31, 43, 51, 202, 128, 256),
        "f4e678be1c01576c2bff6b7ff7a35dd7a589f8bb7861abd02929b4b9e9c8a1d6",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_17": (
        (231, 879, 69, 19, 25, 209, 128, 256),
        "fba0c96c26bc34b3d638c08644945e0aecbc16cd0ef5c8f1a9c8ca2222776a97",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_18": (
        (638, 486, 69, 32, 26, 214, 128, 256),
        "e97ad1325b91e92d8c68a0964047bec2c9b904e97473e00957c7ac8f28a769c7",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_19": (
        (963, 92, 59, 22, 23, 204, 128, 256),
        "69403be6ffd9e487b0fbbd4e9f47e3acdcd8fac082c0b425da254e1f52e0dbe9",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_2": (
        (584, 166, 94, 39, 11, 208, 128, 256),
        "6ffc956a2fef8023571b41e7f1f7ec525e76e0f1fea309b1afbd065c519eed31",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_20": (
        (709, 486, 51, 26, 32, 205, 128, 256),
        "e46eacfdbae78f5066c41560499d33afc81361f642bf80234e308adbb0aa29e6",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_21": (
        (414, 440, 35, 43, 47, 201, 128, 256),
        "751c2c048dd6f349085e26ba35ae2f6e53f4665983704269d46a748f3fb75ce9",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_22": (
        (550, 370, 86, 124, 16, 119, 128, 256),
        "db3fd2ce43f07633a0be778d418a3d792693df24311025e6f04858bc6fba4e28",
        "4a1bff2d5dcb21b269c0f090b36a8b82941114cb618e26fc230a361d666455a9",
    ),
    "robin_garden02_3": (
        (248, 650, 76, 44, 33, 201, 128, 256),
        "4c84a9781fc768e5332591398afb4d95994c81e1612adfbf9e5af3db8bd760c1",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_32": (
        (372, 111, 113, 138, 6, 108, 128, 256),
        "baacd4ee5da8e173abfb14b04d8f521ef68764ff69d1a202283363c089baf594",
        "4a1bff2d5dcb21b269c0f090b36a8b82941114cb618e26fc230a361d666455a9",
    ),
    "robin_garden02_33": (
        (231, 900, 68, 103, 30, 143, 128, 256),
        "4e33314847ca82a4effe8a44578b9f0230c6b03ce3954c43d738129cf3d71012",
        "4a1bff2d5dcb21b269c0f090b36a8b82941114cb618e26fc230a361d666455a9",
    ),
    "robin_garden02_4": (
        (584, 207, 88, 145, 18, 111, 128, 256),
        "38e65196cd232da4542d28d4586c0d7a0b2f1a78fb3c82bb427cbb9ab013d4d5",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_5": (
        (470, 251, 94, 56, 22, 192, 128, 256),
        "61df720e2f941a2207d46b874c2278c8d5c55e0562e61c38a84aa4e11f968467",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_6": (
        (324, 790, 69, 39, 30, 198, 128, 256),
        "87a3fef3fb53db8159239eca42cb0df64eb5383566e6f3921597ee16049dcf6f",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_7": (
        (707, 636, 66, 30, 46, 202, 128, 256),
        "1a0542d2821faa6764532c9d184fdb1fdb4d33a7b0f8a6d3d747e46abfb31e5e",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_8": (
        (687, 0, 95, 80, 18, 170, 128, 256),
        "ddf4652ad440849629241884d8666db4e7224b4d8951f1f2c9cac6bf6081f23c",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_garden02_9": (
        (638, 438, 86, 46, 27, 196, 128, 256),
        "cca1de85b41c16d0dd140631777aa2fd88189635e00084e4f4c5b9377acc5df1",
        "e3f4971859bfd2615dd43744843ddb80c12e559a724052c54928abaa11249078",
    ),
    "robin_light_21": (
        (168, 736, 75, 132, 3, 10, 128, 256),
        "6296023aac17fa58c31623d942e9837bc3d4bff41e4a6ba148debf70c04dcbed",
        "f4b825de349d5b107fbad5f01637f80c37ca4d415f15236dfaf267923dde65e4",
    ),
    "robin_light_24": (
        (316, 440, 96, 56, 20, 188, 128, 256),
        "340f4cd29f6d43622b9f6beb7c9ea005c4204baf70bc533e90a67d68afba6583",
        "9d502d1018b7f9457ca7cbd581087fb594b3d5ba94ecff502aca46cf7830ba0f",
    ),
    "robin_light_25": (
        (470, 309, 92, 59, 18, 188, 128, 256),
        "991228d3dca600c2ba1fa0e20e0a925a4daa7cfd2c3fd7df075fd42c53015e9e",
        "9d502d1018b7f9457ca7cbd581087fb594b3d5ba94ecff502aca46cf7830ba0f",
    ),
    "robin_light_26": (
        (107, 440, 105, 48, 11, 188, 128, 256),
        "684f84dee99390c3ada2c7035794fa3a3292d81764e7462f522c887979ba5154",
        "9d502d1018b7f9457ca7cbd581087fb594b3d5ba94ecff502aca46cf7830ba0f",
    ),
    "robin_light_27": (
        (590, 115, 95, 49, 13, 188, 128, 256),
        "3edd4e3f8c1adbca9b8fdeee690ec8caf8b959ae3a2da3b6bb88429e2bb5f7f8",
        "9d502d1018b7f9457ca7cbd581087fb594b3d5ba94ecff502aca46cf7830ba0f",
    ),
    "robin_light_32": (
        (902, 781, 51, 116, 73, 33, 128, 256),
        "432edb0c04a1bed378e9c3a9b1425628f98b4a60e64c3c7c683ffa994b2b3133",
        "d9d7a91ea8eef7aa22e52160dd8da0a2a6847e61b79ddcd8b78ba057cdc02e5f",
    ),
    "robin_light_33": (
        (776, 620, 64, 134, 60, 16, 128, 256),
        "5b922ff004982b2a4f57db18d8f822a5fd09a92fbe070b4a6ac42b0afd6cabf1",
        "cd58e4ade9c2d873b50d06d95b1bb9dc55b4a00a11435a8cdc4b3cbedb5732b1",
    ),
    "robin_light_34": (
        (630, 789, 64, 97, 60, 53, 128, 256),
        "7449fc32c55c5ab0fab7734df5124ac6549fbe5d8966fce9166a21b999eee79b",
        "f784fff0a4a26e7b53f1d459e9b453f30c73a5e8f5fb31c7628e6285300f7a8f",
    ),
    "robin_light_35": (
        (964, 743, 51, 100, 60, 40, 128, 256),
        "69ee7d5dd56e2c1cf9cd008b9c6ee7af56def7ee56bd7f2ef8918a24f6d36ef0",
        "7ac41b794aa1b69672011fb9b05612b3dd9a3d957ddd1f4e484b7a789bb94711",
    ),
    "robin_light_36": (
        (842, 715, 63, 40, 7, 9, 128, 256),
        "98bbcc2b7aa4e3df36ce84967cf62791161830312c058979a54f7b9cf05119d0",
        "502b8165dda226bd42578c1d17cabcd21eae52e8e1940eb7553261dd1894d559",
    ),
    "robin_light_37": (
        (773, 792, 63, 40, 56, 9, 128, 256),
        "dbdba9d309c7335b265a2a606562a3bd05734d35dcc92d44a127012fdbe04133",
        "10230391b510c212a3f22c25a95e930ebce4762a60abd26f3b7d385f6accc094",
    ),
    "robin_light_38": (
        (597, 974, 61, 40, 7, 9, 128, 256),
        "160d3baacd4d9416bf3725216c3bd81c4ba301561cf508dd9031418f9b165dd9",
        "ac53823f970c4438a7bd41bc5927552767fe509e8e2bc76f37bd70ae90e1857a",
    ),
    "robin_light_39": (
        (663, 897, 61, 40, 58, 10, 128, 256),
        "cfb0d6cf09d4a0d937d6d37aaa3158e5b12bfbb03c372b6b73d3074e6bb4256e",
        "79adef9d63d25ad8c49a99e0e03ddf9376f9d70499dc00d37c689062e8fe1bb8",
    ),
    "robin_light_4": (
        (696, 838, 63, 57, 60, 16, 128, 256),
        "43d9b79951c122652557245159c70fbc10f70b33bbd545244fc079b80413ccfc",
        "840284734ae17b46531fe520e96f4a2e15f8d179890a24e842c705cd25a5229b",
    ),
    "robin_light_46": (
        (910, 499, 43, 84, 12, 43, 128, 256),
        "acb9672395291fe82a87bc5314c8ff4ce2ac53b553585b36c31e5a11454ef21e",
        "1d19d9a85749170e3407a62f14f26f945c97c51686d5bd0eeec08c8224283364",
    ),
    "robin_light_5": (
        (0, 995, 69, 26, 59, 29, 128, 256),
        "55b9e831dbdc08c49f5396ac19b99c9f9360cf3a241904b826d5d9e350188a3d",
        "840284734ae17b46531fe520e96f4a2e15f8d179890a24e842c705cd25a5229b",
    ),
    "robin_light_6": (
        (529, 994, 64, 26, 0, 29, 128, 256),
        "f73f38032c7eb9df4c57f1d72b210c85dc58f4b00f0baf39abce0100865f4ff3",
        "102e5ee776df749a4d2e055d35f3eba64a536126a5d3439d5678b1c5a846e57e",
    ),
    "robin_light_7": (
        (531, 889, 64, 54, 0, 19, 128, 256),
        "d3ea639159967d8ed9d99e1e61f6d488bc30e75e282d801e8ae26eed012c0e19",
        "102e5ee776df749a4d2e055d35f3eba64a536126a5d3439d5678b1c5a846e57e",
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
