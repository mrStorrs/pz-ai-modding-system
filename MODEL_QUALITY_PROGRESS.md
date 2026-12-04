# CJS model quality progress

All 14 model packs created for this project are in scope. Work one pack at a time.
Reference target: the original Grapeseed toolbox/cabinet/safe, preserving actual
source shapes, proportions, colors and characteristic details. Do not infer
visual completion from parser success, coverage counts or empty-view checks.

**Model-complete** means every in-scope family has passed source/front/rear/side/assembly
review and native validation at the recorded commit. Installation and in-game
verification are separate columns; unfinished runtime checks remain explicit.
Shared libraries are reviewed once for every map that uses them.

| Pack | Families reviewed | Sprite variants reviewed | Model status | Installed reviewed commit | In-game |
|---|---:|---:|---|---|---|
| cjsCathayaValley3DModels | 88/88 | 256/256 | Model-complete | Yes | Helicopter rebuilt; live first-person confirmation pending |
| cjsCommunityTilePack3DModels | 57/57 | 528/528 | Model-complete | Yes | Cathaya junk piles, industrial additions and six scrap cars pending in-game confirmation |
| cjsConstown3DModels | 91/91 | 231/231 | Model-complete | Yes | pending |
| cjsErikasTiles3DModels | 6/6 | 76/76 | Model-complete | Yes | pending |
| cjsEstate393DModels | 194/194 | 703/703 | Model-complete | Yes | rebuilt command desk pending first-person confirmation |
| cjsGrapeseed3DModels | 82/82 | 267/267 | Model-complete | Yes | 267 bindings registered, 7 inventory probes passed |
| cjsHavenFall3DModels | 266/266 | 892/892 | Model-complete | Yes | 836 bindings registered, 7 inventory probes passed |
| cjsLiuDingTiles3DModels | 52/52 | 240/240 | Model-complete | Yes | pending |
| cjsMelosTilesForMiles3DModels | 53/53 | 491/491 | Model-complete | Yes | pending |
| cjsPertsPartyTiles3DModels | 8/8 | 22/22 | Model-complete | Yes | pending |
| cjsRaccoonCity3DModels | 575/575 | 1698/1698 | Model-complete | Yes | pending |
| cjsRavenCreek3DModels | 1/1 | 4/4 | Model-complete | Yes | pending |
| cjsRoccosTiles3DModels | 269/269 | 1007/1007 | Model-complete | Yes | pending |
| cjsWillowbrookBastion3DModels | 147/147 | 986/986 | Model-complete | Yes | pending |

**14/14 packs model-complete.**

Resume from the [solo work checkpoint](MODEL_AGENT_WORK.md). Keep the
original three Grapeseed models unchanged.

The structured [family ledger](.model-quality/progress.json) records exact
sprite membership, status and review evidence. A family remains unreviewed until
all its variants and parts meet the standard. Same-label artwork can conceal
different colors/contents: compare each variant, not only one label representative.

No automatic save backups. Keep verified mod/config rollback copies before
changes and live installs, use isolated worktrees while the game runs, commit
only task files locally, and do not push.

## Current evidence

- [LiuDing review](.model-quality/liuding-review.md): furniture and custom Begonia doors reviewed.
- [Rocco review](.model-quality/rocco-review.md): all 1,007 variants model-complete.
- [Raccoon review](.model-quality/raccoon-review.md): furniture, gates, and the spiked-log perimeter reviewed and installed.
- [Willowbrook review](.model-quality/willow-review.md): all 986 variants reviewed and installed.
- [Community review](.model-quality/community-review.md): source comparisons and installation evidence.
- [Cathaya review](.model-quality/cathaya-review.md): source comparisons and installation evidence.
- [Constown review](.model-quality/constown-review.md): all 231 variants reviewed and installed.
- [Melos review](.model-quality/melos-review.md): furniture and custom Blackpine County doors reviewed.
- [Estate 39 review](.model-quality/estate-review.md): furniture, sliding doors, stairs, and roofs reviewed and installed.
- [Grapeseed review](.model-quality/grapeseed-review.md): all 267 variants reviewed and installed.
- [Erika review](.model-quality/erikas-review.md): completed model review and installation evidence.
- [Raven Creek review](.model-quality/raven-creek-review.md): completed model review and installation evidence.
- [Begonia first pass](BEGONIA_MODEL_QUALITY.md): original 160-variant review and install history.
- [Custom map doors and gates](.model-quality/map-doors.md): 143 new bindings across five packs.
- Initial installed payload and pack inventory: [rollout](MODEL_MOD_ROLLOUT.md).

## Companion placement repairs

- cjsCommunityTilePack3DModels: [communityTilePackCjsTweaks](communityTilePackCjsTweaks/VALIDATION.md), reviewed commit `0bcc33ccdbd2aac9ca18b74fcee33c719ad9a643`. Linked as a separate local mod. Existing load lists remain unchanged, so the placement fix still needs activation in the intended loadout.

## Scope exclusions

- cjsRaccoonCity3DModels: **shisan_furniture_5 / Bar / Kitagawa Marin** (4 variants). Cannot reproduce sexualized depiction of named minor; source and existing assets unchanged. Omitted from the review totals.
