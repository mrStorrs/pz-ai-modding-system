"""Exact Grapeseed artwork and source properties for the selected families."""

from hashlib import sha256

SOURCE = {
    "grapeseed_deco_01_16": (
        (0, 611, 67, 221, 31, 23, 128, 256),
        "76ff5c09d3e355fd82c5dbab4544c8b0be79637df6b44a1f976b393677bbf81a",
        "1dd4241f0df01a7cd6fa10b0f2131020891d476b214dd93b29c6815832599d72",
    ),
    "grapeseed_deco_01_17": (
        (208, 589, 65, 205, 34, 27, 128, 256),
        "3a0b060dc05885ca3efd9ed44fcc39ccf9ac6c57865c2fcd5f1fd42eea5de0b6",
        "7534979b6a0e08c88a75851600679fe7332eacd625bd300ef1d23faa210ea2db",
    ),
    "grapeseed_deco_01_18": (
        (891, 198, 68, 221, 39, 20, 128, 256),
        "d84469c940c14760d5d280e71e28c8a0dc16fb897a487ff1d058bba7b2342b66",
        "ba6df3be24582f3a8b13f8033147f2ed74e70fcbe7f265cba084a5abb39a66ba",
    ),
    "grapeseed_deco_01_19": (
        (137, 747, 64, 205, 43, 24, 128, 256),
        "76d0a970205a426e4af9cf183a75b969ca6e0f2b5fedd13b349f4675363b00b4",
        "85f4917121514d929feb45e2526c826516be66bd70bc0ad733cba351012455fd",
    ),
    "grapeseed_deco_01_24": (
        (577, 215, 69, 222, 21, 16, 128, 256),
        "616b66bce5e6d2743bd6a3147ce46f4ba4a6003efcecb11065f7e897d162c01e",
        "89b4e936cb87b95acae677d04c72bbbf56da5702d050cea081fc43ca304332f5",
    ),
    "grapeseed_deco_01_25": (
        (742, 454, 63, 205, 26, 21, 128, 256),
        "248dd3b3340f70e9034c820f612869610acfc17e0d12e9c0e9c98369058fc8b3",
        "23e91e6f77ca424661db956dd13f41245e6897267b09ec80f0f3539dc14f670a",
    ),
    "location_gas_paperco_01_44": (
        (413, 514, 69, 205, 22, 20, 128, 256),
        "dafac4e31cb1e3cbd51646926d2de796f898177bc76c335e5d7aebeba044b0fc",
        "a95a9c2a70ca604588e2f47714f0f8e13768f5fbab304d1d44b92efcb284aa1d",
    ),
    "location_gas_paperco_01_45": (
        (465, 757, 63, 218, 27, 19, 128, 256),
        "ac252cf0cb3654a33e8d8931293307521928c055bd2fa622b607334ca6612713",
        "deac6c1302f45b6eaffb7d6803fcf9082872a3e7873556191a4c3f1289734945",
    ),
    "location_gas_paperco_01_61": (
        (329, 677, 66, 210, 49, 35, 128, 256),
        "5a8f8f530a73960e0c73024ef661486292ebc4e78b286eb4e504b4ae0826b117",
        "95f7c1b841773631f0e0807871dbfd66ffa663c004a752141770a4e74eb3f227",
    ),
    "location_gas_paperco_01_62": (
        (555, 483, 66, 207, 51, 29, 128, 256),
        "3fa3cba236c073e8e92ed879c233e3f15c7ee886a4ddf003a84b5dec9aa4b159",
        "941c95d266a78a0095d6f532565b24ccca4b8ffda31ccd9341222651018ec06a",
    ),
    "misc_street_details_01_0": (
        (623, 623, 63, 192, 18, 61, 128, 256),
        "027a83da927775e49e94345d47baddd3e6544e6a7c1704e9844cadf8855c2283",
        "abacdafd5802ddcd8afda2dcfa33dc36b1892dac8e4c484bb77909e66c523ad2",
    ),
    "misc_street_details_01_1": (
        (990, 249, 31, 167, 50, 63, 128, 256),
        "b9792e6c27facd344138807961135ab3d1b478e60fe3bfcc06d55e2add7fe3f6",
        "c6657dc61b3d74fdb05bca2c7e73f91b6b0e52b82a6a8f87d07885cfc1e7cd5f",
    ),
    "misc_street_details_01_10": (
        (920, 668, 40, 147, 19, 69, 128, 256),
        "79155dc7e6a5b2f87b45b1cc3771484cd7e94f9e69d683a69acf3d174d2fe867",
        "f967a89ba67f9ff861d6714b532c7026f292f4b8e53e258ebbd069cee6993634",
    ),
    "misc_street_details_01_11": (
        (793, 775, 40, 149, 65, 67, 128, 256),
        "72e50b6d99f95c63a3a1315a9493ec03f41bddf636d386d026357b45c2627d88",
        "f967a89ba67f9ff861d6714b532c7026f292f4b8e53e258ebbd069cee6993634",
    ),
    "misc_street_details_01_12": (
        (962, 763, 34, 146, 20, 70, 128, 256),
        "b1ef1ba322cbcc7ec132521c93eab4d645b563dcc6f47b147b226dc73855b135",
        "a42ecdd38a855a36d614e9b60aae5214c3879b5fc761cde3fd6bcf38098c3431",
    ),
    "misc_street_details_01_13": (
        (875, 795, 35, 146, 65, 70, 128, 256),
        "d9c073e98280ac7feaa267050d5ef8b95a60c474fb763960a1bb9ed277bc7c53",
        "ea6d71bfc9172b6c0e21e92ee3159be64ef6fc9bbb961c11a0ec1ff85cf05041",
    ),
    "misc_street_details_01_32": (
        (472, 222, 53, 134, 35, 93, 128, 256),
        "089b568eb41258e97fb7f4847b995da9c385970af111be022a3eecd7013adb48",
        "9848a74337bf3c795489adc29f6f2b01487490a937d4487d8dba92340578665f",
    ),
    "misc_street_details_01_34": (
        (670, 0, 53, 136, 35, 87, 128, 256),
        "dfe084d5d762f69ffaf9077f267e554680169649657ad6c9dadb2e82b8ddddae",
        "b09ad6c15eecc98a38d3bb97b932cde8347dc041d4e33b03ba812600f1c8e1a2",
    ),
    "misc_street_details_01_35": (
        (725, 0, 53, 135, 39, 87, 128, 256),
        "52cc2f656a6ad036c8fd63f230379b4a656503e8c9de5ec025b382ac4efefd4e",
        "f43dde2ad950ec29010cd1b58edeb9b6f23e3617345bc95d2f5e3eab0eaf607b",
    ),
    "misc_street_details_01_36": (
        (839, 156, 27, 145, 70, 69, 128, 256),
        "d174c1084272de444303debb9b94bf1fd08191693ba537f9da52472b26f36b7a",
        "aff3826a5102acc727870bc84a3e339232a8e2b6411170e8c6749389a9750a10",
    ),
    "misc_street_details_01_37": (
        (762, 241, 27, 145, 30, 70, 128, 256),
        "96ee92c5d254bb1f5b670acb9cf39dcef0173767375095ac2252174e4688e5bd",
        "65946cc63ee675ee67f4fae094b61767bbf9731ef56a48423e15f2bc57353f2a",
    ),
    "misc_street_details_01_38": (
        (598, 66, 61, 116, 12, 114, 128, 256),
        "11c3c717c2faba789918b7094c24ef78bc16e411e8016e54ddd8d0b43803dd48",
        "fbb5289ac8dd7585d4b139a32a9d52a6de6478c09b6373ebaf2f3e381dfa678e",
    ),
    "misc_street_details_01_39": (
        (583, 184, 51, 136, 38, 93, 128, 256),
        "63a7a72a69b2ebcd4f6877ceca225b54a28255e90afe3543179a9f6f42b10c08",
        "19643f909e40f59e1ce788025ad011c77e3d56b862554be77faa14efebb637cc",
    ),
    "misc_street_details_01_8": (
        (0, 789, 81, 177, 17, 79, 128, 256),
        "ab34881d5614977f41cc5e5dc2486e5d544294565b323ae04bd64b55018939a6",
        "7a57a2f0db63485a8ce643dc984cd1fe5a528544e6d7cb89d8717e0a8db27138",
    ),
    "misc_street_details_01_9": (
        (173, 500, 82, 203, 14, 27, 128, 256),
        "6463ae47b136cfca65263ebb2d9b32439214b7762c1c1e54541f659e6ee69069",
        "0846b4fd8f814def78dc87ab2e099601338884efd9853f6cca196b8baa622c80",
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
        raise ValueError(f"Audited Grapeseed artwork changed: {name}")
