"""Exact original Estate 39 crop and property signatures."""

from hashlib import sha256

SOURCE = {
    "robin_garden01_10": (
        (333, 437, 88, 148, 5, 92, 128, 256),
        "1a3119552e55fe8412fc902c17d615bc15d53df94940a17961dc4c992af80412",
        "4596529e29f41c9728fb372ac08d9f5dd8c6f8f16947f27237ef7489c2a33ee1",
    ),
    "robin_garden01_11": (
        (95, 706, 88, 148, 33, 92, 128, 256),
        "69362e492c74f5c5abee5ddc1e8b7620fe0dc54017d35bd0df4daefb4fc28aec",
        "b5d6f8061bdd1c9ea14f83bff89539da14a74cf3542a27b481756e7466a96ebc",
    ),
    "robin_garden01_22": (
        (0, 805, 88, 148, 5, 92, 128, 256),
        "6ba9a54ed654966119bc71314f44f7a72885b4dbe394264fc3defffc1044b668",
        "68fd121da4383a4ef5c4b5029b5de640ce5b26aafa409abcf36a6a477bc5e8f3",
    ),
    "robin_garden01_23": (
        (185, 709, 88, 148, 33, 92, 128, 256),
        "08fb904e8569b7ae385ae29bb954d98f10229928b4f49ff1d0c76eaabb8959e6",
        "9b2300ea54113d3e42e245e657761f6ee08cf5b7ebcff919a1f04cd87862fd7b",
    ),
    "robin_garden01_8": (
        (932, 0, 87, 155, 6, 85, 128, 256),
        "0bc56ba5e3a78ed3b4181160fa4f8e9ab10e0cbef3f18cdfffb648ef2ec81c4f",
        "1d530310f9d8692a4e024b635bb23fedf0c7dafea0975ec069d7f49ae2349552",
    ),
    "robin_garden01_9": (
        (90, 856, 87, 155, 33, 85, 128, 256),
        "51bcd0ec2937a6c5c064db07e3ee2e7924ba0935af6a8f1aa599fb4670e50125",
        "4c9cdc8cc074bfd466ee32ff3bb73613518d90e8fbcd4fdc65ed72cea818e5fa",
    ),
    "robin_garden02_48": (
        (460, 370, 88, 137, 5, 103, 128, 256),
        "04c72142726c4141e066a77e53d3c25d2233677162ff2fec89eb97b55a7ee598",
        "e2a5481bb47c14b788fb2ad529e7a33f913dba1824b0963e0d115c97ba5ec400",
    ),
    "robin_garden02_49": (
        (680, 183, 88, 137, 33, 103, 128, 256),
        "dfb173332e70657ba0202edc664f2fceaae8ba0b3463b4bf35c0baf3758de98c",
        "1d1fdea5ca30c74e098746a0e458234030836a9cc5b31a2c97088c06d5e4c7ae",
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
