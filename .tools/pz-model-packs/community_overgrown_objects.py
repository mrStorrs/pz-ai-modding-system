"""Exact-ID models for Community's 64 source-authored overgrown objects."""

from hashlib import sha256
import math
import random
from PIL import Image, ImageDraw, ImageFont
from model_geometry import Mesh
from nearest_pixels import nearest_pixels
import community_junkstacks1 as junk


OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"DylansOvergrown01_{i}" for i in range(64)}
PREFIX = "community_overgrown_"
TAU = math.tau
SHARED_BASES = {18: 29, 24: 7, 43: 60, 46: 8, 58: 46, 59: 47}
SOURCE_PROPERTIES = {
    "BlocksPlacement": "",
    "CustomName": "Overgrown Object",
    "IsMoveAble": "",
}
SOURCE_PROPERTY_VARIANTS = (
    {"PickUpWeight": "250"},
    {"PickUpWeight": "250", "solid": ""},
    {"PickUpWeight": "250", "solidtrans": ""},
    {"HoppableN": "", "PickUpWeight": "250"},
    {"HoppableW": "", "PickUpWeight": "250"},
    {"HoppableN": "", "PickUpWeight": "150"},
    {"HoppableW": "", "PickUpWeight": "150"},
)
SOURCE_PROPERTY_INDEX = (
    0,
    1,
    1,
    1,
    1,
    1,
    2,
    2,
    1,
    1,
    2,
    3,
    4,
    2,
    2,
    0,
    1,
    2,
    1,
    3,
    4,
    1,
    1,
    1,
    1,
    2,
    2,
    1,
    2,
    2,
    1,
    1,
    1,
    1,
    5,
    6,
    5,
    6,
    2,
    1,
    1,
    1,
    2,
    2,
    2,
    1,
    2,
    1,
    2,
    2,
    2,
    2,
    2,
    2,
    2,
    2,
    0,
    0,
    1,
    1,
    1,
    2,
    1,
    1,
)
SOURCE_VALUES = (
    (442, 915, 68, 61, 39, 175, 128, 256),
    (512, 182, 114, 173, 0, 77, 128, 256),
    (211, 671, 97, 171, 12, 76, 128, 256),
    (854, 199, 104, 205, 21, 41, 128, 256),
    (0, 0, 128, 205, 0, 38, 128, 256),
    (248, 461, 115, 157, 0, 84, 128, 256),
    (889, 256, 117, 121, 5, 132, 128, 256),
    (810, 744, 84, 113, 29, 130, 128, 256),
    (594, 507, 112, 200, 16, 45, 128, 256),
    (118, 661, 114, 183, 0, 62, 128, 256),
    (518, 0, 126, 139, 2, 116, 128, 256),
    (347, 866, 109, 108, 0, 140, 128, 256),
    (458, 938, 92, 78, 18, 168, 128, 256),
    (915, 672, 82, 127, 17, 119, 128, 256),
    (700, 835, 86, 136, 22, 106, 128, 256),
    (708, 673, 100, 160, 0, 69, 128, 256),
    (365, 497, 113, 161, 15, 88, 128, 256),
    (594, 709, 104, 155, 0, 94, 128, 256),
    (477, 730, 109, 206, 1, 40, 128, 256),
    (915, 559, 91, 111, 18, 135, 128, 256),
    (588, 866, 92, 95, 18, 151, 128, 256),
    (248, 620, 113, 214, 9, 40, 128, 256),
    (363, 660, 112, 204, 4, 39, 128, 256),
    (0, 503, 116, 213, 0, 33, 128, 256),
    (815, 559, 98, 183, 14, 66, 128, 256),
    (116, 846, 111, 158, 17, 88, 128, 256),
    (260, 326, 126, 132, 0, 124, 128, 256),
    (480, 497, 112, 231, 2, 19, 128, 256),
    (708, 511, 105, 160, 20, 88, 128, 256),
    (518, 141, 124, 167, 4, 84, 128, 256),
    (130, 256, 128, 203, 0, 48, 128, 256),
    (389, 247, 125, 248, 0, 6, 128, 256),
    (260, 0, 128, 206, 0, 50, 128, 256),
    (130, 461, 116, 198, 1, 58, 128, 256),
    (234, 836, 111, 182, 15, 65, 128, 256),
    (889, 379, 106, 178, 9, 77, 128, 256),
    (897, 0, 123, 248, 5, 7, 128, 256),
    (0, 718, 114, 252, 0, 4, 128, 256),
    (260, 208, 127, 116, 1, 138, 128, 256),
    (516, 310, 122, 165, 0, 85, 128, 256),
    (772, 0, 123, 254, 5, 0, 128, 256),
    (0, 0, 128, 256, 0, 0, 128, 256),
    (646, 0, 124, 251, 4, 1, 128, 256),
    (390, 0, 126, 245, 0, 11, 128, 256),
    (768, 256, 119, 253, 9, 0, 128, 256),
    (130, 0, 128, 254, 0, 0, 128, 256),
    (0, 258, 128, 243, 0, 4, 128, 256),
    (644, 253, 122, 252, 0, 1, 128, 256),
    (0, 255, 127, 175, 1, 77, 128, 256),
    (0, 0, 128, 253, 0, 0, 128, 256),
    (643, 0, 122, 247, 0, 8, 128, 256),
    (517, 0, 124, 253, 0, 0, 128, 256),
    (516, 255, 121, 173, 7, 77, 128, 256),
    (130, 0, 128, 253, 0, 1, 128, 256),
    (260, 248, 125, 254, 0, 1, 128, 256),
    (767, 233, 117, 220, 0, 30, 128, 256),
    (801, 670, 54, 216, 31, 21, 128, 256),
    (323, 747, 96, 214, 32, 22, 128, 256),
    (260, 0, 128, 246, 0, 5, 128, 256),
    (129, 255, 126, 207, 0, 30, 128, 256),
    (390, 210, 124, 217, 0, 22, 128, 256),
    (0, 432, 107, 222, 21, 29, 128, 256),
    (886, 311, 111, 181, 5, 61, 128, 256),
    (890, 119, 116, 190, 8, 59, 128, 256),
)
SOURCE_RGBA = (
    "f990c77f19e546d2d9efb5ceafdacb7045c3782d92450ce30de4fc96415f9433",
    "0f8d6587bd0736cfb6f9a5fa5eb6185eaf382fb54a7063a288d32edde13e08d7",
    "6bb36c35baf794e887df2dda70a88bec332ccaa5edbcfaafa14b1505d260d7ac",
    "9de519f5b85cb2f3dd65cbc9d4508f87e4cd465454f70cbc1e185d3466a809c4",
    "2011ad1aa4e8becae6c20a8a17f15acf352206d6ee808c222e87fe31c0858e10",
    "c81837dc7282f42159c23c449fd3133aa4cfdc4e29df01e7bb06e00fb157f103",
    "981973606d030727158713fea53dc96c8756eefba8f863c45090d2cb8211ec62",
    "855944dfbf3a409a7fb4691994c473118a14b2eab60d12f04c8ada64308f002c",
    "ddea4d081e732f4d755dbd00c1de9ab44bfd2cfb768a1b5810fe75fba2bceb3d",
    "41e9036088941f16c647408c21c5b1ee7899bcac374037c359140aefab9696b0",
    "e4ebbd2dc4cb5f085a54aae7b4105c56cd693f9b6bc710184725397c267c207f",
    "c273e38b8e8c50b12ebc0b54079860ad91948899bfca29ed8feb6eda28306e51",
    "355dc40a0c89310e7c393b6863def0147b7a2386887a1f6aa02bd2c4b182aa00",
    "db7ea3b36b78dfd22944e41f234e2e1d54e37160ca38c3ecac5b3b64706b59bf",
    "55ee04f7a113ded26b4b2c51e800d8ac439013533cf78fde1f6aa020edb6948a",
    "480d11be65b71c414ab013c96d0d24b58b1980fe0affe5ab37adf47c362b564f",
    "8565f7219b3c59d9863fbc502ef479606049415bfd18dc74dd9a4673486552e9",
    "9a244dc4478fa695ab0050a3ad3f753f1882233e70f99f9a91de3bb829caab15",
    "e42cb4b6f3d9286c28a4a3057127a4d3dd762426b8a3d0a514b8004a6444251b",
    "83448b13aac88cf50b7b93c3e7fa9908e72598c9e9fdd7940f95285bbea6de11",
    "3ea6bf697f49ebe39cae6ad46943db0198281a190a52583d0a9cb12b1614a5dd",
    "293ab90dec42bc585c3dc4cba92270f88b12d013be93f452c1272853412c19f6",
    "8534f4938ead4e566e7f84e1db4db54c1cfb41e733612248887e72cc96698d63",
    "36dc0173145602df1c42abe75eede41466074b8bd73c9b826186a016598da4fd",
    "960e359f7fcd4f73e86443c020b9e15e1823725ed1e9ff3bba4b806c8f09d541",
    "4c8181e4c02bd0f0f992582cc9d61d778518cad57e2744bfcc2ef80786a6a73e",
    "3db68fe2f4600888f60b2d39ea6c7f50bfe612cf5567c6b2dd1eb995683276f4",
    "edd4a5d04e8a32dcb6c862712928ceeb62ec4c11adeec107b797413ea27eeb00",
    "6d1bbb3d017d41030a8c4463b855875ba2003414351581803f08c1826bb5d44b",
    "5336fa032459e9800a74413a9cf0147a28894871ded91cddd86bc142e9a87eb5",
    "1364eae87c858576c51111566533f10f013a8332f3b9df44f9e62b571af5b3b9",
    "de0a5dc10f7ad4531d74949c0b873a17e38b7875d02de4c0e84f875be7382d57",
    "660843669e5fc174658c03dccf4978f4725f3e526896961bbd99b6b5c865ae3f",
    "e42b7bcf2e18e676efa40b885c6ea6cd81a911eb3b5af6b73345392bdac454e3",
    "82fa1b348f249b9faa286c2e3398d837edff0b12dac02651e93cebefc6cf4000",
    "27ab61bfcc3c2960f8ac33f0aad5c7bc0017a2d71e0485ee1e4e7a81fc28983e",
    "52d4b0f1577e0ab0d28b4b037e07e7add240d5722eaf2c6b88111e85b702d20b",
    "dbbf1b12162373e7d3a55445736e86d9899287c21034b24f7f4285ab1507f779",
    "130d3b62b7be7ed53318f7a7e7484969755f9abd678e04268e5e0d6d9f6f840a",
    "7d825c4ae433c6e76fcb6d793f9bc517ecf584b34956734eb38450fbcd80df5a",
    "d90605b792f56a551b56d61e87a1db33334287180e1b5b3c802eeb7e17b71f70",
    "2f25eee139918c5a6da2797ef339284308980a265fca3fce4349afbd1de3b4d9",
    "ef5febebfdafec8aa93e2195bf23bbfafa053b6c2c3b875c1a8527f8e1411748",
    "935c0a9051476340b7ff99a674e4ce35c9a71423bdba1f65b7ef7faa923c0da4",
    "35c7c265cf083399c50d3200c88aff7bcbfa85bf0e446634c34fd15f53e53138",
    "d04a0f239c032cd3af5d7c0160a969df264763bac9bd34d7a1ac0f00622e8fea",
    "357217d1af842cc9daee9413d7a460be2708789f3c63d7085092e05903a1e3b5",
    "3f833b73115bed01cde2bae936b8f2d7044f29d51ce0be2cbd48e2c2f8aec02d",
    "09321282f2110913fefa6fffe71ab1e5101248d2678ed312c8e362807ae859e4",
    "06b1f6d3b925381f177bc9312a225e7db196491c2ecc72b86f4dccfa6feb4b8a",
    "1babef0b980c6a91bc719cb90b3d0fa691afb163f87451dc0df971a72bbc9148",
    "77b9f26069fb47d4d71669b047e574da89f62d0291f05a5706b223d418e0c53c",
    "78b6804c1040c6b05fe4cc8e8d5c304bdff3444b85a898f5c6f4f77673a7071b",
    "f0226679bcd6a544b3500decf40e458d8c6cfdc4f8428d95dd3408e411990788",
    "a7f88df32aa9214d3a735d061dbd8e742999618f7693bf576a575165518b2d68",
    "40338467aab85b58f3d0c6209ba94d0b97ea0c03bb0be8ba4902ffaa289a1448",
    "87ff5a8332fb7ead6a54a74a4ad712d2266b79b6b1b1bb56f37a7a044070cc97",
    "d29d2897524b80a2c865ca27b78e740b5058512b7722cfaa313cbc2a85395c84",
    "37551b587cb00011220a2e77b06479b625b8948cb7723c2a9f4fbeb9f2b2c72e",
    "d560a51c04cfebf89f3a1f66357301c5b47790cf62865d8ac36b7117ea5cc879",
    "07e8b2d096c648f1d349835bb2aeaaf0381c5025aa4653517fce61522487a0ca",
    "d131c0b1ec92395b3000b6baeb7af026499ee6c366a499987b5c918fb131931e",
    "32560c52055c3f9e4dd3cadea55e2fc60ebd002fe0ce061337e9b031550937f2",
    "3c25d641c12f7282730c7317dabbadff9a97273447c0c7e5ccede6dbdef20fee",
)

