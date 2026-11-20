"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd6_12": (
        (89, 738, 85, 235, 43, 9, 128, 256),
        "4750005445e0718c6a77e01f45beef213b1332c692b9efc297d23ffde5dde222",
        "013d22c4f1fd9962e36c72865b49ecec6e6491e44cb1e0bbfa8b7b0b2decabc9",
    ),
    "shisan_rpd6_13": (
        (271, 505, 86, 235, 21, 0, 128, 256),
        "f5f3af930b1b0096ca2c9593f538058071202374f41ac4e13ccb72657c637253",
        "013d22c4f1fd9962e36c72865b49ecec6e6491e44cb1e0bbfa8b7b0b2decabc9",
    ),
    "shisan_rpd6_14": (
        (0, 703, 87, 236, 20, 0, 128, 256),
        "8526fd923ea268b36a3fa4241eb2f5a543b62a00b96dbf48c8751878cc49c719",
        "2a44cacc110a2fdb7c37e001c6cb9102b26acd389288f97478300e44818bd426",
    ),
    "shisan_rpd6_15": (
        (359, 572, 83, 237, 0, 7, 128, 256),
        "5957d187b4742e18cfdd929477281f465246c5ab8d2b73273afaa7edd3ad4d3b",
        "f0d6a2955807f0503edaa85da6b915d31d866c9093398763019602ed7afc52f3",
    ),
    "shisan_rpd6_16": (
        (528, 495, 79, 226, 13, 0, 128, 256),
        "8db213e3cd639cd610b7609375f9a7e1d7e1dc4e93e733f80dcda8a09372a276",
        "f152b49e299a698ef9b14f70570b232619763e18d63c09f0b7c42910ecf93d43",
    ),
    "shisan_rpd6_17": (
        (917, 230, 89, 230, 1, 1, 128, 256),
        "9b01f6b786a7bd049c92597691c67ed7fc60bb93c03169a6b9ccd56982ab0a31",
        "2266208f9fad8de8e67d94c590f06b4781e2215c785966371167b7025533cbe9",
    ),
    "shisan_rpd6_18": (
        (91, 506, 88, 230, 5, 26, 128, 256),
        "ec8efec0bfb548b7a5c85f5d50541e5f2aa3511eba36dc2b01614e93f20e5c30",
        "1908a368fd3659c3b832fca74de9b0089012afcaa565f93684eeff7bfb93136a",
    ),
    "shisan_rpd6_19": (
        (267, 742, 80, 225, 2, 26, 128, 256),
        "d9ce237c6fbaae23256e5c393d7bcd216fd407aa39b60d2e8e0d69721fd0b03c",
        "d5d3866f64cf7054c60e140748050f9fa3b259da2946b856d4463c91601b3fd1",
    ),
    "shisan_rpd6_20": (
        (444, 624, 79, 225, 47, 26, 128, 256),
        "fae817bf9cafe175ae26d9f134477db885a2c3662c381c8bc5cc8fc74f6b301f",
        "269b916ce4731a6abc4480ba3739b8bb0cca63f1ad392f3a898f27ac9af2d0e6",
    ),
    "shisan_rpd6_21": (
        (0, 471, 89, 230, 36, 26, 128, 256),
        "8072d6cca8f843b4a7f28a7e95c0f00120b7bc8b1c6264405e0eebdb8da7f5fe",
        "a0b8f980c4cf070cf28f4c7b545ee6a089239794052b5ae698acd7ff6d014a30",
    ),
    "shisan_rpd6_22": (
        (181, 506, 88, 182, 3, 74, 128, 256),
        "d4c365d4af39950179aec0a1cccc5d8a5cb8e40b678f6707c233dc50fd1d8cd3",
        "fe6847bd8957ea5d6972ec293df00ffef614f973e15c21ef7c135058f784c5f4",
    ),
    "shisan_rpd6_23": (
        (747, 622, 80, 178, 1, 74, 128, 256),
        "a2a92e85a7f47fd65e9c47a04f7b531b0e36fa1c1cf0f2019afefc24b11a302a",
        "5f91750a667ffcd77f9c557486657694fdcd113fd91747e98e751434f1b40089",
    ),
    "shisan_rpd6_24": (
        (942, 326, 80, 182, 46, 54, 128, 256),
        "1d7cffdde0b93b3ebaafd71605e9ed4beee70d27bac285377071efc88a8b17ee",
        "22063cf501024b2030f9e02f9ce15c983af81cfbe930d4624e92da5106b2b9b6",
    ),
    "shisan_rpd6_25": (
        (572, 680, 82, 183, 42, 49, 128, 256),
        "a45c886b7dfc40eb37dceb3f3aea513d193f485e2f2c0cd38e22b4dc035ff924",
        "248ed941a693572dec80e06bc5c82c7a62b1e5f47f5fc5b56ef2ab393d957cb5",
    ),
    "shisan_rpd6_26": (
        (747, 440, 83, 180, 9, 47, 128, 256),
        "5fbed96180e62d7d1579b008982c281bd66a9a1bfe0168da0f2c1d76a0364c3e",
        "c833eb27d9e02e2c150520f90e3ebcacaf6ef5e499a3fc7b80080821868c9905",
    ),
    "shisan_rpd6_27": (
        (392, 725, 86, 182, 2, 49, 128, 256),
        "582a78b4b46923dcbf9270ee713ed38ee71db315c8c3a55458d932674d50d70f",
        "13740aecf410ec43da02f1515b7b8d5462b84b130ef0c9d90167b21cfbe231e7",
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
