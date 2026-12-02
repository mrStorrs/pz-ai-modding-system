"""Build source-specific solid reconstructions for DylansJunkstacks01."""

from hashlib import sha256
import math
import statistics

from PIL import Image, ImageDraw
from model_geometry import Mesh
from junkpile_materials import worn_finish

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"DylansJunkstacks01_{i}" for i in range(64)}
SOURCE_VALUES = (
    (439, 504, 102, 216, 13, 36, 128, 256),
    (860, 357, 111, 153, 7, 99, 128, 256),
    (747, 285, 111, 213, 4, 34, 128, 256),
    (434, 722, 97, 141, 19, 111, 128, 256),
    (753, 0, 117, 157, 0, 93, 128, 256),
    (111, 684, 108, 206, 8, 47, 128, 256),
    (741, 500, 92, 193, 15, 56, 128, 256),
    (642, 584, 96, 183, 11, 67, 128, 256),
    (0, 450, 111, 148, 7, 98, 128, 256),
    (867, 181, 111, 174, 10, 78, 128, 256),
    (109, 892, 87, 120, 10, 130, 128, 256),
    (753, 159, 112, 124, 4, 119, 128, 256),
    (434, 865, 84, 147, 21, 109, 128, 256),
    (629, 167, 116, 156, 6, 96, 128, 256),
    (0, 600, 109, 204, 5, 48, 128, 256),
    (642, 439, 97, 143, 15, 105, 128, 256),
    (508, 234, 118, 153, 3, 97, 128, 256),
    (0, 806, 107, 132, 0, 119, 128, 256),
    (221, 732, 102, 161, 14, 89, 128, 256),
    (113, 499, 109, 183, 8, 68, 128, 256),
    (835, 567, 74, 244, 23, 0, 128, 256),
    (543, 503, 97, 238, 27, 6, 128, 256),
    (256, 267, 122, 136, 3, 113, 128, 256),
    (0, 312, 124, 136, 2, 118, 128, 256),
    (384, 0, 125, 132, 1, 124, 128, 256),
    (224, 499, 108, 231, 4, 19, 128, 256),
    (126, 280, 123, 217, 5, 39, 128, 256),
    (0, 0, 128, 166, 0, 84, 128, 256),
    (872, 0, 113, 179, 0, 68, 128, 256),
    (334, 504, 103, 206, 8, 36, 128, 256),
    (511, 0, 122, 182, 2, 71, 128, 256),
    (372, 361, 117, 147, 5, 105, 128, 256),
    (465, 697, 109, 220, 16, 34, 128, 256),
    (386, 0, 123, 169, 5, 85, 128, 256),
    (258, 166, 123, 167, 0, 87, 128, 256),
    (0, 661, 115, 168, 6, 85, 128, 256),
    (796, 608, 103, 167, 13, 80, 128, 256),
    (690, 599, 104, 189, 1, 67, 128, 256),
    (465, 510, 111, 185, 11, 62, 128, 256),
    (878, 0, 118, 170, 1, 83, 128, 256),
    (855, 413, 106, 193, 16, 53, 128, 256),
    (796, 777, 100, 159, 22, 93, 128, 256),
    (901, 735, 95, 180, 6, 62, 128, 256),
    (351, 510, 112, 212, 10, 41, 128, 256),
    (115, 870, 111, 133, 4, 112, 128, 256),
    (0, 191, 125, 246, 3, 0, 128, 256),
    (635, 0, 121, 246, 0, 7, 128, 256),
    (235, 494, 114, 207, 8, 32, 128, 256),
    (507, 184, 118, 189, 2, 61, 128, 256),
    (130, 168, 124, 162, 2, 83, 128, 256),
    (346, 724, 111, 177, 12, 70, 128, 256),
    (901, 608, 102, 125, 8, 127, 128, 256),
    (687, 790, 103, 123, 3, 116, 128, 256),
    (758, 0, 118, 184, 6, 71, 128, 256),
    (578, 509, 110, 162, 13, 83, 128, 256),
    (250, 335, 120, 157, 0, 91, 128, 256),
    (118, 471, 115, 171, 2, 80, 128, 256),
    (258, 0, 126, 164, 0, 88, 128, 256),
    (118, 644, 113, 224, 3, 28, 128, 256),
    (130, 0, 126, 166, 0, 89, 128, 256),
    (491, 375, 117, 132, 3, 116, 128, 256),
    (127, 332, 121, 137, 7, 114, 128, 256),
    (0, 0, 128, 189, 0, 63, 128, 256),
    (627, 248, 117, 238, 0, 14, 128, 256),
)
SOURCE_RGBA = (
    "2434bca88cdf69bb0de5c370340c586193051e1d253c38edcd0e02a0f425afd2",
    "8b43e15fc39a3df8174a734b764653fc40afef391bd5a0ced5a2d3d914a294dd",
    "ffcdae5f60fef9d54a7126f7d2def865570872f5c0f14de424f4635633707e9c",
    "a318f7dd4bf7851e4391428272c03821b1f94ff56f89e73c91671ec7de6109a2",
    "b4cb4b88173b53bd670ed61bbdc9314951f121569cbb028d23a2fe9167af5857",
    "4ac1168bf6fabd003f05cc010fde76c279d4bd708dfa100c16484c6ef126b1da",
    "277645392c77efe8e77e4bf87884337b11ea23abe6ae6219c20806b90ac97715",
    "fbbef3ff5a25957094ed732250c21144e5f281ae111d207b2dc2694d96278a6f",
    "41a8bc9350e4268289c594c8ca136fd04cb8119e0fac1a2e7ff67acdac845b24",
    "51314624b698bb7336a173944266219f74a830b0e12161e65e82f574a6ce8796",
    "ceba5a77ae9ad0ac91a55ca29cf1570354ec7fa2b1b7d8e7bbf075fbbd5e7dcd",
    "3a4643d57bae934ebf5ade4938d2f9b179f329f2bd8234fa855c2c6b62d3b1fb",
    "c0105e4e4c7804f034be20c72d7f51d0f6758c7b7498c747e261849fa27ea6d0",
    "1bccf052843d54a938dde05b868b38830b2481737a70cd77e200460bfc7ae6cc",
    "24e463825d4dca3ef5feddad5d617a91df2e90a9dd1b42d580e1bcf7a57b4408",
    "b5e3e3bfd7657b41874b4295119958a454c8afd149cc004489c40368505cf50c",
    "d88d86d05d42a53b2a820bb0f60829cda025846d30da2a986ef9c5052113c130",
    "f06f687ef7f28f8aa006f15d46e8e96ee57944269c4650b993e81fa77bdd54a5",
    "5bab0b075a005d3aaecaa413f864420f34404055dbab2ee2f0d3bfe8aa802874",
    "06e2881997fa175aa613a455d47cd5b24d6a53d062f3ef3d5b0b1f70b17eb38e",
    "2a5b1cbf2ba90a9e187e4d20078122831697ad88338e55e9af8460f3185cc2bb",
    "c75ce69f7b0a0907f4a1885b4b98339ac70bd91388978cdabb4a05325f277e48",
    "b8a58016da305aca34b7e0d52537554e9acce5a5651c2fe2eb2cce351b88409c",
    "3bef31c70b500434e2ca941e6d4c6e870102e24b9ff758d672f01b5998d2c34b",
    "8bcae060853ccea7f0a6d143a09b093915e26ddc3eee9769bab74cb69e4cac78",
    "abbf7f797a9f8e0574caa1045996f9141cfd9925d46a4f6c37b18d351ebbb7dd",
    "333033e72fbe7ce7c0cddfac2fee037c04866d4c8c6f7af5227d9ee25fb6a021",
    "603ee35d1c3fd2a37cb67ba3047a446d40e3054b764182d8d77ecd8e9405e1aa",
    "7121a707bfb099b48986b8d872465165e5ee2c9409711c9304a341364c9617a3",
    "00f3d7916cac21a615d9dad6b250b452906f0574b3c214aa722d938ac4a91a22",
    "90881c42f1f68cdde5267d328ce1bb9e3629b04ff724ef41587ea17a9aff3cb9",
    "571e4e8e3d4fbe9c8816dea3f7219d5d47e0b27b64eb0df6f5f68c8b1c7b4701",
    "73936e336b08932bd06cbf828688ad5aac0dc69e800a19508e06103da3f3f200",
    "3f0fc3999c7d0ebbb66a770d69339fef87c69caf5c848be1efcea7b96a442ca6",
    "b61c384c7254654be97bdc7729b54846ce2d26c1a34a64d26ba981fa544ffc5a",
    "ddf04491113d2fb17cc1d212be33bc07fe983893bd9f498f2d84a31b30cc7147",
    "7f787a17f2e4819ab51a7bcac9281959e6ae192ea8284211a26e4d5b6634b4e7",
    "7cc0c403952b4154fb8b2b73257d5955cb4a0e03ef5addebf98855dc17074d66",
    "d71d1eee39227a258872e360578a772b64b068c913b8d4370b0cfc80dc535fe2",
    "1805e611f3ab4a9a413e5e56500713b78d9d46f9aa1e8b916c2cd46c4872620f",
    "91649d83abf65c86741e871645273019776b91d4c3871dc5cce359621d1fcd0c",
    "a8abca2b94c916ad90bc66cbacba9272298239ab00de1390dd6d50da313cf2e4",
    "f437e197414433e215e49042fbd52ac595ae32812cfd06a2b290dbe70f89cc69",
    "e2cbf9c8dcf79224286b3acda1dbb37e1494466965a8d2af06c90a93ce0bb627",
    "44014e1c7679f058e852909b03ef9719d003153c6d1d669889656bce044f694b",
    "e68ae1f7d3a5875c85d47f85fb255012fe716b71d183ea0dc5c76b1b3afc9d30",
    "8c36a10ca229475444665e98718759909cd21f8d3e6e34d5ed542ed7befc8887",
    "b6e0bc08f53ba89859bb4a81da40b4a6e3e33f0a850fab24025b618599e4cb53",
    "6d89114ebf7f23ebfa170e0da92773c21b35492e598f4071b3dfbbb83d87d1a9",
    "13fceb69c9ca4be184f4ddaa9537dd4f7356da2b52a0ddb371c847817e88199a",
    "059f580543dce08a998155d85bbfef42ad6e8ac3fc02075251a6f9fb50e37977",
    "c3a8893c787fed303a584081530f717a5f0b876b4cc8e7df3c9090f25123a623",
    "1eabfc55bb31311dc36f95d0de857bdb8cfa5b36d392aeb8b3337b481332ff46",
    "8f0cf01074a020b2d6374aa12fe1751e255ac16f86c8eed921148af096456cdb",
    "f3183e1e071ac9bc3ef45c377530494159002acfde9fb1b48f33331ea9750361",
    "484f5a6042ed25d374951a4b944af200e6ddd880f382f0519d3ab3534c1bae15",
    "d53c2d43653e3db514180b3e6b4c0aa06bf94746ed01762aa280f65cc6c6e38e",
    "56ef668f2859f32a46bc89d85e48ddc7ff91acbbb48a72e566b122e2abaa5946",
    "208ad030b860ab828dd5b7a3a2071bbc54a2b2eb4a170a67e55333bfa9afb48f",
    "928bb3412e3cade061026544e6a2fd6ac0e892d12f7cd32d68d247555c419bde",
    "16f7709ce500f5a0c49d7c71b0c75a637342ef6d48c476c3e91319dec5493ac8",
    "16c2038e47e8845e16c337d833ab48d17a8f37a81209f9cb070c0d991f80bf6f",
    "49fc877f169fc4ce58ba23d739d4421743766020dfd0f4d780ed6d3577b57000",
    "ffa53e6036c5168f816b5c3f6012a8001dd9145466ab7a1cc4d9c62baca6bf6f",
)
SOURCE_FLAGS = (
    (0, 0, 0),
    (1, 1, 0),
    (0, 0, 0),
    (1, 0, 0),
    (0, 0, 0),
    (0, 0, 0),
    (0, 1, 0),
    (0, 0, 0),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (0, 1, 1),
    (1, 1, 1),
    (0, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 1, 1),
    (0, 0, 1),
    (0, 0, 1),
    (0, 0, 1),
    (0, 1, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    (0, 0, 1),
)
SOURCE_COMMON = {
    "BlocksPlacement": "",
    "CanScrap": "",
    "CustomName": "Junkpile",
    "IsMoveAble": "",
    "PickUpWeight": "250",
}
SOURCE_MATERIAL = {
    "Material": "Fabric",
    "Material2": "Nails",
    "Material3": "MetalScrap",
}

# Constrained fixed-source measurements across the complete opaque hulls.
SILHOUETTE_FITS = (
    (1.2, 1.02375, 1.125, 0.0, 0.03125),
    (0.9525, 1.07125, 1.2, -0.0117188, -0.0195312),
    (1.11875, 1.2, 1.075, -0.015625, 0.015625),
    (1.16625, 1.0475, 1.1, -0.0546875, -0.0390625),
    (0.8575, 0.81, 1, -0.0546875, 0.0546875),
    (1.19, 1.095, 0.8, 0.0234375, 0.0234375),
    (1.095, 0.905, 1.1, -0.0351562, 0.0351562),
    (1.11875, 0.905, 1.1, -0.0742188, -0.0976562),
    (0.97625, 1.2, 1.05, -0.0117188, 0.0585938),
    (1.19, 0.92875, 0.95, 0.0234375, -0.0390625),
    (1.0475, 1.19, 1.05, 0.015625, -0.0625),
    (1.2, 1.1425, 1.2, -0.0546875, -0.0859375),
    (1.07125, 1.0475, 0.825, 0.0429688, 0.0664062),
    (1.19, 1.16625, 1.2, -0.046875, -0.03125),
    (1.11875, 1.19, 1.2, 0.015625, 0.0),
    (1.2, 1.2, 1.2, -0.0039062, -0.0117188),
    (1.02375, 0.8575, 1.125, 0.1171875, 0.1640625),
    (0.81, 0.81, 1.15, -0.1210938, -0.0039062),
    (1.0475, 1.095, 1.2, -0.0117188, 0.0429688),
    (1.2, 1.1425, 1.2, 0.0234375, 0.0234375),
    (0.81, 1.0, 0.8, 0.1367188, 0.1445312),
    (1.2, 1.07125, 1, 0.0703125, -0.0078125),
    (1.19, 1.19, 1.2, -0.0859375, -0.0390625),
    (1.1425, 1.095, 1.2, -0.0976562, -0.0273438),
    (1.19, 1.2, 1.15, 0.0, 0.0),
    (1.2, 1.2, 1.175, 0.1054688, 0.1757812),
    (1.02375, 1.02375, 1.05, -0.0117188, 0.1054688),
    (1.2, 1.19, 1.2, -0.0742188, -0.0039062),
    (0.97625, 1.1425, 1.2, 0.078125, 0.0),
    (1.0475, 1.19, 1.0, 0.0429688, 0.0820312),
    (1.2, 1.2, 1.2, 0.0117188, 0.0351562),
    (1.2, 1.11875, 1.05, 0.0195312, 0.0429688),
    (1.1425, 1.2, 1, -0.03125, -0.03125),
    (1.1425, 1.19, 1.2, -0.1523438, -0.1289062),
    (1.1425, 1.2, 1.1, 0.0078125, -0.0390625),
    (1.2, 1.2, 1.075, 0.1210938, 0.0976562),
    (1.1425, 1.095, 1.175, -0.015625, -0.015625),
    (1.2, 1.095, 1.2, -0.0664062, -0.0742188),
    (1.095, 1.0475, 1.2, 0.1445312, 0.0273438),
    (1.2, 1.16625, 1.2, 0.0820312, 0.0585938),
    (1.02375, 1.095, 0.95, -0.0859375, -0.0078125),
    (1.07125, 1.16625, 1, -0.0429688, -0.0195312),
    (1.0475, 1.16625, 1.1, -0.0546875, -0.0078125),
    (1.2, 1.19, 1.2, -0.0195312, -0.0117188),
    (1.02375, 1.2, 1.05, -0.1210938, -0.0039062),
    (0.81, 1, 0.8, 0.0820312, 0.1992188),
    (1.0475, 1.095, 1.075, 0.0898438, 0.0351562),
    (1.16625, 1.07125, 1.2, 0.0898438, 0.0351562),
    (1.2, 1.1425, 1.075, -0.0859375, -0.0390625),
    (1.095, 1.0, 1.15, 0.0703125, 0.1484375),
    (1.2, 1.02375, 1.2, 0.0117188, -0.0117188),
    (1.2, 1.19, 1.2, 0.015625, -0.046875),
    (1.1525, 1.095, 1.2, -0.0273438, -0.0351562),
    (0.81, 1.2, 1.1, 0.1054688, 0.0195312),
    (1.2, 1.1425, 1.15, 0.0273438, 0.0039062),
    (0.9525, 1.2, 1.075, 0.0585938, 0.0039062),
    (1.0, 1.02375, 0.925, -0.0820312, 0.0351562),
    (1.2, 1.2, 1.1, 0.0078125, 0.0703125),
    (0.9525, 1.0, 1.2, 0.0234375, -0.0078125),
    (0.92875, 1.2, 1.1, -0.1484375, -0.1328125),
    (0.97625, 1.11875, 1.2, 0.09375, 0.0625),
    (0.9525, 0.92875, 1.0, -0.1367188, -0.0195312),
    (1.2, 1.2, 1.15, 0.0429688, 0.1601562),
    (1.19, 1.19, 1.2, 0.0898438, 0.0351562),
)

K = 78.383666
CAMERA = (0.612372, 0.612372, 0.5)
CAMERA_LEN = math.sqrt(sum(v * v for v in CAMERA))
CAMERA = tuple(v / CAMERA_LEN for v in CAMERA)
LIGHT = (0.3, 0.4, 0.8660254)
BOXES = {
    0: "machine",
    1: "carton",
    2: "fridge",
    3: "dresser",
    4: "grill",
    5: "file",
    6: "carton",
    7: "drum",
    8: "stove",
    9: "stove",
    10: "drum",
    11: "machine",
    12: "drum",
    13: "file",
    14: "washer",
    15: "machine",
    16: "armchair",
    17: "bin",
    18: "washer",
    19: "machine",
    20: "chair",
    21: "chair_arms",
    22: "portable",
    23: "pallet",
    24: "pallet",
    25: "door",
    26: "vending",
    27: "dresser",
    28: "washer",
    29: "machine",
    30: "crate_stack",
    31: "bale",
    32: "fridge",
    33: "cabinet",
    34: "pallet",
    35: "armchair",
    36: "vending",
    37: "counter",
    38: "crate_stack",
    39: "pallet",
    40: "machine",
    41: "file",
    42: "fridge",
    43: "fridge",
    44: "portable",
    45: "file",
    46: "machine",
    47: "shelf",
    48: "bale",
    49: "jukebox",
    50: "machine",
    51: "drum",
    52: "cabinet",
    53: "washer",
    54: "machine",
    55: "shelf",
    56: "masonry",
    57: "pallet",
    58: "rack",
    59: "table",
    60: "armchair",
    61: "washer",
    62: "table",
    63: "panel",
}

# Per sprite: (base height fraction, top objects, floor/side objects, tall rear objects).
# Object names select actual volumetric parts; the source texture supplies only
# the visible finish and pixel detail on those part surfaces.
CONTENTS = {
    0: (0.78, ["hazard"], [], []),
    1: (0.48, ["chest", "smallbox", "can", "tray"], [], []),
    2: (0.80, ["carton", "bottle", "can"], ["mesh"], []),
    3: (0.68, ["openbox", "monitor"], [], ["cloth"]),
    4: (0.86, [], [], []),
    5: (0.95, [], [], ["board"]),
    6: (0.30, ["carton", "carton"], [], ["door"]),
    7: (0.65, ["bag"], [], ["poster"]),
    8: (0.72, ["microwave", "tray"], ["bottle"], []),
    9: (0.82, ["microwave", "bottle"], ["sign"], []),
    10: (0.70, ["openbox", "bag", "paper"], ["sign"], []),
    11: (0.62, ["radio", "tool"], ["toilet", "stick"], []),
    12: (0.65, ["scrap", "tool", "stick"], [], []),
    13: (0.78, ["paper", "smallbox"], ["board"], ["cloth"]),
    14: (0.70, ["cage"], [], []),
    15: (0.64, ["carton", "monitor", "paper"], [], []),
    16: (0.72, ["cone", "smallbox"], [], ["sign"]),
    17: (0.72, ["carton"], ["chair", "litter"], []),
    18: (0.60, ["microwave", "bottle"], [], []),
    19: (0.60, ["paper"], [], ["door"]),
    20: (1.16, [], [], []),
    21: (0.58, [], ["board", "board", "board"], ["lamp"]),
    22: (0.72, [], ["bin", "litter"], ["portable"]),
    23: (0.38, ["carton", "smallbox", "can", "toolbox"], [], []),
    24: (
        0.48,
        ["bag", "bag", "bag", "bag", "bag", "bag", "bag", "book", "tool"],
        [],
        [],
    ),
    25: (0.78, ["carton", "bottle", "bag"], [], []),
    26: (0.82, ["carton"], [], []),
    27: (0.62, ["bag", "radio", "cone"], [], []),
    28: (0.62, ["carton", "pipe"], ["bottle"], []),
    29: (0.67, ["cone", "sign"], ["debris"], ["door"]),
    30: (0.50, ["openbox", "bag", "monitor", "paper"], [], []),
    31: (0.74, ["generator", "can"], [], []),
    32: (0.84, ["carton", "smallbox", "bottle"], [], ["door"]),
    33: (0.25, ["bag", "bag"], ["microwave", "debris"], ["cabinet"]),
    34: (0.24, ["shelf", "chair", "stereo"], ["cable", "toilet"], []),
    35: (0.56, ["display"], [], ["board"]),
    36: (0.84, ["sign"], ["tire"], ["bunting"]),
    37: (0.73, ["paper", "bottle"], [], ["sign"]),
    38: (0.58, ["bag", "monitor", "paper"], [], []),
    39: (0.32, ["carton"], [], []),
    40: (0.74, ["carton", "can"], ["board", "cone"], ["machine"]),
    41: (0.78, ["monitor"], ["picture"], ["sign"]),
    42: (0.83, ["bottle", "bottle"], ["sign"], ["cloth"]),
    43: (0.80, ["book", "paper"], [], ["door"]),
    44: (0.86, ["tire", "tire"], ["toilet"], []),
    45: (0.78, ["chest", "carton"], ["lamp"], []),
    46: (0.45, ["carton", "tire", "tire"], [], []),
    47: (0.78, ["can", "smallbox", "tool", "pipe", "pipe", "pipe"], ["bin"], []),
    48: (0.30, ["bale", "cloth"], ["board"], []),
    49: (0.82, ["carton"], ["debris"], []),
    50: (0.45, ["carton", "smallbox", "can"], ["generator"], []),
    51: (0.69, ["turntable", "tray"], ["picture"], []),
    52: (0.82, ["tire", "bottle"], ["board"], []),
    53: (0.70, ["microwave", "can"], [], ["cage"]),
    54: (0.62, ["monitor", "openbox"], ["board"], []),
    55: (0.78, ["box", "can", "smallbox", "pipe", "pipe", "pipe"], ["bin"], []),
    56: (0.78, ["cone", "smallbox"], ["debris"], []),
    57: (0.32, ["armchair", "bottle", "can"], [], ["bunting"]),
    58: (0.20, ["cone"], [], ["panel", "rack"]),
    59: (0.42, ["carton", "carton", "can", "pipe", "toolbox"], ["cable"], []),
    60: (0.58, ["monitor", "carton"], ["paper"], []),
    61: (
        0.50,
        ["carton", "can", "pipe", "smallbox"],
        ["bottle"],
        ["pallet", "side_shelf"],
    ),
    62: (0.46, ["display", "radio", "can"], ["debris"], []),
    63: (0.82, ["tire", "smallbox", "can"], ["debris"], []),
}


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(v):
    n = math.sqrt(_dot(v, v))
    if n < 1e-12:
        raise ValueError("zero-length basis")
    return tuple(q / n for q in v)


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _face(mesh, points, normal, values, front_key, back_key):
    mesh.face(points, back_key)


def _quad(mesh, points, values, front_key, back_key):
    n = _cross(
        tuple(points[1][i] - points[0][i] for i in range(3)),
        tuple(points[2][i] - points[0][i] for i in range(3)),
    )
    _face(mesh, points, _unit(n), values, front_key, back_key)


def _box(mesh, cx, cy, z0, w, d, h, values, front_key, back_key):
    x0, x1, y0, y1, z1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0 + h
    a, b, c, e = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    f, g, j, k = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, e, c, b),
        (f, g, j, k),
        (a, b, g, f),
        (e, k, j, c),
        (a, f, k, e),
        (b, c, j, g),
    ):
        _quad(mesh, points, values, front_key, back_key)