# Fits retain the same true floor contacts and component joints.
SILHOUETTE_FITS = (
    (0.694575, 1.07125, 1.07625, 0.0039063, -0.0507813),
    (0.97625, 1.2, 1.1, -0.0585938, 0.0429688),
    (1.07125, 1.11875, 1.175, -0.0390625, 0.0078125),
    (1.143, 1.371, 1.44, -0.0546875, -0.1328125),
    (0.97625, 1.2, 1.35, -0.2539062, -0.1835938),
    (1.2855, 1.0429875, 1.44, -0.1171875, -0.0703125),
    (1.2, 1.2, 1.2, 0.1640625, 0.0859375),
    (1.44, 1.3425, 1.2, 0.015625, 0.015625),
    (1.2855, 1.2, 1.29, -0.0507813, -0.1523437),
    (0.9185969, 1.428, 1.15, -0.1640625, -0.0703125),
    (1.1145, 1.44, 1.26, -0.0390624, -0.1171876),
    (1.02375, 0.81, 0.975, -0.015625, -0.015625),
    (0.81, 0.97625, 1.0, -0.0117188, -0.0039062),
    (1.0, 0.8575, 1.15, -0.046875, 0.03125),
    (0.8575, 1.0475, 1.125, -0.0703125, -0.0703125),
    (0.8575, 0.81, 1, -0.0351562, -0.0117188),
    (1, 1.0475, 0.95, 0.03125, 0.0),
    (1.086, 1.44, 1.44, -0.1992188, 0.0117188),
    (1.0, 1.0203656, 1.05, -0.0976563, 0.0820313),
    (0.9525, 0.83375, 1, -0.0195312, 0.0039062),
    (0.81, 0.97625, 1, -0.0195312, -0.0117188),
    (1.428, 1.314, 1.41, 0.1289062, 0.0742188),
    (0.92875, 1.16625, 1.15, -0.109375, -0.109375),
    (1.0429875, 1.1470125, 1.44, -0.1796875, -0.0703125),
    (1.0, 1.0, 1.025, 0.0039062, -0.0507812),
    (1.371, 1.314, 1.44, 0.0234376, -0.0390626),
    (1.314, 1.2855, 1.41, -0.1328125, -0.0390625),
    (1.2, 1.19, 1.41, -0.0859375, 0.0234375),
    (1.2285, 1.428, 1.17, 0.1054688, 0.0351562),
    (1.2, 1.2, 1.125, 0.0195312, 0.0429688),
    (1.2239031, 1.19, 1.0725, -0.046875, -0.015625),
    (1.1425, 1.19, 1, -0.0039062, 0.0664062),
    (1.0475, 1.0475, 1.2, -0.1445312, -0.0273438),
    (1.020425, 1.2855, 1.32, -0.1289062, -0.0273438),
    (1, 1.1425, 0.925, -0.0859375, -0.0859375),
    (1.19, 0.81, 1.1, 0.0273438, -0.0429688),
    (0.905, 1.19, 0.975, -0.0742188, -0.0820312),
    (1.11875, 0.9525, 0.9, -0.0742188, -0.1289062),
    (1.0429875, 1.44, 0.8325, -0.0859375, -0.1171875),
    (1.44, 1.44, 1.44, -0.2265625, -0.1328125),
    (1.2855, 1.44, 1.38, 0.0312499, 0.0312501),
    (1.371, 1.3995, 1.32, 0.0234374, 0.0859376),
    (1.095, 1, 1, -0.0195312, -0.0898438),
    (0.9525, 1.2, 0.975, -0.0039062, -0.0273438),
    (1.0475, 0.9525, 1.44, 0.0234375, -0.0703125),
    (1.143, 1.314, 1.44, -0.0234376, -0.0546874),
    (0.88125, 1.095, 1.05, -0.0976562, 0.0195312),
    (1.11875, 1.2, 1.175, 0.0195312, 0.0742188),
    (1.19, 1.19, 1.1, -0.0117188, -0.0507812),
    (1.095, 0.97625, 1.175, 0.0195312, -0.0507812),
    (0.9525, 1.0475, 1.1, -0.1367188, -0.0507812),
    (1.0124687, 1.3425, 1.1, -0.0273437, 0.0273437),
    (1.0475, 1.11875, 0.825, 0.03125, -0.0625),
    (0.81, 0.6561, 0.8775, 0.1718749, 1e-07),
    (0.6561, 0.9479875, 0.8, -0.0546875, 0.0703125),
    (0.92875, 1.2182625, 0.78375, -0.0820312, 0.0195312),
    (1.1525, 1.2, 1.025, 0.0898438, 0.1289062),
    (1.1525, 1.2, 1.025, 0.0976562, 0.1210938),
    (1.095, 1.0475, 0.975, 0.0078125, -0.0234375),
    (0.8575, 1.19, 1.1, -0.0585938, -0.0039062),
    (1.095, 0.92875, 1.175, -0.1367188, -0.1445312),
    (0.88125, 1.095, 1.025, 0.0546875, -0.0546875),
    (0.97625, 0.9525, 1.1, -0.0664062, 0.0507812),
    (1.0475, 0.92875, 1.125, -0.0390625, -0.0546875),
)


SIZES = {
    0: (0.50, 0.40, 0.43),
    1: (0.78, 0.68, 1.40),
    2: (0.78, 0.56, 1.36),
    3: (0.78, 0.42, 1.30),
    4: (0.80, 0.56, 1.34),
    5: (0.88, 0.80, 1.08),
    6: (0.92, 0.76, 0.88),
    7: (0.58, 0.58, 0.88),
    8: (0.68, 0.55, 1.45),
    9: (0.74, 0.58, 1.42),
    10: (0.98, 0.90, 0.55),
    11: (0.98, 0.22, 0.40),
    12: (0.98, 0.22, 0.40),
    13: (0.70, 0.60, 1.10),
    14: (0.70, 0.60, 1.10),
    15: (0.14, 0.14, 1.95),
    16: (0.74, 0.66, 1.48),
    17: (0.78, 0.62, 1.02),
    18: (0.92, 0.82, 1.55),
    19: (0.98, 0.22, 0.40),
    20: (0.98, 0.22, 0.40),
    21: (0.98, 0.18, 1.60),
    22: (0.82, 0.70, 1.48),
    23: (0.84, 0.72, 1.34),
    24: (0.60, 0.60, 1.12),
    25: (0.78, 0.66, 0.86),
    26: (0.98, 0.90, 0.80),
    27: (0.72, 0.58, 1.50),
    28: (0.82, 0.50, 1.48),
    29: (0.78, 0.72, 0.88),
    30: (0.88, 0.82, 1.65),
    31: (0.88, 0.82, 2.80),
    32: (0.82, 0.68, 1.50),
    33: (0.82, 0.68, 1.40),
    34: (0.98, 0.38, 1.30),
    35: (0.98, 0.38, 1.30),
    36: (0.98, 0.38, 1.30),
    37: (0.98, 0.38, 1.30),
    38: (0.96, 0.78, 0.96),
    39: (0.94, 0.86, 0.76),
    40: (0.88, 0.72, 1.18),
    41: (0.66, 0.56, 1.38),
    42: (0.80, 0.76, 1.40),
    43: (0.82, 0.82, 1.05),
    44: (0.92, 0.82, 1.00),
    45: (0.72, 0.58, 1.50),
    46: (0.74, 0.66, 1.08),
    47: (0.78, 0.68, 1.48),
    48: (0.98, 0.92, 1.42),
    49: (0.98, 0.92, 1.42),
    50: (0.98, 0.92, 1.42),
    51: (0.98, 0.92, 1.42),
    52: (0.98, 0.84, 1.38),
    53: (0.98, 0.84, 1.38),
    54: (0.98, 0.84, 1.38),
    55: (0.98, 0.84, 1.38),
    56: (0.13, 0.13, 2.55),
    57: (0.13, 0.13, 2.55),
    58: (1.12, 1.02, 1.80),
    59: (0.96, 0.84, 1.55),
    60: (0.82, 0.76, 1.52),
    61: (0.84, 0.66, 1.22),
    62: (0.88, 0.70, 1.50),
    63: (0.88, 0.70, 1.40),
}

