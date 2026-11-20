"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_decoration01_18": (
        (920, 617, 69, 56, 20, 113, 128, 256),
        "c34d7311d3e289678931625f0b29fbaa64b6e0011cb58fbf07e44c1dd500ef97",
        "aa3f383b2c3739dc02f531b1cc3fbe5a15cd94326e7397e689ae9fef01cf46de",
    ),
    "robin_decoration01_19": (
        (630, 926, 69, 56, 37, 113, 128, 256),
        "69b766b631f1968e87f0398061811a47803e4a47d533bfb8a04fbdaa93d150cf",
        "c7e3b98d75913fb19b675b4394ba9b5c0bbbda11fa0c0dc08526816622d332d4",
    ),
    "robin_decoration01_20": (
        (920, 675, 69, 56, 42, 124, 128, 256),
        "bb583725cd0bb9dcf73ffefef12f638c57df832ca84f16f740043d3ae1afa0bf",
        "816f34bfe3a09f05ef66a4c2999ca36cb543e1d2b0e471eef3230ce49351226d",
    ),
    "robin_decoration01_21": (
        (920, 733, 69, 56, 15, 124, 128, 256),
        "af7008e0b4cdc88f2d2a80718e217cf11fad61fe18241ef6fbcb87284b8497e7",
        "596e9609366c4f2295c2008b537c42c9d72a6a1227c0a9c86903f442817c7044",
    ),
    "robin_decoration01_24": (
        (98, 906, 84, 55, 15, 119, 128, 256),
        "578b102447543ca97eaa0b4fa1f920c4f55e6e873205b47522b36a1c0f429841",
        "53d0d446db0baa219b421b97104c699e50221e4ca470893eacf820f6b717facb",
    ),
    "robin_decoration01_25": (
        (525, 500, 84, 55, 27, 119, 128, 256),
        "8e166fac2954b855ac16b58abf2da189e208a680735d9efdba937be2a6bce62f",
        "3a5ac98a5937d7dcdb610805cf414c9fc915ae0e20bd1a583b0e2703e5129010",
    ),
    "robin_decoration01_28": (
        (629, 337, 62, 28, 23, 142, 128, 256),
        "5c101fd2e94c0b939dfa92e9d2e4f8c184af57c62c21c3a18fa277525dab1ee2",
        "e2cab8688bb3a080ecfc85304d975877b0b08537bb039675df5b7d0dfa08fabe",
    ),
    "robin_decoration01_29": (
        (630, 984, 62, 28, 41, 142, 128, 256),
        "f27b7c3cdc324497d3b6446d00423b21e343d2abb1eadc5fbc8a1cc97b429b2b",
        "7c396f8d146623df927b996309b4d0bf4993bf979a363a8eda38838c31158314",
    ),
    "robin_decoration01_30": (
        (525, 557, 82, 93, 13, 80, 128, 256),
        "24b97b39064d3fee5bde90d829020dd4777c6a37de3634ae92200c06bb83d22b",
        "713a4edc37878265f084121b82a291844671650a500552fb6b8814ab9f7e0437",
    ),
    "robin_decoration01_31": (
        (401, 649, 82, 93, 31, 80, 128, 256),
        "770ca1acbbdd44c7624493b341775c32e0fe723a066caa2de5de52cf36fa59a9",
        "ad3000d4c6d07bf00be79432a12005ae515402804f749ce845ac131256e91bae",
    ),
    "robin_decoration01_4": (
        (485, 652, 78, 95, 15, 77, 128, 256),
        "7d14fb18f7534eb3f46f856e626bf73bbb4944e33335e82b98ef6946293498d2",
        "18ca623d37f2b21468da68070736169b0ec7001067dc44439911ea34a3262611",
    ),
    "robin_decoration01_40": (
        (795, 957, 63, 59, 24, 111, 128, 256),
        "d3332c027e061b07efd7fe555c645f5ed6038214e3db6b4644378685070ea792",
        "c78e5c8ac022bee1f9e61494604bd7c5f18abf2f4f98dc47ad472bb7502325c1",
    ),
    "robin_decoration01_41": (
        (864, 909, 63, 59, 39, 111, 128, 256),
        "d6ceed3cc8e95bf547eaf4f183a15823096260c1ec5bbdf3479b277496975256",
        "9ac3fd12e6624101ec9872ab8f7ea91d056567b4c65f82d341a2b0648ada13e7",
    ),
    "robin_decoration01_42": (
        (935, 791, 63, 59, 46, 122, 128, 256),
        "04a57a33bd3ebc86462384c6c807b1d1c0f0dff126d27e438eb8f79257987342",
        "f1fa1704e73d51d4641f81c37bc7272c7cf61f52b6fa10fc4ff566ff1e2f632a",
    ),
    "robin_decoration01_43": (
        (935, 852, 63, 59, 17, 122, 128, 256),
        "b24e7742667ee3cc31bb168af733fa0f94b5f2b02f64241c20ee486a24514f0e",
        "89edaec1abb4974bff7decd1423b3f5dfcd5f9b360dab72bef57a267f0ff6bfb",
    ),
    "robin_decoration01_5": (
        (286, 905, 78, 95, 33, 77, 128, 256),
        "0bbd72572fc946092c719ccb5f14347d3e3d8422949ef8bf7ce129c044f8ff21",
        "ee0de4e873f26ee25bff7a7c5e76aa480933da010ed202bcdb2505c304877507",
    ),
    "robin_decoration01_6": (
        (371, 829, 78, 88, 35, 91, 128, 256),
        "38425e2eef5b20557610c748c15e3e1b5bea8cfbdb22248d1b27a263ca8ecc1f",
        "54f856f6b10ad977c7e2381984f9be7e56eb6835ec1a7a4eb65195ef34019c93",
    ),
    "robin_decoration01_7": (
        (565, 652, 78, 88, 13, 91, 128, 256),
        "638530a6337d02aad1143bf7ce3380e2a4a92dd25e3b69ca04b55f5d33731422",
        "a651a16fab630ac7a78d6b6fa830141588a0e0f27250bcea093c14e93f294e3f",
    ),
    "robin_furniture02_40": (
        (255, 0, 121, 225, 5, 27, 128, 256),
        "2a03a85ce928101ee641ef1a14a365381010d6b0b74e0f17f9bf82f611d8ab7b",
        "4f220eefb1ecac979facba417c3902fc469a70a576f0f8d6746d328060c53d74",
    ),
    "robin_furniture02_41": (
        (371, 652, 71, 217, 5, 27, 128, 256),
        "e88c0e6b36b356fefa67e4388a1f1a7d6d670943fa3649a70f26a5e4dd369ece",
        "4f220eefb1ecac979facba417c3902fc469a70a576f0f8d6746d328060c53d74",
    ),
    "robin_furniture02_42": (
        (626, 507, 70, 218, 6, 27, 128, 256),
        "8232f211e0c5b740042f5af32be375847a9fbcac91965aa128aed247fb8bbf78",
        "4f220eefb1ecac979facba417c3902fc469a70a576f0f8d6746d328060c53d74",
    ),
    "robin_furniture02_43": (
        (0, 968, 70, 46, 6, 27, 128, 256),
        "1f408b0793f3512e163a9b5ecc07b67870b953b320be6a9ae116bc4b3909acca",
        "4f220eefb1ecac979facba417c3902fc469a70a576f0f8d6746d328060c53d74",
    ),
    "robin_furniture02_44": (
        (698, 423, 70, 218, 50, 27, 128, 256),
        "b42b31c4266648291c0b03c0c4d04ebb9065e1c1aaa01531547115b80af9ab7e",
        "3198e032b76bfdb470f99758c71f2bf415827377c235ad468fc4ec1732421b22",
    ),
    "robin_furniture02_45": (
        (274, 783, 71, 217, 50, 27, 128, 256),
        "77a7d8d8f2a3e66576aea84152db58e9d07bfbe9d853cbf137c93f2b9b6de33b",
        "3198e032b76bfdb470f99758c71f2bf415827377c235ad468fc4ec1732421b22",
    ),
    "robin_furniture02_46": (
        (378, 0, 121, 225, 0, 27, 128, 256),
        "c21f43a2db6785d7df2dd4478642f9b4439b3a1affee3d1700cc05b0b5db27bd",
        "3198e032b76bfdb470f99758c71f2bf415827377c235ad468fc4ec1732421b22",
    ),
    "robin_furniture02_47": (
        (926, 73, 70, 46, 50, 27, 128, 256),
        "80bbe64980a305285de9df2aa40e8a3605e4fa193edb36c5870c93f0d9a1541a",
        "3198e032b76bfdb470f99758c71f2bf415827377c235ad468fc4ec1732421b22",
    ),
    "robin_furniture03_54": (
        (821, 127, 101, 116, 4, 130, 128, 256),
        "90071e8c1e9909bc4311bb1806919b8cc0180faad7524b39e8545aa2cf35bc68",
        "7dccb00036a3633936d58bbf37d82f8855eca0dac08a244ec50d8353ed986eed",
    ),
    "robin_furniture03_55": (
        (661, 254, 101, 116, 21, 130, 128, 256),
        "d230c2d5742db351210cd74520e0a6aa5f7fc4d7ab8423b0b397f7f0470f1f95",
        "59ec5456140a974e3868d9c837267a90b063c617956bfeda7371600e9d69db2a",
    ),
    "robin_furniture04_28": (
        (924, 170, 73, 51, 14, 116, 128, 256),
        "b98229158d24037de60e044050a244ba76a858da483683d25855e119a238000f",
        "8fa989a32aae54105d4108d0ebd4d58a28ebf48b1abc7c0dd460c1e478a83bbf",
    ),
    "robin_furniture04_29": (
        (389, 939, 73, 51, 39, 116, 128, 256),
        "92ae1cc890bef281448d570233568b30dc7f71c767ad5af0cdd7e6b94650dc1f",
        "61c848ba9c5ef2f20a6ac4e5e20e63920922ab263e7aa2ae5f734fd337dfcb32",
    ),
    "robin_furniture04_30": (
        (837, 717, 72, 64, 41, 116, 128, 256),
        "1ae9b823444e93db950ce2aafe357ed307c84e02eebd40db7fbb6b515d7b32e9",
        "0838072d6615f3486f62f8c5f9442cc9ef3b638a395809ff776a5be4b9276abf",
    ),
    "robin_furniture04_31": (
        (837, 783, 72, 64, 13, 116, 128, 256),
        "49dc9e854ad5e47bfc7708f6ad1bec9c95339f5eb625cef593facb3419d019be",
        "b695ef833d06e330192e622420feceb12e30941f5730290f38c2bfcff26f2753",
    ),
    "robin_furniture04_56": (
        (911, 717, 68, 135, 6, 94, 128, 256),
        "f04a233f84298673bda69f3bdb680985a3dd9945316b88b4fd2c6ef49f9ffc65",
        "6fc4d50dc46543231dce2c21547b932547d7a120edcaec0492694142a857996b",
    ),
    "robin_furniture04_57": (
        (833, 849, 68, 135, 52, 94, 128, 256),
        "e1b9f5ae9424d762f76931d53c45ae2d06ea504bd9adeb354b1a243cdc9036c7",
        "f3764c44fabe27b8aa5881b283c36c4a3d14f71b939417144a72d0ae1fbfdede",
    ),
    "robin_furniture_light01_40": (
        (130, 0, 126, 220, 0, 25, 128, 256),
        "9d214ef134f3c9f15628f0af03fdb13f06b3d8d2162e682c44b135b70332a43c",
        "cc859a27393c7614e9c5708fe98243eb44d9e9747758ecea2480dafa606d3e1d",
    ),
    "robin_furniture_light01_41": (
        (258, 0, 126, 220, 0, 25, 128, 256),
        "0c7be0f7c35a61a380fff5e98982aec92f922c6a82235910a4d276e6a5430198",
        "79095549c7a0191f43a2ee7121e846e76358ced1a7b22b604cf8ec7dd38a102d",
    ),
    "robin_furniture_light01_62": (
        (940, 383, 64, 69, 29, 94, 128, 256),
        "e30ccfc58a3cf97474e759495cc80d55ed476ed60c4c417e9f606b6e8f541f9a",
        "b136f165b94f34160e39d1f72f6f7829a0af9727e3f0c9c18cfc543a2d7d1b66",
    ),
    "robin_furniture_light01_63": (
        (940, 454, 64, 69, 33, 94, 128, 256),
        "e3236dcbe6d3a47eba81876630f7be3a00b996d65ada2405a28112d5f87e7592",
        "41502a72586f98884cd7d25f74ab5230aa1f53d0177a989abbe8b3c430135312",
    ),
    "robin_furniture_light01_8": (
        (844, 383, 94, 164, 7, 79, 128, 256),
        "6ae257f2d30b73bee6eeb48dbe1262cfc7d782dcf01c686822ac9d914b60f304",
        "cefbeaabe499d100ba6609303fda075cab014860d4b2cc685a7e04666deb65c0",
    ),
    "robin_furniture_light01_9": (
        (523, 764, 94, 164, 25, 79, 128, 256),
        "1692ed6f2d455ec44d67b55b45191c1ae033f8f39c3433506d68bae06716551f",
        "f77ee2b244ee8f2a92342c1520cb5630757e122187f6052f558a7eb99eecb27c",
    ),
    "robin_light_28": (
        (130, 0, 119, 193, 7, 9, 128, 256),
        "8f80327d2379dae88c5b77fc23c309cd4996f7db13e811fdd3532f839c6d8b5c",
        "86e0e2dfdc8d41cb849ce2fe057b786f9bafee6b6c5a8a949737038c99fca31b",
    ),
    "robin_light_29": (
        (251, 0, 119, 192, 0, 10, 128, 256),
        "d2b4b84c7fb9048b6e7a88864b2e2ceee73a5c663c9029a22f8946816d9c7f9a",
        "936a41b5f34129bd621defb5ee4d0d45c1418192f76d71f46611d40dff055409",
    ),
    "robin_stair01_16": (
        (942, 466, 64, 164, 64, 60, 128, 256),
        "e7ae83d6a6721727a044350e7ea0586e481ae2d8d589e9ee838e0a07ce904372",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_17": (
        (681, 825, 64, 160, 64, 1, 128, 256),
        "ec9462ccff762dcd397e98c34d32f888bed96b1a66c67b1b7ad182cbc7b769fc",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_18": (
        (747, 876, 64, 96, 64, 0, 128, 256),
        "3938b9908255922c4c9fa76973be7a1a05ac9aad6a76599a347d30dc23730642",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_19": (
        (0, 835, 66, 107, 62, 117, 128, 256),
        "be8d7b7882a2320bc9665910ce6feec59ca245a075dd0a8c5fb44726f88e8acf",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_20": (
        (183, 621, 9, 14, 64, 183, 128, 256),
        "b904d8c5c898f06895ce199c81215430f09b10048df862fee7fa8aa7c4d49d42",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_24": (
        (748, 710, 64, 164, 0, 60, 128, 256),
        "b56741fcf4a63a6d7efe193bf6b3eb9c731efe980f633268217202c57881d640",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_25": (
        (940, 632, 64, 160, 0, 1, 128, 256),
        "31713a60cbfe92c9c2155bcf172c06715a2df91ac6233fc8011a569fbcf9aa98",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_26": (
        (813, 918, 64, 96, 0, 0, 128, 256),
        "7fbe40bb8cdeaf21a5a1895da47942d1c81703daa05c40820e4164e708b29015",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_27": (
        (68, 835, 66, 107, 0, 117, 128, 256),
        "3f6b47b468ff7e7e7a54103b51a5abc1f4b32dc47de3ed69aef8ea47ee074e55",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_28": (
        (183, 603, 11, 16, 53, 183, 128, 256),
        "f7574eeec845e4d3a87927b9ba8fa97f7d0bfd16fc534aa8bbd9b6899f008006",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_48": (
        (614, 849, 64, 164, 64, 60, 128, 256),
        "fa2bdb592746072eafa1f3baee455d621f8606766686b233c5d640e1df0fdf35",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_49": (
        (814, 756, 64, 160, 64, 1, 128, 256),
        "e143e3ba4d9086ead7e5a5cf0de8169085ddb9593ecdd28306a972176a2724f6",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_50": (
        (946, 794, 64, 96, 64, 0, 128, 256),
        "4e1f40869020dc925a71a9b7cb1417385f1fcf037f541ffe1d152d7adc63b50c",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_51": (
        (206, 887, 66, 107, 62, 117, 128, 256),
        "f2424367feb95af2e96a009b19ef6c95a14f28fbb8d73b8323d8d402feaaa749",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_52": (
        (209, 603, 9, 14, 64, 183, 128, 256),
        "a4aaaf33b6be7a81e6aa7cbeb10df6134ff77ca0c688b0956ddcf3218e01f761",
        "7d047306860e0a549acb9d0ad849e807f8960be81d27cc37144c4bafc4236636",
    ),
    "robin_stair01_56": (
        (874, 590, 64, 164, 0, 60, 128, 256),
        "a30f55ed52758076469b802041238d8cc0372897ffaf535310b450d883f288a4",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_57": (
        (880, 794, 64, 160, 0, 1, 128, 256),
        "52cacd390f2a0d56b16c1569a306d7c7e93a8f945b5c89cc86f3af675453c89b",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_58": (
        (946, 892, 64, 96, 0, 0, 128, 256),
        "c755b381616501cd2e28d03966b9f7f445954a3870ed8df647f49e68cf5b73e1",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_59": (
        (807, 474, 66, 107, 0, 117, 128, 256),
        "d6fbba0ff7a03bb295c6f96de4fac1ca0f54e732dc88d89f40895c8ccc4bad2c",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
    ),
    "robin_stair01_60": (
        (196, 603, 11, 16, 53, 183, 128, 256),
        "4ff33ef3d16fb07a692990e01d90827a32d2c692f04483aadfc3c22c5afc2813",
        "966f75ab9db8eb550872cec36acc12e1050ac463b7f7b3cf95e5936b09357d16",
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
