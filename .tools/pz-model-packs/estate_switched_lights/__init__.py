from . import lab_track, light02, paper_lamp, ro_miku, speaker, track_m, track_w, vending, teal_jukebox, record_selector, asd_desk, equipment_rack, vanity, sand_garden, ddr1_fridge, ddr2_fridge, vax1_cabinet, msl_cabinet, csl_cabinet, asr_short


def pages(art, props_of):
    lamps = [module.build_page(art, props_of) for module in (track_m, track_w, lab_track, light02, paper_lamp)]
    lamps.extend(ro_miku.pages(art, props_of))
    lamps.append(speaker.build_page(art, props_of))
    lamps.append(vending.build_page(art, props_of))
    lamps.extend([teal_jukebox.build_page(art, props_of), record_selector.build_page(art, props_of)])
    lamps.append(asd_desk.build_page(art, props_of))
    lamps.extend([equipment_rack.build_page(art, props_of), vanity.build_page(art, props_of)])
    lamps.append(sand_garden.build_page(art, props_of))
    lamps.append(ddr1_fridge.build_page(art, props_of))
    lamps.append(ddr2_fridge.build_page(art, props_of))
    lamps.extend(module.build_page(art, props_of) for module in (vax1_cabinet, msl_cabinet, csl_cabinet))
    lamps.append(asr_short.build_page(art, props_of))
    return lamps
