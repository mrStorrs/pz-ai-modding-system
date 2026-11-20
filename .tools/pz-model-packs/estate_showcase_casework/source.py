"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_decoration01_14": (
        (962, 384, 58, 82, 6, 37, 128, 256),
        "d0619e50089571221d67a11deb4b9bd6f741edabda01307abcda4929e82a5421",
        "84b9ea4d7ad76a836f5e94de9098ddfb00323f6c28d378cb7290d5257e761965",
    ),
    "robin_decoration01_15": (
        (962, 299, 58, 83, 63, 37, 128, 256),
        "39e8c08e42915349d5daf65f8cb102ea81ec403e8ffebf171e22d31cd467ac9f",
        "07cd9b4f69477692c398d2a4ff73f07933bbeb09f88e38456ca56e099e5fbac2",
    ),
    "robin_furniture01_16": (
        (636, 118, 111, 217, 6, 30, 128, 256),
        "065eb334b1880d5066160ddf53483af24b79229f929803fa3c561091e95fdc90",
        "cbbb4a1b69d9af9f1f1318ae724779f5b967e6fd4d53ab0eb92524e230d7501f",
    ),
    "robin_furniture01_18": (
        (366, 282, 107, 215, 13, 32, 128, 256),
        "cc314d32fe6c6f6a0f8055f7078981746c5438a2ea3ae71642ef15af7967ca82",
        "90eb786a95aa2500bd41bae97364a37bc4f9903852a2752ed74ee7b561675ee6",
    ),
    "robin_furniture01_24": (
        (102, 803, 98, 176, 7, 70, 128, 256),
        "47ab77aa1107be24852c81c872f501595574f55c6dcad4b8ac8a1fc72bc6a6cb",
        "77d5fa9432d00aaa00c0e0f99ea9a95b9e27d5559ec8985479955ed5e0da97f5",
    ),
    "robin_furniture01_26": (
        (413, 499, 98, 242, 21, 4, 128, 256),
        "9ad4d0e3bcdf162dcbc40e6545bc859e6d6aa408221d267ffe45b0bb42366e23",
        "0226e6a32d434988d189570819ce4e7a9f0f14efb3c658d7a02a1293c600f2fc",
    ),
    "robin_furniture01_28": (
        (205, 715, 98, 176, 7, 70, 128, 256),
        "99167c7e6ca27654eef0b9d8fff491b8b6c92dfc829fe3c1d806699222652335",
        "77d5fa9432d00aaa00c0e0f99ea9a95b9e27d5559ec8985479955ed5e0da97f5",
    ),
    "robin_furniture01_30": (
        (0, 839, 99, 175, 20, 70, 128, 256),
        "58a57510a66fa18e992a8ce2f7ee3e2452abcd9f17164ddc31e35085a2c14db8",
        "0226e6a32d434988d189570819ce4e7a9f0f14efb3c658d7a02a1293c600f2fc",
    ),
    "robin_furniture01_52": (
        (129, 0, 127, 200, 1, 39, 128, 256),
        "312db6a79381ddd9690cd986556bc78992ef808101dc23b2167b2b52f976dc85",
        "5e195652891005442d3ab9dd9835c35f2649007d83c891c9643c81c3518b4979",
    ),
    "robin_furniture02_14": (
        (386, 0, 121, 142, 5, 83, 128, 256),
        "2afebc5c4b96af9419d11deb564843095b93fa651f1195f70b1c156a86bad93a",
        "d3b6b98d1d6d3df58dbcdfa62aed6e8bc1a87167288f17f2b7d03038075e2800",
    ),
    "robin_furniture02_15": (
        (258, 130, 121, 142, 0, 83, 128, 256),
        "57989320d48e9c935f49ab78f2409c8ab29b342bd01e8ca43ae153dfdbf5cf26",
        "117a91e80a90982d9395862f3246e211521cd1f6a3537ee77bb6e9b104c28629",
    ),
    "robin_furniture02_52": (
        (118, 314, 113, 181, 3, 69, 128, 256),
        "2ae6135c761438de0e5a3f4d06ed94184f3e49280448691d768039d69afb6b49",
        "e9c7311ebf0bb9b66565ceb149bc8a42d67f2f4c1059175cd3537a4008397c11",
    ),
    "robin_furniture02_53": (
        (361, 227, 105, 175, 4, 76, 128, 256),
        "0e49e0cecec0ac18839f1292fdb109c93102adab6be9aa52d5412ade97fa600e",
        "4a775a18d8956f98a86247814421de21a1a644fcfab8ce12269805157532c22e",
    ),
    "robin_furniture02_54": (
        (501, 0, 105, 175, 17, 76, 128, 256),
        "da4499568ffbede198d0e32edd2be2adcdfe02a08afd144a3ec553ee67e8b93b",
        "8d01a80f750c2c81e1cf7d60720453e83ac567db036cff70d7d8bd0c4efb2c0e",
    ),
    "robin_furniture02_55": (
        (246, 227, 113, 181, 10, 69, 128, 256),
        "5a67c6d445fdefb002789aa85dbcc690e3d677c57cb1012bb0e345585b720806",
        "53e473b2f17a76451e0edb1f7a4125979ee37e3846ac0dd419def97b1a272afe",
    ),
    "robin_furniture03_10": (
        (0, 242, 116, 189, 3, 56, 128, 256),
        "a53381e01587067983b767d02f0f78bf03d0ed81954679ea1652ee296b9f3c77",
        "f346722834d5a7b648b08dea37552b73b65b5244fa596ce508d7752a0d8938ce",
    ),
    "robin_furniture03_24": (
        (608, 133, 103, 187, 3, 57, 128, 256),
        "444b0ded9b88091d591f1eb3a92defb6fa0f7df819ba38bea0a82af11ba3b5b5",
        "af41623ac2e1c5f3973eff929f3dfe8c364699a9e0f25e7409bf3b10cd715e51",
    ),
    "robin_furniture03_26": (
        (573, 322, 102, 183, 0, 62, 128, 256),
        "736728d373837fd8ac5a5f14ce0133491ea852d645098a4bbb86237c8e4a8006",
        "58ac9e37100f09be05ede57b07fd80f0def12dde3507ddfc191cb44d983fe5f4",
    ),
    "robin_furniture03_28": (
        (820, 122, 102, 183, 24, 62, 128, 256),
        "36371533ac31f8db65826e321b5e39d52a481460ea170fccd80423f44a4de18f",
        "83a42dce8d08c2f5b28a0482a8c7f71329e2114366956ddf6c55d53a5a9f9c90",
    ),
    "robin_furniture03_30": (
        (468, 310, 103, 187, 20, 57, 128, 256),
        "0a10f356f877a7ef9e912c3920e27c0d57d5baf9a5e12b898f0d6fd2c308289c",
        "d4913f1b1d3257d12696ebe442a11236e4eb56393a76f7a6032d94b270c0f19c",
    ),
    "robin_furniture03_32": (
        (0, 627, 92, 96, 7, 147, 128, 256),
        "777554ed01db57379b892f38c256d972de66497c32419eef31f76f78f7b88ebf",
        "6245e8f70758ddd09f4353c64f497d8df0c9677283f9af853564ed083ca5f593",
    ),
    "robin_furniture03_33": (
        (233, 410, 92, 96, 27, 147, 128, 256),
        "2b16789f3fed4f7f3928ace861bbcfb00e2f87f5a0e2fbae691a470a4114d495",
        "fbc5cf38788abe1d61808a31b885c51e35541647b5beab150f0beefee2bab8e2",
    ),
    "robin_furniture03_34": (
        (361, 404, 99, 103, 27, 150, 128, 256),
        "287991e3d866a922b79bcc32512513eed2836f1a11053f1d9aa87122119cbc82",
        "00d2df5735049ecfd251be10185114d070ced3e59a4145ef3f346da53282ee08",
    ),
    "robin_furniture03_35": (
        (865, 245, 99, 103, 0, 150, 128, 256),
        "8f53b17b45d055f59267ed5cf2c7dbc9e98ab923ecb9fb6cb4def0e23c52d883",
        "bc8e031fece1aa29d7a3892eafdb7e8cae4af014caa46eee0af61ef8fe974801",
    ),
    "robin_furniture03_36": (
        (715, 0, 104, 125, 6, 124, 128, 256),
        "ee1dba1fc2724c96530abf18c8cbccdab58d7b10475d196b1d87692b3cc5ec49",
        "bf1a10c6477c4038581c03de7aa6e6fc264624e7fb2879f5a68c8dbf0501b8d5",
    ),
    "robin_furniture03_38": (
        (555, 198, 104, 125, 16, 124, 128, 256),
        "41637f34faa6245242cd7e36f37f72da425525cd274782f5801a50ee02aa7044",
        "bf1a10c6477c4038581c03de7aa6e6fc264624e7fb2879f5a68c8dbf0501b8d5",
    ),
    "robin_furniture03_56": (
        (448, 335, 104, 125, 6, 124, 128, 256),
        "ee1dba1fc2724c96530abf18c8cbccdab58d7b10475d196b1d87692b3cc5ec49",
        "93f1fc4ce9a51b519e2a479b8db4817b8693cf152913422d7a5cf391dc10319c",
    ),
    "robin_furniture03_58": (
        (821, 0, 104, 125, 16, 124, 128, 256),
        "41637f34faa6245242cd7e36f37f72da425525cd274782f5801a50ee02aa7044",
        "f204bbf781c66b83649989835986090b57d59abc84ddc1d98152b25a51353198",
    ),
    "robin_furniture03_60": (
        (715, 127, 104, 125, 6, 124, 128, 256),
        "ee1dba1fc2724c96530abf18c8cbccdab58d7b10475d196b1d87692b3cc5ec49",
        "ecb5b37878223283e37fe6ef853c78f129866d04665346760a1386a39a29df70",
    ),
    "robin_furniture03_62": (
        (555, 325, 104, 125, 16, 124, 128, 256),
        "41637f34faa6245242cd7e36f37f72da425525cd274782f5801a50ee02aa7044",
        "8ca4cd0b75e9e114797a4b0417250ad8641fec72767cd12907f591a364b92ef3",
    ),
    "robin_furniture03_8": (
        (128, 123, 116, 189, 7, 56, 128, 256),
        "e393a9272ea59db670aaa5f66fc74688b7e0f3aea7ed8e551f0f6d22f092f24f",
        "80c6aae7386c3c6220442d1850aab289b4b136caf8c9607d7d52b7b8464935ab",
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
