"""Exact remaining Cathaya Valley furniture crops and property signatures."""

from hashlib import sha256

SOURCE = {
    "cathaya_furniture_03_0": (
        (1724, 1500, 58, 155, 31, 79, 128, 256),
        "52296010583197cbb39064b42c079d44ca0bb4c7d560d755420d790f23e6a630",
        "e1c3e49bcf6feee2dfde26419aaa07e6f905bb1328465e75e4c8b47ff393f41f",
    ),
    "cathaya_furniture_03_1": (
        (1989, 0, 57, 155, 35, 79, 128, 256),
        "8e24d0f652a572961cbb555c64175017e7936d6dd848c895c470a9960ddc6cb1",
        "27676dd5b019e6dde17a8aa94aeb3dbf92af9f28684269f44853baf053a9af31",
    ),
    "cathaya_furniture_03_10": (
        (343, 1316, 77, 110, 28, 128, 128, 256),
        "9e6db1bb27cb0dc7c69a6bcfb4fa41e13296b9421c47978398ad063c208e7e44",
        "d2ed9cdf3b764f5fae554f2c33ada9f6b90154b99072bb2f6d125dd54dcd2b58",
    ),
    "cathaya_furniture_03_11": (
        (1527, 565, 95, 110, 21, 128, 128, 256),
        "b8d89cbac24642ed02df253be4dc5d918c582417dafc26dc68db23d84097a8e8",
        "be6ed91b024679beffbc605bdad4036c30d16eb0074cd508f4b02639baefab2b",
    ),
    "cathaya_furniture_03_12": (
        (254, 0, 119, 105, 9, 151, 128, 256),
        "88a772c059942bf32f9b2dc5100a40e44ba2e900bffa2aa5d04553bacf8a469e",
        "c7cc3966a51969f85a87959500024094e8647a48b200f892a169cc9fcb176d1e",
    ),
    "cathaya_furniture_03_13": (
        (128, 0, 124, 216, 0, 40, 128, 256),
        "fff8a8046f9f49eb5735851b972da3ca0df80437a31199f7b34b36d46b5cfeea",
        "bd033fed863498e1c9ffda94d09bd1784a44877d0b3f89d736450d03f42e2d4e",
    ),
    "cathaya_furniture_03_14": (
        (495, 0, 110, 214, 6, 40, 128, 256),
        "da6a9f267f49d0504972b8660e6575dd933d0c57e9cb758ec7ee9f347994b9eb",
        "38c8eff5b62c848af182e1b9752e24657db916406394c6d9b19003deb1d4f99d",
    ),
    "cathaya_furniture_03_15": (
        (0, 114, 120, 102, 2, 150, 128, 256),
        "79ec4e44e542bbef139082cfdc741e2cc59699e9e19cb16500dcf9b0c9201543",
        "84dd2ae47978f8b1a0153c1cacfddff3fe7ea45473f14883645b538481a9f532",
    ),
    "cathaya_furniture_03_2": (
        (1265, 0, 106, 157, 10, 77, 128, 256),
        "d5b6230fcef90d29105bee5dfdbb26feef66f85daefc5938f37eeb42f31b9567",
        "3d03ebf751044210477a7177565760318b9b5f063c4b81229cacac214c6a8989",
    ),
    "cathaya_furniture_03_24": (
        (1731, 593, 89, 58, 17, 188, 128, 256),
        "45eced2114cb4eb2b553d27e634713d61eb3e5d76d1def3104b1e6128f11fa17",
        "5ebc9b1d21558019383abe4ca16ee185e7dee117157f08e812b91cdf898a60d6",
    ),
    "cathaya_furniture_03_25": (
        (1929, 418, 89, 58, 19, 188, 128, 256),
        "3f073167dad285da941378dc109568cb3d874bea611f59d7f64aa887e1831f49",
        "13a0b2e54d5c146d3f4683d905e1e703cba479398fae47ddedb94b2a2f3457f2",
    ),
    "cathaya_furniture_03_26": (
        (1982, 1354, 56, 151, 32, 91, 128, 256),
        "17c63546314e87e89178a4acbfd94ea0e6940ecbcf76598177ec762b5fa2938c",
        "adbfa357e197ad363baf3e54269579fc97ab19eb806ddb2953ae7038dacc945e",
    ),
    "cathaya_furniture_03_27": (
        (1488, 1845, 56, 151, 38, 91, 128, 256),
        "6ec99d0608dfb19071a62a9b51d51fbb2a2c5b222bfdfbb6913777e83f4d29c7",
        "b395d488899c3330cbbf82c1aad66b1d27c38e65915648fb27a44925db19765d",
    ),
    "cathaya_furniture_03_28": (
        (1558, 1791, 53, 162, 18, 63, 128, 256),
        "3b263d29465c308e74a579b33cde13da8af69a5af58c7414878fd42c52168454",
        "83b9d9da98516959bc0a73b9607693a825b7e599a4acdf69bfbd12313e84317e",
    ),
    "cathaya_furniture_03_29": (
        (1682, 1680, 53, 162, 60, 63, 128, 256),
        "b62fc15cd15efc7bbd3827110e6b6c6562d109539318728a5f41e94ef8bb6081",
        "9cef658906f4f8b1095ef5e7539e29fb792621556b67ca34ef81da906903738e",
    ),
    "cathaya_furniture_03_3": (
        (1117, 185, 106, 157, 13, 77, 128, 256),
        "f4e732cec9fe255b625520b1cf942f5acb7a128056ed2de53fa4b9ce8c63895d",
        "0e63ef9b921b09d0051153774b3edaf3220fdad47bdf3ac1e5be7e2c95695224",
    ),
    "cathaya_furniture_03_30": (
        (368, 210, 22, 21, 53, 206, 128, 256),
        "30c7f2183b088bdf5ff7ca88a7d2f1fa6920995dfb576769c1c5cfc77c69523d",
        "ffd61f4157c23cc50b971e997601cc470f47019dcc2f0337017791d46e88caf0",
    ),
    "cathaya_furniture_03_31": (
        (392, 210, 22, 21, 51, 206, 128, 256),
        "219161a32bd93710f79d34cd1752e8e1fc4b379f7020224393c86f8ff034158e",
        "f8b1bf2ab2c210a9c5fef5a7ff1cc937f13c1ef0e6b80b097f97c4c1d74611d0",
    ),
    "cathaya_furniture_03_32": (
        (648, 970, 97, 50, 18, 200, 128, 256),
        "e5a45fc83a1d57647c176393c1d9ee7906d4ce984c66da45621ba1b09a8fd0b1",
        "bb02b4ce15db83f26e6ba8b7fe811f75b93733471d77534573cbc2cc284bb317",
    ),
    "cathaya_furniture_03_33": (
        (1171, 942, 94, 53, 11, 198, 128, 256),
        "5b1a5302ff023d4f8355f19b997f9f47cab41b8ad39a5afa66fc0b73c07d064f",
        "40290070202b070b5dbe9b93aa6326cb4aa485382b25873066b700ccdf2dd1e6",
    ),
    "cathaya_furniture_03_34": (
        (1934, 201, 94, 53, 21, 198, 128, 256),
        "92d64265aa6c7e7a1b9eec2f4982adaa9c28f13b4cabb85df28c8716fb6947d4",
        "12731684c6bba5655aebf5ca504c92d8c49f4bf2439f4fb9ec13fa8725fa4363",
    ),
    "cathaya_furniture_03_35": (
        (747, 966, 97, 50, 11, 200, 128, 256),
        "4f32b5d9221cb5500f0cbebc4ad88882c6bbd52c4f6cf9a7d91b93a0fd6021ea",
        "0f6c1a61127d949e972d10d589aacc035497b55d324cd78d8addaf5c5ba940eb",
    ),
    "cathaya_furniture_03_36": (
        (254, 107, 112, 124, 7, 129, 128, 256),
        "5813d910bb2ad4a1bcc5ef111161afb2ccba142ae8cf986151e6896ff07401be",
        "1428be1549946b8b4ce8bc2bea072ff0bad206b2156197fa75a7f5558a491e60",
    ),
    "cathaya_furniture_03_37": (
        (234, 233, 112, 124, 7, 129, 128, 256),
        "d8e22b36ebd6bc504770573a408a54abafb9e36b76971e0aee42e6704696e6cc",
        "f3575a5c46997eda712e7d4b5ba38fc2f090ae10d22141427a15fd27aabea075",
    ),
    "cathaya_furniture_03_4": (
        (969, 984, 67, 53, 27, 196, 128, 256),
        "019ab3aaa662ce45918a7ff94776d3c21bd32713751af03b840f4f8b1ddbbfe5",
        "cba952d660c457b2f014cb9cc072c4fd7940d1546eb5b34b3774e51e713d9f09",
    ),
    "cathaya_furniture_03_5": (
        (76, 1745, 68, 55, 31, 196, 128, 256),
        "566d075e97ce46d2a8667a4506cc91fbac8ea9b8c6003cd441101f9f3c5dbde6",
        "7565e5bc83afbcaec543fc39cf3ec2ff3612a31fa2c2dbea5801f08da00b06bd",
    ),
    "cathaya_furniture_03_6": (
        (873, 1976, 51, 53, 35, 182, 128, 256),
        "7a32c8021b9b90305a3c7395b4a7458abb8976276ee5618350c49e2ae799a06a",
        "1f15b6fe495903a08dc11229cfb29a3cf87189b8233f1a310a84268bd875ac9d",
    ),
    "cathaya_furniture_03_7": (
        (1068, 1984, 51, 53, 51, 182, 128, 256),
        "0175991df7d3d5b0641fbde32e6676d8befda85b140bfd4057555c442ad15b69",
        "8a5c31ad4e1de9ce65618ec15c030f93819122b12f5b7e57e3ddf7be7ef40057",
    ),
    "cathaya_furniture_03_8": (
        (676, 1572, 55, 118, 64, 85, 128, 256),
        "270ba6fe57e303b48f7e8cf18b286543c1a41f77ce8bd7e47ce1a940a2311c6e",
        "9cec3abceed705ee229d88dd38273fff3e621e705916dc2a53aa49ba73383a11",
    ),
    "cathaya_furniture_03_9": (
        (1693, 859, 88, 119, 9, 86, 128, 256),
        "a11e87bfb67a605d93d4ba18d746e1bfb5f1cf7df401e27d5861de2d4550e177",
        "dfba70fa33a50174382fddf638e1fcc2a01eb96f6f8ebdc1f12ad0c8e2f69240",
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
        raise ValueError(f"Audited Cathaya furniture art changed: {name}")
