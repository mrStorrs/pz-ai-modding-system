"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd5_50": (
        (592, 514, 69, 175, 58, 1, 128, 256),
        "5da55e1df265af49b7f05e310b157a18716288cbca604a09930bebcb1b9061a8",
        "64a1e15a9763ca7d992fb6f1f448f9b3e2b2b9efbdd58d20ca24b5c417293769",
    ),
    "shisan_rpd5_51": (
        (520, 514, 70, 165, 1, 3, 128, 256),
        "3a81fa32fa52c28950145c62e8bb58aac607e8b585d391a5433d79aa204de2d8",
        "29535dda69eec1d75c9621baa6eb70fa0b6bb571714f09a3a8c63f450373a974",
    ),
    "shisan_rpd5_52": (
        (796, 712, 53, 159, 70, 13, 128, 256),
        "3cd667006175290549b4ccfc4d93d9fe103d51d814c03840c88fca739646f8d1",
        "1071643b13786f854eb99ec9727895af739c3f97c8be819958eda86a65781c94",
    ),
    "shisan_rpd5_53": (
        (926, 631, 53, 158, 5, 13, 128, 256),
        "92d6778834a2696bf3e86cc8d4b821c3896f62cdb2e8b772b9011c69b4a53dbe",
        "382b5bb3c59f339b0d90f61d77b830dc40c478fc01b1979db14aa7b86d76081d",
    ),
    "shisan_rpd6_10": (
        (164, 976, 40, 43, 55, 66, 128, 256),
        "5b7ddb211bdc322ae812eed3b2a092f517c489c1b73de2cef527c829eb57aec3",
        "3d9320a54179b18b00cfa272666bd9dfe7794fe9497d4eaac0d678b04c3389b5",
    ),
    "shisan_rpd6_11": (
        (248, 969, 39, 43, 74, 46, 128, 256),
        "1669846cd7514e0fe1e2c7a185d6639ce140df5b7796c1c338d3ffcc31691da0",
        "fb79be7346bb907bb4e00bcfdc1398c9cfff0805536ae5985323af57540b7e6c",
    ),
    "shisan_rpd6_8": (
        (206, 976, 40, 39, 32, 41, 128, 256),
        "6a052860556611f861c12843cd929cad662f2a714b0a89c753255210baeee4ec",
        "3c928c4179c819745527377a219a977db163a4f2769eaf4ec75c5a40ad282548",
    ),
    "shisan_rpd6_9": (
        (289, 969, 39, 40, 14, 61, 128, 256),
        "5485086ac5b8767dc1068b1b7a0fe7dd0fd27e9774fe61cee76fbd5c2ce00b17",
        "740f5a3876a26aa0345f9dfbda10b245ad730fc2e0c19f17a13be6de87c09fe3",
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
