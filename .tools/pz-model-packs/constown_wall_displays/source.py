"""Exact original Constown crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "pineville_artworks_0": (
        (820, 661, 55, 118, 8, 27, 128, 256),
        "84d63e15fc57a67219f6280547706e5e74ac1650a81ee37386e6a15acc6a74bf",
        "7befb260a10fa1b02e37b2a9c57e21835cd91eb2647c5e2cdeada411a6b2b41f",
    ),
    "pineville_artworks_1": (
        (761, 625, 57, 117, 65, 27, 128, 256),
        "01e0fb3e7f34f87848040bcbd015c1b4d31697d2131ffc5639d39e41366a014b",
        "880324488460fbfba7dc3b789edabcc6416cf1ed899e2556aae2f962073c68dc",
    ),
    "pineville_artworks_10": (
        (741, 384, 39, 79, 11, 59, 128, 256),
        "3a2c0eb14c2b98d96eaa92250254c5d64c8d6dc43d7c25420c082892a9142fc6",
        "1d2d069e6044312b767781e488b3e99dcd521a12f155445cc9ae31939d81d8ef",
    ),
    "pineville_artworks_11": (
        (356, 906, 39, 79, 78, 59, 128, 256),
        "ab02b602ce70fdd8b211b78e4aa5b42e5d0e9397edb0a7b85ae2fe725da87e07",
        "a77bc04b1e33f0b0348820d5fb4790187a0692882c85cb2d879c5d0ad7ff254e",
    ),
    "pineville_artworks_12": (
        (397, 906, 39, 79, 13, 59, 128, 256),
        "c21eae8b8d8476005f08080249b5c95b507cac0772c8fc1fe20af693beac5b7a",
        "cb56a232849300156d95a59d0af06ab1d6fa5fd8aaa2d1be2e8e502ab59babae",
    ),
    "pineville_artworks_13": (
        (975, 349, 39, 79, 80, 59, 128, 256),
        "c9995d221098b1bd90bbfb273f71478bf3453a692023fb0ed93b0cd41fbc8870",
        "b42d264acfb26549e0b8a9d907b10e6fa260f4dfd009b9fa644319db1df0acf4",
    ),
    "pineville_artworks_14": (
        (438, 906, 39, 79, 10, 59, 128, 256),
        "85098e5fd45b823ff70d8af97fe09b23a3b566b1cb1930c1abcf5d9cd15f108d",
        "5b24b50816d95e55203a7879503ff2809a5b9bef76b648fee4e35587f499a723",
    ),
    "pineville_artworks_15": (
        (479, 906, 39, 79, 77, 59, 128, 256),
        "ad2927a20c0cb95e63d2a0f9f8152b4bb667f7efea3bc2961e304c4721f7ba43",
        "56f62637de84c50807a3da4d54b93d11781f0534c74ea6a9b821da2612d86487",
    ),
    "pineville_artworks_16": (
        (748, 744, 55, 118, 4, 35, 128, 256),
        "0bfae3d5cf82910954935d920bef30b9150c8559d31461d1f345ac165797a11d",
        "0607fef226bdec6ee1bdcebc4ca720b66e663a538b4016b599b8e24211ab0e20",
    ),
    "pineville_artworks_17": (
        (571, 776, 57, 117, 61, 35, 128, 256),
        "c2301c9319a532d865d6af40f2e4d041e4c34ab02b5621815e916b4bb95b12a2",
        "8cab51bf531fcdb73c1ba7c21c21b70127a9f29b54a27099239fce527ca43a3c",
    ),
    "pineville_artworks_18": (
        (877, 661, 55, 118, 11, 35, 128, 256),
        "6d1818d98cefa310f8f0f6573635fea5cb305a6c013f8ed438f80a9a49ec686f",
        "251a98b0ec69a21a0aa9ab621d22007f37abe3e63d3d4e927881d55aa476fda1",
    ),
    "pineville_artworks_19": (
        (681, 688, 57, 117, 68, 35, 128, 256),
        "9e0a161ad6f873834f92ddb7630189b26d00affc88c116dabde3cbe8fddfd82f",
        "dbf77fd34e18d068dbfc993f7a7731a9ac1cc009d0f5cc0214534df0b6c7af7c",
    ),
    "pineville_artworks_2": (
        (862, 781, 55, 118, 6, 27, 128, 256),
        "373a2fb5e83e41bdcb2d133cbc63b826c1dd28afbbbf8f5e8920a383a828a26a",
        "f6ef4d39a8cd549b3397d30dca16a642e3b355033b2dede14b08b31630f3543e",
    ),
    "pineville_artworks_20": (
        (934, 661, 55, 118, 5, 35, 128, 256),
        "871249041005b99e4f80b5fbc176496a8ef071dc2f39ba498d1e9897efe8198a",
        "0a749eb379ad6d35af46591af081ff77273fa608cb70b3f30a1dd40eafda9cb4",
    ),
    "pineville_artworks_21": (
        (838, 542, 57, 117, 62, 35, 128, 256),
        "5cb54b62c3d51415ebadae0dd0028b5ce5b4e4511a92cafff9c4dfdf6a8e84ea",
        "6040dad73b7e36dce694279babcf80ca70f8337fc95a92159ec8d5de647b0e13",
    ),
    "pineville_artworks_22": (
        (805, 781, 55, 118, 10, 35, 128, 256),
        "da01f12d052fb159450875e537de270418397545a0f9bc255467d7f0f8e73015",
        "1709ed97e66ac73634789f6505b98fe69a26b67436da4e0a0ffe8529c2f18c8d",
    ),
    "pineville_artworks_23": (
        (897, 542, 57, 117, 67, 35, 128, 256),
        "1b691da8af3323be6537d42e7a38098d623f29e118427e08a660e7ebcc05b8cb",
        "f261e2dc4b3b5e68c748ad19565714b0e4c84f42a8363d2dafd9aa0ac2ffa636",
    ),
    "pineville_artworks_3": (
        (630, 807, 57, 117, 63, 27, 128, 256),
        "6314fc18fafb28a770289891dfe6b7335e07f7c2ac2c4be5206f251ee2c1a2e6",
        "96237d44107fa6ec6756243baa97c2e3d6c5b830120278bed73ef0b7c01f8a32",
    ),
    "pineville_artworks_4": (
        (919, 781, 55, 118, 9, 27, 128, 256),
        "924a408e837de01aaf37337ff73aa365682f8e4d79c67e7cfdf1fd9c4df03602",
        "70559fc97f80642a81ae9e9710c4fde2e5bdb27f278add3ff5b72e7ddf473ff0",
    ),
    "pineville_artworks_5": (
        (689, 807, 57, 117, 66, 27, 128, 256),
        "fcea35d10b8d2dce7c4473363b54f732ed5dabd20bd259e700bd33746f44fbdd",
        "b425182dc3046495f45c0d311328c545471a296c29d94eac3d49ec1d53625f20",
    ),
    "pineville_artworks_8": (
        (630, 926, 39, 79, 12, 59, 128, 256),
        "b0e9d5b35d2a52d28d0d3c35efe6160f37b6cc56c2b1188f9acd0fe867fa269a",
        "ef787e3ac84519b913f3c12a154b41a97a971cf0957fa67aba08f0126c31c1f0",
    ),
    "pineville_artworks_9": (
        (671, 926, 39, 79, 79, 59, 128, 256),
        "3a6b5e6588e7edd79513ba7f474b7e86b99766cd570c87228eac36f28f5e9d54",
        "0aee529c0175f25a02aacd34aefc48746a441c8c994fb223767223d61475d400",
    ),
    "pineville_signs_03_13": (
        (562, 396, 64, 109, 59, 118, 128, 256),
        "a283bd4f362205ee2c94b36163929793bb4d65d84fdcee3ce7ca8e2280636f6b",
        "532ca745ea2ba92da33efd3f4d37992c9920cc83acf92426d4b1345f1d57a71c",
    ),
    "pineville_signs_03_14": (
        (197, 710, 63, 111, 59, 116, 128, 256),
        "f621b5e54e015c0bb4e046a2c7835d22b763f09ddd7f61dab32a370d6f6b2f19",
        "f80d6b6bbea8d275eb652accef0f01d318ad36880574922497b81a6b602c14ee",
    ),
    "pineville_signs_03_15": (
        (958, 0, 64, 109, 58, 115, 128, 256),
        "23f2d57f1f46071ed318194a60d7f8d62c910a7d43000d08f6ecfd5b760c9da5",
        "6b10663871815aeb1fc091379f71328b63fc175933f2b0a61f4e6c05946e032e",
    ),
    "pineville_signs_03_16": (
        (760, 192, 64, 112, 54, 125, 128, 256),
        "48b11b6f6413512ec765f924b0431903ac57453afa008c4b394238363cd5c63c",
        "3cda0a748dd5aedf96758b0ecfcb4d7f782e9ec1856ad7b702c74d7c14d22c51",
    ),
    "pineville_signs_03_17": (
        (66, 644, 63, 214, 54, 42, 128, 256),
        "b47fe8a2b6be5f999b54e3236ee712f7aaaf399c1acd652245e6f35300d60fa4",
        "255e68ae1bde08e49fc86e466bffa12b83d9b47d63e12fc639681b1df23e1730",
    ),
    "pineville_signs_03_18": (
        (291, 130, 67, 234, 48, 9, 128, 256),
        "ac56813c921e5a80caa1cd7e78a205b61f3fd3a60952b2130680ef4315f1a2bc",
        "7681bbe30a91b32b6d079444f577b7a940fd0d739378d084e32b70e32aad2b91",
    ),
    "pineville_signs_03_19": (
        (360, 130, 66, 222, 51, 1, 128, 256),
        "58e21192fcb22e35896d5c05990796b00b9b328745e29fdd68ec5115754ecc22",
        "f0dc871d5a6eaebac5d2a17d7538ac0324ca123a25b4717dd77db3bb19d3ffbc",
    ),
    "pineville_signs_03_33": (
        (665, 742, 56, 93, 68, 132, 128, 256),
        "f9052c5e6c0b9a09c61a3856683a55778d2b5e6ca3b6143ddee806054b3248e3",
        "b700c751dd547a6af379c518f6dd17afcfdb4ae96c317af61d29b69d3bf1caf0",
    ),
    "pineville_signs_03_34": (
        (411, 500, 63, 97, 60, 127, 128, 256),
        "e2995624bae6906529ea12d8db76176837794c526c2ae5ca8bb0d510cbaafe7d",
        "aee6b8991dbf171254e6312593b46ebabfd7999ca94cc5eb39d4531ced3afa01",
    ),
    "pineville_signs_03_35": (
        (938, 568, 55, 90, 59, 127, 128, 256),
        "63d64beb2e13d037b36468ebab9e7d1450e18c8106a8a6afbe41bc0f72350b1a",
        "25ef1f08b53147c0a3f290c79e0c2449c9d010706802da1835d1dfc78c5d0463",
    ),
    "pineville_signs_03_36": (
        (880, 568, 56, 91, 68, 134, 128, 256),
        "9a75898f50343cde09de847335b407cf0a93a5422e9a48bd273f75b6345ad2db",
        "1cde2679f99a461c28e4ccdcef29d60469e27fe8704126f97b08a46271507556",
    ),
    "pineville_signs_03_37": (
        (494, 444, 63, 97, 60, 127, 128, 256),
        "067da70a5ca85f11fce962e26381c4a8a24d5b01166b2efde75e83b7001c5b57",
        "0ad0592f4860cd12bfbf9ecd15bb6d59a9793a0af280641fbc7e5a4953999c23",
    ),
    "pineville_signs_03_38": (
        (696, 837, 55, 90, 59, 127, 128, 256),
        "b70eb08e1ef10054368336613247644e18019aa578db5721f06b60845c42a564",
        "36053249389fc1d0f8a4556501ea99100eedb4d354c91ab0ddf891f8fd076657",
    ),
    "pineville_signs_03_48": (
        (980, 660, 42, 86, 81, 150, 128, 256),
        "da67b34ee56c4ced18109a37809573fd088cc88b60b72821de45c55e70c77362",
        "abafbb3a791b2ccf9e6c44ed6b4bf64cf8edcc3a32f114411dca8942c62d176c",
    ),
    "pineville_signs_03_49": (
        (826, 271, 64, 99, 59, 137, 128, 256),
        "3425b8f8fe2455690889b96350a1f0daace56b8cc0d57c60e48ab6e7bf8cda21",
        "c11004b2fa8385fa93de861e6c4c2b73eb2756b5b4daa47eaec66d1eb1c63573",
    ),
    "pineville_signs_03_50": (
        (65, 860, 63, 98, 59, 137, 128, 256),
        "cd43452496986dfeb16d198bdd3a1735351a6c0950166df51f7805183412bd84",
        "9b83f6a83c3eba1e4be8f8631a6329b2780a5984cf51e164df4f49c0d313b47e",
    ),
    "pineville_signs_03_51": (
        (809, 822, 51, 90, 58, 136, 128, 256),
        "2ca24bcdf9e80cb6b89f3cdf1fc0f6968ad7fd8ef8b3028dfece1d7e1b1dde56",
        "9f548d1945846f19cfed59457141ba5078478f065992e99be97ba8cf892dd286",
    ),
    "pineville_signs_03_52": (
        (862, 822, 48, 127, 72, 70, 128, 256),
        "c5ad716077ffffea5945c796d00ae3721acaad53471356d4e6232c1714f4d0ae",
        "906a5de7313047b3288617afa2116431fd770b5e836128cea365afa1fa886427",
    ),
    "pineville_signs_03_53": (
        (826, 0, 64, 159, 56, 37, 128, 256),
        "ecf54ac8bfe826e14bfb30a638475c882414b5d048f12d571d887a049951d61d",
        "945ad2f2844ef80b39c0f39d5dc36a244ed01ce210cf842e09fc4049a9ed79cf",
    ),
    "pineville_signs_03_54": (
        (628, 222, 64, 159, 56, 36, 128, 256),
        "89777c6dd148147ed1649910adcb9c3f59242e27e758bc25c2a39662fa1d8ab3",
        "1735752b812a566d6f0947c8d27592aa197fc43d128cc68fc5307b48ce186c23",
    ),
    "pineville_signs_03_55": (
        (694, 447, 61, 149, 56, 35, 128, 256),
        "f22ce13a61cd9d2fc15c7a3948808d2dd26d02b6b4cf4f8c831795756f8ef08e",
        "a4f475965dd017175eb0fed6bcf6c70a6d6eb39ce430595eafa06d1898351f60",
    ),
    "pineville_signs_03_56": (
        (519, 790, 60, 116, 10, 108, 128, 256),
        "8800324c747ddab37f998b11e7e197a8641d00afbc4b4bd5d9a49356b6088860",
        "fa792e628393836c5a51a4f2f8f5c68d753aabd34333071e6f69bc20bfe98e7a",
    ),
    "pineville_signs_03_57": (
        (623, 601, 61, 117, 6, 111, 128, 256),
        "eb61a4468f7a143b860db31a46ea4fa811ab7f2fe803218fb0f1e32d06f07fe7",
        "7c20f04b1bd4f90e0e1c5d9b37eb626dba65aeadd8ca4dd2c780e4e93fa99f04",
    ),
    "pineville_signs_03_58": (
        (132, 570, 64, 66, 57, 147, 128, 256),
        "d506cac7d0d1cf044b64f1537bc0d4ff4666a84735bb06b81c43104fd704a72a",
        "b11382c7e925f6adee861466503445561841c6628f0e814e00425222c3512b03",
    ),
    "pineville_signs_03_59": (
        (686, 676, 59, 64, 57, 145, 128, 256),
        "27f12d77b3c18a87a4ebfb4d85da20a3923f100e8c4eddc794867a6f40fde78e",
        "0a223b4c1dd22ca28f2f89a8723e3a0985626e7e59000346c9c78904e07d7246",
    ),
    "pineville_signs_03_60": (
        (753, 827, 54, 82, 67, 138, 128, 256),
        "138e1944c420738d454f80df2c9c17f38fb10833bc8cd0574c18a7f2a160ecd8",
        "fe61da371509aaed42b135bc4207face37acf4b4947038589bcf588ee553d34a",
    ),
    "pineville_signs_03_61": (
        (407, 599, 63, 89, 57, 130, 128, 256),
        "e27ad021c9d3ef1d21a5c0ae8af151ba9af2236e169b8fea19198891062c1731",
        "b737add4c277a1210b0f682d209796e268fcfb4813a88091394c5a9eb76d44bf",
    ),
    "pineville_signs_03_62": (
        (760, 414, 64, 89, 56, 130, 128, 256),
        "3830b3cfd50e023978792df91d0d878d91660549aa02dc742851cb69a6e7f2a9",
        "b9f9eeb5f4b568d4c475af6ddbf9c028fc8eef168e0532e6e6d891796cbe83b4",
    ),
    "pineville_signs_03_63": (
        (576, 939, 55, 83, 56, 130, 128, 256),
        "b7fd134d02374d53cc56003ed97f81a2b009aadba772d54d32384f1370f893f8",
        "2a5f9079a0ae7468916626c7d09e84b864aa0757632a10a38a38d3f3294607a2",
    ),
    "pineville_tiles_01_1": (
        (973, 121, 43, 30, 45, 149, 128, 256),
        "74441796a62ed046f0cc9ee262ed9732c1c1dfc55d3a48b63ebe948eca5d146f",
        "b84f555f902c22809fc0c3811fc00849adf2da836e943e1a68c5e49674082e76",
    ),
    "pineville_tiles_01_12": (
        (908, 506, 58, 113, 63, 88, 128, 256),
        "0cc4152787ecd92cce741f21d49208795e51dc845730a8f58717050885b13152",
        "907f79986fae11cbf5f4a4b9ac45d27174aefeaa96cc5aa8d57e00e25f00e07b",
    ),
    "pineville_tiles_01_13": (
        (257, 378, 107, 112, 7, 89, 128, 256),
        "f67dd18c3f8c0ba9cf3d26f754deb619e54f385aec8dcb9b74e7dc406a31ef27",
        "5da36cd4c9bcea560c4c6a6ed797798ee1b8c88a89ed6404bfcfd9784b2831fa",
    ),
    "pineville_tiles_01_14": (
        (973, 71, 43, 48, 49, 122, 128, 256),
        "31664bc45aae97ad0e4b2129ba8c6fa3be4a381e410fd6d69f44ce9e5bd05c69",
        "f81bfc9110808f8adfb3818aec53c1cca01720c81f5fdeaf7d5bd4e0776e1ecc",
    ),
    "pineville_tiles_01_15": (
        (74, 457, 44, 35, 37, 135, 128, 256),
        "0d4b2d9f40a92e34d6c558827b0f541a41cbeacd5aed39d65f76b4b37a8c3660",
        "e5cfd491b7a925a0105f65a4ece1eedfb09c19c578d4a5d4164b895f297da1fd",
    ),
    "pineville_tiles_01_24": (
        (584, 253, 26, 119, 23, 42, 128, 256),
        "f62d35e1333d4adf7d984e0047b960b1bc7d63fa440ff405b2de1566b628aaff",
        "6f0b2781c5ce7ba9c212a7d155e0a764ec5c1373d7c9ef3a2023f0b8dfc4f52f",
    ),
    "pineville_tiles_01_25": (
        (857, 684, 26, 118, 73, 44, 128, 256),
        "a2bf56a6fe86ecd6211e930071a8bf507d057853e1fd2ede0df0078d4cc51de6",
        "fbf6a444ba7027c568117d0446e3080edbad31df863e7753e9ac0dd97fdf025f",
    ),
    "pineville_tiles_01_4": (
        (208, 941, 61, 48, 58, 59, 128, 256),
        "b463d860e5e60e5b3af9b7063fe91742df5425590d1131a46eb22e1a9e4b9f69",
        "1a4da743082fe2e87fd4057e2c4a633958762c3ea4bab681f96ea8ae69883c1d",
    ),
    "pineville_tiles_01_49": (
        (708, 287, 64, 26, 39, 211, 128, 256),
        "7f3aa25c95319d696e46ea439b7ac1ef06b718655f6ac307ac9d38aca4f22621",
        "38092d671f063710055d30635a5e8c937082a225cfd55f08573b6fe370de00ff",
    ),
    "pineville_tiles_01_5": (
        (0, 952, 65, 50, 4, 58, 128, 256),
        "7fe88d839a0afe88de91792951b1ea0f5c65e8fc4fc5df18838870d1822963cb",
        "30533d923e2426defc57efed01416daa7c1ef3c29976f72898f9ed0870104f28",
    ),
    "pineville_tiles_01_68": (
        (694, 814, 47, 90, 5, 93, 128, 256),
        "67e3c03dccd2110c903ee36356f5201a4eb8dee9d2363804c6395c9ab97e9d62",
        "fb3588d8bc986046e352ef8b0fa229e15155269385a2a1eca2badf41c10733e2",
    ),
    "pineville_tiles_01_69": (
        (917, 726, 40, 163, 77, 93, 128, 256),
        "9cb1201e5bd17c5b1c0661148e5d7dccfb9c13b504d745bf067dfee00e5d22b3",
        "56207bd7c76c18ef4180c51b55e7147f59f3e4177cfe46d8174b1543adb93480",
    ),
    "pineville_tiles_02_0": (
        (980, 616, 42, 123, 3, 44, 128, 256),
        "1f1e707b9b4155c3660a6345c4178ed18a127c52294c22c1005cc9cd53e7fd10",
        "7bc05b632e3c524596163450168c651d4193ec002d823bf3adcfa3019bc045fc",
    ),
    "pineville_tiles_02_1": (
        (833, 830, 40, 85, 9, 57, 128, 256),
        "8695f6733093a44a384fd779c1d100b4519358076c2e34a5afe1f1cd022193a1",
        "57ff5984ac821b946bb01c2aef4e005fd0cc7bafe54b871e5b02ea0c9d0b9d79",
    ),
    "pineville_tiles_02_13": (
        (710, 923, 40, 85, 78, 58, 128, 256),
        "1aac0ec004c3cfcfefc21daf34d6ce803fe70a4d1b29665f3822821598d3227e",
        "5f87676abcb4453f6a21bf9961b49e8d4ee5ff2d229aecc364258fe330e1744e",
    ),
    "pineville_tiles_02_14": (
        (959, 741, 37, 91, 14, 54, 128, 256),
        "32c4ee990c78ccf8de748dcb3f23079a5014473f641d5103be42da2fe8cb2cdf",
        "8e7bae9032cada1d27f45f382c53478071c38b1a952eebc2629708e78b193310",
    ),
    "pineville_tiles_02_15": (
        (983, 318, 38, 95, 76, 56, 128, 256),
        "d880a80d299d49fa7e15417c4975fa2c7b080d42cd10813f250f7163eb498804",
        "9a0614e7b826d7618fe02a1cd884a597dd634d48dc44b2cc6824b12c2a5cf4b7",
    ),
    "pineville_tiles_02_2": (
        (875, 830, 40, 85, 9, 57, 128, 256),
        "b37a3e2b07b3d53e552b4cdca6301c4a623126bf157225c981bbee79bdb80819",
        "c1d7bc06fbd3e71d6af46b0f10a0c0ea1120ea0824fee237f4f13968bd610551",
    ),
    "pineville_tiles_02_20": (
        (743, 814, 43, 107, 13, 43, 128, 256),
        "9b0198996a01cab8c171f379a5dd52f9fd1f44c2c4ab567ebb103f489a6ae0a5",
        "172dc0071e4f09966e4d1dca4bb3f4dd0b127c30c99f20760fa365c3a6b30db3",
    ),
    "pineville_tiles_02_21": (
        (935, 616, 43, 108, 72, 41, 128, 256),
        "5af1085fa36b8d99669e5a6dd5d8c62c2228c65f33aaa0a74de21f98fa166162",
        "87d4c645fe83df6fd2d27e2a258085014900f531eaa632455a107ae58dc9519e",
    ),
    "pineville_tiles_02_22": (
        (501, 892, 48, 122, 8, 32, 128, 256),
        "590f064339ea30227fbf87ce6e47ae815c3365280fe0ab2af403ea641509fad4",
        "720e14824da83de2e5fcb22f6432e75b0323add29746f7319db9f7d8e7b6d0ee",
    ),
    "pineville_tiles_02_23": (
        (725, 135, 104, 150, 13, 4, 128, 256),
        "a92e87000e09daefb0ff217b8e51c89112119fe25a809bb99fa088602aec0659",
        "d5ab0eea38ac3a3c0304bb9c28f346f9f75654fca735f9ab11ad4f836e4ddb4d",
    ),
    "pineville_tiles_02_6": (
        (452, 922, 43, 77, 9, 48, 128, 256),
        "48761107414c9269b419fd283c742c0e39b99e0eed58664a5854b76f8f0fc2fe",
        "7471e62df6bb75292852026956a6d0ea39d3a83fd36f329179fd78d85cc8017b",
    ),
    "pineville_tiles_02_7": (
        (620, 921, 43, 77, 73, 46, 128, 256),
        "e64a3c33af599d58ac443a92ec08492400ed870d99ebfc68a09de478a0031e70",
        "92582e589dd72e38ebce13c549e335ad963ac207e1b72b7304a0c1c3e554ad09",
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
