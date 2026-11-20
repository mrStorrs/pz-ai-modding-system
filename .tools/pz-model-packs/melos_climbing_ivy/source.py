"""Exact original melos_tiles_for_miles_pack crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "melos_tiles_gardencenter_vines_01_0": (
        (260, 187, 128, 155, 0, 101, 128, 256),
        "ad2d19a702cc42e66576a24c984baef6300b767d4a92b5783f24e1fc4ae49898",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_1": (
        (130, 415, 124, 127, 0, 129, 128, 256),
        "db124a37159bf1ffcf894105f421383c98655c5b69b41fd2da2e0c6134b9f24a",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_10": (
        (0, 809, 122, 187, 0, 5, 128, 256),
        "79b576bd3c8b5b80557d45ad1ca04240f953629d1cb97cf65619fbf0b2b3d3ea",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_100": (
        (406, 726, 75, 164, 50, 57, 128, 256),
        "ff799a4883746ba75d2c24f1b3733e9412430421116ced0aec1897de4ecd649a",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_101": (
        (0, 921, 76, 97, 52, 127, 128, 256),
        "b83096208118694682d8a576911476b70fdcc7105bcd84ec2994e9a697a502dc",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_102": (
        (78, 758, 76, 220, 0, 7, 128, 256),
        "9ab55ba405f6cc4c69e31078168021cfe02720e7c484f0f2e351f012b82d41f8",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_103": (
        (95, 507, 76, 249, 49, 4, 128, 256),
        "39279e547393d79ef39817480f404494ad0ce270ab8a5b7561035e90426e24fc",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_104": (
        (0, 258, 128, 210, 0, 15, 128, 256),
        "e03b51ef9cf5edafe49feed920e84c7d930fe6a9ea739884a014c54c6e558a1c",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_105": (
        (260, 0, 128, 157, 0, 97, 128, 256),
        "ea1f459e71910be3be13dc0910abdbe37d9de6f8e55e3c0d8c1599408898755e",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_106": (
        (738, 493, 72, 239, 0, 15, 128, 256),
        "1a891a4a3eaadba7b11811fc0bd00d95036f13837b56ccbbf3abad562e0fc5a4",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_107": (
        (661, 616, 72, 236, 54, 18, 128, 256),
        "d9e7938b80a46da775622396f306b3a13abb5151882d3e6992d497bf4f58643c",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_108": (
        (571, 658, 74, 200, 52, 44, 128, 256),
        "1511562e067806f4fb7aceecae3a714cacc2abf676cd8a9404b5c91dd30cfc38",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_109": (
        (260, 478, 76, 235, 52, 9, 128, 256),
        "ad7204e672c789622e81803bd2d646637b6994bf5f4811ff3d855aa6bbcac377",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_11": (
        (871, 560, 106, 179, 22, 0, 128, 256),
        "c39c5eec6ed9526f6804db6cbdca4d9533db7ed98f35106f82393750aa4b0acc",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_110": (
        (338, 504, 76, 220, 0, 7, 128, 256),
        "1c46dfb3f018aa5f6ebb0b1e5571a6a5c2041ee84362edad0b8d2f14d47d1bef",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_111": (
        (0, 670, 76, 249, 49, 4, 128, 256),
        "172314d02e707e24febb6d249fc56775b1ff30c329c574d5e880dd2d5a23d285",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_112": (
        (260, 0, 128, 210, 0, 15, 128, 256),
        "63fe6c6c2d05ac93d154ada5db9889a14c4d258c6cb1ec34678b3050e282509c",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_113": (
        (130, 220, 128, 157, 0, 97, 128, 256),
        "6f3c6222d598feb5a53ab5c4e5f5b9b8710b25c6c50d71bbfd11a00c7fc515a4",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_114": (
        (749, 463, 72, 239, 0, 15, 128, 256),
        "3bc289662471d7a9482c7fab421a1739b8e4eac0755c537fb778976a496f1e96",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_115": (
        (540, 676, 72, 236, 54, 18, 128, 256),
        "4f839acd27ad8099b1f779a06293c34d64f5a60e066b0bd7344b0250ad90dd11",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_116": (
        (673, 463, 74, 200, 52, 44, 128, 256),
        "a90b798217daf9a726e7e74606d9e718d47765df329ab8e7b7ade6cb8923b6ef",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_117": (
        (0, 502, 76, 235, 52, 9, 128, 256),
        "522bfc4300587bad2bbb789e852d35c1cae93c542956dfc3722c575807081f58",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_118": (
        (130, 379, 76, 220, 0, 7, 128, 256),
        "80cc75ec2f05b2f56d3360ca3fbd737653fef3a40109939631c85a77085a8402",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_119": (
        (728, 212, 76, 249, 49, 4, 128, 256),
        "5980b2e5afc60cc97ab23133aff56e5c031badcfc5b7062b29f29951f63ef3e0",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_12": (
        (390, 0, 128, 124, 0, 69, 128, 256),
        "99d4fbd7dc60bc49f831381095c698f9356d46ad2532d11c1b03bf7cbad583c0",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_120": (
        (0, 452, 125, 48, 3, 174, 128, 256),
        "4daeae736ee6d73914807809b4126fd84a9a5ce9f71a014e4f7c234fd11e0cf0",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_121": (
        (78, 813, 74, 122, 0, 100, 128, 256),
        "654117ff8325b36cf57c74703b67106051875fdf765b2a386a67043b7363fb66",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_122": (
        (775, 0, 85, 210, 0, 12, 128, 256),
        "d1ac60dc37e59ff76b65faae807c2261302b5dbfc8b68b1ab239608721916a80",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_123": (
        (464, 666, 74, 207, 52, 15, 128, 256),
        "e44a4970e5c157abcf8a2361adcc8f4f0accaaf965f93123a2eab34d96ff2a31",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_124": (
        (597, 435, 74, 239, 52, 2, 128, 256),
        "e7035a6f3d0566167938e3e15bd2e7061385296531b75748841862f2413d8a07",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_125": (
        (234, 689, 75, 234, 53, 7, 128, 256),
        "3ae565f03dbc8b972bc0e3e92b4a92d38b5ceb16123d3e6d0530e5b2393a7018",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_126": (
        (884, 251, 76, 238, 0, 3, 128, 256),
        "e3fb6cc62d41e27539864ab7966a40cc421a0e772afc0cfbfb3443931f7895c0",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_127": (
        (941, 0, 76, 249, 50, 3, 128, 256),
        "fa6c8e7d30cf3046e6481a9562e7c91306a8c1e0fe2431009ca396cba83c085d",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_13": (
        (520, 110, 128, 107, 0, 97, 128, 256),
        "c113dee1d72740d8b78a953838ea167ba0ed6f01c80f359fa59b5be51a288a1d",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_14": (
        (520, 219, 127, 202, 0, 20, 128, 256),
        "932057881b59d687869c2a9ad2d3d0822f9640f3c4ecb5f4be79e156348dd2ea",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_15": (
        (780, 0, 126, 156, 0, 38, 128, 256),
        "363c0f2520e56436311a79fe986a7e363fc0c4d612747e5a3135c317a499e055",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_16": (
        (649, 346, 126, 131, 0, 1, 128, 256),
        "cd247fe2461ece07ff0ebd009015b09429dc2497641a01b968b040813c4dcb0f",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_17": (
        (126, 654, 123, 124, 0, 1, 128, 256),
        "e55a8b64b1d0c7dd1a10aaebba6592b7563502fd46860478d82d9ab931a11dcd",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_18": (
        (374, 896, 106, 101, 2, 20, 128, 256),
        "f23e583f512628e9e56ba88fccd4896d3e8dc3996a6c26043bd4bc0df570214e",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_19": (
        (381, 672, 116, 222, 12, 0, 128, 256),
        "53285806037a9ed5d8b2ebab125c97356000df9b358a29f8a9ace58606955473",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_2": (
        (643, 479, 116, 123, 0, 129, 128, 256),
        "ae77e2716ab46040601755a7cfc3144a15cb6bb1b358fa22b72410cb05a29aeb",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_20": (
        (390, 252, 128, 100, 0, 154, 128, 256),
        "e7970d0b79dd8a2a55f4c9624378f05e6db03695166c68bfb90e34f33aec663e",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_21": (
        (650, 0, 128, 99, 0, 157, 128, 256),
        "d9af6df122d6c9e238d691138e5fe32e88fff530bffe58d97fbd2317705b6e7a",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_22": (
        (514, 521, 121, 129, 0, 127, 128, 256),
        "329980823b310cf73dd578486c44b189ce47c546a1f1d08741bb9bb3b02e22d4",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_23": (
        (0, 701, 124, 106, 0, 144, 128, 256),
        "b3e3a65bbb6a307e02466b7d7234dcf6423d08ad1e263a1f143b0306e3199789",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_24": (
        (906, 283, 115, 113, 12, 143, 128, 256),
        "4d2868fe7f9f775a5e408b15109f07f3534100cb7cc6c50d951bb14f857078fc",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_25": (
        (906, 158, 116, 123, 12, 129, 128, 256),
        "7e34cd55a16aa87f4015735c207bd24badae4688398996c6d3ed0f1276cccf8e",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_26": (
        (0, 572, 124, 127, 4, 129, 128, 256),
        "50bf63d1e31a85fc52d9273c97e88f27b2487cc4c136649410b19e41bb0feca1",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_27": (
        (260, 344, 128, 155, 0, 101, 128, 256),
        "02b7e687f9ca54f118500f4539126ddd7e8b5501b23989bf12c3000fc1868b17",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_28": (
        (127, 544, 124, 108, 4, 29, 128, 256),
        "55f0d0b2d354aefa6d56b6a8af0a116413feb9f7a564e5bc7eaa0c6f5615586c",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_29": (
        (0, 434, 125, 136, 0, 0, 128, 256),
        "29a083835b0e5710b31165f75888a41ece37da7896a3d101d5bfa3b872c0a88e",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_3": (
        (777, 445, 115, 113, 1, 143, 128, 256),
        "4f1e3e7b15623456e96f1a01ff3ccb379a7870bfad3cd602e93b65b927ac8a20",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_30": (
        (905, 398, 110, 131, 12, 0, 128, 256),
        "438101a4666fc04a56abd8ab3043819a380e6156e20fc918a11bb6a0591f770c",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_31": (
        (761, 560, 108, 136, 15, 12, 128, 256),
        "ff5602aca07f05bc8482f68a242ec8f37cbd8b9ebd84a5af4ff5348ee8602f9f",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_32": (
        (722, 801, 104, 179, 2, 0, 128, 256),
        "65a3c6ae27a1ca00dcef0d54a4bfad1998e115205343eb8e05f468cc8fc36ee8",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_33": (
        (390, 483, 122, 187, 6, 5, 128, 256),
        "ff45b5223bdf6b824b02a19330d0fb99f9c660b3ecc0f217968d725776effda5",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_34": (
        (0, 0, 128, 245, 0, 0, 128, 256),
        "5e6ec8585e2f06292ea2e310562a5f31dd2a599efded2b4db2ff1e0b0fc1a173",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_35": (
        (260, 0, 128, 185, 0, 37, 128, 256),
        "03daa1ac2dc6cdab85e9db4a581f326bcfcc39a1fe931f7434b2701581fd5b52",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_36": (
        (908, 0, 114, 107, 14, 96, 128, 256),
        "0f122373e376f7930e04f6b12fda9044a22adc68b6c095d8d69e671e3f6fdffc",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_37": (
        (126, 780, 122, 124, 3, 68, 128, 256),
        "5c2ca5ffa3c4daaef9899de8a170f7a0af433e1c35c65fc6f137b4b47785990d",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_38": (
        (251, 748, 121, 186, 6, 36, 128, 256),
        "c6657fdcea28001a959983bdc3b5b2b49069b095feaac39a7d607b36c3e4bf29",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_39": (
        (778, 292, 125, 151, 3, 21, 128, 256),
        "17ec33cc6d8602db43d0881938a58bc95eac06553a9f601a84a73f451a9137e1",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_4": (
        (390, 126, 128, 124, 0, 13, 128, 256),
        "7ba047d14aeb01ebc8f51662dc0455add61ff0d1b784d5ce90a724bc4752ccdf",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_40": (
        (612, 774, 108, 127, 8, 0, 128, 256),
        "489dfbcbb24750c740ac5b36a9b77ac7809007b2eb10e51140dee64915a0cc46",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_41": (
        (750, 698, 106, 101, 20, 20, 128, 256),
        "52a67258aa7a2e3aaf69d6e704deba9bd2df126109149d58a27935d832c9fd4e",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_42": (
        (256, 501, 123, 245, 5, 1, 128, 256),
        "84464924749d8531fef4a0baa96fd7fb9b294e1f9c6021c6c0e3c59a3d1f337c",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_43": (
        (650, 101, 126, 243, 2, 1, 128, 256),
        "4b43bbf4d5e019aa9b021be266afa644d06512b1af937b139baaba45d72d987e",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_44": (
        (130, 247, 128, 166, 0, 90, 128, 256),
        "6ca2faa94474459685085f03a40ba785deb457e9824e025cf2155df4c232224d",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_45": (
        (519, 423, 122, 96, 5, 157, 128, 256),
        "4568ac09425953ead3d106436935ff567f2a5c7659c17bc773abb1bd3a787da4",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_46": (
        (514, 652, 115, 120, 10, 129, 128, 256),
        "cacfdb0bf21b39bbe00d9527ab4b8706b3cbac990d9822784c35de37c6e60718",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_47": (
        (637, 604, 111, 153, 8, 102, 128, 256),
        "c099c0954305fd1360d9b1619a1c6a5d2110cec819555bfd928094cb3f0bb10a",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_48": (
        (864, 373, 95, 122, 28, 2, 128, 256),
        "d032f21fa54be67f7b3d7dc2af3be7481796d255f1bbae0a890642ca46554513",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_49": (
        (390, 392, 114, 110, 14, 2, 128, 256),
        "eb7487062de36a2f70db010ab6bea428846091c1518fd37eee5ea07fbce0d20b",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_5": (
        (520, 0, 128, 108, 0, 30, 128, 256),
        "098106b13205f8c19c94cfcc8bdf5be8f5334c806bb1468f9f017764997999a2",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_50": (
        (897, 0, 108, 113, 9, 67, 128, 256),
        "75dbad2f68c600aaafe41a421147552ea1d285e1f85ad26f4d6525643f75c313",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_51": (
        (764, 327, 98, 81, 28, 65, 128, 256),
        "e1acf74f28ddf808311a57c085b46725912e9e5840af46d550b2f63e130f2f30",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_52": (
        (764, 410, 98, 81, 1, 0, 128, 256),
        "04b63783c9e03e9972c9f7738db50f76008832d127e16e66c44220eb21f9fce5",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_53": (
        (516, 318, 113, 112, 5, 2, 128, 256),
        "110258643880e908811d122445e0131d78c3aaff244556fa431420426d85480e",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_54": (
        (645, 98, 121, 88, 1, 66, 128, 256),
        "8bc59bab034622b9b497aca0501595f1581314ded89025838079a7d41d0c2d09",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_55": (
        (764, 236, 108, 89, 4, 66, 128, 256),
        "180bc9afaa3b19b78bd6e89dc16c6f9f73e43169927e61b85ae028115d76ebd5",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_56": (
        (520, 0, 127, 71, 1, 185, 128, 256),
        "539e23b0aceac68fdccca4b779feadf8ca986369b2b5fe21528e3f295dd22597",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_57": (
        (260, 407, 128, 69, 0, 187, 128, 256),
        "8debfe97fe8baf9ca3fab94fde3e78077cf91dc02c4f617a2ae43ccf6a172afd",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_58": (
        (130, 434, 128, 71, 0, 185, 128, 256),
        "8cdd50172aa27f7aa35be3699df2f19f1ea032d65208ebee6e039eb0ee1d8386",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_59": (
        (260, 159, 128, 88, 0, 168, 128, 256),
        "8e40482bde87d7b8cf9e01fb236f60b614f08a5b182398b2346c93a226e2eef1",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_6": (
        (390, 354, 127, 127, 0, 3, 128, 256),
        "366f501a0d10d51448ac3ffa56ef07fae15bd6aeb12b9ed5b0ea14ed70e52767",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_60": (
        (130, 250, 128, 92, 0, 164, 128, 256),
        "4efa563b925a23c77d40d547dda818f3870704f74e90ea113e774ee7abadbad4",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_61": (
        (130, 344, 128, 88, 0, 168, 128, 256),
        "f679f7d1c18b5ae0970b247405a533e2bb9349dd71b21783fd8e342559c735da",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_62": (
        (260, 249, 128, 84, 0, 172, 128, 256),
        "3d97de0c4ee533ecb60e7dd2cbb12489da10e61abcca8cbf59234d3ce0df0490",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_63": (
        (390, 0, 128, 68, 0, 188, 128, 256),
        "4541114f639560c337fcbee0c29fadd4274a27b29fe93b7c599cf8785fb17ed4",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_64": (
        (390, 70, 127, 92, 1, 164, 128, 256),
        "cbaddc048b3c12f243e5ad64c84a3c2a9ecbab98560a9662d0b77e8bae1702f2",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_65": (
        (645, 188, 117, 256, 0, 0, 128, 256),
        "78e5cf31c136db87e96cc6eea4fc5df8521a7ebdb67e8c84a1c06483d628a7cd",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_66": (
        (519, 73, 124, 243, 4, 13, 128, 256),
        "7ebeefad1d64d06e4364a6ffee225a5a05bd3b0f9ec1cfb3bcb7e56980efef12",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_67": (
        (0, 0, 128, 256, 0, 0, 128, 256),
        "87e31fac2c5489ec74d2bdeb3ce3f34e5c37630694c4568ff5aa2a410f415b3b",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_68": (
        (260, 335, 128, 70, 0, 185, 128, 256),
        "bf71267ea32c5e102398e47d41ef3b04059af4c089216da4cc7b50e0500d1850",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_69": (
        (130, 0, 128, 248, 0, 0, 128, 256),
        "abfc8a6c8f1317fbab36b244569f084bd1a9635c8e41a7c2dcdde7f602281090",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_7": (
        (778, 158, 126, 132, 0, 6, 128, 256),
        "e34807ae4e6913648a2afa1ed69a76ceb723b027d27deeda93c822c659d65f28",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_70": (
        (390, 164, 126, 128, 0, 126, 128, 256),
        "872e5176a6c2547acfea2763b502b9097faee4f7f6e0f4ef35c6d0bde0b1da56",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_71": (
        (897, 115, 99, 256, 0, 0, 128, 256),
        "959a9d0ebff8fe47a6edadcbba40264b81043d4a8a9d1f5c263b715515c03ad8",
        "c5204de0fb821c0e0c5060799d038eaf956850d951dfb2404a2cccc83fa2fa5f",
    ),
    "melos_tiles_gardencenter_vines_01_72": (
        (548, 945, 48, 77, 0, 155, 128, 256),
        "2049e77d47d917e4bd7177bc227adf0d6fbbe933ad01a212af27b26db05c9104",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_73": (
        (775, 0, 120, 234, 8, 0, 128, 256),
        "62629b4ce1cc36a806d3589d5b35a343ea6ef00dc9a8d27aa7dff31ce4a0e583",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_74": (
        (669, 854, 47, 94, 0, 146, 128, 256),
        "aee6040ce3addc8d305245a12ed6852e039965d148b47940ea0110dbf201ad36",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_75": (
        (812, 497, 68, 236, 60, 0, 128, 256),
        "eed0df37310795b607c143b80b289fc37acd805513751e1f1ff5fc03b7d58c7a",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_76": (
        (854, 735, 48, 189, 0, 44, 128, 256),
        "107e490710210469b5ea1645d55d91c1709e83120be76fd4d662f3efb1f385a1",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_77": (
        (0, 470, 93, 198, 35, 37, 128, 256),
        "9bc249ce40688f3f17b9925f10fb391f58235c184f76ba3b7ed6837ff1955c0b",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_78": (
        (904, 735, 47, 217, 0, 24, 128, 256),
        "72ef6de6edbae2c7acf4ef1d8567543dc625346bd7b51974ac7193147f0b6701",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_79": (
        (882, 497, 68, 236, 60, 0, 128, 256),
        "09e3f7f83047db11e03741fd257b37cd2a1ee4959567ac7ed2c3505b0964fe78",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_8": (
        (0, 247, 128, 185, 0, 37, 128, 256),
        "35acfdf99bf89c7589cd09eb0041bf65b8aacfd608f7afa52b2afad678e3073e",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_80": (
        (406, 892, 60, 84, 32, 135, 128, 256),
        "5098e7715a5c7be9e943fd918d7fc3e557e923922bb22670018229b9eae58576",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_81": (
        (961, 373, 59, 83, 33, 171, 128, 256),
        "1b408e120919fd4828d46f64cc58905cb20d0482aa3fc47751c4d21888fe1714",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_82": (
        (548, 860, 59, 83, 30, 127, 128, 256),
        "8eb86af04ba80add587271249d16a83ba0c7752fa5b9c981c3ec86cb70bee9c4",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_83": (
        (609, 860, 58, 88, 34, 168, 128, 256),
        "6b021ae9f0ce5b95d23339cb60690a075db525c32fa1e382bd7edc479c9ed5a0",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_84": (
        (483, 807, 63, 196, 29, 24, 128, 256),
        "bc20366cd15abcd4b327469dcac2cf007acdc81c4a2c159c41b65318d151caa9",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_85": (
        (735, 734, 59, 201, 35, 55, 128, 256),
        "391041c924a64ace3b4ed18abaf3ee3c267f6b0c5f4b75deed1ac6c7464bd9e9",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_86": (
        (952, 497, 62, 206, 32, 3, 128, 256),
        "ba7af638010bcc6a46108412dc2f16485668e193105bfae0e633680d63865837",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_87": (
        (796, 735, 56, 208, 36, 47, 128, 256),
        "031d9faee42ede5c1963b8c1100efc3dd5990c581173b717817fdd0a2dc1f099",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_88": (
        (649, 0, 124, 96, 4, 126, 128, 256),
        "1175d5a3faade8e9cc40bde345d865cb233707dd3f889cdd6ca8ceeadfc5fef5",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_89": (
        (234, 814, 75, 168, 0, 55, 128, 256),
        "4a0a63459c087625bb127b37a3d918bec4f436f4fb456cd66dcb08f4016e448a",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_9": (
        (130, 0, 128, 245, 0, 0, 128, 256),
        "b3b9fc80e1fc8d4c969ed93155a979519b837dc05a2ac26e247180e1af4baabf",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_90": (
        (329, 726, 75, 220, 1, 0, 128, 256),
        "5614abec48c8ec1e8a0ed24d237827cd35f405d57df1c29ca38787e7b739bc3e",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_91": (
        (416, 504, 76, 218, 50, 5, 128, 256),
        "fe3c7467862a5d42ca63eda0d34581317595cc8f425031c193d1facd0269ff59",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_92": (
        (494, 652, 75, 153, 50, 68, 128, 256),
        "088fa63ad0d433078aaf3b6046a6c46940a6ebca15ba2edaf542197bbef4bc14",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_93": (
        (251, 715, 76, 97, 52, 127, 128, 256),
        "32c18c77d5ad14d0f641c4c939fd1679e32a3605543f4c0665656972cbf8eb81",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_94": (
        (156, 758, 76, 220, 0, 7, 128, 256),
        "864a703c68e65ff84ff71eec4935e5ca752ed9d3ac0ec4c51476511555880346",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_95": (
        (173, 507, 76, 249, 49, 4, 128, 256),
        "88b11ece78299ec9b18042fb4f8883f3dfcbc13b34f0ef4f2152943f9784fca6",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
    ),
    "melos_tiles_gardencenter_vines_01_96": (
        (390, 294, 124, 96, 4, 126, 128, 256),
        "baa3b70b7ac3fe96670aeb23500d5b650be314786e9856d8814e955dd6bf4de4",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_97": (
        (661, 446, 75, 168, 0, 55, 128, 256),
        "543afab32d06377c9d27061788b6e71d115daf55122f9514dba360bb6993d402",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_98": (
        (584, 446, 75, 210, 1, 10, 128, 256),
        "67e07ae03a97f96b1ffb27aeccca8079d5011bf7a5d9a829dfbdcfd786dcf741",
        "2a86ea0f7bc790329e8bf07c86efc0e84bb7a099387311ccca20529455965708",
    ),
    "melos_tiles_gardencenter_vines_01_99": (
        (506, 432, 76, 218, 50, 5, 128, 256),
        "f2e1b5612c461911f8e6005cb2ab4e31767c4d4bc646f5200f035905d9a485c9",
        "6245806fd092281f139eb81bf5df21f75be5a31e069cfb4acde78031bca7da6a",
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
