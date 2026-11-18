"""Finite carved-wood and gilt portrait frames with retained original prints."""

from raccoon_god_xianbei import build_frame

AXES = {
    "shisan_poster_54": 1,
    "shisan_poster_55": 0,
    "shisan_poster_62": 1,
    "shisan_poster_63": 0,
}
PHOTO = {
    "shisan_poster_54": ((60, 22), (115, 47), (115, 140), (60, 113)),
    "shisan_poster_55": ((14, 47), (66, 21), (66, 118), (14, 144)),
    "shisan_poster_62": ((66, 23), (111, 45), (111, 124), (66, 102)),
    "shisan_poster_63": ((14, 48), (58, 25), (58, 101), (14, 124)),
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in AXES:
        return None
    mesh, _ = build_frame(
        name,
        props,
        values,
        image,
        images,
        AXES[name],
        PHOTO[name],
        "god_additional_closed_" + name + "_",
    )
    return (
        mesh,
        "Closed source-contoured carved portrait frame, raised inner moulding and original recessed print; hidden wall-contact backing inferred",
    )
