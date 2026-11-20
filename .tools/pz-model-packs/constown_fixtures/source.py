"""Exact original Constown crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "pineville_industry_40": (
        (939, 902, 25, 104, 21, 114, 128, 256),
        "1c09065f3d75597a1f7602c4fb54c1da9768718a08947174c953ae15d5953453",
        "d356183db3b9ecf3c452fe3014fb505513ce54ac67ec8e885e3ba92c806ec3c5",
    ),
    "pineville_tiles_03_24": (
        (525, 625, 40, 148, 25, 70, 128, 256),
        "23e8fa935267266ce8711799ec347cec33260330f4156ef2fed6a4420f7d7961",
        "477c248dc366080955566a52ddb4834117f9c9f00bce20cbcae16741a45850b6",
    ),
    "pineville_tiles_03_25": (
        (736, 494, 40, 146, 25, 72, 128, 256),
        "53c3f44f43881fc4a4e1f4cd3a1808896db157ed12122ea8560063b84a939489",
        "a76ebeadf21a9d8f7bab4bb6cd329b0aae76332b0c8c38950c3555bfc4e0bed5",
    ),
    "pineville_tiles_03_26": (
        (605, 561, 40, 148, 22, 94, 128, 256),
        "23e8fa935267266ce8711799ec347cec33260330f4156ef2fed6a4420f7d7961",
        "76af48d963b6a80e6dcea1ee9ed1305a34faa56d144210c65f693d8b4ae6b203",
    ),
    "pineville_tiles_03_27": (
        (689, 529, 40, 146, 22, 96, 128, 256),
        "53c3f44f43881fc4a4e1f4cd3a1808896db157ed12122ea8560063b84a939489",
        "cfe30cc0220630fc3fc8b5fb827ffd86b317fcbae0cb27203e66bd9439183fba",
    ),
    "pineville_tiles_03_28": (
        (849, 340, 40, 148, 65, 70, 128, 256),
        "23e8fa935267266ce8711799ec347cec33260330f4156ef2fed6a4420f7d7961",
        "38f6c5880593505550670c0c808ef26a440cdcd25ae1b7807c17c70f23b2cfac",
    ),
    "pineville_tiles_03_29": (
        (778, 494, 40, 146, 65, 72, 128, 256),
        "53c3f44f43881fc4a4e1f4cd3a1808896db157ed12122ea8560063b84a939489",
        "d0b71b6e4689a561c23530ef4548991254e81a6acb033b38333b1d7c9c28ecbb",
    ),
    "pineville_tiles_03_30": (
        (647, 561, 40, 148, 69, 92, 128, 256),
        "23e8fa935267266ce8711799ec347cec33260330f4156ef2fed6a4420f7d7961",
        "44cfd36be4b6b63b693b384bfbd27f0538dd1106d65ba0e7eb2da83de8c17ab4",
    ),
    "pineville_tiles_03_31": (
        (820, 494, 40, 146, 69, 94, 128, 256),
        "53c3f44f43881fc4a4e1f4cd3a1808896db157ed12122ea8560063b84a939489",
        "97806f0b073184211bc80c659601671f5f19a029a7b688b2c9dabc5818826295",
    ),
    "pineville_tiles_03_32": (
        (689, 677, 30, 119, 82, 38, 128, 256),
        "1778edf719fe68d979a0442d393141fa04b2acaf71a17653494bea3a2d1f1c8b",
        "0b63aea7d76396146147b657e71c8434984e55fc2a209a7f53d1132360b7a999",
    ),
    "pineville_tiles_03_33": (
        (645, 711, 30, 120, 21, 38, 128, 256),
        "092f86d79cef74cb652275419c156834a37bae064ac2368ec2dcc5d8f039e7ee",
        "725762c3609fd7ae69a58619969713d91dab4aca69201a1044653462d9c81353",
    ),
    "pineville_tiles_03_34": (
        (731, 642, 30, 119, 74, 38, 128, 256),
        "a6039d55eb0fe7f2bf324fb3ae32968f4d708bcfe19a212345834940ad6d5086",
        "8dff4fdf433a48169726c41c27318b9107a3c5de74a725ef374ba9f48ea4a5a9",
    ),
    "pineville_tiles_03_35": (
        (862, 490, 31, 121, 18, 38, 128, 256),
        "a26a62ebaabbf8beb7151cc51946438417afb0804a694bb7afa26a39873d52bd",
        "0e69e8fb8cd5a50c3b49ce8853ffb8e1be665f27b2b7a1879edcc16937cfed82",
    ),
    "pineville_tiles_03_36": (
        (607, 711, 36, 121, 72, 38, 128, 256),
        "35067e89e0217955f0f68555bb0246554baf8113848020194d818e1389fbf60f",
        "f0c9ab55a81269ece0fc4432d957f9ed47cc7681e90e8b9fc9e5b5a49bea3891",
    ),
    "pineville_tiles_03_37": (
        (763, 642, 29, 120, 17, 42, 128, 256),
        "56b00168da4c549306cfeefd642cee6d912699c16a6e3940f216f6fd788cd9d9",
        "b506b47209b97a3b728ea497414e5c11d00a42a92cc3d946044fd8825e81f82c",
    ),
    "pineville_tiles_03_38": (
        (396, 448, 72, 94, 29, 151, 128, 256),
        "fba5ec2e670b4b8a96366accecab3a94f864196a615e9474c6d6464576f7b770",
        "1e8681517a853c7cdc0e1f625eeffe72c0b88a955af4751bc12eb509dfdbb41e",
    ),
    "pineville_tiles_03_39": (
        (99, 699, 75, 91, 33, 153, 128, 256),
        "205b8789d195406610cd82dd637bf0112e5aa51560aa3320c7666e3b945e403c",
        "eccfc8bf8caf4f8ab457d82029d1a5022e873783301bc119fde2a9499c4ce73c",
    ),
    "pineville_tiles_03_46": (
        (276, 689, 67, 91, 26, 153, 128, 256),
        "3b8bfa0c4830285886e410569e500e340acf64aafce1cfa526df88b17a43b6e9",
        "aa9594688ffddc1e88dae979b312c3d6f4e5662ed6dfbc23a03c6380c4b69d7f",
    ),
    "pineville_tiles_03_47": (
        (176, 767, 68, 88, 35, 153, 128, 256),
        "ec19de6f8dbfe844334b3e78fc5b2c1983517ea8e6386bf5de57975c6a3ca9f6",
        "5e086668b0693d6a809dec9b804e2502ac72a24f8d71f96e004dba6eb885dc3d",
    ),
    "pineville_tiles_03_48": (
        (0, 506, 97, 243, 12, 0, 128, 256),
        "28b3b711591f33612005e34e1aecce19fb2ee6f2888069d5a43540d261ba50e8",
        "97e83016fa21c5758c2c108fe15f5070e31fb6f4dca1f377c6e9c679c21b3790",
    ),
    "pineville_tiles_03_49": (
        (750, 248, 97, 244, 18, 0, 128, 256),
        "8da43ab5575f4e4c1243f1f0100f5823c4cd73c6835b802053e35bd23e1fa5c1",
        "426e11e49258dfad49fabc7bd4506ae522f5844add1ee3947b49d9f2b2b8cf62",
    ),
    "pineville_tiles_03_50": (
        (649, 241, 99, 106, 22, 142, 128, 256),
        "36b79eef72176fe546f061c5dedb83746582fedb5a9bb0b24efd41f837433f3e",
        "1a58aedcf3e7a228dc58cf703bb073175da6f1cbf9a9536a473b82f08b4be779",
    ),
    "pineville_tiles_03_51": (
        (766, 140, 99, 106, 12, 143, 128, 256),
        "48909e2f984cb4f9facd4f105722dccffb66a9e3873c68f208ec76c2dedcf81d",
        "41616b5b5bfc73617138f9d931b0a720c3d9ed4b0d658d1a4f38c0758dfa8e7a",
    ),
    "pineville_tiles_03_54": (
        (260, 253, 128, 111, 0, 109, 128, 256),
        "64391646e4478421cafb1155c6285bbcedd5ddaa88e20f0d8d97063fc9b11ffb",
        "99fa20f9d3f30375e006bfca32c51a2a4f2943642b51d8b293ff3605a01a2eba",
    ),
    "pineville_tiles_03_55": (
        (539, 538, 64, 85, 0, 121, 128, 256),
        "627c42383f6b4a78ab3983c33eebfd1bdc51ca15252d16e5cff39a25cac92574",
        "2b597f99f4b00212769a756a1db4e3bc170d644dcdaadf6d4884929fa80ce9e7",
    ),
    "pineville_tiles_03_62": (
        (687, 349, 61, 86, 65, 120, 128, 256),
        "5c00e9ca2607f7d06014ff49ebd2f7d8a9d0e203e556533008bc778ec6a17d40",
        "634e8b599a12a7e6d8b046f3035a76594fbdf4617791f4b5a11d2e9f54f41c80",
    ),
    "pineville_tiles_03_63": (
        (617, 448, 64, 111, 62, 108, 128, 256),
        "54b6cbdb27c1a88bfb10c7ec01f889c93c362ebbaad29c997ad42940bcc164fe",
        "7ac53adaa4ac09069ce5ddc90a8c3f3078837d08bf5a1b3b971c9eaa51be65c1",
    ),
    "pineville_tiles_03_8": (
        (520, 0, 128, 99, 0, 157, 128, 256),
        "24b6d626a821399c93fbca0aa48f92d2d6fb546d788f7f9f5ea6a621f5ab90e9",
        "5d5af2f6e4205523d9c654a737f2cfea6f2ffb5175a71242b10925a5172cb29e",
    ),
    "pineville_tiles_03_9": (
        (390, 202, 128, 99, 0, 157, 128, 256),
        "88a2412c10b1d2d9fe05da24496e1a18f0fa5b69e4840360c9e554fab2e4b184",
        "d7f1197137b839ca830aa93eb6287a62b5427ee056811a7318fa9bb6641f41fd",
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