# Source-observed plant coverage, per exact ID. Each patch is (surface, leaf count,
# bottom z fraction, top z fraction, surface-width fraction). A bush patch is
# ("ground", count, radial fraction, height fraction).
VEGETATION = {
    0: [("right", 24, 0.04, 0.35, 0.48), ("ground", 18, 0.60, 0.20)],
    1: [
        ("front", 150, 0.02, 0.62, 0.88),
        ("left", 54, 0.02, 0.48, 0.75),
        ("right", 48, 0.03, 0.50, 0.75),
    ],
    2: [("front", 62, 0.02, 0.44, 0.70), ("right", 22, 0.02, 0.28, 0.50)],
    3: [("front", 80, 0.02, 0.72, 0.86), ("right", 74, 0.04, 0.76, 0.88)],
    4: [
        ("front", 52, 0.02, 0.65, 0.75),
        ("right", 66, 0.02, 0.72, 0.80),
        ("ground", 22, 0.68, 0.26),
    ],
    5: [("front", 74, 0.02, 0.64, 0.76), ("left", 26, 0.02, 0.50, 0.52)],
    6: [("front", 22, 0.02, 0.24, 0.55), ("ground", 42, 0.85, 0.24)],
    7: [("front", 48, 0.03, 0.56, 0.78), ("right", 22, 0.03, 0.42, 0.72)],
    8: [
        ("front", 88, 0.02, 0.58, 0.82),
        ("right", 28, 0.02, 0.48, 0.70),
        ("ground", 30, 0.76, 0.25),
    ],
    9: [("front", 96, 0.02, 0.60, 0.85), ("right", 36, 0.02, 0.55, 0.75)],
    10: [("ground", 110, 1.05, 0.46)],
    11: [("front", 22, 0.02, 0.42, 0.30), ("right", 18, 0.02, 0.40, 0.36)],
    12: [("front", 18, 0.02, 0.42, 0.28), ("left", 18, 0.02, 0.40, 0.34)],
    13: [("front", 54, 0.03, 0.57, 0.58), ("right", 46, 0.03, 0.65, 0.68)],
    14: [("right", 48, 0.02, 0.60, 0.72), ("back", 32, 0.02, 0.47, 0.65)],
    15: [("pole", 26, 0.02, 0.42, 0.42)],
    16: [("front", 116, 0.02, 0.72, 0.84), ("right", 48, 0.02, 0.58, 0.75)],
    17: [
        ("front", 62, 0.02, 0.55, 0.72),
        ("left", 30, 0.02, 0.45, 0.62),
        ("ground", 28, 0.65, 0.28),
    ],
    18: [("ground", 150, 1.02, 0.78), ("front", 32, 0.02, 0.52, 0.48)],
    19: [("front", 20, 0.02, 0.42, 0.28), ("right", 16, 0.02, 0.38, 0.34)],
    20: [("front", 20, 0.02, 0.40, 0.28), ("left", 16, 0.02, 0.39, 0.34)],
    21: [("front", 110, 0.02, 0.62, 0.72), ("left", 32, 0.02, 0.54, 0.62)],
    22: [
        ("front", 108, 0.02, 0.66, 0.84),
        ("left", 42, 0.02, 0.60, 0.70),
        ("right", 32, 0.02, 0.54, 0.65),
    ],
    23: [("front", 80, 0.02, 0.64, 0.80), ("right", 42, 0.02, 0.60, 0.70)],
    24: [("right", 72, 0.03, 0.68, 0.80), ("front", 34, 0.03, 0.47, 0.62)],
    25: [("front", 62, 0.02, 0.63, 0.78), ("right", 32, 0.02, 0.50, 0.64)],
    26: [("ground", 136, 1.04, 0.65)],
    27: [
        ("left", 68, 0.02, 0.73, 0.72),
        ("front", 42, 0.02, 0.45, 0.72),
        ("ground", 30, 0.66, 0.24),
    ],
    28: [("right", 84, 0.03, 0.74, 0.82), ("front", 42, 0.03, 0.58, 0.74)],
    29: [("front", 98, 0.02, 0.78, 0.88), ("right", 54, 0.02, 0.70, 0.82)],
    30: [
        ("front", 110, 0.02, 0.90, 0.94),
        ("left", 58, 0.02, 0.86, 0.86),
        ("right", 50, 0.02, 0.84, 0.82),
    ],
    31: [("front", 128, 0.03, 0.69, 0.86), ("right", 68, 0.03, 0.72, 0.82)],
    32: [("front", 150, 0.02, 0.90, 0.92), ("left", 52, 0.02, 0.84, 0.78)],
    33: [
        ("front", 92, 0.02, 0.72, 0.84),
        ("right", 72, 0.03, 0.81, 0.82),
        ("ground", 28, 0.62, 0.28),
    ],
    34: [("right", 36, 0.02, 0.50, 0.52)],
    35: [("front", 40, 0.02, 0.58, 0.62)],
    36: [("right", 30, 0.02, 0.48, 0.46)],
    37: [("front", 40, 0.02, 0.57, 0.60)],
    38: [
        ("front", 68, 0.02, 0.67, 0.74),
        ("right", 52, 0.02, 0.70, 0.70),
        ("ground", 20, 0.70, 0.25),
    ],
    39: [("front", 102, 0.02, 0.78, 0.84), ("right", 64, 0.02, 0.76, 0.82)],
    40: [("front", 108, 0.02, 0.80, 0.88), ("right", 50, 0.02, 0.72, 0.80)],
    41: [("front", 72, 0.02, 0.60, 0.72), ("right", 34, 0.02, 0.48, 0.65)],
    42: [("front", 64, 0.02, 0.48, 0.68), ("right", 28, 0.02, 0.42, 0.70)],
    43: [("front", 28, 0.02, 0.30, 0.54), ("ground", 34, 0.65, 0.24)],
    44: [("left", 64, 0.02, 0.66, 0.70), ("front", 28, 0.02, 0.38, 0.60)],
    45: [("right", 86, 0.02, 0.82, 0.76), ("front", 40, 0.02, 0.55, 0.68)],
    46: [("front", 46, 0.02, 0.47, 0.64), ("ground", 34, 0.68, 0.24)],
    47: [("front", 126, 0.02, 0.74, 0.82), ("right", 48, 0.02, 0.64, 0.78)],
    48: [("front", 104, 0.02, 0.75, 0.90), ("right", 52, 0.02, 0.72, 0.82)],
    49: [("right", 64, 0.02, 0.76, 0.78)],
    50: [("left", 64, 0.02, 0.76, 0.78)],
    51: [("front", 104, 0.02, 0.74, 0.88), ("left", 48, 0.02, 0.70, 0.78)],
    52: [("right", 82, 0.02, 0.74, 0.78)],
    53: [("right", 58, 0.02, 0.70, 0.76)],
    54: [("left", 58, 0.02, 0.70, 0.76)],
    55: [("front", 96, 0.02, 0.60, 0.84), ("right", 48, 0.02, 0.64, 0.76)],
    56: [("pole", 42, 0.02, 0.82, 0.55)],
    57: [("pole", 40, 0.02, 0.80, 0.52)],
    58: [
        ("front", 94, 0.02, 0.68, 0.78),
        ("right", 48, 0.02, 0.64, 0.74),
        ("ground", 22, 0.60, 0.25),
    ],
    59: [("right", 96, 0.02, 0.75, 0.80), ("front", 48, 0.02, 0.50, 0.70)],
    60: [
        ("front", 148, 0.02, 0.92, 0.90),
        ("left", 58, 0.02, 0.84, 0.78),
        ("right", 64, 0.02, 0.86, 0.80),
    ],
    61: [
        ("front", 48, 0.02, 0.42, 0.60),
        ("left", 42, 0.02, 0.54, 0.66),
        ("ground", 24, 0.60, 0.25),
    ],
    62: [("front", 114, 0.02, 0.78, 0.88), ("right", 52, 0.02, 0.69, 0.78)],
    63: [
        ("front", 112, 0.02, 0.80, 0.90),
        ("right", 44, 0.02, 0.72, 0.82),
        ("ground", 34, 0.68, 0.26),
    ],
}


def _norm(v):
    n = math.sqrt(sum(q * q for q in v))
    return tuple(q / n for q in v)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _face(mesh, points, material, normal, uv=None):
    ab = tuple(points[1][i] - points[0][i] for i in range(3))
    ac = tuple(points[2][i] - points[0][i] for i in range(3))
    if _dot(_cross(ab, ac), normal) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _rgb(image, predicate, fallback):
    values = [p[:3] for p in image.getdata() if p[3] > 110 and predicate(*p[:3])]
    if not values:
        return tuple(fallback)
    values.sort(key=lambda p: 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2])
    return values[len(values) // 2]


def _material(image, key, predicate, fallback, images, seed):
    if key in images:
        return key
    candidates = [p[:3] for p in image.getdata() if p[3] > 110 and predicate(*p[:3])]
    base = _rgb(image, predicate, fallback)
    rng = random.Random(seed)
    tile = Image.new("RGBA", (16, 16))
    pixels = tile.load()
    tones = sorted(candidates, key=lambda p: 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2])
    if tones:
        for y in range(16):
            for x in range(16):
                rank = (y * 16 + x + rng.randrange(7)) % len(tones)
                rgb = tones[rank]
                pixels[x, y] = (*rgb, 255)
    else:
        for y in range(16):
            for x in range(16):
                noise = rng.randrange(-3, 4)
                pixels[x, y] = tuple(max(0, min(255, c + noise)) for c in base) + (255,)
    images[key] = tile
    return key


