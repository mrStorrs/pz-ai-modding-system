"""Exact original melos_tiles_for_miles_pack crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "melos_tiles_gardencenter_02_59": (
        (950, 829, 29, 108, 9, 41, 128, 256),
        "37f27dd48f6f9f89db0b4357eb692dad113d8938a6ab22f46d875767c9c06347",
        "ce7d718b8a4a22268e1e6afe58a3b13a46cfff794eb5a88bf9cedac88bb99951",
    ),
    "melos_tiles_gardencenter_02_62": (
        (770, 883, 31, 131, 86, 37, 128, 256),
        "fa4ad22bdde91423f4042ff28a0bfce0dac7d337f718b6f235540ff83031eddc",
        "7d18dac8fadbbd911a804bd79630783792fd9b8f42c0185f2af18a0809b7a908",
    ),
    "melos_tiles_random_props_02_72": (
        (421, 949, 43, 54, 13, 47, 128, 256),
        "b2b244c0e460e416ca16ae4e295691c6e9d5a2a92559e798f3ca9ce72bc9b092",
        "96f3911c35713158ccb7ac67a3916b194427c2b201593fa8159ed17adc445ad5",
    ),
    "melos_tiles_random_props_02_73": (
        (545, 920, 43, 54, 68, 47, 128, 256),
        "bad90348bcbcf9cddb3f7bf4be70a035a4af89f8f1dface5ae85738cc55fb5c9",
        "84b11c0940cca1e3d85b816f619a040b7fad210ad86a7685a08d0b66699ab55e",
    ),
    "melos_tiles_random_props_02_74": (
        (869, 676, 38, 62, 66, 51, 128, 256),
        "32291847f186d8ad96d2d6ce3e6d5709dce9312cc801b3639e855fc2a6b452da",
        "73192b5cf9e95b0c699b6f8ed28dd1298cb03098d49b3d8020b8d9379282a08b",
    ),
    "melos_tiles_random_props_02_75": (
        (563, 489, 57, 256, 2, 0, 128, 256),
        "946901ddd8937fe16cfc8b35c4599e429e4e78d85529acd18357dbed4cc5f309",
        "8a00c687368e75791329eb32bd9cf416aed2dd06ea4819a2b34ceb4bd61d6d93",
    ),
    "melos_tiles_wall_deco_01_58": (
        (327, 0, 62, 132, 3, 23, 128, 256),
        "47ac69876ce720462f94162a7adac16fbd0a6b90c2c44e33e6cc053a0e3b54ae",
        "eca7c84a2519a6564b4411afa4f21d00876b7b906b974207e6299bdbfe6140ef",
    ),
    "melos_tiles_wall_deco_01_59": (
        (391, 0, 62, 132, 61, 23, 128, 256),
        "21aae67bcf0bc6e692655019e45b7c9ae6014eb8f24883960da2b4164c54827c",
        "21175d91205d460fd99d1e408414b00dc27e52187cba00d117bff5f47ab4519e",
    ),
    "melos_tiles_walls_detailing_04_0": (
        (965, 459, 53, 49, 8, 20, 128, 256),
        "ee1ba272b2231e27fcde9d88022d13d0b25442cabc302dd99cd90197804f1e3d",
        "3c120f85a3a337cd7782ea484ef096732b8b41503dbf991a545f175cab784649",
    ),
    "melos_tiles_walls_detailing_04_3": (
        (508, 936, 53, 49, 65, 20, 128, 256),
        "ac653d4259d4e73c1819ff5a462d7a9f65645ce7ac6c4abd41ed3919c9a173fe",
        "6b83c395134706c527a2586c5f2e34e0d44816e992162e6da063691cd51b8d6f",
    ),
    "melos_tiles_walls_en_newburbs_add_03_118": (
        (800, 914, 29, 75, 22, 145, 128, 256),
        "bb1bf0cfb69cf2a22ee3867a97a4f482527a875a326d942b7ddadc32ada228a5",
        "b5c425363be050686ddc2f0e4df8c0657327d088a99ff2257895253eae3c0ce5",
    ),
    "melos_tiles_walls_en_newburbs_add_03_119": (
        (766, 914, 32, 71, 71, 148, 128, 256),
        "f1c9d9a7a662ea058ce32f93242bd6d2bd6081064571b9b8bcecf3dfcc0b763d",
        "ddbbd5c423989620608275d093576243cd79ca7cf13c7640419670020694aead",
    ),
    "melos_tiles_walls_en_newburbs_add_03_92": (
        (68, 429, 36, 62, 18, 24, 128, 256),
        "1910bd9df72f2831b86ffd2f2630eb1a4220a564a7c96223728b65cdeab8907b",
        "3f0dfbc78ae747c2e8fa048d128818540f4f5e0659ce65d68dd5808b2524d8c7",
    ),
    "melos_tiles_walls_en_newburbs_add_03_93": (
        (204, 497, 36, 62, 72, 24, 128, 256),
        "d8fb7d12b301e0f51cc850983bccf0e47bbe30735540ebde7a01d7398adefc41",
        "d7e814d2a0b7e094008289e88c75bb91cca8a2b0a276baad2735a90a09459764",
    ),
    "melos_tiles_walls_vanilla_add_05_118": (
        (956, 940, 29, 75, 22, 145, 128, 256),
        "e6827c2a4447086ddfc9a480afdaa4d5237356cdbb0875ae08dd158810faf663",
        "b5c425363be050686ddc2f0e4df8c0657327d088a99ff2257895253eae3c0ce5",
    ),
    "melos_tiles_walls_vanilla_add_05_119": (
        (922, 940, 32, 71, 71, 148, 128, 256),
        "b0f9d21975868990fdad896dea1c6b73d250f01d717085af14cb2fbadac72188",
        "ddbbd5c423989620608275d093576243cd79ca7cf13c7640419670020694aead",
    ),
    "melos_tiles_walls_vanilla_add_05_92": (
        (813, 952, 36, 62, 18, 24, 128, 256),
        "1910bd9df72f2831b86ffd2f2630eb1a4220a564a7c96223728b65cdeab8907b",
        "3f0dfbc78ae747c2e8fa048d128818540f4f5e0659ce65d68dd5808b2524d8c7",
    ),
    "melos_tiles_walls_vanilla_add_05_93": (
        (948, 861, 36, 62, 72, 24, 128, 256),
        "4d786f4204723f9524803460a1506abd2dae14e9923fea83612858287870aeec",
        "d7e814d2a0b7e094008289e88c75bb91cca8a2b0a276baad2735a90a09459764",
    ),
    "melos_tiles_walls_vanilla_add_09_102": (
        (879, 918, 32, 86, 22, 130, 128, 256),
        "0860ae447c2855d0c113fc90c6f8a732866868d14b0b1c8fb87040058300b842",
        "573d3dbcb5911a553a81288a0c54730c7f53d66cf121d7f7a079d758d3d31b92",
    ),
    "melos_tiles_walls_vanilla_add_09_103": (
        (913, 918, 32, 86, 72, 130, 128, 256),
        "1f8c2404eadf5e578a28cdf7fcbfcdd5316799c3285b43dbed4ceacd179c0593",
        "e2e877550b288b88d580b9a5276169abd6bebf79ebe29e87f1afac693f7b6071",
    ),
    "melos_tiles_walls_vanilla_add_09_110": (
        (946, 948, 40, 71, 23, 152, 128, 256),
        "789f6febaef3fc344abe054c31314fa5078e39132a67df129d63decd6a49899a",
        "91938df0282be4b694b9f297f8ae9f6176cdc5d0ebde038b27a154ff82d1c494",
    ),
    "melos_tiles_walls_vanilla_add_09_111": (
        (812, 910, 43, 62, 65, 161, 128, 256),
        "e388a66204e1de9081e7768eefb4bf08e1b5696d8e0cf0517689ddb57e4aab1a",
        "a9dbf0878d8a954dec80f2bda9c09ae2ca377e6ee638cd689c6b4d9e45bac640",
    ),
    "melos_tiles_walls_vanilla_add_09_92": (
        (136, 465, 36, 62, 18, 24, 128, 256),
        "1910bd9df72f2831b86ffd2f2630eb1a4220a564a7c96223728b65cdeab8907b",
        "3f0dfbc78ae747c2e8fa048d128818540f4f5e0659ce65d68dd5808b2524d8c7",
    ),
    "melos_tiles_walls_vanilla_add_09_93": (
        (812, 954, 36, 62, 72, 24, 128, 256),
        "4d786f4204723f9524803460a1506abd2dae14e9923fea83612858287870aeec",
        "d7e814d2a0b7e094008289e88c75bb91cca8a2b0a276baad2735a90a09459764",
    ),
    "melos_tiles_windows_03_0": (
        (196, 903, 47, 112, 9, 45, 128, 256),
        "f04c0f8ceedd4399a488558325e98c948bc2fd4a60be466429fd481187007cad",
        "35a7b06f1b94ecba0e53ba0acfabb95f7193108c5bc7f3239808d4f546d12a70",
    ),
    "melos_tiles_windows_03_1": (
        (343, 903, 47, 112, 70, 45, 128, 256),
        "d16e9f6e2d1dc86d2f138a7b2932578964fbc7cc8a624783611cf87f7295183d",
        "dfc3736511127a061844c7f8663d5f1d0c0da7e4873e88b931eb01f541d7df8d",
    ),
    "melos_tiles_windows_03_8": (
        (538, 639, 47, 147, 10, 44, 128, 256),
        "cd5540720615489681350823ab9325b0c4413e749514752f54c964d92d795c61",
        "4dccd29f130a399580183775c5832256659add012f7f0dba818ad9a5dd1efc70",
    ),
    "melos_tiles_windows_03_9": (
        (636, 639, 47, 147, 69, 44, 128, 256),
        "89c1fe9dd11722e715682acffc5c27c14b318c101c3f0250ccd14f6f59f41731",
        "59c0eccc7bb3367a59015583e4f471e3e15df7ca5759734ee1c609805f5b1350",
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
