"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_garden01_32": (
        (0, 281, 118, 132, 4, 121, 128, 256),
        "28c416e05f5ad346758aa737bdcb73e3af7cc95b7fb4292aedebd71dadf08f44",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_33": (
        (252, 0, 120, 113, 4, 140, 128, 256),
        "3ffad2d1b8bd12ebce135ab9a60278815acc51c67e594e59a4b7e745bb625ea5",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_34": (
        (121, 279, 118, 104, 4, 149, 128, 256),
        "b976f7d60a834c95ae0a89565d80c05f5eb79ad8752bda039fdbe05a5f3fa9a8",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_35": (
        (120, 385, 118, 100, 4, 153, 128, 256),
        "0486dbd974eda4a7b7cad364bbb89e13d75ac96462a3d527b13d9720684e2e67",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_36": (
        (373, 163, 118, 100, 4, 153, 128, 256),
        "c2e16a844d3796edf5ea555b9afcfe1a6702d1512f9f9157a5c2d156f73ac9e9",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_37": (
        (241, 335, 118, 100, 4, 153, 128, 256),
        "863c8d6c6c496541fcf22fa24099bcb7fc8ebbbbc00f28cbf35b3c5cefd0e36c",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_38": (
        (121, 170, 118, 107, 4, 146, 128, 256),
        "4edfde88a01e6ad8f72db53e0839a5bef0e32a897aa814ecb401c70035c95f6d",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_39": (
        (241, 231, 118, 102, 4, 151, 128, 256),
        "25ffa54d943362c745f481803610eabbdd4c8340b1cb6c147cb01bdfc73a0fcf",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_62": (
        (0, 751, 82, 100, 23, 146, 128, 256),
        "11d444df9c10910d3e79abf3dfede25913f630718579a0674a3b6ed80e06c064",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden01_63": (
        (169, 503, 82, 124, 23, 122, 128, 256),
        "6fbf82fdb66b1d12f30b74ba3dac35d9ddd3d3ec420e75b0d40db9bd8f9ac88f",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden02_24": (
        (120, 195, 118, 141, 4, 112, 128, 256),
        "dcf3a693cd3850e821672014ef8ebc5788d18f2948380a021f6896b22294b8c0",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden02_25": (
        (0, 185, 118, 146, 4, 107, 128, 256),
        "c6018a9b915e952872d07e1be2b039e57586683813ca03744136ec0be218d732",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden02_26": (
        (240, 195, 118, 100, 4, 153, 128, 256),
        "7f08aa0c8df9afeaf610c6b896777d8b9b6b03579cc7835763bce2a95b1c4402",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden02_27": (
        (0, 333, 118, 102, 4, 151, 128, 256),
        "b4a6968979fa1b9997d59f1531af7853cde046aab9a840d1bc2a090d40cbea35",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
    ),
    "robin_garden02_28": (
        (120, 338, 118, 100, 4, 153, 128, 256),
        "235ad19a1aa83415201e83154200e0201c0dbb2ed8d472d9df4291985b7eed44",
        "616e84d8d397a62481aed1598b6721e12c55293def6459ce0d5aed7383c1f613",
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
