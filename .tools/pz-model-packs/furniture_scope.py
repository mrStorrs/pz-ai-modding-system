"""Explicit catalogue exclusions verified from source contact sheets."""


def reason(owner, name, props, referenced=True):
    group = props.get("GroupName", "")
    custom = props.get("CustomName", "")
    if (
        owner == "Willowbrook Bastion!"
        and not referenced
        and name in {f"zmeiya_{i}" for i in range(80, 88)}
    ):
        return "Unreferenced partial display fragments pulled in by a generic ST family; absent from enabled map header catalogues"
    if owner == "Willowbrook Bastion!" and name.startswith("ZDMotorcycles01_"):
        return "Full-size motorcycle display; outside placeable-furniture scope"
    if owner == "RaccoonCityB42":
        if name in {f"shisan_furniture_5_{i}" for i in range(36, 40)}:
            return "Named minor in sexualized source depiction; excluded from model generation and bindings"
        if group == "Plant" and custom in ("Big Tree1", "Crooked Neck Tree"):
            return "Full-size landscape tree/root sections; outside placeable-furniture scope"
        if (
            group == "Statue"
            and custom.startswith("of Liberty")
            or custom == "MarblePillar2"
            or group == "Garage"
            and custom == "Bearing Wall"
            or group == "Cement"
            and custom == "high wall"
        ):
            return "City monument or building column/wall; outside placeable-furniture scope"
        if (
            group in ("Optimus Prime", "Cornice", "Statue of")
            or group == "Hall"
            and "pillar" in custom.lower()
        ):
            return "Architecture-scale monument, cornice or building pillar; outside placeable-furniture scope"
        if group == "Discard" and custom.startswith(("Excavator", "Bulldozer")):
            return "Full-size construction vehicle wreck; outside placeable-furniture scope"
        if (
            custom.startswith("Heavy Motorcycle")
            or group == "Heavy"
            and custom.startswith("Motorcycle")
        ):
            return "Full-size motorcycle display; outside placeable-furniture scope"
    if owner == "HavenFall" and name.startswith(
        ("HavenFall-walls-", "HavenFall-riverbank-", "HavenFall-stairs-")
    ):
        return "Building wall, bridge or staircase; outside placeable-furniture scope"
    if owner == "LiuDing_Tiles":
        if group.startswith("Octagonal Pavilion") or name.startswith(
            "LiuDing_Tiles_coffee_03_"
        ):
            return "Pavilion building/roof section; outside placeable-furniture scope"
        if group.startswith(("ZTZ-", "scrap car_")) or group in ("CSVP17", "Forklift"):
            return (
                "Full-size vehicle or vehicle wreck; outside placeable-furniture scope"
            )
    if owner == "melos_tiles_for_miles_pack" and (group, custom) in {
        ("Burned", "Beetle"),
        ("Blue", "Flipped Car"),
        ("Blue Overgrown", "Pickup"),
        ("Grey", "Flipped Car"),
    }:
        return "Full-size vehicle wreck; outside placeable-furniture scope"
    return None
