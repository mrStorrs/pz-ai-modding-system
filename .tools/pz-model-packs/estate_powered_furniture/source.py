"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_furniture_light01_10": (
        (425, 752, 96, 165, 6, 78, 128, 256),
        "d1a924bafc8e7ffd41c2e188e849e9c96db472c568a2a434689ffbaaaa9b29c5",
        "ac4034b53135cd73ce39c9ef644ae5c945dd48ac8a61cf4439183b21ae81a9ec",
    ),
    "robin_furniture_light01_11": (
        (640, 591, 96, 165, 24, 78, 128, 256),
        "2a51589e910640bea639a685e68a4afa9ae0da5adf8aa86e740bfe2df63f279e",
        "d8563be29c19b7d19eb1bbc6780489379c5d8216dcabf51e71a233360b86580f",
    ),
    "robin_furniture_light01_16": (
        (625, 197, 108, 205, 18, 41, 128, 256),
        "84f5a74c6c072fea344f1b96022159f7eeb8cceda029e21d03b5800f5f9f76b0",
        "cb33097484ea83222df87b7104123c884f713d266570de2458baec7445c5ce03",
    ),
    "robin_furniture_light01_17": (
        (514, 0, 122, 191, 0, 62, 128, 256),
        "61a97ef3bfae89994c086748742327b8f6b11416844cbec0b5c14e71cfc805f7",
        "c3296ef183c93a6e282fad4b5e40fa3ea2feadfd2fa7a62c9b5f4c5dab8526d1",
    ),
    "robin_furniture_light01_18": (
        (753, 144, 108, 174, 0, 79, 128, 256),
        "fc30ced211450ab344a91a924b5e617b3f93b7163cdd4d4b4891ff2d30c87a34",
        "4691f5d120a2b833401c656ef110bb4dd3c26aae272c1abb888b8cded69dc5da",
    ),
    "robin_furniture_light01_19": (
        (863, 207, 108, 174, 18, 79, 128, 256),
        "14afcc2bba5225aafb41b113b8ab12ec07fa48ceb257caad3ad224f84846d6e6",
        "ace4005bda704184c06472978c0a99527ad83f7695224884520e2908d848645f",
    ),
    "robin_furniture_light01_20": (
        (386, 162, 122, 191, 4, 62, 128, 256),
        "f7370491d940e0b4b1d775369a84282ec32c557b448f23657b6fc59c168310e9",
        "1b2cccca2c3ecdca097a914d73cd730731e9b9f712fd2b05299abe9e385a6dc6",
    ),
    "robin_furniture_light01_21": (
        (866, 0, 108, 205, 0, 41, 128, 256),
        "b5c94e059c588c8b7c728b63d92216082cf5e67bf5502f1b5b120b049722bb82",
        "c3871a0c76c517f34b63500e2916af7fb8ea45a26fbd5ca5ffe2f57e9310975f",
    ),
    "robin_furniture_light01_22": (
        (386, 355, 111, 142, 5, 100, 128, 256),
        "2258487a697fb8f5e0e84e62cc2ba93b8308f2634513ae757fc524987730601d",
        "97e0b85822fb29ed9b5a73420e7a2cb37e27857dd6d85d962f5961ed432ff91d",
    ),
    "robin_furniture_light01_23": (
        (753, 0, 111, 142, 10, 100, 128, 256),
        "c689da46c1e21dfdbc7a945973320233e1a3e31819bb597f376699cec9775754",
        "62b5b37a68e01374877921723d51c21699b4aabb24ba4b30da93725ef212857f",
    ),
    "robin_furniture_light01_24": (
        (600, 404, 98, 185, 6, 58, 128, 256),
        "3dda5d504e01b403d9e7e25a99dbf3e0c3f95bdcf9db2998ce07e3b79e2a6160",
        "d76e69a27c4ea5f516433db1d8a0eab68870cab94eb0ec35e22aa7734826d611",
    ),
    "robin_furniture_light01_25": (
        (619, 764, 90, 158, 9, 86, 128, 256),
        "d0bd2ea50548da04ee5ee6863b148311657866836c7bd687ca73da294e6064a7",
        "88f764feee0a78b10aa0339af961774cfbe75de7f07f69289690668a6cf51002",
    ),
    "robin_furniture_light01_26": (
        (832, 549, 90, 158, 27, 86, 128, 256),
        "d3ce702b82f7821210567b21ce080b9020bfc236beb0e2e81052cbbeaaecb5bd",
        "c8ef12f9a9f959461b057563e31f82e1198b72e28c93a271541e21a1acfd176f",
    ),
    "robin_furniture_light01_27": (
        (325, 688, 98, 185, 22, 58, 128, 256),
        "436a1e35469069ea73dd5ae23fc2feb4dff22781974b0684c03847067f222f96",
        "6197b36f9049de1e0a43cec46d09e008e04a8eff4a89d3fc50410c4b818bce56",
    ),
    "robin_furniture_light01_28": (
        (735, 320, 107, 190, 13, 60, 128, 256),
        "0d844980a39e36141062c1e676ee48e13eea39c9d73c7686d028f82eafc4a169",
        "a809d0c0186ad840e8636cf0e4823d83be47e0b68fe3afbac6c390cb700b027f",
    ),
    "robin_furniture_light01_29": (
        (638, 0, 113, 195, 6, 57, 128, 256),
        "4da2d3d7a2208f1e7767a3a1aa75b6db340cb80edda88c7255906b4ef3db80f0",
        "c1f02c0bc1ac43fa4fd4e8eeeed8db2abb90e7eadbed983fd424262129eb63f1",
    ),
    "robin_furniture_light01_30": (
        (510, 193, 113, 195, 7, 57, 128, 256),
        "2cbdf5ba566d0b7ba625883adb064d0f569ed2f9cd113391ad9c32763ae0d401",
        "6b9f301c7d63b9c8c8cc4c19da5a41aa38bfaa694d2f73f9fe5eab134ec8a8df",
    ),
    "robin_furniture_light01_31": (
        (0, 509, 107, 190, 6, 60, 128, 256),
        "60b502b944f2b4b392262eccf405dab79c8419dcaf89542b280dd70c502001c1",
        "22d491b2bfd64141896ff8f6e8647ecac49daa4c12f641c6c5d2566122bd7836",
    ),
    "robin_furniture_light01_32": (
        (109, 509, 107, 189, 1, 57, 128, 256),
        "1560663b3baba64c20f033c145e846b4021ecf2c6b393fdf72a874fd245d92c1",
        "d3d2a9c7ecd1a8f6ed31453ddb24a98f8e689fafb1672a11e53545e3363d3028",
    ),
    "robin_furniture_light01_33": (
        (232, 384, 107, 189, 18, 57, 128, 256),
        "70c2009320655fde824c83af0c3760d6b96a9ac6556b3d2fb847bb83e0803767",
        "b4263ad8d4ba66ceff96cd44b54f42becbaa71445b97a8e6eb50b3778023df65",
    ),
    "robin_furniture_light01_34": (
        (107, 701, 99, 187, 3, 56, 128, 256),
        "658f6ca5ce05ea010d79bd81e847b20ae3a18ed98038318ef425819ffa124fc1",
        "06bee4c9dc159faa082a8b73f0c4d73f3aea2163393ef6f8bd575c277ff0850d",
    ),
    "robin_furniture_light01_35": (
        (341, 499, 99, 187, 24, 56, 128, 256),
        "4d38562a687a5ff201b34835d2b56cefb8bd48b52a393bab641c022b96c4ba6b",
        "3fcbd457596ef7360d385844c162ffcd8a5eb787a759073e1eb58f6800e9d39e",
    ),
    "robin_furniture_light01_4": (
        (422, 468, 94, 169, 8, 76, 128, 256),
        "049e27e52c63ca9503a5d2fe1dfd572698b1e6ae0006f671900ec159f8029853",
        "9c5082019993050c40605f01696e0e640fcfeeb19bbb85315885b019e864936f",
    ),
    "robin_furniture_light01_42": (
        (0, 230, 126, 160, 0, 85, 128, 256),
        "6f4cc3de895bb773f320f768829e9efe93317aa3b8fd1ee27f5429904e6f3d21",
        "b533c19b60c8a97f1cd310f5a774a820e8afb9305eb37986c73a88bfed938ccd",
    ),
    "robin_furniture_light01_43": (
        (130, 222, 126, 160, 0, 85, 128, 256),
        "31865bb828bfdd43f715da00ef599b1741dacc3854de16dbabd3754fbcb6d411",
        "bb28220d78b9bd6622a815a9e4ddafa2921da82927888a5bfc549a5904342936",
    ),
    "robin_furniture_light01_44": (
        (258, 222, 126, 160, 0, 85, 128, 256),
        "d18afa8164d67aa0ab9fe45be7a96bd528a6463f703aadfa8fcbf0296ee2b82e",
        "9c517ce741a87aa3b6f8c52f3ee7e9ff5c4150ead2e82f88c704af0fc0fc6646",
    ),
    "robin_furniture_light01_45": (
        (386, 0, 126, 160, 0, 85, 128, 256),
        "0f5ac1b13146c1e7b908c7b67f3e1185268ab62a5d9ffe7b03a942874f9d0b43",
        "4fc11d76e2bc65cc7e65b09b95f6bda88378b841a25991bd08eacfc9557a66d8",
    ),
    "robin_furniture_light01_46": (
        (107, 890, 93, 129, 17, 119, 128, 256),
        "850ab7a840ce2d6277ac791ee7e3887d0926e947f48465e3e37db07246906f21",
        "709500e8bcc9e511b2f0a1d20e99ae1d7257d658938960e3a269cc1c517c843b",
    ),
    "robin_furniture_light01_47": (
        (309, 875, 93, 129, 16, 119, 128, 256),
        "71cba7a929bfcbaefc94117f6d3918468a0e25853698bfc0b1776e50b36dfb66",
        "25b66ad5f10eaee5061c8c9184574d67e756e1e3c9e85bd9b86298976cb5a863",
    ),
    "robin_furniture_light01_5": (
        (299, 586, 94, 169, 24, 76, 128, 256),
        "0fe39594d8f348d5b4767a738a398921394fd27afb7a55d8ec06d9edaf2153cb",
        "00f2dc6cd681c94e04076d5cb1420946978f49721a2ad851a0688a110c0e18da",
    ),
    "robin_furniture_light01_60": (
        (582, 930, 83, 72, 11, 100, 128, 256),
        "91c7ccef9b6e552222a9a353e133cdc2ebf72a5faffa628c19884ef052ff7376",
        "3f82914f6c442626c3026bf1b2c6a2264f8e08b52d034aa83e2f53c43a7d3741",
    ),
    "robin_furniture_light01_61": (
        (924, 625, 83, 72, 32, 100, 128, 256),
        "52da0727bd40a0cc82d795defcdfed96c2f47eed100a627fcc2d67625b22c8c8",
        "ff2b829c77c23a86f326a97a52490108682da19283c41d762a15f03b6aae08a3",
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
