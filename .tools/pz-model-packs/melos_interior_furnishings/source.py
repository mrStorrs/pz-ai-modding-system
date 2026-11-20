"""Exact original melos_tiles_for_miles_pack crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "melos_tiles_appliances_01_20": (
        (201, 510, 98, 135, 4, 111, 128, 256),
        "b221784652cc41d74703f2e7a0dee1eea751816f271efc4040e48e776cca5d74",
        "5c8ed4ee33970b326f78cef48820e51bafa4fb2cdaf1437ee1d01b68121294ee",
    ),
    "melos_tiles_appliances_01_21": (
        (759, 173, 99, 134, 20, 111, 128, 256),
        "21cd70640eb1f5aba0d7c9a8efa8764f827cc52341f20794531cdc3a4edbb52b",
        "9ec3548e83c84359ced29cff22e9b3d69d8cd63fa3d254635a749a9cf5810ff4",
    ),
    "melos_tiles_appliances_01_22": (
        (657, 126, 100, 121, 22, 134, 128, 256),
        "62c94e4b0b79e4a657934d018b04e8580a055eb5204b0631221a333eb88bfd3e",
        "b165b7b5aa3d1123df467f02eaa4af64a337f6d1c6988e2971eb06a1e8f1fedc",
    ),
    "melos_tiles_appliances_01_23": (
        (860, 259, 99, 120, 1, 134, 128, 256),
        "cda76f545f8f6b865d6ebbbd2e38e6111c6384f6c9a70493cb9df5c3d6be4ff9",
        "6244eb64d949612e7b9e83431c89dd12c3f609a2acf5e6f9033a185399c7351d",
    ),
    "melos_tiles_castle_01_24": (
        (518, 0, 124, 254, 0, 0, 128, 256),
        "ac9e87f968957864f9322e02de8a3393865782a9cbf2c83fb0a4ab81798a5610",
        "dfd5180197951af573d73ea54d3be022d02cfcfce39ada1a1778c768eed057e5",
    ),
    "melos_tiles_castle_01_25": (
        (398, 457, 78, 254, 50, 0, 128, 256),
        "2a201079fad5d8126dcf530bb07b25d942e61a3870aa343f8c5dc237df8a8d3d",
        "978668436c4502e2d683bc892d60209c673f7ba400433324f8161edbb07e5d7c",
    ),
    "melos_tiles_castle_01_26": (
        (130, 0, 128, 254, 0, 0, 128, 256),
        "acb7d617d41916711ba4a0abf46f02b9e0c1107adceb51df5ff65332ac566fef",
        "5a65d9125be75a952807b1e56a56440d5c9e43e3dfeb4f4c70de478146beae8e",
    ),
    "melos_tiles_castle_01_27": (
        (200, 436, 27, 23, 50, 1, 128, 256),
        "d98464de3467d72b59f2e7ab03daa08c36e9e20d16974e29a196be8b5552d250",
        "9bab17316cc3c27a2d6b61b1b2177a59222c23f9bc9e06689f92d52c57d5a78a",
    ),
    "melos_tiles_castle_01_28": (
        (999, 428, 19, 205, 54, 0, 128, 256),
        "1905e7c234a2f6034950bcb8a09bd7f907aa458557442e5a9812bcac343d4bda",
        "9abeda5a049af7903ac1a2ef26f01104ec0625205ef21508ea2cd608f1277043",
    ),
    "melos_tiles_castle_01_29": (
        (972, 656, 19, 201, 54, 54, 128, 256),
        "fd6b7de0f39511165caaa64144dffa6651034a55767580a2325d860b3b8d7314",
        "dfb99899814bd7705aa2571e359060ab0ec138e49bb96c413ca95a684083afa6",
    ),
    "melos_tiles_castle_01_30": (
        (848, 739, 19, 202, 2, 27, 128, 256),
        "c6e871223db8650a19ae23147b7c207577b4a0dc6240b24545436fa3b652b93c",
        "0fb9440d5b6ee1953e16d4119cea7ab3113e238d9e2572444b813f21daddb940",
    ),
    "melos_tiles_castle_01_31": (
        (951, 656, 19, 202, 105, 27, 128, 256),
        "c6e871223db8650a19ae23147b7c207577b4a0dc6240b24545436fa3b652b93c",
        "933180f692a078f8facb5321e538311a0a16e0ae05f4a4aff3bc0de35f55acab",
    ),
    "melos_tiles_furniture_counters_01_112": (
        (128, 121, 126, 119, 1, 136, 128, 256),
        "1be23a17d2be9699bb7bec980a29120d720e9b3d6a063f3a1e34211e697077ac",
        "8f67997ebc3fb149addd19aa0d6d8ff830c8a6c4e1f00da1feb44ee05ce49da1",
    ),
    "melos_tiles_furniture_counters_01_113": (
        (427, 638, 104, 119, 0, 136, 128, 256),
        "afb81ad509f50d1d7cea3d80231c811c5ba58078bcc83ad3d2850c7360c908e1",
        "6d6eb85006e6c7edec338801c0eebb1d202cefd0b8b2fd2603819de21d5884ec",
    ),
    "melos_tiles_furniture_counters_01_114": (
        (533, 746, 103, 131, 2, 124, 128, 256),
        "a130ff447f379c90d87a98b09705ed0e44514aa74b9853654ac6a48cd05a2013",
        "264b90e5da9cc49d4fd69b436650235fd3f7df12a126ad56a5d1ffe201cdc656",
    ),
    "melos_tiles_furniture_counters_01_115": (
        (855, 228, 105, 121, 1, 125, 128, 256),
        "1f89e100acd617cc3121bddb8e9cdacb74b486cc42ee346dbc6c8e944dfe7643",
        "67b8511538f803036d8b2286224435a3d28afaac272d1787005df117c0a5cc1a",
    ),
    "melos_tiles_furniture_counters_01_116": (
        (127, 242, 124, 121, 1, 125, 128, 256),
        "83c12a03dd58e3bb920aeec65344b466be1366f88b9524b4bf7c2de90e1b513f",
        "6ee5465aa1e56177e12df80d460777b17d9f18ce39d9dcbb9575b6f73cceb1e0",
    ),
    "melos_tiles_furniture_counters_01_117": (
        (833, 351, 105, 121, 20, 125, 128, 256),
        "5fd490c34bd19cf572175a4416360b6907b94b29bd4c4f3cc33e7667df7cdf52",
        "83a2ef971089bdbc8c370e4ccd6b066ef70e5aca755bba17a3ac7aee840b65f1",
    ),
    "melos_tiles_furniture_counters_01_118": (
        (508, 206, 107, 131, 20, 125, 128, 256),
        "d435475bed5cefd874a22c4471f61f880021dae7f3f99dca39a3df68154e08e1",
        "b64cbd90a6e714de6ef8a1f0a0bff9f51aee6b09e6684a5067a7e8f1858bbf0f",
    ),
    "melos_tiles_furniture_counters_01_119": (
        (428, 516, 104, 120, 23, 136, 128, 256),
        "e9e23931275f021a73484db683a2c6cb410321ca31743476a0bf997af92bdd97",
        "56db409195f1271c1203f869eb2282ca2a56ab92f74a6bbb97c409954ff18b99",
    ),
    "melos_tiles_furniture_counters_01_121": (
        (427, 759, 104, 118, 1, 0, 128, 256),
        "08bc3c2458804c95ef437275a85e6871152d5071282f95899b0e2e222813b9b8",
        "1eeb39c3921e01a36123b64fef2055203596e70001e52182a2b580d45c9e3cf3",
    ),
    "melos_tiles_furniture_counters_01_123": (
        (107, 715, 105, 102, 2, 5, 128, 256),
        "ddce60078b0b82d89601a9dbd401779f4987d7b7bbd35c74dd4e1993efebce05",
        "02f971879257af12b35ebf7b8577f0297c644e92478fb9d69c589f71933d0c84",
    ),
    "melos_tiles_furniture_counters_01_125": (
        (214, 611, 105, 102, 21, 5, 128, 256),
        "a9ca0d30391f967bd3a2a6a1351f8daaaf1d32e4d70336f005f9e255aff95ca1",
        "951a77d1ce690490c496b9597afb484114332bbb8c42b02e05525223be432e44",
    ),
    "melos_tiles_furniture_counters_01_127": (
        (745, 760, 103, 101, 25, 16, 128, 256),
        "d0840f1efe11341bd6d57d0eddaf11b4a827fb6414a46eadcaea74c7a5bdb7aa",
        "f935979211fb54f2d0da15b025c3eedfb89618c4f15943124e70b7813267e4b7",
    ),
    "melos_tiles_furniture_seating_01_24": (
        (714, 593, 72, 115, 28, 128, 128, 256),
        "0412363ac2f376e53bc9acc4115c3bfda978008c3b3d53b96c7660d1a9af6269",
        "e1aba33bef6fc54a3dbb7e3fe009cb367a3001e2edd38a74fa529962e6d3236d",
    ),
    "melos_tiles_furniture_seating_01_25": (
        (868, 485, 72, 115, 26, 128, 128, 256),
        "23e68cf89b27f97d2dc8bf9a89ebbbd6c3eddf0efebb27d856f474c7eda8aa28",
        "42274d907813fa6da66233cf5ff33128611141e746b3697c232602e2823df0c3",
    ),
    "melos_tiles_furniture_seating_01_26": (
        (788, 721, 72, 102, 30, 140, 128, 256),
        "8037e14fe10df4a9de47c3b50b90009a280d51077579f3a4882d4e07e0845c20",
        "f86f67409d1f2cec21c62f3b0c0826a1d50ba1f07556a9e1872b40212342527e",
    ),
    "melos_tiles_furniture_seating_01_27": (
        (862, 812, 72, 101, 29, 141, 128, 256),
        "d6cfd565cb3b26a2be7075661ea8291e6ecce050b49cc1c3e5eefa7b62df3c69",
        "ddea891bd0864b0fea0380ab2c8621c22800a2ac2ec0b5ef2491129a7edb1401",
    ),
    "melos_tiles_furniture_seating_02_48": (
        (244, 428, 112, 122, 0, 126, 128, 256),
        "76c1c5decda96c41018749b83a160a6f4e98a73a45051a511f16e94191a45b74",
        "16c8cc25aeaa712544e62712d2722f7db9371aa722bb27e0422045e16a4e620b",
    ),
    "melos_tiles_furniture_seating_02_49": (
        (228, 768, 111, 115, 10, 139, 128, 256),
        "0c769684f0f33d31a349eec1372c4859fa4734ef813ad0f3f1c9f631ccac095a",
        "dc4a271f1a70955754d651be2132293ece5cb4e943c257b181c204a27c08c7c1",
    ),
    "melos_tiles_furniture_seating_02_50": (
        (351, 570, 111, 122, 13, 126, 128, 256),
        "f4b14264621b76a014aa1e011c77b80ba9f582753fa517cc3d90ef10bb68cdcd",
        "86c94a7c539bb4730f5344586c3e78cc64e52b087d6571fed542a19f02498ee8",
    ),
    "melos_tiles_furniture_seating_02_51": (
        (729, 328, 116, 117, 2, 138, 128, 256),
        "678a321085f07604bf991a19beeaedb820b04a13af35b3fed1e398c5c525c16b",
        "f6523d3aa131370cf25288c719bb891a21eacbc9cf2afaa3beab0fd7aa77cffc",
    ),
    "melos_tiles_furniture_seating_02_52": (
        (250, 109, 122, 103, 6, 153, 128, 256),
        "c1432f33d45d0626e151584e2baf94a22d309242c5e7a82fa7804dcb1ef01625",
        "60bef6867af5c64ed530b8d4618e6eec525b8f4f62b9ba24aea424388f368735",
    ),
    "melos_tiles_furniture_seating_02_53": (
        (114, 915, 111, 97, 0, 152, 128, 256),
        "ff48564fe8286f1efa0540f3c4021e0837522bb067ee8eff0d8bc8e804ab11af",
        "cdd793dcdb7aaecf81964437265c300a73fe8b416e4873806a3b05366c059836",
    ),
    "melos_tiles_furniture_seating_02_54": (
        (229, 667, 112, 99, 14, 150, 128, 256),
        "9c6a1ecb88b71d34e2528e99b0dc170bfa9d57ef65ccf0392acdd1f854f84afc",
        "9ab189a7639cc82ee14e422d45bc7c10f4ad8bf0f7a94bfd5bfc94b90efb6bcf",
    ),
    "melos_tiles_furniture_seating_02_55": (
        (729, 224, 117, 102, 3, 153, 128, 256),
        "07086d065b7ee478a95e46d926c1722bdccab38d8ba681dfa6c46599096d5b59",
        "7c0f79769077415974f469a55324c49fc56e9366a373055a7326ececf594f927",
    ),
    "melos_tiles_furniture_seating_02_96": (
        (918, 694, 88, 80, 20, 166, 128, 256),
        "f72d99f04753421178a72a02a1d6156b8e7cabffe66f5f0930f29dccf6764564",
        "2516209c53c0ea6bc3a39b5ae019ea6bd61c887fa0e3238db5344ad0f97d6877",
    ),
    "melos_tiles_furniture_seating_02_97": (
        (789, 838, 88, 80, 19, 165, 128, 256),
        "123c4cddd5e609472b3aa69126bfa743e2401d135f53b12807cca306a0bda72f",
        "ff29388d3afca398892a52f6699669c42d18bbc167586ddcd998017f90536e48",
    ),
    "melos_tiles_furniture_storage_01_10": (
        (552, 0, 106, 116, 16, 130, 128, 256),
        "e516abb9dd65950c30ea6ed45fa16f63955c3c7e9704f10ba5994f54943b4d55",
        "930a085a7792d74923d0f52a2d1cf21232db29b40d4438d235801028932a86c6",
    ),
    "melos_tiles_furniture_storage_01_11": (
        (105, 595, 103, 116, 18, 130, 128, 256),
        "75fcd3b7925dc046e9acedabfab2e89175b2a7023b56e0c216fbf71199571ad5",
        "f98a3498d4a462b05d876f80af3191c25e0b593398df8f95c030129096135af3",
    ),
    "melos_tiles_furniture_storage_01_8": (
        (839, 561, 102, 117, 4, 129, 128, 256),
        "1c470aaa6101af10a7a119f3581190d80645debb8c6ed429f19b750a90cd5df8",
        "aecbfc918a08d2a743541234a03d4d431875483942310fcb9df88c346949ade7",
    ),
    "melos_tiles_furniture_storage_01_9": (
        (444, 0, 106, 117, 1, 130, 128, 256),
        "b207d86c16882b29c0432112e578a87c0c837d0ddade7f4855dacd02f85889ca",
        "d9432ed5c48346c75ae3888a1dcbf0e5f1f824135749911ccdd40356481fb1b0",
    ),
    "melos_tiles_furniture_storage_02a_116": (
        (522, 765, 92, 204, 31, 38, 128, 256),
        "53a618665fa1323bbd40b1e337c9422acebc4e016f8291408822b7b0a1dedcb0",
        "24d414972ddcf6df4f58f9b9d8dae59f6e62eb0aa57c26bfd50011eb7df8e1e2",
    ),
    "melos_tiles_furniture_storage_02a_117": (
        (926, 512, 91, 204, 3, 37, 128, 256),
        "671ff558c25aaba216eeef9d22a4c369e69c3c9bbc208d8963d0fb046ed7d3e3",
        "bda4a5b20292d8699ecdbadd535b84563fa2000e4b84bdebec235046b5de85b8",
    ),
    "melos_tiles_furniture_storage_02a_118": (
        (729, 759, 91, 204, 31, 51, 128, 256),
        "dc78f1f47c91fe89e0f6458f9bddb540f40277bf4808ad61d41caaa41d520042",
        "0f2a5d7878808ca3165b86ff92923ddaf506fd5aca3e94e9fd1a69059b65121c",
    ),
    "melos_tiles_furniture_storage_02a_119": (
        (635, 590, 92, 255, 4, 0, 128, 256),
        "12da801d6ab5137e7451524f998fcf74bc9865fb00b9a9f039392e27c2abb4f3",
        "1c54af169c40a3ae8e366ed2b60f0b1bc09a82f7d5fbe8988c8c2f412d378b04",
    ),
    "melos_tiles_furniture_storage_02a_125": (
        (419, 838, 87, 51, 36, 75, 128, 256),
        "dca683f36c99cd56e81912981a93fd62caa22a98bea65e0503d069047009b13f",
        "335761147f3add420d207c953dfcebd27390433f7a54be3100e1d16a4f3457ae",
    ),
    "melos_tiles_furniture_storage_02a_126": (
        (105, 948, 89, 52, 3, 74, 128, 256),
        "109b7bb15949cedbd65b598f4b6aa6118d280f4d8387f0b1cacc3d4db5126222",
        "f5c388647089a6ce84c8fbc5c7e2e696c1a83792ea79632d56598b46e08b9c24",
    ),
    "melos_tiles_furniture_tables_01_18": (
        (537, 889, 96, 106, 14, 142, 128, 256),
        "3cb42839975c71de75e274c98be9207992d19a15671029e85c5e4f259bed96ea",
        "9502c5b3729cb2c95cfd48b458e1442833f61216d518bd1619491f23c0f679ec",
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
