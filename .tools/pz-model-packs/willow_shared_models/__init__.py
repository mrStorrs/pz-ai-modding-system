"""Reuse authored geometry only for verified renamed source tiles."""

from match_semantics import art_hash, load_art

from .source import ROUTES

OWNER = "Willowbrook Bastion!"
PROVIDER = "UnofficialMappersCommunityTilePack"
NAMES = tuple(ROUTES)


def load_provider(report):
    tiles = report["custom_moveables"]
    names = {
        name
        for name, entry in tiles.items()
        if entry["owner"] == PROVIDER
        and name.startswith(
            ("DylansGarden", "DylansJunk", "DylansRandom", "DylansClutter")
        )
    }
    artwork = load_art(report, PROVIDER, names)
    properties = {name: tiles[name]["properties"] for name in artwork}
    return artwork, properties


def make(owner, name, props, values, image, images, provider_art):
    if owner != OWNER or name not in ROUTES:
        return None
    generate, peer, digest = ROUTES[name]
    artwork, properties = provider_art
    if peer not in artwork:
        raise ValueError(f"Verified source tile is missing: {name} / {peer}")
    crop, original = artwork[peer]
    if art_hash(values, image) != digest or art_hash(crop, original) != digest:
        raise ValueError(f"Renamed source artwork no longer matches: {name} / {peer}")
    # Provider builders validate their original source metadata, including atlas placement.
    result = generate(PROVIDER, peer, properties[peer], crop, original, images, artwork)
    if result is None:
        raise ValueError(
            f"Verified geometry did not accept its source tile: {name} / {peer}"
        )
    return result
