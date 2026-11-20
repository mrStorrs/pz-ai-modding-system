"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_poster_40": (
        (856, 659, 54, 141, 70, 32, 128, 256),
        "fb49ba232bc6ff319910888d27866652d6f1f7517927f36e2420a24130ad19cf",
        "5b6d252e888ca55c63ff33e92885d43a42f11d05f674c2796fcca11e7f2e2314",
    ),
    "shisan_poster_41": (
        (922, 157, 65, 186, 60, 13, 128, 256),
        "8367224f53acefea4820f9289e442373e3643bb258f3c4ea6af4123554b7a3ed",
        "c89b2449004870ab7c61a46854478b6f86ccf9c319dcf698f9a60d88104301b3",
    ),
    "shisan_poster_42": (
        (734, 607, 63, 165, 5, 12, 128, 256),
        "3cfab41974afb9b9b0047836a8235b225caff6141f2253276934b178d10cb29d",
        "7160290a016aff5ef2ce563580bd23be035661466cf80d1967d93bc562a1cfa2",
    ),
    "shisan_poster_43": (
        (966, 345, 56, 141, 4, 76, 128, 256),
        "8f2c366cf7234320ce1e1aea1b60bc771daf5123e96ab2086c7475d58965323f",
        "2079e21774f85b69f5a5d9710df02d7227afe3f7b472e35d145f7553cb517b6b",
    ),
    "shisan_poster_44": (
        (966, 659, 49, 95, 73, 55, 128, 256),
        "5b24aed30ae74cf0ea0986e5139863d8c2429ec6a4cbf89f3a40eb59651e2382",
        "d3a3643b6945a0b00c5013ad40524a9d503009e6e67052388735de8e8ad0de66",
    ),
    "shisan_poster_45": (
        (797, 809, 49, 97, 9, 56, 128, 256),
        "1d585081d3c7e4a77ec6ae4f57157bcc3d95be93c63f84df01e119398022cb0c",
        "a80d40e7a18b6afe83330e042f1e7f050283b4a9ec3286d1b718203cce210e18",
    ),
    "shisan_poster_46": (
        (799, 734, 52, 73, 70, 86, 128, 256),
        "c97860013406fbf3f2a06e3e875322f6da8ce3ba3142a59daaab829f90b9c9fd",
        "0ce3e99cf09b78b9234f550e746f521a66184073b5a2aa8860540bc4c3d79f45",
    ),
    "shisan_poster_47": (
        (912, 659, 52, 73, 7, 86, 128, 256),
        "f8e4713852fe10e4801b9853c52c365952de2a57f3f825680fdb5b7002f4db07",
        "98588ec663bf4affd5582e2ffb0a1098c4846d43420b4f9f22af569daf46b76f",
    ),
    "shisan_poster_48": (
        (465, 881, 56, 73, 69, 99, 128, 256),
        "321f60f20bb38b5b5bb766c8be37c727e6b678c54b82535f902084642fb1b3e6",
        "b19e746008829840663a4a66cc99284def6d179d9fd7479b82fbb7078e8a7f85",
    ),
    "shisan_poster_49": (
        (799, 659, 55, 73, 5, 99, 128, 256),
        "22fe349b94777eb3b84924ab5788ff35df9f8e5ee899d25cc6157448a95b6325",
        "b1e0c91d59e6609921e644d618a9b14bfb8a539807c019908d84dde3901f8c02",
    ),
    "shisan_poster_50": (
        (853, 360, 34, 89, 80, 78, 128, 256),
        "f7d4147940da00a979aa048a86932edb0c0d6d5bebcac8f540a444f24f9b3468",
        "814daccdb7604f7172549160180eb67d3b12e45cf5780b03e09ddcd2d018f429",
    ),
    "shisan_poster_51": (
        (290, 326, 35, 90, 15, 77, 128, 256),
        "e9dd340948b10f8cc39ff0a6e59e10de93cec8e20aab6897b8d3014df65a374d",
        "d8a154dffc64610d1a3ac065214d0d4bd16973593358de0b11bcd8e790f015a8",
    ),
    "shisan_rpd5_10": (
        (647, 703, 59, 107, 9, 32, 128, 256),
        "e0a6fc932ff8ceca5c54a017ccea616bef39fee9162ccb21a5a7daa34f0c9b4d",
        "4a1a5bc6fe0a57843fadafea395b73ce31bf9124c7cdab0e3f8c417e13c80598",
    ),
    "shisan_rpd5_11": (
        (352, 709, 72, 103, 4, 42, 128, 256),
        "7fc2334a3521519af9cb9e79d93303bbb3b99255f489ffa1120382f73f979892",
        "3654aec6b2d3579ecd02cfbee8ac45abf8860735fd48692f4d997c2916553a3a",
    ),
    "shisan_rpd5_56": (
        (901, 791, 44, 217, 22, 0, 128, 256),
        "235242511782f1b3fa4e14864bb393014b76e72af9cc5cf35ec541349c6d85e0",
        "649a2e10ce62976febd3256f24481bae35d9d0f44ae6ed5e07f2ca243cfc8ca2",
    ),
    "shisan_rpd5_57": (
        (955, 303, 64, 219, 2, 0, 128, 256),
        "de3e02b767c412d3148c20fb603546927b6d3ec1a8cc529aed51fd46700d4f8f",
        "41014403c66e50609ef0837987641478c95395b24fd67cd1f2b914d3c519d861",
    ),
    "shisan_rpd5_58": (
        (581, 691, 64, 202, 2, 0, 128, 256),
        "a24f8bb4591d918101e9910c654e5ac03b71a979a5fde899494fe8ab17904475",
        "1e17808755a1dcf90a5c59ad7943855e0d0ec51b63ac19731c4eadcc28843acb",
    ),
    "shisan_rpd5_59": (
        (708, 765, 53, 198, 2, 6, 128, 256),
        "2b2776977a8ec710ae1f9005f098d3ac2420ec216e8de7ceddbdd5c8e7827e62",
        "65bd0bb38844de694d6e6e5e17f51ab2bbd7d8384f7d077595ff6892e1667782",
    ),
    "shisan_rpd5_8": (
        (934, 524, 56, 105, 66, 41, 128, 256),
        "a275f9997cabd5848e91fd75b94f059bb28535327d43a995261d40aa4d52fe2d",
        "b72fe6a587ab22c3f64d2a64d0275ca951731088d0c77dab7326819d3ff17d5b",
    ),
    "shisan_rpd5_9": (
        (475, 909, 59, 106, 58, 33, 128, 256),
        "512d3b7cfb404e144b01d4a1c881f10645e78c6432895e5deb5d8db9f5b8f00a",
        "299f3a1a9d0a0afa34c8119004db827fa4cf860257311e591249bf465160597a",
    ),
    "shisan_rpd_40": (
        (406, 902, 58, 94, 60, 134, 128, 256),
        "e33b348fe1ebe5fc1fe7240ce1e6243fd6f565063cb26cf773f18a9cc32944fd",
        "38c94e19e95632aaf1b4d91f44a0183b02f5f01b672aedb469f14add8cd8f121",
    ),
    "shisan_rpd_41": (
        (347, 396, 71, 100, 54, 125, 128, 256),
        "e7b6651bbe3463cfe95566f282054d069f30d481ae67719a1b7055d2810b203f",
        "49ff5fb0593a8228b3b5753ea114a836f424a673f8ef38ba5a7aba43a026eafe",
    ),
    "shisan_rpd_42": (
        (420, 396, 69, 97, 1, 128, 128, 256),
        "1c9d5b00f3698d3b90e1376bede4f264dfb80944e16d774562ccc7ef6d80c57d",
        "89409bee11d87ceae6211829ebc304c62b2428b9a90015157a89acf2cdbfab64",
    ),
    "shisan_rpd_43": (
        (68, 932, 61, 87, 6, 142, 128, 256),
        "23f530b02452cb7fb9a4d46f0ecc15f9121f1d9f64bbbf88960bd6bd133d77aa",
        "48cb3bf78125d325675647b3427c643a3f5ddb838f25b1d78e1424bad7297be9",
    ),
    "shisan_rpd_66": (
        (193, 932, 47, 64, 21, 0, 128, 256),
        "befbbfc63e3fa398e6c89474f4f1970ee804b77be6d52e3c223c28e65250800d",
        "fc4093d75bbed7244ff6c5f5b118212b62a281140c44e45649e359ca0d000f30",
    ),
    "shisan_rpd_67": (
        (692, 416, 38, 56, 4, 20, 128, 256),
        "bfbd3e028d6981569c0278c6f5503451cb4d007af7f739f0057f4a1dd2f273c2",
        "32a8ac8ce9fff7964f18b7f78380056f8b6379c8adae1947e99fa7129362ba18",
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
