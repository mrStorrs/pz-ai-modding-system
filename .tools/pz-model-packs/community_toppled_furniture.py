"""Offline physical models for the Community Tile Pack toppled furniture."""

from __future__ import annotations

import math
from collections import Counter
from hashlib import sha256

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels


PREFIX = "toppled_furniture_"
OWNER = "UnofficialMappersCommunityTilePack"
SOURCE_PROPERTIES = {
    "BlocksPlacement": "",
    "CanScrap": "",
    "CustomName": "Toppled Furniture",
    "IsMoveAble": "",
    "PickUpWeight": "150",
}
SOLID_VARIANTS = (18, 19, 20, 21, 24, 25)
SOURCE = {
    0: (
        (839, 621, 84, 127, 23, 105, 128, 256),
        "87c835bcfb023bba741b067403848808b3482847d3e8cf4668365b7c58728146",
    ),
    1: (
        (845, 882, 69, 119, 42, 127, 128, 256),
        "2fb147983579beb82ec4c5674a7e52ea57a733fdbbb8744659948e8386a49fe3",
    ),
    2: (
        (839, 492, 88, 127, 7, 114, 128, 256),
        "2dd468c022a2f71fc3c55d2648e3dfebd5a29ff749d98e878514f8333db90826",
    ),
    3: (
        (925, 753, 78, 124, 29, 95, 128, 256),
        "50dd19cd6e351999beb2401cbcbfea98ad85eee9e6a43e5535c754919a7639f5",
    ),
    4: (
        (764, 822, 79, 130, 5, 116, 128, 256),
        "c1f4afefbfe305386bbd9b39f3ed8148aa316ee2d91a7001f9b604c439f8dbf0",
    ),
    5: (
        (929, 492, 85, 134, 20, 97, 128, 256),
        "8eaf72a1d440e027badd6c6b818e3c2fc78ebc708346314980ee94443cc3854e",
    ),
    6: (
        (678, 822, 84, 125, 4, 119, 128, 256),
        "8995ddec5f024669e4f21e3ab23c63f4be38967919749ebf7cb5fd9b72665ab3",
    ),
    7: (
        (590, 768, 86, 126, 24, 103, 128, 256),
        "e4c976eae4697f7fd861557e78c04391dd1030f43f63b62a6890c44810e79b79",
    ),
    8: (
        (378, 679, 115, 135, 13, 94, 128, 256),
        "fe51d3be3b0e4501500c8dadf13a31fae96d5153559dceec1dc3ef06e6f45be0",
    ),
    9: (
        (128, 683, 122, 150, 0, 94, 128, 256),
        "3bb660537a9493db11852611589974333af856d07a1a06abbec39dcb3af374c4",
    ),
    10: (
        (495, 759, 93, 132, 10, 96, 128, 256),
        "b890169ccd3200202d716337039841044b9eab0df0949d0d6c1a06a373e03833",
    ),
    11: (
        (126, 835, 117, 149, 0, 93, 128, 256),
        "c577c95122bfc2226179084600fe3dc5c57562f0ad8436ada5e999cf2cfcc39c",
    ),
    12: (
        (618, 640, 94, 126, 9, 126, 128, 256),
        "af26036b0b0c282ec8b2c49058ba213227de22e3752fc6e9f1e5c98242a8c02a",
    ),
    13: (
        (925, 628, 80, 123, 39, 109, 128, 256),
        "bd958841bf405e44beeb01b45be122cdc90fbd2e311a4e7f55803936c2f5a058",
    ),
    14: (
        (845, 750, 78, 130, 6, 114, 128, 256),
        "1b570463e46d2b27523ea6a7ffd1c97f1c74a42f9b9f0c3e25147bc77014a233",
    ),
    15: (
        (714, 688, 85, 132, 20, 96, 128, 256),
        "391c09ab722944027a0d53d6d5b8ee6032010f77e2a36e00d02afd36bc067aec",
    ),
    16: (
        (0, 705, 124, 150, 4, 95, 128, 256),
        "2bf10318b759334ab51f1d5551526b6c997656b6ce0d234475a50420cc56ae7c",
    ),
    17: (
        (780, 331, 127, 143, 0, 95, 128, 256),
        "e8520c254351cdaa7480f97aa194ca15f08b2492b8eea1392f98d751ded5dd3f",
    ),
    18: (
        (130, 485, 124, 196, 3, 44, 128, 256),
        "a66bff9d52ece91d9514d03dcfead1f3eff1770b437aed231e2471172af04af3",
    ),
    19: (
        (910, 123, 110, 209, 16, 33, 128, 256),
        "f3c350e98bbcdb37d45b9c1a64fef3715482039b4d295845ae775b8c62c53e94",
    ),
    20: (
        (256, 649, 120, 214, 5, 40, 128, 256),
        "f12d6971360eb9e9a09dab64581fc9973bfe00679ac3b643d53dac828422cdaa",
    ),
    21: (
        (260, 455, 122, 192, 1, 50, 128, 256),
        "c86ed3208c840ccac2e23e85fca13159aba26bdf3c990b26616e01b8e9bfbe16",
    ),
    22: (
        (506, 620, 110, 137, 18, 94, 128, 256),
        "555f80e05ed98c4f538a47e3e68d23c2bb98c02c68a83c3c21bf779e1df8cff0",
    ),
    23: (
        (0, 552, 126, 151, 0, 94, 128, 256),
        "efc965819fbd220fe9b8b8cc239794b180d5c868f23ea86a8df16743913ce0a1",
    ),
    24: (
        (384, 459, 120, 218, 4, 38, 128, 256),
        "2216f6c87206f0328170ab684b7ac9dc34c0092a56a267b8906ee4b2adec8045",
    ),
    25: (
        (735, 506, 102, 180, 7, 64, 128, 256),
        "f65b790acbb46a684c51d76fbc272fe5a5aca78bc81d5b8a67a0db1fb58474eb",
    ),
    30: (
        (245, 865, 113, 121, 4, 132, 128, 256),
        "92f78809d60f9a0f6f48c7a7289f8b2bc6951547a0ec4a41368d8459375fb3f2",
    ),
    31: (
        (0, 857, 119, 116, 8, 139, 128, 256),
        "f253a98ba883c3db29e7d022e7663a7fd75dd7cc09fb91d64fb6b7939a75278f",
    ),
    32: (
        (506, 498, 116, 120, 4, 130, 128, 256),
        "f8dc013487c07ca696955a2d1116dda04281fdb89b83b58deb7412fdf348f650",
    ),
    33: (
        (910, 0, 111, 121, 15, 123, 128, 256),
        "1d5ba7de3a4330816c9c931aeba85b4fbc092cdac1a72c54b54828a08fb7de1f",
    ),
    34: (
        (624, 506, 109, 132, 10, 117, 128, 256),
        "3d2c569b216c70d59a86efae66da0e3957845347436862d3418a5dc6d3279246",
    ),
    35: (
        (378, 816, 105, 119, 2, 135, 128, 256),
        "f69ff4f20658573a043765dfab25197a5b8629222b5c4a277ccac4111cb2ec1a",
    ),
    36: (
        (200, 254, 94, 117, 13, 134, 128, 256),
        "6d971946404d21d6bcebfb5643c2715f1f527825039894df700a7606f647cb78",
    ),
    37: (
        (0, 205, 99, 113, 8, 135, 128, 256),
        "c2ece41a6ea0c6e9e099db59cd2e9d796b93753edce6806aa51c11f2abca91aa",
    ),
    38: (
        (101, 377, 94, 112, 0, 122, 128, 256),
        "023a1518479f384debb2a36407a0463d96f7d206e6f758e4334ff5b1abb37fe8",
    ),
    39: (
        (0, 114, 113, 89, 3, 155, 128, 256),
        "87366ed6e525ba238f3454f63631d698eb22ca7a70a0067e53fe285b2972b815",
    ),
    40: (
        (390, 377, 91, 65, 17, 175, 128, 256),
        "6eb6163083816c706df7b1efcbcc3a6d71545a0c452a22d4dbee49258daa5cc3",
    ),
    41: (
        (390, 444, 91, 65, 15, 175, 128, 256),
        "339cf388b20c62b7f42b642325b9d58c34a7ca306219a2c3a3e82c63e19b95af",
    ),
    42: (
        (0, 419, 95, 70, 17, 158, 128, 256),
        "d111fe8300e8cacb70ebfb30fff572385dfcf6f13edd43f529889a29dd8004ae",
    ),
    43: (
        (348, 186, 93, 90, 19, 154, 128, 256),
        "9de935abdabadf3e9be867dbad5e17fa4bc4d2bef9041ec9bd48b8d7b898b8d9",
    ),
    44: (
        (837, 310, 78, 96, 9, 151, 128, 256),
        "d9bd3635d1e8b90a0796d25b7df669a301aa371bd4211759aa4e53eb053c3d4f",
    ),
    45: (
        (0, 320, 99, 97, 20, 147, 128, 256),
        "0fde2b86943018ca75894e6ad70aba5fb30613d80d3ef42bdf4b3bf47fb7e2e4",
    ),
    46: (
        (101, 254, 97, 121, 12, 133, 128, 256),
        "4dc5327690d93e9a0c9ab651b66320530180b19af72a82d99718759bb5218874",
    ),
    47: (
        (747, 391, 79, 87, 15, 157, 128, 256),
        "10622bbb604f82cfe6066596235f79127da375c0b087587a073233bb8d4222bb",
    ),
    48: (
        (726, 0, 86, 89, 24, 155, 128, 256),
        "c1fc15fe6b035dbfb7c08ccf83829a393dd63f9c094d627a411987d992c93164",
    ),
    49: (
        (77, 491, 75, 84, 25, 158, 128, 256),
        "7e6b7067e4af06356111b0f5a40006b2651e2958a433f5891cf095c7bd89a237",
    ),
    50: (
        (828, 408, 78, 74, 24, 168, 128, 256),
        "e68b133ba44dc0d1c143037f96243e33b3d9080f5eefb3bba623f13faa01707c",
    ),
    51: (
        (917, 352, 78, 74, 20, 168, 128, 256),
        "7a7bd2b80a478c786156ab57485efcfdf8617d5dd10ff0ec0023243ccffd43ff",
    ),
    52: (
        (348, 0, 104, 91, 8, 162, 128, 256),
        "a8a7708fc7314d1c859dd21437833dac805b03274b9b5e3620dec952426d6c48",
    ),
    53: (
        (348, 93, 104, 91, 10, 161, 128, 256),
        "fccf873623019cbab0a3f2305428838e6e403cbcd5c0fb65203015b4c277b248",
    ),
    54: (
        (120, 0, 116, 111, 4, 144, 128, 256),
        "abc5548ea9196bc588e7ef378fdb24ec7bfe12a319d5994cc0158ab721f1357e",
    ),
    55: (
        (0, 0, 118, 112, 6, 143, 128, 256),
        "c451f6b2ca8642cd5ac4dbc429e84fc9acdbe249a63c6f7ee73931bc0a4fa0d8",
    ),
    56: (
        (115, 114, 112, 138, 12, 115, 128, 256),
        "67cf1e9ecf12df7da99bb2d2ab0ee73b05a7f362dab18d636c8b1083ddd5ed68",
    ),
    57: (
        (200, 373, 93, 88, 16, 165, 128, 256),
        "4ae58e18d9c265f326cfca446f1197849c09e7970e251f14ce72b9e8a803d7cb",
    ),
    58: (
        (296, 278, 93, 88, 17, 166, 128, 256),
        "7a8914bf06554c59c2999ff90e30631e834dc16c28eb70c4d0d330b36a274a5b",
    ),
    59: (
        (296, 368, 92, 97, 14, 146, 128, 256),
        "d4777e77d60950e9efa6f143a76eb8b018aea6fb7b67217806a058ed01391280",
    ),
    60: (
        (391, 278, 92, 97, 15, 146, 128, 256),
        "28222a19112cfef35b19b9f7a66f0c6cc39b1e46e191787a9ce9504de8bdb571",
    ),
}
FITTED_POSES = {
    0: (0, (-0.1573974, -0.1730224), (0.89, 1.035, 0.81), (0.04296875, 0.01953125)),
    1: (
        0,
        (0.1640625, -0.03125),
        (0.925, 0.8200000000000001, 0.9),
        (-0.1171875, -0.0546875),
    ),
    2: (0, (-0.1394744, 0.0636506), (0.785, 1, 1), (0.03515625, -0.03515625)),
    3: (
        0,
        (-0.3150793, -0.3775793),
        (0.925, 0.925, 0.7999999999999999),
        (-0.01953125, 0.01953125),
    ),
    4: (
        0,
        (-0.125, 0.1796875),
        (0.6000000000000002, 1.18, 0.955),
        (0.0078125, -0.0546875),
    ),
    5: (
        0,
        (-0.19601085, -0.17257335),
        (0.785, 1, 0.8550000000000001),
        (-0.03515625, 0.03515625),
    ),
    6: (0, (-0.1182969, 0.1629531), (0.89, 1, 0.855), (-0.1015625, -0.1328125)),
    7: (
        0,
        (-0.1952928, -0.2421678),
        (0.785, 1, 0.8550000000000001),
        (-0.04296875, 0.02734375),
    ),
    8: (
        0,
        (-0.26442165, -0.36598415),
        (0.7949999999999999, 0.69, 0.9000000000000001),
        (0.03515625, 0.15234375),
    ),
    9: (
        0,
        (-0.1280014, -0.0811264),
        (0.475, 0.69, 0.7999999999999999),
        (0.0859375, -0.1484375),
    ),
    10: (0, (-0.31638435, -0.19919685), (1, 0.925, 0.745), (-0.04296875, -0.06640625)),
    11: (
        0,
        (-0.16218725, -0.07624975),
        (0.51, 0.7249999999999999, 0.7),
        (0.0078125, -0.2265625),
    ),
    12: (
        0,
        (0.0515334, 0.1765334),
        (0.8200000000000001, 1, 1),
        (0.0234375, -0.0390625),
    ),
    13: (0, (-0.0337936, -0.2681686), (0.785, 1, 0.8550000000000001), (-0.0625, 0.0)),
    14: (
        0,
        (-0.104239, 0.192636),
        (0.7450000000000001, 1, 0.955),
        (0.01171875, -0.05859375),
    ),
    15: (
        0,
        (-0.24285245, -0.21941495),
        (0.9600000000000001, 1, 0.7),
        (-0.10546875, -0.06640625),
    ),
    16: (
        0,
        (-0.1484375, -0.1796875),
        (0.545, 0.6549999999999999, 0.745),
        (-0.2265625, 0.0078125),
    ),
    17: (
        0,
        (-0.2890625, -0.28125),
        (0.7450000000000001, 0.725, 0.7),
        (0.12109375, 0.05078125),
    ),
    18: (0, (-0.234375, -0.244), (1.04, 0.51, 1.045), (0.015625, 0.03125)),
    19: (
        0,
        (-0.1015625, -0.2049375),
        (0.9049999999999999, 0.7450000000000001, 1),
        (-0.0078125, -0.0078125),
    ),
    20: (
        270,
        (0.0033629, -0.00964655),
        (1.1350000000000002, 0.725, 1.2349999999999999),
        (0.296875, 0.296875),
    ),
    21: (
        90,
        (-0.2153869, -0.1815212),
        (1.6950000000000003, 0.725, 1.19),
        (0.1796875, 0.1796875),
    ),
    22: (0, (-0.2578125, -0.3984375), (0.69, 0.69, 0.7), (0.0859375, 0.1640625)),
    23: (
        270,
        (-0.1796875, -0.1640625),
        (0.30499999999999994, 0.925, 0.7999999999999999),
        (0.125, -0.109375),
    ),
    24: (
        90,
        (0.0234375, 0.0264216),
        (1.035, 0.9299999999999999, 1),
        (-0.0078125, -0.0078125),
    ),
    25: (
        0,
        (-0.140625, -0.031875),
        (0.6700000000000002, 1.3299999999999998, 1),
        (0.015625, 0.015625),
    ),
    30: (
        270,
        (0.0317597, 0.0864472),
        (1.235, 0.725, 0.955),
        (-0.00390625, -0.01171875),
    ),
    31: (
        0,
        (0.09044315, 0.03575565),
        (0.9049999999999999, 0.8200000000000001, 1),
        (0.0078125, 0.0390625),
    ),
    32: (0, (-0.0139302, 0.0368198), (0.925, 0.83, 1), (0.01953125, -0.00390625)),
    33: (
        0,
        (-0.0240017, -0.120367),
        (0.8699999999999999, 0.9600000000000001, 1),
        (0.0, 0.0),
    ),
    34: (
        0,
        (0.07215055, 0.0335746),
        (1.035, 0.9299999999999999, 1.045),
        (0.19921875, 0.22265625),
    ),
    35: (
        0,
        (0.08369435, 0.20249735),
        (1.35, 0.6199999999999999, 1),
        (0.0078125, -0.0078125),
    ),
    36: (0, (0.1115335, 0.1386603), (1.28, 0.69, 1), (0.13671875, 0.19140625)),
    37: (0, (0.03069755, 0.09500525), (0.89, 1.075, 1.045), (0.1328125, 0.1328125)),
    38: (
        270,
        (-0.255654, -0.0254022),
        (1.075, 0.6949999999999998, 1),
        (-0.05859375, 0.01171875),
    ),
    39: (
        90,
        (-0.08296195, -0.0082874),
        (1.0699999999999998, 0.89, 0.7099999999999999),
        (-0.125, -0.015625),
    ),
    40: (
        90,
        (0.10597095, 0.1007392),
        (0.30499999999999994, 1.385, 0.9450000000000001),
        (-0.13671875, 0.01171875),
    ),
    41: (
        180,
        (0.09034595, 0.1163642),
        (1.3800000000000001, 0.32999999999999996, 0.9),
        (-0.0234375, -0.1171875),
    ),
    42: (0, (-0.07079235, -0.08425755), (1.07, 0.82, 0.865), (-0.01953125, 0.00390625)),
    43: (
        270,
        (0.05166685, 0.02653215),
        (1.1749999999999998, 0.925, 0.9099999999999999),
        (0.1171875, 0.1015625),
    ),
    44: (45, (0.1270859, 0.3709495), (1.385, 0.725, 0.755), (-0.09375, -0.171875)),
    45: (
        0,
        (0.09059055, -0.000417),
        (0.89, 1.2349999999999997, 1.1),
        (0.07421875, 0.14453125),
    ),
    46: (180, (0.3002549, 0.3406196), (0.895, 0.65, 0.955), (-0.08203125, -0.19921875)),
    47: (45, (0.1298171, 0.27203955), (1.275, 0.24, 0.955), (-0.1015625, -0.1484375)),
    48: (
        0,
        (0.1165205, 0.0690332),
        (0.7599999999999999, 1.27, 1),
        (-0.0390625, 0.0546875),
    ),
    49: (
        270,
        (0.09162755, 0.1144207),
        (0.185, 0.9600000000000001, 1),
        (-0.0546875, 0.0390625),
    ),
    50: (0, (-0.0390625, -0.10724595), (0.72, 0.965, 0.645), (-0.06640625, 0.16015625)),
    51: (
        0,
        (-0.15412095, 0.0078125),
        (0.89, 0.6849999999999999, 0.745),
        (0.1796875, -0.0546875),
    ),
    52: (
        0,
        (0.0078125, 0.0703125),
        (0.965, 0.9449999999999998, 0.81),
        (-0.0390625, -0.0390625),
    ),
    53: (
        0,
        (0.0078125, 0.0390625),
        (0.9049999999999999, 0.965, 0.865),
        (-0.015625, -0.015625),
    ),
    54: (
        0,
        (0.0078125, 0.0390625),
        (1.075, 0.8699999999999999, 0.81),
        (-0.0546875, -0.0390625),
    ),
    55: (
        0,
        (0.0234375, 0.0078125),
        (0.9049999999999999, 1, 0.8550000000000001),
        (-0.05078125, -0.04296875),
    ),
    56: (
        0,
        (0.07487715, -0.2439431),
        (0.7100000000000001, 1, 0.9),
        (-0.0234375, 0.1015625),
    ),
    57: (
        0,
        (-0.11977145, 0.1237173),
        (0.895, 0.8349999999999999, 0.81),
        (0.0390625, -0.0390625),
    ),
    58: (0, (-0.01570765, 0.0670269), (1.165, 0.69, 0.7), (0.015625, -0.03125)),
    59: (0, (0.2842027, 0.3391008), (1.075, 0.65, 1), (-0.03515625, -0.02734375)),
    60: (270, (0.03662585, -0.0423745), (0.15, 1.09, 1.145), (0.0625, 0.296875)),
}
NAMES = tuple(f"DylansToppledFurniture01_{number}" for number in SOURCE)


