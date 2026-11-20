"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_furniture01_10": (
        (212, 590, 96, 115, 24, 130, 128, 256),
        "1b10e3fd6266b5da03b26db81afc7b64bc2b6baa07af49028fa8df0b51d999a3",
        "8d94d866690b2aad3000aa3a04869ba609c8f78dfd5b74679b54cd06b374cc96",
    ),
    "robin_furniture01_12": (
        (0, 855, 96, 115, 6, 130, 128, 256),
        "223def8479cd7e1674fe035626e408e33e8cf4d43476e70bc249948927df0da4",
        "e4af6417711f54086e3578b1e4c2d918e723c757967f376ee5fe23efe73c206d",
    ),
    "robin_furniture01_14": (
        (338, 491, 96, 115, 24, 130, 128, 256),
        "7c557eb7bd050d46bb48bfc7217018fbb61401aea6445a3a9ac0339e57378c0b",
        "958ed3254bb792cfe71170a4321397046e2d42a18a6247ec71cca6719964da00",
    ),
    "robin_furniture01_42": (
        (582, 382, 103, 121, 7, 122, 128, 256),
        "eedc9be8f57ee081cf3b0cd6949acd6756484c00cfaeab46345915f07e276f78",
        "2323ec5ab1a23c9916d099533571d4be38eb68583fbb446a2447298aeeffacd2",
    ),
    "robin_furniture01_44": (
        (813, 271, 103, 121, 16, 122, 128, 256),
        "a8ef25e4319e5ad4d36a63abaaf9258a6aa7e6b1caa2e28a5c1f14fce85a338e",
        "d62b2f9bdfba3189eba0b3fa2e028619592ebd22f138ba5fc80f6d8890248326",
    ),
    "robin_furniture01_8": (
        (103, 789, 96, 115, 6, 130, 128, 256),
        "095b8e5936061248f2347386853f5e695cab1cd8781558435bae411667c479af",
        "2f777bd6fe6109978ea12aaea3bd90940c8b45b960d3181b1ecaf18eef64823c",
    ),
    "robin_furniture02_24": (
        (347, 974, 55, 33, 11, 92, 128, 256),
        "79abf2f080833ace1882504e839f298be9ef6106afc04b274464fad95acdc9b5",
        "cadc603a216314f1b9b4dc029f1aca6f3d61642796b0858f4d00a97abfc45a34",
    ),
    "robin_furniture02_26": (
        (164, 957, 65, 62, 2, 92, 128, 256),
        "cf3c986f21195f2e0331e27b69fd84b4138ccb1b48f613feeb1f4be137af2bcd",
        "3c64396cfa6ca4c297ac915863dc666f9e7c75e5c8b329f6232066d0d14b33b3",
    ),
    "robin_furniture02_28": (
        (0, 837, 89, 129, 2, 110, 128, 256),
        "d05dce30cb227ee5cb951c2ad17ab82386e0f7d19c3c6229e3c9b45906096995",
        "4d1ed9bd935b92f1fb0fe9ac30bba701c96910a1112dfcc6cfb296cf3409186a",
    ),
    "robin_furniture02_32": (
        (283, 509, 89, 129, 35, 110, 128, 256),
        "30be56f48bcfd1447a0f1c2f5b6ed4d5b73d82bf1bd48a0417df98ed696eca0c",
        "2313b6267f3286a5770b1f48080ba7c20012895b47625afcd022e6529fa4e08b",
    ),
    "robin_furniture02_34": (
        (417, 893, 65, 62, 59, 92, 128, 256),
        "073cb4ad8a2fa90c92000523f4c4da527a2920162999a8ceeeb3a0c7532e54c7",
        "935859fcbc0f7e6e538915f4d6ad78c693dde1383365aad08fcc96f387134152",
    ),
    "robin_furniture02_36": (
        (417, 957, 55, 33, 60, 92, 128, 256),
        "6f2daf1989f01ffbbebc27f52502093d2e6d3f9c13951741349140e2329651eb",
        "a5fc25ff00b434814b09f2709a6a29bab8c35f52e9cac13b2a7cd9d6ad80cc6d",
    ),
    "robin_furniture02_38": (
        (975, 471, 43, 119, 27, 101, 128, 256),
        "cebb4cd0a101a7b6341fa31c1280ab4fa77b0aab7640124b88b54fc7193453d0",
        "6257c685705fd9dfe2d35b75f439bc8a0a4306c1fb6f478a33b57de3b9b9ae2c",
    ),
    "robin_furniture02_39": (
        (713, 846, 43, 119, 56, 101, 128, 256),
        "45bf0aac6a30c930ef5db3ec3f705266983ef6ccef096dfaa46400295aeec990",
        "3216711f1812d97c1dc95c858b6879ca0bd1fd4d9632f521f3405660f783e1ab",
    ),
    "robin_furniture03_0": (
        (0, 121, 126, 119, 1, 136, 128, 256),
        "3c214082b7a5e42840b674e80e88d3c42873fd72b0b384cf477cbc2a36cacf8d",
        "fec694d769e366392b0ec641e5f530ba56ae01437ee934b3510220c4588474a7",
    ),
    "robin_furniture03_1": (
        (0, 0, 127, 119, 0, 136, 128, 256),
        "5055613a39fa5d489f228a999267f15039de54904cbb9c0c2eb1c64edf6608dd",
        "3455f016516b33cd6a9af1aca33156f336575cb79cad6c0ad8cd9419310c3001",
    ),
    "robin_furniture03_2": (
        (608, 0, 105, 131, 0, 124, 128, 256),
        "346e9f6a622b4469cda9721e02d81bb3163b123054cad9e558d8bc52733aad7c",
        "6b18cab2e47650bbc490e968cde69e7238a484c72253bd6a0515a14e2ac32ae8",
    ),
    "robin_furniture03_3": (
        (821, 0, 103, 120, 1, 125, 128, 256),
        "2eea12bb2a7ce0532175f257246b72471f52f10bf8e69b599243c724be076e8f",
        "3b50f2f4053f5dd8ac797630472a03b0ca13b6216ac365f1a955e47e6820e238",
    ),
    "robin_furniture03_4": (
        (129, 0, 124, 121, 1, 125, 128, 256),
        "a14cf603bdffcbbd7c3a3c4bf32309c6eb94d2f283ea09dfc801e23eb127c828",
        "e87562ec4b65baf2de6473b393e2dd0983b55347842de753c8262f202935911c",
    ),
    "robin_furniture03_46": (
        (448, 213, 105, 120, 1, 125, 128, 256),
        "465e959049aa24aabae9761521c755b3b53970ad4a4d3a082a995dad4c483f74",
        "7b078dc20f16c93eb5ee2c9627cba0251f3d4f95672f5e64aa02715b64454259",
    ),
    "robin_furniture03_47": (
        (336, 346, 105, 120, 20, 125, 128, 256),
        "5e7f8e53ec5a05b58b2ba96af4c7566d40f7874c849e240321ad500ae50d0c7e",
        "5347958790115130c0f607d3fa57035a9d572e44eaf6e08e4639bf6008f374dd",
    ),
    "robin_furniture03_5": (
        (715, 121, 103, 120, 22, 125, 128, 256),
        "f32197fa21867bd7b5b8e197281633d24c1a8256d53202d715eb5cef151048b7",
        "bcbbe28d367e5f1886b5ab21b046eb803b31073d35a05ebf9c1263979352a189",
    ),
    "robin_furniture03_6": (
        (501, 177, 105, 131, 21, 124, 128, 256),
        "c58f8ebf394112ffc404ff251fd3ca10780f7c3abd38a1a137b0e42f3c8b4c8f",
        "dcd705ff97d0b50a002ad9558335785f8c9d9fbecdee25bc104045c7eec8b79b",
    ),
    "robin_furniture03_7": (
        (715, 0, 104, 119, 22, 136, 128, 256),
        "4f1c4daa3e23e6f49fe54f53ea12cb1650199334003319359ddd292ab18da12f",
        "4536ce7a7ee82d36bf287c56f3e10d53668a9c28ecc087a957427cb0c67c501d",
    ),
    "robin_furniture04_48": (
        (802, 485, 92, 180, 12, 0, 128, 256),
        "2539119c95b27024ad62101b080ad47c58e8d7ac148c36636ad85b72066369f6",
        "cff7568eb6684619fad0b8c0a6316dd1c1cf6980d58bd95df176727c957f8da8",
    ),
    "robin_furniture04_49": (
        (585, 697, 92, 180, 22, 0, 128, 256),
        "c883890d29bcc8388d8fffc7bfcbba01622fe496d5ccfcfcf21932e9036f80c1",
        "e29158fadee62f0dad59c5d081108f6dcbf766a9c11540a6e648ce03aeb48355",
    ),
    "robin_furniture_light01_36": (
        (499, 390, 99, 187, 3, 56, 128, 256),
        "c8bd45095207215acee65f707fa5d0bddaceb64da84c9a8e076b09a4216a19a8",
        "bfe82a3a421e94daa685dc477e7ba48678ad7a6ef321b122c118439b7e0b2587",
    ),
    "robin_furniture_light01_37": (
        (208, 773, 99, 187, 24, 56, 128, 256),
        "fbf5bb6438392e6672fdc85c828aa7f899397d082aebd96e8270cccd68b5f33b",
        "e8a959b28cdaf2f69a0c794f5d5ab6ea8ee02e250da076413ff30013b9748a67",
    ),
    "robin_furniture_light01_48": (
        (0, 392, 114, 115, 14, 136, 128, 256),
        "89c261966016f91dadfe0862b01b8425346713fc28f89c49a0dee7bda6bf40a0",
        "0dd5350acf1500fd7b01ee4da38cc33d44e3227e11495693f8f567ca2b63f189",
    ),
    "robin_furniture_light01_49": (
        (0, 0, 128, 113, 0, 132, 128, 256),
        "94440cd5559aed37583f544ff8ddeb1825d84c402f3e122d830a8c80068fd129",
        "14d1c54729e497d82da3855eb12a3273e4d07df4ec79e31dda245b82c0411f90",
    ),
    "robin_furniture_light01_50": (
        (0, 115, 128, 113, 0, 132, 128, 256),
        "14f73e7181acdcad6f7ade681675ce6d92ee368cb9c6bb21471a3d05af7f4f32",
        "79cb39c1291fdaca696dffbcd6fc93b0f90618f0937282db53ba86b22d901ac0",
    ),
    "robin_furniture_light01_51": (
        (116, 392, 114, 115, 0, 136, 128, 256),
        "96a01c7f5056a531cf0d10d6ad21b6d43c8576e29dffde97c8a50f4170d846ca",
        "b26d40bceb4fce31fd13d04d6f5023bd86b460b417b725d56b10775635b09e43",
    ),
    "robin_furniture_light01_56": (
        (494, 930, 86, 74, 12, 93, 128, 256),
        "2697ba6649b54e2b3246f28807550c68e5d07285aa34b005ff67c717f9fcdda7",
        "a7d443cd2f9adc240486d9a30572b3551f116e679a4ff5269b5c6b67d0eb851d",
    ),
    "robin_furniture_light01_57": (
        (924, 549, 86, 74, 28, 93, 128, 256),
        "fe2c076bf52fe7154a36025e62856a22d8c8acbfd9773374d6aafc16b1eaa360",
        "0c1db7a4d1bc76f71d0f8852a44bc076c603f502e13ad1d190ad782c6bb82573",
    ),
    "robin_furniture_light01_58": (
        (0, 899, 88, 66, 13, 106, 128, 256),
        "32832d380c6f234647c0e3f42184e4f7c7039ae3b779abc2d410a5c43f0f41b3",
        "177e531652598b54687cfceca87b3194bf8f01c82daffabf889451cd8fbcf9ae",
    ),
    "robin_furniture_light01_59": (
        (404, 919, 88, 66, 25, 106, 128, 256),
        "a8efd396a694c7b72d1fc7b603f19eac34aff27eb6d37f26d86a91301b21dadb",
        "d2219598da9c89a4a917e6e2a785a02cc028e1faeff1bbca4a758c9be8170609",
    ),
    "robin_furniture_light01_6": (
        (927, 0, 94, 168, 8, 76, 128, 256),
        "459ee8d17b0b9c75fdb7506b35485a2ac96f2bb73c0c5c6f9356ba8c4c3ada51",
        "003a480f4189825f6e74e10f2380494fa4a4b5857b90819ba4b3497b7d9b0092",
    ),
    "robin_furniture_light01_7": (
        (199, 749, 94, 168, 24, 76, 128, 256),
        "7799c67cdb618db4fb9ec849fdcf9ca371ad665effc8402a1e9e27f4537e1156",
        "18ae90b51a4ada563ee5af10301a8639e3be4029a10ec1e2efe140ca1cdb48ca",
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
