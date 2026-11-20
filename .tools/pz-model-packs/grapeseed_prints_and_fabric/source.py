"""Original Grapeseed print, fabric, and book crops and property signatures."""

from hashlib import sha256

SOURCE = {
    "grapeseed_wall_art_01_0": (
        (759, 761, 56, 95, 10, 53, 128, 256),
        "039f198f3e3bab26699d8fb115e1d28a9bf1e0f3cfbfc39cfff7e5e32659e22b",
        "51ea85d854f0f35e1997a3ed2c8e4bd67bc2c0fdbb5c43df92f43a3342307d6c",
    ),
    "grapeseed_wall_art_01_1": (
        (817, 776, 52, 94, 2, 59, 128, 256),
        "fb664cb40957e4c21398ef5e3936b0ade160d275b70624506e802d342aa92b49",
        "d83752f56ca4b8022768f2d4a4ae1779bb516334066f7f52d5de1065beb1b943",
    ),
    "grapeseed_wall_art_01_10": (
        (834, 670, 57, 104, 63, 43, 128, 256),
        "7238cd7fbffea95263bd81b5de27c7ae4d5c125a65c5d44cd9d4381db7422a10",
        "36f680c5d738621a6d2dcfa34b20bd949eb95a4f0cd830088eed6d4d2276a490",
    ),
    "grapeseed_wall_art_01_11": (
        (301, 757, 72, 92, 56, 47, 128, 256),
        "c79d6d875f3879dd4ffac958bbd025bb1ac1c029f21e5b057c34e5d52aef399a",
        "63d206454e1e9ee82a795096c866dbaf3afceeef4eb4d980844e9ac762f2638a",
    ),
    "grapeseed_wall_art_01_12": (
        (712, 613, 60, 92, 7, 54, 128, 256),
        "8c61af142f0ab44c881624536b475dacd2754e38171d74b4491a220ad3ffc229",
        "3fb335031c8542aa235733e99351f8c71fc51d7691f073907b2654078ac4734d",
    ),
    "grapeseed_wall_art_01_13": (
        (674, 813, 56, 101, 3, 53, 128, 256),
        "7a7347d07291e15a827201465858d92594dcda247426d68aeffc7ba5eab23634",
        "6a022820cf4726ddf56fdf5255057e88bb10652777cee00316c5b4504ed6f039",
    ),
    "grapeseed_wall_art_01_14": (
        (0, 989, 44, 25, 41, 144, 128, 256),
        "3a514ae0f591c5261b43495cdf0026aa76418c6914e6d880a951f5164418e816",
        "9958a3639b743bfd4007fb420eb3972cfc96cbe77caadbde81305926517a29f3",
    ),
    "grapeseed_wall_art_01_15": (
        (469, 155, 44, 30, 39, 141, 128, 256),
        "bb269479578b95e0943f19a3c9212005917d55f729d74d69eb43304b1759327c",
        "d2c95c47b07f314fd8dd054f999ca40f9dc8c3f60cc1f657e72d05b87a8cc098",
    ),
    "grapeseed_wall_art_01_16": (
        (904, 477, 59, 105, 64, 53, 128, 256),
        "324c03097cc90d0af758f9b8f67da3ccf840274d71538edd2655d9a0fc7169e9",
        "0d061172739d4a6b4f4b2adfe320097fb3e0a068f3c31c2157abca2eb490618e",
    ),
    "grapeseed_wall_art_01_17": (
        (841, 482, 61, 91, 59, 58, 128, 256),
        "d536acfab921bd18b4f7e1018090de4a62398c99f3d2312a50b418baa17b1694",
        "d26dfb8803b63cc71a2368c5a3d9eab367061d9fad6f0e05b855866ad585cd06",
    ),
    "grapeseed_wall_art_01_18": (
        (774, 668, 58, 91, 10, 50, 128, 256),
        "afa66b16d5c31b19dde5d9f93247dc16cfca90e38ae1de041824eacf10ef5699",
        "d835e1cbf87837b3f13ebc45f560c1f640e2f0134fb0ca7dd1907a73daec2c16",
    ),
    "grapeseed_wall_art_01_19": (
        (614, 789, 58, 102, 4, 48, 128, 256),
        "ee8e1583ee02b957ea638f4ab45d8fe3d1ae5e07f64a3a0c241044462f680752",
        "3f799bd6707d93d40cbcfc0d822fed0ece94b2d2f50bfc9abbaeee0fa19e2bb0",
    ),
    "grapeseed_wall_art_01_2": (
        (893, 677, 54, 95, 60, 57, 128, 256),
        "244fd69e642920de805e278738fa363d2a4455989ceefc709d7460203e281cb4",
        "f33d6543a1c2ccd601feab987014a2da499b2a79ed2f051af2a44e1dea3b9f49",
    ),
    "grapeseed_wall_art_01_20": (
        (637, 682, 60, 105, 60, 51, 128, 256),
        "f6503d4af18db175c6acfb05188f83df07d555dcda98a88d453b4ae6d27a800c",
        "88b5c2731204ed26e2e39481337ce24a4e5543214e5ef210fee6253a30850343",
    ),
    "grapeseed_wall_art_01_21": (
        (552, 788, 60, 90, 56, 57, 128, 256),
        "f4bac728f7fe6f053abd48890a6f5aa9ba3f29f07f1cc735cd65ae101ce113e3",
        "25e2a5a029bca1de220627c67dfd82bffbb0bc8155e1210b0fdb88b875d1ba82",
    ),
    "grapeseed_wall_art_01_22": (
        (960, 603, 55, 90, 14, 52, 128, 256),
        "0d6c9441234ca1b47c429502a37b0c6220b0c41b3a5089cd8c7cc53de6106a08",
        "015583713ba29b9fb681243db722f9bb1481a6bd9cdf836d7062604f4c8538b1",
    ),
    "grapeseed_wall_art_01_23": (
        (469, 829, 61, 103, 5, 50, 128, 256),
        "7fe95108dd3f29f79866c99dc1977096db1ae152070457fbb2e8708843ca66ab",
        "89b790112830d467254bce45f87939989f542ce564b540b7fdc1f52d944b8a0f",
    ),
    "grapeseed_wall_art_01_24": (
        (699, 707, 58, 104, 65, 49, 128, 256),
        "c4a83c4193967cb691d19c2077922b945dbacf519624726aff15eaec016c55bf",
        "709213a6775bd2310668959775119b93d42de3213a8415c9802b6c2e41c5d976",
    ),
    "grapeseed_wall_art_01_25": (
        (777, 482, 62, 91, 58, 54, 128, 256),
        "2fc6a2ebacfa4e2b26a652ea5a17fcd38e97b56a65e250d386e08090bbae5653",
        "cca101dc27b99581dc4dd29c98e2e33000bc91f513941ffbae6e1cf32fdb2f12",
    ),
    "grapeseed_wall_art_01_26": (
        (900, 584, 58, 91, 10, 51, 128, 256),
        "2427ab2b15f1c1c33d587e99b7123ef5b9679a76c4e0b76157e58c5689707234",
        "bfb3ff386492ec2e5ba804c25341181ba27f5a8ce8624d2438d9fa4b97836bdf",
    ),
    "grapeseed_wall_art_01_27": (
        (532, 880, 58, 102, 4, 49, 128, 256),
        "0838120b503728cc634f57199e15bd484fc2c923d36fd2e5af5fd3b509423299",
        "3938e9a68f01e05ceb322e5dc113b99bedfd24ce41f545c88606d58d899bb549",
    ),
    "grapeseed_wall_art_01_3": (
        (651, 916, 54, 94, 50, 52, 128, 256),
        "665fb930c3e6a468c9282314353835a10660fe2e55a1e09488355da603deabdb",
        "be25750a42927dc2b3bc6fd08fc6ff96ed0b99b25083ea115a2f817a38428129",
    ),
    "grapeseed_wall_art_01_30": (
        (751, 925, 37, 87, 78, 58, 128, 256),
        "da9d8608027d3f502a9d141712fdc74d5bc8165b4dceac29a1c9fe4ebabcb5fb",
        "f156da22156c27340a28ecc8286e29dda5fac2f90cbe0de1e8f72bee506c3d73",
    ),
    "grapeseed_wall_art_01_31": (
        (790, 872, 37, 87, 12, 58, 128, 256),
        "1ceecba3c23220d3f11c2cc7967e501e409cf1a9c66cffa14e11824a6216a140",
        "6880990012ee3f9ff71e1b4ca4adcae289b84336a10e579a08879f906585ae2e",
    ),
    "grapeseed_wall_art_01_32": (
        (99, 983, 43, 35, 48, 134, 128, 256),
        "55297c49652b295ac80cc93ef854de9a583ef6cf03a14479caace18f50b53151",
        "9a779376acb85bb890962d9ff55230427800251fb837ded0974c2db98d224d7a",
    ),
    "grapeseed_wall_art_01_33": (
        (178, 951, 63, 49, 59, 67, 128, 256),
        "dc8089a0be37f30c3f2738bfd0102b7ad35468eb0eb1781d6f34f74aa54cbfe3",
        "006c63af3bfba8d12a26197d4a2c756d2e121bdd4cd6276aaef85599fa9fbbfd",
    ),
    "grapeseed_wall_art_01_34": (
        (441, 953, 58, 45, 4, 70, 128, 256),
        "495b69cce84245d6791a49013bb37986d9a44e42eb55baf731efa10a812a8374",
        "00f328a0fddd98e41691fd16d0b6c5ce6d94f111930d40b7f100e329d6a3a8a4",
    ),
    "grapeseed_wall_art_01_35": (
        (252, 935, 62, 48, 66, 71, 128, 256),
        "808aa2660c2c295bdfc3feaa2d35e63a8c9af57191e8713eca5343fd5b53b8ee",
        "e8818fbc10d1214f2569dfc444891e61c56403d05ec2df6c208b57d7f4b1c5c8",
    ),
    "grapeseed_wall_art_01_36": (
        (379, 953, 60, 47, 3, 71, 128, 256),
        "50bfc804fc851c129e13d77878416182092cd279d8e2794ecfb1e0777d74a18a",
        "eff476dcbb0f142968766f5015e3bd8de2b100462ff59c2e125e7896d91372d4",
    ),
    "grapeseed_wall_art_01_4": (
        (494, 559, 72, 134, 6, 20, 128, 256),
        "eaa89c4b09ef854fbe74ec71913572a365e15fa2694e1072e9ae5a1f086a5c90",
        "602095a2d7a957b15658d4856d1c63f258cba9058a134f7574d2d9ee5d4410a6",
    ),
    "grapeseed_wall_art_01_5": (
        (712, 482, 63, 129, 14, 21, 128, 256),
        "ece4031c6473b38e0719cf43cc741c7eddae1f9b98669318f5560d7b06c2f4d4",
        "e7961e1323940f9dad07a694c1fc7806c05184f89a66b6a36acf69ced07b931a",
    ),
    "grapeseed_wall_art_01_6": (
        (481, 695, 69, 132, 46, 18, 128, 256),
        "34efb42a66e0caba702eb8f5370213640aa3b6704d394ab78e68ab4d43b32d3b",
        "09a8846ddd17bb077d7f3837c777a0eb32ba594af9a01b906030ad7c7014284f",
    ),
    "grapeseed_wall_art_01_7": (
        (642, 549, 68, 131, 51, 20, 128, 256),
        "3450b29c321513fc959862d26a5c5b5f7838c5d77089df462ed3bd54d2e968ad",
        "49cd53659938a41e436bddde4eb5be07127961685a24b95d74f8480b1749d1a7",
    ),
    "grapeseed_wall_art_01_8": (
        (965, 477, 57, 124, 68, 21, 128, 256),
        "3b90ae13ba229dd84575905a3ba9efb2798b4211bfe3ac17d789b6246ddeb628",
        "89f60e8990a9acb4ac2f2d4d4df2be1657f383dfcbebef1d52bec74a8621d918",
    ),
    "grapeseed_wall_art_01_9": (
        (592, 893, 57, 124, 3, 21, 128, 256),
        "5668c4ef3ccf51f6e83191279e72fb2d7fc4ff91d178fafc75d7d826f16a77ec",
        "0033ce0e410cab46fa43d7ae4b75b3dab436ce1b907c1e327a8801170d5d1a63",
    ),
    "location_garden_goods_02_60": (
        (352, 888, 29, 29, 21, 135, 128, 256),
        "2f1d757677ed0bdd5dc44a3d7982407e09fe4769dd3322a0203dac78b2840e0e",
        "27346d03488cd76ec825e5c9584a98238be02b4e169425247689b84119c3234e",
    ),
    "location_garden_goods_02_61": (
        (824, 418, 29, 29, 82, 139, 128, 256),
        "dee04ebdfa5428773cacb70385aeae9c6ceb3cbb8de041c70a7b942faa11eaa3",
        "872a497091ee6b4151234ce435cb59a664b7390e9874391168f93dd6e73dae93",
    ),
    "location_garden_goods_02_62": (
        (824, 379, 33, 37, 25, 133, 128, 256),
        "500d5469b40ffbded7a5f5d77e210f88a8ba9cc2a388b875a94f7488f6c0f88d",
        "ee27b6a9a07bd03c6a4cda482d63cc7bec5a0d8b4050aefd8933cd434140a6b1",
    ),
    "location_garden_goods_02_63": (
        (988, 212, 34, 38, 69, 132, 128, 256),
        "e500bb4ec9a6eae8ecd68d6274f939f130da8c460b4bf5ecdc82e58507c99d5b",
        "7251ac419452b0350145fe31fb45c0f450640500431d83c06567c53b5b0d16ea",
    ),
    "location_restaurant_cheese_01_16": (
        (260, 0, 126, 64, 0, 192, 128, 256),
        "76dffc56b93ed834fe911b2a1561fdc150deaaf1fe5aa19b4cb3f622c7945680",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_17": (
        (260, 66, 126, 64, 0, 192, 128, 256),
        "b0acf711d3a8c8fd6584f284c5f17f8a3accf51b75c65c26ce40e30ac38c01e1",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_18": (
        (260, 132, 126, 64, 0, 192, 128, 256),
        "914d042780411006e71fa4e8f1deed33b4e6b85cdf9b1f510839919089513164",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_19": (
        (0, 255, 126, 64, 0, 192, 128, 256),
        "f7a2c7da180725734e31512680673025f1e429c78d419487e6e57447202a17b3",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_20": (
        (0, 321, 126, 64, 0, 192, 128, 256),
        "d941eaa827ac424c128e941e201bd0a0c05b24352283490a195aeeaedd0445f4",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_21": (
        (130, 198, 126, 64, 0, 192, 128, 256),
        "9369017c6857140108bb805977e67d680450ec49b0e39487b33a9a8f962c373d",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_22": (
        (0, 387, 126, 64, 0, 192, 128, 256),
        "04b43cf52ec34746c0b4f1dfb5ef1c4e96d52b52c1167462773bbe3abf757949",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_23": (
        (128, 264, 126, 64, 0, 192, 128, 256),
        "4766dc40f1f97922be3fa1613d692afb4896f3e61730cbdb859458ce5e459e35",
        "e693d10e9af2553b26ac8b23e73f4014b67af4f601b72edff545893f7ec9ae22",
    ),
    "location_restaurant_cheese_01_24": (
        (634, 913, 43, 94, 9, 57, 128, 256),
        "9ba8b1dc8dab1973780f90d55cfeaa5aed08582bb6ed2585a0df126ec7d99c62",
        "e69f71ee69e8879fd8e219efed2d79de7c3d358ad7b0029bbf8b78e17fd7d595",
    ),
    "location_restaurant_cheese_01_25": (
        (589, 913, 43, 96, 75, 56, 128, 256),
        "fb7be74c04ef08d0881919f7783e889e952b1aca1093322d33a765aa012591ce",
        "936cd8a69a1e674ce6521ebfd5a2c0eca8dc770a16bd36e554b4618318a5cc22",
    ),
    "location_restaurant_cheese_01_26": (
        (745, 764, 46, 105, 9, 47, 128, 256),
        "2d5f6ff2cc103c9d34f6e429d3cd2e9bb2cd3f8a35863fd5fcaf7531385f2016",
        "d1fcc0ca22b3fe2dcaf5a6e952fb9146f6d0d3076262201b56a0fde1e1ff3c21",
    ),
    "location_restaurant_cheese_01_27": (
        (934, 560, 46, 106, 75, 47, 128, 256),
        "df0439a3e936ffdb991f36a3fa46b501e94f80d1bebf2936215bab8dab0c9379",
        "d1fe6a8f29ab8832039b08bb3366980fc7bbad886f338d01d11294a728a3d05d",
    ),
    "location_restaurant_cheese_01_32": (
        (296, 889, 62, 114, 15, 43, 128, 256),
        "a7028539973e86682e1513c3d9f315644d502f7da443d4666333adaf529f0f9f",
        "34b9726f8e719a28bcd9239938ac9881016e9fa14a0057a00218780a5a75ee81",
    ),
    "location_restaurant_cheese_01_33": (
        (530, 837, 57, 114, 13, 46, 128, 256),
        "fb5b4a27c4294b0549cc22ec5d77487ed4ce921b5d7880a210188fbb5aa3b018",
        "9c97951badbe9b53337ba8afc48faa35a7bb390f7196201ab57b87430d8a87c0",
    ),
    "location_restaurant_cheese_01_34": (
        (876, 561, 56, 99, 6, 64, 128, 256),
        "0e9a8c77d91044c72baeec2ad583a8137c5919e855666516c8429efa530b99c0",
        "12f679d2b9f6aef8aa5aa5f960eafbd59f9617062440678a05576bbbf85cfc96",
    ),
    "misc_street_details_01_14": (
        (166, 871, 64, 60, 4, 128, 128, 256),
        "e414f8f67b3b8ee9374d5e352e22bba0aefdb627264c9e3eae2ee0f1cbf430e9",
        "b02600f32074ea35c7df11615e58852d570c98fa79101b3660ba0a66f6d75d94",
    ),
    "misc_street_details_01_15": (
        (83, 897, 65, 60, 58, 128, 128, 256),
        "9c04ec44d667b0e9edeb67fb4f76265bbaadcb272716deefabd514852627a46e",
        "4779767c0e19111bdd83082d7349efb58c056cb90381f51da98446f465d401c3",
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
        raise ValueError(f"Audited Grapeseed artwork changed: {name}")
