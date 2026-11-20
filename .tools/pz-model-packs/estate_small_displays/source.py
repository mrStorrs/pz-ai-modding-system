"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_decoration01_0": (
        (436, 500, 87, 67, 18, 92, 128, 256),
        "fec175bc74c2aa947ffd123c0f3cefa8e2b1de6892d190215b6d3f1cbe113078",
        "ba192207980264fb0c7da8de4ec2dd40e8e2e1ebc05fdb01326334b0da1619bf",
    ),
    "robin_decoration01_1": (
        (201, 794, 86, 78, 8, 97, 128, 256),
        "57423764138acc9f1efe5e7b9f29a0625dd6ba879ea3559cfdfb452f8ba684bd",
        "ba192207980264fb0c7da8de4ec2dd40e8e2e1ebc05fdb01326334b0da1619bf",
    ),
    "robin_decoration01_10": (
        (366, 919, 71, 56, 14, 115, 128, 256),
        "eb6b7313fc1c0f47ec529b67aad80ada3928fd92db7903d8c500949e9404a0e1",
        "2f0593c3623a0f0038655cc367cc08e8d07c0a4a3279f286a1b5b5e2f3833e21",
    ),
    "robin_decoration01_11": (
        (724, 695, 71, 56, 39, 115, 128, 256),
        "bcfdc72657c97703d92e09a67139434c02fb083ad62f7a7fd1a4674fcfcfbafc",
        "52a5f6e82315174936f3938eccbb2a1c2d3097ff964a43a72440d9250ab3e360",
    ),
    "robin_decoration01_16": (
        (644, 832, 69, 88, 18, 83, 128, 256),
        "d6bbcb572c57c99d0e5fac3ec668b0c0eab2a42db2a27ce3dc30ec8588002348",
        "7dee37cd904a7d832b6c9be808f22afced37c99819eda16276036deb82c66745",
    ),
    "robin_decoration01_17": (
        (559, 926, 69, 88, 39, 83, 128, 256),
        "1f60d05baec2f139e8c9ac9634fb79560304570dc6de2162f006d49a658d8070",
        "b2e9185167c688c5ff84cb693aee9285e3bc34c841bd09926188b4e82615b491",
    ),
    "robin_decoration01_2": (
        (310, 692, 87, 67, 21, 92, 128, 256),
        "ef0e58f38e0c6541f889c6831384a334c72848c0d407172f09b92822ebc33250",
        "c6ef9f1a386d6a8fb18cd57d8ff0fb0976e1635e0279a679452a26b77061d150",
    ),
    "robin_decoration01_23": (
        (797, 695, 48, 76, 31, 85, 128, 256),
        "7bc270b0ce1e96c1d8b55a3998bc8c3ad991562f0104aff99bdd3b6c1d6d2a4c",
        "1b5d2fbffdd5aa92ba3bcf45a49168b6bda5c0f08e9782f329ee8142792d6169",
    ),
    "robin_decoration01_26": (
        (0, 972, 69, 46, 28, 121, 128, 256),
        "8ad646ee5152e3022f17b6431857cd52a74901d02c856829145c7ac70507a4d0",
        "002d6ccb6652c01f32fcbf60c38c9ab3e12c5a8801790d43c0fa097657b8b68c",
    ),
    "robin_decoration01_27": (
        (795, 844, 69, 46, 29, 121, 128, 256),
        "ba7b44edbefda9e158ff0a7c04723db8082280e033b9ef6e8151594af97827b8",
        "32a5f1e86c76ec93405d3a6084498f8118f52805e8c5be1a2762b758c3eca77c",
    ),
    "robin_decoration01_3": (
        (436, 569, 86, 78, 32, 97, 128, 256),
        "91617917a2d302a48312caf82cbd3ab199687e3f09924e09c1c2f88a929891b9",
        "c6ef9f1a386d6a8fb18cd57d8ff0fb0976e1635e0279a679452a26b77061d150",
    ),
    "robin_decoration01_44": (
        (184, 942, 79, 74, 14, 98, 128, 256),
        "519fd0bf9d30e1e705381c9603684b0466df15cf91cab2c0bdef2be19d55ed51",
        "c8755897d2ffbc53973016f2ff78a62c4a7a1e608011539f923a22afcdf087af",
    ),
    "robin_decoration01_45": (
        (399, 744, 79, 74, 33, 98, 128, 256),
        "6495ed81ecce41eb747d92f1d4e17e1552c879d8073501670bf4e0b9b600b2dd",
        "a2c126151d4351a53b32d22f8e2228ac1b6ab11576772724b330ea06271a39f9",
    ),
    "robin_decoration01_46": (
        (302, 761, 83, 66, 14, 106, 128, 256),
        "887a19c0b3eb21f6d749b71af9eb03f97b0931e1db41308996a04cf49b5ba1b5",
        "30dd8cce3ff0d353f027242166db562843625fe34e5dc4c9418e44f0d74b553a",
    ),
    "robin_decoration01_47": (
        (201, 874, 83, 66, 29, 106, 128, 256),
        "398eee6a9cd1a6f363d8d856ccd3c086a4b9e909766da8269f68be1c07426d81",
        "95aad7ca244494d5e6e34f99f0df8356c22de5f7c4f7bb8a55f2e90f0dabfbd4",
    ),
    "robin_decoration01_48": (
        (480, 749, 78, 59, 15, 113, 128, 256),
        "de64fdba4d41fb9ccec8a07a5e46088ab5f9f0fda246a68ba6361aefefa78164",
        "dee874a1d6e2e8c7ea08e973a7cbf12a627d73c17155d9d73bd4e5b9376cc055",
    ),
    "robin_decoration01_49": (
        (690, 565, 78, 59, 33, 113, 128, 256),
        "3294a123e1de24f3161af71cb34fc36095a5056f1d1995e6afe899685e16e9fd",
        "ed601f54e26fa21b848844b5ca03a315b219a60a095ec5493671aadd84aefbf4",
    ),
    "robin_decoration01_50": (
        (98, 963, 79, 52, 34, 126, 128, 256),
        "a0f1c5009236691e5d5b05ead771e6b5a42d348909516221f1830891c4ae5f55",
        "eba8d8d694cc16845be8183c9046d3a12ef9cc9c902437c7230540c933cc6bdf",
    ),
    "robin_decoration01_51": (
        (609, 565, 79, 52, 13, 126, 128, 256),
        "0791df5e6e1f0bb59bbb00b8e64f511e4125d5c9a29224820007917a7d0f8499",
        "0e8a2d6490a4f6c3b120283ad58981879d95a2343d67937ae02e5413ccbf626d",
    ),
    "robin_decoration01_8": (
        (611, 489, 80, 74, 13, 98, 128, 256),
        "05ba0ca48a09f105fa8a0646e0484d3cdc68da0daa9e95b322f86076d7a38ec0",
        "75c55bfbbde8f97f9f8e746cfd26a080601640fa8ca8ce6367065d86d426b4f2",
    ),
    "robin_decoration01_9": (
        (289, 829, 80, 74, 33, 98, 128, 256),
        "cc61db9e19e3b785408c6accafb5dd98abbdfc8bc9dceb1068110e99d46957d2",
        "bfd7641b0cefcbd880650d15cbd61a5c80d35b9556f36eedbc813b4240d24c39",
    ),
    "robin_furniture01_46": (
        (783, 688, 64, 176, 30, 64, 128, 256),
        "591e48934905bbd3c47c9d981fd2c1f1a815e60ff3e7a4a17e9a9cea576c34e9",
        "c8a1482945f714b0af2f01b56e57cb556e41e5561f499f6c69fd96b2a7984158",
    ),
    "robin_furniture01_47": (
        (849, 708, 64, 176, 32, 64, 128, 256),
        "9386de5fae9d22a5861b2da7fc6bd9e46493f6aa8fff246bf15160a6d1c14f49",
        "7887730d16ae4470ac259340a414e5b79da5fde5c6c73f4e2ef4d66a4dcaacbd",
    ),
    "robin_furniture02_48": (
        (926, 0, 86, 71, 11, 167, 128, 256),
        "1a695e65614cac8f9683e8449b8efbf6074eb731e8e38cc3e0f0c3c862aef1d8",
        "d9e661c9351f9f6ba8bf7c24441d86804aa4b473eec15ebf86261386c368350e",
    ),
    "robin_furniture02_49": (
        (91, 840, 86, 71, 29, 167, 128, 256),
        "5447cd2bd0a2d217fcfcab83c2f89fce63300492777be04d469b256c8a76c7c3",
        "c8b5b3e541857b3cd6202b3e6b131224fdb25a2c22e0dc2dd13e14c6ab86f114",
    ),
    "robin_furniture02_50": (
        (0, 725, 91, 110, 7, 131, 128, 256),
        "a1390d37942767709cc7d1d16f48d59b5d798108242c2609405f462ce262ffdb",
        "ef93be0706c8a3af28d7030602cfe1118611e9c2140516aec69d334f61a6a86d",
    ),
    "robin_furniture02_51": (
        (190, 508, 91, 110, 28, 131, 128, 256),
        "31134f4b208c03eef34ba9ce4d2cdd8bb57ec53ff5a14aae74b83a88efee7492",
        "a093acfb777a237edabf63cd714aabd452f08d580a9b3d4bd8f99029dd7e660c",
    ),
    "robin_furniture04_22": (
        (660, 946, 68, 64, 38, 101, 128, 256),
        "d68220c3d1135962f24a576f762b4e5bcb6703f97e8a8a3b6be721a0f5e2a415",
        "f5c9a44f43de1dc28b1c3196d917227c618c9faf209cafc5d3b3e4ea93ef8797",
    ),
    "robin_furniture04_23": (
        (730, 946, 68, 59, 24, 114, 128, 256),
        "ea44ed67291fa9fb957c610e864074f32b08491a83380b579bad5a5e3eb95751",
        "f5c9a44f43de1dc28b1c3196d917227c618c9faf209cafc5d3b3e4ea93ef8797",
    ),
    "robin_furniture04_46": (
        (295, 908, 92, 88, 14, 80, 128, 256),
        "32119bf3b7ece40ccec64d68a27aaf292129ccf0e08e8874316ebe343d8227b3",
        "fbfccec21aec6511d8b27fbe97905598799c1aa4cfbec0146ceeff680ac84729",
    ),
    "robin_furniture04_47": (
        (224, 365, 108, 69, 8, 102, 128, 256),
        "ad3ab63113d539cb662dab2170b3359edc936e50fc1383849cda4524e597ffaf",
        "ad174a3ce05165391da7ef14fd27878a3bbcffe333adc1c722395ce20fa97586",
    ),
    "robin_garden02_52": (
        (253, 503, 82, 70, 21, 97, 128, 256),
        "a31ac02fb208aed18e05aef2e3dc0519749d285483c9b7891ae198c541c30d78",
        "d87f0cdc7e9fd7894719be9648f7a076dfa82289b85c743af696d8ae8e7d4902",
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