def _materials(name, image, images):
    seed = int(name.rsplit("_", 1)[1]) * 9709 + 417
    p = PREFIX + name.rsplit("_", 1)[1] + "_"
    return {
        "wood": _material(
            image,
            p + "wood",
            lambda r, g, b: r > g * 1.12 and g > b * 1.12 and r > 65,
            (105, 75, 48),
            images,
            seed + 1,
        ),
        "wood_light": _material(
            image,
            p + "woodlight",
            lambda r, g, b: r > g * 1.10 and g > b * 1.10 and r > 105,
            (153, 117, 77),
            images,
            seed + 2,
        ),
        "metal": _material(
            image,
            p + "metal",
            lambda r, g, b: min(r, g, b) > 70 and max(r, g, b) - min(r, g, b) < 40,
            (124, 128, 128),
            images,
            seed + 3,
        ),
        "light": _material(
            image,
            p + "light",
            lambda r, g, b: min(r, g, b) > 145 and max(r, g, b) - min(r, g, b) < 65,
            (194, 194, 183),
            images,
            seed + 4,
        ),
        "dark": _material(
            image,
            p + "dark",
            lambda r, g, b: max(r, g, b) < 85,
            (49, 50, 49),
            images,
            seed + 5,
        ),
        "blue": _material(
            image,
            p + "blue",
            lambda r, g, b: b > r * 1.18 and b > g * 1.05 and b > 65,
            (53, 87, 144),
            images,
            seed + 6,
        ),
        "red": _material(
            image,
            p + "red",
            lambda r, g, b: r > g * 1.35 and r > b * 1.2 and r > 80,
            (139, 57, 49),
            images,
            seed + 7,
        ),
        "accent": _material(
            image,
            p + "accent",
            lambda r, g, b: (r > g * 1.25 and r > b * 1.2)
            or (b > r * 1.2 and b > g * 1.1),
            (152, 112, 88),
            images,
            seed + 8,
        ),
        "leaf": _material(
            image,
            p + "leaf",
            lambda r, g, b: g > r * 1.08 and g > b * 1.02 and 35 < g < 185,
            (69, 104, 49),
            images,
            seed + 9,
        ),
        "leaf_dark": _material(
            image,
            p + "leafdark",
            lambda r, g, b: g > r * 1.03 and g > b * 1.0 and g < 93,
            (48, 75, 42),
            images,
            seed + 10,
        ),
        "leaf_light": _material(
            image,
            p + "leaflight",
            lambda r, g, b: g > r * 1.03 and g > b * 1.0 and g > 92,
            (95, 125, 56),
            images,
            seed + 11,
        ),
        "stem": _material(
            image,
            p + "stem",
            lambda r, g, b: g > r * 1.0 and g > b * 0.95 and g < 110,
            (52, 73, 42),
            images,
            seed + 12,
        ),
    }


def _box(mesh, center, size, material):
    x, y, z = center
    w, d, h = size
    pad = 0.0005
    z0 = z - h / 2
    z1 = z + h / 2
    mesh.box(
        x - w / 2 - pad,
        x + w / 2 + pad,
        y - d / 2 - pad,
        y + d / 2 + pad,
        max(0, z0 - pad),
        z1 + pad,
        material,
    )


def _line(mesh, a, b, radius, material, sides=8):
    axis = _norm(tuple(b[i] - a[i] for i in range(3)))
    start = tuple(a[i] - (0 if a[2] <= radius else 0.001) * axis[i] for i in range(3))
    end = tuple(b[i] + (0 if b[2] <= radius else 0.001) * axis[i] for i in range(3))
    mesh.segment(start, end, radius, material, sides)


def _leaf(mesh, center, direction, normal, length, width, thickness, material):
    u = _norm(direction)
    n = _norm(normal)
    w = _norm(_cross(n, u))
    salt = len(mesh.faces)
    tangent_offset = math.sin(salt * 12.9898) * 0.001
    width_offset = math.sin(salt * 78.233) * 0.001
    c = tuple(
        center[i] + n[i] * 0.0002 + u[i] * tangent_offset + w[i] * width_offset
        for i in range(3)
    )
    shape = [(-0.50, 0), (0, -0.50), (0.50, 0), (0, 0.50)]
    edge = [
        tuple(c[i] + u[i] * along * length + w[i] * across * width for i in range(3))
        for along, across in shape
    ]
    top = tuple(c[i] + n[i] * thickness * 0.63 for i in range(3))
    bottom = tuple(c[i] - n[i] * thickness * 0.37 for i in range(3))
    for i in range(4):
        j = (i + 1) % 4
        _face(mesh, [edge[i], edge[j], top], material, n)
        _face(mesh, [edge[i], edge[j], bottom], material, tuple(-v for v in n))


def _rooted_leaf(mesh, anchor, direction, normal, length, width, material):
    axis = _norm(direction)
    center = tuple(anchor[i] + axis[i] * (length * 0.5 - 0.0038) for i in range(3))
    _leaf(mesh, center, axis, normal, length, width, 0.0025, material)


def _mount_to_surface(mesh, stem, normal, triangles, material):
    # Thin stems cling to the observed body. Unmounted strands root at floor level.
    axis = 0 if normal[0] else 1
    across = 1 - axis
    x, z = stem[across], stem[2]
    intersections = []
    for p, q, r in triangles:
        u, v = (q[across] - p[across], q[2] - p[2])
        w, t = (r[across] - p[across], r[2] - p[2])
        determinant = u * t - v * w
        if abs(determinant) < 1e-9:
            continue
        alpha = ((x - p[across]) * t - (z - p[2]) * w) / determinant
        beta = (u * (z - p[2]) - v * (x - p[across])) / determinant
        if min(alpha, beta, 1 - alpha - beta) < 0:
            continue
        cut = p[axis] + alpha * (q[axis] - p[axis]) + beta * (r[axis] - p[axis])
        distance = (stem[axis] - cut) * normal[axis]
        if 0.001 < distance < 0.18:
            intersections.append((distance, cut))
    if intersections:
        mount = list(stem)
        mount[axis] = min(intersections)[1] - normal[axis] * 0.009
        _line(mesh, tuple(mount), stem, 0.0036, material, 5)
    else:
        root = (stem[0], stem[1], 0)
        _line(mesh, root, stem, 0.0036, material, 5)