def _cylinder(mesh, a, b, radius, sides, values, front_key, back_key, inner_radius=0):
    axis = _unit(tuple(b[i] - a[i] for i in range(3)))
    ref = (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)
    u = _unit(_cross(axis, ref))
    v = _cross(axis, u)

    def row(center, r):
        return [
            tuple(
                center[k]
                + r
                * (
                    u[k] * math.cos(i * math.tau / sides)
                    + v[k] * math.sin(i * math.tau / sides)
                )
                for k in range(3)
            )
            for i in range(sides)
        ]

    low, high = row(a, radius), row(b, radius)
    for i in range(sides):
        j = (i + 1) % sides
        _quad(mesh, [low[i], low[j], high[j], high[i]], values, front_key, back_key)
    if inner_radius:
        wall = min((b[2] - a[2]) * 0.08, 0.035) if abs(axis[2]) > 0.99 else 0.025
        floor_center = tuple(a[k] + axis[k] * wall for k in range(3))
        ilow, ihigh = row(floor_center, inner_radius), row(b, inner_radius)
        for i in range(sides):
            j = (i + 1) % sides
            _quad(
                mesh,
                [ilow[j], ilow[i], ihigh[i], ihigh[j]],
                values,
                front_key,
                back_key,
            )
        for i in range(sides):
            j = (i + 1) % sides
            _quad(
                mesh,
                [high[i], high[j], ihigh[j], ihigh[i]],
                values,
                front_key,
                back_key,
            )
        _face(
            mesh,
            list(reversed(low)),
            tuple(-x for x in axis),
            values,
            front_key,
            back_key,
        )
        _face(mesh, ilow, axis, values, front_key, back_key)
    else:
        _face(
            mesh,
            list(reversed(low)),
            tuple(-x for x in axis),
            values,
            front_key,
            back_key,
        )
        _face(mesh, high, axis, values, front_key, back_key)


