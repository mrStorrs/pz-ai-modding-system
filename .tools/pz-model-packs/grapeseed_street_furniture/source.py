"""Exact Grapeseed artwork and source properties for the selected families."""

from hashlib import sha256

SOURCE = {
    "misc_street_details_01_16": (
        (745, 871, 40, 87, 45, 140, 128, 256),
        "ebd6cc5381b8886e4b365e04d6c762af762e2fbb8cd978ae5ac8ca185e998f59",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_17": (
        (484, 556, 66, 199, 13, 30, 128, 256),
        "e0637422c4ee6fe229b2a7a9ef926386a7f42a5a9e3905239fb7ecd3e2bdd9a4",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_18": (
        (679, 909, 40, 88, 46, 142, 128, 256),
        "bd449b61fe630fbeffa8ccda964ec4f6e6122e52994ff047a9ea84049afbab38",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_19": (
        (422, 867, 40, 92, 40, 138, 128, 256),
        "bb415fc7774cdc6d405427a84b466dc03bacab2d728371318c7eb9cb9de83321",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_20": (
        (678, 245, 40, 87, 50, 139, 128, 256),
        "ec396c3407e51a54dbd6f5b1bda45db4031fce8cc377f125e3d4ac37c2698a3c",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_21": (
        (755, 152, 40, 87, 36, 139, 128, 256),
        "426f632813ca41e5565555c5a8cd65f803c3b80c25e385be1b3e4bd63fab9046",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_22": (
        (527, 284, 41, 88, 50, 143, 128, 256),
        "56f9b0b0c4a2e8741097509868ebc4205d33328b7ebe3878435c6ef7effe4aa5",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_23": (
        (823, 62, 40, 92, 41, 135, 128, 256),
        "a811f9132cbadb15730c31e8bbecab653b88316e9a8acf81178d4e102c70f2a1",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_24": (
        (720, 241, 40, 87, 49, 139, 128, 256),
        "cd641d28da0f2a2e26bb77a8fe240ce766eb7d775e7b4dae0018d8435e174282",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_25": (
        (612, 339, 40, 87, 35, 139, 128, 256),
        "add8cca1a5a7c4a28faf54a6ea1542f83688932925bb9a4ced410a8ea0097e28",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_26": (
        (780, 62, 41, 88, 49, 143, 128, 256),
        "41dc311f5877f50aab09767f7a0a2a5cd3289f62850d9fdce294bbfd2a72c1a5",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_27": (
        (570, 322, 40, 92, 40, 135, 128, 256),
        "051c1b530458e63088febd5a01e0cc7d8e40c89ab30c8d293992a71ae839910e",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_28": (
        (797, 156, 40, 87, 47, 141, 128, 256),
        "125f9e22f6ad28d20aa14c4d49cc99ac587f0eb19557cb62583ec17d7a0e98e2",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_29": (
        (654, 339, 40, 87, 33, 141, 128, 256),
        "c1e691e43b01db14a68860ea24452b79f7eff2a89746684c7f134353e99a5541",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_30": (
        (712, 138, 41, 88, 47, 145, 128, 256),
        "9c8317c04df88b5ee90ead3816a2ff494c924df7b5bc484abb02abd3905f7774",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_31": (
        (636, 245, 40, 92, 38, 137, 128, 256),
        "9e8890a21a0f234adaa1ab39922647c47342ad3aa74945d4709d52871c4eb1ce",
        "5993d0c6ab4e07b3ef1692d978c5fa47ebf43141fcbdca83937ef0d7ef0936e8",
    ),
    "misc_street_details_01_33": (
        (661, 138, 49, 105, 38, 131, 128, 256),
        "c7e7a8525eebd1ff55d18e5209aa978e13c9c7410f0fc7d2f6e658f385effcd7",
        "5c55baf8a42b39b11886bed3867d2fc1140db4887ce6ddc97b6a34f4e16766b8",
    ),
    "misc_street_details_01_40": (
        (0, 0, 126, 171, 0, 82, 128, 256),
        "edd0873ae5f1c756e488251d0b09a7042eb114886cb2821db6ac136dbeeb3230",
        "ce671fce93753ca15dae4d4bb2fd1267d2531344ba0605ea6b64fd141bb48cfb",
    ),
    "misc_street_details_01_41": (
        (128, 0, 126, 171, 1, 84, 128, 256),
        "016b2ae88774092b014e0389dd0bb2cb63c5b12ffde717234c2d334cf2ea6192",
        "605b7fe80d37d703f83283361047ad68e59505d39b515bd536381d3535dbc2bd",
    ),
    "misc_street_details_01_42": (
        (256, 0, 126, 171, 1, 82, 128, 256),
        "e571212c5154c1f47da138d50652b6d722508892eba8a17009a5499d1145c8ab",
        "34b6d13fca28039eb4b0a87b1ff1cf02c16e89bb4a36118711770bb6c5b9d56e",
    ),
    "misc_street_details_01_43": (
        (384, 0, 126, 171, 2, 84, 128, 256),
        "31bb02cc268897cf0362656f0653a0d48d89ef48d43a5f3ebed3f34c87d50524",
        "ac1ee331cb14beddc685fc6cfd2de6748ac4c0d777bdd672a78478975f54dbbf",
    ),
    "misc_street_details_01_44": (
        (0, 173, 119, 150, 9, 101, 128, 256),
        "8434313d0651acb3772ec4c9f05998db66e5efde826af6b65058f008aac8c865",
        "419046e55571389a1c9f44cc6f3ef645895f8e7f25da3fb7a58773d749c1c99a",
    ),
    "misc_street_details_01_45": (
        (355, 173, 107, 143, 7, 112, 128, 256),
        "552ae2ec2aa9c9f179fcbb8edcc3750e161d9839e3d212fcbeb0a5dfde97f4ab",
        "3fe6332cfc1afbd1bb8ee174964407e0b3016e72c07afac0025692b3ca129a93",
    ),
    "misc_street_details_01_46": (
        (240, 173, 113, 144, 12, 112, 128, 256),
        "9a4857717a3c98e117edb9fa174f3649afce7267c4dcd427fa7a6dce6ebbec1a",
        "0daa067732ebc0588da07389d985c7b7f4383416f131c4608938d2f6883a3467",
    ),
    "misc_street_details_01_47": (
        (121, 173, 117, 147, 0, 104, 128, 256),
        "df1608ae84dcb762ebed68de2ef2e041ff9ee503fe45102a717bd503cd15a613",
        "cd6f081c296ffc74284fa0d8ca712bdb5e701637d667d507fabdad73e7b4805e",
    ),
    "misc_street_details_01_48": (
        (300, 319, 84, 110, 18, 134, 128, 256),
        "cdb05116beb32d1fc28929dd02e501e2a14aa859be4c92c71e669d623739b859",
        "d8945538b1a9064bbfb804d9625f16bb8a89ac8fec63a05ad14ee081ce855dc5",
    ),
    "misc_street_details_01_49": (
        (0, 325, 104, 110, 19, 134, 128, 256),
        "c5e54c810ab7485661f3e3f8e725b526f81f07fc56cc966a87fbe34e1b045e84",
        "d8945538b1a9064bbfb804d9625f16bb8a89ac8fec63a05ad14ee081ce855dc5",
    ),
    "misc_street_details_01_50": (
        (386, 318, 84, 110, 17, 139, 128, 256),
        "27ca75446d6b39a01cc56e9a55224a719fb4274019d529de9368b9194591edd3",
        "d8945538b1a9064bbfb804d9625f16bb8a89ac8fec63a05ad14ee081ce855dc5",
    ),
    "misc_street_details_01_51": (
        (512, 0, 84, 110, 18, 139, 128, 256),
        "2a2bb5f5492da8e4ccf1f9e5d0688797882c7382eb842fdb912fe3f0795d2351",
        "d8945538b1a9064bbfb804d9625f16bb8a89ac8fec63a05ad14ee081ce855dc5",
    ),
    "misc_street_details_01_52": (
        (205, 322, 93, 108, 7, 135, 128, 256),
        "dc7cc236ed4f4a0192330e91d5ddc8c6c30b7a1d96e746498b17e328b21bbf62",
        "9424d65b8e47e3370eacf9b2540dc89f60796945dfeeb99fd6c2fb3c1d9fdf41",
    ),
    "misc_street_details_01_53": (
        (512, 112, 69, 108, 25, 132, 128, 256),
        "1d322fa3f3c1a721832985d80a95f697130d965f8577dd928161355aae44fdf6",
        "9424d65b8e47e3370eacf9b2540dc89f60796945dfeeb99fd6c2fb3c1d9fdf41",
    ),
    "misc_street_details_01_56": (
        (106, 376, 82, 57, 25, 186, 128, 256),
        "0e6ad0b7c53895a3420dc88413848d0da452176731df76ccbfabcec978b0208f",
        "3f538ce6fa1b6ea952ea9b41663c67ff7c67fc4e6f11dccfff23ca79aae9b5da",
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
