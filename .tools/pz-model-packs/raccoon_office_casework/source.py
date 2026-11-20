"""Exact original RaccoonCityB42 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "shisan_rpd5_60": (
        (442, 471, 76, 165, 36, 75, 128, 256),
        "e2a3042173a7b703045c794348f4c1d1ca423d89d3264a18196938096d2f702a",
        "1ef0f872cdc3c5066024c5934aa001ec6d76af4032764273a1da46dbf48ab0c3",
    ),
    "shisan_rpd5_61": (
        (269, 619, 81, 163, 30, 82, 128, 256),
        "0ccbfddf2e72af01bf3fa4c2c51bfca4caa22d68d7702efac030cfb6ae109ec6",
        "7ef87673c9a5809889af8ab9ce3d3beba79e278face761033c35d23fd1016294",
    ),
    "shisan_rpd5_62": (
        (356, 526, 83, 181, 29, 65, 128, 256),
        "e93e5593e380d986d91665d3c59578bea80c9d731d41be623fd3ef4888aa64ee",
        "1c6f8d6a3b65a1e7ba3457bfdcf037f68a1f7310dfbd2d49e03e7bc0bc24494f",
    ),
    "shisan_rpd5_63": (
        (699, 195, 94, 226, 34, 28, 128, 256),
        "fb1984a4d7fc3c31e50bc85f6a5664c082588a2dc2d00eef269cb7bc9356e998",
        "35b89461cd63d249b202e0e52ebd7320adfe972f77d429c2a11db9999dfbea00",
    ),
    "shisan_rpd5_68": (
        (475, 322, 95, 147, 14, 104, 128, 256),
        "0008acdf01e9cdf431f02c177644dd03683bf374139ca866266578cb0816b3b0",
        "dfef7ea52596df586e79edeac877d9a6e9a97450f216eb5615bfd02eba24dded",
    ),
    "shisan_rpd5_69": (
        (126, 123, 116, 140, 4, 109, 128, 256),
        "3b0870dd09608813b7c937cc7f85f42cdd4c22d0dfa6b7bff3876797ed0161f2",
        "c76ec3cf1440cfacc3ab149e40b940f06a4b6ef4dde4b9ba10aca121a13665e7",
    ),
    "shisan_rpd5_70": (
        (244, 134, 116, 130, 8, 118, 128, 256),
        "f194e391de1ce98898f826b578dacf6c93d21eadc5a5bfacbd50cd86e6b87d2e",
        "e3047b22a505360668bd2c9e532948b5063b6aeff3bbfc4343effb8fc37ec15e",
    ),
    "shisan_rpd5_71": (
        (118, 265, 110, 133, 3, 118, 128, 256),
        "b051c071a0067276a98d560e72bacc9582a849cacac55fad33c44bc9979b3202",
        "1ecd8fd0ffadd3e2158710d380b56651520e20945d8ca1a6ebccd8eb36854927",
    ),
    "shisan_rpd5_77": (
        (0, 0, 128, 241, 0, 15, 128, 256),
        "e3a28b35f829f8ebd3ec5c97ac9859a82921424bd1fcc5bf329cf0aa48882f2c",
        "36e888da811bf87435802ce601413cfbeae01a71c58fa2b601799ac8fe068eef",
    ),
    "shisan_rpd5_78": (
        (845, 0, 98, 228, 29, 28, 128, 256),
        "92a07c596245079cb2447674f50dfd5110fcc898326cfcfc1c8bd8cd1508b753",
        "7d4fd040ea1a6a51cf2751b57df0d6a748290dc181b094d925cffb1e79faa733",
    ),
    "shisan_rpd5_79": (
        (626, 178, 101, 205, 26, 51, 128, 256),
        "337bb0199afc81889bdb7061a09b45741b62a8f6af946afd364ff529f1737c2b",
        "bf67df46e46e3d62104fea302c959f7ff5eff6dd4fa1f14812a49fe7bd260e70",
    ),
    "shisan_rpd5_90": (
        (729, 198, 92, 165, 36, 73, 128, 256),
        "c1e1abfe4069bda8f35b852fb5ddc25e7d36854c4e4b65872e0be1e4af2190ec",
        "d51c3dcdeaa7e8a9ab0e4185247510433b2888fb9ade62869e74d7bef153e5ad",
    ),
    "shisan_rpd5_91": (
        (823, 230, 92, 165, 0, 73, 128, 256),
        "5991b4d816aa86319fa6338f91d5ca7870048a2a17c6bc106587586187766119",
        "2f204f2a2637b2b0805b0d6b673035119151de6894eca9aaaf5a00104691e913",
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