def _ellipsoid(
    mesh, cx, cy, cz, rx, ry, rz, values, front_key, back_key, sides=10, rings=5
):
    rows = []
    for j in range(1, rings):
        phi = -math.pi / 2 + j * math.pi / rings
        rows.append(
            [
                (
                    cx + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                    cy + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                    cz + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
        )
    bottom = (cx, cy, cz - rz)
    top = (cx, cy, cz + rz)
    for i in range(sides):
        k = (i + 1) % sides
        _quad(mesh, [bottom, rows[0][k], rows[0][i]], values, front_key, back_key)
        _quad(mesh, [rows[-1][i], rows[-1][k], top], values, front_key, back_key)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            k = (i + 1) % sides
            _quad(
                mesh,
                [lower[i], lower[k], upper[k], upper[i]],
                values,
                front_key,
                back_key,
            )


def _torus(
    mesh,
    cx,
    cy,
    cz,
    major,
    tube,
    values,
    front_key,
    back_key,
    sides=12,
    rings=6,
    axis="z",
):
    def point(i, j):
        a = i * math.tau / sides
        b = j * math.tau / rings
        r = major + tube * math.cos(b)
        h = tube * math.sin(b)
        if axis == "z":
            return (cx + r * math.cos(a), cy + r * math.sin(a), cz + h)
        if axis == "y":
            return (cx + r * math.cos(a), cy + h, cz + r * math.sin(a))
        return (cx + h, cy + r * math.cos(a), cz + r * math.sin(a))

    for i in range(sides):
        for j in range(rings):
            points = [
                point(i, j),
                point((i + 1) % sides, j),
                point((i + 1) % sides, (j + 1) % rings),
                point(i, (j + 1) % rings),
            ]
            _quad(
                mesh,
                list(reversed(points)) if axis == "y" else points,
                values,
                front_key,
                back_key,
            )


def _bar(mesh, a, b, r, values, front_key, back_key, sides=8):
    _cylinder(mesh, a, b, r, sides, values, front_key, back_key)


def _frame(mesh, cx, cy, z0, w, d, h, t, values, front, back):
    x0, x1 = cx - w / 2, cx + w / 2
    z1 = z0 + h
    yb, yf = cy - d / 2, cy + d / 2
    t = min(t, w * 0.24, h * 0.24)
    outer = [
        (x0, z0),
        (x0, z0 + h / 2),
        (x0, z1),
        (cx, z1),
        (x1, z1),
        (x1, z0 + h / 2),
        (x1, z0),
        (cx, z0),
    ]
    inner = [
        (x0 + t, z0 + t),
        (x0 + t, z0 + h / 2),
        (x0 + t, z1 - t),
        (cx, z1 - t),
        (x1 - t, z1 - t),
        (x1 - t, z0 + h / 2),
        (x1 - t, z0 + t),
        (cx, z0 + t),
    ]
    front_outer = [(x, yf, z) for x, z in outer]
    front_inner = [(x, yf, z) for x, z in inner]
    back_outer = [(x, yb, z) for x, z in outer]
    back_inner = [(x, yb, z) for x, z in inner]
    for i in range(8):
        j = (i + 1) % 8
        _quad(
            mesh,
            [front_outer[i], front_outer[j], front_inner[j], front_inner[i]],
            values,
            front,
            back,
        )
        _quad(
            mesh,
            [back_outer[j], back_outer[i], back_inner[i], back_inner[j]],
            values,
            front,
            back,
        )
        _quad(
            mesh,
            [front_outer[i], back_outer[i], back_outer[j], front_outer[j]],
            values,
            front,
            back,
        )
        _quad(
            mesh,
            [front_inner[j], back_inner[j], back_inner[i], front_inner[i]],
            values,
            front,
            back,
        )


def _open_bin(mesh, cx, cy, z0, w, d, h, values, front, back):
    t = min(w, d) * 0.055
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - d / 2, cy + d / 2
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
    ob = [(x, y, z0) for x, y in outer]
    ot = [(x, y, z0 + h) for x, y in outer]
    it = [(x, y, z0 + h) for x, y in inner]
    ib = [(x, y, z0 + t) for x, y in inner]
    for i in range(4):
        j = (i + 1) % 4
        _quad(mesh, [ob[i], ob[j], ot[j], ot[i]], values, front, back)
        _quad(mesh, [ot[i], ot[j], it[j], it[i]], values, front, back)
        _quad(mesh, [it[i], it[j], ib[j], ib[i]], values, front, back)
    _face(mesh, list(reversed(ob)), (0, 0, -1), values, front, back)
    _face(mesh, ib, (0, 0, 1), values, front, back)
    rim_t = min(t * 1.35, h * 0.12)
    lid_h = max(h * 0.07, 0.01)
    _box(
        mesh,
        cx,
        cy,
        z0 + h - lid_h * 0.5,
        w * 1.05,
        d * 1.02,
        lid_h,
        values,
        front,
        back,
    )
    wheel_tube = min(w, d) * 0.025
    wheel_radius = min(w, d) * 0.07
    for x in (cx - w * 0.34, cx + w * 0.34):
        _torus(
            mesh,
            x,
            cy + d * 0.31,
            z0 + wheel_radius + wheel_tube,
            wheel_radius,
            wheel_tube,
            values,
            front,
            back,
            axis="x",
            sides=8,
            rings=4,
        )


def _equipment_side_shelf(mesh, cx, cy, z0, w, d, h, values, front, back):
    plate_h = max(0.018, h * 0.035)
    leg = max(0.018, min(w, d) * 0.045)
    top = z0 + h
    _box(mesh, cx, cy, top - plate_h, w, d, plate_h, values, front, back)
    for y in (cy - d * 0.34, cy + d * 0.34):
        _box(
            mesh,
            cx + w * 0.37,
            y,
            z0,
            leg,
            leg,
            h - plate_h * 0.55,
            values,
            front,
            back,
        )


def _machine_stand(mesh, cx, cy, z0, w, d, h, values, front, back):
    plate_h = max(0.018, h * 0.09)
    leg = max(0.018, min(w, d) * 0.035)
    top = z0 + h
    _box(mesh, cx, cy, top - plate_h, w, d, plate_h, values, front, back)
    for x in (cx - w * 0.43, cx + w * 0.43):
        for y in (cy - d * 0.39, cy + d * 0.39):
            _box(mesh, x, y, z0, leg, leg, h - plate_h * 0.55, values, front, back)
    rail_h = max(0.018, h * 0.045)
    rail_z = z0 + h * 0.12
    rail_section = leg * 0.62
    for y in (cy - d * 0.39, cy + d * 0.39):
        _box(mesh, cx, y, rail_z, w * 0.88, rail_section, rail_h, values, front, back)
    for x in (cx - w * 0.43, cx + w * 0.43):
        _box(mesh, x, cy, rail_z, rail_section, d * 0.82, rail_h, values, front, back)


def _pallet(mesh, cx, cy, z0, w, d, h, values, front, back):
    h = max(h, 0.035)
    runner_h = h * 0.50
    for x in (cx - w * 0.34, cx, cx + w * 0.34):
        _box(mesh, x, cy, z0, w * 0.13, d * 0.92, runner_h, values, front, back)
    slat_h = h - runner_h
    for i in range(7):
        y = cy - d * 0.42 + i * d * 0.14
        _box(mesh, cx, y, z0 + runner_h, w, d * 0.15, slat_h, values, front, back)


def _pallet_stack(mesh, cx, cy, z0, w, d, h, values, front, back, layers=4):
    layer_h = h / layers
    for layer in range(layers):
        _pallet(mesh, cx, cy, z0 + layer * layer_h, w, d, layer_h, values, front, back)


def _crate(mesh, cx, cy, z0, w, d, h, values, front, back):
    t = min(w, d) * 0.10
    for x in (cx - w / 2 + t / 2, cx + w / 2 - t / 2):
        for y in (cy - d / 2 + t / 2, cy + d / 2 - t / 2):
            _box(mesh, x, y, z0, t, t, h, values, front, back)
    for row in range(3):
        z = z0 + h * (0.16 + row * 0.31)
        _box(
            mesh,
            cx,
            cy - d / 2 + t / 2,
            z,
            w - 1.2 * t,
            t,
            h * 0.16,
            values,
            front,
            back,
        )
        _box(
            mesh,
            cx,
            cy + d / 2 - t / 2,
            z,
            w - 1.2 * t,
            t,
            h * 0.16,
            values,
            front,
            back,
        )
        _box(
            mesh,
            cx - w / 2 + t / 2,
            cy,
            z,
            t,
            d - 1.2 * t,
            h * 0.16,
            values,
            front,
            back,
        )
        _box(
            mesh,
            cx + w / 2 - t / 2,
            cy,
            z,
            t,
            d - 1.2 * t,
            h * 0.16,
            values,
            front,
            back,
        )
    _box(mesh, cx, cy, z0, w - 2 * t, d - 2 * t, t * 0.45, values, front, back)


def _crate_stack(mesh, cx, cy, z0, w, d, h, values, front, back, layers=2):
    layer_h = h / layers
    for layer in range(layers):
        scale = 1 - layer * 0.035
        _crate(
            mesh,
            cx,
            cy,
            z0 + layer * layer_h,
            w * scale,
            d * scale,
            layer_h,
            values,
            front,
            back,
        )


def _chair(
    mesh, cx, cy, z0, w, d, h, values, front, back, upholstered=False, arms=False
):
    leg = max(0.018, min(w, d) * 0.055)
    seat_z = z0 + h * 0.40
    seat_h = h * 0.10
    _box(mesh, cx, cy, seat_z, w * 0.90, d * 0.82, seat_h, values, front, back)
    for x in (cx - w * 0.36, cx + w * 0.36):
        for y in (cy - d * 0.34, cy + d * 0.34):
            _box(
                mesh,
                x,
                y,
                z0,
                leg,
                leg,
                seat_z - z0 + seat_h * 0.25,
                values,
                front,
                back,
            )
    back_y = cy - d * 0.37
    if upholstered:
        _box(
            mesh,
            cx,
            back_y,
            seat_z + seat_h,
            w * 0.88,
            leg,
            h * 0.52,
            values,
            front,
            back,
        )
        _box(
            mesh,
            cx,
            cy,
            seat_z + seat_h,
            w * 0.76,
            d * 0.68,
            h * 0.08,
            values,
            front,
            back,
        )
        _box(
            mesh,
            cx,
            back_y + leg * 1.2,
            seat_z + seat_h + h * 0.13,
            w * 0.76,
            leg * 1.3,
            h * 0.34,
            values,
            front,
            back,
        )
    else:
        back_h = h * 0.48
        for x in (cx - w * 0.36, cx + w * 0.36):
            _box(
                mesh,
                x,
                back_y,
                seat_z + seat_h,
                leg * 1.25,
                leg,
                back_h,
                values,
                front,
                back,
            )
        rail_h = leg * 1.15
        _box(
            mesh,
            cx,
            back_y,
            seat_z + seat_h,
            w * 0.78,
            leg,
            rail_h,
            values,
            front,
            back,
        )
        _box(
            mesh,
            cx,
            back_y,
            seat_z + seat_h + back_h - rail_h,
            w * 0.78,
            leg,
            rail_h,
            values,
            front,
            back,
        )
        slat_count = 4
        for index in range(slat_count):
            x = cx - w * 0.27 + index * w * 0.18
            _box(
                mesh,
                x,
                back_y,
                seat_z + seat_h + rail_h,
                leg * 0.55,
                leg * 0.58,
                back_h - 2 * rail_h,
                values,
                front,
                back,
            )
    if arms:
        for x in (cx - w * 0.42, cx + w * 0.42):
            _box(
                mesh,
                x,
                cy,
                seat_z + seat_h,
                w * 0.10,
                d * 0.78,
                h * 0.30,
                values,
                front,
                back,
            )


def _table(mesh, cx, cy, z0, w, d, h, values, front, back, shelf=False):
    top_h = max(h * 0.10, 0.025)
    top_z = z0 + h - top_h
    _box(mesh, cx, cy, top_z, w, d, top_h, values, front, back)
    leg = max(0.022, min(w, d) * 0.07)
    for x in (cx - w * 0.40, cx + w * 0.40):
        for y in (cy - d * 0.38, cy + d * 0.38):
            _box(mesh, x, y, z0, leg, leg, top_z - z0, values, front, back)
    if shelf:
        _box(
            mesh, cx, cy, z0 + h * 0.34, w * 0.82, d * 0.74, top_h, values, front, back
        )


def _cabinet(mesh, kind, cx, cy, z0, w, d, h, values, front, back):
    _box(mesh, cx, cy, z0, w, d, h, values, front, back)
    drawers = 3 if kind in ("dresser", "file", "cabinet") else 2
    panel_t = max(d * 0.035, 0.008)
    for i in range(drawers):
        drawer_h = h / drawers * 0.84
        z = z0 + h * i / drawers + (h / drawers - drawer_h) * 0.5
        _box(
            mesh,
            cx,
            cy + d / 2 + panel_t * 0.25,
            z,
            w * 0.90,
            panel_t,
            drawer_h,
            values,
            front,
            back,
        )
        knob_r = max(0.009, min(w, d) * 0.022)
        knob_z = z + drawer_h * 0.5
        _cylinder(
            mesh,
            (cx, cy + d / 2 + panel_t * 0.54, knob_z),
            (cx, cy + d / 2 + panel_t + panel_t * 0.8, knob_z),
            knob_r,
            8,
            values,
            front,
            back,
        )


def _shelf(mesh, cx, cy, z0, w, d, h, values, front, back):
    post = max(0.018, min(w, d) * 0.055)
    for x in (cx - w / 2 + post / 2, cx + w / 2 - post / 2):
        for y in (cy - d / 2 + post / 2, cy + d / 2 - post / 2):
            _box(mesh, x, y, z0, post, post, h, values, front, back)
    slab = max(0.025, h * 0.045)
    for level in (0.04, 0.34, 0.64, 0.96):
        z = z0 + h * level
        _box(mesh, cx, cy, z, w - post * 0.7, d - post * 0.7, slab, values, front, back)
    for level in (0.22, 0.52, 0.82):
        z = z0 + h * level
        _box(
            mesh,
            cx,
            cy - d / 2 + post / 2,
            z,
            w - post,
            post,
            slab * 1.4,
            values,
            front,
            back,
        )


def _machine(mesh, kind, cx, cy, z0, w, d, h, values, front, back):
    _box(mesh, cx, cy, z0, w, d, h, values, front, back)
    panel_t = max(d * 0.035, 0.008)
    face_y = cy + d / 2 + panel_t * 0.25
    if kind in (
        "washer",
        "fridge",
        "appliance",
        "machine",
        "counter",
        "locker",
        "portable",
    ):
        _box(
            mesh,
            cx,
            face_y,
            z0 + h * 0.04,
            w * 0.87,
            panel_t,
            h * 0.88,
            values,
            front,
            back,
        )
    if kind == "portable":
        _ellipsoid(
            mesh,
            cx,
            cy,
            z0 + h * 0.86,
            w * 0.49,
            d * 0.49,
            h * 0.20,
            values,
            front,
            back,
            12,
            6,
        )
    if kind == "fridge":
        trim_y = face_y + panel_t * 0.65
        _box(mesh, cx, trim_y, z0 + h * 0.69, w * 0.87, panel_t * 0.38,
             h * 0.018, values, front, "darkmetal")
        for level, length in ((0.49, 0.16), (0.73, 0.10)):
            _box(mesh, cx - w * 0.31, trim_y + panel_t * 0.48,
                 z0 + h * level, w * 0.036, panel_t, h * length,
                 values, front, "metal")
    if kind == "washer":
        for dx in (-0.29, 0.29):
            _cylinder(mesh, (cx + w * dx, face_y, z0 + h * 0.84),
                      (cx + w * dx, face_y + panel_t * 1.25, z0 + h * 0.84),
                      min(w, h) * 0.032, 8, values, front, "darkmetal")
        radius = min(w, h) * 0.24
        _torus(
            mesh,
            cx,
            face_y + panel_t * 0.84,
            z0 + h * 0.48,
            radius,
            panel_t * 0.55,
            values,
            front,
            "metal",
            axis="y",
        )
        _ellipsoid(
            mesh,
            cx,
            face_y + panel_t * 0.6,
            z0 + h * 0.48,
            radius * 0.72,
            panel_t * 0.45,
            radius * 0.72,
            values,
            front,
            "screen",
        )
    elif kind in ("microwave", "monitor", "radio", "stereo", "generator", "turntable"):
        _box(
            mesh,
            cx - w * 0.08,
            face_y + panel_t * 0.12,
            z0 + h * 0.27,
            w * 0.56,
            panel_t * 0.8,
            h * 0.58,
            values,
            front,
            "screen",
        )
    elif kind in ("stove", "grill"):
        for dx in (-0.22, 0.22):
            for dy in (-0.20, 0.20):
                _torus(
                    mesh,
                    cx + dx * w,
                    cy + dy * d,
                    z0 + h + 0.005,
                    min(w, d) * 0.10,
                    0.006,
                    values,
                    front,
                    back,
                    axis="z",
                    sides=8,
                    rings=4,
                )
        if kind == "grill":
            lid_h = h * 0.28
            _box(
                mesh,
                cx,
                cy - d * 0.20,
                z0 + h,
                w * 0.74,
                d * 0.48,
                lid_h,
                values,
                front,
                back,
            )


def _lamp(mesh, cx, cy, z0, w, d, h, values, front, back):
    pole = max(0.012, min(w, d) * 0.045)
    _bar(mesh, (cx, cy, z0), (cx, cy, z0 + h * 0.90), pole, values, front, back)
    feet = (
        (cx - w * 0.36, cy),
        (cx + w * 0.18, cy - d * 0.31),
        (cx + w * 0.18, cy + d * 0.31),
    )
    for x, y in feet:
        _bar(
            mesh,
            (cx, cy, z0 + pole),
            (x, y, z0 + pole),
            pole * 0.8,
            values,
            front,
            back,
        )
        _box(mesh, x, y, z0, pole * 1.8, pole * 1.8, pole * 1.8, values, front, back)
    _bar(
        mesh,
        (cx - w * 0.35, cy, z0 + h * 0.82),
        (cx + w * 0.35, cy, z0 + h * 0.82),
        pole * 4.0,
        values,
        front,
        back,
    )
    for x in (cx - w * 0.32, cx + w * 0.32):
        _box(
            mesh,
            x,
            cy,
            z0 + h * 0.805,
            w * 0.34,
            d * 0.28,
            h * 0.19,
            values,
            front,
            back,
        )


def _barrel(mesh, cx, cy, z0, w, d, h, values, front, back, open_top=True):
    radius = min(w, d) * 0.48
    _cylinder(
        mesh,
        (cx, cy, z0),
        (cx, cy, z0 + h),
        radius,
        14,
        values,
        front,
        back,
        inner_radius=radius * 0.86 if open_top else 0,
    )


def _toilet(mesh, cx, cy, z0, w, d, h, values, front, back):
    _box(
        mesh,
        cx,
        cy - d * 0.25,
        z0 + h * 0.63,
        w * 0.58,
        d * 0.30,
        h * 0.36,
        values,
        front,
        back,
    )
    _box(
        mesh,
        cx,
        cy - d * 0.18,
        z0 + h * 0.60,
        w * 0.62,
        d * 0.32,
        h * 0.06,
        values,
        front,
        back,
    )
    _box(mesh, cx, cy + d * 0.03, z0, w * 0.32, d * 0.30, h * 0.34, values, front, back)
    _box(
        mesh,
        cx,
        cy - d * 0.045,
        z0 + h * 0.28,
        w * 0.36,
        d * 0.30,
        h * 0.365,
        values,
        front,
        back,
    )
    radius = min(w, d) * 0.30
    _cylinder(
        mesh,
        (cx, cy + d * 0.18, z0 + h * 0.28),
        (cx, cy + d * 0.18, z0 + h * 0.55),
        radius,
        12,
        values,
        front,
        back,
        inner_radius=radius * 0.69,
    )
    _torus(
        mesh,
        cx,
        cy + d * 0.18,
        z0 + h * 0.55,
        radius * 0.83,
        max(0.012, radius * 0.09),
        values,
        front,
        back,
        axis="z",
        sides=12,
        rings=6,
    )


def _leaning_board(mesh, cx, cy, z0, w, d, h, values, front, back):
    yb = cy - d / 2
    yf = cy + d / 2
    top_y = cy - d * 0.9
    points = (
        (cx - w / 2, yb, z0),
        (cx + w / 2, yb, z0),
        (cx + w / 2, yf, z0),
        (cx - w / 2, yf, z0),
        (cx - w / 2, top_y - d / 2, z0 + h),
        (cx + w / 2, top_y - d / 2, z0 + h),
        (cx + w / 2, top_y + d / 2, z0 + h),
        (cx - w / 2, top_y + d / 2, z0 + h),
    )
    faces = (
        (points[0], points[3], points[2], points[1]),
        (points[4], points[5], points[6], points[7]),
        (points[0], points[1], points[5], points[4]),
        (points[1], points[2], points[6], points[5]),
        (points[2], points[3], points[7], points[6]),
        (points[3], points[0], points[4], points[7]),
    )
    for face in faces:
        _quad(mesh, list(face), values, front, back)


def _leaning_board_forward(mesh, cx, cy, z0, w, d, h, values, front, back):
    yb = cy - d / 2
    yf = cy + d / 2
    top_y = cy - d * 0.2
    points = (
        (cx - w / 2, yb, z0),
        (cx + w / 2, yb, z0),
        (cx + w / 2, yf, z0),
        (cx - w / 2, yf, z0),
        (cx - w / 2, top_y - d / 2, z0 + h),
        (cx + w / 2, top_y - d / 2, z0 + h),
        (cx + w / 2, top_y + d / 2, z0 + h),
        (cx - w / 2, top_y + d / 2, z0 + h),
    )
    faces = (
        (points[0], points[3], points[2], points[1]),
        (points[4], points[5], points[6], points[7]),
        (points[0], points[1], points[5], points[4]),
        (points[1], points[2], points[6], points[5]),
        (points[2], points[3], points[7], points[6]),
        (points[3], points[0], points[4], points[7]),
    )
    for face in faces:
        _quad(mesh, list(face), values, front, back)


def _projected_board(mesh, u0, v0, u1, v1, z0, z1, values, front, back):
    def point(u, v, z):
        horizontal = (u - 64) / 64
        diagonal = (v - 224 + K * z) / 32
        return ((horizontal + diagonal) / 2, (diagonal - horizontal) / 2, z)

    toward = (0.612372, 0.612372, 0.5)
    thickness = 0.025
    corners = [
        point(u0, v1, z0),
        point(u0, v0, z1),
        point(u1, v0, z1),
        point(u1, v1, z0),
    ]
    rear = [tuple(p[i] - toward[i] * thickness for i in range(3)) for p in corners]
    _quad(mesh, corners, values, front, back)
    _quad(mesh, list(reversed(rear)), values, front, back)
    for i in range(4):
        j = (i + 1) % 4
        _quad(mesh, [corners[i], rear[i], rear[j], corners[j]], values, front, back)


def _vent_panel(mesh, cx, cy, z0, w, d, h, values, front, back):
    _leaning_board(mesh, cx, cy, z0, w, d, h, values, front, back)


def _cone(mesh, cx, cy, z0, w, d, h, values, front, back):
    base = min(w, d) * 0.49
    _box(mesh, cx, cy, z0, w, d, max(0.012, h * 0.08), values, front, back)
    _cylinder(
        mesh,
        (cx, cy, z0 + h * 0.05),
        (cx, cy, z0 + h),
        base,
        8,
        values,
        front,
        back,
        inner_radius=base * 0.05,
    )


def _bale(mesh, cx, cy, z0, w, d, h, values, front, back):
    bevel = min(w, d) * 0.075
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - d / 2, cy + d / 2
    ring = [
        (x0 + bevel, y0, z0),
        (x1 - bevel, y0, z0),
        (x1, y0 + bevel, z0),
        (x1, y1 - bevel, z0),
        (x1 - bevel, y1, z0),
        (x0 + bevel, y1, z0),
        (x0, y1 - bevel, z0),
        (x0, y0 + bevel, z0),
    ]
    upper = [(x, y, z0 + h) for x, y, _ in ring]
    _face(mesh, list(reversed(ring)), (0, 0, -1), values, front, back)
    _face(mesh, upper, (0, 0, 1), values, front, back)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        _quad(mesh, [ring[i], ring[j], upper[j], upper[i]], values, front, back)
    strap = max(0.008, min(w, d) * 0.025)
    for offset in (-w * 0.24, w * 0.24):
        x = cx + offset
        _box(mesh, x, y0 - strap * 0.25, z0, strap, strap, h, values, front, back)
        _box(mesh, x, y1 + strap * 0.25, z0, strap, strap, h, values, front, back)
        _box(mesh, x, cy, z0 + h - strap * 0.25, strap, d, strap, values, front, back)


def _flag(mesh, a, b, c, thickness, values, front, back, axis="y"):
    offset = (thickness, 0, 0) if axis == "x" else (0, thickness, 0)
    front_points = [a, b, c] if axis == "x" else [c, b, a]
    back_points = [tuple(p[i] + offset[i] for i in range(3)) for p in front_points]
    mesh.face(front_points, back)
    mesh.face(list(reversed(back_points)), back)
    for i in range(3):
        p0, p1 = front_points[i], front_points[(i + 1) % 3]
        q0, q1 = back_points[i], back_points[(i + 1) % 3]
        _quad(mesh, [p1, p0, q0, q1], values, front, back)


def _bunting(mesh, cx, cy, z0, w, d, h, values, front, back):
    cord = max(0.008, min(w, d) * 0.018)
    front_y = cy + d / 2 + cord * 0.19
    side_x = cx + w / 2 + cord * 0.22
    cord_y = cy + d / 2 + cord * 0.12
    cord_z = z0 + h - cord * 0.5
    _bar(
        mesh,
        (cx - w / 2, cord_y, cord_z),
        (side_x, cord_y, cord_z),
        cord,
        values,
        front,
        back,
    )
    front_count = 2
    step = w / front_count
    gap = step * 0.08
    for i in range(front_count):
        x0 = cx - w / 2 + i * step + gap * 0.5
        x1 = cx - w / 2 + (i + 1) * step - gap * 0.5
        a = (x0, front_y, z0 + h - cord)
        b = (x1, front_y, z0 + h - cord)
        c = ((x0 + x1) * 0.5, front_y, z0 + max(cord, h * 0.12))
        _flag(mesh, a, b, c, cord, values, front, back)
    side_count = 1
    step = d / side_count
    gap = step * 0.08
    _bar(
        mesh,
        (side_x, cy - d / 2, cord_z),
        (side_x, cord_y, cord_z),
        cord,
        values,
        front,
        back,
    )
    for i in range(side_count):
        y0 = cy - d / 2 + i * step + gap * 0.5
        y1 = cy - d / 2 + (i + 1) * step - gap * 0.5
        a = (side_x, y0, z0 + h - cord)
        b = (side_x, y1, z0 + h - cord)
        c = (side_x, (y0 + y1) * 0.5, z0 + max(cord, h * 0.12))
        _flag(mesh, a, b, c, cord, values, front, back, axis="x")


def _part(mesh, kind, cx, cy, z0, w, d, h, values, front, back):
    w, d, h = max(w, 0.015), max(d, 0.015), max(h, 0.015)
    if kind in (
        "machine",
        "appliance",
        "counter",
        "locker",
        "portable",
        "fridge",
        "washer",
        "stove",
        "grill",
        "microwave",
        "monitor",
        "radio",
        "stereo",
        "generator",
        "turntable",
        "vending",
        "jukebox",
    ):
        subtype = (
            "washer"
            if kind == "washer"
            else "fridge"
            if kind == "fridge"
            else "stove"
            if kind == "stove"
            else "grill"
            if kind == "grill"
            else kind
        )
        _machine(mesh, subtype, cx, cy, z0, w, d, h, values, front, back)
        if kind == "vending":
            _box(
                mesh,
                cx,
                cy + d / 2 + d * 0.010,
                z0 + h * 0.285,
                w * 0.68,
                d * 0.03,
                h * 0.55,
                values,
                front,
                back,
            )
            _box(
                mesh,
                cx + w * 0.38,
                cy + d / 2 + d * 0.014,
                z0 + h * 0.26,
                w * 0.10,
                d * 0.04,
                h * 0.38,
                values,
                front,
                back,
            )
        if kind == "jukebox":
            _box(
                mesh,
                cx,
                cy + d / 2 + d * 0.014,
                z0 + h * 0.38,
                w * 0.70,
                d * 0.05,
                h * 0.48,
                values,
                front,
                back,
            )
        if kind == "monitor":
            _box(
                mesh,
                cx,
                cy,
                z0 - h * 0.13,
                w * 0.45,
                d * 0.40,
                h * 0.13,
                values,
                front,
                back,
            )
    elif kind == "shelf":
        _shelf(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind in ("dresser", "file", "cabinet", "chest"):
        _cabinet(
            mesh,
            "file" if kind == "file" else kind,
            cx,
            cy,
            z0,
            w,
            d,
            h,
            values,
            front,
            back,
        )
    elif kind in ("box", "carton", "smallbox", "openbox", "toolbox", "book"):
        if kind == "openbox":
            _crate(mesh, cx, cy, z0, w, d, h, values, front, back)
        else:
            _box(mesh, cx, cy, z0, w, d, h, values, front, back)
            if kind in ("carton", "box"):
                tape_h = max(h * 0.018, 0.003)
                _box(
                    mesh,
                    cx,
                    cy,
                    z0 + h - tape_h * 0.45,
                    w * 0.045,
                    d * 0.94,
                    tape_h,
                    values,
                    front,
                    back,
                )
                _box(
                    mesh,
                    cx,
                    cy,
                    z0 + h - tape_h * 0.45,
                    w * 0.92,
                    d * 0.045,
                    tape_h,
                    values,
                    front,
                    back,
                )
            elif kind == "toolbox":
                _box(
                    mesh,
                    cx,
                    cy + d / 2 + d * 0.04,
                    z0 + h * 0.74,
                    w * 0.30,
                    d * 0.08,
                    h * 0.12,
                    values,
                    front,
                    back,
                )
    elif kind == "drum":
        _barrel(mesh, cx, cy, z0, w, d, h, values, front, back, open_top=True)
    elif kind in ("bin", "trashbin"):
        _open_bin(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind in ("chair", "armchair", "chair_arms"):
        _chair(
            mesh,
            cx,
            cy,
            z0,
            w,
            d,
            h,
            values,
            front,
            back,
            upholstered=kind == "armchair",
            arms=kind in ("armchair", "chair_arms"),
        )
    elif kind == "table":
        _table(mesh, cx, cy, z0, w, d, h, values, front, back, True)
    elif kind == "pallet":
        _pallet(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "machine_stand":
        _machine_stand(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "side_shelf":
        _equipment_side_shelf(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "crate_stack":
        _crate_stack(mesh, cx, cy, z0, w, d, h, values, front, back, 2)
    elif kind == "toilet":
        _toilet(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind in ("door", "panel", "poster", "sign", "board", "picture"):
        thickness = min(w, d) * 0.08
        _box(mesh, cx, cy, z0, w, thickness, h, values, front, back)
        if kind in ("poster", "sign", "picture"):
            _frame(
                mesh,
                cx,
                cy,
                z0 + h * 0.04,
                w,
                thickness * 1.2,
                h * 0.92,
                max(0.01, min(w, h) * 0.025),
                values,
                front,
                back,
            )
        if kind == "door":
            _cylinder(
                mesh,
                (cx + w * 0.38, cy + thickness / 2, z0 + h * 0.48),
                (cx + w * 0.38, cy + thickness / 2 + thickness * 0.7, z0 + h * 0.48),
                max(0.008, w * 0.025),
                8,
                values,
                front,
                back,
            )
    elif kind == "leaning_board":
        _leaning_board(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "leaning_board_forward":
        _leaning_board_forward(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "flat_panel":
        _box(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "source_billboard":
        _projected_board(mesh, 68, 126, 80, 156, z0, z0 + h, values, front, back)
    elif kind == "vent_panel":
        _vent_panel(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "vertical_stick":
        radius = max(0.008, min(w, d) * 0.07)
        for offset in (-w * 0.30, w * 0.30):
            _bar(
                mesh,
                (cx + offset, cy, 0.021),
                (cx + offset, cy, z0 + h),
                radius,
                values,
                front,
                back,
            )
    elif kind == "bale":
        _bale(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind == "masonry":
        _box(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind in ("bag", "cloth"):
        if kind == "cloth" and h > max(w, d) * 0.75:
            _box(mesh, cx, cy, z0, w, max(0.012, d * 0.12), h, values, front, back)
        elif kind == "cloth":
            layer = max(0.012, h * 0.22)
            for i in range(3):
                _box(
                    mesh,
                    cx + (i - 1) * w * 0.07,
                    cy + (i % 2) * d * 0.05,
                    z0 + i * layer * 0.94,
                    w * (0.92 - i * 0.05),
                    d * (0.90 - i * 0.06),
                    layer,
                    values,
                    front,
                    back,
                )
        else:
            _ellipsoid(
                mesh,
                cx,
                cy,
                z0 + h * 0.47,
                w * 0.49,
                d * 0.47,
                h * 0.47,
                values,
                front,
                back,
                12,
                6,
            )
            _ellipsoid(
                mesh,
                cx + w * 0.15,
                cy - d * 0.03,
                z0 + h * 0.79,
                w * 0.10,
                d * 0.12,
                h * 0.14,
                values,
                front,
                back,
                10,
                5,
            )
        if kind == "bale":
            for x in (cx - w * 0.22, cx + w * 0.22):
                _bar(
                    mesh,
                    (x, cy - d * 0.47, z0 + h * 0.2),
                    (x, cy + d * 0.47, z0 + h * 0.2),
                    max(0.008, w * 0.025),
                    values,
                    front,
                    back,
                )
    elif kind == "tire_upright":
        tube = min(w, d) * 0.12
        radius = min(w, d) * 0.37
        _torus(
            mesh,
            cx,
            cy,
            z0 + radius + tube * 0.8660254,
            radius,
            tube,
            values,
            front,
            back,
            axis="y",
            sides=12,
            rings=6,
        )
    elif kind == "tire":
        tube = min(w, d) * 0.12
        _torus(
            mesh,
            cx,
            cy,
            z0 + tube * 0.8660254,
            min(w, d) * 0.37,
            tube,
            values,
            front,
            back,
            axis="z",
            sides=12,
            rings=6,
        )
    elif kind in ("pipe", "stick", "scrap", "tool", "cable"):
        count = 3 if kind in ("scrap", "pipe") else 1
        for i in range(count):
            off = (i - (count - 1) / 2) * w * 0.16
            if kind == "cable":
                radius = max(0.008, min(w, d) * 0.035)
                loop = min(w, d) * 0.18
                _cylinder(
                    mesh,
                    (cx + off, cy, z0),
                    (cx + off, cy, z0 + radius * 1.6),
                    loop + radius,
                    12,
                    values,
                    front,
                    back,
                    inner_radius=max(0.002, loop - radius),
                )
            else:
                radius = max(0.008, min(w, d) * 0.045)
                center_z = z0 + radius
                _bar(
                    mesh,
                    (cx + off, cy - d * 0.42, center_z),
                    (cx + off, cy + d * 0.42, center_z),
                    radius,
                    values,
                    front,
                    back,
                )
    elif kind in ("bottle", "can"):
        radius = min(w, d) * 0.36
        _cylinder(
            mesh, (cx, cy, z0), (cx, cy, z0 + h * 0.78), radius, 10, values, front, back
        )
        if kind == "bottle":
            _cylinder(
                mesh,
                (cx, cy, z0 + h * 0.78),
                (cx, cy, z0 + h * 0.94),
                radius * 0.48,
                8,
                values,
                front,
                back,
            )
            _cylinder(
                mesh,
                (cx, cy, z0 + h * 0.94),
                (cx, cy, z0 + h),
                radius * 0.52,
                8,
                values,
                front,
                back,
            )
        else:
            _cylinder(
                mesh,
                (cx, cy, z0 + h * 0.78),
                (cx, cy, z0 + h),
                radius * 0.90,
                10,
                values,
                front,
                back,
            )
    elif kind in ("cone", "hazard"):
        if kind == "cone":
            _cone(mesh, cx, cy, z0, w, d, h, values, front, back)
        else:
            post = max(0.012, w * 0.028)
            for x in (cx - w * 0.38, cx + w * 0.38):
                _bar(
                    mesh, (x, cy, z0), (x, cy, z0 + h * 0.96), post, values, front, back
                )
            _box(
                mesh, cx, cy, z0 + h * 0.82, w, d * 0.22, h * 0.14, values, front, back
            )
    elif kind in ("mesh", "cage", "rack"):
        for x in (cx - w / 2, cx + w / 2):
            for y in (cy - d / 2, cy + d / 2):
                _bar(
                    mesh,
                    (x, y, z0),
                    (x, y, z0 + h),
                    max(0.008, w * 0.025),
                    values,
                    front,
                    back,
                )
        for level in range(4):
            z = z0 + h * (0.12 + level * 0.25)
            for x in (cx - w / 2, cx + w / 2):
                _bar(
                    mesh,
                    (x, cy - d / 2, z),
                    (x, cy + d / 2, z),
                    max(0.007, w * 0.018),
                    values,
                    front,
                    back,
                )
            for y in (cy - d / 2, cy + d / 2):
                _bar(
                    mesh,
                    (cx - w / 2, y, z),
                    (cx + w / 2, y, z),
                    max(0.007, w * 0.018),
                    values,
                    front,
                    back,
                )
        if kind == "rack":
            for level in (0.14, 0.49, 0.93):
                _box(
                    mesh,
                    cx,
                    cy,
                    z0 + h * level,
                    w * 0.998,
                    d * 0.998,
                    max(0.012, h * 0.026),
                    values,
                    front,
                    back,
                )
    elif kind == "lamp":
        _lamp(mesh, cx, cy, z0, w, d, h, values, front, back)
    elif kind in ("tray", "paper", "litter", "debris", "radio", "picture", "bunting"):
        if kind == "tray":
            thickness = min(w, d) * 0.08
            tray_height = max(0.018, min(h * 0.45, 0.043))
            _box(mesh, cx, cy, z0, w, d, thickness * 0.65, values, front, back)
            for x in (cx - (w - thickness) / 2, cx + (w - thickness) / 2):
                _box(
                    mesh,
                    x,
                    cy,
                    z0 + thickness * 0.48,
                    thickness,
                    d,
                    tray_height,
                    values,
                    front,
                    back,
                )
            for y in (cy - (d - thickness) / 2, cy + (d - thickness) / 2):
                _box(
                    mesh,
                    cx,
                    y,
                    z0 + thickness * 0.48,
                    w - thickness * 1.5,
                    thickness,
                    tray_height,
                    values,
                    front,
                    back,
                )
        elif kind == "paper":
            _box(mesh, cx, cy, z0, w, d, max(h * 0.05, 0.008), values, front, back)
        elif kind in ("litter", "debris"):
            for i in range(4):
                _box(
                    mesh,
                    cx + (i - 1.5) * w * 0.18,
                    cy + ((i % 2) - 0.5) * d * 0.2,
                    z0,
                    w * 0.28,
                    d * 0.22,
                    h * 0.32,
                    values,
                    front,
                    back,
                )
        elif kind == "radio":
            _machine(mesh, "radio", cx, cy, z0, w, d, h, values, front, back)
        elif kind == "bunting":
            _bunting(mesh, cx, cy, z0, w, d, h, values, front, back)
        else:
            _box(mesh, cx, cy, z0, w, d, h * 0.05, values, front, back)
    elif kind == "display":
        _box(mesh, cx, cy, z0, w, d, h, values, front, back)
        _frame(
            mesh,
            cx,
            cy + d / 2 + d * 0.02,
            z0 + h * 0.35,
            w * 0.82,
            d * 0.05,
            h * 0.54,
            max(0.012, w * 0.03),
            values,
            front,
            back,
        )
        _box(
            mesh,
            cx,
            cy + d / 2,
            z0 + h * 0.52,
            w * 0.72,
            d * 0.10,
            h * 0.025,
            values,
            front,
            back,
        )
    else:
        _box(mesh, cx, cy, z0, w, d, h, values, front, back)


def _fit(values, source):
    alpha = _visible_bbox(source)
    if alpha is None:
        raise ValueError("empty source alpha")
    left, top, right, bottom = (
        alpha[0] + values[4],
        alpha[1] + values[5],
        alpha[2] + values[4],
        alpha[3] + values[5],
    )
    span = max(0.48, min(1.0, (right - left) / 128))
    center_u = (left + right) / 2
    diff = (center_u - 64) / 64
    total = (bottom - 224) / 32 - span
    cx = (total + diff) / 2
    cy = (total - diff) / 2
    height = max(0.55, (bottom - top - 64 * span) / K)
    return (cx, cy, span, height), (left, top, right, bottom)


def _visible_bbox(source):
    """Ignore isolated subpixel atlas residue while retaining connected thin details."""
    width, height = source.size
    alpha = source.getchannel("A").load()
    seen = bytearray(width * height)
    bounds = []
    for y in range(height):
        for x in range(width):
            start = y * width + x
            if seen[start] or alpha[x, y] == 0:
                continue
            seen[start] = 1
            stack = [(x, y)]
            component = []
            peak = 0
            x0 = x1 = x
            y0 = y1 = y
            while stack:
                px, py = stack.pop()
                component.append((px, py))
                peak = max(peak, alpha[px, py])
                x0, x1 = min(x0, px), max(x1, px)
                y0, y1 = min(y0, py), max(y1, py)
                for ny in range(max(0, py - 1), min(height, py + 2)):
                    for nx in range(max(0, px - 1), min(width, px + 2)):
                        index = ny * width + nx
                        if not seen[index] and alpha[nx, ny] > 0:
                            seen[index] = 1
                            stack.append((nx, ny))
            if peak >= 32 or len(component) >= 3:
                bounds.append((x0, y0, x1 + 1, y1 + 1))
    if not bounds:
        return source.getchannel("A").getbbox()
    return (
        min(b[0] for b in bounds),
        min(b[1] for b in bounds),
        max(b[2] for b in bounds),
        max(b[3] for b in bounds),
    )


def _default_size(kind):
    return {
        "hazard": (0.74, 0.18, 0.28),
        "panel": (0.62, 0.08, 0.72),
        "door": (0.60, 0.08, 0.82),
        "poster": (0.45, 0.08, 0.48),
        "sign": (0.34, 0.08, 0.31),
        "box": (0.42, 0.38, 0.25),
        "carton": (0.42, 0.38, 0.25),
        "smallbox": (0.27, 0.24, 0.17),
        "openbox": (0.37, 0.34, 0.24),
        "chest": (0.52, 0.46, 0.26),
        "toolbox": (0.34, 0.28, 0.18),
        "book": (0.27, 0.24, 0.08),
        "paper": (0.32, 0.27, 0.05),
        "tray": (0.36, 0.32, 0.10),
        "bottle": (0.11, 0.11, 0.28),
        "can": (0.13, 0.13, 0.17),
        "bag": (0.38, 0.34, 0.27),
        "cloth": (0.45, 0.09, 0.48),
        "scrap": (0.32, 0.35, 0.42),
        "tool": (0.18, 0.16, 0.34),
        "stick": (0.10, 0.12, 0.58),
        "pipe": (0.18, 0.20, 0.40),
        "cable": (0.24, 0.22, 0.11),
        "mesh": (0.72, 0.10, 0.82),
        "cage": (0.68, 0.54, 0.24),
        "rack": (0.62, 0.52, 0.75),
        "chair": (0.44, 0.42, 0.59),
        "armchair": (0.62, 0.58, 0.58),
        "cone": (0.20, 0.20, 0.34),
        "microwave": (0.48, 0.40, 0.28),
        "monitor": (0.40, 0.34, 0.31),
        "radio": (0.34, 0.26, 0.18),
        "stereo": (0.42, 0.28, 0.20),
        "generator": (0.46, 0.34, 0.30),
        "turntable": (0.44, 0.35, 0.12),
        "machine": (0.74, 0.70, 0.52),
        "washer": (0.76, 0.72, 0.70),
        "fridge": (0.76, 0.72, 0.88),
        "stove": (0.75, 0.70, 0.68),
        "grill": (0.68, 0.56, 0.68),
        "counter": (0.72, 0.72, 0.48),
        "vending": (0.76, 0.64, 0.86),
        "jukebox": (0.58, 0.55, 0.78),
        "dresser": (0.70, 0.65, 0.68),
        "file": (0.67, 0.65, 0.78),
        "cabinet": (0.70, 0.65, 0.66),
        "locker": (0.66, 0.55, 0.88),
        "portable": (0.72, 0.74, 0.88),
        "drum": (0.62, 0.62, 0.62),
        "bin": (0.52, 0.52, 0.58),
        "toilet": (0.60, 0.62, 0.58),
        "pallet": (0.78, 0.72, 0.14),
        "crate_stack": (0.78, 0.70, 0.72),
        "bale": (0.72, 0.68, 0.62),
        "table": (0.72, 0.60, 0.45),
        "shelf": (0.72, 0.58, 0.82),
        "display": (0.54, 0.50, 0.48),
        "picture": (0.34, 0.08, 0.42),
        "tire": (0.28, 0.28, 0.17),
        "lamp": (0.24, 0.22, 0.88),
        "board": (0.20, 0.10, 0.70),
        "debris": (0.28, 0.26, 0.10),
        "masonry": (0.78, 0.70, 0.80),
        "chair_arms": (0.44, 0.42, 0.59),
    }.get(kind, (0.36, 0.32, 0.20))


def _part_back(images, source, values, cx, cy, z0, height):
    u, v = _project((cx, cy, z0 + height * 0.5))
    sx, sy = round(u - values[4]), round(v - values[5])
    colors = []
    for y in range(max(0, sy - 5), min(source.height, sy + 6)):
        for x in range(max(0, sx - 5), min(source.width, sx + 6)):
            pixel = source.getpixel((x, y))
            if pixel[3] >= 200:
                colors.append(pixel[:3])
    if not colors:
        colors = [p[:3] for p in source.getdata() if p[3] >= 220]
    color = (
        tuple(round(statistics.median(p[i] for p in colors)) for i in range(3))
        if colors
        else (112, 104, 88)
    )
    return worn_finish(images, color)


def _screen_point(u, v, z):
    depth = (v - 224 + K * z) / 32
    lateral = (u - 64) / 64
    return (depth + lateral) / 2, (depth - lateral) / 2, z


def _shifted_board(mesh, start, end, half_width, half_depth, values, front, back):
    low, high = [
        [
            (x + dx, y + dy, z)
            for dx, dy in (
                (-half_width, -half_depth),
                (half_width, -half_depth),
                (half_width, half_depth),
                (-half_width, half_depth),
            )
        ]
        for x, y, z in (start, end)
    ]
    _quad(mesh, low[::-1], values, front, back)
    _quad(mesh, high, values, front, back)
    for i in range(4):
        j = (i + 1) % 4
        _quad(mesh, [low[i], low[j], high[j], high[i]], values, front, back)


def _worklight_stand(mesh, u, v, feet, height, values, front, back):
    x, y, _ = _screen_point(u, v, 0)
    hub = (x, y, 0.084)
    _bar(mesh, (x, y, 0), (x, y, height), 0.022, values, front, back)
    for u_foot, v_foot in feet:
        px, py, _ = _screen_point(u_foot, v_foot, 0)
        _bar(mesh, hub, (px, py, 0.025), 0.021, values, front, back)
        _box(mesh, px, py, 0, 0.044, 0.048, 0.035, values, front, back)
    return x, y


def _plastic_chair(mesh, values, front, back):
    _box(mesh, 0.057, -0.226, 0.336, 0.492, 0.439, 0.055, values, front, back)
    legs = (
        (53, 224, (-0.163, -0.033, 0.356)),
        (77, 235, (0.285, -0.044, 0.356)),
        (113, 225, (0.292, -0.423, 0.356)),
        (88, 204, (-0.160, -0.420, 0.356)),
    )
    for u, v, top in legs:
        foot = _screen_point(u, v, 0)
        _shifted_board(mesh, foot, top, 0.021, 0.022, values, front, back)
    back_curve = (
        (-0.173, -0.035, 0.360),
        (-0.188, -0.021, 0.690),
        (-0.160, -0.083, 0.808),
        (-0.150, -0.179, 0.863),
        (-0.149, -0.294, 0.873),
        (-0.151, -0.382, 0.821),
        (-0.149, -0.432, 0.723),
        (-0.162, -0.427, 0.367),
    )
    for a, b in zip(back_curve, back_curve[1:]):
        _bar(mesh, a, b, 0.028, values, front, back)
    for y, h in ((-0.106, 0.793), (-0.193, 0.853), (-0.279, 0.867), (-0.350, 0.837)):
        _shifted_board(
            mesh, (-0.149, y, 0.373), (-0.164, y, h), 0.017, 0.018, values, front, back
        )
    for y, start_z in ((-0.029, 0.687), (-0.429, 0.718)):
        curve = (
            (-0.182, y, start_z),
            (-0.092, y, 0.619),
            (0.112, y, 0.578),
            (0.289, y, 0.535),
            (0.292, y, 0.354),
        )
        for a, b in zip(curve, curve[1:]):
            _bar(mesh, a, b, 0.026, values, front, back)
    _box(mesh, 0.090, -0.165, 0.386, 0.176, 0.134, 0.034, values, front, back)
    _box(mesh, 0.112, -0.310, 0.385, 0.165, 0.150, 0.031, values, front, back)
    _box(mesh, -0.090, -0.230, 0.385, 0.125, 0.112, 0.074, values, front, back)


def _chair_worklight_scene(mesh, values, source, images, front):
    blue_white = _part_back(images, source, values, 0.065, -0.22, 0, 0.84)
    yellow = _part_back(images, source, values, -0.155, -0.39, 0, 2.23)
    timber = _part_back(images, source, values, -0.31, 0.07, 0, 1.28)
    _plastic_chair(mesh, values, front, blue_white)
    x, y = _worklight_stand(
        mesh, 79, 206, ((49, 224), (101, 229), (82, 202)), 1.861, values, front, yellow
    )
    _bar(mesh, (-0.541, y, 1.834), (0.207, y, 1.834), 0.029, values, front, yellow)
    for head_x in (-0.529, 0.199):
        for px in (head_x - 0.065, head_x + 0.065):
            _bar(
                mesh,
                (px, y, 1.829),
                (px, y - 0.023, 2.139),
                0.014,
                values,
                front,
                yellow,
            )
        _box(mesh, head_x, y - 0.034, 2.093, 0.206, 0.145, 0.207, values, front, yellow)
        _cylinder(
            mesh,
            (head_x + 0.093, y - 0.034, 2.186),
            (head_x + 0.120, y - 0.034, 2.186),
            0.056,
            10,
            values,
            front,
            yellow,
        )
    for u0, v0, u1, v1, z in (
        (34, 220, 47, 126, 1.22),
        (43, 224, 53, 121, 1.29),
        (51, 222, 61, 118, 1.32),
    ):
        _shifted_board(
            mesh,
            _screen_point(u0, v0, 0),
            _screen_point(u1, v1, z),
            0.041,
            0.033,
            values,
            front,
            timber,
        )


def _filing_worklight_scene(mesh, values, source, images, front):
    cabinet = _part_back(images, source, values, -0.08, 0.11, 0, 1.24)
    enamel = _part_back(images, source, values, -0.07, 0.08, 1.23, 0.32)
    cartons = _part_back(images, source, values, -0.15, 0.15, 1.52, 0.34)
    stand = _part_back(images, source, values, 0.0, -0.44, 0, 0.96)
    cx, cy, w, d, h = -0.08, 0.11, 0.488, 0.630, 1.24
    _box(mesh, cx, cy, 0, w, d, h, values, front, cabinet)
    for row in range(3):
        z = 0.052 + row * 0.393
        _box(
            mesh, cx + w / 2 + 0.011, cy, z, 0.038, 0.571, 0.355, values, front, cabinet
        )
        _box(
            mesh,
            cx + w / 2 + 0.031,
            cy,
            z + 0.158,
            0.019,
            0.174,
            0.044,
            values,
            front,
            cabinet,
        )
    _box(mesh, -0.06, 0.090, 1.231, 0.377, 0.408, 0.305, values, front, enamel)
    _box(mesh, -0.06, 0.090, 1.510, 0.392, 0.422, 0.034, values, front, enamel)
    for x in (-0.182, 0.049):
        _box(mesh, x, 0.295, 1.427, 0.034, 0.035, 0.079, values, front, enamel)
    _box(mesh, -0.082, 0.110, 1.537, 0.174, 0.173, 0.129, values, front, cartons)
    _box(mesh, -0.096, 0.106, 1.661, 0.151, 0.149, 0.162, values, front, cartons)
    _cylinder(
        mesh,
        (-0.178, 0.263, 1.535),
        (-0.178, 0.263, 1.676),
        0.047,
        10,
        values,
        front,
        cartons,
    )
    _worklight_stand(
        mesh, 91, 209, ((78, 218), (120, 223), (94, 201)), 0.965, values, front, stand
    )


def _tapered_cone(mesh, x, y, floor, height, width, values, front, back):
    side_count = 12
    outer_bottom_radius, outer_top_radius, inner_radius = (
        width * 0.43,
        width * 0.091,
        width * 0.052,
    )
    angles = [math.tau * i / side_count for i in range(side_count)]

    def ring(radius, z):
        return [(x + radius * math.cos(a), y + radius * math.sin(a), z) for a in angles]

    base = ring(outer_bottom_radius, floor)
    top = ring(outer_top_radius, floor + height)
    inner_top = ring(inner_radius, floor + height)
    inner_base = ring(width * 0.36, floor + 0.036)
    _quad(mesh, base[::-1], values, front, back)
    _quad(mesh, inner_base, values, front, back)
    for i in range(side_count):
        j = (i + 1) % side_count
        _quad(mesh, [base[i], base[j], top[j], top[i]], values, front, back)
        _quad(mesh, [top[i], top[j], inner_top[j], inner_top[i]], values, front, back)
        _quad(
            mesh,
            [inner_base[j], inner_base[i], inner_top[i], inner_top[j]],
            values,
            front,
            back,
        )


def _rack_cone_scene(mesh, values, source, images, front):
    metal = _part_back(images, source, values, -0.25, 0.30, 0, 1.86)
    paint = _part_back(images, source, values, 0.30, -0.03, 0, 1.86)
    rubber = _part_back(images, source, values, 0.05, -0.061, 1.55, 0.34)
    orange = _part_back(images, source, values, 0.05, -0.061, 1.89, 0.56)
    left, right = -0.588, 0.172
    rear, near = -0.234, 0.321
    for x in (left, right):
        for y in (rear, near):
            _box(mesh, x, y, 0, 0.033, 0.033, 1.90, values, front, metal)
    for z in (0.065, 0.784, 1.548):
        _box(
            mesh,
            (left + right) / 2,
            (rear + near) / 2,
            z,
            right - left + 0.012,
            near - rear + 0.012,
            0.038,
            values,
            front,
            metal,
        )
    for z0, z1 in ((0.076, 0.797), (0.797, 1.561)):
        for y in (rear, near):
            _bar(mesh, (right, y, z0), (left, y, z1), 0.014, values, front, metal, 6)
    _shifted_board(
        mesh,
        (0.307, -0.017, 0),
        (0.227, -0.021, 1.866),
        0.021,
        0.380,
        values,
        front,
        paint,
    )
    px, py = 0.055, -0.061
    _cylinder(mesh, (px, py, 1.581), (px, py, 1.886), 0.193, 14, values, front, rubber)
    _box(mesh, px, py, 1.879, 0.410, 0.391, 0.043, values, front, orange)
    _tapered_cone(mesh, px, py, 1.918, 0.535, 0.379, values, front, orange)


def _slatted_chair_scene(mesh, values, source, images, front):
    timber = _part_back(images, source, values, -0.05, 0.024, 0, 1.29)
    x_left, x_right = -0.222, 0.163
    y_near, y_far = 0.226, -0.198
    for x, y, height in (
        (x_left, y_near, 0.834),
        (x_left, y_far, 1.264),
        (x_right, y_near, 1.028),
        (x_right, y_far, 1.028),
    ):
        _box(mesh, x, y, 0, 0.056, 0.055, height, values, front, timber)
    _box(mesh, -0.026, 0.014, 0.735, 0.420, 0.448, 0.086, values, front, timber)

    # The tall back and the lower slatted rail are on opposite sides of the seat.
    tilt_start = (-0.230, 0.043, 0.783)
    tilt_top = (-0.212, 0.040, 1.267)
    _shifted_board(mesh, tilt_start, tilt_top, 0.027, 0.026, values, front, timber)
    _box(mesh, -0.215, -0.080, 1.218, 0.054, 0.275, 0.050, values, front, timber)
    _box(mesh, -0.219, -0.080, 0.821, 0.049, 0.274, 0.046, values, front, timber)
    for y in (-0.157, -0.101, -0.044, 0.013):
        _shifted_board(
            mesh,
            (-0.220, y, 0.838),
            (-0.214, y, 1.230),
            0.013,
            0.015,
            values,
            front,
            timber,
        )

    for z, height in ((0.416, 0.078), (0.924, 0.079)):
        _box(mesh, 0.163, 0.014, z, 0.056, 0.442, height, values, front, timber)
    for y in (-0.141, -0.078, -0.015, 0.048, 0.111, 0.174):
        _box(mesh, 0.164, y, 0.467, 0.031, 0.024, 0.464, values, front, timber)
    for y in (y_near, y_far):
        _box(mesh, -0.033, y, 0.409, 0.424, 0.041, 0.068, values, front, timber)
    _box(mesh, -0.219, 0.024, 0.409, 0.040, 0.407, 0.067, values, front, timber)


def _panel_counter_scene(mesh, values, source, images, front):
    counter = _part_back(images, source, values, 0.10, -0.05, 0, 0.846)
    door = _part_back(images, source, values, -0.06, 0.38, 0, 1.92)
    paperwork = _part_back(images, source, values, 0.08, -0.041, 0.837, 0.021)
    _shifted_board(
        mesh,
        (-0.083, 0.379, 0),
        (-0.027, 0.375, 1.923),
        0.385,
        0.020,
        values,
        front,
        door,
    )
    _shifted_board(
        mesh,
        (0.218, 0.399, 0.805),
        (0.228, 0.399, 1.274),
        0.060,
        0.012,
        values,
        front,
        counter,
    )
    left, right = -0.229, 0.442
    rear, near = -0.290, 0.185
    _box(
        mesh,
        (left + right) / 2,
        (rear + near) / 2,
        0.804,
        0.683,
        0.491,
        0.043,
        values,
        front,
        counter,
    )
    for x in (left, right):
        for y in (rear, near):
            _box(mesh, x, y, 0, 0.042, 0.040, 0.816, values, front, counter)
    _box(
        mesh,
        right - 0.012,
        (rear + near) / 2,
        0.282,
        0.033,
        0.477,
        0.532,
        values,
        front,
        counter,
    )
    for y in (rear, near):
        _box(
            mesh,
            (left + right) / 2,
            y,
            0.302,
            0.675,
            0.028,
            0.511,
            values,
            front,
            counter,
        )
    _box(mesh, 0.045, -0.032, 0.844, 0.277, 0.268, 0.007, values, front, paperwork)
    _box(mesh, 0.045, 0.027, 0.849, 0.204, 0.188, 0.009, values, front, paperwork)
    _box(mesh, -0.170, -0.16, 0.844, 0.127, 0.105, 0.031, values, front, paperwork)


def _crt_monitor(mesh, values, front, back):
    def ring(x, dy, dz, cut):
        return [
            (x, 0.149 + y, 1.018 + z)
            for y, z in (
                (-dy + cut, -dz),
                (dy - cut, -dz),
                (dy, -dz + cut),
                (dy, dz - cut),
                (dy - cut, dz),
                (-dy + cut, dz),
                (-dy, dz - cut),
                (-dy, -dz + cut),
            )
        ]

    shell = (
        ring(-0.379, 0.191, 0.175, 0.035),
        ring(-0.055, 0.262, 0.205, 0.032),
        ring(0.019, 0.253, 0.197, 0.029),
        ring(0.019, 0.189, 0.147, 0.030),
        ring(-0.012, 0.181, 0.138, 0.030),
    )
    _quad(mesh, shell[0][::-1], values, front, back)
    for rim, next_rim in zip(shell, shell[1:]):
        for i in range(8):
            j = (i + 1) % 8
            _quad(mesh, [rim[i], rim[j], next_rim[j], next_rim[i]], values, front, back)
    _quad(mesh, shell[-1], values, front, back)


def _chair_crt_scene(mesh, values, source, images, front):
    blue = _part_back(images, source, values, -0.23, -0.19, 0.24, 0.75)
    wood = _part_back(images, source, values, -0.12, 0.17, 0.449, 0.322)
    monitor = _part_back(images, source, values, -0.11, 0.149, 0.819, 0.41)
    print_finish = _part_back(images, source, values, 0.05, -0.16, 0, 0.018)
    _box(mesh, -0.119, -0.065, 0.309, 0.694, 0.703, 0.159, values, front, blue)
    _box(mesh, -0.200, 0.284, 0.199, 0.511, 0.110, 0.267, values, front, blue)
    _box(mesh, -0.162, -0.377, 0.237, 0.608, 0.093, 0.238, values, front, blue)
    _shifted_board(
        mesh,
        (-0.442, -0.038, 0.432),
        (-0.443, -0.038, 1.123),
        0.061,
        0.312,
        values,
        front,
        blue,
    )
    _shifted_board(
        mesh,
        (-0.395, -0.038, 0.499),
        (-0.413, -0.038, 1.064),
        0.061,
        0.289,
        values,
        front,
        blue,
    )
    for y, forward in ((-0.395, 0.204), (0.297, 0.124)):
        for x in (-0.427, forward):
            _box(mesh, x, y, 0, 0.048, 0.041, 0.673, values, front, wood)
        center = (forward - 0.427) / 2
        _box(mesh, center, y, 0.655, forward + 0.482, 0.057, 0.034, values, front, wood)
        _box(mesh, center, y, 0.102, forward + 0.455, 0.035, 0.042, values, front, wood)
    _box(mesh, -0.130, 0.179, 0.460, 0.361, 0.396, 0.324, values, front, wood)
    _box(mesh, -0.159, 0.151, 0.774, 0.334, 0.355, 0.075, values, front, monitor)
    _crt_monitor(mesh, values, front, monitor)
    for u, v, w, d in (
        (88, 226, 0.322, 0.218),
        (40, 222, 0.202, 0.263),
        (55, 230, 0.177, 0.116),
        (70, 234, 0.160, 0.090),
    ):
        x, y, _ = _screen_point(u, v, 0)
        _box(mesh, x, y, 0, w, d, 0.008, values, front, print_finish)


def _nested_chair_cone_scene(mesh, values, source, images, front):
    upholstery = _part_back(images, source, values, 0.01, 0.00, 0, 0.66)
    steel = _part_back(images, source, values, -0.060, 0.000, 0.44, 0.96)
    orange = _part_back(images, source, values, 0.045, 0.047, 1.00, 0.55)
    litter = _part_back(images, source, values, 0.131, 0.17, 0.483, 0.13)
    for x in (-0.356, 0.350):
        for y in (-0.329, 0.336):
            _box(mesh, x, y, 0, 0.111, 0.105, 0.131, values, front, upholstery)
    _box(mesh, -0.008, 0.007, 0.106, 0.801, 0.788, 0.308, values, front, upholstery)
    _box(mesh, 0.008, -0.004, 0.401, 0.613, 0.560, 0.102, values, front, upholstery)
    for y in (-0.345, 0.345):
        _box(mesh, -0.007, y, 0.274, 0.760, 0.161, 0.305, values, front, upholstery)
    _box(mesh, -0.350, 0.001, 0.316, 0.172, 0.634, 0.387, values, front, upholstery)

    for x in (-0.155, 0.208):
        for y in (-0.151, 0.217):
            _box(mesh, x, y, 0.488, 0.045, 0.046, 0.531, values, front, steel)
    _box(mesh, 0.021, 0.029, 0.978, 0.410, 0.413, 0.050, values, front, steel)
    for y in (-0.151, 0.217):
        _box(mesh, -0.156, y, 1.009, 0.041, 0.044, 0.427, values, front, steel)
    _box(mesh, -0.156, 0.030, 1.394, 0.045, 0.400, 0.040, values, front, steel)
    _box(mesh, -0.155, 0.030, 1.123, 0.037, 0.366, 0.269, values, front, steel)
    _box(mesh, 0.028, 0.037, 1.018, 0.433, 0.402, 0.039, values, front, orange)
    _tapered_cone(mesh, 0.028, 0.037, 1.052, 0.507, 0.353, values, front, orange)
    _box(mesh, 0.172, 0.117, 0.494, 0.146, 0.125, 0.110, values, front, litter)
    _box(mesh, 0.151, 0.235, 0.495, 0.112, 0.101, 0.074, values, front, litter)


def _apply_geometry_fit(mesh, design, source_values, front_key):
    sx, sy, sz, dx, dy = design
    points = [point for polygon, _, _ in mesh.faces for point in polygon]
    cx, cy = (
        (min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in range(2)
    )
    for i, (polygon, key, uv) in enumerate(mesh.faces):
        transformed = [
            (cx + (x - cx) * sx + dx, cy + (y - cy) * sy + dy, z * sz)
            for x, y, z in polygon
        ]
        mesh.faces[i] = transformed, key, uv


def _appliance_pile(mesh, index, values, images):
    cream = worn_finish(images, (195, 191, 167))
    steel = worn_finish(images, (134, 137, 136))
    wood = worn_finish(images, (117, 83, 55), "wood")

    def box(x, y, z, w, d, h, mat):
        _box(mesh, x, y, z, w, d, h, values, mat, mat)

    if index in (32, 43):
        height = 1.63 if index == 32 else 1.48
        box(0, -.04, 0, .66, .59, height, steel)
        box(0, .258, height * .47, .65, .008, .014, "darkmetal")
        # The discarded door rests upright against the refrigerator.
        y = .285
        box(0, y, 0, .66, .06, height * .48, wood)
        for side in (-1, 1):
            box(side * .285, y, height * .48, .09, .06, height * .46, wood)
        box(0, y, height * .94, .66, .06, height * .06, wood)
        box(0, y, height * .48, .48, .018, height * .46, "lightblue")
        if index == 43:
            box(0, y+.018, height*.48, .025, .025, height*.46, wood)
            box(0, y+.018, height*.69, .49, .025, .029, wood)
        box(.23, y+.039, height*.41, .072, .038, .027, "metal")
        if index == 32:
            _pallet_stack(mesh,0,-.04,height,.53,.48,.09,values,wood,wood,1)
            for x,y,z in ((-.12,-.13,0),(.1,-.12,0),(-.12,.07,0),(.1,.07,0),(-.11,0,.14)):
                box(x,y,height+.09+z,.18,.17,.14,"tan")
        else:
            for i, mat in enumerate(("paper",wood,"maroon")):
                box(-.08+i*.013,-.1,height+i*.042,.32,.25,.042,mat)
        return
    if index == 28:
        box(0,0,0,.72,.69,.78,cream)
        box(0,0,.78,.74,.71,.045,"blue")
        box(-.25,.357,.21,.033,.026,.43,"darkmetal")
        for row in range(4):
            box(.13,.352,.14+row*.026,.19,.012,.009,"metal")
        box(0,0,.825,.60,.57,.47,wood)
        for x,z in ((-.115,1.295),(.10,1.295),(-.01,1.465)):
            _cylinder(mesh,(x,-.31,z+.10),(x,.31,z+.10),.105,12,
                      values,steel,steel,inner_radius=.080)
        return
    # The reference shows three salvaged ovens stacked on a timber crate.
    _crate_stack(mesh,0,0,0,.81,.63,.38,values,wood,wood,1)
    for i in range(3):
        z=.38+i*.33
        x=i*.016
        box(x,0,z,.64,.55,.33,cream if i else steel)
        box(x-.065,.284,z+.055,.41,.018,.215,"darkmetal")
        box(x-.065,.298,z+.078,.35,.015,.166,"screen")
        for j in range(3):
            box(x+.232,.287,z+.075+j*.06,.066,.022,.027,"metal")
    box(0,.366,.36,.48,.18,.105,"maroon")
    for x in (-.19,.19):
        box(x,.366,.465,.023,.032,.046,"darkmetal")
    box(0,.366,.50,.40,.032,.021,"darkmetal")
    for x in (-.34,-.23,-.12,0,.12,.23,.34):
        box(x,.403,.025,.021,.022,.30,steel)
    for z in (.028,.30):
        box(0,.403,z,.73,.025,.025,steel)
    for x,mat in ((-.19,"blue"),(.16,"maroon")):
        _cylinder(mesh,(x,.16,1.37),(x,.16,1.50),.055,10,values,mat,mat)


def _flag_fridge(mesh, values, images):
    cream = worn_finish(images, (213, 210, 177))
    _machine(mesh, "fridge", 0, 0, 0, .69, .65, 1.56, values, cream, cream)
    flag = Image.new("RGBA", (39, 60), "#d8cbb1")
    paint = ImageDraw.Draw(flag)
    for stripe in range(0, 13, 2):
        paint.rectangle((stripe * 3, 0, stripe * 3 + 2, 59), fill="#99413e")
    paint.rectangle((0, 0, 20, 25), fill="#34465d")
    for row in range(9):
        for col in range(5 + (row % 2 == 0)):
            x = 1 + col * 3 + row % 2
            paint.point((x, 2 + row * 2), fill="#ddd6c4")
    images["junk_hanging_flag"] = flag
    for i in range(12):
        points = []
        for j, low in ((i, True), (i, False), (i + 1, False), (i + 1, True)):
            t = j / 12
            fold = math.sin(t * math.tau * 3)
            points.append((.36 + .013 * fold, -.27 + .54 * t,
                           .44 + .025 * fold if low else 1.52))
        uv = [(i / 12, 1), (i / 12, 0), ((i + 1) / 12, 0), ((i + 1) / 12, 1)]
        mesh.face(points[::-1], "junk_hanging_flag", uv[::-1])
        mesh.face(points, "junk_hanging_flag", uv)
    sign = Image.new("RGBA", (48, 48), "#a33c33")
    draw = ImageDraw.Draw(sign)
    ring = [(24 + 22 * math.cos((j+.5)*math.tau/8),
             24 + 22 * math.sin((j+.5)*math.tau/8)) for j in range(8)]
    draw.polygon(ring, outline="#e3dccc", width=2)
    draw.text((24, 24), "STOP", anchor="mm", fill="#f0e8db")
    images["junk_stop_sign"] = sign
    uv = [(x/47, y/47) for x,y in ring]
    face = [(-.22 + (u-.5)*.4, .37 + v*.07, (max(p[1] for p in uv)-v)*.42) for u,v in uv]
    rear = [(x,y-.013,z) for x,y,z in face]
    mesh.face(face, "junk_stop_sign", uv)
    mesh.face(rear[::-1], "metal")
    for j in range(8):
        k = (j+1)%8
        mesh.face([face[k], face[j], rear[j], rear[k]], "metal")
    for x,y in ((-.15,.11),(.15,-.10)):
        _part(mesh, "bottle", x,y,1.56,.105,.105,.24,values,cream,"green")


def _scene_geometry(name, props, values, source, images):
    index = int(name.rsplit("_", 1)[1])
    if props.get("CustomName") != "Junkpile" or "IsMoveAble" not in props:
        raise ValueError(f"Unexpected junkpile metadata for {name}: {props!r}")
    (anchor_x, anchor_y, span, height), bbox = _fit(values, source)
    front_key = f"community_junkpile_front_{name}"
    mesh = Mesh()
    if index in (28, 32, 43, 53):
        _appliance_pile(mesh, index, values, images)
        return mesh, "Salvaged appliances with individually modeled cargo and hardware."
    if index == 42:
        _flag_fridge(mesh, values, images)
        return mesh, "Enamel refrigerator with a folded hanging flag, bottles and octagonal stop sign."
    if index == 16:
        _nested_chair_cone_scene(mesh, values, source, images, front_key)
        return (
            mesh,
            "Upholstered armchair supporting a metal chair and a hollow road cone.",
        )
    if index == 19:
        _panel_counter_scene(mesh, values, source, images, front_key)
        return (
            mesh,
            "Tall freestanding divider beside a gray counter with an open base.",
        )
    if index == 60:
        _chair_crt_scene(mesh, values, source, images, front_key)
        return (
            mesh,
            "Blue upholstered chair, carton, beveled CRT and scattered floor papers.",
        )
    if index == 20:
        _slatted_chair_scene(mesh, values, source, images, front_key)
        return mesh, "Slatted timber chair with two supported rail heights."
    if index == 21:
        _chair_worklight_scene(mesh, values, source, images, front_key)
        return (
            mesh,
            "Molded plastic chair with seat clutter, two worklights and leaned boards.",
        )
    if index == 45:
        _filing_worklight_scene(mesh, values, source, images, front_key)
        return (
            mesh,
            "Steel filing cabinet, latching chest, stacked cartons and yellow tripod.",
        )
    if index == 58:
        _rack_cone_scene(mesh, values, source, images, front_key)
        return (
            mesh,
            "Three braced metal shelves, a leaning painted door and open warning cone.",
        )
    base = BOXES[index]
    base_height, top_kinds, floor_kinds, rear_kinds = CONTENTS[index]
    bw, bd, bh = _default_size(base)
    mixed = bool(top_kinds or floor_kinds or rear_kinds)
    target_footprint_sum = span * (
        2.15
        if index in (7, 12)
        else 2.35
        if index == 16
        else 2.0
        if index in (1, 6, 23, 48, 58)
        else 2.05
        if index == 10
        else 1.95
        if index == 59
        else 2.25
        if index == 60
        else 1.65
        if mixed
        else 2.3
    )
    size_factor = target_footprint_sum / max(0.01, bw + bd)
    base_w, base_d = bw * size_factor, bd * size_factor
    base_h = height * base_height
    support_h = height * 0.12 if index == 61 else 0.0
    base_z = max(0.0, support_h - height * 0.015)
    base_top = base_z + base_h
    base_x, base_y = anchor_x, anchor_y
    if index == 44:
        base_y -= span * 0.18
    base_back = _part_back(images, source, values, base_x, base_y, base_z, base_h)
    if base == "pallet":
        _pallet_stack(
            mesh,
            base_x,
            base_y,
            0,
            base_w,
            base_d,
            base_h,
            values,
            front_key,
            base_back,
            5 if index == 24 else 2 if index == 57 else 4,
        )
    elif base == "crate_stack" and index == 38:
        _crate_stack(
            mesh,
            base_x,
            base_y,
            0,
            base_w,
            base_d,
            base_h,
            values,
            front_key,
            base_back,
            3,
        )
        deck = max(0.020, base_h * 0.024)
        _box(
            mesh,
            base_x,
            base_y,
            base_top - deck,
            base_w * 0.94,
            base_d * 0.94,
            deck,
            values,
            front_key,
            base_back,
        )
    elif index == 25:
        # Broad cabinet backing supports the loose items behind the inset door.
        _box(
            mesh,
            base_x,
            base_y - base_w * 0.122,
            0,
            base_w * 0.98,
            base_w * 0.228,
            base_h,
            values,
            front_key,
            base_back,
        )
        _part(
            mesh,
            "door",
            base_x + base_w * 0.026,
            base_y,
            0,
            base_w * 0.96,
            base_d,
            base_h * 0.97,
            values,
            front_key,
            base_back,
        )
        _box(
            mesh,
            base_x,
            base_y - base_w * 0.102,
            base_h - 0.024,
            base_w * 0.99,
            base_w * 0.251,
            0.030,
            values,
            front_key,
            base_back,
        )
    else:
        base_kind = "chair_arms" if index == 20 else base
        _part(
            mesh,
            base_kind,
            base_x,
            base_y,
            base_z,
            base_w,
            base_d,
            base_h,
            values,
            front_key,
            base_back,
        )
    if index == 24:
        _ellipsoid(
            mesh,
            anchor_x,
            anchor_y,
            base_h + height * 0.22,
            base_w * 0.66,
            base_d * 0.66,
            height * 0.34,
            values,
            front_key,
            base_back,
            16,
            8,
        )

    def part_size(kind):
        if kind == "cloth" and index == 48:
            return (0.52, 0.48, 0.15)
        if kind == "bag" and index == 24:
            return (0.70, 0.62, 0.48)
        if kind == "bag" and index == 7:
            return (0.66, 0.60, 0.43)
        if index == 12 and kind == "scrap":
            return (0.50, 0.48, 0.45)
        if index == 12 and kind == "tool":
            return (0.25, 0.22, 0.38)
        if index == 12 and kind == "stick":
            return (0.14, 0.16, 0.68)
        if index == 57 and kind == "armchair":
            return (0.95, 0.88, 0.76)
        if index == 16 and kind == "sign":
            return (0.34, 0.08, 0.74)
        special = {
            1: {"chest": (0.58, 0.52, 0.42)},
            10: {"openbox": (0.50, 0.45, 0.35)},
            21: {"board": (0.23, 0.10, 0.62)},
            23: {
                "carton": (0.80, 0.70, 0.42),
                "smallbox": (0.33, 0.16, 0.25),
                "toolbox": (0.36, 0.29, 0.23),
            },
            30: {
                "openbox": (0.46, 0.40, 0.42),
                "bag": (0.42, 0.38, 0.34),
                "monitor": (0.42, 0.35, 0.35),
            },
            34: {"shelf": (0.58, 0.48, 0.48), "chair": (0.46, 0.44, 0.72)},
            38: {"bag": (0.42, 0.40, 0.34), "monitor": (0.42, 0.36, 0.34)},
            39: {"carton": (0.48, 0.45, 0.58)},
            46: {"carton": (0.48, 0.45, 0.40)},
            50: {"carton": (0.48, 0.45, 0.40)},
            57: {"armchair": (0.66, 0.62, 0.76)},
            59: {"carton": (0.62, 0.50, 0.42)},
            60: {"carton": (0.56, 0.48, 0.38), "monitor": (0.50, 0.40, 0.34)},
        }
        if kind in special.get(index, {}):
            return special[index][kind]
        if index == 61 and kind == "carton":
            return (0.92, 0.88, 0.74)
        if index == 61 and kind == "smallbox":
            return (0.20, 0.18, 0.12)
        return _default_size(kind)

    positions = [-0.28, 0, 0.28]
    stack_height = 0.0
    for i, kind in enumerate(top_kinds):
        kw, kd, kh = part_size(kind)
        scale = (
            1.0
            if index in (12, 57)
            else 0.92
            if index == 24 and kind == "bag"
            else 0.78
            if len(top_kinds) > 2
            else 1.0
        )
        width = min(
            kw * scale,
            base_w
            * (
                0.96
                if index in (48, 57) and kind in ("bale", "armchair")
                else 0.74
                if index == 24
                else 0.88
                if index == 7 and kind == "bag"
                else 1.02
                if index == 61 and kind == "carton"
                else 0.78
                if index == 23 and kind == "carton"
                else 0.56
            ),
        )
        depth = min(
            kd * scale,
            base_d
            * (
                0.94
                if index in (48, 57) and kind in ("bale", "armchair")
                else 0.76
                if index == 24
                else 0.88
                if index == 7 and kind == "bag"
                else 1.02
                if index == 61 and kind == "carton"
                else 0.78
                if index == 23 and kind == "carton"
                else 0.62
            ),
        )
        if index == 59 and kind == "carton" and i == 1:
            kh = 0.62
        if index == 12 and kind == "scrap":
            kw, kd, kh = 0.34, 0.08, 0.48
        if index == 12 and kind == "stick":
            kw, kd, kh = 0.20, 0.16, 0.78
        h = min(kh * scale, max(0.06, 1.02 - base_height))
        col = i % 3
        row = i // 3
        x = anchor_x + positions[col] * span
        y = anchor_y - span * (0.12 + row * 0.22)
        z = base_top
        if index == 1:
            if kind == "chest":
                x, y = anchor_x, anchor_y
                stack_height = h * height
            else:
                x = anchor_x + (-0.22 if kind in ("smallbox", "tray") else 0.22) * span
                y = anchor_y - span * 0.12
                z = base_top + stack_height
        elif index == 2 and kind == "carton":
            stack_height = h * height
        elif index == 6 and kind == "carton":
            x = anchor_x - span * 0.02 + (i * 0.07 * span)
            y = anchor_y - span * 0.08 + (i * 0.04 * span)
            z = base_top + stack_height
            stack_height += h * height
        elif index == 2 and kind in ("bottle", "can"):
            x = anchor_x + (-0.18 if kind == "bottle" else 0.18) * span
            y = anchor_y - span * 0.08
            z = base_top
        elif index == 59 and kind == "carton":
            if i == 0:
                x = anchor_x + span * 0.24
                y = anchor_y
            else:
                x = anchor_x - span * 0.27
                y = anchor_y
            stack_height = h * height
        elif index == 59 and kind == "can":
            x = anchor_x - span * 0.42
            y = anchor_y
            z = base_top + stack_height
        elif index == 59 and kind in ("pipe", "toolbox"):
            x = anchor_x + span * 0.23 if kind == "pipe" else anchor_x - span * 0.13
            y = anchor_y + span * 0.08 if kind == "pipe" else anchor_y
            if kind == "toolbox":
                z = base_top + stack_height
        elif index == 61 and kind == "carton":
            x, y = anchor_x, anchor_y
            stack_height = h * height
        elif index == 61 and kind in ("can", "pipe"):
            x = anchor_x - span * 0.12 if kind == "can" else anchor_x + span * 0.18
            y = anchor_y - span * 0.10
            z = base_top + stack_height
        elif index == 61 and kind == "smallbox":
            x = anchor_x + base_w * 0.65
            y = anchor_y - span * 0.15
            z = height * 0.82
        elif index == 46 and kind == "carton":
            x = anchor_x
            y = anchor_y - span * 0.10
            stack_height = h * height
        elif index == 46 and kind == "tire":
            z = base_top + stack_height
            x = anchor_x + (-0.11 if i == 1 else 0.11) * span
            y = anchor_y - span * 0.10
        elif index == 12:
            if kind == "scrap":
                x, y = anchor_x - span * 0.18, anchor_y + span * 0.02
            elif kind == "stick":
                x, y = anchor_x + span * 0.12, anchor_y - span * 0.10
            else:
                x, y = anchor_x + span * 0.20, anchor_y + span * 0.06
        elif index == 23 and kind == "carton":
            x = anchor_x + span * 0.18
            y = anchor_y - span * 0.12
            stack_height = h * height
        elif index == 23 and kind == "smallbox":
            x = anchor_x + span * 0.15
            y = anchor_y + span * 0.10
            z = base_top + stack_height
        elif index == 23 and kind == "can":
            x = anchor_x - span * 0.38
            y = anchor_y + span * 0.15
            z = base_top
        elif index == 23 and kind == "toolbox":
            x = anchor_x - span * 0.18
            y = anchor_y + span * 0.02
            z = base_top
        elif index == 16:
            x = anchor_x + (-0.16 if kind == "cone" else 0.16) * span
            y = anchor_y - span * 0.08
            z = height * 0.34
        elif index == 24:
            x = anchor_x + (-0.23 if i % 3 == 0 else 0 if i % 3 == 1 else 0.23) * span
            y = (
                anchor_y
                + (-0.22 if i // 3 == 0 else 0.02 if i // 3 == 1 else 0.22) * span
            )
            z = base_h - height * (0.025 * (i % 3))
        elif index == 34:
            if kind == "shelf":
                x, y = anchor_x, anchor_y
                stack_height = h * height
            else:
                x = anchor_x + (-0.22 if kind == "chair" else 0.22) * span
                y = anchor_y - span * 0.10
                z = base_top + stack_height
        elif index == 44:
            x = anchor_x
            y = anchor_y + span * 0.18
            radius = min(width, depth) * 0.37
            tube = min(width, depth) * 0.12
            toilet_top = height * 0.58 * 0.99
            first_top = toilet_top + radius * 2 + tube * 2
            z = (toilet_top if i == 0 else first_top) - radius + tube * 0.134
        elif index == 48:
            if kind == "bale":
                x, y = anchor_x, anchor_y
                stack_height = h * height
            else:
                x, y = anchor_x, anchor_y - span * 0.12
                z = base_top + stack_height
        elif index == 57:
            if kind == "armchair":
                x, y = anchor_x, anchor_y
                stack_height = h * height
            else:
                x = anchor_x + (-0.16 if kind == "bottle" else 0.16) * span
                y = anchor_y - span * 0.22
                z = base_h + height * 0.30
        elif index == 60:
            x = anchor_x - span * 0.12
            y = anchor_y + span * 0.10
            z = height * (0.70 if kind == "monitor" else 0.27)
        elif index == 62:
            x = (
                anchor_x
                + (-0.14 if kind == "display" else 0.20 if kind == "radio" else 0.34)
                * span
            )
            y = anchor_y - span * 0.10
        # Keep placed loads inside the support footprint while preserving source ordering.
        margin = min(width, depth) * 0.04
        half_x = max(0.0, (base_w - width) * 0.5 - margin)
        half_y = max(0.0, (base_d - depth) * 0.5 - margin)
        x = min(anchor_x + half_x, max(anchor_x - half_x, x))
        y = min(anchor_y + half_y, max(anchor_y - half_y, y))
        z -= min(width, depth, h * height) * 0.035
        if (
            index == 59
            and kind in ("can", "toolbox")
            or index == 61
            and kind in ("can", "pipe")
            or index == 12
            and kind == "stick"
            or index == 23
            and kind == "smallbox"
        ):
            z -= height * 0.015
        if index == 1 and kind != "chest":
            z -= 0.018
        if index == 12 and kind in ("tool", "stick"):
            radius = min(base_w, base_d) * 0.48
            x = anchor_x + radius * 0.88 - (width * 0.26 if kind == "stick" else 0)
            if kind == "tool":
                y = anchor_y
        if index == 25:
            y = anchor_y - base_w * 0.116
            z = base_top - 0.023
        if index == 34 and kind == "stereo":
            z -= 0.015
        if index == 38:
            center = 0.08 if kind == "monitor" else -0.20 if kind == "bag" else 0.26
            x = anchor_x + base_w * center
            y = anchor_y - base_d * 0.073
            z = base_top - (0.030 if kind == "paper" else 0.014)
        if index == 48 and kind == "cloth":
            z -= 0.013
        if index == 60 and kind == "monitor":
            z -= 0.014
        actual_kind = (
            "vent_panel"
            if index == 12 and kind == "scrap"
            else "vertical_stick"
            if index == 12 and kind == "stick"
            else "source_billboard"
            if index == 23 and kind == "smallbox"
            else "leaning_board"
            if index == 6 and kind == "door"
            else kind
        )
        back = _part_back(images, source, values, x, y, z, h * height)
        if index == 23 and kind == "smallbox":
            back = "darkmetal"
        if index == 46 and kind == "tire" and i == 1:
            _part(
                mesh,
                "tire_upright",
                x,
                y,
                z,
                width,
                depth,
                h * height,
                values,
                front_key,
                back,
            )
        else:
            _part(
                mesh,
                actual_kind,
                x,
                y,
                z,
                width,
                depth,
                h * height,
                values,
                front_key,
                back,
            )

    for i, kind in enumerate(floor_kinds):
        kw, kd, kh = part_size(kind)
        side = -1 if i % 2 == 0 else 1
        x = anchor_x + side * span * 0.35
        y = anchor_y + span * (0.12 + (i // 2) * 0.20)
        width = min(kw * 0.72, span * 0.42)
        depth = min(kd * 0.78, span * 0.42)
        h = height * min(kh * 0.88, 0.42)
        if index == 44 and kind == "toilet":
            x, y = anchor_x, anchor_y + span * 0.18
            width, depth = span * 0.56, span * 0.50
            h = height * 0.58
        if index == 21 and kind == "board":
            x = anchor_x - span * (0.42 - i * 0.08)
            y = anchor_y + span * (0.08 + i * 0.08)
            width = min(kw * 0.72, span * 0.42)
            depth = min(kd * 0.78, span * 0.42)
            h = height * 0.62
        if index == 34 and kind == "toilet":
            x = anchor_x - span * 0.36
            y = anchor_y + span * 0.12
        actual_kind = "leaning_board" if index == 21 and kind == "board" else kind
        back = _part_back(images, source, values, x, y, 0, h)
        _part(mesh, actual_kind, x, y, 0, width, depth, h, values, front_key, back)

    for i, kind in enumerate(rear_kinds):
        kw, kd, kh = part_size(kind)
        width = min(kw * 0.92, span * 0.82)
        depth = min(kd * 0.92, span * 0.75)
        h = height * min(kh, max(0.22, 1.0 - base_height))
        x = anchor_x + (-0.20 if i % 2 == 0 else 0.20) * span
        y = anchor_y - span * 0.22
        z = 0
        if kind == "bunting":
            x, y = anchor_x, anchor_y
            width, depth = base_w * 1.04, base_d * 1.04
            if index == 36:
                x = anchor_x + base_w * 0.18
                y = anchor_y - base_d * 0.18
                width, depth = base_w * 0.36, base_d * 0.34
                z = height * 0.64
                h = height * 0.25
            else:
                width, depth = base_w * 0.94, base_d * 0.94
                z = base_h * 0.17
                h = max(base_h * 0.67, 0.12)
        if index == 21 and kind == "lamp":
            x, y = anchor_x, anchor_y
            width, depth = span * 1.20, span * 0.34
            h = height * 1.05
            z = 0
        if index == 6 and kind == "door":
            x = anchor_x - span * 0.22
            y = anchor_y - span * 0.38
            width, depth = span * 0.90, span * 0.055
            h = height * 0.96
            z = 0
        if index == 58 and kind == "panel":
            x = anchor_x + span * 0.26
            y = anchor_y + span * 0.20
            width, depth = span * 0.90, span * 0.045
            h = height * 0.72
            z = 0
            actual_kind = "flat_panel"
        if index == 58 and kind == "rack":
            x = anchor_x - span * 0.15
            y = anchor_y - span * 0.24
            width, depth = span * 0.90, span * 0.52
            h = height * 0.80
            z = 0
        if index == 7 and kind == "poster":
            x = anchor_x + span * 0.28
            y = anchor_y - span * 0.18
            width, depth = span * 0.78, span * 0.07
            h = height * 0.90
            z = 0
        if index == 16 and kind == "sign":
            x = anchor_x - span * 0.38
            y = anchor_y - span * 0.10
            h = height * 0.74
        if kind in ("pallet", "crate_stack"):
            z = 0
            h = height * (0.12 if kind == "pallet" else 0.5)
        actual_kind = "machine_stand" if index == 61 and kind == "pallet" else kind
        if actual_kind == "machine_stand":
            width, depth = base_w * 0.96, base_d * 0.96
        if index == 61 and kind == "side_shelf":
            x = anchor_x + base_w * 0.65
            y = anchor_y - span * 0.15
            z = 0
            h = height * 0.82
            width, depth = base_w * 0.55, base_d * 0.40
        back = _part_back(images, source, values, x, y, z, h)
        _part(mesh, actual_kind, x, y, z, width, depth, h, values, front_key, back)

    _apply_geometry_fit(mesh, SILHOUETTE_FITS[index], values, front_key)
    tris = mesh.triangles()
    if tris > 5000:
        raise ValueError(f"{name} exceeds triangle budget: {tris}")
    if not mesh.faces:
        raise ValueError(f"No geometry emitted for {name}")
    actual_low = min(p[2] for face, _, _ in mesh.faces for p in face)
    if abs(actual_low) > 1e-6:
        raise ValueError(f"{name} does not meet floor: {actual_low}")
    return mesh, {
        "assembly": "source-specific supported multi-object junkstack",
        "base": base,
        "top_objects": top_kinds,
        "floor_objects": floor_kinds,
        "rear_objects": rear_kinds,
        "source_canvas_bounds": bbox,
        "anchor_xy": [anchor_x, anchor_y],
        "footprint_span": span,
        "fitted_height": height,
        "triangles": tris,
        "floor_min_z": actual_low,
    }


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    solid_trans, container, has_material = SOURCE_FLAGS[index]
    expected_props = dict(SOURCE_COMMON)
    expected_props["solidtrans" if solid_trans else "solid"] = ""
    if container:
        expected_props["ContainerCapacity"] = "75"
    if has_material:
        expected_props.update(SOURCE_MATERIAL)
    original_props = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if original_props != expected_props:
        raise ValueError(f"Unexpected junkpile properties: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact source artwork is required for {name}")
    for packed, crop in ((values, image), source_art[name]):
        if (
            tuple(packed) != SOURCE_VALUES[index]
            or crop.mode != "RGBA"
            or crop.size != tuple(packed[2:4])
            or sha256(crop.tobytes()).hexdigest() != SOURCE_RGBA[index]
        ):
            raise ValueError(f"Audited source artwork changed: {name}")
    mesh, description = _scene_geometry(name, props, values, image, images)
    if min(point[2] for polygon, _, _ in mesh.faces for point in polygon) < -1e-7:
        raise ValueError(f"Junkpile geometry extends below the floor: {name}")
    return mesh, f"Source-shaped junkpile assembly: {description!r}"
