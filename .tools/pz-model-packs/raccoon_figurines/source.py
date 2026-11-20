"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_bar_112": (
        (962, 837, 44, 146, 43, 98, 128, 256),
        "2e54035b2daf2a2dff744cc001fb5a154606e7633ea1c500d8e2549ba46d36e1",
        "235a25dea4e621d3cd50b308272c2b290bd7d345c15466088c6ef1f94b6380ae",
    ),
    "shisan_bar_113": (
        (506, 0, 113, 149, 12, 97, 128, 256),
        "9651e8c1e342ec8d8c3b31aa6eabf4b05ed6b096fc37cef1e83c09b370de301e",
        "45a175a561cef51f8975d9465f12e00e697968e77a86b0e78eb8afee8dafbaa3",
    ),
    "shisan_bar_114": (
        (586, 404, 95, 146, 33, 99, 128, 256),
        "44ad1e3cd62b879586f7ae6db670b5a01f75a588fca231f2e27bb04591e4e530",
        "302689cd403f6269c476aaecc5e4b0c89086461380ca75d8d7ef18c2b720061a",
    ),
    "shisan_bar_115": (
        (683, 404, 90, 138, 30, 100, 128, 256),
        "a714a4701b37456bce63a63e96556570c4dc36c0e5c40b0884258147e6ced4e6",
        "6ebd368e06382d4dc34793e1cb94505c4644c39c57ba43f1728f586a6e1c76f3",
    ),
    "shisan_bar_116": (
        (845, 305, 107, 144, 21, 99, 128, 256),
        "848bda6dfe23be3474a989ed77a186f2baa98c3f1e5f9727b1e71fac2c302178",
        "13fab0b532ad9a46d1e9b7cd9ce38c005c261a1f4279ac4c24504e27a2236409",
    ),
    "shisan_furniture_5_32": (
        (465, 633, 77, 164, 0, 92, 128, 256),
        "605eb0f49c5ee9d56453b064f82083f9707ed61a31a9a0190f75d3732d2ec1f0",
        "42213c721a4bf9f73c6d0a25ac0049ff4943fe17b8ea213bf5d76ab560a1ba43",
    ),
    "shisan_furniture_5_33": (
        (632, 588, 73, 164, 55, 92, 128, 256),
        "a33ef9571ebc6ce28a14a1355b7c1abd21aab6ab536839b66f059a7d6d2f8084",
        "d94e41caf2682a703ca6a1c73fdf6fff6c28c8c00bb9603a5be1bb311bc28207",
    ),
    "shisan_furniture_5_34": (
        (707, 588, 70, 154, 49, 74, 128, 256),
        "77567a5fc7bfbf127638fbde2880d6e9eb49276802a9c714adb74826f1dd3a5e",
        "8f3b4bb7586df75d774fb21d13aeb952c3ab7ea2245c1c57917ad3967a98ecc5",
    ),
    "shisan_furniture_5_35": (
        (756, 842, 65, 158, 8, 73, 128, 256),
        "d931751aa755a0141dfe06b86009605e33b4c37f678d9373b770023437b5c543",
        "6a44c6afa86885937ec83878dfe91affa8e32a1a613d2903138604a833c71966",
    ),
    "shisan_furniture_5_40": (
        (779, 514, 70, 153, 0, 103, 128, 256),
        "04fcb6c3f6c5e4d90eae21e59a3557c98909ed3f5173052a50af001cf14b3747",
        "f37892466ca6a5f4c5a7ba090674e92304c2bf7513ed01c64c2666a83e73d90f",
    ),
    "shisan_furniture_5_41": (
        (544, 722, 71, 170, 57, 86, 128, 256),
        "1386d712bbceec09e7035114a805b2f57fd3097261a9bcbe2512a8561c0b795d",
        "62176540e2fa3510f5f245dbb9494bc77110150c2605f98e3794a7359de2ba92",
    ),
    "shisan_furniture_5_42": (
        (779, 669, 65, 171, 58, 56, 128, 256),
        "b6245aefc7b614a3fe5c2f7da3c6d89dbd018070ab3535ca0f6d60657a1fef6f",
        "34a1b22df3dc8e4e9e08cc9e74993ccc3055306124c2a1636e4245f1a5d96731",
    ),
    "shisan_furniture_5_43": (
        (688, 754, 66, 152, 5, 75, 128, 256),
        "240c935fe71cef1ef38f0654b7f1b7c9fa01531d9cd6ea6154a3809112b7340d",
        "ddd1d4dc9f6298d43bc7df32e06bebdece259980cebc98b14e0eabcc8ae264c3",
    ),
    "shisan_furniture_5_44": (
        (349, 785, 75, 154, 11, 97, 128, 256),
        "3dbd5687326a839354f7422f0a81b5f9cc77ebb9ed3be7729c6e48c23a176266",
        "78022d23813710a10bd8886610774f397dba94f9e86a4226b821c544f92dcb03",
    ),
    "shisan_furniture_5_45": (
        (851, 662, 65, 160, 50, 92, 128, 256),
        "0eea48e4256a5ff88faa66032504b7f7f55b982ac4ee7c6c9a616bf215999b6e",
        "ea959056d123f1490062c93c86e286b3c03c83a0bcc933e10d33c9419b875668",
    ),
    "shisan_furniture_5_46": (
        (783, 345, 76, 167, 42, 64, 128, 256),
        "1cea47e76d34e7dc6cf7ad96670542b89e93a0397591417870bf3de3683ead64",
        "7a0e919e2163fba282b5ebf77fa5ebeb4a3b1efa02e9d79911ae565a881bdc5e",
    ),
    "shisan_furniture_5_47": (
        (920, 556, 65, 167, 10, 65, 128, 256),
        "10b39d506b4d3e794c25ee0702d6a33c73a75ab734b3c67b6191da1c4207b571",
        "d92f86256bf15114ee034751d0479fb8a44fb162fdc97916dcd7110c7b109d61",
    ),
    "shisan_furniture_5_48": (
        (617, 754, 69, 160, 0, 96, 128, 256),
        "3aef00f934b2f345372b93ec4842130ac8932088581f1c9a172e898b9dc5f1fa",
        "4aa8bc49c108912a311239843b0e4aaf780cef5f2f7a2723ed5137f7c5695874",
    ),
    "shisan_furniture_5_49": (
        (426, 799, 72, 161, 56, 95, 128, 256),
        "97e63078554f47c7b6429e20b33078dd5a4be5979c0e95bbe0e1fd718b32df1f",
        "434146bdd03fb69c0d42887d5ae0fee31d535db35a88ce50d1112ade106817d4",
    ),
    "shisan_furniture_5_50": (
        (861, 398, 70, 156, 58, 71, 128, 256),
        "a3c84508ca390b7d4897273ea7fb3fccde76648ed544a0ffbf4af3ae5b3f60a8",
        "af6a828ee9d504980ab02f64fff3bc4e05287eca84c1ef28ec589d3cdf6eeb3c",
    ),
    "shisan_furniture_5_51": (
        (933, 398, 70, 151, 0, 75, 128, 256),
        "f2645a577b7f5230e5da5aaa708ed479918b5ac3092fba450bb89964d48e8ee8",
        "13c1af43b797b1ea2dd13a9c996803f3ace3d384607177041ba67cd66df52eed",
    ),
    "shisan_resident_48": (
        (883, 740, 54, 133, 30, 104, 128, 256),
        "321b11a4cea5802d072b35d098057ed80cab08f9d1284248c64f85e7c42c00e9",
        "183697cc27e30b57dd44ee65c184dd85467a274ecdcdd1cd560f9f5f1dca30cb",
    ),
    "shisan_resident_49": (
        (145, 845, 64, 114, 40, 123, 128, 256),
        "49ddf95c1d288b2c59d356d4904a10994420246272dc2578f7baa8d78a970bf0",
        "c1700850616257a0f1af64914e5928701ce3e8cfd846ab9a586adfe1416f20c0",
    ),
    "shisan_resident_50": (
        (509, 273, 105, 209, 14, 37, 128, 256),
        "b458e44f1cb15126d2d068f486e03f0f139307854187a7feac4e54e0955f05f3",
        "f48af874325d75e60885f4084dfe8d6b0883d99b9f8d8386d76fe3a601841cc3",
    ),
    "shisan_resident_51": (
        (831, 164, 90, 201, 11, 43, 128, 256),
        "117698a76761f91dc7d3f6bbe6ec643f8a6d03dad58a830b42713998c45e544a",
        "7b26a9f6bcf246deba4f051c89381999025c6032f805bce2a4c157f271660b5c",
    ),
    "shisan_resident_52": (
        (164, 688, 74, 155, 33, 95, 128, 256),
        "5d6a7fb46f616ad5b372f07c00dcea1551109b786bbc44440a43ae67c1a0ccde",
        "14e33901f269723e842d26568e9ee2d64c1e5ce4ae7fe67c25ed170eb2eaa1f6",
    ),
    "shisan_resident_53": (
        (308, 858, 56, 142, 41, 110, 128, 256),
        "5c9b83c47decbf913ce42a353bda960533ea969d05ad89c5823ae93c88454d72",
        "fb495e0d04a2a72b923fcf57636a02bc0ca93615d878b3d7840223e63facc950",
    ),
    "shisan_resident_54": (
        (324, 491, 74, 137, 41, 103, 128, 256),
        "e941626b940686fb4aaa3a24c03c236cf917d7849512b4ebb8a7be7d03d57f7a",
        "9c5b2a8bfd8e3b932e33125df5946e0e0cb9b71dd1670ae5a76b4c9a51c8aa9f",
    ),
    "shisan_resident_55": (
        (635, 220, 99, 216, 14, 31, 128, 256),
        "19d02f3c0c9afcadf388d05cb878071983039a1b1d9b0328b705e98efe4ecd8c",
        "04396cb768ee1cafc922e93f463268ea8d5a252aa23b4f5bcbcbdd73866d133b",
    ),
    "shisan_resident_56": (
        (809, 870, 45, 133, 63, 120, 128, 256),
        "1a6dd1281c0f46e263385a5bc9dd5c97bdf9d7eeb61cee6790609f7f1738b96a",
        "baeb06e369e86491d41e72bef4aa138ea880cd0ddad1851f4c15f70d9eb0b6c4",
    ),
    "shisan_resident_57": (
        (856, 875, 38, 131, 28, 96, 128, 256),
        "ba0c8ad12d538e59bb6710aba31a5d42d1583cd13baf0596d94848d99dfbd320",
        "2f8cf2e2bfc9e29fe5c783ade5e8965d1ddc8a248362c0ac47d042ea376836a3",
    ),
    "shisan_resident_58": (
        (595, 893, 40, 126, 42, 115, 128, 256),
        "d6bcb00851ebd9703e9d624366864e1f9828a77d6820ce4761d1c0f353902787",
        "28b9d033b98a7c0f75ccbdb44fa408afa53a9534ebd80d50168892cfbe426111",
    ),
    "shisan_resident_59": (
        (164, 487, 80, 129, 19, 108, 128, 256),
        "02bd759d99a1c68b4ca1e13dedcfb5de35ff7b8998862e464f0d11680d00b24c",
        "135e1a47dc3af5f00893857277fa96c5043784a9e359c0f3d0065ae9f14f17ba",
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
