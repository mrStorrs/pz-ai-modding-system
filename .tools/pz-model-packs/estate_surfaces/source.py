"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_0": (
        (348, 524, 61, 180, 5, 23, 128, 256),
        "f07032ef1f8e04aa7ac2a1f88c198e8fdbd7c9dca476d482f9565bf0a352d62e",
        "b9880bb2887082bafb89b2bdfc8615d6fd583b1082faca780ad4498279c754b3",
    ),
    "robin_1": (
        (499, 513, 59, 179, 2, 25, 128, 256),
        "ec6db8081dce4643b8b74121a39a9b63edc39a461bc859e836b13d8068250627",
        "fa33ed1cda3a0aed5e064d17ae7571f617ad1c69b9b3752ba27e3d6429f8bc4d",
    ),
    "robin_10": (
        (801, 580, 54, 126, 2, 27, 128, 256),
        "83a6ffc65c81bff598ab54cbaec652f8205b7b5897cbe282841fc48fb4a0305a",
        "e41abf6eef464bd5540a5d8a7b861641756196c00acffc9801fcf41df81118cc",
    ),
    "robin_11": (
        (935, 469, 54, 126, 70, 27, 128, 256),
        "1bd6e8f28cafeef82e85f76346102591f6f91bd3cf50b687291f7144a15f52c9",
        "32df5c41f660b401730e88c5b10ee8f8afe8cb787c724a1bf3c65f6e54d8d047",
    ),
    "robin_12": (
        (282, 512, 64, 132, 60, 21, 128, 256),
        "f582ee0fb75164ddb1cc0205a69a88c45c4bbb04b0905da3db38f8d15aa04811",
        "ad25ed37ea6717f0ec63cb39e9c434144200eee891447846e9e5c34a2e664f4d",
    ),
    "robin_13": (
        (740, 708, 54, 126, 60, 21, 128, 256),
        "464e8ff3e7a68b3190268187ebf19698a712037d23952959c0816fc836c00214",
        "ddba56640a60bd7aab450d3e8937fff4a03ade202019ea5296e21fa10a57c71d",
    ),
    "robin_14": (
        (202, 763, 60, 69, 4, 34, 128, 256),
        "cb1b63c44af5a34a72e1616fe149b5fd7b15fc4eb3c8840cc0a5bbd482e7573a",
        "a938bfc7dc495526b46bbec71db08bbfe977a5e2532d8460d8d4255c4a73e174",
    ),
    "robin_15": (
        (62, 914, 60, 72, 62, 32, 128, 256),
        "4ebc36d3b83699fb12da1f5d473eeaf28f10e6df78bd377db10cc32d4f3a4817",
        "535a537feccfd423eaa80cee612a0e8ac881e1c8b9acdae98dc2ffd6b863216a",
    ),
    "robin_16": (
        (623, 772, 55, 104, 11, 31, 128, 256),
        "59d4922ed6556cbc33be35e0c5a507202feb1feaaad4ef1a7293968a3d0f5c61",
        "1c253ad4ddc37f2ec2de73bcbd6e019baf152161973256a400e77c7510ac2280",
    ),
    "robin_17": (
        (124, 914, 58, 107, 2, 34, 128, 256),
        "7d7e313936807796b41ac56fd4691b6508ca9178548209cded49ab0209efb518",
        "c5450b5ba44bec0ccb43fcc9d3450e4e7e4e08f9f2c0fdd27d0db6cbf2264d65",
    ),
    "robin_18": (
        (179, 651, 62, 108, 66, 33, 128, 256),
        "aa38bc853487f2e35a8e86c50ef45932158c782bf367c5d0bb3398990274b76f",
        "40b397f3d543785a58d6ccda1bd4fd606f29268caeda37caf63a0cfa4abea39d",
    ),
    "robin_19": (
        (875, 483, 56, 124, 60, 12, 128, 256),
        "fdf143c9657e995fafdc2d05e2e5af969e80bd9df4e617a3d0dafe6749f3e325",
        "9b45682abf33f9b7f3abefcf0bdde782e82e06073a40119968820f926926e467",
    ),
    "robin_2": (
        (562, 413, 59, 179, 65, 25, 128, 256),
        "6940a748086b51c97de20278d471c4eedf5409c69abb63cfac8d9148c835791e",
        "657b7291f5978f25bf520d84ca264bb0c7a3e63730e253ee03b406d73f12064b",
    ),
    "robin_20": (
        (857, 609, 51, 96, 8, 35, 128, 256),
        "2cd034e379bcf6f9ad589794f78e5f37278b919fd1b9fdc2777497fc857ba62e",
        "831b7b1e7efceb85b43704a6395c4ffc009713f09c245c0eeec5311dc2d3674e",
    ),
    "robin_21": (
        (622, 878, 51, 96, 67, 35, 128, 256),
        "dc1a2f1e8c369dd7f446fd87726f25c3561a6ec4e2b98b82679eac24124a9667",
        "b628706aacea6e479a4ab19bd3976de9bcc4de932b6c0f73cfb4608a6a9408fb",
    ),
    "robin_22": (
        (202, 834, 59, 99, 4, 29, 128, 256),
        "393d5e850152a72676fee13f0041221c447b2a0750c22dc38449ccf7b6781db3",
        "c8a40d1ab598b627d10122a5ad8afc6be91c7e3c82f95a283db39408f958286c",
    ),
    "robin_23": (
        (0, 906, 60, 99, 62, 28, 128, 256),
        "f7e5fdb6910930ac81286cfaffae9e608f9a8e3a68befd2ddb6002dfce608fa2",
        "1fd216a02542c79616eba979e812469041c804d13114bcb20f6dff6b81d3f236",
    ),
    "robin_24": (
        (876, 379, 57, 102, 5, 26, 128, 256),
        "0632a964f7eb2cfb6b7f5cb999f187712e21e3c811242e738f9494b2207f576e",
        "fbfe98b1dfd6b41484d3041fe34f1c6dbb936b10e766de22f8735804d31cb4b2",
    ),
    "robin_25": (
        (742, 507, 57, 103, 64, 26, 128, 256),
        "5cc41086500c551e1d3b4979ed786c42becd5b41ebb051028d8556f56b5d11c7",
        "39cc0eae68350ee8a92fef122de12d2e8a5f2d35880493e7ca6a3efb42fa4973",
    ),
    "robin_26": (
        (623, 675, 57, 95, 5, 31, 128, 256),
        "ed776e7af965e9a5f261e76ede1bf3c9e1e217a6b538cf495b2cbcb4ff37c3a0",
        "069b9a430ecbc1ba3525f515aa166288a9850f6bc2ce7b902ffbeaf3d5e2d87b",
    ),
    "robin_27": (
        (742, 612, 57, 94, 63, 32, 128, 256),
        "87afddaed18ef20917372e888a7dbfb68d554abea8be99fff3d720362782af3b",
        "477e390ba0b155dad0c1b29e2b45ed07b6b3b4a305f414cdc1558a66d77617ff",
    ),
    "robin_28": (
        (736, 836, 49, 97, 10, 24, 128, 256),
        "962cd08fb79f537c3b164b282f1c731dcea3e26e10a56cac90717fa21e308a95",
        "77645223f01c891c016a319d78f786679200d16edaa13bc9fca8520093d41490",
    ),
    "robin_29": (
        (675, 908, 49, 94, 68, 24, 128, 256),
        "39cbf034c2bd57f975381764d667016fec266b19ac7b0b3d9803df8031e37014",
        "9428e4af312e8cfdf7cd5df2a0c8abfece3a7976f17aaec2b3bc460333ddf2da",
    ),
    "robin_3": (
        (436, 401, 61, 180, 60, 23, 128, 256),
        "bde7b61cf1bbe367a75f4c26a282ef022c1613b78cc390859c4c28591c0e72b2",
        "fa13a465772dee979517ea9a73136cd797baee74a94eb8de585851f964b91de1",
    ),
    "robin_30": (
        (325, 873, 58, 113, 5, 25, 128, 256),
        "a9f4226d52523a9f46b91cabe122ca047cd557031f8a066758c25c059cf94f33",
        "82d42ce35a7c149ea567d9de086a433d8e47190ea43db614245651a647bb1f6b",
    ),
    "robin_31": (
        (385, 859, 57, 114, 63, 25, 128, 256),
        "27a961fabfa4cd7aab77b9f4d2cd8d526a85ba251c1b059284d3fdcc138d75fe",
        "108b647851d5e7bb592ed9dcb86259dbc597028ef076d5cd96b448bca1261300",
    ),
    "robin_32": (
        (623, 413, 58, 165, 5, 24, 128, 256),
        "81e42b02b76a87570b1538af7afdb2adb05bfe5421c6038412bc3d77311b59d0",
        "d760b50febb313216e2f329473cb032309b5b2e8576080ed3d9fabc77b934ea0",
    ),
    "robin_33": (
        (325, 706, 58, 165, 63, 24, 128, 256),
        "1d32aca3e517ec59ff9ad57885bbae7a4a3358cb174726516d10e4f53ed0f18a",
        "6c83baeb65320ff9e7babda292c4a88fc805123b98df9ce031bd7affdf7147c3",
    ),
    "robin_34": (
        (849, 708, 51, 94, 9, 26, 128, 256),
        "831079e499cabd643b10faffb6cd871bd13c90c86e034e1ec9fba7c989bbf97c",
        "9f9fbd7b2e0be1176a23226ad4b1363d351db754e68a2f9e4713c6a8123aef10",
    ),
    "robin_35": (
        (963, 597, 51, 94, 66, 26, 128, 256),
        "36bea8dfbec98d3e5b89cfbbfa6ce2d30d580eaf03c8096818f53309fde7dbcd",
        "47d186b8cabf613d0ead0799ccde3aa9145ff699af4fc20a273c1ee2c9320741",
    ),
    "robin_36": (
        (243, 651, 61, 110, 4, 19, 128, 256),
        "c21e9659d1f8c9258aed8a2d0d7f41315ee465e2d31c4e7c9a69923be00b16c3",
        "d7daf464161ffc2807a00e392ce46d6ce6d11c93687cd21adb04b15039cfd915",
    ),
    "robin_37": (
        (499, 401, 61, 110, 61, 19, 128, 256),
        "d2a8d14b726238e0ebbd6e7b83c31cfd7cf5b798edaadce234b8c13f5cdc8f42",
        "3cda89462deff73a4f0fc9e317a847c28c0dc2fe863899c6de814cfb45c47f33",
    ),
    "robin_38": (
        (564, 721, 57, 102, 4, 22, 128, 256),
        "d5d36600f97a7e90f8e21202cdc99c2a52bf7a94b8ce1f95ab3aa2e8aed33da9",
        "c74cd69fd780158acb610df78878399d74390e8850ddb3449ca6c3d111c42a30",
    ),
    "robin_39": (
        (816, 476, 57, 102, 65, 22, 128, 256),
        "54c674fc4ada8b103ffb2db6e9be0859a53dcb9c3d30c4bf4e9510bb0f77c7e4",
        "21c91d727eea87b9f0ddd22795cacd1b39767596cc8eb0b2d5935982ec65d13d",
    ),
    "robin_4": (
        (926, 150, 58, 125, 8, 14, 128, 256),
        "e1fafcd8b80f06ca795a61711e859f728348b1285e1acb6daa052b583a461ef6",
        "81aa22756772d4c42948aeb59fdc0a1e7365af36d0664b8107f311cf6d408403",
    ),
    "robin_40": (
        (683, 507, 57, 178, 9, 23, 128, 256),
        "b814cc75e39c9bec7ee88d8544ad5fd3fb020406eaa88df836a5d97fd50601b3",
        "544ede7e52968200517c6d63bcf161a3d074c0a776a0567147c4a945f1408f9b",
    ),
    "robin_41": (
        (505, 721, 57, 177, 2, 28, 128, 256),
        "1ec7ef4b4145abfe8b5fe2e96eaf10403af4271256048e2dcdd796bf436ecadf",
        "1a2909cf691e5531fcba965a14318fbe68337e5ad56128c5d3d26274d68d7a71",
    ),
    "robin_44": (
        (682, 687, 56, 91, 11, 51, 128, 256),
        "6d2d83b5270b7af85a77cab741cfaaabd8d057884135f79f12c3f0e8f876d03a",
        "9d0b3dce32055f3b0ba56004f045642fe3bf2d469cd0f6c463c2710748f4b57d",
    ),
    "robin_45": (
        (623, 580, 58, 93, 2, 54, 128, 256),
        "ea1bc8b5fcb4dfad2eb67c52cb2d84875dbe906ceeef197be7107c5cec471d7d",
        "afc8ab58b6272ef57b239c158e9e5a482513d4c889a2384f40a9dd5ad8a524c6",
    ),
    "robin_46": (
        (926, 277, 58, 93, 66, 54, 128, 256),
        "45b165117e74910bd017ac4c2192de3bd143d79bbbc79d2936d98441a6e76655",
        "c25dbcae7bb2374cbda38e717edd6071b18c29ea56d4041fdbc08aca08a637fa",
    ),
    "robin_47": (
        (564, 825, 56, 91, 59, 51, 128, 256),
        "0a145bc4cd1abcaadae7b6c2f153d7f0e3c71a23b032059e7360da688ccf3669",
        "d32e1d187a98ecc9e1ae49f39ce3362b32a18abcb3732d4f4bcc2a6cae2527af",
    ),
    "robin_48": (
        (411, 583, 59, 147, 7, 32, 128, 256),
        "827e9633fa38844a8352b4029fc86d848dc5a2bcdcd68a3f22272cd0cf4dc044",
        "922a17834a67ac8f20d834d6230ab8bfd585cf0f93b1ff4cf35442f066b61f4e",
    ),
    "robin_49": (
        (140, 761, 60, 148, 2, 35, 128, 256),
        "f50749831078df0046dc6de66c7ef82ca08273affd73b80cbe8d0bb7aab85349",
        "d2117ba27314c645bf002621735c59100c6c7352ebb89de4cb25246c17445b39",
    ),
    "robin_5": (
        (385, 732, 58, 125, 2, 18, 128, 256),
        "86f426e78f9f0ebe3135e9e06a9caa211b707ac79126aac894e05e8420d241d0",
        "aea2bc0185d87ed7ddd90fd8c6990afc72b4255c725eeac494299a8ed1aafd8c",
    ),
    "robin_50": (
        (927, 0, 60, 148, 64, 35, 128, 256),
        "bd1de906426226a32a8a6583b0fc79c57e14f8a548fff6c5f74ec9c071a9796d",
        "3e4f24bd1503b14deb7fcd417694502246c96adf97f21320bf579f776ec9e2ea",
    ),
    "robin_51": (
        (264, 763, 59, 147, 60, 32, 128, 256),
        "9eaa5009162b3e95e34b129aa1f88ec5686dccc98aa622bc95c5d4a748ba429d",
        "373c786b48ad83712aad2a9a710d8454d14619b1e6c51987fe04b3f5852b9f24",
    ),
    "robin_52": (
        (796, 708, 51, 96, 8, 35, 128, 256),
        "951572ae22efbc772c27117bdbcc00e12d888a4e6c73d2470d45914ae4b9d76a",
        "b37b3a7b0ff58883e96b53e8cccba0be2afadc5d791a2dfa35c92e0376012bb6",
    ),
    "robin_53": (
        (910, 609, 51, 96, 67, 35, 128, 256),
        "24b92a40a56e4567b55e36827d87eabec0db442903f59714ab7b037f449f9307",
        "e2220cdd642c39a1fee3bd1c709d1f262ee3df3a113643f4ab579a3fd7340aa8",
    ),
    "robin_54": (
        (503, 900, 52, 96, 7, 35, 128, 256),
        "69689c10dac69fea307b2c63ce8df2c805b16f5f2e99b84e169e956b91237ddb",
        "06ebc82a77eea463a223a7553119102d80a1844e6b48a2ad1ae6b39577d57c48",
    ),
    "robin_55": (
        (557, 918, 52, 96, 67, 35, 128, 256),
        "3c52fd86133b4561c60eb8eedd26964dbb3a1eaeba9c656331659562d5aa02e2",
        "64fc0789c579d11124c58e19eb10499ccfd6db7e5d2cb99bb52019eb16c2c019",
    ),
    "robin_56": (
        (444, 859, 57, 95, 9, 33, 128, 256),
        "b120df8e88b162194a951f5e3db9d6b65fd6380fe318e388c287eaf9443f0d38",
        "06703edf11fb1408c12b76a22b3f57756ea06a1af7170d392e208c08bdc5404f",
    ),
    "robin_57": (
        (263, 912, 58, 95, 2, 37, 128, 256),
        "bc85753988721fddcef9d6f27b0aaf4d68c8de8e8e0e69fdf2d2e051c8e811e1",
        "69defe7101f545785617abe510a82f50c9ea45ebc66f2f319c948c61b66f7a01",
    ),
    "robin_58": (
        (816, 379, 58, 95, 66, 37, 128, 256),
        "dbc39d3e855a646acb6ea6b3b628c5bb45e65f42d6e33f9fc131113ca6d6a53d",
        "9f20cad7499143719bda9e36ad29bd9e5e014d1dde9ba8cc0e4d38ce6c8dc537",
    ),
    "robin_59": (
        (935, 372, 57, 95, 60, 33, 128, 256),
        "9dcfe57c293aaa500d5f27d2f7f64852813f9d8d828f5bfcc3530bb19627d7a0",
        "0136f0bd150582e33db5ff7d7a97c60bb6c1a5713578124a64abdd79bdee831e",
    ),
    "robin_6": (
        (560, 594, 58, 125, 66, 18, 128, 256),
        "251afbc8344a5c66abf9843de3e5097e3a5e9a13fe2816e64f833e96fc0816de",
        "6ca01ba28b937122e869aa8560718aca86d8074ac7197f0e26ab8fcd16abc5d5",
    ),
    "robin_7": (
        (445, 732, 58, 125, 60, 14, 128, 256),
        "68bea5804b496dc883614cf7cbab7cc942b4aa28bd4fbdc86b75dd4c47cb8d5b",
        "183d6efeeeb575ae15ab1e81c3fb09ea07c41771a2cf52a0841a1c0073fe85dc",
    ),
    "robin_8": (
        (680, 780, 54, 126, 12, 21, 128, 256),
        "36bff66a4602e36e9ade6e2f8611df5b4aa6fae82286a781ea2bcba4e8e73499",
        "e569d77f1b5e9e9d2ab8da83a88e58246634221fb86b065b3e797ddd95a9e7e1",
    ),
    "robin_9": (
        (74, 780, 64, 132, 2, 21, 128, 256),
        "ebd456d65e26ad38ed6558852330628f24f3508d45ca5e49652d10ea7d3b7aa8",
        "94ee0d5397e816181f5e0457c375cba1a09cc232a16028d0ce3ce7e09df8bdbb",
    ),
    "robin_rugs01_0": (
        (780, 256, 111, 58, 15, 195, 128, 256),
        "935dafb92785cca7584ac6823ec2e0ee0c4c36ac2e53bea815a4a4d5e2b48176",
        "828c1e3513eab4616974d64404b6c442b560d6590e6782694a219317a542e2f3",
    ),
    "robin_rugs01_1": (
        (520, 400, 115, 58, 5, 192, 128, 256),
        "bde3c97446ef3357308e6f118e9aa87130381b9290df9c0cad98b9d0103e0b20",
        "828c1e3513eab4616974d64404b6c442b560d6590e6782694a219317a542e2f3",
    ),
    "robin_rugs01_10": (
        (749, 450, 107, 55, 17, 194, 128, 256),
        "515d40e8b5cc3cc4b69add5a5525359e57190bc32a7e60502d0b4affd67e0e46",
        "45d0f122c594285129c2136b9f74a56c74fd727de9971af3f101967618e0580a",
    ),
    "robin_rugs01_11": (
        (910, 0, 112, 57, 3, 198, 128, 256),
        "2e74588f76ae985b598243c7cbdb063376f2f9327e53d07ae83cabda0b80bda8",
        "45d0f122c594285129c2136b9f74a56c74fd727de9971af3f101967618e0580a",
    ),
    "robin_rugs01_12": (
        (749, 391, 110, 57, 13, 198, 128, 256),
        "b4332aa7c2060ea69b726f4a1d1d5ca93222fed22b93c03dbb1957b592558651",
        "f76fb354bca44909a58b0f5fd79c597c0e02ca2847bfcf4bbc0c43cf5d53142f",
    ),
    "robin_rugs01_13": (
        (876, 355, 107, 55, 2, 194, 128, 256),
        "1f49b2a02862d514c763edb8794444239b472b3508a16df172f1f023233af2db",
        "f76fb354bca44909a58b0f5fd79c597c0e02ca2847bfcf4bbc0c43cf5d53142f",
    ),
    "robin_rugs01_14": (
        (861, 412, 107, 55, 17, 194, 128, 256),
        "a9acee3ac00e1b85e6d1eebb1956b75319fa3773e7db04ea0822bb6405313bc5",
        "f76fb354bca44909a58b0f5fd79c597c0e02ca2847bfcf4bbc0c43cf5d53142f",
    ),
    "robin_rugs01_15": (
        (910, 59, 112, 57, 3, 198, 128, 256),
        "06df37f2c7fb6ffa4f0b71b36da8aa579dc230e91b7d95b2493e10956280d1c2",
        "f76fb354bca44909a58b0f5fd79c597c0e02ca2847bfcf4bbc0c43cf5d53142f",
    ),
    "robin_rugs01_16": (
        (637, 400, 110, 58, 12, 196, 128, 256),
        "8026938d1fde6b7db71618312e1a019189d46d2223b3e01db60b04199c021ede",
        "bfb9072140b261bc6b2b069cec0cec8ec64134ad89698a9d21a70a275c9b0dbb",
    ),
    "robin_rugs01_17": (
        (0, 567, 106, 55, 2, 192, 128, 256),
        "16c00f6c0fcb221c415e359d9c877902a86c974c8902032eb69c4a0252935e9f",
        "bfb9072140b261bc6b2b069cec0cec8ec64134ad89698a9d21a70a275c9b0dbb",
    ),
    "robin_rugs01_18": (
        (109, 510, 106, 55, 18, 192, 128, 256),
        "dc8280b654a3839996e75af2c0cd9d0e324d3f4909ffe93d4f5ee01aae3107ff",
        "bfb9072140b261bc6b2b069cec0cec8ec64134ad89698a9d21a70a275c9b0dbb",
    ),
    "robin_rugs01_19": (
        (902, 176, 110, 58, 4, 196, 128, 256),
        "776940302cc6ee82f35c273849955c24098670e2e6c06a7002fdaad15b10abe5",
        "bfb9072140b261bc6b2b069cec0cec8ec64134ad89698a9d21a70a275c9b0dbb",
    ),
    "robin_rugs01_2": (
        (780, 134, 120, 61, 6, 192, 128, 256),
        "d5cbe74374fe2809758b8a1034604d119bbf36a0488b4b49dcf71903f09717ff",
        "828c1e3513eab4616974d64404b6c442b560d6590e6782694a219317a542e2f3",
    ),
    "robin_rugs01_20": (
        (764, 331, 110, 58, 12, 196, 128, 256),
        "afea8eb21df636cb829ab2b6f7533aae32e16b4ae5e349f0b74d9bc9d2d7584c",
        "a190dc68a37ef9069e38a209db982a58d7f3fe5bb393325025106165c5584cea",
    ),
    "robin_rugs01_21": (
        (0, 624, 106, 55, 2, 192, 128, 256),
        "b17153a4c052941d59817089c3f33a4c138aa6ed8689ad52c1c7984fcdd78dd8",
        "a190dc68a37ef9069e38a209db982a58d7f3fe5bb393325025106165c5584cea",
    ),
    "robin_rugs01_22": (
        (108, 567, 106, 55, 18, 192, 128, 256),
        "8d2aadbf931df0c6783df5c3e3162b1b3d8f76956720c2e570be7d5e4bd69020",
        "a190dc68a37ef9069e38a209db982a58d7f3fe5bb393325025106165c5584cea",
    ),
    "robin_rugs01_23": (
        (894, 236, 110, 58, 4, 196, 128, 256),
        "0d8bf10e540bd6562dadda145d1a3c386a2371c0c20623edd90d087bb5cd9fe1",
        "a190dc68a37ef9069e38a209db982a58d7f3fe5bb393325025106165c5584cea",
    ),
    "robin_rugs01_24": (
        (108, 624, 92, 82, 7, 162, 128, 256),
        "14e48a48a981bb234f2557f74dff39ee834363086b8e433ad90588ad90fc0a90",
        "d5efeafcf7f553fbc88f8f5a7a2c315d7a672b49c80a6293f584a447c5b628b4",
    ),
    "robin_rugs01_25": (
        (0, 780, 92, 82, 26, 162, 128, 256),
        "9f3f5ce11e15a6fdfa557563c089f41cdaeeb8a5a61607ba4e926442e83acfb0",
        "d5efeafcf7f553fbc88f8f5a7a2c315d7a672b49c80a6293f584a447c5b628b4",
    ),
    "robin_rugs01_26": (
        (94, 791, 92, 49, 26, 205, 128, 256),
        "2f704cd1fd96d89626cee4f7f3b9a31389b7dfd16acc18447116e71f34048b97",
        "d5efeafcf7f553fbc88f8f5a7a2c315d7a672b49c80a6293f584a447c5b628b4",
    ),
    "robin_rugs01_27": (
        (217, 490, 92, 92, 6, 162, 128, 256),
        "70eba8a9e7683923a398e987e2dc6cf40cc0087783203fb6950fc6176a3e21ea",
        "d5efeafcf7f553fbc88f8f5a7a2c315d7a672b49c80a6293f584a447c5b628b4",
    ),
    "robin_rugs01_28": (
        (216, 584, 92, 82, 7, 162, 128, 256),
        "8eb84f6a0c1a7fda3153898aaeeb13320bd71be27d2862dceed931eb6beaf42a",
        "fed915ca0c7c32c57fd11f9c4b8bca0b49e51d82199cb8b8d22ef0eba5a781ba",
    ),
    "robin_rugs01_29": (
        (94, 708, 92, 81, 26, 163, 128, 256),
        "23c43f30088b999b4ed8447ad5081f37fffc95081d34167f391c9df1ccecfb2e",
        "fed915ca0c7c32c57fd11f9c4b8bca0b49e51d82199cb8b8d22ef0eba5a781ba",
    ),
    "robin_rugs01_3": (
        (650, 268, 120, 61, 0, 195, 128, 256),
        "5d262af58fe1e20411904fdcf1d323994cf987ea551ef59662c027673f241804",
        "828c1e3513eab4616974d64404b6c442b560d6590e6782694a219317a542e2f3",
    ),
    "robin_rugs01_30": (
        (0, 864, 92, 61, 27, 193, 128, 256),
        "d5e764b30aa2e2872067a9ec4e27c84850adb8a5dd9ee5ea52f2137dd4ebc5c4",
        "fed915ca0c7c32c57fd11f9c4b8bca0b49e51d82199cb8b8d22ef0eba5a781ba",
    ),
    "robin_rugs01_31": (
        (202, 668, 92, 61, 6, 193, 128, 256),
        "73fe9642a824a18fe89476174126bd164bb75539deeb482f034ddc3f868d4c1e",
        "fed915ca0c7c32c57fd11f9c4b8bca0b49e51d82199cb8b8d22ef0eba5a781ba",
    ),
    "robin_rugs01_32": (
        (780, 197, 112, 57, 8, 192, 128, 256),
        "4149571a7674ac47fe63afdb26105f7f3524f4947eeb8c44a3c5587e5f4e3dd7",
        "b4a8159069c23364cd43cca63c54df1429e6a8dd876b51eb5e07ceebafe2a0ed",
    ),
    "robin_rugs01_33": (
        (112, 545, 107, 56, 19, 196, 128, 256),
        "6ab24ada4c4fcf9f95614b378a6869d27f5bc9cd7e9ac862d2705fa5c9869030",
        "b4a8159069c23364cd43cca63c54df1429e6a8dd876b51eb5e07ceebafe2a0ed",
    ),
    "robin_rugs01_34": (
        (514, 442, 120, 61, 0, 192, 128, 256),
        "3a8a98d6c1d039cf4d21d4fe1354f4ffc7ce75150fc4b0fedb55df86be15886d",
        "b4a8159069c23364cd43cca63c54df1429e6a8dd876b51eb5e07ceebafe2a0ed",
    ),
    "robin_rugs01_35": (
        (904, 0, 118, 60, 8, 196, 128, 256),
        "ec916761738cf96be7603149c57349991cc26d549075bd23fb774364ab96a3e4",
        "b4a8159069c23364cd43cca63c54df1429e6a8dd876b51eb5e07ceebafe2a0ed",
    ),
    "robin_rugs01_36": (
        (894, 406, 111, 58, 0, 195, 128, 256),
        "8fcee4d93d58a8073a6553b7a0c23ee441015b22672040de3f42fabd520ac646",
        "b4a8159069c23364cd43cca63c54df1429e6a8dd876b51eb5e07ceebafe2a0ed",
    ),
    "robin_rugs01_37": (
        (904, 122, 112, 56, 8, 200, 128, 256),
        "2a5e1cd191e897de9d6a77ad59a1084e10b7891c7f72e2d0fd1f455904d5e7ba",
        "b4a8159069c23364cd43cca63c54df1429e6a8dd876b51eb5e07ceebafe2a0ed",
    ),
    "robin_rugs01_4": (
        (910, 118, 112, 56, 6, 200, 128, 256),
        "aa25f12cef1588f3707d7a791cb5ac7c6dd1936478caafad780e4cef46d0e653",
        "828c1e3513eab4616974d64404b6c442b560d6590e6782694a219317a542e2f3",
    ),
    "robin_rugs01_40": (
        (0, 484, 111, 58, 15, 195, 128, 256),
        "4410b0b4b1f12db6426c008896abd8c0e690c4dffa30631923f93457374bf2bc",
        "ef1bbb13ba1e82ced44914b0b21782639699aa3e22c9860a22a83c7fe50b8863",
    ),
    "robin_rugs01_41": (
        (894, 348, 112, 56, 6, 200, 128, 256),
        "56108802d3c29f036602b0110c4b9903bc215b8274f9ff64ad6d18e83cfa22bd",
        "ef1bbb13ba1e82ced44914b0b21782639699aa3e22c9860a22a83c7fe50b8863",
    ),
    "robin_rugs01_42": (
        (772, 348, 120, 61, 6, 192, 128, 256),
        "4663af95c477d73afe04ef44d1ce1ae6b23d756a95ed25c970d41957868f56d3",
        "ef1bbb13ba1e82ced44914b0b21782639699aa3e22c9860a22a83c7fe50b8863",
    ),
    "robin_rugs01_43": (
        (772, 411, 120, 61, 0, 195, 128, 256),
        "bae7fb4b7567c9e354f6bc6d20020d0b283454d706c74f336b201985948b8df9",
        "ef1bbb13ba1e82ced44914b0b21782639699aa3e22c9860a22a83c7fe50b8863",
    ),
    "robin_rugs01_44": (
        (904, 62, 115, 58, 5, 192, 128, 256),
        "8275e3570b5f19d78e12cbd418a07c8c30a1be19bd750cb3eec214c58776d1dc",
        "ef1bbb13ba1e82ced44914b0b21782639699aa3e22c9860a22a83c7fe50b8863",
    ),
    "robin_rugs01_45": (
        (113, 486, 108, 57, 0, 196, 128, 256),
        "b0913c4b745211ae1eee96f952e842bd86a4cd24554c8ca01d8f39092cdef003",
        "ef1bbb13ba1e82ced44914b0b21782639699aa3e22c9860a22a83c7fe50b8863",
    ),
    "robin_rugs01_48": (
        (0, 544, 110, 58, 12, 196, 128, 256),
        "9fb96f45a732976483c69ec727fa154e4b3f03f8b50227e9f34379c914e25851",
        "58861f60f4cc1c7371ffd6e1b346bea1358c3d418b7ba6ba45dcd8401b8404ad",
    ),
    "robin_rugs01_49": (
        (0, 664, 106, 55, 2, 192, 128, 256),
        "7ed024d9523c865ace2998a1350b66c37afdb0257ef17477a86a4aa92808df92",
        "58861f60f4cc1c7371ffd6e1b346bea1358c3d418b7ba6ba45dcd8401b8404ad",
    ),
    "robin_rugs01_5": (
        (893, 296, 108, 57, 0, 196, 128, 256),
        "6618f200095b42a66cbcb256ea401ec24c7108f11708903ee74659406f16f4ef",
        "828c1e3513eab4616974d64404b6c442b560d6590e6782694a219317a542e2f3",
    ),
    "robin_rugs01_50": (
        (223, 486, 106, 55, 18, 192, 128, 256),
        "3ca3559197004ca7c37b3f95d7804a4f929d058e9bb6311e26211bd491abae61",
        "58861f60f4cc1c7371ffd6e1b346bea1358c3d418b7ba6ba45dcd8401b8404ad",
    ),
    "robin_rugs01_51": (
        (0, 604, 110, 58, 4, 196, 128, 256),
        "5a9da72e334e252b28e96ef1af55a32624672d68e138bd5bd897cc1bf8bbc77f",
        "58861f60f4cc1c7371ffd6e1b346bea1358c3d418b7ba6ba45dcd8401b8404ad",
    ),
    "robin_rugs01_8": (
        (650, 331, 112, 57, 13, 198, 128, 256),
        "f82ff10761b0be9d54d63f9d05f571801958cc7a6fd0fa93ed3b44c696250ccc",
        "45d0f122c594285129c2136b9f74a56c74fd727de9971af3f101967618e0580a",
    ),
    "robin_rugs01_9": (
        (0, 510, 107, 55, 2, 194, 128, 256),
        "c75786defc36e15cbfd3cd012f9f1d4c6eb91df1f09fb385bf3a608763fce48a",
        "45d0f122c594285129c2136b9f74a56c74fd727de9971af3f101967618e0580a",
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
