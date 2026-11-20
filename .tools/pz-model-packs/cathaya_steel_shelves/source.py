"""Exact shelf sprite crops and associated source properties."""

from hashlib import sha256

SOURCE = {
    "cathaya_furniture_01_0": (
        (326, 814, 106, 183, 16, 67, 128, 256),
        "4a2b5450561574c6b106fa8fc328ae4a797c76167b6348085ba3b4c43e59b41a",
        "13696dae792c139a6c23ff3d0747511ad6d0102a306c29e81b2b8cc174f0d6da",
    ),
    "cathaya_furniture_01_1": (
        (1373, 0, 104, 181, 9, 72, 128, 256),
        "87c97aee50aad04f6579a73775f80d0a5ed39fd611e44ae1584e02abe174335b",
        "89ce7d47be8aa0033f5f32484d462f46384b592f9bc8d9ffd17b34ab9b254853",
    ),
    "cathaya_furniture_01_100": (
        (831, 148, 107, 183, 11, 65, 128, 256),
        "d4f41d19de8ac497bb925f5029cdecf35a82db6448e222468d959ae2856e456e",
        "e9520d240e9745cfe83f64470167bed69042afdaa8fbcc966a34cd3c5c9f9827",
    ),
    "cathaya_furniture_01_101": (
        (0, 798, 106, 209, 5, 42, 128, 256),
        "2f170f8a1178a5aeac9868d73318d37c16a337ad28eb1f0b55da01281c3bffce",
        "de88dbdff6cc43dbc6c26c3e71c74ebcbcd212a3092061c928efe7e7a9c9915e",
    ),
    "cathaya_furniture_01_102": (
        (461, 401, 106, 209, 17, 42, 128, 256),
        "2368a0fb194094b12d6461133e3e14b76ca53090e871a24419f5ca24f4e986f5",
        "ab73422e7618610abdd7065894de3969b0f7006de5efe622007696bffafc57f4",
    ),
    "cathaya_furniture_01_103": (
        (684, 300, 107, 183, 10, 65, 128, 256),
        "59af05eaafb29a4726d418e7b5d08d0dac04b9dcd16260b2f5010d8ab90a8624",
        "5bec63a9f123fb2ec820bec633337f1fe9a22b60b5038e2e7471962e15812a94",
    ),
    "cathaya_furniture_01_2": (
        (435, 612, 106, 209, 2, 47, 128, 256),
        "c763032fecfcb1ee7976f20cc73260bcc0d1b498b0c2f3b8a95d83f87d4e872e",
        "a4952ee6aebb99c5bdf9b982bd0e109194815c95663a8726be1ea8711370e4ff",
    ),
    "cathaya_furniture_01_3": (
        (793, 333, 106, 209, 20, 47, 128, 256),
        "3d8f6508a0342929a3fe5976f31175e54bffe9a639846e41675a4f5f01abe52f",
        "d7c8be83a97263354a8376545182c6a223361a5ccbf8ad8fedaae680be57be3f",
    ),
    "cathaya_furniture_01_4": (
        (1009, 370, 104, 181, 15, 72, 128, 256),
        "bae4838e1873f1f39b746e126479fb88bdebffc3887f32ef2362ad40ac348b6a",
        "93fd0d8934f6244ace413f531699a955478eca5fa0243dd82fd62050f1406b97",
    ),
    "cathaya_furniture_01_5": (
        (1009, 185, 106, 183, 6, 67, 128, 256),
        "f96d2a49b3b345dc0cd73c3e4bc59352ec91c17220e1d9382edb4ed3ea1e40c7",
        "9c423f28e854c6149eefd19a3ef8c66486c73112732c9cfe6bc841ca7cb1608f",
    ),
    "cathaya_furniture_01_80": (
        (0, 428, 107, 183, 11, 65, 128, 256),
        "d4f41d19de8ac497bb925f5029cdecf35a82db6448e222468d959ae2856e456e",
        "92a48ff902d790ef89ce8a13b55fe0eb8fbb4705e5a6d8bffa288dbb4661795b",
    ),
    "cathaya_furniture_01_81": (
        (543, 646, 106, 209, 5, 42, 128, 256),
        "2f170f8a1178a5aeac9868d73318d37c16a337ad28eb1f0b55da01281c3bffce",
        "4a8d2025fe99096f585bd21d3dba1dd295c522ac821e29706a21cb629913533c",
    ),
    "cathaya_furniture_01_82": (
        (901, 333, 106, 209, 17, 42, 128, 256),
        "2368a0fb194094b12d6461133e3e14b76ca53090e871a24419f5ca24f4e986f5",
        "8a78f2e63cb9d80122bc56ac3f3e2735c823a6ca37e7b5d33ce6797dd6af60c0",
    ),
    "cathaya_furniture_01_83": (
        (109, 443, 107, 183, 10, 65, 128, 256),
        "59af05eaafb29a4726d418e7b5d08d0dac04b9dcd16260b2f5010d8ab90a8624",
        "c8e3c197b1de5c8127d4f313d6ba7905c3791a6a78abc6aed0996a634bc5f762",
    ),
    "cathaya_furniture_01_84": (
        (0, 613, 107, 183, 11, 65, 128, 256),
        "d4f41d19de8ac497bb925f5029cdecf35a82db6448e222468d959ae2856e456e",
        "d410917452e66b92ba802e4e1510be12c2c4d006f23863956e4fe55d1eeb54fa",
    ),
    "cathaya_furniture_01_85": (
        (785, 544, 106, 209, 5, 42, 128, 256),
        "2f170f8a1178a5aeac9868d73318d37c16a337ad28eb1f0b55da01281c3bffce",
        "9f127cfde4bd525732724088168b78d47362e20d16e2b7c43ea3ca1818341a20",
    ),
    "cathaya_furniture_01_86": (
        (651, 696, 106, 209, 17, 42, 128, 256),
        "2368a0fb194094b12d6461133e3e14b76ca53090e871a24419f5ca24f4e986f5",
        "12940899eac372fab762a956e47aeb4d42e557db6592b23d1157f8a9770a4e53",
    ),
    "cathaya_furniture_01_87": (
        (109, 628, 107, 183, 10, 65, 128, 256),
        "59af05eaafb29a4726d418e7b5d08d0dac04b9dcd16260b2f5010d8ab90a8624",
        "b810dadf522f1b08bef9d10cc47de44e4679f8efa543390007dd75307565c550",
    ),
    "cathaya_furniture_01_96": (
        (218, 511, 107, 183, 11, 65, 128, 256),
        "d4f41d19de8ac497bb925f5029cdecf35a82db6448e222468d959ae2856e456e",
        "04fa3916f0614d8f9224ec69f5b35b8d5a24a1f2cd30acae60b4bf25617c0b50",
    ),
    "cathaya_furniture_01_97": (
        (893, 544, 106, 209, 5, 42, 128, 256),
        "2f170f8a1178a5aeac9868d73318d37c16a337ad28eb1f0b55da01281c3bffce",
        "466d1ad2d2e4aff98c3e67d92517b4797584f41042acb7e72fc31241879bee76",
    ),
    "cathaya_furniture_01_98": (
        (759, 755, 106, 209, 17, 42, 128, 256),
        "2368a0fb194094b12d6461133e3e14b76ca53090e871a24419f5ca24f4e986f5",
        "8c5f1ac8376d9081cb2e0497e78dc477f8d8975a09c971bdaf564a33e7d75ccb",
    ),
    "cathaya_furniture_01_99": (
        (346, 418, 107, 183, 10, 65, 128, 256),
        "59af05eaafb29a4726d418e7b5d08d0dac04b9dcd16260b2f5010d8ab90a8624",
        "4ef09f598b4bbb8e89e98298344dd9ddc77cc6ee2484578a747929201dcffa11",
    ),
    "cathaya_furniture_04_0": (
        (434, 823, 106, 183, 16, 67, 128, 256),
        "bca585f077fd2b617572d1be6189f5f4064a78bc84da2ebb5898a7767d06bff7",
        "e8ee99f3abb0824e8d31a789053f3b242edac1bcc325111ea24771a03da64c19",
    ),
    "cathaya_furniture_04_1": (
        (327, 603, 106, 209, 9, 44, 128, 256),
        "b7f31dba7fdc914dc625ac5491e233b5e713e74386d8e41fce4effa698edabc3",
        "918667c98e3497eb8b92e0938f0c0581bec15714c3c0ed0b5acda205d80d6e7c",
    ),
    "cathaya_furniture_04_16": (
        (867, 755, 106, 183, 16, 67, 128, 256),
        "ea01b1b5fd70be9e57896ad2fe77db2b5a539afd8bc902116e53ca35ac913466",
        "213772411396c0d09b0c8f4de97414a67c3d7ded1f07203e26c3782bdfef2f35",
    ),
    "cathaya_furniture_04_17": (
        (218, 696, 106, 209, 9, 44, 128, 256),
        "e9a7c85152e21caaa9d192c4fc0a4b4b5dce11347cd62d8c160fe057a47e9859",
        "cbcbc6af272c19b71dcc6fe3e768ecf9db8f8c0ba1eeb2f84b8abc19be1c61c1",
    ),
    "cathaya_furniture_04_18": (
        (108, 813, 106, 209, 11, 45, 128, 256),
        "27ac118e8bfb2e2e74202b8d1f260292c0c35adfad5197a2cfced7a7e9506c19",
        "a59a7eac47ce37788a98c7e35d82c4f4f60ad0b03fa68bbee13c3a55e459aa6b",
    ),
    "cathaya_furniture_04_19": (
        (941, 0, 106, 183, 4, 68, 128, 256),
        "5f947496b60d9738ecafb260ad591b8f295537a03bf01e543bc6b6cfb209732a",
        "af56a18a808c5b073eefea72e837d37d87606d48bcc5928ea5691c2e3caffb1e",
    ),
    "cathaya_furniture_04_2": (
        (1585, 0, 102, 208, 11, 44, 128, 256),
        "01040a0f827e1475c3bf6659d08da4d6dcef9d03d12ff5cde7f72de4fce66851",
        "389fa94e48bb28c10392cc80568651ec28f85edaa6ab34d9d502462b6520a575",
    ),
    "cathaya_furniture_04_20": (
        (1049, 0, 106, 183, 15, 67, 128, 256),
        "7c1e2d461bf2af1669de26d8779ab9fd18e8e53cc8c1d2cf15a1be0bf41086bd",
        "1b13baba3e6b4f2b1275abf66729f4118aca63763c83f7708601660d8ceef759",
    ),
    "cathaya_furniture_04_21": (
        (569, 435, 106, 209, 8, 44, 128, 256),
        "b9148d981f15df7127263e0f4efd24e6148ccb763d460a061f355e2d7c0c43ad",
        "b10a2904de33828607f3c7c1f1738320224375ac7eb449e4b46334712a36e05e",
    ),
    "cathaya_furniture_04_22": (
        (375, 0, 118, 208, 10, 44, 128, 256),
        "228efb0d6f072e73d505f9b430b01c636f462ebb4ddb98c59b00b991ad8c0604",
        "9c46185eda7c37264cf1146c2d5df266535550ec671a3d476f649d1097841739",
    ),
    "cathaya_furniture_04_23": (
        (607, 0, 110, 183, 0, 67, 128, 256),
        "18242e81ceefa36a6da9c06d8b60867fba16695e0751005f0f78b5025a7a426c",
        "2d84f0612c210ba827500c3855be3eb9b6d018f87bdbbae224cf8b1aaf521551",
    ),
    "cathaya_furniture_04_3": (
        (348, 233, 111, 183, 0, 67, 128, 256),
        "75a7fc35f4619f9cdfc475db4c600f96cfc6be7888cfa450ca0ef1115c64b7fe",
        "1b209058459d98b461882adb0669679cf39009057c0efa896b08b17f48d5426e",
    ),
    "cathaya_furniture_04_32": (
        (120, 185, 106, 183, 15, 67, 128, 256),
        "ea01b1b5fd70be9e57896ad2fe77db2b5a539afd8bc902116e53ca35ac913466",
        "7db8903b872eb9ee93120e6f0b64378c7df2278a198f834da1d3721b20426647",
    ),
    "cathaya_furniture_04_33": (
        (232, 0, 106, 209, 8, 44, 128, 256),
        "2e69532dbee9d640d53dbfa2222fb08b9a9f38f854dc702d3e563c06a6d43dda",
        "babc29c2d66dffd0b4ad3a322502ff0e55f34ea7aa5323581fc4530a47409f53",
    ),
    "cathaya_furniture_04_34": (
        (340, 0, 106, 209, 11, 44, 128, 256),
        "1f40347a9b4064b01627bbd9da60df074be5eec4042ef27040c2677453a68fa6",
        "a7ff93fe88f5e0be920bdd04d5976954dfe389c8c381f3000b8fb1e3950d12c4",
    ),
    "cathaya_furniture_04_35": (
        (228, 211, 106, 183, 4, 67, 128, 256),
        "ad5a41d5fc570ee00d03e4dbc541a0ac542bece141568bb9e9db75e339e162d9",
        "8feb666be13568e71b2c9fa0a77677f457f0837c8dbb817b694240b96e7b0191",
    ),
    "cathaya_furniture_04_36": (
        (336, 211, 106, 183, 15, 67, 128, 256),
        "bca585f077fd2b617572d1be6189f5f4064a78bc84da2ebb5898a7767d06bff7",
        "1fad85ef73e5fce3906bc542a66952cdad400e73860d069d12f9a64f8a2aa9b8",
    ),
    "cathaya_furniture_04_37": (
        (0, 210, 106, 209, 8, 44, 128, 256),
        "b7f31dba7fdc914dc625ac5491e233b5e713e74386d8e41fce4effa698edabc3",
        "975b2373716b360142e9790309a4670bd578203e1bd942398dc55d84912ff2dd",
    ),
    "cathaya_furniture_04_38": (
        (0, 0, 118, 208, 10, 44, 128, 256),
        "c9e9212dd1e97b2a8723510cc1053df2facb35c7661fb7ee99064bd8fd0248f9",
        "6e2554582c936d74f5f12ffc5990847af0ecad80ba1934f1acf00f3bf49ab586",
    ),
    "cathaya_furniture_04_39": (
        (120, 0, 110, 183, 0, 67, 128, 256),
        "a2eb023afc5b671ab40aad888783230d7446cf354e9432fb6ca5005f8f84117b",
        "82fa5a8cb1be40af1dfbf8c0dbf999a1b30cd0008d9b2ff6008dac8fe255c174",
    ),
    "cathaya_furniture_04_4": (
        (1157, 0, 106, 183, 15, 67, 128, 256),
        "bca585f077fd2b617572d1be6189f5f4064a78bc84da2ebb5898a7767d06bff7",
        "8de392cfe67be0ad04676810d635eef5222c2afa803efd832d48045141ddd5bb",
    ),
    "cathaya_furniture_04_5": (
        (677, 485, 106, 209, 8, 44, 128, 256),
        "b7f31dba7fdc914dc625ac5491e233b5e713e74386d8e41fce4effa698edabc3",
        "62692360298ccbf40ce485089647b77e49737c6ffa4dee2ead5117bc9af61e2e",
    ),
    "cathaya_furniture_04_6": (
        (0, 218, 118, 208, 10, 44, 128, 256),
        "c9e9212dd1e97b2a8723510cc1053df2facb35c7661fb7ee99064bd8fd0248f9",
        "d74d6755f7083e36d3f4934f4548cde98c5eccca371623a3febbcff8b5f81f13",
    ),
    "cathaya_furniture_04_7": (
        (461, 216, 110, 183, 0, 67, 128, 256),
        "a2eb023afc5b671ab40aad888783230d7446cf354e9432fb6ca5005f8f84117b",
        "d1fb394e030ba0b9f3282792edfe9b6e4632b9658f767fb74aa6072b7aec207e",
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
        raise ValueError(f"Audited Cathaya shelf art changed: {name}")
