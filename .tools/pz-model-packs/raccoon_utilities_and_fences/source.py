"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd6_124": (
        (612, 560, 90, 190, 38, 40, 128, 256),
        "d738f8ed6142cac1cc49b688e0d4e6e12cd1af378ea3a7f489c786bca1c49806",
        "8c41409abecf71c35ca42143965eb4b0e46ef44f157fd97503428bee416ab0f2",
    ),
    "shisan_rpd6_125": (
        (769, 739, 73, 223, 10, 8, 128, 256),
        "d0567228753f37dc2e615952439fa851cc8bb7e065c9d17561bc2110852e6507",
        "3c3632af83d7afcf58a91ce388305820a821b47908310a565fa10677cc1136a6",
    ),
    "shisan_rpd6_60": (
        (480, 864, 81, 154, 44, 80, 128, 256),
        "ab514c7d9031d580f9d3d4c4d797ecb8f9141eb95065b55bdc53d2e058bcf21d",
        "100423c6746c767d19dd25c4cc4e527867ec12445d4a802914d9d298a6978d88",
    ),
    "shisan_rpd6_61": (
        (656, 689, 81, 154, 2, 80, 128, 256),
        "027d725bd5fccf14014f618931566008afd6d4eb4a492a98504b901009412895",
        "7c37fdfb0465b44ad7199aee616b7433085d61d074ec195a3088f6f281fd1393",
    ),
    "shisan_rpd6_62": (
        (270, 854, 81, 155, 3, 100, 128, 256),
        "18272c3fab56a87051fc6a92de56c4ee53c7dcca09837edd63679cae7329c37d",
        "1cf17e10867a2c0564a95fc9f0db257cfd28b954544a5661fa9440454095863c",
    ),
    "shisan_rpd6_63": (
        (832, 463, 81, 155, 43, 100, 128, 256),
        "96123a4084e34179f03cbe6bcf2ba491b9ff48697353e66d1314052f3ed01c15",
        "ded3936b0e71bbfee2e741b1288d61bc66540d9f004cd2f1ab1baa399ab07200",
    ),
    "shisan_rpd6_91": (
        (130, 347, 128, 145, 0, 111, 128, 256),
        "3e9af356de28e915e6f4d76ce4318d11feed4fb539605dfdb980e57a21219fbe",
        "5d4d36b73460838f7bbd304013006f42c9ff3f012124ae0edf813c140d007ddf",
    ),
    "shisan_wasteland_102": (
        (130, 0, 127, 227, 0, 15, 128, 256),
        "fe5fb41df0fd2154f8d1d7cb53e6895bba4f40021ddd3bd64b65b09666881ce2",
        "1caa833f0632088e2851b0b4cbea322b4b0d615c0e5c786c9cda0ccbae27f896",
    ),
    "shisan_wasteland_103": (
        (795, 0, 77, 216, 25, 13, 128, 256),
        "f0219eb7a4129a8fb4c892c0637841dd108bbc5db45b4c94e11ec306138cbe56",
        "4b2bc4f119bc9cf1e6ecec3d1a875539c0f3c60fd5eb165eb2b124c8ec16a7c6",
    ),
    "shisan_wasteland_56": (
        (108, 487, 92, 227, 29, 16, 128, 256),
        "a7de368ea10df24e321a4cd085ec4d7078aeff68b34784b2e6ab59aea7d7da82",
        "1c562d0982d7ec754ab896d35ed58181979a9cbed9598f08b185e20eb98d3ca0",
    ),
    "shisan_wasteland_59": (
        (826, 189, 93, 224, 6, 18, 128, 256),
        "e633a4d3803afd680deac77e1c086ca92b3d05d4c82d42cbe70ce4dc735a64ee",
        "9d389e3599d6d62b8e6f4b9d07de6e15eb1c078491fbdbaa2bc84949158d9c7a",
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
