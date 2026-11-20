"""Audited Pert’s Party Tiles sprite crops and properties."""

from hashlib import sha256

SOURCE = {
    "pert_cyberdrive_systems_1_15": (
        (447, 493, 59, 93, 35, 146, 128, 256),
        "3861800c3df2213948a4c8aae59f894d1492c76f765b180e8e1fcb91f637d4c9",
        "5c351c5170f110637736b26d24e58a223580a1a42e460b28c7f8f3038a13b272",
    ),
    "pert_cyberdrive_systems_1_28": (
        (765, 138, 120, 119, 5, 135, 128, 256),
        "999e33a943220bc34b60617fbb0f33d717b3482d1fc7aa92b647fdd0e19e5d6e",
        "5c351c5170f110637736b26d24e58a223580a1a42e460b28c7f8f3038a13b272",
    ),
    "pert_cyberdrive_systems_1_29": (
        (0, 510, 111, 119, 9, 123, 128, 256),
        "ca7e9b6e7d479134f16676b7c17ca290c694e314d4602dc18d73f4bbdb0ed398",
        "5c351c5170f110637736b26d24e58a223580a1a42e460b28c7f8f3038a13b272",
    ),
    "pert_cyberdrive_systems_1_7": (
        (782, 842, 57, 96, 37, 147, 128, 256),
        "de93d8db93cacead6cee5c3e333972d8b60a0d2c7ec781c6a55235652b5b21c4",
        "5c351c5170f110637736b26d24e58a223580a1a42e460b28c7f8f3038a13b272",
    ),
    "pert_gross_stuff_01_0": (
        (577, 621, 65, 51, 39, 199, 128, 256),
        "6f22e02c923c5d03b9d775e26542d6c363daa9e5f1e54a7d21120cf9f755d92a",
        "413f0947ddfcfe93a98de99713a269f7def40b4e423d3556afa1817e145b3bb2",
    ),
    "pert_gross_stuff_01_1": (
        (469, 426, 95, 51, 14, 189, 128, 256),
        "6239a3bc46c9926192c284a768fcfeb4d30cd5cc59a95be4deb296d828462378",
        "d7ba34355fe32e1d2782b0b1179c701311c1450df7c0a68b826bc4826641db87",
    ),
    "pert_gross_stuff_01_10": (
        (566, 452, 94, 56, 24, 192, 128, 256),
        "7050ba007015982bd5ec8accf9432c0adfccc9b8aa68e55bdfde0fd0de5ff1f9",
        "c1061232a8a93c0b3e5e4786962e2fcedd3451a727e87fac72e3e5f431b97d9f",
    ),
    "pert_gross_stuff_01_11": (
        (219, 952, 65, 51, 29, 201, 128, 256),
        "5ccd6f2b63cacd9be3fbb08fed359229dc73fdd8334549b1a542d0d66ca61fe4",
        "d0211f004efe1a8b2a0bc229b4184e3fec7b2efa27031c8c4b5f1877d61460b5",
    ),
    "pert_gross_stuff_01_2": (
        (806, 214, 94, 56, 24, 192, 128, 256),
        "c36c84b3abbcaedc0f2f438bba20cb537c33342fb5c9d6776d4619c0d32dccc4",
        "67871657fdee446f15ba63701f38749a2f8cb0371c9691493e5669822fb6333d",
    ),
    "pert_gross_stuff_01_3": (
        (318, 886, 65, 51, 29, 201, 128, 256),
        "5640f965ab56c521963dbab44e4a8a65bf74c4c46540d0b2e1bd65936de9321a",
        "4803b7a881d12589a27d1b7836cb2e5f5db7e6acc988de9b04cd377b7caea02c",
    ),
    "pert_gross_stuff_01_4": (
        (646, 571, 65, 51, 39, 199, 128, 256),
        "d6f388d24b5fc8fa456d50375e9938c2902392897e51788a8a75e43ed1a5503e",
        "cc8e0fb0d49807a1109c487c2fed5ce2972c9b90eac490a3c5feceb6de8c195b",
    ),
    "pert_gross_stuff_01_5": (
        (579, 288, 95, 51, 14, 189, 128, 256),
        "796c94ea23a26903a3cb9a35cd3bb6fc8c920c9101e27a5b5b08127bf81ea296",
        "374fcc682931d66620e561ab31065de3d9747de18fb5af59d0669e1abdd16035",
    ),
    "pert_gross_stuff_01_6": (
        (805, 272, 94, 56, 24, 192, 128, 256),
        "1616fca74674bb16eb52c477f33107e9478e23bb9a184f31b94c29457335c4bf",
        "0a531bcd69ab16595ed02a8aeb00c23b022b66f056f759dca6a00633fe607b35",
    ),
    "pert_gross_stuff_01_7": (
        (715, 518, 65, 50, 29, 202, 128, 256),
        "6fadca0f9b03f4c547d836b5054fcd7637ca4d7a641be9075dfac556d2bf2769",
        "47987a53b41c6742222f36f23f64ea62fcb525b2e8411a8ef28df58de5659eb2",
    ),
    "pert_gross_stuff_01_8": (
        (715, 465, 65, 51, 39, 199, 128, 256),
        "bcfe747bda711aa58548284f103a4fe95537eb51d96d47d36dfa0544aefd3a4c",
        "850848cb59876d7b2e44bbde1af38c2799047e97c0f91538b63369cf72f3c591",
    ),
    "pert_gross_stuff_01_9": (
        (709, 187, 95, 51, 14, 189, 128, 256),
        "f65d709790c227da0dda46f9c3b6dbf427744458f21e5f07c8829ce99ed62ec7",
        "9f8fe392accdb94da3b68a3e14cdfed748a7ab35ee1e0c4dc205ddd6c2f6a92d",
    ),
    "pert_halloween_02_1": (
        (183, 609, 78, 169, 14, 84, 128, 256),
        "13957cde06d8e890cce2597a65645e70d07a6bd0a6b6c87bca1230f826bfa93e",
        "8373529cf48fcca9fc4146ab6632bb8889bc0bf3d222f4be15524f2154596a18",
    ),
    "pert_halloween_02_20": (
        (724, 234, 100, 164, 20, 86, 128, 256),
        "7b7915e870785e0110d545ea16a60509571c3bdcec40d6c11100fb0f2d7d95c4",
        "7975535741c9086173b3e50e9b733470a3628f17fb3880fb608c1fdfe5fbb79d",
    ),
    "pert_halloween_02_21": (
        (925, 776, 65, 230, 33, 0, 128, 256),
        "8ab2e7a198ce87ea352f9ab75676d22afc87b22bdcbb4aeeb18adefe21354fb4",
        "30dcf31265b3a57cf7add32ad331cecdf06e8008f5cbc7a5c59a4612119bc54d",
    ),
    "pert_halloween_02_9": (
        (355, 495, 78, 169, 32, 83, 128, 256),
        "6adf92e7ee62b0ff56a1c5126d313bdab53c868e3b9251596adbb813d55bd6f3",
        "24a4539d767612b03c38884885709b28aa9eccd71109647d96d549fdfad6ca86",
    ),
    "pert_re-phoenix_5_30": (
        (0, 0, 123, 155, 4, 95, 128, 256),
        "c001949c869c32c18906eb5e39ea969650bf90a7199fdc63e01522facc745709",
        "8ccf8216c49d35f0b1a93ad6b342b211c516d84146ca7a8382711642fa235620",
    ),
    "pert_re-phoenix_5_31": (
        (375, 0, 113, 179, 10, 71, 128, 256),
        "f83e3d1d1d7b7d97d909cd437384f820f7252172d755add25ed80a0e2a29383c",
        "9d2157b5e45777c825db020593c3cadaca0edf2ad554511728b87a4a1ed244da",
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
        raise ValueError(f"Audited Pert’s Party Tiles artwork changed: {name}")
