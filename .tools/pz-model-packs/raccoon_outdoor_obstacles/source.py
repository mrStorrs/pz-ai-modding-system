"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd7_116": (
        (90, 832, 70, 119, 0, 137, 128, 256),
        "e390a71f42afcb7ec2b9b587b293f1c1bd399155df98b5e0fc0f7c8780e72d0e",
        "3f166d27754ecf4bb8fd9d7c1e7a012688cc2a3df8c4e19b99d89ac730f5e21e",
    ),
    "shisan_rpd7_117": (
        (502, 272, 106, 116, 0, 140, 128, 256),
        "9119b929c5f8b3e4bfe95c1417f05f9c5f19f4415bfddce9377cd6ba7609dcb3",
        "338323cfbc02e2dc4475ac7d4cc380c9a951ffb7c5b425cd93127b8a69959a90",
    ),
    "shisan_rpd7_118": (
        (616, 160, 106, 115, 22, 141, 128, 256),
        "42e290bf05b4b5876d2afa2fa118fb56fd56412bf1caf634b8c5d777306b7977",
        "010f2449678b88a0a8fa0c1dcf98dfa8f3347149d2b78d9a920b47e89913569d",
    ),
    "shisan_rpd7_119": (
        (101, 597, 97, 130, 31, 126, 128, 256),
        "402067dccd8b674af8aca9ef7bc6fd27758a0487c0bbb9b2b0187bd2bb1e1d54",
        "1513db4a143582f549099923db277bf04560af8976dee50803ea37903d2ad67c",
    ),
    "shisan_wasteland_0": (
        (887, 0, 75, 138, 35, 104, 128, 256),
        "fe4960ebedf45223d46c173892e6561b7ac648a129a8f2b3b35197d65d48419f",
        "71ea9f5424a8ffbec530e95c79f6342145a71cf1d5f384020918ec7c286fafad",
    ),
    "shisan_wasteland_1": (
        (373, 228, 105, 157, 23, 78, 128, 256),
        "4392ccdcff840b5f95a2d4a519853140f5b1591435a6c087bb50dfe572c0a500",
        "5db375677ad5303c62f4df40bd89978e8e7687b4c4cb641a60ca3a7d58b2bec8",
    ),
    "shisan_wasteland_10": (
        (512, 0, 96, 148, 2, 89, 128, 256),
        "1e6a9dabe487e00e783bba91be358d28e216eac78249a86dc325192691310470",
        "8f430b6073692d1289fc96efd1a581954f00aa5095f060a91d1cae30bd8171cc",
    ),
    "shisan_wasteland_11": (
        (715, 433, 72, 187, 34, 55, 128, 256),
        "52546fd7260a326113805183b5662c51b9b01dfcb31a01bd52e6d868a8ea6cbd",
        "c04acdc93de7a5332d5999ff86d8fa6fbf0f06ea26838fecd2aab30be257711a",
    ),
    "shisan_wasteland_112": (
        (431, 277, 39, 65, 65, 21, 128, 256),
        "01ca438ae2313dacc83d18ecd707f4b92849235a856d7b8f06c9970c26aa739c",
        "76fed37c9e88ace4e827230d4b3eb6bb204527869963be3ff85dade6418c0b17",
    ),
    "shisan_wasteland_113": (
        (431, 344, 39, 65, 25, 21, 128, 256),
        "097333607794d400efd0803eab65835b297f101e5afd00c5050f1166f65eab1a",
        "2bf7822f9203fa600679431d95b04beb5a065b85b3cd19f923e98704b8d730ad",
    ),
    "shisan_wasteland_114": (
        (222, 357, 40, 75, 25, 42, 128, 256),
        "6866bb91c98242739a6853aa42a16e238d54e9cd5fe61e64d23aec0dcbdfd497",
        "ca518a2bbc22d81a96c5121c95f0141a9f7a18966a2138115d3030bc6c989918",
    ),
    "shisan_wasteland_115": (
        (264, 357, 39, 76, 63, 42, 128, 256),
        "1356d6667e206988b28f2af3253600d517167f9665aae64605f2b72c0dbb532b",
        "072c05a42c635eebce526e5af06872a4835e098d6d2f2573d9faa83d6e41f4a9",
    ),
    "shisan_wasteland_118": (
        (259, 62, 112, 148, 12, 103, 128, 256),
        "41d0896f8be890969f48ec3919ed6a010793679ddeb2c8b3afad2de3cf8ef697",
        "131b9dab7c8cef549d472cb620f8ded6dc3b7a99bd7ddc19e95d8694ef2f47a8",
    ),
    "shisan_wasteland_119": (
        (374, 0, 111, 149, 6, 101, 128, 256),
        "51f71fe5f519dc581ebbb71c4a8da5085aaa8dc86dc41db357deab4176747ab9",
        "5c702950f86d23d6606114b5811726e4e2f76c7936a912d03cc503ddc40af34f",
    ),
    "shisan_wasteland_2": (
        (256, 228, 115, 147, 0, 88, 128, 256),
        "690a70bacbc04d657958f8adacd13a34817cba1d39df8143ab6d640e72bf2ff0",
        "9d59db17f67100e9d2e671ea64d0866b5a1864e7679856d7a749daa5dcfc212b",
    ),
    "shisan_wasteland_24": (
        (844, 719, 60, 181, 24, 52, 128, 256),
        "58c525cd677ae8cd2d2090307b87c0e609d49fb59254602167f9c5b88dd0e00f",
        "dc5c58a108d8f76b66eb8584d12ae0ab90948f260a80f605af4c8be01df58a74",
    ),
    "shisan_wasteland_25": (
        (782, 719, 60, 207, 20, 18, 128, 256),
        "6d919f09c108714b6a615561dff6a07a8bd6352b7dca8547c591e010d1f033f9",
        "c93f26326e12b684b339b13a1ce66117693c880931ceed4793f9e5ed3d8b3028",
    ),
    "shisan_wasteland_26": (
        (399, 571, 82, 209, 16, 24, 128, 256),
        "f49b973a603fd308b9b0f73eb257f34eff746379c97b1f0ac0cb532176aad3be",
        "1256240085e3a7caf3520741f1603677a29d8fc9c91d8279936ed4bcba708a89",
    ),
    "shisan_wasteland_27": (
        (485, 419, 79, 177, 34, 36, 128, 256),
        "98a576ed58234c3f25f4ec730afddd57708b9ffffea4898bb79e0432c74638ad",
        "85eb991a928460f0d9a8b22c3df737ce60cdc2b797d00c7dd7b3b1f321c3eb27",
    ),
    "shisan_wasteland_28": (
        (719, 233, 94, 198, 0, 41, 128, 256),
        "92036719938979941c3b72e9a04d0f244bde6f0a2153b817fd685d987fd319b9",
        "d3fc10005206e169dd021f7b962ac18b1780f6e7de56e53a4be1387cee82d39e",
    ),
    "shisan_wasteland_29": (
        (925, 462, 62, 202, 26, 36, 128, 256),
        "8e1e9db1a9a5eb115c5b41553c365add2da26a9e60f58970c692eb2a6823b579",
        "3150f3893f0982f631a23145e87ab236b6114192172e7e85a9f7546870c782cb",
    ),
    "shisan_wasteland_3": (
        (256, 377, 90, 126, 30, 120, 128, 256),
        "936128b94b1c90e51f735ef18dcb5d1223ea74762c7fa85ee9b439b2691d908a",
        "5448d23e902ca1109250c79bac0ad644c27baaf06c6f2271d84ff531713111a1",
    ),
    "shisan_wasteland_30": (
        (857, 520, 63, 191, 22, 45, 128, 256),
        "282bf2a45d23d95fb0f87df82118eca0d658611613055469caf6ba23f09de2e8",
        "eeeec9ad89bb26a75913937c423f63ac1c56b8b62659803ba75ed6b004ab5f81",
    ),
    "shisan_wasteland_31": (
        (669, 378, 38, 95, 20, 137, 128, 256),
        "251e5bab64111a22bd471ed524f82a8ec6573cd3f9fca1ab5321fd7ddc4a6215",
        "2e3e8b1e8db6374310e44e19a1d4c9aa0e0a0bec34b924637aa80c64d6d6dbbe",
    ),
    "shisan_wasteland_4": (
        (610, 0, 95, 141, 17, 101, 128, 256),
        "45a8f2b9fc82cb65f727d9a6c6fb3d5953ed655d02336e1ddf4bfd6dfd809203",
        "65d39492eaeaf7358f9638b8830033b583697846e03c9c09b6cbd287ec602a65",
    ),
    "shisan_wasteland_40": (
        (573, 291, 29, 67, 36, 157, 128, 256),
        "5c4c32e8f84b86265625010cccc038ba40708d1b99434fd4d2fc7eaca7d09b50",
        "a79ef0c68c243aed0a75c81b1fc7774e35cdd5f847d342c623fb36301b5c835f",
    ),
    "shisan_wasteland_41": (
        (557, 782, 65, 114, 1, 117, 128, 256),
        "189cb42fc0f7dcfe74b21d98c990beb84b5b9e8717464f2659c60f886124f7cc",
        "9adf56d5b44ea519e6d4c40a66fccd6df71bfb17b5ea4c57b6dfdaa2a4fcd87a",
    ),
    "shisan_wasteland_42": (
        (262, 866, 66, 140, 2, 81, 128, 256),
        "4e7423fd9dae0309ba70f7c6c899f433f141738fe404e287331032ac6be1076b",
        "fe8335403f1f8f438c2b78f0d1ef5d5449323c576d59161dcdfa47dd5aa15b17",
    ),
    "shisan_wasteland_43": (
        (0, 349, 121, 136, 4, 105, 128, 256),
        "0730d63fc7ad158f120ed2a52e439829738194eeeb0022134223d11122e19064",
        "5876d57e111bfd667c338161672dd111ec4aebe82d733e3aaea532b9a726140b",
    ),
    "shisan_wasteland_44": (
        (130, 0, 127, 146, 0, 98, 128, 256),
        "f0b99eaf57f1fee4b1f0f185205fcf05182ded37e16ae2dfa91c653fa333de21",
        "6925db86c309a419f4ee6c3abb8501d8572e8a65cdd5d7d2e2e78357f48d5e5d",
    ),
    "shisan_wasteland_45": (
        (789, 571, 64, 146, 63, 93, 128, 256),
        "75b3a93fe8519561c85403b579d0846bfa8df70a4dd975822b23df3cec11e006",
        "12a6d7da94a1fdb4e7dce0c9058687a31a006948ca3897cdba5ba57d7009d8a6",
    ),
    "shisan_wasteland_46": (
        (445, 909, 61, 112, 63, 119, 128, 256),
        "1a09193bec393ea2fcec494d89eb9647adf066b3ab9889b5745d5b8ff6148cc2",
        "8a49f0fe2dbf2ce9d11a11bb5c5e1380c4885034cb808ab6aef6a61ee9c4aed8",
    ),
    "shisan_wasteland_47": (
        (736, 928, 45, 75, 60, 150, 128, 256),
        "f7bbd030394e3cb9c71da3f0323a005c08e7b622678c60967fb8c5797d28eacf",
        "4b4eca08517d4e4d607f2c319b63ed992cd1347f30eb13ad1a25ca8b26de0ddc",
    ),
    "shisan_wasteland_48": (
        (483, 598, 72, 231, 28, 4, 128, 256),
        "a35b9f637899373a321baa93c6938835d4095da53fa997459e87f3def7156615",
        "5d24068549a096c44e4224c55cf058934dfe6062d494aeed51451b1e7963154c",
    ),
    "shisan_wasteland_49": (
        (0, 512, 92, 233, 36, 5, 128, 256),
        "429e8dc9e225e3280b3338e4ec2dfe4375e8886e91b01abe69ab961e891e5e35",
        "d486568c2be2c484e9cdd70d3760aa999ae1521e411d400a3e0173039d59adf0",
    ),
    "shisan_wasteland_5": (
        (610, 143, 88, 191, 21, 53, 128, 256),
        "76063bb1c739380c0720439f1cef0af3265076f997f1582eae764a51cc44ca99",
        "326f28b2ecc694181ef3127265d7258d71f2c325af9ad801bebe11dfa0e38074",
    ),
    "shisan_wasteland_50": (
        (202, 579, 90, 226, 0, 12, 128, 256),
        "9e7235c398f80e5cd4943dc68bc0185a4ce355fc3b887e3891321083b085df3f",
        "434912c5ae42c10ef393b7bfb6b10f4b72306015193f0dacf4885a78bed248ce",
    ),
    "shisan_wasteland_51": (
        (641, 508, 72, 225, 26, 11, 128, 256),
        "eeb2ac0a5770f7eac8f63185de18f78531677bbbff3240e076a5c02703489432",
        "d6fd5d9908b93a50eafe2f3393beb7732af77c2125bff547c9f6a194f062cde5",
    ),
    "shisan_wasteland_6": (
        (798, 0, 87, 188, 7, 49, 128, 256),
        "23685fa34bf1b196459eb6e8a1217afdb8316646d883675f0770ceb08539599a",
        "c6803dca418bc3e7edced4711546f35e4e539f81ca84da56cbbc5fa6f1c1aaec",
    ),
    "shisan_wasteland_7": (
        (512, 150, 90, 147, 12, 89, 128, 256),
        "db70714600cfc1e9e0e8cc97d4bfe6ff1db83adcea3baf116db33f3497595dbc",
        "9619b31fa82ce065d7312f1bb0711326b9eba0f3680db6cfe00494a6b6d5d3c5",
    ),
    "shisan_wasteland_8": (
        (480, 299, 79, 193, 24, 44, 128, 256),
        "46735d6965ac236781b7f64ecf1adc66b50b6abc29a4e542c2f7d084b5e28152",
        "8ecd2820f1dc0be5eed01365cd712925e42757214456f1b7194358ca3c739a85",
    ),
    "shisan_wasteland_9": (
        (707, 0, 89, 199, 39, 38, 128, 256),
        "85c9df87badbdc27d244626e439e2500d056d34b75f7c8a0ae84c86e1407ec65",
        "bc17ddb6643ad7cd44cd75b930cf8a6662ff723310ac2a449471a7751d09be92",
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
