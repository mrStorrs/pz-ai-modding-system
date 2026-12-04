"""Fitted store displays, garden containers, garden sculpture and timber stock."""

from . import bear, bert, birdbath, dark_planter, flower_display, gnome_stock, mounted, nursery_pallet, pale_planter, pallet_pots, panel_stacks, soil_barrel, soil_stacks, trimmed_hedge, wire_racks, wood_shelves

OWNER = "42Grapeseed"
PREFIX = "location_garden_goods_01_"
BEAR = "grapeseed_wall_art_01_38"
NAMES = (*(PREFIX+str(i) for i in (5,6,*range(8,47),*range(48,56))), BEAR)
def make(owner,name,props,values,image,materials,art):
    if owner!=OWNER or name not in NAMES:
        return None
    n=int(name.rsplit("_",1)[1])
    if name==BEAR:
        return bear.make(values, image, materials)
    elif n in (8,9):
        return bert.make(name,values,image,materials)
    elif n in gnome_stock.STAMPS:
        return gnome_stock.make(name,values,image,art,materials)
    elif n in (5,6):
        return mounted.make(name,values,image,art,materials)
    elif n in (10,11,12):
        return flower_display.make(name,props,values,image,materials)
    elif n in pale_planter.OFFSETS:
        return pale_planter.make(name,values,image,art,materials)
    elif n in range(24,30):
        return dark_planter.make(name,values,image,art,materials)
    elif n==30:
        return soil_barrel.make(values,image,materials)
    elif n in (20,21,22,23):
        return nursery_pallet.make(name,values,image,art,materials)
    elif n==31:
        return birdbath.make(name,values,image,art,materials)
    elif n in (38,39):
        return pallet_pots.make(name,values,image,art,materials)
    elif n in (40,41):
        return wood_shelves.make(name,values,image,art,materials)
    elif n in wire_racks.FRAMES:
        return wire_racks.make(n,props,values,image,art,materials)
    elif n in soil_stacks.STACKS:
        return soil_stacks.make(name,values,image,materials)
    elif n==46:
        return trimmed_hedge.make(values,image,materials)
    return panel_stacks.make(name,props,art,materials)
