# Raccoon City reference review — in progress

2026-11-16. **13/568 families and 54/1,621 variants reviewed.**
This is an isolated checkpoint, not a completed pack or live install. Remaining
555 families and 1,567 variants are unreviewed. In-game checks remain pending.

All shisan_bathroom variants are approved: the two distinct vanities, complete
black/gold bathtub, rain shower, urinal, standing privacy dividers, closed/open-lid
toilets and four paper-roll variants. The mirrored vanity includes three mirror
panels, open brush cups, bottles, a faucet and flowers. The dark vanity has one
door and two drawers, brass legs and a recessed rectangular basin. The other
vanity has two small upper drawers, a wide lower drawer and an oval basin.

The bath is one curved hollow two-cell object, partitioned once across source
grid cells in every facing. Fixtures have real bowls/openings, flush controls,
hoses, mounting hardware, small waste-pipe elbows and solid backs. Open toilet
lids clear their tanks. Divider poses follow their actual source silhouettes;
missing Facing metadata does not force them into the same pose. Lower paper rolls
34/35 use the matching E/S poses and a measured 30-pixel mounting drop, preserving
original source properties even where Facing is misleading.

Evidence relative to the workspace:

- `.runtime/model-quality/raccoon-source-review/`: initial source contact sheets
  for all 568 families; these are discovery evidence, not model approval.
- `.runtime/model-quality/raccoon-bathroom-all-source.png`: all 34 source sprites.
- `.runtime/model-quality/raccoon-bathroom-review-v2/`: 30 source/before/front/
  rear/side comparisons, every supplied facing and complete bath assemblies.
  All six pages inspected.
- `.runtime/model-quality/raccoon-bathroom-review-v3/`: updated vanity contents,
  aged shower posts and old toilet plumbing; both pages inspected.
- `.runtime/model-quality/raccoon-bathroom-review-v4/`: final small toilet elbows
  in all four facings, superseding v3 plumbing. The page was inspected.

Native installed-Viewpoint loading, source hashes, Lua syntax and registration
checks pass for all 1,621 model/binding pairs, zero unresolved. Current pack
budget: 209,226 triangles, maximum 1,744, seventeen atlas pages, 100,270,080 RGBA
bytes with four mip levels (95.62 MiB), unchanged from the baseline texture budget.
These are static counts, not measured frame times. All 64 offline regressions and
undefined-name checks pass. Ray probes verify that cabinet tops cannot cover
basin cavities, open bowls expose their floors, urinal openings reach the inner
back and open lids clear their tanks. Area checks verify that bath sections
retain each surface once across all four facings.

All source IDs/properties are unchanged. Outside the 34 bathroom and 16 rebuilt bedroom variants,
vertex/normal geometry matches the baseline. Other UVs can change when shared
atlases repack; those families remain unreviewed. The live Workshop source was
checked against item 3388468313: all three source texture packs and the tile
definition are byte-identical. No source maps, collision, gameplay, loot,
registration behavior or loadout files changed. No runtime scans or per-frame
Lua were added. Hidden sides are inferred from the visible art.

Verified phase rollback: `.runtime/model-quality/raccoon-before-20261116-132238/`
(1,667 mod files plus seven configuration files verified). No game launch,
closure, test-object injection, save mutation or automatic save backup occurred.
The live project remains at baseline 23726e0; this worktree is not installed.

Next: bedroom books, computers, chairs, bass guitar and mounted trophies, then
the remaining furniture families.
Keep all unreviewed families explicit in the shared progress ledger.

Approved bathroom checkpoint: `de2b26300b5cabd9221feb1494918dec775c63cc`.


Bedroom storage checkpoint: sixteen rebuilt variants across five families,
plus four retained door-curtain variants (one family). Three bedside designs
preserve rounded stacked drawers, cream cabinet sides with white drawer fronts,
and woven rattan with a stone top. The marble console is a single two-cell bridge
with end walls. The wardrobe is one three-cell assembly with three physical bays,
six glazed front sections, clothing on hangers, source-matched bags and boxes,
drawers and four pairs of shoes. Empty upper sections remain empty. Hidden sides
are inferred; no opaque panes cover the wardrobe interior.

All seven pages of `raccoon-bedroom-review-v1/` (32 comparisons) were inspected;
only the five storage families and thin fabric door curtains are approved from
that gallery. The remaining bedroom objects are still unreviewed. The final four
cabinet finish comparisons in `raccoon-bedroom-review-v2/00.png` were inspected.
These galleries are under `.runtime/model-quality/`. Exported front/rear/side
views include whole console/wardrobe assemblies and every supplied facing.
Area regressions prove each assembly surface is partitioned once. Ray probes
verify clear wardrobe openings and empty upper sections; garment bounds stay
inside their physical bays. All 1,605 other OBJ vertex/normal streams match the
bathroom checkpoint, and all 1,621 source IDs/properties are unchanged.

Storage-phase rollback: `.runtime/model-quality/raccoon-bedroom-before-20261116-135953/`
(1,668 mod files and seven configuration files verified). No findings remain in
the scoped static review; runtime placement, pickup and performance checks remain
pending. This partial pack remains isolated and is not installed.

Approved storage checkpoint: `d3fa38d494362deec62eba8ad1bbed378990c655`.
