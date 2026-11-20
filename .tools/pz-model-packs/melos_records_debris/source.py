"""Exact original melos_tiles_for_miles_pack crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "melos_tiles_junk_01_0": (
        (421, 816, 87, 63, 37, 187, 128, 256),
        "6640f34d56cc952e609b75d80a2a86d62c3c2927bbec7297e96c8f8ebac6908a",
        "319bdb3c9c65335a09f8b24faec88b30ed808c28fffc5cd4ef2e0943c4045d66",
    ),
    "melos_tiles_junk_01_1": (
        (733, 534, 86, 57, 12, 179, 128, 256),
        "a30cb6fefe58acee442976455b59865cbaba61610d8cea53af1c77ce8fc06437",
        "5eb68607ebddf640f3e6cd3865a20bd8c08515642f969b84af82f138a5e55a53",
    ),
    "melos_tiles_junk_01_2": (
        (0, 875, 100, 76, 23, 160, 128, 256),
        "cc1fa5b91e97ce97bcb63c5947eeba1d16f41c2ac501f2e9204821ab0665c822",
        "61ff55ce5ea89c65476288992b1291fab050a4f78794744c4d68b9e2370bf4f9",
    ),
    "melos_tiles_junk_01_28": (
        (376, 241, 121, 78, 5, 174, 128, 256),
        "64fc692d02ec4a5d3a9c4768545842bda4e29a6f819400782e384a652eb4b36e",
        "6ff1ce4758b99e82a811405d907085513821feb742dc77c98e294054c95eaf77",
    ),
    "melos_tiles_junk_01_29": (
        (382, 0, 124, 97, 2, 159, 128, 256),
        "35ebf31bf52c4fb77e40b110ba6187df1fa82b4fab662a3b92f2e11dec943222",
        "ee329dfa43d5c0276d2959e7b6b533b58c1123ffb052ac7a54b164740ff17d10",
    ),
    "melos_tiles_junk_01_3": (
        (108, 506, 105, 84, 2, 171, 128, 256),
        "f59110657cf8f39d45d7355c54a06548a393bad0104384e2afffa9a774ce2b1a",
        "1d28804e191f1e071fc3c69b1bbd35eae9166034069d84f3014a08b54ad3fb02",
    ),
    "melos_tiles_junk_01_30": (
        (867, 238, 108, 58, 6, 192, 128, 256),
        "79b794132c6ab45527de75ffce2d8fa77dade29ea1ccbbe56161bc597ff5f7a2",
        "b6a7a6021f2c0fd871aa1d21290778c57bd1d5a9d458981834f206c541bbd49d",
    ),
    "melos_tiles_junk_01_31": (
        (382, 99, 124, 70, 0, 179, 128, 256),
        "bcc23db64893b52626a5a242f51ad14f56e9a91d6a024373309fffb21019b680",
        "1c559a6779abe4fe118269ebbfa615557359292c79d60df3443162981236ac31",
    ),
    "melos_tiles_junk_01_32": (
        (424, 722, 97, 92, 12, 149, 128, 256),
        "e16ec7587b19c827e9ef9d1f998fa7b82b6e7c32780b6a8084a979768493780b",
        "c92b5c1b20a1aed33a567d992e3ef13ddce6e77dfb6d9dc7ea81421ac6faa1d3",
    ),
    "melos_tiles_junk_01_5": (
        (737, 381, 107, 57, 13, 190, 128, 256),
        "efcf629fc227f237bfdb5316ade95b86f4a8dd0a7acbe7a09b74dbfb8d43c1ef",
        "1e291a14428fd0fa4cdc3ba9418f5a4224b9ef6cd42094a0af4014d26e845dab",
    ),
    "melos_tiles_random_props_01_16": (
        (812, 624, 64, 69, 6, 174, 128, 256),
        "4c76c0d3f08ac9f18ee083947d33260a60f62f0b529d8a7693594839d18dc93f",
        "3944ce81e8eda88bdd2cc030ddc8072dc8666864f45f3b0d16ff96d4294963d9",
    ),
    "melos_tiles_random_props_01_17": (
        (810, 695, 64, 69, 31, 159, 128, 256),
        "4137042346ae4c825f6fd02d8c8d66237185e9927475bd53fc5994239e6efb89",
        "65aebf22a9f39b6f7bea9eccb4bf98e0acfda379cdde9fcb089d3590480e7293",
    ),
    "melos_tiles_random_props_01_18": (
        (946, 574, 64, 69, 6, 174, 128, 256),
        "c425402e5353bdc83cd477fe2643e01e9211584718e216052c611caaa5fb64c5",
        "cb9c1b50a98ed17bd48aef407cd20dad098525dffb050fce0526317bea8579df",
    ),
    "melos_tiles_random_props_01_19": (
        (878, 657, 64, 69, 30, 159, 128, 256),
        "e56e6538d976c2fa3913b0d866ca7e33385b72873116b3bcc2ce896f907fdc67",
        "bc82ffcd2880978eb1f7fd48b80fba90642ca3fd2af551a968a199374e66665b",
    ),
    "melos_tiles_random_props_01_60": (
        (284, 512, 79, 233, 19, 1, 128, 256),
        "47c6b014385452f1e9e50874f7b1b48670f7d5299a36cd25e5156a128f6d404e",
        "c0b7b80b9845571013b1496cafb1c5d66b17076896c12f012c56b3e745eac4d5",
    ),
    "melos_tiles_random_props_01_61": (
        (0, 734, 82, 234, 2, 7, 128, 256),
        "1bd1847fca3d58c2b2ad9bee5ee4f6bd8f3f04c623fc1c51b1dbbdcbabe7824d",
        "528492c5773c6901eb348fbbb0143e5abb67aefa44ca65ff5b608191a6c25039",
    ),
    "melos_tiles_random_props_01_62": (
        (98, 669, 82, 234, 42, 7, 128, 256),
        "4092e6f702c4c46facf996a51954beb51f1acd06f2b3a3a10d09e64a52726bb7",
        "df02fda0e6ad30a7e316d56135b0ee68fb2862f7ab3dbab0ac0b83f80ec6d439",
    ),
    "melos_tiles_random_props_01_63": (
        (366, 470, 79, 233, 28, 1, 128, 256),
        "ac70957710061a1c7d7dc1e478d7b046fe5460033559db2f8e69c6f839d8ef18",
        "c88068c678290367614ec457e7ca23f45d1d6cf0258cb8fb4cec631a51df7e62",
    ),
    "melos_tiles_random_props_01_68": (
        (182, 669, 79, 113, 19, 121, 128, 256),
        "9ad4409a19c1ed9c8d153da22b122047fe2e2bdf08c7847295709378fc964c9e",
        "3106c97d9f71296f6c698c97e072030b7ce1477b6c9d3e79607d196533695fc4",
    ),
    "melos_tiles_random_props_01_69": (
        (528, 465, 78, 112, 6, 129, 128, 256),
        "cf3a2d35f4cd6107303a65262a5b332ba8d8a6cdfcaed0917a036926abb549cd",
        "8331c2cdc75da3cec46b0d3e1a1f8c0c72cf3785fc11c3616fdd2d076451686d",
    ),
    "melos_tiles_random_props_01_70": (
        (84, 905, 78, 112, 42, 129, 128, 256),
        "9a645d0d1a91a33dfd14dd362b56c05bb3d24c241595ac30990b7172e85fb3ef",
        "25d4d8f0ce5a59c5eb9e0bca5da3b13f0685bed95c7bb56acee556e2b9fa8184",
    ),
    "melos_tiles_random_props_01_71": (
        (447, 470, 79, 113, 28, 121, 128, 256),
        "a2d61cd77dfc542fcd926526bbee9fe370b4bd07b5fde8a4e26d845d37d52b6a",
        "9272a875e2db37c6310a2241f315a8cf2f77ab52bb1aacdd111aa95a7bbdf3ff",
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
