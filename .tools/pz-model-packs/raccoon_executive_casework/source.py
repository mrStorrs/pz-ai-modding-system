"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd5_72": (
        (0, 128, 123, 116, 2, 137, 128, 256),
        "8e446153effba3d1050307ac753466b9abf0512adc43dd7520de7aa88c98841e",
        "bd5fc023debdecb63cf56078ad4020c3c609158e94152d2010ba7a8e2f833275",
    ),
    "shisan_rpd5_73": (
        (0, 0, 124, 126, 2, 130, 128, 256),
        "6a508a6dd95e83df6f47e9e8c5f332469c1821191e0f3ba573c4c1047b7b52ef",
        "93c8a7a5190d8bd6cb43784e37b84e5cc2cb5ea81f0ac7bbd551ab5e76281424",
    ),
    "shisan_rpd5_74": (
        (126, 0, 124, 121, 2, 134, 128, 256),
        "54f95581305d08e5b4cb49cb6d35d60fe40122ff57d2f7a9974f2e8610e41476",
        "11f936293328426579e64053dd74f25cf6b97e96abfd73ed98fe86d27990e048",
    ),
    "shisan_rpd5_75": (
        (252, 0, 123, 132, 2, 120, 128, 256),
        "3012ea1c2bb5ef8136ba123568fed00607948a87351ef90cbe2458eaee62e347",
        "2abc153c491aeb359f7d034bf0cf64cd675ee786e47b6f534167df2ec567ef36",
    ),
    "shisan_rpd6_112": (
        (390, 187, 125, 193, 3, 63, 128, 256),
        "e830a45b3f271269654634603d6b76e8d6aa9cd86662bc2bfb90e8effe95bd8d",
        "0ffebda45c358cc3f9c5ad4de0d273f3fed04bd010089ed9043bbcfe7b49a8fb",
    ),
    "shisan_rpd6_113": (
        (130, 0, 128, 184, 0, 72, 128, 256),
        "15ebf09346b4a152292c7b3d0538a1c81de7be0ecd69db860e635fe627c9e3a3",
        "f26f838de38bbcc9d39a29c196478b9241e606ee30b7beb6891fb1915d033667",
    ),
    "shisan_rpd6_114": (
        (0, 0, 128, 186, 0, 70, 128, 256),
        "bf413ecd32bbb18030d0bfcc894c6faac3c885939fb55f41a9096ff368372f14",
        "c9ccc47fd617856afd9c5633cfe6b1f206c13bd62e769ccdbcff7a283fa0eb4d",
    ),
    "shisan_rpd6_115": (
        (390, 0, 127, 185, 1, 70, 128, 256),
        "27abdb0da7bc7d6df0b5d103106fd1043c96036194c866b206b33f9ee420cec1",
        "0ff15348d2a42d1af84189278bb07db04025809558c89f7b8e4aee0be7cb06a7",
    ),
    "shisan_rpd6_116": (
        (210, 494, 102, 166, 3, 90, 128, 256),
        "587689b8f91634e53ec8327cda34040332119265f4b275a9e11df64380ce1c36",
        "6d93ae05e3300806dc2c1175c02b224a8f4cbd8322fb29348b58118a82c220e0",
    ),
    "shisan_rpd6_117": (
        (130, 186, 128, 159, 0, 97, 128, 256),
        "60ab130d4d4ee7e280111b6e97461ab76bad32fdd915c23119f705d0e852a560",
        "f0da47a0cad11cdd5b93aee210fbaa004f54173680393a92f28cc428cf074281",
    ),
    "shisan_rpd6_118": (
        (0, 188, 128, 161, 0, 95, 128, 256),
        "2f78aac8fc14308757b1e14757c3bfcf29bcaed9aa9276f6435e985e045fc317",
        "aad8388409613ee982b04108e4686044700ea081ed2d2ef9e0046e05fa06507e",
    ),
    "shisan_rpd6_119": (
        (0, 734, 101, 178, 27, 77, 128, 256),
        "15151597361f255fa6d3a6ca84d37ec6438f188d6002c3968f12f4cd7c539050",
        "86db04374ca62f737c03e8a1418e48b00aea0a4434320580f6f407d9a2e0dc94",
    ),
    "shisan_rpd7_62": (
        (702, 793, 64, 188, 2, 38, 128, 256),
        "f82f8748a4544304fd9657f77d18faa91321035595993faec2895be7cde3d777",
        "6a7fdf066dd12a26878393ea51825649ba5dfe4d98e8ecd561dd5f7a201bbe07",
    ),
    "shisan_rpd7_63": (
        (360, 558, 68, 191, 2, 38, 128, 256),
        "6329a493f2b0c8869efa63e8c0715bc76473e2c1b687b019976906079838f02a",
        "c70af1652ce27993a7f9ff41d2365c9039a5c13aaaadfcdbb69e209bf40169ee",
    ),
    "shisan_rpd7_64": (
        (513, 123, 116, 138, 8, 118, 128, 256),
        "98c2ab055f92501c76f5c82474b5554f02ffb83d81223f9465f1647e8c86f942",
        "b021dbf999afd99bf88bfca8ce468aab2c19ba3c3f8ef55b39e76d0ccb57bce5",
    ),
    "shisan_rpd7_65": (
        (517, 0, 121, 121, 2, 130, 128, 256),
        "c8a575e909af248c281904e482d7cbe74170bf61073c192783b1cabb03214441",
        "0950db188950f7563ef37d4aaadf250d4ad31f9054e17e68bbc13589fe028550",
    ),
    "shisan_rpd7_66": (
        (390, 122, 121, 122, 5, 128, 128, 256),
        "8412351122f8a1bf4a14b2487f2e4ecb023c27c948d2e0772ba049355f72a088",
        "532a2be4240db7082611a7c109610012dbd836ae2fd4dba266d9a1e0dd2ac65f",
    ),
    "shisan_rpd7_67": (
        (759, 0, 114, 131, 6, 125, 128, 256),
        "cd152a791d915dbf4d50a700417a970af49b7712906f816effc6c91dbbba5904",
        "4e5c226bacf2fb3b6a7d28d8b887470a08496e3d1c7e60f2ad0e698959e07b86",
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
