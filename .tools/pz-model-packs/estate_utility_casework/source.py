"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_furniture02_12": (
        (885, 508, 75, 198, 10, 37, 128, 256),
        "1fa0d23d8c8acb31d4d37c6d16d77110c173cb2a52c9957bd039bcff4d369481",
        "3d631aa0ded2e193c617c6a9095fb65ba2d884aca72d0d4b0b2ba961bc8a1fc1",
    ),
    "robin_furniture02_13": (
        (706, 688, 75, 198, 41, 37, 128, 256),
        "6208209e6a20f695cf075d151daa3ee9b1111c705277addadedec39f3c89b8d3",
        "cec29f98a81b3f50b7d446e3cc861d19e60b664a9f5ccaa3f9741996caf2a03f",
    ),
    "robin_furniture04_0": (
        (0, 233, 110, 120, 8, 129, 128, 256),
        "e4777107d68e8750a47fb1040bf51107a6e6c3bdb5744397f3da3529ae057699",
        "f52871e70800c9ea8af8d4dfb4014b961405e965e1399599db3089eadf63e90d",
    ),
    "robin_furniture04_1": (
        (112, 243, 110, 120, 8, 67, 128, 256),
        "6651cedf52466e0e34f38180c6636d021580b27a49fc4a3c157d3ed88db5837b",
        "a6213fd5cafc9930a86367d47529320ad971d64ce7c80069f38dbe7ddffb966d",
    ),
    "robin_furniture04_10": (
        (0, 355, 110, 120, 8, 5, 128, 256),
        "fcf47fd2d1655a3744fdfc4a34eb41c916b7bb1e7ec12a22e6c07da69b7a1b7e",
        "10e902f27c322a95865634704482ac66cb9e4d4f57ae54e4b3ba556d53f6e53e",
    ),
    "robin_furniture04_16": (
        (0, 918, 94, 85, 8, 159, 128, 256),
        "8001dd2a9a4509c9a43c71a71c839fccc671dd7aa22256f1feeffe72c85fb56a",
        "310046efc298189c0e6eae847f79f34cd6016d646e15af91b9793f74257f958a",
    ),
    "robin_furniture04_17": (
        (98, 885, 94, 85, 24, 159, 128, 256),
        "264703a2e7fea850f81c79b6dc7164f9f65deeb7db3b0cafb57dfd66a6148ff0",
        "396b59723588c09e9d2dfd47ebbd16cfa207f2db3c421d5938c9e6ad58f468d9",
    ),
    "robin_furniture04_18": (
        (395, 639, 94, 85, 26, 168, 128, 256),
        "a6a9ced25fe0f738bfe555bcea2cb74956fdbb769993261a551f3d24464f8b5a",
        "0980892d2bcd37d3bbcc25a062cb6431aabeaca0712a2ea17b0e229542de6c53",
    ),
    "robin_furniture04_19": (
        (194, 919, 94, 85, 6, 168, 128, 256),
        "f77b86f00a93895978dd423f4004743b106203fa27ebca31b306eaf030ebc033",
        "da543575a22fb2a146166a70b459b65ed89e163750bf38c902bfc486e016d1eb",
    ),
    "robin_furniture04_2": (
        (224, 243, 110, 120, 8, 5, 128, 256),
        "4697b155abacc5c8620490ba10a5279079f02cc0da84de037274e8cddb125a7b",
        "b6789e364d862aea13d697380f2c4b99f9f86c2e79a5726a723a7140695e30cc",
    ),
    "robin_furniture04_32": (
        (200, 521, 97, 108, 6, 135, 128, 256),
        "ed15f113fb196323a3ad7812c6ad062a01feabd18dd39fc256d56ba6535e3000",
        "f51c91aadf2afc1e9ffe08758c6db2242245b6608a863e55faffbf5c801b6c6d",
    ),
    "robin_furniture04_33": (
        (100, 657, 97, 108, 23, 135, 128, 256),
        "2d4a36f92379036609ec30d55d02965b4cb04f078a72e153b35a624f78f5e7bf",
        "46239545c9e03286fdd23f0c888a04f1bcda75e0895a07daa2ecd1bb23c6b459",
    ),
    "robin_furniture04_34": (
        (764, 254, 99, 110, 21, 142, 128, 256),
        "4feb880f869d4e8cc6cab1cc8bcad0743f2f8f2b663327c21caf1e3061dd11a8",
        "6242b6337e9c6305c6e4525aa37ed98ecda92a945550afef38783328fa8dc5b6",
    ),
    "robin_furniture04_35": (
        (661, 372, 99, 110, 6, 142, 128, 256),
        "f250edee47ee611025abdc4403a3c6c4a32ff625518c698cb34521c2d9e3437e",
        "6afca742cff342167d2cb5a4a5f22df72ef75b859d1ae2b654cf95f39170f76a",
    ),
    "robin_furniture04_36": (
        (0, 800, 96, 116, 6, 128, 128, 256),
        "fc24f260c46ba32935e92cc7bec27e4e75f5d87c25576e6ec46027fadb980149",
        "376f0c2a044e674ab0acd7303cf05669ac304d2059e32945cd8031eae68a9b6c",
    ),
    "robin_furniture04_37": (
        (324, 468, 96, 116, 24, 128, 128, 256),
        "5c5c6569462372e7d9163ce69c1f2d1c65b4119911129f74c2585772f138ca11",
        "3792ec53cd4d05e3a6be7d40d577785d49033d93322ad66eebcfa8d4e8ad9d40",
    ),
    "robin_furniture04_38": (
        (200, 631, 96, 116, 24, 137, 128, 256),
        "ed39d84702c71a7a5f7e4fa956e52999b0b21bbb740707bd1fea3604fe4ad678",
        "bc7d4f45d3db83f9986f61ad56b7669c756c0e4486463c75c780f73de81c9f25",
    ),
    "robin_furniture04_39": (
        (100, 767, 96, 116, 6, 137, 128, 256),
        "36c05ad5011625fd7154602a0c1161890b33226fdc3d4067e3af33dbdb208359",
        "b20a3fddd369302056baaecf3bad059e8f3447c657e832ffe997db79961dc1e0",
    ),
    "robin_furniture04_40": (
        (518, 462, 94, 149, 9, 49, 128, 256),
        "9a445b8be9a81473298835f9df839f3520ec798114c35e5098998aae1420865c",
        "ff8f695032e4af8a036cc5061d608102586c53dcdc3039eb826dd141a3a79177",
    ),
    "robin_furniture04_41": (
        (295, 757, 94, 149, 25, 49, 128, 256),
        "abc32bea08ab22613e23c291caed461b3dc0d5f307b8b31a7902babb9bd4a773",
        "93cb047fee6eb27cdd4d78eee816af83a00d697d33bbcfbd7257a664bf71226a",
    ),
    "robin_furniture04_53": (
        (128, 66, 125, 82, 1, 174, 128, 256),
        "ec3e8687a038666bc2c3ec2290202bc0b08130b5a8f24590cf5cc50ee0b39f2a",
        "d9eb92d0e86c8916bd3f4689ff084e57438d6358d7dc2b08971062ea6bd11a76",
    ),
    "robin_furniture04_54": (
        (0, 0, 126, 70, 0, 186, 128, 256),
        "c97db07e5c282352dfb05acf810cd20efdabe0976caf58bc51a3d247b6d4d227",
        "a872f98c22cad4d0cfaf3e45ae370c86bd8c4c6bdc4193388b3cbd01fdf00bef",
    ),
    "robin_furniture04_55": (
        (127, 150, 124, 91, 0, 165, 128, 256),
        "2215a52c50ce059eef4447f6b8bfaa0e621814f517378d426ed7b40c4cecd688",
        "8d87faca3f160ca3beea33ed4ec57eef35e131795c98d979a48490b0529fc431",
    ),
    "robin_furniture04_61": (
        (128, 0, 126, 64, 0, 192, 128, 256),
        "1b7a0e4eff25a49af2366f33ee5bae28fbca55ee5bbb1a04ff868cf49f792c51",
        "c0dce443a58d9cc1d55e94875749ef0deb976b2cba739f6daac5c71c0260f65a",
    ),
    "robin_furniture04_62": (
        (0, 72, 126, 64, 0, 192, 128, 256),
        "27307be3a8f6abe33535e504ba272b057321f7c7493030336b1a9f5475433af8",
        "c68dec745063e9e82eeea9a6153b55b558f709ff98a9189a0a9cde1d6a229e15",
    ),
    "robin_furniture04_63": (
        (0, 138, 125, 93, 0, 163, 128, 256),
        "2866c8f6dbf7e8088117424072e226c728006c9c5dab1b8934be6efdc19bbd4d",
        "adcfe387aa21a495287c99cc9b53a44b9a69c9479999a4818e07197aca7c172b",
    ),
    "robin_furniture04_8": (
        (112, 365, 110, 120, 8, 129, 128, 256),
        "1fdf5ff1a96288ca811ee0ed2eaaf32ca77166ef2702f7c2580d635633b1a6ad",
        "1cb6d9052ba77a7a918bf99b0db6436e84cf988ba20ecda68e5da1ed9030dc71",
    ),
    "robin_furniture04_9": (
        (336, 224, 110, 120, 8, 67, 128, 256),
        "573a054a4bc4d31ece7d17142e80f9989717d6b103b16e72a9cc822c1aa9c9fe",
        "297cdea11d2d551ebd7ac9c64edddec1fb04c8030aa21284ae3cceccc40766d0",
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
