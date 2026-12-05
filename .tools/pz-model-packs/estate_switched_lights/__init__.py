from . import lab_track, light02, paper_lamp, track_m, track_w


def pages(art, props_of):
    return [module.build_page(art, props_of) for module in (track_m, track_w, lab_track, light02, paper_lamp)]
