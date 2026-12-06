"""Model groups that keep their own named atlas page in a pack build.

Generators share texture keys between families (for example colour-keyed
junk finishes), and whichever family writes a key first wins. A group listed
here is regenerated with its own texture dictionary, in a fixed order, and
packed onto its own page, so its finishes do not depend on what else the pack
builds. `build_native.py` packs every other model onto numbered pages.

Each group is (stem, members, context, maker): `members` are packed on the
page; `context` is the sorted set generated into the group's dictionary (a
superset of members when other sprites' finishes seed shared keys); `maker`
returns the generator for a sprite. A stem ending in "-" may split across
pages numbered from 0.
"""

from model_geometry import COLORS, Atlas

COMMUNITY = "UnofficialMappersCommunityTilePack"


def _groups(owner, door_names):
    if owner == "Constown42":
        import constown_poles as poles
        return [("pineville-poles", poles.NAMES, poles.NAMES, lambda _: poles.make)]
    if owner == "Estate 39":
        import estate_structure as structure
        from estate_furnishings import desk_m3t2
        from estate_utility_casework import furniture04_16 as chest
        desks = {f"robin_furniture02_{i}" for i in range(16, 22)}
        chests = {f"robin_furniture04_{i}" for i in range(16, 20)}
        def installed_chest(owner, name, props, values, image, images, art):
            # The installed chest/headset batch sampled its shared metal palette from these six crops.
            palette = chests | {"robin_decoration01_28", "robin_decoration01_29"}
            return chest.make(owner, name, props, values, image, images,
                              {sprite: art[sprite] for sprite in sorted(palette)})

        return [
            ("estate-structure-", structure.NAMES, structure.NAMES, lambda _: structure.make),
            ("estate-ro-miku-desks", desks, desks, lambda _: desk_m3t2.make),
            ("estate-chests", chests, chests, lambda _: installed_chest),
        ]
    if owner != COMMUNITY:
        return []
    import community_cathaya_industrial as industrial
    import community_junkstacks1 as junk1
    import community_junkstacks2 as junk2
    import community_scrap_shells as shells
    import map_door_models as doors
    from community_salvage_reference import NAMES as salvage
    from community_salvage_reference import PILES

    def junk(name):
        return junk1.make if name in junk1.NAMES else junk2.make

    stacks = set(junk1.NAMES) | set(junk2.NAMES)
    cabinet = {"DylansJunkstacks01_45"}
    return [
        ("salvage-filing-cabinet", cabinet, cabinet, junk),
        ("junk-piles-", set(PILES), set(PILES), junk),
        ("reference-salvage", set(salvage) - cabinet - set(PILES), set(salvage) - set(PILES),
         junk),
        ("junk-finishes", stacks - set(salvage), stacks, junk),
        ("cathaya-industrial", set(industrial.NAMES), set(industrial.NAMES),
         lambda name: industrial.make),
        ("cathaya-wrecks", set(shells.NAMES), set(shells.NAMES),
         lambda name: shells.make),
        ("map-doors-", set(door_names), set(door_names), lambda name: doors.make),
    ]


def _atlases(members, images, split):
    """Yield (atlas, members) at the smallest page that fits each part."""
    used = {key for _, mesh in members for _, key, _ in mesh.faces}
    missing = used - images.keys() - COLORS.keys()
    if missing:
        raise ValueError(f"Named page lacks textures: {sorted(missing)[:5]}")
    textures = {key: images[key] for key in used if key in images and key not in COLORS}
    options = []
    for width in (256, 512, 1024):
        try:
            options.append(Atlas(textures, width))
        except ValueError as error:
            if not str(error).startswith("art exceeds the shared atlas"):
                raise
    if options:
        yield min(options, key=lambda a: (a.image.width * a.image.height, max(a.image.size))), members
        return
    if not split or len(members) < 2:
        raise ValueError(f"Named page cannot fit: {members[0][0]}")
    half = len(members) // 2
    yield from _atlases(members[:half], images, split)
    yield from _atlases(members[half:], images, split)


def named_pages(owner, door_names, props_of, art, built):
    """Return [(stem, atlas, [(name, mesh)])] for the owner's named groups.

    `built` holds the build's meshes; regenerated geometry must match it, so a
    named page changes only how finishes are keyed and packed, never shape.
    """
    pages, claimed = [], set()
    for stem, members, context, maker in _groups(owner, door_names):
        members = sorted((members & built.keys()) - claimed)
        if not members:
            continue
        claimed.update(members)
        images, fresh = {}, {}
        for name in sorted((context & built.keys()) | set(members)):
            mesh, _ = maker(name)(owner, name, props_of(name), *art[name], images, art)
            fresh[name] = mesh
        for name in members:
            if [f[0] for f in fresh[name].faces] != [f[0] for f in built[name].faces]:
                raise ValueError(f"{name}: named-page regeneration changed its geometry")
        split = stem.endswith("-")
        parts = list(_atlases([(n, fresh[n]) for n in members], images, split))
        for index, (atlas, group) in enumerate(parts):
            pages.append((f"{stem}{index}" if split else stem, atlas, group))
    return pages