def _vine_patch(mesh, rng, dims, face, count, z0f, z1f, spanf, mat, leaf_scale, body):
    w, d, h = dims
    z0 = max(0.025, z0f * h)
    z1 = max(z0 + 0.05, z1f * h)
    colors = (mat["leaf"], mat["leaf_dark"], mat["leaf_light"])
    if face == "front":
        normal = (0, 1, 0)
        plane = d / 2 + 0.012
        lo, hi = -w * spanf / 2, w * spanf / 2
        point = lambda q, z: (q, plane, z)
        tangent = lambda s: (s * 0.82, 0, 0.57)
    elif face == "back":
        normal = (0, -1, 0)
        plane = -d / 2 - 0.012
        lo, hi = -w * spanf / 2, w * spanf / 2
        point = lambda q, z: (q, plane, z)
        tangent = lambda s: (s * 0.82, 0, 0.57)
    elif face == "right":
        normal = (1, 0, 0)
        plane = w / 2 + 0.012
        lo, hi = -d * spanf / 2, d * spanf / 2
        point = lambda q, z: (plane, q, z)
        tangent = lambda s: (0, s * 0.82, 0.57)
    elif face == "left":
        normal = (-1, 0, 0)
        plane = -w / 2 - 0.012
        lo, hi = -d * spanf / 2, d * spanf / 2
        point = lambda q, z: (plane, q, z)
        tangent = lambda s: (0, s * 0.82, 0.57)
    elif face == "pole":
        radius = max(w, d) / 2 + 0.008
        for vine in range(max(3, count // 6)):
            phase = rng.random() * TAU
            start = z0 + rng.random() * 0.16
            previous = (radius * math.cos(phase), radius * math.sin(phase), 0)
            for k in range(8):
                t = k / 7
                angle = phase + t * TAU * 1.15
                z = start + t * (z1 - start)
                root = (radius * math.cos(angle), radius * math.sin(angle), z)
                _line(mesh, previous, root, 0.0038, mat["stem"], 5)
                previous = root
                if k and rng.random() < 0.96:
                    radial = (math.cos(angle), math.sin(angle), 0)
                    for side in (-1, 1):
                        direction = (
                            -math.sin(angle) * 0.59 * side,
                            0.59 * math.cos(angle) * side,
                            0.61,
                        )
                        _rooted_leaf(
                            mesh,
                            root,
                            direction,
                            radial,
                            0.111,
                            0.063,
                            rng.choice(colors),
                        )
        return
    else:
        return

    for vine in range(max(2, count // 14)):
        margin = (hi - lo) * 0.12
        startx = rng.uniform(lo + margin, hi - margin)
        amp = (hi - lo) * rng.uniform(0.02, 0.06)
        phase = rng.random() * TAU
        nodes = max(5, math.ceil(count / max(2, count // 14) / 2))
        previous = None
        for k in range(nodes):
            t = k / max(1, nodes - 1)
            q = startx + amp * math.sin(phase + t * TAU * 1.2)
            z = z0 + t * (z1 - z0)
            root = point(q, z)
            if previous is None:
                _mount_to_surface(mesh, root, normal, body, mat["stem"])
            else:
                _line(mesh, previous, root, 0.004, mat["stem"], 5)
            previous = root
            if k and rng.random() < 0.9:
                for sign in (-1, 1):
                    length = rng.uniform(0.060, 0.105) * leaf_scale
                    width = rng.uniform(0.024, 0.049) * leaf_scale
                    _rooted_leaf(
                        mesh,
                        root,
                        tangent(sign),
                        normal,
                        length,
                        width,
                        rng.choice(colors),
                    )


def _ground_bush(mesh, rng, dims, amount, radiusf, heightf, mat):
    w, d, h = dims
    radius = max(w, d) * radiusf / 2
    clusters = max(3, amount // 13)
    per = max(3, amount // clusters)
    colors = (mat["leaf"], mat["leaf_dark"], mat["leaf_light"])
    for cluster in range(clusters):
        cx = rng.uniform(-w * 0.48, w * 0.48)
        cy = rng.uniform(-d * 0.48, d * 0.48)
        top = h * heightf * rng.uniform(0.72, 1.10)
        root = (cx, cy, 0.014)
        _line(mesh, (cx, cy, 0), (cx, cy, 0.023), 0.0058, mat["stem"], 5)
        for j in range(max(4, per // 3)):
            angle = rng.random() * TAU
            end = (
                cx + math.cos(angle) * radius * rng.uniform(0.35, 1),
                cy + math.sin(angle) * radius * rng.uniform(0.35, 1),
                top * rng.uniform(0.45, 1),
            )
            mid = (cx + (end[0] - cx) * 0.5, cy + (end[1] - cy) * 0.5, top * 0.55)
            _line(mesh, root, mid, 0.0045, mat["stem"], 4)
            _line(mesh, mid, end, 0.0035, mat["stem"], 4)
            u = _norm((end[0] - cx, end[1] - cy, 0.75))
            for t in (0.44, 0.72, 0.985):
                start, stop, fraction = (
                    (root, mid, t * 2) if t <= 0.5 else (mid, end, (t - 0.5) * 2)
                )
                attachment = tuple(a + (b - a) * fraction for a, b in zip(start, stop))
                for side in (-1, 1):
                    direction = _norm(
                        (
                            u[0] - 0.44 * u[1] * side,
                            u[1] + 0.44 * u[0] * side,
                            u[2] * 0.72,
                        )
                    )
                    normal = _norm((math.cos(angle), math.sin(angle), 0.5))
                    _rooted_leaf(
                        mesh,
                        attachment,
                        direction,
                        normal,
                        rng.uniform(0.12, 0.18),
                        rng.uniform(0.05, 0.085),
                        rng.choice(colors),
                    )


def _panel(mesh, x0, x1, y, z0, z1, material, thick=0.012):
    _box(mesh, ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, thick, z1 - z0), material)


def _cabinet(mesh, dims, mat, door=None, open_shelf=False):
    w, d, h = dims
    _box(mesh, (0, 0, h / 2), (w, d, h), mat["body"])
    if door is not None:
        _panel(mesh, -w * 0.43, w * 0.43, d / 2 + 0.008, 0.08, h * 0.91, door, 0.018)
        _line(
            mesh,
            (w * 0.32, d / 2 + 0.025, h * 0.46),
            (w * 0.32, d / 2 + 0.025, h * 0.74),
            0.012,
            mat["metal"],
            6,
        )
    if open_shelf:
        _box(mesh, (0, d / 2 + 0.01, h * 0.62), (w * 0.83, 0.035, 0.045), mat["light"])
        _box(mesh, (0, d / 2 + 0.01, h * 0.38), (w * 0.83, 0.035, 0.045), mat["light"])
        _box(
            mesh, (0, d / 2 - 0.012, h * 0.50), (0.035, d * 0.72, h * 0.30), mat["body"]
        )
    _box(mesh, (0, 0, 0.045), (w * 1.04, d * 1.04, 0.09), mat["dark"])


def _shelf(mesh, dims, mat, openings=3):
    w, d, h = dims
    _box(mesh, (-w / 2 + 0.04, 0, h / 2), (0.08, d, h), mat["wood"])
    _box(mesh, (w / 2 - 0.04, 0, h / 2), (0.08, d, h), mat["wood"])
    _box(mesh, (0, 0, h - 0.035), (w - 0.08, d, 0.07), mat["wood_light"])
    _box(mesh, (0, 0, 0.04), (w - 0.08, d, 0.08), mat["wood"])
    for j in range(1, openings):
        z = h * j / openings
        _box(mesh, (0, 0, z), (w - 0.08, d, 0.045), mat["wood_light"])


def _barrel(mesh, center, radius, height, mat, open_top=False, sides=16):
    x, y, z = center
    mesh.frustum(x, y, z, radius * 0.94, radius, height * 0.80, mat["body"], sides)
    mesh.frustum(
        x,
        y,
        z + height * 0.78,
        radius,
        radius * 0.96,
        height * 0.22,
        mat["body"],
        sides,
    )
    mesh.torus(x, y, z + height * 0.80, radius * 0.99, 0.018, mat["metal"], sides, 6)
    if not open_top:
        mesh.frustum(
            x,
            y,
            z + height * 0.96,
            radius * 0.94,
            radius * 0.94,
            0.02,
            mat["top"],
            sides,
        )


def _sign(mesh, center, width, height, y, mat, border=None, face_material=None):
    cx, cz = center
    r = width * 0.12
    outline = [
        (-width * 0.32, -height / 2),
        (width * 0.32, -height / 2),
        (width / 2, -height * 0.28),
        (width / 2, height * 0.28),
        (width * 0.32, height / 2),
        (-width * 0.32, height / 2),
        (-width / 2, height * 0.28),
        (-width / 2, -height * 0.28),
    ]
    front = [(cx + x, y, cz + z) for x, z in outline]
    back = [(x, y - 0.035, z) for x, y, z in front]
    uv = [(0.5 - (x / width), (0.5 + z / height)) for x, z in outline]
    _face(mesh, front, face_material or mat["red"], (0, 1, 0), uv)
    _face(mesh, back, mat["dark"], (0, -1, 0))
    for i in range(8):
        j = (i + 1) % 8
        edge = _norm((outline[i][0] + outline[j][0], 0, outline[i][1] + outline[j][1]))
        _face(
            mesh, [front[i], front[j], back[j], back[i]], border or mat["light"], edge
        )


def _concrete_barrier(mesh, body):
    rings = [
        [
            (x, y, z)
            for x, y in (
                (-0.506, -width),
                (0.506, -width),
                (0.506, width),
                (-0.506, width),
            )
        ]
        for z, width in (
            (0, 0.229),
            (0.051, 0.229),
            (0.103, 0.138),
            (0.175, 0.085),
            (0.446, 0.070),
            (0.469, 0.061),
        )
    ]
    mesh.face(rings[0][::-1], body)
    mesh.face(rings[-1], body)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face((lower[i], lower[j], upper[j], upper[i]), body)


def _vine_pole(mesh, height, material, trim):
    sides = 14

    def ring(z, radius):
        return [
            (radius * math.cos(i * TAU / sides), radius * math.sin(i * TAU / sides), z)
            for i in range(sides)
        ]

    bottom = ring(0, 0.066)
    outer = ring(height, 0.061)
    inner = ring(height, 0.044)
    recess = ring(height - 0.062, 0.044)
    mesh.face(bottom[::-1], material)
    mesh.face(recess, trim)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face((bottom[i], bottom[j], outer[j], outer[i]), material)
        mesh.face((outer[i], outer[j], inner[j], inner[i]), material)
        mesh.face((inner[i], inner[j], recess[j], recess[i]), trim)
    mesh.frustum(0, 0, 0, 0.084, 0.077, 0.096, material, 12)


def _leafy_object(mesh, idx, dims, mat, rng):
    w, d, h = dims
    body = mat["body"]
    light = mat["light"]
    wood = mat["wood"]

    def box(c, s, m=body):
        _box(mesh, c, s, m)

    def line(a, b, r=0.01, m=None):
        _line(mesh, a, b, r, m or mat["metal"], 8)

    if idx == 0:
        _cabinet(mesh, dims, mat, door=light)
        box((w * 0.50, d * 0.12, h * 0.56), (w * 0.08, d * 0.44, h * 0.72), light)
    elif idx == 1:
        _cabinet(mesh, dims, mat, door=light)
        _panel(
            mesh,
            -w * 0.42,
            w * 0.42,
            d / 2 + 0.025,
            h * 0.51,
            h * 0.54,
            mat["metal"],
            0.014,
        )
        line(
            (0.03, d / 2 + 0.035, 0.42), (0.03, d / 2 + 0.035, 0.95), 0.012, mat["dark"]
        )
    elif idx == 2:
        _cabinet(mesh, dims, mat, door=mat["dark"])
        _panel(
            mesh,
            -w * 0.39,
            w * 0.35,
            d / 2 + 0.028,
            h * 0.18,
            h * 0.85,
            mat["dark"],
            0.016,
        )
        for k in range(12):
            z = 0.20 + k * 0.052
            line(
                (w * 0.15, d / 2 + 0.027, z),
                (w * 0.35, d / 2 + 0.027, z),
                0.007,
                mat["light"],
            )
        box((0, d / 2 + 0.022, 0.16), (w * 0.75, 0.045, 0.08), mat["metal"])
    elif idx == 3:
        _shelf(mesh, dims, mat, 3)
        box((0, d / 2 + 0.025, h * 0.66), (w * 0.44, 0.16, 0.17), wood)
        box((-0.08, d / 2 + 0.035, h * 0.37), (w * 0.34, 0.14, 0.14), mat["wood_light"])
    elif idx == 4:
        _cabinet(mesh, dims, mat, door=wood)
        for z in (0.12, h * 0.4, h * 0.72):
            line(
                (-w * 0.40, d / 2 + 0.019, z),
                (w * 0.40, d / 2 + 0.019, z),
                0.006,
                mat["dark"],
            )
    elif idx == 5:
        box((0, 0, h * 0.52), (w * 0.70, d * 0.56, h * 0.48), mat["dark"])
        box((0, 0, h * 0.76), (w * 0.72, d * 0.62, h * 0.32), mat["metal"])
        box((0, d * 0.282, h * 0.49), (w * 0.62, 0.04, 0.07), mat["light"])
        for x in (-w * 0.327, w * 0.327):
            line((x, 0, 0.025), (x, 0, h * 0.5), 0.025, mat["metal"])
            box((x, 0, 0.03), (0.09, 0.12, 0.06), mat["dark"])
            box((x * 1.20, -d * 0.325, h * 0.63), (0.22, d * 0.32, 0.045), wood)
        for x in (-0.22, -0.11, 0, 0.11, 0.22):
            line((x, d * 0.283, h * 0.52), (x, d * 0.283, h * 0.60), 0.014, mat["dark"])
    elif idx == 6:
        # Armchair: seat, cushion, arms, tall back and four feet stay distinct.
        box((0, -d * 0.04, h * 0.42), (w * 0.81, d * 0.62, h * 0.16), mat["light"])
        box((0, -d * 0.28, h * 0.67), (w * 0.76, d * 0.18, h * 0.46), mat["light"])
        box(
            (-w * 0.40, d * 0.07, h * 0.48),
            (w * 0.16, d * 0.58, h * 0.32),
            mat["light"],
        )
        box(
            (w * 0.40, d * 0.07, h * 0.48), (w * 0.16, d * 0.58, h * 0.32), mat["light"]
        )
        box((0, d * 0.13, h * 0.50), (w * 0.48, d * 0.20, h * 0.12), mat["wood_light"])
        for x in (-w * 0.34, w * 0.34):
            for y in (-d * 0.26, d * 0.26):
                box((x, y, 0.029), (0.075, 0.077, 0.059), wood)
                line((x, y, 0.036), (x * 0.92, y * 0.92, h * 0.39), 0.025, wood)
    elif idx == 7:
        _barrel(mesh, (0, 0, 0), min(w, d) * 0.43, h * 0.86, mat, True, 18)
        for j in range(6):
            x = rng.uniform(-w * 0.28, w * 0.28)
            y = rng.uniform(-d * 0.28, d * 0.28)
            box(
                (x, y, h * 0.875),
                (
                    rng.uniform(0.12, 0.23),
                    rng.uniform(0.10, 0.20),
                    rng.uniform(0.10, 0.20),
                ),
                rng.choice((wood, mat["light"], mat["dark"])),
            )
    elif idx == 8:
        _cabinet(mesh, dims, mat, door=mat["dark"])
        _panel(
            mesh,
            -w * 0.40,
            w * 0.40,
            d / 2 + 0.035,
            h * 0.42,
            h * 0.83,
            mat["light"],
            0.012,
        )
        _panel(
            mesh,
            -w * 0.42,
            w * 0.42,
            d / 2 + 0.012,
            h * 0.86,
            h * 0.98,
            mat["accent"],
            0.02,
        )
        for j in range(4):
            for k in range(3):
                box(
                    (w * 0.27 + j * 0.012, d / 2 + 0.020, h * (0.50 + k * 0.06)),
                    (0.018, 0.012, 0.022),
                    mat["light"],
                )
        for x in (-w * 0.42, w * 0.42):
            line((x, -d * 0.38, 0.08), (x, -d * 0.38, h * 0.90), 0.018, mat["dark"])
    elif idx == 9:
        _cabinet(mesh, dims, mat, door=mat["accent"])
        _panel(
            mesh,
            -w * 0.34,
            w * 0.34,
            d / 2 + 0.03,
            h * 0.26,
            h * 0.73,
            mat["red"],
            0.01,
        )
        _panel(
            mesh,
            -w * 0.43,
            w * 0.43,
            d / 2 + 0.013,
            h * 0.82,
            h * 0.95,
            mat["dark"],
            0.015,
        )
        for k in range(4):
            box(
                (w * 0.44, d / 2 + 0.03, h * (0.30 + k * 0.12)),
                (0.035, 0.04, 0.055),
                mat["red"],
            )
    elif idx == 10:
        box((-0.12, 0, 0.26), (0.40, 0.48, 0.48), light)
        box((-0.12, d * 0.26, 0.28), (0.27, 0.04, 0.32), mat["dark"])
        for j in range(16):
            x = rng.uniform(-w * 0.46, w * 0.46)
            y = rng.uniform(-d * 0.45, d * 0.45)
            size = (
                rng.uniform(0.10, 0.24),
                rng.uniform(0.10, 0.22),
                rng.uniform(0.08, 0.20),
            )
            box(
                (x, y, size[2] * 0.5),
                size,
                rng.choice((mat["dark"], wood, mat["metal"], mat["light"])),
            )
    elif idx in (11, 12, 19, 20):
        _concrete_barrier(mesh, mat["light"])
    elif idx in (13, 14):
        # Portable toilet casing with rounded roof, door and vent, on four feet.
        box((0, 0, h * 0.48), (w * 0.90, d * 0.84, h * 0.78), mat["blue"])
        mesh.ellipsoid(0, 0, h * 0.86, w * 0.45, d * 0.42, h * 0.09, mat["blue"], 12, 5)
        _panel(
            mesh, -w * 0.32, w * 0.32, d * 0.43, h * 0.12, h * 0.84, mat["dark"], 0.018
        )
        line(
            (w * 0.23, d * 0.46, h * 0.48),
            (w * 0.23, d * 0.46, h * 0.72),
            0.012,
            mat["light"],
        )
        for x in (-w * 0.36, w * 0.36):
            for y in (-d * 0.34, d * 0.34):
                box((x, y, 0.055), (0.09, 0.09, 0.11), mat["blue"])
    elif idx == 15:
        line((0, 0, 0), (0, 0, h * 0.82), 0.018, mat["metal"])
        _sign(
            mesh, (0, h * 0.83), 0.62, 0.52, 0.015, mat, face_material=mat.get("sign")
        )
    elif idx == 16:
        _cabinet(mesh, dims, mat, door=light)
        box((w * 0.25, d / 2 + 0.04, h * 0.66), (0.15, 0.10, 0.28), mat["accent"])
        box((-0.20, d * 0.12, h * 1.01), (0.28, 0.24, 0.10), mat["light"])
        _barrel(mesh, (w * 0.30, d * 0.32, h * 0.83), 0.07, 0.23, mat, False, 10)
    elif idx == 17:
        # Engine and handle frame on a two-shelf wooden trolley.
        _shelf(mesh, (w * 0.88, d * 0.75, h * 0.74), mat, 2)
        box((0, 0, h * 0.72), (w * 0.60, d * 0.52, h * 0.34), mat["red"])
        box((0, d * 0.27, h * 0.72), (w * 0.45, 0.03, h * 0.21), mat["dark"])
        mesh.ellipsoid(0, 0, h * 0.91, 0.07, 0.07, 0.04, mat["accent"], 10, 4)
        for x in (-w * 0.50, w * 0.50):
            line((x, -d * 0.40, 0), (x, -d * 0.40, h * 0.95), 0.018, mat["metal"])
        box((0, d * 0.02, h * 0.28), (w * 0.68, d * 0.58, 0.04), mat["light"])
    elif idx == 21:
        _box(mesh, (0, -0.02, h * 0.50), (w, 0.16, h), mat["light"])
        _panel(mesh, -w * 0.35, w * 0.35, 0.069, 0.04, h * 0.94, mat["wood"], 0.025)
        _panel(
            mesh, -w * 0.20, w * 0.20, 0.081, h * 0.50, h * 0.82, mat["metal"], 0.014
        )
        line(
            (w * 0.25, 0.092, h * 0.43),
            (w * 0.25, 0.092, h * 0.60),
            0.012,
            mat["metal"],
        )
        box((-0.23, 0, h + 0.012), (0.21, 0.18, 0.04), mat["accent"])
        for k in range(3):
            box(
                (0.12 + k * 0.045, 0, h + 0.017 + k * 0.001),
                (0.13, 0.14, 0.043),
                mat["wood_light"],
            )
    elif idx == 22:
        _cabinet(mesh, dims, mat, door=light)
        _panel(
            mesh,
            -w * 0.37,
            w * 0.37,
            d / 2 + 0.03,
            h * 0.10,
            h * 0.64,
            mat["light"],
            0.012,
        )
        box((0, 0, h + 0.08), (w * 0.84, d * 0.78, 0.16), mat["metal"])
        for x in (-w * 0.38, w * 0.38):
            for y in (-d * 0.35, d * 0.35):
                line((x, y, h + 0.02), (x, y, h + 0.24), 0.012, mat["metal"])
        box((0, 0, h + 0.24), (w * 0.80, d * 0.70, 0.018), mat["dark"])
    elif idx == 23:
        _cabinet(mesh, dims, mat, door=mat["light"])
        _barrel(mesh, (-w * 0.27, d * 0.12, h * 0.93), 0.08, 0.34, mat, False, 12)
        _barrel(
            mesh, (-w * 0.25, d * 0.12, h * 0.93 + 0.334), 0.045, 0.18, mat, False, 10
        )
        box((w * 0.34, -d * 0.12, h * 0.88), (0.34, 0.28, 0.44), mat["wood"])
        for x in (-w * 0.48, w * 0.48):
            for z in (0.30, 0.60, 0.90):
                line((x, d * 0.10, z), (x, d * 0.45, z), 0.012, mat["dark"])
    elif idx == 25:
        for x in (-0.19, 0.18):
            for y in (-d * 0.32, d * 0.32):
                line((x, y, 0), (x, y, 0.82), 0.014, mat["light"])
        box((0, 0, 0.10), (w * 0.72, d * 0.68, 0.045), mat["metal"])
        box((-0.17, 0, 0.55), (0.34, 0.44, 0.45), mat["wood"])
        box((0.16, 0.02, 0.56), (0.32, 0.40, 0.47), mat["wood_light"])
    elif idx == 26:
        box((0, 0, 0.12), (w * 0.86, d * 0.85, 0.24), mat["wood"])
        for j in range(28):
            x = rng.uniform(-w * 0.44, w * 0.44)
            y = rng.uniform(-d * 0.42, d * 0.42)
            size = (
                rng.uniform(0.13, 0.25),
                rng.uniform(0.11, 0.22),
                rng.uniform(0.15, 0.40),
            )
            _box(
                mesh,
                (x, y, 0.231 + size[2] * 0.5),
                size,
                rng.choice(
                    (mat["light"], mat["dark"], mat["accent"], mat["wood_light"])
                ),
            )
    elif idx == 27:
        _cabinet(mesh, dims, mat, door=mat["dark"])
        _panel(
            mesh,
            -w * 0.40,
            w * 0.40,
            d / 2 + 0.028,
            h * 0.14,
            h * 0.60,
            mat["dark"],
            0.02,
        )
        _panel(
            mesh,
            -w * 0.37,
            w * 0.37,
            d / 2 + 0.04,
            h * 0.64,
            h * 0.93,
            mat["accent"],
            0.02,
        )
        box((-0.16, 0, h * 1.02), (0.25, 0.24, 0.10), mat["blue"])
        mesh.ellipsoid(0.15, 0, h * 1.05, 0.055, 0.055, 0.11, mat["red"], 10, 5)
    elif idx == 28:
        # Freestanding arched surround assembled from two posts, head and inset panel.
        for x in (-w * 0.40, w * 0.40):
            _box(mesh, (x, 0, h * 0.39), (0.14, 0.30, h * 0.78), mat["light"])
        _box(mesh, (0, 0, h * 0.85), (w * 0.92, 0.32, 0.22), mat["metal"])
        _panel(mesh, -w * 0.27, w * 0.27, d * 0.18, 0.14, h * 0.75, mat["blue"], 0.024)
        for scale, color in ((1, mat["red"]), (0.84, mat["light"])):
            for x in (-w * 0.40 * scale, w * 0.40 * scale):
                line((x, d * 0.19, 0.20), (x, d * 0.19, h * 0.74), 0.022, color)
            line(
                (-w * 0.40 * scale, d * 0.19, h * 0.74),
                (w * 0.40 * scale, d * 0.19, h * 0.74),
                0.022,
                color,
            )
    elif idx in (29, 30, 31):
        top = h * 0.84
        box((0, 0, 0.05), (w * 0.92, d * 0.86, 0.10), mat["wood"])
        for x in (-w * 0.42, w * 0.42):
            for y in (-d * 0.40, d * 0.40):
                _line(mesh, (x, y, 0.10), (x, y, top), 0.014, mat["metal"], 6)
        for z in (0.12, top * 0.55, top):
            for y in (-d * 0.40, d * 0.40):
                _line(mesh, (-w * 0.42, y, z), (w * 0.42, y, z), 0.012, mat["dark"], 6)
            for x in (-w * 0.42, w * 0.42):
                _line(mesh, (x, -d * 0.40, z), (x, d * 0.40, z), 0.012, mat["dark"], 6)
        for side in (-1, 1):
            for k in range(1, 4):
                x = -w * 0.42 + k * w * 0.21
                y = -d * 0.40 + k * d * 0.20
                _line(
                    mesh,
                    (x, side * d * 0.40, 0.12),
                    (x, side * d * 0.40, top),
                    0.008,
                    mat["metal"],
                    6,
                )
                _line(
                    mesh,
                    (side * w * 0.42, y, 0.12),
                    (side * w * 0.42, y, top),
                    0.008,
                    mat["metal"],
                    6,
                )
        rng2 = random.Random(idx * 3989 + 11)
        if idx in {30, 31}:
            # The tall wire basket is packed below the exposed stone cap.
            box((0, 0, (top + 0.09) * 0.5), (w * 0.822, d * 0.782, top - 0.09), mat["light"])
        for k in range({29: 24, 30: 44, 31: 35}[idx]):
            x = rng2.uniform(-w * 0.37, w * 0.37)
            y = rng2.uniform(-d * 0.35, d * 0.35)
            box(
                (x, y, top + rng2.uniform(0.015, 0.10)),
                (
                    rng2.uniform(0.12, 0.24),
                    rng2.uniform(0.11, 0.22),
                    rng2.uniform(0.08, 0.16),
                ),
                rng2.choice((mat["light"], mat["metal"], mat["wood_light"])),
            )
    elif idx == 32:
        _cabinet(mesh, dims, mat, door=light)
        box((0, d * 0.02, h + 0.035), (w * 0.88, d * 0.84, 0.07), mat["light"])
        _box(mesh, (0, d * 0.08, h + 0.095), (w * 0.57, d * 0.47, 0.055), mat["metal"])
        line(
            (w * 0.26, d * 0.19, h + 0.10),
            (w * 0.26, d * 0.19, h + 0.30),
            0.018,
            mat["metal"],
        )
        line(
            (w * 0.26, d * 0.19, h + 0.30),
            (w * 0.12, d * 0.19, h + 0.30),
            0.018,
            mat["metal"],
        )
    elif idx == 33:
        _box(mesh, (0, 0, 0.06), (w * 0.92, d * 0.80, 0.12), mat["wood"])
        for level, (z, scale) in enumerate(((0.24, 0.88), (0.64, 0.76), (1.04, 0.82))):
            box(
                (0, 0, z),
                (w * scale, d * 0.72, 0.40),
                mat["wood"] if level % 2 == 0 else mat["wood_light"],
            )
        for z in (0.44, 0.84, 1.24):
            for x in (-w * 0.22, w * 0.22):
                line(
                    (x, d * 0.365, z - 0.15),
                    (x, d * 0.365, z + 0.15),
                    0.009,
                    mat["dark"],
                )
    elif idx in (34, 35, 36, 37):
        width = w
        height = h * 0.70
        for level, y in enumerate((-0.12, 0.10)):
            _box(
                mesh,
                (0, y, height * 0.60),
                (width * 0.72, 0.055, 0.18),
                mat["accent"] if level == 0 else mat["light"],
            )
            for k in range(5):
                x = -width * 0.32 + k * width * 0.16
                line(
                    (x, y + 0.034, height * 0.52),
                    (x + width * 0.12, y + 0.034, height * 0.68),
                    0.006,
                    mat["dark"],
                )
        for side in (-1, 1):
            _box(
                mesh,
                (side * width * 0.39, 0, height * 0.42),
                (0.09, 0.42, height * 0.78),
                mat["metal"],
            )
            line(
                (side * width * 0.39, -0.18, 0.1),
                (side * width * 0.39, 0.18, height * 0.73),
                0.012,
                mat["dark"],
            )
            mesh.ellipsoid(
                side * width * 0.39,
                0,
                height * 0.831,
                0.035,
                0.035,
                0.035,
                mat["accent"],
                8,
                4,
            )
        for x in (-width * 0.42, width * 0.42):
            _box(mesh, (x, 0, 0.05), (0.20, 0.52, 0.10), mat["dark"])
    elif idx == 38:
        for z in (0.04, 0.18):
            _box(mesh, (0, 0, z), (w * 0.96, d * 0.84, 0.08), mat["wood"])
        for x in (-w * 0.35, w * 0.35):
            for y in (-d * 0.32, d * 0.32):
                _box(mesh, (x, y, 0.077), (0.10, 0.10, 0.18), mat["wood_light"])
        for level in range(4):
            z = 0.279 + level * 0.137
            for k in range(3):
                box(
                    (-0.28 + k * 0.28, 0, z),
                    (0.27, 0.25, 0.14),
                    mat["light"] if (k + level) % 2 else mat["metal"],
                )
    elif idx == 39:
        for level in range(3):
            for k in range(3 - level):
                x = (k - (2 - level) / 2) * 0.28
                box((x, 0, 0.21 + level * 0.22), (0.30, 0.32, 0.22), mat["light"])
                box((x, d * 0.19, 0.26 + level * 0.22), (0.16, 0.02, 0.11), mat["dark"])
        _box(mesh, (0, 0, 0.05), (w * 0.96, d * 0.82, 0.10), mat["wood"])
    elif idx == 40:
        for z, wf in ((0.18, 0.82), (0.537, 0.72), (0.894, 0.78)):
            box((0, 0, z), (w * wf, d * 0.70, 0.36), mat["wood"])
        for k in range(4):
            line(
                (-w * 0.38, d * 0.353, 0.12 + k * 0.26),
                (w * 0.38, d * 0.353, 0.12 + k * 0.26),
                0.006,
                mat["wood_light"],
            )
    elif idx == 41:
        _cabinet(mesh, dims, mat, door=mat["red"], open_shelf=True)
        box((0, 0, h * 0.95), (w * 1.04, d * 0.82, 0.12), mat["red"])
        for k in range(4):
            box(
                (-0.24 + k * 0.16, d / 2 + 0.026, h * 0.25),
                (0.06, 0.03, 0.055),
                mat["accent"],
            )
    elif idx == 42:
        _cabinet(mesh, dims, mat, door=wood)
        box((0, 0, h * 0.90), (w * 0.92, d * 0.76, 0.14), mat["light"])
        _panel(
            mesh,
            -w * 0.35,
            w * 0.35,
            d / 2 + 0.03,
            h * 0.70,
            h * 0.91,
            mat["metal"],
            0.016,
        )
        box((0, d / 2 + 0.05, h * 0.63), (w * 0.72, 0.04, 0.05), mat["accent"])
    elif idx == 44:
        _box(mesh, (0, 0, h * 0.39), (w * 0.92, d * 0.84, h * 0.78), mat["metal"])
        _box(mesh, (0, d * 0.44, h * 0.12), (w * 0.90, 0.07, 0.22), mat["light"])
        for x in (-w * 0.31, 0, w * 0.31):
            box((x, d * 0.426, h * 0.48), (0.14, 0.042, 0.30), mat["dark"])
        _panel(mesh, -0.27, 0.27, d * 0.48, h * 0.08, h * 0.25, mat["red"], 0.018)
        box((0, -d * 0.25, h * 0.84), (w * 0.76, d * 0.34, 0.25), mat["light"])
    elif idx == 45:
        _cabinet(mesh, dims, mat, door=mat["blue"])
        _panel(
            mesh,
            -w * 0.40,
            w * 0.40,
            d / 2 + 0.03,
            h * 0.17,
            h * 0.79,
            mat["accent"],
            0.015,
        )
        for z, color in (
            (0.25, mat["red"]),
            (0.55, mat["wood_light"]),
            (0.83, mat["accent"]),
        ):
            _box(mesh, (w * 0.51, 0, z), (w * 0.08, d * 0.76, 0.18), color)
        box((-0.15, 0, h * 1.03), (0.24, 0.22, 0.10), mat["wood"])
        mesh.torus(0.22, -0.08, h + 0.026, 0.13, 0.035, mat["dark"], 12, 6)
    elif idx == 47:
        _cabinet(mesh, dims, mat, door=light)
        mesh.ellipsoid(0, 0, h * 0.96, w * 0.42, d * 0.40, 0.16, mat["light"], 12, 5)
        mesh.ellipsoid(w * 0.52, 0, h * 0.62, 0.07, 0.25, 0.22, mat["metal"], 10, 5)
        line((w * 0.56, 0, 0), (w * 0.56, 0, h * 0.86), 0.025, wood)
    elif idx in (48, 49, 50, 51):
        # Each facing keeps its observed wall planes and open underside.
        if idx in (48, 51):
            _box(
                mesh,
                (0, d * 0.34, h * 0.39),
                (w * 0.90, d * 0.08, h * 0.78),
                mat["blue"],
            )
            _box(
                mesh,
                (-w * 0.42, 0, h * 0.39),
                (w * 0.08, d * 0.76, h * 0.78),
                mat["blue"],
            )
            _box(
                mesh,
                (w * 0.42, 0, h * 0.39),
                (w * 0.08, d * 0.76, h * 0.78),
                mat["blue"],
            )
        else:
            _box(
                mesh,
                (0, d * 0.40, h * 0.39),
                (w * 0.90, d * 0.08, h * 0.78),
                mat["blue"],
            )
            for x in (-w * 0.43, w * 0.43):
                line((x, -d * 0.42, 0), (x, -d * 0.42, h * 0.79), 0.025, mat["blue"])
        _box(mesh, (0, 0, h * 0.80), (w * 1.02, d * 1.02, 0.09), mat["dark"])
        for k in range(6):
            x = -w * 0.44 + k * w * 0.176
            line(
                (x, -d * 0.50, h * 0.80 + 0.039),
                (x, d * 0.50, h * 0.80 + 0.039),
                0.005,
                mat["dark"],
            )
    elif idx in (52, 53, 54, 55):
        _box(mesh, (0, 0, h * 0.45), (w * 0.94, d * 0.86, h * 0.90), mat["wood"])
        for z in (0.15, 0.38, 0.61, 0.84, 1.07):
            box((0, d * 0.44, z), (w * 0.88, 0.035, 0.04), mat["wood_light"])
        for x in (-w * 0.44, w * 0.44):
            box((x, d * 0.44, h * 0.50), (0.06, 0.04, h * 0.92), mat["red"])
        _box(mesh, (0, 0, h * 0.99), (w * 0.98, d * 0.92, 0.16), mat["dark"])
        for k in range(7):
            x = -w * 0.42 + k * w * 0.14
            line(
                (x, -d * 0.45, h * 1.055), (x, d * 0.45, h * 1.055), 0.014, mat["metal"]
            )
    elif idx in (56, 57):
        _vine_pole(mesh, h, mat["metal"] if idx == 56 else mat["dark"], mat["dark"])
    elif idx == 60:
        _cabinet(mesh, dims, mat, door=mat["metal"])
        _panel(
            mesh,
            -w * 0.40,
            w * 0.40,
            d / 2 + 0.03,
            h * 0.20,
            h * 0.70,
            mat["blue"],
            0.02,
        )
        box((0, 0, h * 1.02), (w * 0.86, d * 0.78, 0.08), mat["light"])
        box((0.08, 0, h * 1.02 + 0.155), (0.40, 0.38, 0.25), mat["wood"])
        box((0.08, 0, h * 1.02 + 0.366), (0.30, 0.32, 0.18), mat["red"])
    elif idx == 61:
        _cabinet(mesh, dims, mat, door=mat["light"])
        _panel(
            mesh,
            -w * 0.40,
            w * 0.40,
            d / 2 + 0.04,
            h * 0.40,
            h * 0.86,
            mat["dark"],
            0.02,
        )
        _panel(
            mesh,
            -w * 0.37,
            w * 0.37,
            d / 2 + 0.055,
            h * 0.44,
            h * 0.80,
            mat["accent"],
            0.008,
        )
        box((0, 0, h * 1.02), (w * 0.96, d * 0.80, 0.09), mat["light"])
        box((-0.22, 0, h * 1.02 + 0.135), (0.32, 0.25, 0.20), mat["metal"])
    elif idx == 62:
        _cabinet(mesh, dims, mat, door=mat["light"])
        for k in range(4):
            _panel(
                mesh,
                -w * 0.43 + k * w * 0.25,
                -w * 0.34 + k * w * 0.25,
                d / 2 + 0.014,
                0.10,
                h * 0.87,
                mat["red"],
                0.018,
            )
        line(
            (-0.18, d / 2 + 0.018, 0.55),
            (-0.18, d / 2 + 0.018, 1.05),
            0.014,
            mat["metal"],
        )
        _sign(
            mesh,
            (-w * 0.52, h * 0.40),
            0.26,
            0.23,
            d / 2 + 0.028,
            mat,
            face_material=mat.get("sign"),
        )
        box((w * 0.52, -0.05, 0.25), (0.33, 0.30, 0.50), mat["wood"])
        mesh.ellipsoid(-0.18, 0.02, h * 1.03, 0.06, 0.06, 0.12, mat["accent"], 10, 5)
    elif idx == 63:
        _cabinet(mesh, dims, mat, door=mat["wood"])
        box((0, 0, h * 1.02), (w * 0.96, d * 0.86, 0.10), mat["wood_light"])
        mesh.ellipsoid(-0.22, 0, h * 1.16, 0.06, 0.06, 0.17, mat["accent"], 10, 5)
        box((0.17, -d * 0.20, h * 0.62), (0.05, 0.13, 0.40), mat["red"])
        _panel(
            mesh,
            w * 0.18,
            w * 0.47,
            -d / 2 - 0.003,
            h * 0.30,
            h * 0.62,
            mat["light"],
            0.012,
        )
    else:
        raise ValueError(f"no exact-ID geometry for {idx}")


def _rotate(mesh, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [(c * x - s * y, s * x + c * y, z) for x, y, z in points], material, uv
        )
    return out


def _fitted_pose(mesh, design):
    sx, sy, sz, dx, dy = design
    if design == (1, 1, 1, 0, 0):
        return
    points = [p for ps, _, _ in mesh.faces for p in ps]
    cx, cy = (
        (min(p[i] for p in points) + max(p[i] for p in points)) * 0.5 for i in range(2)
    )
    for i, (ps, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [
                (cx + (x - cx) * sx + dx, cy + (y - cy) * sy + dy, z * sz)
                for x, y, z in ps
            ],
            material,
            uv,
        )


def _source_paint(mesh, body_faces, image, values, images, name):
    key = PREFIX + "original_surface_" + name
    width, height = image.size
    left, top = values[4:6]
    src = list(image.getdata())
    if key not in images:
        visible = [
            (i % width, i // width) for i, pixel in enumerate(src) if pixel[3] >= 128
        ]
        if not visible:
            raise ValueError(f"No visible source colors for {name}")
        nearest = nearest_pixels(visible, width, height)
        paint = Image.new("RGBA", image.size)
        colors = []
        for i, pixel in enumerate(src):
            if pixel[3] < 128:
                x, y = nearest[i]
                pixel = src[y * width + x]
            exposure = max(0.80, max(pixel[:3]) / 255)
            colors.append(
                tuple(min(255, round(c / exposure)) for c in pixel[:3]) + (255,)
            )
        paint.putdata(colors)
        if int(name.rsplit("_", 1)[1]) not in {15, 18, 62}:
            paint = paint.resize(
                (max(1, width // 2), max(1, height // 2)), Image.Resampling.BOX
            )
        images[key] = paint
    for i, (ps, material, uv) in enumerate(mesh.faces):
        p, q, r = ps[:3]
        n = _cross(
            tuple(q[j] - p[j] for j in range(3)), tuple(r[j] - p[j] for j in range(3))
        )
        if n[0] + n[1] + 0.8164966 * n[2] <= 0:
            continue
        raw = [
            (64 + 64 * (x - y) - left, 224 + 32 * (x + y) - 78.383666 * z - top)
            for x, y, z in ps
        ]
        if i >= body_faces:
            u = min(width - 1, max(0, int(sum(p[0] for p in raw) / len(raw))))
            v = min(height - 1, max(0, int(sum(p[1] for p in raw) / len(raw))))
            red, green, blue, alpha = src[v * width + u]
            if alpha < 180 or green <= red * 1.10 or green < blue * 1.16 or green < 25:
                continue
        coordinates = [
            (
                min(1, max(0, (u - 0.5) / max(1, width - 1))),
                min(1, max(0, (v - 0.5) / max(1, height - 1))),
            )
            for u, v in raw
        ]
        mesh.faces[i] = ps, key, coordinates


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    idx = int(name.rsplit("_", 1)[1])
    expected = dict(
        SOURCE_PROPERTIES, **SOURCE_PROPERTY_VARIANTS[SOURCE_PROPERTY_INDEX[idx]]
    )
    properties = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if properties != expected:
        raise ValueError(f"Audited overgrown properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact source is required for {name}")
    for packed, crop in ((values, image), source_art[name]):
        if (
            tuple(packed) != SOURCE_VALUES[idx]
            or crop.mode != "RGBA"
            or crop.size != tuple(packed[2:4])
            or sha256(crop.tobytes()).hexdigest() != SOURCE_RGBA[idx]
        ):
            raise ValueError(f"Audited overgrown artwork changed: {name}")
    mats = _materials(name, image, images)
    if idx in {15, 62}:
        sign_key = PREFIX + str(idx) + "_stop_sign"
        if sign_key not in images:
            sign_image = images[mats["red"]].resize((64, 64), Image.Resampling.NEAREST)
            draw = ImageDraw.Draw(sign_image)
            try:
                font = ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17
                )
            except OSError:
                font = ImageFont.load_default()
            bounds = draw.textbbox((0, 0), "STOP", font=font, stroke_width=0)
            draw.text(
                (
                    (64 - (bounds[2] - bounds[0])) / 2,
                    -bounds[1] + (64 - (bounds[3] - bounds[1])) / 2,
                ),
                "STOP",
                font=font,
                fill=(245, 238, 222, 255),
            )
            images[sign_key] = sign_image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        mats["sign"] = sign_key
    mats["body"] = (
        mats["light"]
        if idx in {0, 1, 16, 22, 23, 32, 46, 47, 59, 61, 62}
        else mats["wood"]
        if idx in {3, 4, 21, 24, 25, 33, 40, 42, 52, 53, 54, 55, 58, 63}
        else mats["metal"]
    )
    mats["top"] = mats["dark"]
    dims = (1.012, 0.458, 0.469) if idx in {11, 12, 19, 20} else SIZES[idx]
    mesh = Mesh()
    rng = random.Random(idx * 1877 + 991)
    if idx in SHARED_BASES:
        number = SHARED_BASES[idx]
        base_name = f"DylansJunkstacks01_{number}"
        if not source_art or base_name not in source_art:
            raise ValueError(f"Missing inspected underlying junk pile {base_name}")
        base_values, base_art = source_art[base_name]
        if (
            tuple(base_values) != junk.SOURCE_VALUES[number]
            or base_art.mode != "RGBA"
            or base_art.size != tuple(base_values[2:4])
            or sha256(base_art.tobytes()).hexdigest() != junk.SOURCE_RGBA[number]
        ):
            raise ValueError(f"Underlying junk pile artwork changed: {base_name}")
        mesh, _ = junk._scene_geometry(
            base_name,
            {"CustomName": "Junkpile", "IsMoveAble": ""},
            base_values,
            base_art,
            images,
        )
        points = [p for ps, _, _ in mesh.faces for p in ps]
        lo = tuple(min(p[i] for p in points) for i in range(3))
        hi = tuple(max(p[i] for p in points) for i in range(3))
        dims = (hi[0] - lo[0], hi[1] - lo[1], hi[2])
        mesh = mesh.transformed(dx=-(lo[0] + hi[0]) * 0.5, dy=-(lo[1] + hi[1]) * 0.5)
    else:
        _leafy_object(mesh, idx, dims, mats, rng)
    body_faces = len(mesh.faces)
    body = tuple(
        (points[0], points[i], points[i + 1])
        for points, _, _ in mesh.faces
        for i in range(1, len(points) - 1)
    )
    density = 0.89 if idx in {18, 30, 60} else 1.0
    for patch in VEGETATION[idx]:
        if patch[0] == "ground":
            _, count, radius, height = patch
            _ground_bush(mesh, rng, dims, round(count * density), radius, height, mats)
        else:
            face, count, z0, z1, span = patch
            _vine_patch(
                mesh,
                rng,
                dims,
                face,
                round(count * density),
                z0,
                z1,
                span,
                mats,
                1.55 if idx in {29, 30, 31} else 1.0,
                body,
            )
    # Preserve the explicit barrier and side-view directions from each source record.
    turns = {
        13: 0,
        14: 270,
        34: 0,
        35: 270,
        36: 0,
        37: 270,
        48: 0,
        49: 270,
        50: 90,
        51: 180,
        52: 0,
        53: 90,
        54: 270,
        55: 180,
    }
    if idx in {11, 12, 19, 20}:
        turns[idx] = 0 if "HoppableN" in properties else 270
    mesh = _rotate(mesh, turns.get(idx, 0))
    _fitted_pose(mesh, SILHOUETTE_FITS[idx])
    _source_paint(mesh, body_faces, image, values, images, name)
    if min(p[2] for ps, _, _ in mesh.faces for p in ps) < -1e-7:
        raise ValueError(f"Geometry extends below floor: {name}")
    return (
        mesh,
        f"Overgrown object {idx} with grounded original geometry and source-painted finishes.",
    )
