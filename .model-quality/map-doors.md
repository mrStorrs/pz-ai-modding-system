# Custom map doors and gates

Audited the 25 custom map tokens in the active save against their selected tile
definitions and Viewpoint manifests. The audit found 54 placed custom door and
gate sprites, including ten already bound. All 54 are now accounted for. The updated
packs also cover alternate orientations and the open or closed sprites the
engine selects at runtime.

| Active map | Model pack source | Added bindings | Installed commit |
|---|---|---:|---|
| Raccoon City | Raccoon City | 59 | `66595f50` |
| HavenFall | HavenFall | 56 | `77c72dd9` |
| Begonia Town | LiuDing Tiles | 8 | `58b0e394` |
| Cathaya Valley | Community Tile Pack | 8 | `6a341b2a` |
| Blackpine County | Melos Tiles for Miles | 12 | `0a0169cc` |

The new leaves use the source artwork with finite thickness and open space
between gate bars. The Raccoon City garage model retains the jambs and header
when the panels are raised. The game selects a blank sprite when one Raccoon
City metal gate opens, so that binding uses the original closed gate artwork
on the swung leaf. The game still owns door state, collision, and saved sprites.

The Jill Valentine display (`shisan_resident_53`) now uses the original map
sprite on a shallow two-sided silhouette. Its fitted artwork and pose are
visible from the front and rear. The narrow edge is visible from the side.

The five complete packs passed model loading, source hashes, catalogue
accounting, and Lua registration checks. The active native Viewpoint mesher
gathered all 143 added variants, including 71 verified closed-to-open sprite
transitions. Door geometry and first-person visibility still need to be seen
in the running save after pack reload.

Evidence and the audit catalogue are under `.runtime/custom-door-audit/`.
Workshop payloads were checked. The installed HavenFall and LiuDing source
files differ from their local Workshop copies, so the models use the exact
artwork and properties from the active installed payloads. Model-only updates
were installed while the game was running. SHA-verified rollback
`.runtime/custom-door-audit/install-before-20261120-175058` contains 3,853
mod files and seven configuration files.
