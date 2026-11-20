"""Exact original Constown crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "pineville_table_tiles_01_0": (
        (735, 432, 23, 50, 52, 115, 128, 256),
        "18362d39dd2145f5ad2864a8f32d4979b1eed7f79fe2be69ba8d1c5a1defedab",
        "469f3e0772136b98c8530e08ddc62d2e3160d4cbab7ea19f5235f56fd584ca5f",
    ),
    "pineville_table_tiles_01_1": (
        (773, 317, 74, 82, 28, 100, 128, 256),
        "a73eb7593a7c2b27b18ffa23b25dc36ead655de23db7184dd8fa50bbf35e0c92",
        "f5ea4c3c92b9470424c7e8a28299bd87b971339f409f31a359ce19fcedbbea39",
    ),
    "pineville_table_tiles_01_2": (
        (925, 180, 74, 82, 26, 101, 128, 256),
        "ae8b5707dc7e362c51a5de48f3efb1dafc0f135e802dde7ab8d30c93da6aea53",
        "ca49eb3fb7d9f7afe478f0134cf9555529d42c1545430cb7ac038954549ebe61",
    ),
    "pineville_table_tiles_01_3": (
        (366, 440, 73, 63, 29, 121, 128, 256),
        "ee4ff9740eac2ed2b09a417d55fa2bb41c511b5a0d3b7fc43e892fa903f1b810",
        "407f649d3c9f8c888be9b616dcc483e9e696ce163ec83f1a996ad0903708b993",
    ),
    "pineville_table_tiles_01_4": (
        (0, 678, 72, 65, 26, 119, 128, 256),
        "08464ae5840bd46adb65d7a32a7682c47e662c4679c793fec5bdf8704f162313",
        "6725b4027c4bbe6b1a6e5bbd02355d7c1f5876d01eb3c2c07abeef21e9824666",
    ),
    "pineville_tiles_01_51": (
        (360, 813, 71, 97, 28, 145, 128, 256),
        "b790ad8aa77ce5c15f731b2298a09b181b14156781fe2165f64b1d663a4594f1",
        "c0e5267818a45b0c388250c68ee1c3d9dc69dd5b259dd047def51e7e0618d628",
    ),
    "pineville_tiles_01_52": (
        (98, 632, 95, 111, 12, 130, 128, 256),
        "01e6939462081730bc73f5c0e7d5e93dc0ff545efccaa4515669bf563b65b8af",
        "f606c6f42dcad441c8d5fe44aeda4244a04bb055de218ef18b9a18d52184eef7",
    ),
    "pineville_tiles_01_53": (
        (89, 917, 78, 75, 30, 169, 128, 256),
        "f0f5315483a59a80894696c9ef823888f6ce4039271cb7ff43821a92815ced2f",
        "5ad781321cee7a931364bfea1dd3d661c0b18d8f3707e8ae6be862f9fdf2a4af",
    ),
    "pineville_tiles_01_54": (
        (470, 739, 71, 79, 19, 169, 128, 256),
        "ae29a386ed4b8c899e4b46e65ba8df31193bc51735b61a3623490d13dd8d8f37",
        "977d551aae6c62683b4492cd91ec1e13abe7a24ce4b69ca3913d027dda2b4f1f",
    ),
    "pineville_tiles_01_64": (
        (360, 912, 62, 30, 15, 153, 128, 256),
        "eac38c118dff0da1f7f1ee2bcadc38b2390aeb3ecf85e82955b8ac4fdc42b692",
        "b9f84ea5a5b701b0f93542c6512fcaa7a32f72b2e2b2f62fa4c3d1f4c4514517",
    ),
    "pineville_tiles_01_65": (
        (388, 944, 62, 30, 44, 154, 128, 256),
        "eac38c118dff0da1f7f1ee2bcadc38b2390aeb3ecf85e82955b8ac4fdc42b692",
        "17d0dcebf3a047a5363cb3de1cd5aa2446c7bad83b46860ea0eb728a7be53e9e",
    ),
    "pineville_tiles_01_66": (
        (803, 550, 62, 30, 51, 138, 128, 256),
        "91196c424f9adf96a1468d17563d58de8f21f8298f5d8bedb47553ade18e51c3",
        "dccbe0dce8a66b74ed5727bad6f319242d95a5c6e7dbba5b7ca71e34fa4454bb",
    ),
    "pineville_tiles_01_67": (
        (611, 751, 62, 30, 14, 138, 128, 256),
        "eac38c118dff0da1f7f1ee2bcadc38b2390aeb3ecf85e82955b8ac4fdc42b692",
        "01f037ecc1762acf7857dfdf939cb2087b71b49ae2be2a96063008bb5e60a200",
    ),
    "pineville_tiles_02_36": (
        (197, 593, 92, 203, 32, 37, 128, 256),
        "0b0c965e7202c896801751f7a69dc0103184b9d462bbdcefcea042ec23e2254d",
        "160889030d480a15328eaa513a84fb76834e5a516108c44609288ce74c205c3b",
    ),
    "pineville_tiles_02_37": (
        (391, 459, 91, 203, 5, 36, 128, 256),
        "1881c850fffcf3a5d14d8d2acaa3726aa0a876b12740c9bf24ea5ff2c351c658",
        "8370f69c91967fafb2518e3d8a696d8530e158e942fe5a56081d0359874c750c",
    ),
    "pineville_tiles_02_38": (
        (484, 428, 90, 204, 33, 50, 128, 256),
        "42a7fa2149173c54f73e0487889db2b28b327b533818c43d4ef88636f04e8f4d",
        "20597dfcd4bf50dd2e224824741c072b91ac02cbebdbf575e0d1427c0d8ad6be",
    ),
    "pineville_tiles_02_39": (
        (295, 509, 92, 203, 5, 50, 128, 256),
        "e7cabe4fbb9730834c7d1b0a582f88717c112886fdc5ffb500b74468141e956f",
        "20597dfcd4bf50dd2e224824741c072b91ac02cbebdbf575e0d1427c0d8ad6be",
    ),
    "pineville_tiles_02_42": (
        (488, 212, 109, 92, 11, 159, 128, 256),
        "4e2eff20d1ddfe0a521818fdc8afe726a005fb376e0ce458743b3662d208c8c2",
        "53347a54fd60f7a45080c30e01de482107392403b8e8c1f7a81d7911efc9ffd0",
    ),
    "pineville_tiles_02_43": (
        (841, 0, 107, 93, 10, 159, 128, 256),
        "0ae37a4614da38bbbc080f9b7a27b9b25f0a723b1021058e0b240faa15d5603a",
        "15b4747c6f14dbb9a933594a8727c4720ced04bc14de90f4f011a072027797e3",
    ),
    "pineville_tiles_02_44": (
        (681, 319, 102, 116, 24, 138, 128, 256),
        "8db3ce6d7e72686f73eb7d107dcfe4898227b6a8dfd6066a0377a485f3f6d2f2",
        "0b8dfc667351e6093ccf31d6cf033b584486f09ccead5ec55fb93c7b1e08c796",
    ),
    "pineville_tiles_02_45": (
        (785, 330, 97, 116, 6, 138, 128, 256),
        "c77b982d1c2889785f7220e393c8037147ffb8a9b2378cf65addb34075622ddd",
        "ebf94fccd5736ebcf4009436ee78a3c60f7324b544bfbf8e5fe3d39e1be30930",
    ),
    "pineville_tiles_02_46": (
        (576, 319, 103, 115, 5, 128, 128, 256),
        "e0d85da09aae7b0f84945422c65164d1365e5813f12a422d6b75515c9f3fedc7",
        "47a1f2f5a6a4d41960918a5f358f3832b4ece6d0be6c5bc60326b6969eff87b4",
    ),
    "pineville_tiles_02_47": (
        (884, 330, 97, 115, 24, 128, 128, 256),
        "abc3c96340d91a42ebc1baffe56e609dfd1e51d48e4c39ae07ef783751a36215",
        "3717a15527498d53163f1a58ce4d5d5773e20ed8eeb8a635fee8a9f8000cf531",
    ),
    "pineville_tiles_02_50": (
        (356, 325, 109, 132, 11, 119, 128, 256),
        "83dec45907e3c4886c8e9ab0e7fe8b8102da79507d3b05042ea0f8ec64eda026",
        "4769ec98863fb5cd612acc72c441f3d4a68426b2eb147db73b986af57123d70a",
    ),
    "pineville_tiles_02_51": (
        (732, 0, 107, 133, 10, 119, 128, 256),
        "e20cb86c9947599f7e5bf2685dae6f0678853d62993389c2003a63e09e8def13",
        "372e4d043b6ebb77acdc1f40ab360fd14261d5ed8d7f90edacabfa5ac6fb0438",
    ),
    "pineville_tiles_02_52": (
        (831, 212, 102, 116, 24, 138, 128, 256),
        "7f9f89e3063cf8d307cc66b9587c242fafce137b69ea9568c55ca7353fba8992",
        "82743a5283f6a215b120d1f8abaad04131ee8008aee6b102e9c2559c523ffd3a",
    ),
    "pineville_tiles_02_53": (
        (197, 475, 96, 116, 6, 138, 128, 256),
        "e328a58f026bd79f6626c0847f0c92f0b5c1bbeea9f108aa1b24638485457375",
        "01063706bb97e30ecfbfb9759ad59fd361cfa68bfb94501f708cec1b937bc597",
    ),
    "pineville_tiles_02_54": (
        (841, 95, 103, 115, 5, 128, 128, 256),
        "ab5f1ea1b39c5794d23ca791a1c81a48ad409cbd57437a7f889964419b461e34",
        "a09e7caeba946450137bcaf5bf903eb272cf47b4ebce293d4852ebc67f8c086e",
    ),
    "pineville_tiles_02_55": (
        (0, 477, 97, 115, 24, 128, 128, 256),
        "69e77d1e8d7a9b62a24bd7164a6cbf01ff0752e7d4a0b98cdda8b9adf1dfa35a",
        "03948220e6e1b964c7f298fcfb4ac238aa7af1636bfff237f163aec86b4912f2",
    ),
    "pineville_tiles_02_68": (
        (802, 582, 61, 167, 47, 0, 128, 256),
        "d42027fe49c6757be2f2ff9b423a2bcd27f5c10465dcd49b5a2b6b37426e1f44",
        "28c9b2fa0016e8bcd1c199bc0af545cca3e4c70d508c165bebc10779b893e7f7",
    ),
    "pineville_tiles_02_69": (
        (941, 447, 61, 167, 21, 0, 128, 256),
        "11cc961724e46381dfa22d7c3d718748ff947e3a9c07ec793ab424c3ad7b75e7",
        "13f53c366c80ad8f77635f701b5875c9d78682aea373f48f119782b2e639cbc5",
    ),
    "pineville_tiles_02_70": (
        (725, 631, 61, 181, 46, 0, 128, 256),
        "635009206f9b3639e1b7848f825fca1ffc2ce15d28d40ca8e5e4ff9c96efea40",
        "553c7db29721e7dc4030999d04db486401fefdea9bb22bf39e06eae64538d6b6",
    ),
    "pineville_tiles_02_71": (
        (569, 799, 61, 69, 20, 113, 128, 256),
        "5af721a33ab8afb87ca067e0446872029c8586d2ca3c952db22e81b3769d7e18",
        "974bebb796b409c34a9d18f6e769946807a12221caa1173e8fafdee0f0ea5f7f",
    ),
    "pineville_tiles_03_40": (
        (779, 0, 113, 138, 3, 118, 128, 256),
        "34eaef3785125bd8d4af82bb83a6cb8c52c67239c58bdfe999fa36fb3c7dd737",
        "54154a08ed884620c067fdfc4f4a1c557dffc0342b077c9f891416c0967b743c",
    ),
    "pineville_tiles_03_41": (
        (649, 101, 115, 138, 10, 118, 128, 256),
        "56a883c8521215108d19a59dc9618cfb3fc165330ab631fb64591ae16c6a368e",
        "20a0c126f1e2d1bcf5bd9bc1d1e73bb344fdac0952a4bb7ac50af4ec6015d63a",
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
