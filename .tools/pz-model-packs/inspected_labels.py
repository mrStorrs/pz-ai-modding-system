"""Render-only labels for artwork whose source moveable names are generic."""


def apply(owner, name, props):
    if owner == "RaccoonCityB42" and name == "shisan_furniture_4_87":
        # Original E cloth-cart art is cell zero despite its duplicated grid metadata.
        return dict(props, SpriteGridPos="0,0")
    if owner != "Willowbrook Bastion!":
        return props
    result = dict(props)
    prefix, index = name.rsplit("_", 1)
    index = int(index)
    label = None
    if prefix == "ZDElectronics01":
        label = {
            16: "Photography Spotlight",
            17: "Film Camera",
            29: "Air Conditioner",
            30: "Air Conditioner",
            36: "Fan Cabinet",
            37: "Fan Cabinet",
            62: "Server Rack",
            63: "Server Rack",
        }.get(index)
    elif prefix == "ZDPieces01":
        label = "Wall Sign"
        result["MoveType"] = "WallObject"
    elif prefix == "ZDWallDeco01":
        if index in (32, 33):
            label = "Wall Sign"
        elif 40 <= index <= 51:
            label = "Wall Bunting"
            result["MoveType"] = "WallObject"
        elif 56 <= index <= 59:
            label = "Canopy"
    elif prefix == "ZDGardenStuff01" and index in (16, 17):
        label = "Garden Fencing"
    elif prefix == "ZDRandomFurniture01":
        if index in (10, 11):
            label = "Tool Cabinet"
        elif index in (12, 13):
            label = "Tool Shelves"
        elif 26 <= index <= 29:
            label = "Jerrycan"
        elif 30 <= index <= 35 or index in (40, 41):
            label = "Gas Bottle"
        elif 36 <= index <= 39:
            label = "Tap Cluster"
        elif 42 <= index <= 45:
            label = "Generator"
        elif index in (46, 47):
            label = "IV Stand"
        elif index in (48, 49):
            label = "Air Hose Stand"
    elif prefix == "ZDRandomFurniture02":
        if 8 <= index <= 11:
            label = "Photocopier"
        elif index in (20, 21):
            label = "Privacy Screen"
        elif index in (34, 35):
            label = "Dishwasher Cabinet"
        elif 36 <= index <= 39:
            label = "Wall Television"
        elif 44 <= index <= 63:
            label = "Arcade Machine"
        elif index in (5, 6, 7):
            label = "Exercise Ball"
    elif prefix == "zhb9":
        if 85 <= index <= 95:
            label = "Lily Pad"
            result["MoveType"] = "FloorRug"
        elif 96 <= index <= 107:
            label = "Wild Plant"
    elif prefix == "zmeiya":
        if 100 <= index <= 103:
            label = "Tap Cluster"
        elif index in (112, 113):
            label = "Menu Board"
        elif index in (114, 115):
            label = "Wooden Pallets"
        elif index == 120:
            label = "Traffic Cone"
        elif 124 <= index <= 127:
            label = "Stone Lion"
    custom = props.get("CustomName", "").lower()
    if custom == "wall light":
        label = "Wall Neon Sign"
        result["MoveType"] = "WallObject"
    elif (
        name == "zmeiya_119" or custom == "lights" and props.get("GroupName") == "luodi"
    ):
        label = "Floor Lamp"
    elif props.get("GroupName") == "Striped" and custom == "lamp":
        label = "Table Lamp"
    elif custom.lower() == "pingfeng":
        label = "Privacy Screen"
    elif custom == "mytree":
        label = "Potted Plant"
    elif props.get("GroupName") == "Metal" and custom == "sl":
        label = "Metal Shelves"
    elif props.get("GroupName") == "Black" and custom == "sink":
        label = "Black Sink"
    elif props.get("GroupName") == "Crate" and custom == "mt":
        label = "Military Crate"
    elif custom in ("vege",):
        label = "Flowerbed"
    elif custom == "sports":
        label = "Punching Bag"
    elif custom == "tank":
        label = "Jerrycan"
    if label:
        result["GroupName"] = ""
        result["CustomName"] = label
        result["_InspectedLabel"] = label
    return result
