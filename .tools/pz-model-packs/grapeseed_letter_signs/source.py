"""Exact Grapeseed artwork and source properties for the selected families."""

from hashlib import sha256

SOURCE = {
    'grapeseed_deco_01_14': ((133, 954, 63, 63, 59, 68, 128, 256), 'ad1b77d005f92e6a7900bc351fa3deffa2a9d9cf1c59b68792d25a25d5fa2f86', '897471e486eec13720ca95c9837b54c9e621700c3ceb86f9155117fdfa1d3035'),
    'grapeseed_deco_01_15': ((0, 967, 62, 52, 2, 74, 128, 256), '29d4c09f17e09a5ccfa2fb4d5b10c92394895824c2e040618645fbc76ce9f3d7', 'e9118f70530d38c9aa6df827e6aa985f377ceb5697744c4cfeedafdad04ca535'),
    'grapeseed_deco_01_20': ((970, 69, 52, 66, 72, 45, 128, 256), '1baf5b4fb59cf911fbe2b34f7ea1f8d563f48277329ab0b7d0579634cc13882d', '868da23caf44080016c9dc222e304156f0338b39149a205988aa06b7d44afa15'),
    'grapeseed_deco_01_21': ((862, 601, 48, 62, 60, 41, 128, 256), 'c7617b5a485577f2037f539c7902b48badc4853764ef230816892e0d311d8fa1', '72e8ed1bb7222be0fda2892db778609a0f3a82ca5d4919a7e01d83b425326de7'),
    'grapeseed_deco_01_22': ((970, 0, 52, 67, 14, 37, 128, 256), '9b076a2d10593843bcc116014434eaedc2bc46add2664b99d93656f6935d67b3', '105d7ebd2f9d126a41f40e080e3a601432e70eda036cc479340a95023001a43f'),
    'grapeseed_deco_01_23': ((596, 840, 48, 66, 2, 45, 128, 256), '30e889adbfb48186e86c752965ffe190377468038a5747971abed6f2df52df47', '68203e11676b7f5deeba92c4badf8388cf99b237e2dd854c05e0638dd360c2ce'),
    'location_gas_paperco_01_48': ((688, 653, 59, 97, 52, 59, 128, 256), '82f84e9dcef6069b3d949f1fd52194c603bf52d143d59f2621732551666547a1', 'fca07deba8774f2bc7a6b5883f801674f5e33a892178547a0958a3034437d26b'),
    'location_gas_paperco_01_49': ((967, 469, 52, 85, 47, 64, 128, 256), '8ac638fc064e750db1f5207374d1a4b88b48ac01ee2cd7a47523d85576d03f5a', 'e84dab19de7a0428ad29245529a3ce7da81a8df659f030037323035e27aa8987'),
    'location_gas_paperco_01_50': ((648, 817, 30, 68, 35, 56, 128, 256), '235fffc347f85ab4acbd84c887ac9dfd8d79421f20c11f59fd474eb86618fe4d', 'd7df88e75255a6523f594127e3181eb42e0c6ec28864dbc8d535be59292d5eee'),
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
