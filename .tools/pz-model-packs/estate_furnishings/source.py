"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_cooking01_24": (
        (105, 614, 72, 137, 29, 105, 128, 256),
        "28fd9e044ba77f009cdb0f46e10195c65624a8319062eed98692e32d531d4bb4",
        "8969c15f709e45891bb6ddc2a3fdfa3eea6c23de914b735d475d98c8eb9c18e5",
    ),
    "robin_cooking01_25": (
        (208, 512, 72, 137, 28, 105, 128, 256),
        "4c00ba0699c394556531eb75fda6adebbd7f765301f7d68ae106ca11aa2f5309",
        "dba3f926d85964a9c977eebd71e9830f95f42f06aad569ecc455c84de08e63e7",
    ),
    "robin_cooking01_26": (
        (362, 398, 72, 124, 30, 118, 128, 256),
        "88b3b6a49d49aa0158dd7538e64457419fa67d5c68b9e9d2cc8a0c606de7271b",
        "2a7e863b1a6a784295ee779194895ce1aa2a65fe9ee72935f70015855b970a08",
    ),
    "robin_cooking01_27": (
        (0, 780, 72, 124, 29, 118, 128, 256),
        "8fb3d17207e6f2b9d3552121cbe64b55ae019b93a20b3383e94728596003df37",
        "959dfee1daf52e2092f600d2b5815b8df68304f78854a3ffe20e2d9186710d82",
    ),
    "robin_decoration01_12": (
        (972, 0, 50, 66, 13, 30, 128, 256),
        "44431389e598d4e207cda38310c96bdfbb4d867681125507521f8b482b937883",
        "80f93efffa587e7ca311f014bd3a7a6a23e3a1e4b599c2736b10a728719a9c88",
    ),
    "robin_decoration01_13": (
        (972, 68, 50, 66, 63, 30, 128, 256),
        "b06756dbbae79829c439e66f56878c4adfcc06ff054ea3e023f14a08bef77e98",
        "a5d19b10978f91a2c73072e69dd0ab4cfd065ed494ded722375edbe70c0d4f22",
    ),
    "robin_decoration01_22": (
        (366, 977, 62, 41, 28, 140, 128, 256),
        "28eaadae0c27992b16c6137d48dd6aeeb4d1b40724168bb557dac920ab381b23",
        "4e6fa4bef3385de881cf2d55f9586b8647e25c39adf1609c7715c90f11646259",
    ),
    "robin_furniture01_0": (
        (253, 351, 117, 116, 11, 139, 128, 256),
        "d87b4ae17e0d8379b112380890952be06980e5cc85d6366b05d0aa5b697061df",
        "e0b5385bc57b179e94a080f22a0c8ba32420abb356627c423cd82bfac8b90e46",
    ),
    "robin_furniture01_1": (
        (129, 169, 124, 138, 0, 117, 128, 256),
        "16c8ae650863ff4d99652782f2340a5b29238cde5bad5164c02698e1ae8eae39",
        "33164351f1d3f4faed37961512b0d523ef158dfd7d532c6b8f8db829547be35e",
    ),
    "robin_furniture01_2": (
        (387, 0, 123, 116, 3, 135, 128, 256),
        "de16e81c4f6b58f880f9c93a18939d787b8eae8928a0d607858df99a0e76361b",
        "37ef5ae2668b244fc29c5075bdd1e90243eb7433f5ad26977a22350689064ab6",
    ),
    "robin_furniture01_20": (
        (0, 332, 124, 128, 0, 126, 128, 256),
        "bb57e901e314fdc5198d050e799568fa9288b1b6aaac421add1fd51bda5601d2",
        "f5c43d138a151c7129cc2fd0f8e927f52c37737f23ae28eda61f05c146ac7584",
    ),
    "robin_furniture01_21": (
        (0, 203, 125, 127, 0, 122, 128, 256),
        "a68eb8823f18b57cbada4019dbf28d0df486b689830b3e0422b09c0ed91dd13f",
        "179e58354c1795a993cad93b0dd8ce544fecc5ff80910e0a3fb57a7fe6e84e1e",
    ),
    "robin_furniture01_22": (
        (258, 0, 126, 128, 0, 123, 128, 256),
        "9d85fa0d2dc46c11cb369b1b44b7588f4b199e621c0a4e45b72de6cbac3c32ff",
        "d0fd9730cca61d967508f632bd2800ae5acf1c229a6c12ec391040fef6bd34b2",
    ),
    "robin_furniture01_23": (
        (127, 203, 125, 127, 0, 127, 128, 256),
        "63b2a32e835ecee21700db2a38004c69b39e2ac6cf2aad2da8c8e3256a322a7d",
        "94f8845d40f3fa4c014309e72617867ff4da2913efc6c996fbb27091886f42ce",
    ),
    "robin_furniture01_3": (
        (372, 351, 116, 138, 2, 113, 128, 256),
        "3b2e7dc5b416c90bcfac7385cdf61eb12495997d8b31982972a3c15b3a82184b",
        "4222f59d5b3e36bb469209804aa606b36aef716fa96b96303ce266708922ddb5",
    ),
    "robin_furniture01_32": (
        (0, 636, 101, 86, 15, 164, 128, 256),
        "547696b5302027a847ef404d3f2b55ea6cd6f2f098140f883b268e2507af91ed",
        "745063df7ded149a23f8cff43bf781645de617832aadedf673071304b1af2d9a",
    ),
    "robin_furniture01_33": (
        (238, 412, 103, 85, 13, 166, 128, 256),
        "976f274ffc204974db90b46a9ab89aaafcbde0a0e81525565e757a2568bb0cba",
        "b14c9e98eeb26468b73c48fd8ae0e589bb4ca9251ebb6b8d29c1b40745cdd706",
    ),
    "robin_furniture01_34": (
        (475, 405, 103, 85, 10, 166, 128, 256),
        "22ed0da173130c4860105fc73f160808aafc37c12b4ee521a81b66c78b354264",
        "4df03a30b75927fde6b5ddcd88076a5391869285a0ec3c929819cfc4f3525a62",
    ),
    "robin_furniture01_35": (
        (105, 512, 101, 86, 10, 164, 128, 256),
        "dcb16ddd370915790802f9315836a2e537b82ad1e7ee7869d15e58418cf228c8",
        "c178f0b008e5421ea2e636194df4d7b01c5775c13c3f3c38582afdcfbab4da47",
    ),
    "robin_furniture01_36": (
        (105, 600, 101, 86, 15, 164, 128, 256),
        "b356c25a56536e02f6e82235fa5831f556823c6517dcc73121588fa705da7e67",
        "2329812edc730a61de12a03010535726b85f24fa0e533ae99be2870f0eb57c33",
    ),
    "robin_furniture01_37": (
        (0, 462, 103, 85, 13, 166, 128, 256),
        "0c0a9a725f5fb3645ad4797e426ea6381e0fbdc278203aeb5228734b7127f414",
        "7d19b55c553aaf1994c22bb26abba3d800cf64877b271278ffc10d3b01651eef",
    ),
    "robin_furniture01_38": (
        (0, 549, 103, 85, 10, 166, 128, 256),
        "5d395fea25ff4f0d7ec62584bd988c03cdbf450a9da318772715e6c9e64aec0d",
        "39b9f64bcfd5ec96dd78ad7f655bd5d561f1c85fea25cbf1f0196de581cc9c05",
    ),
    "robin_furniture01_39": (
        (208, 512, 101, 86, 10, 164, 128, 256),
        "edff6e0bbafd38065412ec7982bf57fcdd936f00135c4ea0efe0166daf659902",
        "0e49998526548644a457fed4e69769828c3a7c3da4b33d98e0a0d9ce538bee85",
    ),
    "robin_furniture01_4": (
        (511, 227, 116, 138, 10, 114, 128, 256),
        "9caa22e7ab9a795bd1db0a1be1e20f45228ef6a22f4344fcf38d06398f1fc729",
        "e884effd84c02838f542c997c2aaeccef79081608a4555db49cde9f118165fff",
    ),
    "robin_furniture01_40": (
        (513, 505, 96, 157, 6, 88, 128, 256),
        "eaa0d9336b3bea49f221a8b9403719834d05f4bc56b2c4b1e6fa071e9b4d334e",
        "9fbe141bb286e976639e013227047afc2571ccfdbe7829ad89d302ffc1e14e45",
    ),
    "robin_furniture01_41": (
        (404, 749, 96, 157, 24, 88, 128, 256),
        "5e60f5a6d2183f67cb40f62ed18637758b1fff21aa653b80cd1397550f086e95",
        "a48e93db8da5af55678d1ccf258f7eb4b9f726f9e546ff4ca4eacaf3c8cdef5f",
    ),
    "robin_furniture01_48": (
        (513, 664, 93, 203, 0, 36, 128, 256),
        "75cec3a1a1ae899f00d4a7e9677e5d4014915d5094dbcd41c81dfdcecf28a208",
        "e58587a0210e16c2532a65887d3f63888e7ff4ddcd7ff507eec369e62822633d",
    ),
    "robin_furniture01_5": (
        (255, 233, 123, 116, 2, 136, 128, 256),
        "c2ed9748091d3691f47e93c49a351716500a0b92da4b5455f7f7411bafaa00a7",
        "7a2646eba7a0fbe97bee75d538db570af66bc7b0ba9dbdd5a088970975e4070c",
    ),
    "robin_furniture01_50": (
        (611, 507, 93, 203, 0, 36, 128, 256),
        "9315c874e9bc53002b2bfbe2fad10bbfbcf7764fd74071cbac6325cd4bf63f37",
        "323f55d32610fc6713ba1546faa6a54e14eb08de784ea2e9ff32f665a93a1535",
    ),
    "robin_furniture01_54": (
        (0, 0, 127, 201, 0, 38, 128, 256),
        "21c55bff2a0e4a26f9a2b584da64987c40b7c195c969779ea25215243e1562ac",
        "f7eb6c7386ba97cf104f6bad5b1fe19d9c5999f77b4eacce84b893628deae8f5",
    ),
    "robin_furniture01_56": (
        (0, 724, 100, 113, 3, 130, 128, 256),
        "30bb2853c8b5c55d5f2456d6378508e6fd9eb19f499856140d930f3700eb5fd6",
        "47c3bcc3ee528a621ec14c1aa188935d50016ff9d4f959f0453c5fb3ad832038",
    ),
    "robin_furniture01_57": (
        (687, 393, 103, 112, 0, 132, 128, 256),
        "5f2541f35d52ddf7e1b31ee5b545a4ccefaadbac2e43cabcd09326bde27935cf",
        "195b080e1a79f1110fd3492796e5aa96beb59e569fb71f646de5975b29217063",
    ),
    "robin_furniture01_58": (
        (918, 257, 103, 112, 23, 132, 128, 256),
        "a42c61debb0e78f7b298e8a555bca9b82f4424a629a101b31e39ab5e8fd6567c",
        "2a09fd28eaf25823c31904496ff032ef024752c224df7f6b78d9c9784c956fc5",
    ),
    "robin_furniture01_59": (
        (103, 688, 100, 113, 23, 130, 128, 256),
        "12b3e7e6f8621f72970b266fcaa592e81dccef23c83640ed043ac306fb3b9d16",
        "feb5b9bf380e6ca4e0403ec5dd89aabe7ed5a36de342a0d7e24700cfa81fec5c",
    ),
    "robin_furniture01_6": (
        (0, 352, 124, 138, 4, 118, 128, 256),
        "38c74d7d7aab05335473693ca5a2d2ebf8d05a722d49da9fee0ffd58e8defeae",
        "cf91ba34a2d3fbc8e6c0c81e4b7fff4a719835273da37e82f28637051e3f6aff",
    ),
    "robin_furniture01_60": (
        (208, 600, 100, 113, 25, 141, 128, 256),
        "9d055dc415ee1f09969cf803944dae05a156ee792f90d9f333cc3d1357067c03",
        "c60372b0a2fbfb83577c30af04c0f48c6b528820e0dc71d52fefc644196078a5",
    ),
    "robin_furniture01_61": (
        (792, 394, 103, 112, 22, 143, 128, 256),
        "0e97402b4e1acea26e31a0ea82d64b2a9dc2930b56ebf037d9cbca8a6dea65f6",
        "dc2f7a728d613bf636ffb8e2fe5ee9fcb0bab551244de010c38d546b897479a6",
    ),
    "robin_furniture01_62": (
        (918, 371, 103, 112, 1, 143, 128, 256),
        "4ed62e3a2c36df3df70c6adb6e72d42b39ea5b1daeaaf037585dff54f5e2db06",
        "24980969a6cb8f1d88d8b0f990d6f9e509519b3e42547eccb9fe35d2d8bd4b39",
    ),
    "robin_furniture01_63": (
        (311, 499, 100, 113, 1, 141, 128, 256),
        "3831d86253b21e9a62ca71fa49a2e1558c5d950b130fcd930e9846299602cc22",
        "7dce6d89fa73a79cacd3fcc5b05b26f587addb0309b8ebd7f6164ee35c6d81c9",
    ),
    "robin_furniture01_7": (
        (636, 0, 117, 116, 0, 140, 128, 256),
        "42bca19e5a341606b795cad75aa9329e001233914fe6ddcf89696907add0f841",
        "a2d55f3fde588291164ed673d7db8451ecd90acc9554d0d5da78942f95affc17",
    ),
    "robin_furniture02_0": (
        (601, 260, 104, 120, 0, 136, 128, 256),
        "f678d8128423cd7455444303d038766c9661920651ef9aaed06a04ad0b7f991a",
        "b2a453b9816322793cf482d61556c0b8d460aca605f24c3326ed0814185f3ab2",
    ),
    "robin_furniture02_1": (
        (601, 137, 105, 121, 1, 125, 128, 256),
        "a6e95bb8c4612e95cb5ff65cea632e4ec5634cbf81fcb2caf8c40cbabc171056",
        "944ffcf660824add2676ee8c6be61dd55d5cbb4827745b91a19abae1030ad478",
    ),
    "robin_furniture02_10": (
        (938, 0, 79, 58, 35, 123, 128, 256),
        "2163f6df6f957625d01701073a298ec7069eb4d68a504c18a4c83fde08a13759",
        "2fea9504c0237c585236402e4cdbe394a18afab63f114f55f8082714d0f8f5d7",
    ),
    "robin_furniture02_11": (
        (938, 60, 79, 58, 12, 123, 128, 256),
        "acf3003a4aa1305181703b0bfbc331ac365b0bcbf1c618a2217b4453ff7f2284",
        "9f6a483856f767f4b6bce22bc13bc513dc5a875ceff9421624dcd6305414aa8e",
    ),
    "robin_furniture02_16": (
        (509, 0, 106, 135, 4, 111, 128, 256),
        "e39425495c83cae6871c372afcd3d64696a00279fb60f4806eb1c374d3011f7f",
        "af2458fa3ee71baf0edb87d93422e03df91201cec5df3e3339a890755ab3ca31",
    ),
    "robin_furniture02_17": (
        (381, 144, 110, 136, 4, 111, 128, 256),
        "7507fe015dd8d5a6657d4094623499b5a01c4562b1afd660486f560cf5032591",
        "0a38b1b39a1c3e78f90390b6a6403dd6cdc0757b74ef6c6d157238187c1cc49e",
    ),
    "robin_furniture02_18": (
        (310, 614, 97, 133, 4, 114, 128, 256),
        "9be136714c538b1cada8d741e4a8b3eaa544a05e613877151d36a16695af1263",
        "2ba6090c4a30a28128d05f0bda797a77c31ec92fe5be0a0837ab07a0d717a59f",
    ),
    "robin_furniture02_19": (
        (305, 749, 97, 133, 25, 114, 128, 256),
        "6f4e467364a4a87345bc41031927f1a3e364460ace43a2f1f9e4b2f4dbf9784b",
        "d7bb7acbd32359ee4c9ec9da60c5a34e5f13891b6cd3547a50792317f9a1dc78",
    ),
    "robin_furniture02_2": (
        (475, 282, 105, 121, 22, 125, 128, 256),
        "2e3e7897507515808affba887e57c69753d0d346d56d1ae27d70700c15773413",
        "b7b6658a2743fc2521f7e9745ffe0ad5952c8b55f168d9dc998eb2f6361fc5eb",
    ),
    "robin_furniture02_20": (
        (254, 274, 110, 136, 12, 111, 128, 256),
        "4d8fbb122241d1d306f4ecf329932bd0e424b8d268f9dbe95666e0b17db66bbe",
        "ff152eafd787e36780fac2637b1ac80295affff5bb5ad7b0c1be983c8f4dfb29",
    ),
    "robin_furniture02_21": (
        (617, 0, 106, 135, 16, 111, 128, 256),
        "c59d4baea50e092e8635dad4ae13e69c3ad16687777d98d84d88f2d0af559d77",
        "9408ba25f5acf2666e49f48463822ef88b78ff6712fead53079bacff8300122d",
    ),
    "robin_furniture02_3": (
        (707, 271, 104, 120, 23, 136, 128, 256),
        "fa0de2ba0c090901b408b165a058bd4f23d843b4403da333dec617e77b258617",
        "de7a2ab58e1598514cab3e678e3f790cbfe5e42649919a4795cf664c1cfa6d7f",
    ),
    "robin_furniture02_30": (
        (514, 710, 68, 101, 29, 141, 128, 256),
        "bc8eb656a11faf2e2e1a1b342626ddf849b3681a0b3bdb091b54738f3e255c9c",
        "ee13dbff12d4a62f17749765bc11e5f53c6b8732dfd89d1c49ce12b497d26978",
    ),
    "robin_furniture02_31": (
        (770, 471, 68, 101, 29, 141, 128, 256),
        "6a7520d12282fd2d4e0624a53e3a50ea8db7dcc853dce35ddb60c1936ed6cbd4",
        "d5583fdc8d0f975950e715e34e509526c8fbd2ddfc75b64ab52aa9861978ec42",
    ),
    "robin_furniture02_4": (
        (832, 0, 104, 255, 0, 0, 128, 256),
        "9bf1aab55c332c3c84bde3b122a68723a6c3336210a9ac391245f3ebc7479e2e",
        "75067cbd06f492e133a2f8e55f7dcb7132dbdd935b47562ce366c6882503e044",
    ),
    "robin_furniture02_5": (
        (708, 137, 104, 132, 1, 112, 128, 256),
        "1a743c5bdd400e75f395aed37987221c613d41bbfe45e56d469efc36c0703cc8",
        "8efa62f0be909f05fc96270685b339b605b1e5b4151270eec415cd52fee5aea1",
    ),
    "robin_furniture02_56": (
        (840, 471, 67, 201, 0, 25, 128, 256),
        "ee47a1000e9cd5f5c2bf0fe2fbbd14f9314a1f4643adf198632749852d9c7d39",
        "9a5600108a063fcfa70b8cf5e1a5a0ed694dc766517f06a1430faf860b37da08",
    ),
    "robin_furniture02_57": (
        (514, 813, 67, 201, 0, 25, 128, 256),
        "82369ec0061d5c2a29abe20dd86d3b6268f64a543a2bb84dd316db8d5761a397",
        "9a5600108a063fcfa70b8cf5e1a5a0ed694dc766517f06a1430faf860b37da08",
    ),
    "robin_furniture02_58": (
        (584, 798, 63, 199, 0, 27, 128, 256),
        "54f5bdcb136ba03c2e3f046233e53df30ac6171ff032fe8de03f480d519c36fa",
        "9a5600108a063fcfa70b8cf5e1a5a0ed694dc766517f06a1430faf860b37da08",
    ),
    "robin_furniture02_6": (
        (725, 0, 105, 131, 22, 112, 128, 256),
        "2f73c1454869c289033af4e29ae4926a43f397602039c8b8444f30146a8e5827",
        "086979c195ba0d2ca34f09f1821b42e1f68876f06930f6ef9b94ea620c712bd4",
    ),
    "robin_furniture02_63": (
        (767, 777, 63, 192, 56, 35, 128, 256),
        "96b3b507de23a8eef66e5de89799aa02a20097ccb83f95d9de17bdabf9d20e71",
        "80382af487620889ead5ffff3261acfd1a8f04b6f745c156431243f0f8f23357",
    ),
    "robin_furniture02_7": (
        (493, 144, 106, 125, 22, 130, 128, 256),
        "afaf40b5ec8b4980cf8f3686a62453c90c5425538e94f28e5ed08b077ebab0c9",
        "8b90c723c31a5368c137f2c6840af83c56139278b1452858b93b4424048b988e",
    ),
    "robin_furniture02_8": (
        (938, 120, 78, 69, 15, 103, 128, 256),
        "1221d000838df618b573489b43702ece26475b3a2b21bfaecade9997e20fcdcf",
        "82fcd172f6b394c15c22953d9f660be3913651d8492ebf4cf65379093362dc16",
    ),
    "robin_furniture02_9": (
        (202, 893, 78, 69, 33, 103, 128, 256),
        "30794b27571e2a1b2ded8602297af086a1bcf658a976397f4ec7e1a317abe752",
        "1e9d3197cc4df71235671c3e7723b7d286777aab4ccc60bab50a4789755839f0",
    ),
    "robin_furniture03_12": (
        (444, 687, 68, 101, 10, 141, 128, 256),
        "bb55d0f4f093d073c2230fd14e21ce59247624c6364a54f2d6c995b14d1117a3",
        "2d56524755a758df0e411dd3034a197ae447101791e3f628b0a2288d42e5f303",
    ),
    "robin_furniture03_13": (
        (553, 607, 68, 101, 30, 151, 128, 256),
        "bb55d0f4f093d073c2230fd14e21ce59247624c6364a54f2d6c995b14d1117a3",
        "17bc07b27658621d4280fe0f7e264b2f47b18af5321a808caeee060e7fbf8671",
    ),
    "robin_furniture03_14": (
        (444, 790, 68, 101, 48, 141, 128, 256),
        "0021864732fb7f7e639d7a165ebf88100d8f3d06ffaf98e0ffa6db95137a825a",
        "51c2d78bc671fbeaff0e36183c1e6b03a4b6e56fd5ab8b5598b4c790848bbcf4",
    ),
    "robin_furniture03_15": (
        (347, 871, 68, 101, 29, 132, 128, 256),
        "0021864732fb7f7e639d7a165ebf88100d8f3d06ffaf98e0ffa6db95137a825a",
        "ff83b0412d58b1488f04b65b2a9c072c767c2f4bfbdcb2c0f38b891fb5ebae78",
    ),
    "robin_furniture03_16": (
        (813, 307, 98, 162, 12, 84, 128, 256),
        "d2b3f8548843ad6dea6e2bd2b4e69c26ca077068c8a64e993d16fa711c4f665e",
        "a7402d44fd9838ea120c57a1c2e61fa8d1a0b036b84054f114a56f5bb4c57d1d",
    ),
    "robin_furniture03_18": (
        (713, 243, 98, 178, 6, 70, 128, 256),
        "4247d5de122acacc54fe4d1e3d94f99fd894fb8495d7ae573ddf1fcdc3c12c28",
        "31589371f6708515afdc587e57aced36dc7beda55a6dc608d97b4460bfa6cc2b",
    ),
    "robin_furniture03_20": (
        (924, 122, 98, 178, 22, 70, 128, 256),
        "0dca630e5e311fe5708d951a2eb31643fb1898bcac4485fd7eb21fb17c42c942",
        "747929477a6362ef998e1c08441a46caa9898824def7c9ab6f8c695c03b21bc8",
    ),
    "robin_furniture03_22": (
        (913, 307, 98, 162, 16, 84, 128, 256),
        "3d6cf30bdd9a13ccf64ce45e037c54f2e95be5b04f04698fa3d3731ea7e80883",
        "2baed0a14795d044ae88ed6ad40c8f11f683d979f270b6a92c82ed983782855f",
    ),
    "robin_furniture03_40": (
        (489, 852, 90, 123, 8, 132, 128, 256),
        "e9e8ee134da9f939518d8e7762f15934e68198f1fff3353800649559a5278a14",
        "f30f6df10db239c1e461d270863bc6f72084c0c88288fb8f79b5ee0e1696f942",
    ),
    "robin_furniture03_42": (
        (764, 366, 98, 117, 0, 138, 128, 256),
        "737b6cc1b6bf598c2a030d03ce2ce508f6df2176754f88497c86c8a765a3ff22",
        "31f579e5107b1b496bf62923ee9c55fad0afeb96b8d45cf032a03740c7666892",
    ),
    "robin_furniture03_44": (
        (865, 350, 98, 117, 0, 138, 128, 256),
        "f973f408634e09a6ec680907ccb88440742e37c06415134917e8bfa90925a21f",
        "814831dd0db3531eb78bb736d8af3dad840b79e0cf62ca3e27a50864886b899c",
    ),
    "robin_furniture03_48": (
        (0, 477, 98, 117, 28, 138, 128, 256),
        "fad037144ac2a597a473c1597df2b39399e622fffd97aebf450985f016e9e8c7",
        "8de2722c6b9204a29bba8c3491877c4a1b16ceb5566160f13bacc90125ecd683",
    ),
    "robin_furniture03_50": (
        (0, 596, 98, 117, 28, 138, 128, 256),
        "f39eac0f4ae60a93b3ef0bbd40d16e8f4c82ba78ef1755d60ff3e45f39b36219",
        "07718975a7f776119d8d8b9df8afb08f9772485b2a55f7cdc2bfbc9375eeb224",
    ),
    "robin_furniture03_52": (
        (896, 469, 90, 123, 28, 132, 128, 256),
        "b625df0a834e29d4a51875e169ab51005ce030294805e7bc810d4564356e9e14",
        "83aaedcb444bb74fc459c9f6474e863226a50bc5967fb700730ff0bc40a2a309",
    ),
    "robin_furniture04_24": (
        (100, 487, 98, 83, 8, 159, 128, 256),
        "e353864ba98363342ef5da1a4d9b2fd4b6ae4f00629054d4d50e7f5c1d5fe2fc",
        "ccfc406005e2007d3db6ed88b929e72cd1a8fd4787ac3198d9c6d00c0f77d29f",
    ),
    "robin_furniture04_25": (
        (224, 436, 98, 83, 20, 159, 128, 256),
        "f9ac6e52e2a67f736725a4a13e5c23d4b8c327eba342d816642a319cfea60053",
        "de3358d9a8b0bfb07a92cda58c47d3bc09d25fd9c63e30e734b8a78f88fd0a91",
    ),
    "robin_furniture04_26": (
        (100, 572, 98, 83, 26, 168, 128, 256),
        "4157cc8f4bb8ff4cea914e43415f23fb385f7cd13d285e7e2236974583e0f338",
        "e9df4acef5d272c571d728538dfc64b29e6e099ae7f5ca9e0187c868beb04924",
    ),
    "robin_furniture04_27": (
        (0, 715, 98, 83, 2, 168, 128, 256),
        "b6c6efe8014be02a91ef097e7f16fd302ece2ff66b252b7b6a00fadf42647226",
        "689c0a1cbb1c0726e7b46d803efcf8cdde58ef451f67ac42f2bd06fc8cb1dcd4",
    ),
    "robin_furniture04_42": (
        (256, 0, 121, 110, 5, 146, 128, 256),
        "2e5cafc51dec1af5896d392f9491e4d44bf74612a26aed0c30344ce7c4a13bde",
        "bde2015cd21e12f811170132d7491b29340e3e48eb3a330c52957ade76c6b391",
    ),
    "robin_furniture04_43": (
        (379, 0, 120, 105, 1, 151, 128, 256),
        "29c4404a437524ecd103038779651bbf2c2546bb9491e54afe4b563b7c55ffda",
        "052635098ce2747f5ffe39cd79f58cf3d0836c95ba34692800f566405f4bb22a",
    ),
    "robin_furniture04_44": (
        (379, 107, 120, 104, 5, 152, 128, 256),
        "fd6ac7f95f77a50ecf8381662f2b528ea71ed7d581154e2053fbb9fbea895aa4",
        "3a2e07a5d450420cad15fa733bca48137b35393c7859848fe06a0d0ea555a5d2",
    ),
    "robin_furniture04_45": (
        (255, 112, 121, 110, 0, 146, 128, 256),
        "f75462f6dca061d816b268152a8a5449e1af7b3a10d77e141c310621af07e0da",
        "cee5c49aa8e3dc1d5a239c5eb7967b155aa16152d434d3adbe069003e653cb03",
    ),
    "robin_furniture_light01_0": (
        (501, 0, 105, 196, 5, 50, 128, 256),
        "eaa1973c2dccd176a7d4c774807cfe6a6cb988ede2706ca189f5569863ecaed4",
        "e974493cf7a424056ffebcd44e90c57f575d6b9549058c784fc8bef2dad60c0c",
    ),
    "robin_furniture_light01_2": (
        (608, 0, 105, 196, 16, 50, 128, 256),
        "28e14d520cc008e5c1402a598fb726e6bcc2000d4499c9a78a40bc4ae7bf7eee",
        "7614a0d9dcf5c44d439f722a92132b17b4496ebc75ccc6c72b81ffbee26f8c6b",
    ),
    "robin_furniture_light01_38": (
        (711, 772, 84, 188, 12, 53, 128, 256),
        "30412ac3190a48d33ef5a1fa9915fb67ecf6eadb27418daf210a250da48a56f0",
        "9f78c767ba192bd4bdd7ee0e6c8cab3caa175fd40f873656616255e5c477e8e5",
    ),
    "robin_furniture_light01_39": (
        (832, 709, 84, 188, 30, 53, 128, 256),
        "5de7c1e00f808a2954fac28b513c058844dacb4f823110b7e449efa0c581ab41",
        "34ce82a620f5b8efc2e57e7c3f95b7ba3c4a1d5a7faedcee533ca85fe3032c5a",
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