def _screen(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _key(name, part):
    return PREFIX + name.rsplit("_", 1)[-1] + "_" + part


def _canvas(image, values):
    ox, oy, width, height = values[4:8]
    full = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (ox, oy))
    return full


def _solid_image(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), tuple(rgb) + (255,))
    return key


def _surface_image(images, name, image, values):
    key = _key(name, "surface")
    width, height = image.size
    x0, y0 = values[4:6]
    if key not in images:
        source = list(image.getdata())
        visible = [(i % width, i // width) for i, p in enumerate(source) if p[3] >= 128]
        nearest = nearest_pixels(visible, width, height)
        colors = []
        for i, pixel in enumerate(source):
            if pixel[3] < 128:
                x, y = nearest[i]
                pixel = source[y * width + x]
            exposure = max(0.80, max(pixel[:3]) / 255)
            colors.append(
                tuple(min(255, round(v / exposure)) for v in pixel[:3]) + (255,)
            )
        paint = Image.new("RGBA", image.size)
        paint.putdata(colors)
        images[key] = paint.resize(
            (max(1, width // 2), max(1, height // 2)), Image.Resampling.BOX
        )
    return key, (x0, y0, x0 + width, y0 + height)


def _face(mesh, points, material, projection=None):
    uv = None
    if projection:
        key, crop = projection
        x0, y0, x1, y1 = crop
        uv = []
        for p in points:
            sx, sy = _screen(p)
            uv.append(
                (
                    max(0.0, min(1.0, (sx - x0) / max(1, x1 - x0 - 1))),
                    max(0.0, min(1.0, (sy - y0) / max(1, y1 - y0 - 1))),
                )
            )
        material = key
    mesh.face(points, material, uv)


def _box(
    mesh, bounds, material, projection=None, source_camera=(0.6243, 0.6243, 0.5061)
):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    for pts in faces:
        u = (pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2])
        v = (pts[2][0] - pts[0][0], pts[2][1] - pts[0][1], pts[2][2] - pts[0][2])
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        facing = sum(normal[i] * source_camera[i] for i in range(3))
        _face(mesh, pts, material, projection if facing > 0 else None)


def _rounded_box(mesh, bounds, bevel, material, projection, source_camera):
    x0, x1, y0, y1, z0, z1 = bounds
    bevel = min(bevel, (x1 - x0) * 0.20, (y1 - y0) * 0.20, (z1 - z0) * 0.20)

    # A chamfered octagonal footprint with inset end rings creates a closed,
    # rounded cushion shell without the triple-shared corner edges of the old
    # face-patch construction.
    def ring(z, inset):
        xa, xb = x0 + inset, x1 - inset
        ya, yb = y0 + inset, y1 - inset
        c = min(bevel * 0.58, (xb - xa) * 0.18, (yb - ya) * 0.18)
        return [
            (xa + c, ya, z),
            (xb - c, ya, z),
            (xb, ya + c, z),
            (xb, yb - c, z),
            (xb - c, yb, z),
            (xa + c, yb, z),
            (xa, yb - c, z),
            (xa, ya + c, z),
        ]

    low = ring(z0, bevel * 0.55)
    lower = ring(z0 + bevel, 0)
    upper = ring(z1 - bevel, 0)
    high = ring(z1, bevel * 0.55)

    def add(points):
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        _face(
            mesh,
            points,
            material,
            projection if sum(n[j] * source_camera[j] for j in range(3)) > 0 else None,
        )

    add(list(reversed(low)))
    add(high)
    for a, b in ((low, lower), (lower, upper), (upper, high)):
        for i in range(8):
            j = (i + 1) % 8
            add([a[i], a[j], b[j], b[i]])


def _open_shell(
    mesh,
    width,
    depth,
    height,
    thickness,
    material,
    projection=None,
    source_camera=(0.6243, 0.6243, 0.5061),
):
    """Build one closed material shell around an open rectangular cavity."""
    x0, x1, y0, y1 = 0.0, width, 0.0, depth
    xi0, xi1 = x0 + thickness, x1 - thickness
    yi0, yi1 = y0 + thickness, y1 - thickness
    floor = thickness
    faces = [
        [(x0, y0, 0), (x0, y1, 0), (x1, y1, 0), (x1, y0, 0)],
        [(x0, y0, 0), (x1, y0, 0), (x1, y0, height), (x0, y0, height)],
        [(x0, y1, 0), (x0, y1, height), (x1, y1, height), (x1, y1, 0)],
        [(x0, y0, 0), (x0, y0, height), (x0, y1, height), (x0, y1, 0)],
        [(x1, y0, 0), (x1, y1, 0), (x1, y1, height), (x1, y0, height)],
        [(x0, y0, height), (x1, y0, height), (xi1, yi0, height), (xi0, yi0, height)],
        [(x1, y0, height), (x1, y1, height), (xi1, yi1, height), (xi1, yi0, height)],
        [(x1, y1, height), (x0, y1, height), (xi0, yi1, height), (xi1, yi1, height)],
        [(x0, y1, height), (x0, y0, height), (xi0, yi0, height), (xi0, yi1, height)],
        [(xi0, yi0, floor), (xi0, yi0, height), (xi1, yi0, height), (xi1, yi0, floor)],
        [(xi1, yi0, floor), (xi1, yi0, height), (xi1, yi1, height), (xi1, yi1, floor)],
        [(xi1, yi1, floor), (xi1, yi1, height), (xi0, yi1, height), (xi0, yi1, floor)],
        [(xi0, yi1, floor), (xi0, yi1, height), (xi0, yi0, height), (xi0, yi0, floor)],
        [(xi0, yi0, floor), (xi1, yi0, floor), (xi1, yi1, floor), (xi0, yi1, floor)],
    ]
    for points in faces:
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        use_projection = (
            projection
            if sum(normal[j] * source_camera[j] for j in range(3)) > 0
            else None
        )
        _face(mesh, points, material, use_projection)


def _bar(mesh, start, end, radius, material, sides=6):
    mesh.segment(start, end, radius, material, sides=sides)


def _ring_xz(mesh, cx, y, cz, radius, tube, material, sides=16, rings=4):
    ring = Mesh()
    ring.torus(0, 0, 0, radius, tube, material, sides=sides, rings=rings)
    for face, mat, uv in ring.faces:
        mesh.face([(cx + p[0], y + p[2], cz - p[1]) for p in face], mat, uv)


def _seat_ring(mesh, cx, cy, z, rx, ry, ix, iy, thickness, material, dark, projection):
    outer_top = []
    inner_top = []
    outer_bottom = []
    inner_bottom = []
    radius = min(rx * 0.45, ry * 0.38)
    corners = (
        (cx + rx - radius, cy - ry + radius, -90, 0),
        (cx + rx - radius, cy + ry - radius, 0, 90),
        (cx - rx + radius, cy + ry - radius, 90, 180),
        (cx - rx + radius, cy - ry + radius, 180, 270),
    )
    for px, py, start, end in corners:
        for step in range(8):
            a = math.radians(start + (end - start) * step / 8)
            x = px + radius * math.cos(a)
            y = py + radius * math.sin(a)
            theta = math.atan2((y - cy) / ry, (x - cx) / rx)
            outer_top.append((x, y, z))
            inner_top.append((cx + ix * math.cos(theta), cy + iy * math.sin(theta), z))
            outer_bottom.append((x, y, z - thickness))
            inner_bottom.append(
                (cx + ix * math.cos(theta), cy + iy * math.sin(theta), z - thickness)
            )
    for i in range(len(outer_top)):
        j = (i + 1) % len(outer_top)
        _face(
            mesh,
            (outer_top[i], outer_top[j], inner_top[j], inner_top[i]),
            material,
            projection,
        )
        mesh.face(
            (outer_bottom[j], outer_bottom[i], inner_bottom[i], inner_bottom[j]),
            material,
        )
        mesh.face(
            (outer_top[i], outer_bottom[i], outer_bottom[j], outer_top[j]), material
        )
        mesh.face((inner_top[j], inner_bottom[j], inner_bottom[i], inner_top[i]), dark)


def _side_open_shell(mesh, W, D, H, t, material, projection, axis, source_camera):
    local = Mesh()
    if axis == "x":
        _open_shell(local, H, D, W, t, material)
    else:
        _open_shell(local, W, H, D, t, material)
    for points, _, _ in local.faces:
        polygon = [
            (z, y, H - x) if axis == "x" else (x, z, H - y) for x, y, z in points
        ]
        a = tuple(polygon[1][i] - polygon[0][i] for i in range(3))
        b = tuple(polygon[2][i] - polygon[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        _face(
            mesh,
            polygon,
            material,
            projection
            if sum(p * q for p, q in zip(normal, source_camera)) > 0
            else None,
        )


def _open_well(mesh, x, y, r, z, h, material):
    count = 12

    def ring(z, r):
        return [
            (
                x + r * math.cos(math.tau * i / count),
                y + r * math.sin(math.tau * i / count),
                z,
            )
            for i in range(count)
        ]

    outer0 = ring(z, r)
    outer1 = ring(h, r)
    inner1 = ring(h, r * 0.78)
    inner0 = ring(z + 0.035, r * 0.78)
    mesh.face(outer0[::-1], material)
    mesh.face(inner0, material)
    for i in range(count):
        j = (i + 1) % count
        mesh.face((outer0[i], outer0[j], outer1[j], outer1[i]), material)
        mesh.face((outer1[i], outer1[j], inner1[j], inner1[i]), material)
        mesh.face((inner1[i], inner1[j], inner0[j], inner0[i]), material)


def _sideways_chair(mesh, n, w, d, h, wood, metal, fabric, surface):
    """Build the laid-side frame in its final pose, with the seat across its rails."""
    frame = metal if n in {42, 43, 47} else wood
    slatted = n in {44, 47}
    thickness = min(d, h) * (0.070 if slatted else 0.052)
    start = w * 0.045
    seat = w * 0.435
    end = w * 0.952
    y0, y1 = d * 0.11, d * 0.89
    z0, z1 = thickness * 1.045, h - thickness * 0.65

    def rail(a, b, r=thickness):
        _bar(mesh, a, b, r, frame, sides=8)

    def box(x0, x1, y0, y1, z0, z1, material=frame):
        _box(mesh, (x0, x1, y0, y1, z0, z1), material)

    # The four legs extend in the same direction from a laid-side seat.
    for y in (y0, y1):
        for z in (z0, z1):
            extension = start + (w * 0.055 if y == y0 else 0)
            rail((extension, y, z), (seat + 0.01, y, z), thickness * 0.82)
            if z == z0:
                # Flat foot-cap face establishes an actual small contact patch.
                pad = thickness * 0.62
                box(extension - pad, extension + pad, y - pad, y + pad, 0, z + pad)
    for z in (z0, z1):
        rail((seat, y0, z), (seat, y1, z), thickness)
        rail((seat - thickness, y0, z), (end, y0, z), thickness)
    rail((end, y0, z0), (end, y0, z1), thickness)
    rail((seat, y0, z0), (seat, y0, z1), thickness * 0.91)
    rail((seat, y1, z0), (seat, y1, z1), thickness * 0.71)
    pad = fabric if slatted else surface
    _rounded_box(
        mesh,
        (
            seat - thickness * 0.95,
            seat + thickness * 1.05,
            y0 - thickness * 0.32,
            y1 + thickness * 0.32,
            z0 + thickness * 0.22,
            z1 - thickness * 0.16,
        ),
        thickness * 0.34,
        pad,
        None,
        (0.6243, 0.6243, 0.5061),
    )
    if slatted:
        for t in (0.20, 0.33, 0.46, 0.59, 0.72, 0.85):
            z = z0 + (z1 - z0) * t
            rail(
                (seat + thickness * 0.36, y0, z),
                (end - thickness * 0.32, y0, z),
                thickness * 0.54,
            )
    else:
        box(
            seat + thickness * 0.45,
            end - thickness * 0.3,
            y0 - thickness * 0.48,
            y0 + thickness * 0.52,
            z0 + thickness * 0.42,
            z1 - thickness * 0.33,
            metal,
        )


def _parts(name, mesh, W, D, H, wood, metal, dark, fabric, surface, projection):
    n = int(name.rsplit("_", 1)[1])
    t = max(0.035, min(W, D, H) * 0.055)

    def box(x0, x1, y0, y1, z0, z1, mat=surface, tex=True):
        _box(
            mesh,
            (x0, x1, y0, y1, z0, z1),
            mat,
            projection if tex else None,
            source_camera,
        )

    def rod(a, b, r, mat=wood, sides=6):
        _bar(mesh, a, b, r, mat, sides)

    source_camera = (
        (0.6243, 0.5061, -0.6243)
        if n in {39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49}
        else (0.6243, 0.6243, 0.5061)
    )

    # Enamel appliances and cooktops (0-15, 30-33).
    if n <= 15 or 30 <= n <= 33:
        if n == 1:
            _side_open_shell(mesh, W, D, H, t, surface, projection, "x", source_camera)
            box(
                W * 0.46,
                W * 0.50,
                D * 0.18,
                D * 0.82,
                t * 0.89,
                H - t * 0.91,
                dark,
                False,
            )
            box(W * 0.488, W - t, D * 0.18, D * 0.82, t * 0.93, t * 1.41, metal, False)
            for y in (D * 0.28, D * 0.50, D * 0.72):
                rod((W * 0.52, y, t * 1.38), (W * 0.91, y, t * 1.38), t * 0.10, metal)
        elif n == 4:
            _side_open_shell(mesh, W, D, H, t, surface, projection, "y", source_camera)
            x0, x1 = W * 0.19, W * 0.81
            z0, z1 = H * 0.24, H * 0.74
            box(t * 0.91, x0, D - t * 1.12, D, z0, z1)
            box(x1, W - t * 0.91, D - t * 1.11, D, z0, z1)
            box(t * 0.92, W - t * 0.92, D - t * 1.08, D, t * 0.95, z0 + 0.007)
            box(t * 0.91, W - t * 0.91, D - t * 1.10, D, z1 - 0.009, H - t * 0.92)
            box(
                x0 - 0.003,
                x1 + 0.003,
                t * 0.8,
                D - t * 0.80,
                z0 - 0.004,
                z0 + 0.013,
                dark,
                False,
            )
            box(
                x0 - 0.002,
                x1 + 0.003,
                t * 0.83,
                D - t * 0.81,
                z1 - 0.011,
                z1 + 0.003,
                metal,
                False,
            )
        else:
            box(0, W, 0, D, t, H)
        # Four finite feet carry the appliance carcass to the floor.
        for x in (W * 0.12, W * 0.88):
            for y in (D * 0.12, D * 0.88):
                box(
                    x - t * 0.32,
                    x + t * 0.32,
                    y - t * 0.32,
                    y + t * 0.32,
                    0,
                    t,
                    metal,
                    False,
                )
        if n in (0, 1, 4, 5, 6, 7, 8, 9):
            # Real parallel burner / grill bars with a connected support rim.
            for x in (W * 0.18, W * 0.82):
                rod((x, D * 0.16, H - 0.006), (x, D * 0.84, H - 0.006), t * 0.12, metal)
            for y in (D * 0.16, D * 0.84):
                rod((W * 0.18, y, H - 0.004), (W * 0.82, y, H - 0.004), t * 0.10, metal)
            for i in range(7):
                x = W * (0.22 + 0.093 * i)
                rod((x, D * 0.20, H - 0.001), (x, D * 0.80, H - 0.001), t * 0.075, dark)
        elif n in (10, 11, 12, 13):
            # The source shows a bounded glass inset with raised pale trim.
            box(
                W * 0.10,
                W * 0.90,
                D * 0.10,
                D * 0.90,
                H - t * 0.28,
                H - t * 0.20,
                fabric,
                False,
            )
            for x0, x1, y0, y1 in (
                (W * 0.06, W * 0.94, D * 0.06, D * 0.08),
                (W * 0.06, W * 0.94, D * 0.92, D * 0.94),
                (W * 0.06, W * 0.08, D * 0.076, D * 0.924),
                (W * 0.92, W * 0.94, D * 0.076, D * 0.924),
            ):
                box(x0, x1, y0, y1, H - t * 0.12, H - t * 0.04, surface, True)
        if n == 30:
            # The source shows the washer lying on its side, with the door
            # facing upward and controls alongside it on the same top plane.
            cx, cy = W * 0.50, D * 0.50
            outer = min(W, D) * 0.36
            mesh.torus(cx, cy, H - 0.002, outer, t * 0.24, metal, sides=20, rings=5)
            mesh.torus(
                cx, cy, H - 0.001, outer * 0.78, t * 0.16, dark, sides=20, rings=5
            )
            mesh.ellipsoid(
                cx,
                cy,
                H - 0.001,
                outer * 0.58,
                outer * 0.58,
                t * 0.08,
                fabric,
                sides=20,
                rings=5,
            )
            for j in range(4):
                x = W * (0.76 + j * 0.045)
                mesh.ellipsoid(
                    x,
                    D * 0.50,
                    H + 0.0004,
                    t * 0.055,
                    t * 0.055,
                    t * 0.025,
                    dark,
                    sides=8,
                    rings=4,
                )
        elif n == 31:
            rod(
                (W * 0.24, D * 0.35, H - 0.015),
                (W * 0.76, D * 0.35, H - 0.015),
                t * 0.16,
                dark,
            )
            rod(
                (W * 0.24, D * 0.35, H - 0.015),
                (W * 0.24, D * 0.68, H - 0.015),
                t * 0.16,
                dark,
            )
            rod(
                (W * 0.76, D * 0.35, H - 0.015),
                (W * 0.76, D * 0.68, H - 0.015),
                t * 0.16,
                dark,
            )
        elif n == 32:
            # Microwave door edge and control bank are separate physical panels.
            box(
                W * 0.12,
                W * 0.72,
                D - 0.006,
                D + 0.025,
                H * 0.32,
                H * 0.80,
                dark,
                False,
            )
            box(
                W * 0.76,
                W * 0.91,
                D - 0.007,
                D + 0.035,
                H * 0.35,
                H * 0.78,
                metal,
                False,
            )
            for j in range(4):
                box(
                    W * 0.79,
                    W * 0.88,
                    D + 0.030,
                    D + 0.039,
                    H * (0.39 + j * 0.085),
                    H * (0.42 + j * 0.085),
                    dark,
                    False,
                )
        elif n == 33:
            rod(
                (W * 0.14, D + 0.002, H * 0.22),
                (W * 0.14, D + 0.002, H * 0.78),
                t * 0.20,
                dark,
            )
            for j in range(5):
                z = H * (0.25 + j * 0.1)
                rod((W * 0.72, D + 0.001, z), (W * 0.90, D + 0.001, z), t * 0.06, dark)
        return

    # Open wood drawers/cubbies and bookcase carcasses.
    if n in (16, 17, 18, 19):
        _side_open_shell(mesh, W, D, H, t, wood, projection, "y", source_camera)
        if n in (16, 17):
            box(
                t * 0.91,
                W - t * 0.91,
                D - t * 1.1,
                D - 0.002,
                t * 0.93,
                H * 0.28,
                wood,
                True,
            )
            if n == 16:
                box(
                    W * 0.486,
                    W * 0.512,
                    t * 0.85,
                    D - t * 0.91,
                    t * 0.92,
                    H - t * 0.90,
                    wood,
                    True,
                )
            box(
                t * 0.92,
                W - t * 0.91,
                D * 0.48,
                D * 0.52,
                t * 0.91,
                H - t * 0.92,
                wood,
                True,
            )
        else:
            for j in (1, 2):
                z = H * j / 3
                box(
                    t * 0.91,
                    W - t * 0.92,
                    t * 0.90,
                    D - 0.015,
                    z - t * 0.51,
                    z + t * 0.49,
                    wood,
                    True,
                )
                box(
                    t * 0.95,
                    W - t * 0.94,
                    D - 0.022,
                    D + 0.012,
                    z - t * 0.46,
                    z + t * 0.47,
                    wood,
                    False,
                )
        return

    # Closed wooden and metal storage carcasses.
    if n in (20, 21, 22, 23, 24, 25):
        face = metal if n == 25 else wood
        if n == 22:
            _open_shell(mesh, W, D, H, t, wood, projection, source_camera)
            return
        box(0, W, 0, D, 0, H, face, True)
        if n in (20, 21):
            # The broad exposed panel carries a slight framed edge.
            for x in (t * 0.5, W - t * 0.5):
                box(
                    x - t * 0.35,
                    x + t * 0.35,
                    D - 0.008,
                    D + 0.012,
                    t,
                    H - t,
                    face,
                    False,
                )
        elif n == 23:
            box(0, W, D - 0.008, D + 0.012, 0, H * 0.18, face, True)
        elif n == 24:
            # Two wardrobe doors with a real center seam and lower plinth.
            box(
                W * 0.08, W * 0.47, D - 0.012, D + 0.016, H * 0.13, H * 0.95, face, True
            )
            box(
                W * 0.53, W * 0.92, D - 0.012, D + 0.016, H * 0.13, H * 0.95, face, True
            )
            rod(
                (W * 0.49, D + 0.002, H * 0.20),
                (W * 0.49, D + 0.002, H * 0.90),
                t * 0.09,
                dark,
            )
            box(0, W, D * 0.88, D + 0.01, 0, H * 0.12, face, True)
        elif n == 25:
            # Framed metal door, latch and hinge hardware; the red marks stay
            # on the source-sampled door panel rather than becoming geometry.
            for bounds in (
                (W * 0.08, W * 0.92, D - 0.006, D + 0.025, H * 0.10, H * 0.90),
                (W * 0.08, W * 0.12, D + 0.020, D + 0.030, H * 0.10, H * 0.90),
                (W * 0.88, W * 0.92, D + 0.020, D + 0.030, H * 0.10, H * 0.90),
            ):
                box(*bounds, metal, False)
            rod(
                (W * 0.82, D + 0.024, H * 0.45),
                (W * 0.82, D + 0.024, H * 0.62),
                t * 0.12,
                dark,
            )
        return

    # Upholstered seating with finite cushions, softened edges and joined frame.
    if 34 <= n <= 39:
        seat_h = H * 0.34
        for x0, x1 in ((W * 0.12, W * 0.21), (W * 0.79, W * 0.88)):
            box(x0, x1, D * 0.14, D * 0.88, H * 0.20, H * 0.36, wood, False)
        for y0, y1 in ((D * 0.14, D * 0.23), (D * 0.79, D * 0.88)):
            box(W * 0.18, W * 0.82, y0, y1, H * 0.20, H * 0.36, wood, False)
        if n in (34, 35):
            for x in (W * 0.31, W * 0.69):
                _rounded_box(
                    mesh,
                    (
                        x - W * 0.20,
                        x + W * 0.20,
                        D * 0.20,
                        D * 0.86,
                        H * 0.32,
                        H * 0.52,
                    ),
                    t * 0.35,
                    fabric,
                    projection,
                    source_camera,
                )
            _rounded_box(
                mesh,
                (W * 0.16, W * 0.84, D * 0.10, D * 0.40, H * 0.46, H * 0.94),
                t * 0.35,
                fabric,
                projection,
                source_camera,
            )
        else:
            _rounded_box(
                mesh,
                (W * 0.13, W * 0.87, D * 0.18, D * 0.86, H * 0.31, H * 0.53),
                t * 0.35,
                fabric,
                projection,
                source_camera,
            )
            _rounded_box(
                mesh,
                (W * 0.16, W * 0.84, D * 0.08, D * 0.36, H * 0.44, H * 0.94),
                t * 0.35,
                fabric,
                projection,
                source_camera,
            )
        for x0, x1 in ((W * 0.02, W * 0.20), (W * 0.80, W * 0.98)):
            _rounded_box(
                mesh,
                (x0, x1, D * 0.16, D * 0.88, H * 0.34, H * 0.68),
                t * 0.30,
                fabric,
                projection,
                source_camera,
            )
        for x in (W * 0.18, W * 0.82):
            for y in (D * 0.20, D * 0.80):
                rod((x, y, 0), (x, y, H * 0.20), t * 0.18, wood)
        return

    # Separate framed chairs and stools. The openings remain through the frame.
    if 40 <= n <= 49:
        seat_z = H * 0.48
        if n in (40, 41):
            # Dark upholstered task chair with a separate back, arm rails,
            # pedestal and five-spoke caster base.
            _rounded_box(
                mesh,
                (W * 0.28, W * 0.72, D * 0.20, D * 0.78, seat_z, seat_z + t * 1.7),
                t * 0.35,
                fabric,
                projection,
                source_camera,
            )
            _rounded_box(
                mesh,
                (W * 0.37, W * 0.63, D * 0.08, D * 0.24, seat_z + t, H * 0.74),
                min(W, H) * 0.055,
                fabric,
                projection,
                source_camera,
            )
            rod(
                (W * 0.5, D * 0.5, 0.135),
                (W * 0.5, D * 0.5, seat_z + 0.002),
                t * 0.15,
                metal,
            )
            for dx, dy in ((-0.16, -0.14), (0.16, -0.14), (-0.16, 0.14), (0.16, 0.14)):
                rod(
                    (W * 0.5, D * 0.5, 0.14),
                    (W * (0.5 + dx), D * (0.5 + dy), 0.06),
                    t * 0.10,
                    metal,
                )
            return
        if n == 43:
            # Pale square-frame chair: solid seat/back panels meet four rails.
            box(
                W * 0.12,
                W * 0.88,
                D * 0.18,
                D * 0.82,
                seat_z,
                seat_z + t * 0.55,
                metal,
                True,
            )
            box(
                W * 0.23,
                W * 0.77,
                D * 0.08,
                D * 0.22,
                seat_z + t * 0.40,
                H * 0.91,
                metal,
                True,
            )
            for x in (W * 0.16, W * 0.84):
                rod((x, D * 0.18, 0), (x, D * 0.18, seat_z), t * 0.14, metal)
                rod((x, D * 0.82, 0), (x, D * 0.82, seat_z), t * 0.14, metal)
                rod((x, D * 0.12, seat_z), (x, D * 0.20, H * 0.92), t * 0.12, metal)
                rod((x, D * 0.20, H * 0.92), (x, D * 0.82, H * 0.92), t * 0.12, metal)
            for x in (W * 0.16, W * 0.84):
                rod((x, D * 0.12, seat_z), (x, D * 0.82, seat_z), t * 0.12, metal)
            return
        if n == 45:
            # Wood dining chair with green pad, slatted back and four legs.
            box(
                W * 0.14,
                W * 0.86,
                D * 0.18,
                D * 0.82,
                seat_z,
                seat_z + t * 0.60,
                fabric,
                True,
            )
            box(
                W * 0.20,
                W * 0.80,
                D * 0.08,
                D * 0.18,
                seat_z + t * 0.42,
                H * 0.90,
                fabric,
                True,
            )
            for i in range(4):
                x = W * (0.30 + i * 0.133)
                rod(
                    (x, D * 0.16, seat_z + t * 0.5),
                    (x, D * 0.16, H * 0.86),
                    t * 0.12,
                    wood,
                )
            for x in (W * 0.16, W * 0.84):
                rod((x, D * 0.18, 0), (x, D * 0.18, seat_z), t * 0.17, wood)
                rod((x, D * 0.82, 0), (x, D * 0.82, seat_z), t * 0.17, wood)
                rod((x, D * 0.12, H * 0.88), (x, D * 0.22, H * 0.88), t * 0.15, wood)
            rod(
                (W * 0.153, D * 0.164, H * 0.88),
                (W * 0.847, D * 0.164, H * 0.88),
                t * 0.16,
                wood,
            )
            return
        if n == 46:
            # Upholstered armchair with wood frame, pink side pads, back and
            # seat independently built around an open support gap.
            box(
                W * 0.13,
                W * 0.87,
                D * 0.20,
                D * 0.82,
                seat_z,
                seat_z + H * 0.13,
                fabric,
                True,
            )
            box(
                W * 0.20,
                W * 0.80,
                D * 0.08,
                D * 0.23,
                seat_z + H * 0.05,
                H * 0.91,
                fabric,
                True,
            )
            for x0, x1 in ((W * 0.04, W * 0.20), (W * 0.80, W * 0.96)):
                box(x0, x1, D * 0.18, D * 0.84, seat_z, seat_z + H * 0.24, wood, True)
                box(
                    x0,
                    x1,
                    D * 0.30,
                    D * 0.72,
                    seat_z + H * 0.10,
                    seat_z + H * 0.21,
                    fabric,
                    True,
                )
            for x in (W * 0.18, W * 0.82):
                for y in (D * 0.22, D * 0.78):
                    rod((x, y, 0), (x, y, seat_z), t * 0.16, wood)
            return
        if n in (48, 49):
            frame = wood
            box(
                W * 0.15,
                W * 0.85,
                D * 0.18,
                D * 0.82,
                seat_z,
                seat_z + t * 0.38,
                surface,
                True,
            )
            box(W * 0.18, W * 0.82, D * 0.08, D * 0.20, seat_z, H * 0.88, surface, True)
            for x in (W * 0.18, W * 0.82):
                rod((x, D * 0.18, 0), (x, D * 0.18, seat_z), t * 0.15, frame)
                rod((x, D * 0.82, 0), (x, D * 0.82, seat_z), t * 0.15, frame)
                rod((x, D * 0.18, seat_z), (x, D * 0.12, H * 0.88), t * 0.13, frame)
            return
        return

    # Blue molded chair with a real opening through the seat pan.
    if n in (50, 51):
        seat_z = H * 0.43
        _seat_ring(
            mesh,
            W * 0.50,
            D * 0.58,
            seat_z,
            W * 0.36,
            D * 0.30,
            W * 0.07,
            D * 0.07,
            t * 0.34,
            fabric,
            dark,
            projection,
        )
        _rounded_box(
            mesh,
            (W * 0.26, W * 0.73, D * 0.18, D * 0.405, H * 0.465, H * 0.70),
            min(W, H) * 0.045,
            fabric,
            projection,
            source_camera,
        )
        # The continuous curved heel ties the tilted back into the seat rim.
        _rounded_box(
            mesh,
            (W * 0.275, W * 0.715, D * 0.262, D * 0.473, H * 0.425, H * 0.507),
            min(W, H) * 0.026,
            fabric,
            projection,
            source_camera,
        )
        # Rear braces tie the seat pan into the back shell. Their feet tuck
        # inside the padded back, keeping the observed silhouette clean.
        for x in (W * 0.33, W * 0.638):
            rod(
                (x, D * 0.355, seat_z + t * 0.12),
                (x, D * 0.335, H * 0.532),
                t * 0.095,
                dark,
            )
            rod((x, D * 0.31, H * 0.53), (x, D * 0.34, H * 0.68), t * 0.055, dark)
        # The visible slim arms follow the source's parallel rearward rods.
        for z in (H * 0.512, H * 0.59, H * 0.665):
            rod((W * 0.615, D * 0.354, z), (W * 0.615, D * 0.015, z), t * 0.055, dark)
        return

    # Storage crates and hardware cases, with interior floors and open bays.
    if n in (52, 53, 54, 55):
        base = t
        crate_material = wood if n != 54 else dark
        _open_shell(mesh, W, D, H, t, crate_material, projection)
        if n in (53, 55):
            box(W * 0.49, W * 0.51, t, D - t, base, H - t, wood, False)
            if n == 53:
                box(t, W - t, D * 0.49, D * 0.51, base, H - t, wood, False)
        if n == 54:
            # Two real recessed handle slots in the dark lid.
            for x0, x1 in ((W * 0.06, W * 0.43), (W * 0.57, W * 0.94)):
                box(x0, x1, t, D - t, H - t, H, dark, True)
                box(
                    x0 + t * 0.7,
                    x1 - t * 0.7,
                    D * 0.42,
                    D * 0.58,
                    H - t - 0.011,
                    H - t + 0.006,
                    metal,
                    False,
                )
        if n == 55:
            # Six wells are bounded by raised rims with dark finite bottoms.
            for x in (W * 0.27, W * 0.73):
                for y in (D * 0.25, D * 0.50, D * 0.75):
                    _open_well(
                        mesh, x, y, min(W, D) * 0.075, t - 0.006, H + t * 0.12, wood
                    )
        return

    # A framed panel with three attached rails (56-58), shown on its side.
    if n in (56, 57, 58):
        box(W * 0.10, W * 0.90, D * 0.77, D * 0.86, 0, H, wood, True)
        for x0, x1 in ((W * 0.10, W * 0.18), (W * 0.82, W * 0.90)):
            box(x0, x1, D * 0.846, D * 0.911, H * 0.05, H * 0.95, metal, False)
        for z0, z1 in ((H * 0.05, H * 0.13), (H * 0.87, H * 0.95)):
            box(
                W * 0.173,
                W * 0.827,
                D * 0.844,
                D * 0.907,
                z0 + 0.001,
                z1 - 0.001,
                metal,
                False,
            )
        for z in (H * 0.13, H * 0.50, H * 0.87):
            rod(
                (W * 0.50, D * 0.79, z),
                (W * 0.50, D * 0.10, z),
                min(W, H) * 0.035,
                wood,
                sides=8,
            )
        return
    if n in (59, 60):
        # These variants show the tabletop on edge; a finite vertical disk and
        # its attached folded leg frame reproduce that pose.
        cx, cy = (W * 0.45 if n == 59 else W * 0.63), D * 0.68
        rx, rz = (W * 0.34, H * 0.65) if n == 59 else (W * 0.45, H * 0.52)
        cz = rz + 0.008
        front = []
        back = []
        count = 24
        thickness = max(0.018, t * (0.55 if n == 59 else 0.24))
        for i in range(count):
            a = math.tau * i / count
            front.append(
                (cx + rx * math.cos(a), cy + thickness * 0.5, cz + rz * math.sin(a))
            )
            back.append(
                (cx + rx * math.cos(a), cy - thickness * 0.5, cz + rz * math.sin(a))
            )
        _face(mesh, list(reversed(front)), wood, projection)
        _face(mesh, back, wood)
        for i in range(count):
            j = (i + 1) % count
            _face(mesh, (front[i], front[j], back[j], back[i]), wood)
        leg_end_y = D * 0.92 if n == 59 else D * 0.30
        side = -1 if n == 59 else 1
        hub_x = cx + side * (rx + W * 0.04)
        hub = (hub_x, cy - thickness * 0.55, cz * 0.68)
        edge_x = cx + side * rx * 0.82
        rod((edge_x, cy - thickness * 0.50, cz * 0.68), hub, t * 0.20, wood)
        spread_x = 0.08 if n == 59 else 0.12
        spread_y = 0.06 if n == 59 else 0.13
        for spread in (-1, 0, 1):
            foot = (
                hub_x + side * W * spread * spread_x,
                leg_end_y + spread * D * spread_y,
                t * 0.29,
            )
            rod(hub, foot, t * 0.24, wood)
            x, y, _ = foot
            pad = t * 0.28
            box(x - pad, x + pad, y - pad, y + pad, 0, t * 0.39, wood, False)
        return

    raise ValueError(f"No physical archetype for {name}")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    number = int(name.rsplit("_", 1)[1])
    properties = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    solid = "solid" if number in SOLID_VARIANTS else "solidtrans"
    if properties != {**SOURCE_PROPERTIES, solid: ""}:
        raise ValueError(f"Audited toppled furniture properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact source artwork is required: {name}")
    expected_values, expected_hash = SOURCE[number]
    for packed, crop in ((values, image), source_art[name]):
        if (
            tuple(packed) != expected_values
            or crop.mode != "RGBA"
            or crop.size != expected_values[2:4]
            or sha256(crop.tobytes()).hexdigest() != expected_hash
        ):
            raise ValueError(f"Audited toppled furniture artwork changed: {name}")
    source = _canvas(image, values)
    box = source.getchannel("A").getbbox()
    if box is None:
        raise ValueError(f"No visible source pixels: {name}")
    x0, y0, x1, y1 = box
    projection = _surface_image(images, name, image, values)

    # The source sprite uses the installed fixed isometric projection. Choose
    # finite object-space dimensions from its measured projected extents.
    projected_width = max(8.0, x1 - x0)
    projected_height = max(8.0, y1 - y0)
    sideways = number in {42, 44, 47}
    tipped = number in {39, 40, 41, 43, 45, 46, 48, 49}
    footprint = projected_width / 64.0
    if tipped:
        depth = max(0.12, (projected_height - footprint * 32.0) / 78.383666)
        W, H = footprint * 0.54, footprint * 0.46
        D = depth
    else:
        depth_sum = footprint
        height = max(0.18, (projected_height - depth_sum * 32.0) / 78.383666)
        ratio = (
            0.96
            if number in (20, 21)
            else 0.56
            if number in (16, 17, 18, 19, 24, 25, 30, 32, 33)
            else 0.50
        )
        W, D, H = depth_sum * ratio, depth_sum * (1 - ratio), height
    local = Mesh()
    colors = {}
    rgba = [p for p in source.getdata() if p[3] > 64]
    if rgba:
        # Stable compact material swatches are sampled from the actual art.
        ranked = Counter(
            (r // 16 * 16, g // 16 * 16, b // 16 * 16) for r, g, b, a in rgba
        )
        palette = [rgb for rgb, _ in ranked.most_common(6)]
    else:
        palette = [(128, 128, 128)]
    for role, index in (("wood", 0), ("metal", 1), ("dark", 2), ("fabric", 3)):
        rgb = palette[min(index, len(palette) - 1)]
        if role == "dark" and ranked:
            rgb = min(
                ranked, key=lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
            )
        if role == "fabric" and number == 30:
            rgb = palette[0]
        elif role == "fabric" and number in (50, 51):
            rgb = max(palette, key=lambda c: c[2] * 2 - c[0] - c[1])
        elif role == "fabric" and number in (44, 45):
            rgb = max(palette, key=lambda c: c[1] - c[0])
        elif role == "fabric" and number == 47:
            rgb = max(palette, key=lambda c: sum(c))
        colors[role] = _solid_image(images, _key(name, role), rgb)
    if sideways:
        W, D, H = footprint * 0.70, footprint * 0.37, max(H, footprint * 0.48)
        _sideways_chair(
            local,
            number,
            W,
            D,
            H,
            colors["wood"],
            colors["metal"],
            colors["fabric"],
            projection[0],
        )
    else:
        _parts(
            name,
            local,
            W,
            D,
            H,
            colors["wood"],
            colors["metal"],
            colors["dark"],
            colors["fabric"],
            projection[0],
            projection,
        )

    # Apply the source-observed toppled pose before fitting translation. A
    # quarter turn lays chair seats/backrests onto a broad support edge.
    posed = []
    for face_index, (face, material, uv) in enumerate(local.faces):
        points = []
        for x, y, z in face:
            if number in (57, 58):
                angle = math.radians(-90 if number == 57 else 20)
                dx, dy = x - W * 0.5, y - D * 0.5
                x = W * 0.5 + dx * math.cos(angle) - dy * math.sin(angle)
                y = D * 0.5 + dx * math.sin(angle) + dy * math.cos(angle)
            elif number == 51:
                dx, dy = (x - W * 0.5) / W, (y - D * 0.5) / D
                x = W * 0.5 + dy * W
                y = D * 0.5 + dx * D
            if tipped:
                points.append((x, D * 0.5 - (z - H * 0.5), H * 0.5 + (y - D * 0.5)))
            else:
                points.append((x, y, z))
        if number == 51:
            points.reverse()
        normals = local.face_normals.get(face_index)
        if normals and number == 51:
            normals = [(ny, nx, nz) for nx, ny, nz in reversed(normals)]
        if normals:
            normals = [(nx, -nz, ny) for nx, ny, nz in normals] if tipped else normals
        posed.append((points, material, uv, normals))
    points = [p for face, _, _, _ in posed for p in face]
    pose_minz = min(p[2] for p in points)
    points = [(x, y, z - pose_minz) for x, y, z in points]
    raw_screens = [_screen(p) for p in points]
    raw_left = min(p[0] for p in raw_screens)
    raw_right = max(p[0] for p in raw_screens)
    scale_xy = max(0.01, (x1 - x0) / (raw_right - raw_left))
    target_height = y1 - y0

    def projected_height(scale_z):
        vs = [
            224 + 32 * scale_xy * (p[0] + p[1]) - 78.383666 * scale_z * p[2]
            for p in points
        ]
        return max(vs) - min(vs)

    low, high = 0.0, 1.0
    while projected_height(high) < target_height and high < 64:
        high *= 2
    if projected_height(low) > target_height:
        scale_z = 0.01
    else:
        for _ in range(48):
            mid = (low + high) * 0.5
            if projected_height(mid) < target_height:
                low = mid
            else:
                high = mid
        scale_z = (low + high) * 0.5
    points = [(x * scale_xy, y * scale_xy, z * scale_z) for x, y, z in points]
    minz = min(p[2] for p in points)
    points = [(x, y, z - minz) for x, y, z in points]
    raw_screens = [_screen(p) for p in points]
    raw_left = min(p[0] for p in raw_screens)
    raw_right = max(p[0] for p in raw_screens)
    raw_top = min(p[1] for p in raw_screens)
    raw_bottom = max(p[1] for p in raw_screens)
    du = (x0 + x1) * 0.5 - (raw_left + raw_right) * 0.5
    dv = (y1 - 0.5) - raw_bottom
    dx_dy = du / 64.0
    dx_plus_dy = dv / 32.0
    cx = (dx_dy + dx_plus_dy) * 0.5
    cy = (dx_plus_dy - dx_dy) * 0.5
    turn, (pivot_x, pivot_y), (sx, sy, sz), (tx, ty) = FITTED_POSES[number]
    angle = math.radians(turn)
    cs, sn = math.cos(angle), math.sin(angle)
    mesh = Mesh()
    for face, material, uv, normals in posed:
        points = []
        for x, y, z in face:
            dx = x * scale_xy + cx - pivot_x
            dy = y * scale_xy + cy - pivot_y
            points.append(
                (
                    pivot_x + sx * (cs * dx - sn * dy) + tx,
                    pivot_y + sy * (sn * dx + cs * dy) + ty,
                    sz * ((z - pose_minz) * scale_z - minz),
                )
            )
        if normals:
            adjusted = []
            for nx, ny, nz in normals:
                nx, ny, nz = nx / scale_xy, ny / scale_xy, nz / scale_z
                nx, ny, nz = (cs * nx - sn * ny) / sx, (sn * nx + cs * ny) / sy, nz / sz
                length = math.sqrt(nx * nx + ny * ny + nz * nz)
                adjusted.append((nx / length, ny / length, nz / length))
            normals = adjusted
        a, b, c = points[:3]
        ax, ay, az = (b[i] - a[i] for i in range(3))
        bx, by, bz = (c[i] - a[i] for i in range(3))
        facing = (
            (ay * bz - az * by) + (az * bx - ax * bz) + 0.8164966 * (ax * by - ay * bx)
        )
        if facing > 0:
            material, crop = projection
            px0, py0, px1, py1 = crop
            uv = []
            for point in points:
                u, v = _screen(point)
                uv.append(
                    (
                        min(1, max(0, (u - px0 - 0.5) / max(1, px1 - px0 - 1))),
                        min(1, max(0, (v - py0 - 0.5) / max(1, py1 - py0 - 1))),
                    )
                )
        elif material == projection[0]:
            material = colors["wood"]
            uv = None
        mesh.face(points, material, uv, normals)
    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"Triangle budget exceeded by {name}: {triangles}")
    return (
        mesh,
        f"Toppled furniture {number} with a source-matched pose, grounded geometry, and opaque source finishes.",
    )
