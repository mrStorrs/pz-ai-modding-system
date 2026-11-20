"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_garden01_12": (
        (358, 883, 76, 127, 8, 107, 128, 256),
        "371a7e5d10e961e785bdbdc1cd0ec60b17cc553ff016204952be6014c1e325ad",
        "95bb46397d0a13d97176228c55a67001de7038c25f49124c38844a6547242431",
    ),
    "robin_garden01_13": (
        (452, 815, 76, 127, 42, 108, 128, 256),
        "954bc187d38c343144074d26af1d948ae580267d495130a00c187adbd1e69ac9",
        "62a78bbe405fa63d16742d123f30c60108f6bced329eaea621497102d8317f28",
    ),
    "robin_garden01_14": (
        (717, 571, 76, 125, 8, 109, 128, 256),
        "88436c4d4c7e77468f4e30992b2ff8bc4d06766b67545025009f4e70c30e24a9",
        "4f85449f0484f8c2a835e2ae19a3ffde615080e9b791a9d6b7c92d2f54c7ea89",
    ),
    "robin_garden01_15": (
        (798, 512, 76, 125, 42, 109, 128, 256),
        "518548ece50e684a92c4e0e4752cb8830581a596c9d4fd6320e9d12acf5de2b3",
        "1b733aade28915b4f72f65c6814b83bd4d5ee5e1e2b22ef6370c87816a1d7e26",
    ),
    "robin_garden01_16": (
        (530, 869, 76, 100, 8, 134, 128, 256),
        "d01f628b520894e5e0fde6a928708bcd0dcad9f12304339ce40cfb4ab578dafa",
        "6421759a23fc34e55422e1feca46fe3be8cbe0b51a0d091e4186ee47d0b865b1",
    ),
    "robin_garden01_17": (
        (713, 698, 76, 100, 42, 135, 128, 256),
        "5cdd0203fc83603a9f7cd780a40f40451d62f429c9c3b6d8ef4f8e6b668ac878",
        "5644454a771b4d0c546047298265951f50f9aabec15230bc2708a197c7accdd7",
    ),
    "robin_garden01_18": (
        (130, 0, 120, 161, 7, 73, 128, 256),
        "20f10f565def7e4a9d999dbd163fd2b46acc5e584ba956fa823d03e848fe845e",
        "3e0a620a851a354db4f05c71d5b18890280b5df79c4ab293ed243a7a3b37bc8a",
    ),
    "robin_garden01_19": (
        (374, 0, 119, 161, 0, 73, 128, 256),
        "d0e0dbfd33cd0d771d164c8ff5269ee7083d49e92146871e7532b82b059a114d",
        "94b62236fbe47ca5e6e26aae152f97517175d28559179912b1f886a685b34f86",
    ),
    "robin_garden01_20": (
        (905, 452, 76, 104, 8, 130, 128, 256),
        "0ec45aac4d2570ce9b769ee35f9931bd5fa0f8e9cf0aa8ffb77e126d4cf3f11c",
        "de99d7c7ab4e92c20734211cf38c51fb6efccb4ded1c3da79c070e3b5ff0739b",
    ),
    "robin_garden01_21": (
        (622, 768, 76, 104, 42, 130, 128, 256),
        "c77e2b3be3421452c012541d699b9e53ea152c4c5ab20f3b0dde953c3f191e73",
        "fec3c83de95a9c9683e9eb488a70e88c3f7c0cdfc2b3ed0cb1900e563faa73ee",
    ),
    "robin_garden02_50": (
        (85, 499, 82, 132, 7, 102, 128, 256),
        "02e64da5f1fc39c350e99e59324708c6897984fe921814a434c30f093de4753c",
        "eac3a5bc06246252a5a8b983282f8b69d3f58ed741bc147d988763f40351df7d",
    ),
    "robin_garden02_51": (
        (0, 617, 82, 132, 37, 102, 128, 256),
        "e6337af99a263adf360ab2c124bf406b082b8842ae30cbe6d87d9f4eff495f54",
        "e3a4afc516735475688373d47b7088b4b29fceca86ee3c1b58c4f26c23aa9a55",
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
