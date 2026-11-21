# Raccoon City reference review — in progress

2026-11-20. **567/567 families and 1,617/1,617 variants reviewed.**
This is an isolated checkpoint, not a completed pack or live install. Remaining
All source and native-loader checks passed. In-game checks remain pending.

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
budget: 2,265,578 triangles, maximum 4,992, 34 atlas pages, 345,374,720 RGBA
bytes with four mip levels (329.38 MiB).
These are static counts, not measured frame times. All 317 offline regressions and
undefined-name checks pass. Ray probes verify that cabinet tops cannot cover
basin cavities, open bowls expose their floors, urinal openings reach the inner
back and open lids clear their tanks. Area checks verify that bath sections
retain each surface once across all four facings.

All source IDs/properties are unchanged. Each checkpoint below records its
geometry delta against the preceding approved commit. Shared atlas UVs can repack
without changing vertex/normal streams. Families absent from the approval ledger
remain unreviewed. The live Workshop source was
checked against item 3388468313: all three source texture packs and the tile
definition are byte-identical. No source maps, collision, gameplay, loot,
registration behavior or loadout files changed. No runtime scans or per-frame
Lua were added. Hidden sides are inferred from the visible art.

Verified phase rollback: `.runtime/model-quality/raccoon-before-20261116-132238/`
(1,667 mod files plus seven configuration files verified). No game launch,
closure, test-object injection, save mutation or automatic save backup occurred.
The live project remains at baseline 23726e0; this worktree is not installed.

All 12 kitchen families (40 variants) are now approved. All three TV families (ten variants) are approved. Two timber-support families (eight variants) are approved. Both covered-body families (eight variants) are approved. The coffee cart (two variants) is approved. All fourteen shisan_furnace families (50 variants) are approved. Current work uses continuous family builders with parent review and finishing; exact pending families are in MODEL_AGENT_WORK.md.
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


Small bedroom props checkpoint: fourteen variants across five families replace
coarse proxies with source-sized books/accessories, a thin all-in-one monitor with
separate white keyboard/mouse, slim open laptops in front and rear poses, and a
padded ivory chair with a closed back and tapered dark legs. The source-labelled
BooksandTea includes an upright round framed accessory with a top loop and a
lidded gray cylinder; no clock hands or invented tea cup were added there. The
separate Books artwork has a hollow white cup/saucer and a small black accessory.
Laptop rear views use render-only turns, preserving original Facing properties.

Two bass variants (one family) have sculpted double cutaways, a sunburst finish,
mottled pickguard, pale fretted neck, four strings, four tuners, pickups, bridge
and chrome control plate. Their measured source poses lean in opposite directions;
both still touch the floor. The stock model's invented stand was removed.

All five pages of `.runtime/model-quality/raccoon-props-review-v1/` (24 comparisons,
including previously approved storage) were inspected. Only the fourteen new
prop variants are added from that gallery. Final bass source/before/exported
front/rear/side comparisons for both facings were inspected in
`.runtime/model-quality/raccoon-bass-review-v3/00.png`. Earlier bass galleries
are superseded. These are static approvals; placement and runtime checks remain
pending. Native validation passes all 1,621 bindings; all other 1,605 OBJ
vertex/normal streams match the storage checkpoint and source IDs/properties
remain unchanged. Texture memory remains 95.62 MiB with four mips. New regression
probes protect solid chair backs, floor contact, cup cavities and render-only
laptop/bass poses. No findings remain in the scoped static review.

Verified phase rollback: `.runtime/model-quality/raccoon-props-before-20261116-064016/`
(1,668 mod files plus seven configuration files verified). This checkpoint is not
installed. The initial trophy probes were drafts; the approved reconstruction described
below supersedes them.

Approved small-props checkpoint: `1ca6d7ad3eeee77ce3e4d2a43fbc028e35bacad4`.


Mounted trophy checkpoint: all four variants across two families are reviewed,
completing all 14 bedroom families (40 variants). Heads use closed rounded
surfaces traced from the original photographed silhouettes, retaining their
source detail. They have modeled curved horns/branched antlers and shaped,
beveled wooden shields. The near/far horns, antler tines and shield outlines
follow measured source pixels. A shield bevel initially mistaken for part of a
horn was corrected. E variants mirror the verified S geometry and winding to
match the artwork and opposite wall, while original Facing/attachment properties
remain unchanged. Hidden surfaces and volume are inferred from the single source
view; these are rounded reconstructions, not recovered upstream 3D meshes.

All four exported source/before/front/rear/side comparisons in
`.runtime/model-quality/raccoon-trophies-review-v2/00.png` were inspected; this
supersedes v1 and all direct draft probes. Full native validation passes all
1,621 bindings, source hashes and registration checks. There are no unresolved
entries. All other 1,617 OBJ vertex/normal streams match the small-props checkpoint;
source IDs/properties remain unchanged. Texture memory remains 95.62 MiB with
four mips. All 72 regressions and undefined-name checks pass. New tests protect
closed head topology, outward shield surfaces and reflected artwork poses.
Concave shield backs were explicitly triangulated after native winding checks
rejected the initial polygon fan. No findings remain in this scoped static review;
wall placement, pickup and runtime performance still require in-game checks.

Verified phase rollback: `.runtime/model-quality/raccoon-trophies-before-20261116-065453/`
(1,668 mod files plus seven configuration files verified). The live symlink still
resolves to the baseline main project; the partial Raccoon pack is not installed.
The current console contains baseline asset load messages, not runtime evidence
for these worktree changes. No save or load-list changes occurred.

Approved trophy checkpoint: `96c187e9b718212e8fe41be3ebe2296d80a9b012`.


Kitchen chair checkpoint: all twelve variants across three families are approved.
The worn chair has four seat planks, narrow back stiles and a rounded back rail;
the amber chair has a rounded seat and four individual back spindles. Both have
tapered, splayed legs and continuous wood mapping. The teal chair has a padded
curved shell, source-derived brocade fabric, metal piping, thin legs and black
feet. The arm gaps remain open, and inner/outer back surfaces face outward.
Black foot caps terminate flat at Z=0; a tilted-cap floor intrusion caught by the
floor-contact regression was corrected. Hidden surfaces are inferred from the
visible construction and finish.

All three pages of `.runtime/model-quality/raccoon-kitchen-chairs-review-v1/`
(12 source/before/exported front/rear/side comparisons, every supplied facing)
were inspected. Discovery evidence includes all three source assembly sheets in
`.runtime/model-quality/raccoon-kitchen-source/` and all seven baseline comparison
pages in `.runtime/model-quality/raccoon-kitchen-baseline/` (32 comparisons).
Those discovery sheets do not approve the other nine kitchen families.

Native loading passes all 1,621 bindings with zero unresolved and unchanged
source IDs/properties. The other 1,609 OBJ vertex/normal streams match the trophy
checkpoint. Shared atlas repacking can change their UV coordinates, but their
approved shapes remain unchanged. Texture memory stays at 95.62 MiB with four
mips. All 75 regressions and undefined-name checks pass. The new probes protect
floor contact, four real spindles with open gaps, shell thickness and arm openings.
The existing planar material-coordinate helper was renamed for reuse without
changing its arithmetic or prior callers' behavior. No findings remain in this
scoped static review. Placement/pickup and runtime performance remain pending.

Verified phase rollback: `.runtime/model-quality/raccoon-kitchen-before-20261116-072058/`
(1,668 mod files plus seven configuration files verified). No live installation,
load-list change, game launch or save mutation occurred.

Approved kitchen-chair checkpoint: `f846c6b6c7b25e82036ecdcfa52990569e43578a`.


Kitchen table checkpoint: eight variants across two families are approved. Each
is one complete two-cell table partitioned across the source grid. The white
marble table has a continuous source-derived top and two real steel loop supports,
with clear openings and grounded lower crossbars. The printed table has four
turned wooden legs, a solid hidden tabletop and a draped, double-sided cloth skirt
with a white hem. Source-stitched artwork retains the green/white print; hidden
fabric uses matching rectified source motifs. Shared reference caching preserves
identical print data across repeated section/facing builds. Source-baked floor
shadows are not geometry. Hidden construction is inferred.

All four source/before/exported front/rear/side whole-assembly comparisons in
`.runtime/model-quality/raccoon-tables-review-v1/00.png` were inspected. All
1,621 bindings load natively with zero unresolved, unchanged source IDs/properties
and unchanged texture budget (95.62 MiB with four mips). All other 1,613 OBJ
vertex/normal streams match the kitchen-chair checkpoint. All 79 regressions and
undefined-name checks pass. Tests verify exact once-only assembly area across
both facings, open loop supports, solid undersides, grounded legs and stable print
caching. Loop floor contact is checked within 0.0001 world units, allowing the
miter's measured 0.000021-unit rounding gap. Static review has no remaining
findings; in-game placement/pickup and measured runtime performance remain pending.

Verified phase rollback: `.runtime/model-quality/raccoon-tables-before-20261116-073953/`
(1,668 mod files plus seven configuration files verified). This partial pack
remains isolated. No save, source map, gameplay, loot or load-list changes occurred.

Approved kitchen-table checkpoint: `ab1e78337efa7db014d22a105dc79a277f9c4a6f`.


Seafood display checkpoint: six variants across three families are approved.
The stepped display has a tiled base, a lower pool, a real wooden ledge, red cap
and fine glass frames. Its E pose needs a -0.15 Y origin correction: measured
source ground corners project to (76.8,246.4) for S and (51.2,246.4) for E,
matching the artwork within a source pixel. Gameplay Facing/attachment data stays
unchanged. The blue-water displays have panelled white cabinets, black rims,
separate lower liquid surfaces, glass frames and the original yellow label.
Showcase2/3 artwork and trim are byte-identical in both facings; they share the
same authored construction. An offline guard rejects future source-art drift
rather than silently reusing the model.

All six source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-seafood-review-v2/` were inspected across both
pages. This supersedes v1, which exposed the incorrect E origin and baked
reflections rotating onto foreground glass. Glass now uses low-alpha tinted
panes instead of painted scene reflections. Current CPU previews alpha-test
those panes; actual in-game transparency still needs verification. Water and
wood retain matching source-derived detail. Hidden surfaces are inferred.
The active Viewpoint shader resources were inspected before choosing standard
PNG alpha; no shader, renderer or gameplay API was changed.

Native loading passes all 1,621 model/binding pairs, zero unresolved and unchanged
source IDs/properties. All other 1,615 OBJ vertex/normal streams match the table
checkpoint. Texture memory remains 95.62 MiB with four mips. All 84 regressions
and undefined-name checks pass, including stepped heights, open water surfaces,
correct floor origins, low-alpha glass and negative source-variant drift checks.
Static review has no remaining findings; runtime placement, transparency,
container interaction and measured frame times remain pending.

Verified phase rollback: `.runtime/model-quality/raccoon-seafood-before-20261116-075409/`
(1,668 mod files plus seven configuration files verified). No live install,
source-map change, load-list change, game launch or save mutation occurred.

Approved seafood-display checkpoint: `132fb45b9239325c83972aa62a9c67c2596ec5a7`.


Stocked freezer checkpoint: six variants in one three-cell family are approved.
The white grounded cabinet has a gray footer, front grille, six inset trays,
36 raised products including open shell cavities, fine glass frames and twelve
separate printed price boards with solid backs and stems. Visible food detail
comes from the original art; products obscured by boards reuse visible texture
patches of the same kind. Hidden construction is inferred. Low-alpha panes use
the same standard PNG path as the approved seafood displays; CPU previews omit
these panes, so actual game transparency remains pending.

Both source/before/exported front/rear/side whole-assembly comparisons in
`.runtime/model-quality/raccoon-freezer-review-v2/00.png` were inspected.
Native loading passes 1,621 bindings with zero unresolved, unchanged source IDs
and properties, 250,762 triangles total, maximum 2,962, and unchanged 95.62 MiB
texture budget with four mips. All other 1,615 OBJ vertex/normal streams match
132fb45. All 90 regressions and undefined-name checks pass. A shared divider
fix gives faces exactly on a cell plane one owner; tests protect boundary,
near-boundary and crossing faces, UV continuity and complete S/E freezer area.
Open shell floors and raised menu-board bounds also have regression probes.
No findings remain in this scoped static review. Runtime placement, container
access, transparency and measured frame times remain pending.

Verified phase rollback: `.runtime/model-quality/raccoon-freezer-before-20261116-083321/`
(1,668 mod files plus seven configuration files verified). The partial pack is
isolated; no live install, game launch, source-map, gameplay, load-list or save
change occurred.

Approved stocked-freezer checkpoint: `a8196867f29554c813d487bf00d30cc57ea6e60f`.


Kitchen props checkpoint: eight variants across the final three kitchen families
are approved. The two tabletop settings contain two/three individual plates with
pink centers, square trimmed mats, paired hollow stemmed glasses, a real open
vase with branched pink flowers, or two dark bottles. These replace the unrelated
single-mug proxies. Tabletop bases remain at local Z=0 and retain placement flags.

The wall rack has a brown bracket/post, curved braces, five wrought hooks, a
sagging chain of alternating open links and five separate irregular cured cuts.
Cuts have closed horizontal cross-sections and tapered ends; visible marbling is
sampled from the E artwork. Rear/side thickness and unseen surface detail are
inferred. Baked floor shadows are excluded. Review rejected camera-aligned depth
inflation that sheared opposite views, and inward chain-link winding was fixed.

Both pages of `.runtime/model-quality/raccoon-kitchen-props-review-v3/`
(eight source/before/exported front/rear/side comparisons, every supplied facing)
were inspected. This supersedes v1/v2 rack geometry and texture drafts. All 94
regressions and undefined-name checks pass, including hollow glassware, tabletop
floor contact, closed outward cuts, level sections and outward alternating links.
Native Viewpoint loading passes 1,621 bindings with zero unresolved, 274,954
triangles total, maximum 3,660, and unchanged 95.62 MiB texture budget with four
mips. All 1,613 other OBJ vertex/normal streams match a819686 and all sprite
IDs/properties are unchanged. Static review has no remaining findings; in-game
placement, pickup, transparency and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-kitchen-props-before-20261116-085829/`
(1,668 mod files plus seven configs SHA-verified). Active 42.22 metadata,
dependencies, source hashes and live symlink were checked. The console contains
baseline asset-load entries and unrelated fluid-name/translation warnings; it
cannot validate these isolated edits. Live remains at 23726e0. No source map,
load-list, loot, gameplay, save or running-game changes occurred.

Approved kitchen-props checkpoint: `525046c9f9961e5f0e7eaedf93fdd5c6df3319d1`.


TV checkpoint: ten variants across all three shisan_tv families are approved.
The luxury wall screen is a thin panel with a small rear housing. The bar TV has
beveled corners, a pitched screen, a reinforced source-textured rear shell,
actual ribs/fasteners, pivot bearing, articulated arm, wall plate and a visible
red cable loop. Source rear poses require different panel/arm positions relative
to their wall plates; render-only pose corrections retain the attached wall
plane and all source properties. Measured plate-foot projections stay within
3.2 source pixels in all four facings. S/E cable visibility is reviewed from the
actual exported assets; a ray regression protects its reference-facing opening.

The antique CRT has a source-derived wood finish, chrome bezel, a genuinely
curved screen, raised controls, two outward-facing side handles and two separate
tapered rear lobes. Screen/control colors come from the source S artwork; back
construction follows the supplied N/W art. Hidden details are inferred. An
inward handle-face draft and source-edge contamination in the wood texture were
corrected before native export. Source TV state, CustomItem, IsoTelevision,
wall/tabletop and signal flags remain unchanged.

All ten source/before/exported front/rear/side comparisons across both pages of
`.runtime/model-quality/raccoon-tv-review-v2/` were inspected. Discovery includes
the complete source TV sheet and both baseline comparison pages. Native Viewpoint
loading passes all 1,621 bindings with zero unresolved, 279,658 triangles total,
maximum 3,660, and unchanged 95.62 MiB texture budget with four mips. All other
1,611 OBJ vertex/normal streams match 525046c; all source IDs/properties match.
All 99 regressions and undefined-name checks pass, including thin screen depth,
CRT screen curvature, separate rear lobes, grounded tabletop poses, both handle
normals, measured mount feet and cable visibility. Static review has no remaining
findings. In-game placement/pickup, wall alignment, TV interaction/on-off display
and measured frame times remain pending; existing console logs cover the baseline.

Rollback: `.runtime/model-quality/raccoon-tv-before-20261116-091733/`
(1,668 mod files plus seven configs SHA-verified). Work remains isolated and live
stays at 23726e0. No source-map, gameplay, Lua, load-list or save changes occurred.

Approved TV checkpoint: `b2392c812551cee155dad287a8096c459a8415cd`.


Timber support checkpoint: eight variants across both straight/corner families
are approved. Round closed timbers have grounded splayed feet, source-derived
bark, light cut ends and three raised rope ridges at their lashings. The straight
frame has front rails, rear braces and a low rear rail; the corner is a separate
L-shaped three-post frame with two perpendicular pairs of rails. Both contain
two stacked profiled tires and a leaning third tire with a real open center.
Source-facing poses retain the different upright-tire visibility. Hidden sides
and exact cross-sections are inferred. Source-baked floor shadows are excluded.

Only exposed rope ridges need geometry; their buried edges end inside the timber.
This keeps the straight/corner models at 3,700/3,604 triangles, including all
three tires, with no runtime scans or extra Lua. All eight source/before/exported
front/rear/side comparisons in both pages of
`.runtime/model-quality/raccoon-supports-review-v1/` were inspected. Discovery
also inspected all three furnace source sheets (34 assemblies), all seven
baseline comparison pages and the complete enlarged eight-pose support sheet.
Those discovery views do not approve the other furnace families.

Native Viewpoint loading passes all 1,621 bindings with zero unresolved, 307,914
triangles total, maximum 3,700, and unchanged 95.62 MiB four-mip texture budget.
The other 1,613 OBJ vertex/normal streams match b2392c8 and all source
IDs/properties are unchanged. All 103 regressions and undefined-name checks pass.
New probes protect open outward tire rings, flat closed post feet, grounded
poses, three-tire volume conservation independent of tessellation, the corner's
second upper rail, and a 4,000-triangle per-support limit. Static review has no
remaining findings. In-game placement/pickup and measured frame times remain
pending; native loading and triangle counts do not establish runtime performance.

Rollback: `.runtime/model-quality/raccoon-fence-before-20261116-093545/`
(1,668 mod files plus seven configs SHA-verified). Live remains unchanged at
23726e0; no source-map, Lua, gameplay, load-list, running-game or save changes.
Current review summaries are synchronized here and in the pack's QUALITY.md;
historical freezer validation figures are restored to their actual checkpoint.

Approved timber-support checkpoint: `31442f5df063db1a30edbb1a7bb2f606bdf07c0a`.


Covered-body checkpoint: eight variants across both two-cell families are
approved. The plastic wrap has an irregular compressed body, three binding ties
and thin pleated gathering fans, with no opaque end discs. The white cover has a
raised head/body profile, a rectangular folded skirt, a closed underside and the
small visible hand. Both source orientations contribute their own visible folds
and staining; hidden cross-sections remain inferred. Low-alpha source floor
shadows are excluded. These are static moveable decorations, not new corpse or
character behavior.

The E artwork has its raised/head end in source cell (0,0), opposite a standard
270-degree turn of the S assembly. Its render mesh turns 90 degrees instead,
then partitions against the original source world cells. Source Facing/grid and
all gameplay flags remain unchanged. Regression probes protect that ordering,
whole-assembly area conservation across both facings, grounded bases, the raised
cloth form, rectangular foot drape and absence of a solid wrap-end disc.

All four source/before/exported front/rear/side whole-assembly comparisons in
`.runtime/model-quality/raccoon-covered-bodies-review-v2/00.png` were inspected.
The initial export added an unnecessary atlas page; cropping each reference to
its artwork plus eight pixels of padding restores the existing 17 pages and
95.62 MiB four-mip texture budget. A source-pixel alignment regression protects
the crop offsets. The final native loader passes 1,621 bindings, zero unresolved,
309,702 triangles total and maximum 3,700. All other 1,613 OBJ vertex/normal
streams match 31442f5. All 108 regressions and undefined-name checks pass; source
IDs/properties remain unchanged. Static review has no remaining findings.
In-game placement/pickup, cell assembly and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-covered-bodies-before-20261116-095319/`
(1,668 mod files plus seven configs SHA-verified). Live remains at 23726e0. No
source-map, loot, gameplay, Lua, load-list, running-game or save changes occurred.

Approved covered-body checkpoint: `e9c369cb60196b624f670700e72802d395fcf5c5`.


Coffee-cart checkpoint: both variants of one family are approved. The cart has
four red casters, round posts, an actual wire shelf, an open blue dish tub,
source-finished steel cabinet panels and an open canister bay. The brewer has
three carafes with hollow glass bodies, separate coffee volumes, open handles,
lids, spouts and warming positions. Other parts include two upper blue/red tins,
one lower tin, an open filled pail with its wire handle, white cup stacks and
loose cups, a warmer and the hanging power lead. Label and steel samples come
from the source art; unseen construction and occluded stack details are inferred.
An overly tall housing and solid side-panel draft were corrected before export.
The E footprint uses a measured render-only origin correction; source properties
remain unchanged.

Both source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-coffee-cart-review-v1/00.png` were inspected.
Native loading passes all 1,621 bindings with zero unresolved, 317,910 triangles
total, maximum 4,164 and unchanged 17-page/95.62 MiB four-mip texture budget. Both
cart models use 4,164 triangles. All other 1,619 OBJ vertex/normal streams match
e9c369c; all source IDs/properties match. All 113 regressions and undefined-name
checks pass. New probes protect cup cavities, open carafe handles, the tub floor
below its rim, the open canister bay/lower storage and grounded caster poses.
Glass uses standard PNG alpha; CPU previews do not establish actual game
transparency. Static review has no remaining findings. In-game placement/pickup,
container access, glass appearance and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-prep-carts-before-20261116-101642/`
(1,668 mod files plus seven configs SHA-verified). Live remains at 23726e0. No
source-map, gameplay, Lua, load-list, running-game or save changes occurred.

Approved coffee-cart checkpoint: `dafb27dd90c369853f1399e9a29321277c43b321`.


Grinder preparation-table checkpoint: all four sprites of one two-cell family
are approved. Both facings retain the complete steel frame, four casters, lower
shelf, six fitted cream trays, an open-grip yellow potato crate with individual
potatoes, dough and meat boards, knife, loose food and green stalks. The grinder
has a closed motor cap, raised emergency button, separate outlet and a hollow
hopper with a real feed opening. Source crops supply metal, potato and meat
finishes; hidden construction is inferred. Initial dark end cap, obscured button
and food-tinted counter sample were corrected before final export.

Both whole source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-grinder-table-review-v1/00.png` were inspected.
Native loading passes all 1,621 bindings, zero unresolved, 325,106 triangles,
maximum 4,164 and unchanged 17-page/95.62 MiB four-mip texture budget. All other
1,617 OBJ vertex/normal streams match dafb27d; source IDs/properties are unchanged.
All 118 regressions and undefined-name checks pass. New probes cover whole-table
partitioning, grounded casters, the hollow hopper/feed neck, closed motor cap,
visible stop button, open crate grip and tray-stack clearance. Static review has
no remaining findings. In-game placement/pickup, container access, two-cell
assembly and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-grinder-table-before-20261116-104050/`
(1,668 mod files plus seven configs SHA-verified). Live remains at 23726e0.
No map, gameplay, Lua, load-list, running-game or save changes occurred.

Approved grinder-table checkpoint: `afe88f3c3faee1824e881dacb453683896aaac44`.


Commercial-range checkpoint: all six families and twenty sprites are approved.
Distinct builds retain the single gas hob and stockpot, four real wire fryer
baskets (two filled), the recessed chopped-green well and separate patty/round
hotplate, five steaks and six pale rounds, two gas hobs with cucumber board and
filled bowl, and the skewer grill with soup bowl, stockpot and lower cookware.
Cabinets have individual doors or stacked drawers, curved handles, dark handle
recesses, source-specific knob counts, panel seams and grounded adjustable feet.
The two open storage bays remain open from both long sides. The lower grill tray
leans against its frame instead of floating through the pot. Source crops supply
brushed steel and cooked-meat detail. Hidden construction and food depth are
inferred from the supplied two-dimensional artwork.

Source inspection established different render poses within this sheet:
ranges 1–3 show their backs in S and controls in E; ranges 4–6 reverse that.
The render-only E turn is 90 degrees, preserving source section/content order.
Original Facing, SpriteGridPos, container and other properties remain unchanged.
The initial draft's covered vegetable well, one-sided storage openings, wrong
right-hand cabinet layout, sparse food counts and ungrounded tray were corrected.

All twelve whole source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-ranges-review-v5/00.png` through `02.png` were
inspected. Native loading passes 1,621 bindings, zero unresolved, 366,462 triangles
total, maximum 4,164 and unchanged 17-page/95.62 MiB four-mip texture budget.
All other 1,601 OBJ vertex/normal streams match afe88f3; source IDs/properties,
source hashes, candidate coverage and exclusions match. All 124 regressions and
undefined-name checks pass. New tests protect both-facing cell partitioning,
source-specific control sides, grounded feet, open pot/basket cavities, an
unsealed vegetable well and storage openings from both sides. Static review has
no remaining findings. In-game placement/pickup, cooking/container interactions,
two-cell assembly and measured frame times remain pending. Current console data
belongs to the unchanged installed baseline, not these isolated assets.

Rollback: `.runtime/model-quality/raccoon-ranges-before-20261116-110805/`
(1,668 mod files plus seven configs SHA-verified). Live remains at 23726e0. No
source-map, gameplay, Lua, load-list, running-game or save changes occurred.

Approved commercial-range checkpoint: `5f607ad78c05a70f23dd2878ad4e9382369166c6`.


Flip-cover oven checkpoint: all four facings of one family are approved. The
appliance has a closed inner oven box, open doorway, five levels of rack guides,
a wire rack, five raised controls, four separately built hob burners, an upright
metal cover with hinge/rim, short grounded feet and a hinged framed door with
inner panel and projecting handle. Its open rear chassis exposes the oven back,
service housing, fasteners and two routed cables. Source steel is sampled from
an unobstructed side panel; an initial sample containing a dark edge was replaced.
Hidden assembly and material depth are inferred from the source art. Standard
S/E/N/W rotations match these four references without altering source metadata.

All four source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-flipcover-review-v1/00.png` were inspected.
Native loading passes 1,621 bindings, zero unresolved, 377,278 triangles total,
maximum 4,164 and unchanged 17-page/95.62 MiB four-mip texture budget. Each oven
uses 2,716 triangles. The other 1,617 OBJ vertex/normal streams match 5f607ad;
source properties, hashes, coverage and exclusions match. All 128 regressions and
undefined-name checks pass. New probes protect the open cavity, low hinged door,
raised cover, grounded four-facing poses and exposed rear wires. Static review
has no remaining findings. In-game placement/pickup, stove interactions and
measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-flipcover-before-20261116-112143/`
(1,668 mod files plus seven configs SHA-verified). Live remains at 23726e0.
No map, gameplay, Lua, load-list, running-game or save changes occurred.

Approved flip-cover oven checkpoint: `e6029716755d6d4dc64f9acecbd5180482840b5c`.


Camping cooking-station checkpoint: the four sprites of this two-cell family
are approved. Both facings preserve the raised metal hood with rounded end caps,
handle/hinges, elevated warming rack with burger stack and two buns, loaded main
grill, glowing coal surface, cutting board, cucumber, sliced food, green stalks,
knife and five-slot knife block. Other pieces include two side tables, a lidded
pot, folded hanging towel, two bottles, an open stemmed goblet, condiment jars,
plated food, hanging utensils, lower pot/canister, plate stacks, stocked crates,
sloped front hatches, empty tray frames and grounded caster supports. Source
patches supply steel and steak detail; hidden construction and food depth are
inferred. Actual food-shaped meshes sit above separate grate bars. Buried coal
sides and excessive radial subdivisions were removed to keep each section below
5,000 triangles. Initial inward hood caps, low warming rack and shallow main
cooking area were corrected. Glass alpha uses the existing RGB-material helper
followed by an explicit alpha assignment; the failed draft was never promoted.

Both complete source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-camping-review-v5/00.png` were inspected.
Native loading passes all 1,621 bindings, zero unresolved, 393,462 triangles total,
maximum 4,912 and unchanged 17-page/95.62 MiB four-mip texture budget. The other
1,617 OBJ vertex/normal streams match e602971; source IDs/properties, hashes,
coverage and exclusions match. All 133 regressions and undefined-name checks
pass. Probes protect two-facing whole-station partitioning, grounded support,
outward hood end caps, open lower storage, both side tables and the goblet bowl.
Static review has no remaining findings. In-game placement/pickup, stove and
container interaction, two-cell assembly, glass alpha and measured frame times
remain pending. All 14 shisan_furnace families and 50 sprites are now approved;
the remaining 518 Raccoon families retain their unreviewed status.

Rollback: `.runtime/model-quality/raccoon-camping-before-20261116-112547/`
(1,668 mod files plus seven configs SHA-verified). Live remains at 23726e0.
No map, gameplay, Lua, load-list, running-game or save changes occurred.

The next source sheet, shisan_furniture_1, has been inspected in full:
`.runtime/model-quality/raccoon-furniture1-source/000.png` through `003.png`
(40 assemblies) and `raccoon-furniture1-baseline/00.png` through `07.png`
(40 complete before/exported comparisons). This is discovery evidence only.
Notable baseline problems include duplicated shelf parts, block-shaped medical
beds, wooden substitutes for metal road barriers and sliced bed/wardrobe forms.

Approved camping-station checkpoint: `97984628d93f2f5410284e8d4154d9ba25ed45d0`.


Steel-shelf and road-barrier checkpoint: all fifteen sprites of five families
are approved. Each of the three shelf families now forms one three-tier frame
with four L-section corner posts, solid sheet-metal tops/undersides and narrow
edge lips. The green military frame retains its silver diamond-plate finish;
the other two retain tier-specific blue/green rusted sheet metal. All S/E art
for the Metalworking and Solar Energy shelves was checked pixel-identical, so
those finishes are shared. Shelf photographs are rectified into object space;
unobstructed portions of both views replace foreground-post occlusion. The first
single-view draft wrongly printed a diagonal post onto each shelf and was fixed
before native export. The two-cell partition preserves every surface once.

The straight S/E and corner road barriers replace the previous wooden A-frames.
They have a curved tubular upper rail, seven thin rungs, low crossrail, rusted
metal finish, splayed gray feet and grounded pads. The corner retains both
perpendicular rails and shares its junction upright. Render poses follow the
actual artwork, including the corner's absent Facing metadata. Hidden material
thickness and joints are inferred; all source properties remain unchanged.

All nine source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-shelves-barriers-review-v1/00.png` and `01.png`
were inspected. Native loading passes all 1,621 bindings, zero unresolved,
395,994 triangles total, maximum 4,912 and unchanged 17-page/95.62 MiB four-mip
texture budget. Whole shelves use 204 triangles; barriers use 604 straight or
1,180 corner. The other 1,606 OBJ vertex/normal streams match 9798462; source
properties, hashes, coverage and exclusions match. All 139 regressions and
undefined-name checks pass. New probes protect whole-shelf partitioning, three
closed tiers, open gaps without middle posts, thin grounded metal barrier poses,
open rungs and both corner rails. Static review has no remaining findings.
In-game placement/pickup, two-cell shelf assembly and measured frame times remain
pending. The installed baseline and its log remain separate from this worktree.

Rollback: `.runtime/model-quality/raccoon-shelves-barriers-before-20261116-113945/`
(1,668 mod files plus seven configs SHA-verified). Live remains at 23726e0.
No map, gameplay, Lua, load-list, running-game or save changes occurred.

Approved shelf/barrier checkpoint: `654ae458ed006e544d314a089b011ff51fa65641`.


Medical trolley, plain bookcase and camp-pot checkpoint: all nine sprites of
three families are approved. The medical trolley replaces the bed-shaped blocks
with an open folding steel chassis, four caster assemblies, pivots, side guards,
foot rail, three rounded yellow pads, a raised backrest and two retaining belts.
Its S source cells run along Y, with the head in cell 0 and foot in cell 1; E
runs along X. Standard orientation preserves those source positions exactly.
The six-compartment bookcase has seven thick boards, real open bays, side walls
and a closed back in every facing. Source grain uses explicit rectangular UVs;
primitive diamond UVs had skewed the first draft. Baked interior shading retains
the reference's dark cavities without runtime lighting work or added geometry.

The camp pot has a hollow rounded rusted bowl, three thin tripod poles, top
binding/cap, an alternating linked chain, three suspension branches and charred
sticks above a grounded ash patch. Source projection guided the asymmetric feet,
low bowl and tall support. The first repeated triangle texture was replaced by
continuous cylindrical bowl UVs. Crop-derived rust, cushion cloth and wood grain
retain the source finishes; hidden construction and surface depth are inferred.
The model skill now records explicit directional UVs and removal of foreground
fixture pixels before mapping sampled surfaces.

All seven source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-gurney-bookshelf-camp-review-v1/00.png` and
`01.png` were inspected. Native loading passes all 1,621 bindings, zero unresolved,
402,630 triangles total, maximum 4,912 and unchanged 17-page/95.62 MiB four-mip
texture budget. Whole trolley/bookcase/pot counts are 1,772 / 132 / 2,900 triangles.
The other 1,612 OBJ vertex/normal streams match 654ae45; source properties,
hashes, coverage and exclusions match. All 144 regressions and undefined-name
checks pass. Probes protect trolley cell ownership, grounded wheels, raised head
and open chassis; six accessible bookcase bays/closed rear; and a deep open bowl
above grounded ash. Static review has no remaining findings. In-game placement/
pickup, multi-cell trolley assembly, furniture interactions and measured frame
times remain pending. Live remains at the unchanged 23726e0 baseline.

Rollback: `.runtime/model-quality/raccoon-gurney-bookshelf-camp-before-20261116-115120/`
(1,668 mod files plus seven configs SHA-verified; the pre-edit model skill is also
preserved under `instructions/`). No map, gameplay, Lua, load-list, running-game
or save changes occurred.

Approved trolley/bookcase/camp-pot checkpoint: `10cd8f53ac43e33bd2d5baf6722fdb634827a56b`.


Refrigeration checkpoint: fourteen sprites of four families are approved after
parent finishing. Cooler and Fresh cases have rounded grounded bodies, real
recessed four-section basins, inner walls, glass perimeter panels, raised corner
posts, tubular rims and distinct source labels; Fresh also retains its small
price cards. The supermarket case has a deep well under four sloping frosted
sliding panes, actual lid tracks, framed ends, grilles and control patches. The
upright refrigerator has separate door/header volumes, a projecting handle,
raised vent slats, casters and source fruit magnets/stickers on the correct front
and side. Unseen backs are closed and inferred. Labels and decorative graphics
use source photos on appropriate flat surfaces, not substitutes for case volume.
A trim-boundary fallback that skewed the first fridge graphic was replaced by
explicit checked projection UVs; initial lid appearance and track widths were
matched against the supplied views before native export.

All eight source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-refrigeration-review-v1/00.png` and `01.png`
were inspected. Native loading passes 1,621 bindings, zero unresolved, 406,990
triangles total, maximum 4,912 and unchanged 17-page/95.62 MiB four-mip texture
budget. All other 1,607 OBJ vertex/normal streams match 10cd8f5; source properties,
hashes, coverage and exclusions match. All 149 regressions and undefined-name
checks pass. New probes protect whole-case partitioning, open low basins, real
wells beneath closed frosted panes, boundary-safe source graphics and grounded
casters/projecting handles. Static review has no remaining findings. In-game
placement/pickup, container interactions, multi-cell assembly, glass appearance
and measured frame times remain pending. CPU preview alpha is not game-alpha
proof. No live assets, Lua, gameplay, map, load-list or save changes occurred.

Rollback: `.runtime/model-quality/raccoon-refrigeration-before-20261116-120813/`
and fresh authorized-batch rollback
`.runtime/model-quality/raccoon-agent-batch-before-20261116-125106/`
(each 1,668 mod files plus seven configs SHA-verified). Live remains 23726e0.
Parallel initial drafts are tracked separately in `MODEL_AGENT_WORK.md`; those
families are not approved until the parent finishes and validates them.

Approved refrigeration checkpoint: `08f80827c14c224d4dddcb036013b37467b5fa69`.


Parent-finished bookcase/bin/ladder checkpoint: six sprites across three families
are approved. The ornate bookcase retains four open bays, solid back and paneled
sides, turned dark front posts, stepped plinth/cornice, brass studs and three
closed curved wooden crown straps. Parent corrections close the disconnected
base, remove coplanar trim intersections, replace repeated/default UVs and use
source wood grain with static cavity shading. The pedal bin has a rounded metal
barrel, source-matched footprint/height, separate pedal/hinge and a projected
source lid finish with the duplicate painted hinge removed. The ladder retains
five open ribbed steps, a narrow folded rear frame, grounded feet and mint cap;
its E pose follows the source X/Y reflection, with corrected winding. Parent
added hinge fasteners. Unseen surfaces are inferred.

All six source/before/exported front/rear/side comparisons in
`.runtime/model-quality/raccoon-parent-small-families-review-v2/00.png` and
`01.png` were inspected. Native loading passes all 1,621 bindings, zero unresolved,
413,590 triangles total, maximum 4,912, unchanged seventeen atlas pages and
95.62 MiB four-mip RGBA budget. All other 1,615 OBJ vertex/normal streams match
08f8082; source properties, hashes, catalogue and exclusions match. All 154
regressions pass, including probes for the connected base, nonoverlapping side
trim, four accessible bookcase bays, grounded bin/pedal poses and ladder
reflection area. Undefined-name and formatting checks pass. Static review has
no remaining findings. In-game placement/pickup, interactions and measured
frame times remain pending. No runtime Lua was added.

Rollback: `.runtime/model-quality/raccoon-agent-finishing-before-20261116-125858/`
(1,668 mod files plus seven configs SHA-verified at 08f8082). No live, map,
gameplay, load-list or save changes occurred; live remains at baseline23726e0.
Initial agent drafts remain separate from parent-approved completion.

Approved parent-finished bookcase/bin/ladder checkpoint: `2a0dbef52eb45e60529f09ba414bb5d0f7ffbff1`.


Parent-finished retail checkpoint: the three-cell Frozen open display and yellow
vending machine are approved (eight sprites). The display has four actual
shelves, recessed shaded backing, three open blue bins, curved illustrated
canopy and stepped illustrated end cheeks. Whole-object partitioning removes
the baseline's opaque walls between cells. Its opposite unseen cheek reuses the
visible source illustration; hidden rear is inferred gray casing. Parent added
static shelf-cavity shading. The vending cabinet has real stock/shelf recesses,
blue bars, lower delivery opening, separate payment housing, roof puck and
hanging reader/cables. Parent enlarged the fixture-free weathering sample,
calibrated its tone/contrast, separated the cleaner roof finish, added the reader
LED and removed invented side vents. Source poster/labels remain on flat panels;
small products and unseen rear are inferred. No runtime Lua was added.

All four source/before/exported front/rear/side whole-object comparisons in
`.runtime/model-quality/raccoon-retail-parent-review-v1/00.png` were inspected.
Native loading passes 1,621 bindings, zero unresolved, 417,226 triangles total,
maximum 4,912. Seventeen atlas pages use 105,840,640 RGBA bytes with four mip
levels (100.94 MiB, +5.31 MiB for source graphics/finishes); this is a static
budget, not measured frame-time proof. All other 1,613 OBJ vertex/normal streams
match 2a0dbef; source properties, hashes, catalogue and exclusions match. All158
regressions and undefined-name checks pass; new probes protect exclusive three-
cell ownership, four open shelf bays, accessible lower bins and both vending
recesses. Static review has no remaining findings. In-game placement, pickup,
container interactions, cell assembly and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-retail-parent-before-20261116-131319/`
(1,668 mod files plus seven configs SHA-verified at 2a0dbef). No live, map,
gameplay, load-list or save changes occurred. Live remains23726e0.

Approved retail checkpoint: `1f7bedf8cf34f3b8786ca2894040492c0efb5cff`.


Unapproved storage finishing checkpoint: five initial agent families (28 sprites)
have been integrated into the isolated worktree for further parent work. These
are Luxury Bed1 and Wardrobe1/3/4/5. They do NOT increase the approval totals
above. Parent reshaped pillow volumes/poses, added upper wardrobe lining, closed
the curved crown's open fascia, closed cornice gaps, refined the ivory U-frame,
added both source cloth patterns and revised the ivory cap to a raised flat
center with rolled shoulders after rejecting an overly domed version. Hanging
clothes in Wardrobe5 now have rounded finite cross-sections; its global cache
keyed only by id(images) was removed to avoid stale mesh/material reuse.

Both pages of `.runtime/model-quality/raccoon-storage-parent-review-v2/` were
inspected: ten source/before/exported front/rear/side whole-assembly comparisons
cover every facing/content variant. Visual review still has findings: cloth
creases and pillow corners/headboard finish; interpretation and brightness of
Wardrobe1's cream upper headers; ornate crest/carved finish and gathered silk/
damask fidelity; Wardrobe4's molded cap/clothing depth and fabric readability;
and Wardrobe5's fuller source-specific contents and interior shading. Exact
remaining findings are tracked in MODEL_AGENT_WORK.md and agent-work.json.
No unfinished family is marked reviewed, and no draft returns to an agent.

Native loading passes 1,621 bindings, zero unresolved, 454,895 triangles total,
maximum 4,912, seventeen pages and 100.94 MiB four-mip RGBA texture budget.
All other 1,593 OBJ vertex/normal streams match approved1f7bedf; all source
properties, hashes, catalogue and exclusions match. All163 regressions pass;
the five storage-specific tests were rerun after the cap revision. They protect
exclusive cell surfaces in both facings, grounded parts, open storage bays,
connected cornices and rounded pillow volume. Undefined-name and formatting
checks pass. These structural checks do not resolve the visual findings or
prove in-game placement, interactions, frame times or camera appearance.

Rollback: `.runtime/model-quality/raccoon-storage-parent-before-20261116-132029/`
(1,668 mod files plus seven configs SHA-verified at approved1f7bedf). No live,
map, gameplay, load-list or save changes occurred. Live remains23726e0.
The most recent approved Raccoon checkpoint remains1f7bedf; current working
assets contain these explicitly unapproved drafts awaiting more parent finishing.

Unapproved storage working checkpoint: `40686e5624c3427764fed948b75fe25fb5b1b528`. Approval totals remain unchanged.


Walnut Wardrobe1 is approved (six sprites, both whole three-cell facings).
Parent corrected the bright cream upper headers as closed front panels above
the open tall bays, four center cubbies, right shelves and five brass-pull
drawers. Source-derived wood finishes, finite partitions and a solid inferred
rear remain. A projected header sample picked up foreground frame pixels and
was rejected; the final cream finish uses a clean bounded static shade.
Both source/before/export front/rear/side comparisons in
`.runtime/model-quality/raccoon-wardrobe1-header-review-v3/00.png` were inspected.
All164 regressions and undefined-name checks pass; a ray probe protects the
front header plane while existing probes retain open main/cubby bays. Native
loading passes1,621 bindings, zero unresolved,454,967 triangles, max4,912 and
unchanged17-page/100.94MiB mip budget. All other1,615 OBJ vertex/normal streams
match40686e5, as do source properties/hashes/catalogue/exclusions. No remaining
static findings for Wardrobe1; the four other storage drafts remain unapproved.
In-game placement, interactions, assembly and measured frame times are pending.
Rollback: `.runtime/model-quality/raccoon-rolling-before-20261116-155346/`
(1,668 mod files and seven configs SHA-verified). No live, map, Lua, save or
load-list changes. Live remains23726e0. Work continues across checkpoints.

Approved walnut wardrobe checkpoint: `18f52fff5c775af7e5629a2b26ece8f772697c09`.


Rolling outdoor checkpoint: four families/ten sprites are approved after parent
review and finishing. The rusty Slums dumpster has one hollow two-cell shell,
actual broken-end holes/bent fragments, two sloping lids and geometric hinges/
handles. Parent masked printed hardware beneath the actual fixtures, checked
exclusive cell ownership and the E artwork's reversed damaged end. The green
Street dumpster has finite sloped lip/lid/ribs, fork recesses, a tied bag and
source litter; parent added grounded casters and diagonal front braces. The
fire cabinet has three actual extinguishers, wrapped original labels, coiled
hose, hanging lines/nozzle, silver frame and isolated fireman sticker. Parent
grounded bottles on the base, supported roll/pipe fixtures, calibrated worn
red finishes and rectified the source roof without transparent-crop black edges.
The modern fuel pump has ribbed supports, recessed display/payment controls,
individual colored nozzle grips and hanging hoses; parent softened its canopy
bevel. Back surfaces and concealed supports are inferred; no runtime Lua added.

All eight source/before/exported front/rear/side comparisons across both pages
of `.runtime/model-quality/raccoon-rolling-outdoors-review-v3/` were inspected;
`.runtime/model-quality/raccoon-fire-roof-final-review/00.png` supersedes the two
fire-cabinet roof views and was inspected. Native loading passes1,621 bindings,
zero unresolved,467,591 triangles total, max4,912. Seventeen atlas pages use
111,411,200 RGBA bytes/106.25MiB with four mips (+5.31MiB). All other1,611
OBJ vertex/normal streams match18f52ff; original source properties, hashes,
catalogue and exclusions match. All169 regressions and undefined-name checks
pass; final material-only revisions retain the geometry and repeat the native
loader. New probes cover two-cell ownership, actual torn holes, grounded
casters/bottles, closed cabinet rear and recessed fuel display/pose area.
No remaining static findings for these four families. In-game placement/pickup,
container access, multi-cell assembly, glazing and measured frame times remain
pending. Native validation is not runtime proof.

Rollback: `.runtime/model-quality/raccoon-rolling-before-20261116-155346/`
(1,668 mod files plus seven configs SHA-verified). No live, map, gameplay,
load-list or save changes; live remains23726e0. Builders receive different new
families after parent approval; checkpoints do not stop the rolling work.

Approved rolling outdoor checkpoint: `089950cec4614d129c72359ec2bd02844634163d`.


Cloth/ornament/book-rack checkpoint: three families/sixteen sprites are approved.
Parent replaced Luxury Bed1's padded-block pillows with watertight domed cloth
volumes, pinched seams and pointed corners, matching the source layered white/
dark grouping. Pillows retain explicit UVs with sampled linen folds. The open
platform storage, individual linens/books, mattress, draped duvet/runner and
headboard remain volumetric; source veneer is rectified and aligned horizontally
and the invented dark rear plank gaps are removed. Wardrobe3 retains its closed
curved canopy/fascia, gathered curtains and three finite pink dresses with lace
hems/collars. Parent replaced the generic floating dot-scroll crest with a
source-isolated gold cutout extruded as actual raised filigree, removed small
isolated mask noise, corrected vertical panel UVs and gave the unseen back an
inferred plain ivory finish. The metal bookshelf has four real book rows, five
shelf decks, extended angle posts/end braces and open rear. Parent introduced
small grounded rigid book leans and preserved the source E green end-volume.

All six source/before/exported front/rear/side whole-assembly comparisons across
both pages of `.runtime/model-quality/raccoon-cloth-books-review-v1/` were
inspected. `.runtime/model-quality/raccoon-bed-veneer-final-review/00.png`
supersedes the bed's veneer direction and both final facings were inspected.
Native loading passes1,621 bindings, zero unresolved,469,879 triangles total,
max4,912 and unchanged17-page/106.25MiB four-mip texture budget. All other1,605
OBJ vertex/normal streams match089950c; source properties, hashes, catalogue and
exclusions match. All172 regressions pass, protecting exclusive cell ownership,
open bays, connected canopy, watertight pillow seams, grounded leaning books
and the green E variant. Undefined-name and used-before-assignment checks pass.
The model skill now calls for RuffF821/F823: a loop variable shadowing the
material helper was caught and fixed during this pass. No remaining static
findings for these three families. Placement/pickup, storage/bed interaction,
multi-cell assembly, camera appearance and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-cloth-books-before-20261116-161830/`
(1,668 mod files plus seven configs SHA-verified at089950c). No live, map, Lua,
load-list or save changes. Live remains23726e0. Wardrobe4/5 remain explicitly
unapproved; their parent fixes continue while released builders get new families.

Approved cloth/ornament/book-rack checkpoint: `5d6f5ccc6cdce00c90d0462e9b82a9050df631e4`.


Final original wardrobe handoffs: Wardrobe4/5 are approved (ten sprites).
Parent retained the ivory wardrobe's raised flat-center/rolled-shoulder cap,
closed every molding row and its overhanging underside, refined the rounded
U-frame and added source-style gilt leaf drops. A transparent margin in the
marble sample was removed before forcing opacity; it had produced black cap
wedges. Correct vertical panel UVs and consistent physical fabric density
retain the source veins/prints. Coats sit forward with finite sleeves/hangers;
the central striped S and floral E coats follow the actual supplied artwork.
The six-bay walnut wardrobe retains source-specific E contents, with rounded
folded linens, actual drawer pulls and warm interior backing. Parent repaired
short hanging-cloth profiles whose row heights had reversed; all shell normals
now face outward for short and long garments. Hidden backs are inferred.

All four source/before/exported front/rear/side whole-assembly comparisons in
`.runtime/model-quality/raccoon-wardrobe45-review-v3/00.png` were inspected.
Native loading passes1,621 bindings, zero unresolved,473,511 triangles total,
max4,912 and unchanged17-page/106.25MiB four-mip RGBA budget. All other1,611
OBJ vertex/normal streams match5d6f5cc; original source properties, hashes,
catalogue and exclusions match. All176 regressions and RuffF821/F823 checks
pass, including closed cap underside, facing-specific fabric, uniform print
density and outward short-cloth profiles. No remaining static findings for
these two families. In-game placement/pickup, container access, cell assembly,
glazing/camera appearance and measured frame times remain pending. No runtime
Lua or game behavior was added.

Rollback: `.runtime/model-quality/raccoon-wardrobe45-before-20261116-162926/`
(1,668 mod files plus seven configs SHA-verified at5d6f5cc). No live, map,
load-list or save changes; live remains23726e0. All nine original initial-build
handoffs are now parent-approved; their slots continue with different families.

Approved final original wardrobes checkpoint: `f0276e5b7dd18f6ffd6a3b5702516d7daeb4f7fb`.


Military/fuel checkpoint: four families/ten sprites are approved. The open
Crate1 chest has finite divided walls, raised framed timber lid with original
markings, recessed handgrips, hinges and individually modeled pale cargo.
Parent grounded the wrapped bundles/end cargo on the floor, raised visible
ends toward the source rim, and conformed narrow wrapping bands to the actual
bundle surface. Exact narrow cargo type is ambiguous in the art; its pale
irregular silhouette is retained. Crate2 keeps four facings and its original
negative-Y placement, separate lid/gasket, source stencil, corner protectors,
straps/latches and end grips. Parent attached its grip plates to the shell while
retaining real grip air gaps. GunLocker1 has a closed left door, open right
shelves/low cubby, pull and isolated original white emblem; parent replaced
repeated door camouflage with the original front pattern, removing printed
fixtures underneath actual geometry. Fuel Old retains actual display/payment
recesses, ribbed corroded columns, individual nozzle grips/hoses and worn red
canopy; parent corrected roof UV orientation and softened its corners. Hidden
backs/service panels are inferred. No runtime Lua or game behavior added.

All ten source/before/exported front/rear/side comparisons across both pages of
`.runtime/model-quality/raccoon-military-fuel-review-v1/` were inspected.
`.runtime/model-quality/raccoon-chest-final-review/00.png` supersedes both chest
cargo-height views and was inspected. Native loading passes1,621 bindings, zero
unresolved,484,979 triangles, max4,912 and unchanged17-page/106.25MiB four-mip
texture budget. All other1,611 OBJ vertex/normal streams matchf0276e5; original
source properties, hashes, catalogue and exclusions match. All180 regressions
and RuffF821/F823 checks pass; final cargo geometry repeats its four relevant
probes and the full native loader. Tests protect grounded cargo, four crate
poses, actual locker door/open bays and rectangular pump roof UVs/recess. No
remaining static findings for these families. In-game placement/pickup, storage
access, alignment/camera appearance and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-military-fuel-before-20261116-164936/`
(1,668 mod files plus seven configs SHA-verified atf0276e5). No live, map,
load-list or save changes; live remains23726e0. Three builders were released
after final native/source review while the last chest adjustment integrated;
completion totals were held until this shared asset commit. Rolling work
continues with the returned racks/locker and new crate/shelving handoffs.

Approved military/fuel checkpoint: `818c397744f08445c0f760e7fd8d8635a1bcedb3`.


Rack/locker checkpoint: four families/fourteen sprites are approved. Parent
connected the six inclined magazine pockets to their rear frame, retained the
empty trays and N-facing olive discoloration, and verified that Entertainment
and Sexy use byte-identical art in every facing. Both retain separate IDs and
properties while sharing the finished construction; an artwork identity guard
rejects future source divergence. The newspaper rack retains its open wire
pockets and perforated uprights; parent removed overlapping collinear wire
segments and welded the pocket supports to the uprights. GunLocker2 has an
empty tall bay, five narrow shelves, low shelf, actual latch, source camouflage
and insignia. Parent corrected vertical pattern orientation and shaded the
inner backing. Its nearly clear pane still requires actual runtime blending
checks. Hidden sides/structure are inferred from supplied views.

All fourteen source/before/actual exported front/rear/side comparisons across
three pages of `.runtime/model-quality/raccoon-racks-locker-review-v2/` were
inspected. Native loading passes all1,621 bindings, zero unresolved,498,903
triangles, max4,912, unchanged17 atlas pages/106.25MiB four-mip RGBA budget.
All other1,607 OBJ vertex/normal streams match818c397; original source
properties, hashes, catalogue and exclusions match. All185 regressions and
RuffF821/F823 pass, including physical tray attachment, non-overlapping wires,
real locker cavities and shared-art drift rejection. No remaining static
findings for these families. In-game placement/pickup, storage access, alignment,
glazing/camera appearance and measured frame times remain pending. No runtime
Lua/game behavior added.

Rollback: `.runtime/model-quality/raccoon-racks-locker-before-20261116-171458/`
(1,668 mod files plus seven configs SHA-verified at818c397). No live, map,
load-list or save changes; live remains23726e0. Four builders were released
after final export/native review and now build different shelving families.

Approved rack/locker checkpoint: `4e2b3a8e237205d35615a3947475bd0481e0cbeb`.


Cargo-case checkpoint: three families/eight sprites approved. Military Crate3
retains its low olive shell, separate stencilled lid, rim, hinges, latches and
end carry grips in all four poses. Parent attached grip backplates/latch insets
to their supports and removed a global mesh cache keyed by reusable Python
object IDs. TRITON Crate4 retains its cream chamfered body, ribbed vented lid,
source logo, physical X-braced end and different grille end; parent extended
braces to the frame and attached the catch. Its fine diagonal front linework
remains part of the original flat graphic. Armored Crate5 retains distinct split
doors and opposite recessed panel, source labels/warnings, dark wrapping bands
and pale ribbed caps. Parent refined shoulder/rib highlights, attached end
plates/latches and seated graphics directly on actual panels. Both source end
views are required; missing art fails clearly. Hidden backs/hinges are inferred.

All eight source/before/actual exported front/rear/side comparisons across both
pages of `.runtime/model-quality/raccoon-cargo-cases-review-v2/` were inspected.
Native loading passes1,621 bindings, zero unresolved,504,419 triangles, max4,912
and unchanged17 atlas pages/106.25MiB four-mip RGBA budget. All other1,613 OBJ
vertex/normal streams match4e2b3a8; original source properties, hashes, catalogue
and exclusions match. All191 regressions and RuffF821/F823 pass. New checks cover
attached mounts, independent-build material completeness, four poses, distinct
TRITON ends and rejection of missing/transparent source art. No remaining static
findings. In-game placement/pickup, storage access, alignment/camera appearance
and measured frame times remain pending. No runtime Lua/game behavior added.

Rollback: `.runtime/model-quality/raccoon-cargo-cases-before-20261116-174237/`
(1,668 mod files plus seven configs SHA-verified at4e2b3a8). No live, map,
load-list or save changes; live remains23726e0. Three released builders now
start different shelving, filing-cabinet and timber-case families.

Approved cargo-case checkpoint: `56e936b99f350f0bcb815025271437d470ba17a9`.


Supermarket checkpoint: seven families/twenty sprites approved. The three-bay
low metal run is built once per facing and exclusively partitioned; its source
S/E wear and whole-assembly placement are retained. Parent removed unsafe mesh
caches and excluded alpha margins before sampling opaque shelf/cap finishes.
The BULK FOODS rack retains curved side cheeks, isolated original lettering,
five sloping trays, retaining lips and closed weathered backing; parent narrowed
backing samples to remove unintended alpha holes and restricted art reads to
the four relevant references. All racks remain empty as in the original art.

Parent verified exact source-pixel/trim identity for Shelves3/4 and Shelves5/6/7.
Separate IDs/properties remain intact while each group shares finished geometry;
explicit source-drift guards reject future mismatches. Shelves3/4 use the
reference-scaled ladder frame, real two-cubby timber base, three display levels,
source wood/header and thin open welded rear grid. Parent reduced excessive
back detail from3,638 to902 triangles per variant. Shelves5/6/7 use the correct
solid dark backing, four gray decks, attached wedge supports, price-tab/amber
fascia prints and original header at measured rear-cell placement. Parent fixed
faint price strips and rejected mismatched draft heights/mesh backs. Tiny label
print and hidden construction are simplified/inferred. No stocked items invented.

All sixteen source/before/actual exported front/rear/side comparisons across four
pages of `.runtime/model-quality/raccoon-shelving-seven-review-v2/` were inspected,
including both complete three-cell runs. Native loading passes1,621 bindings,
zero unresolved,510,823 triangles, max4,912 and unchanged17-page/106.25MiB
four-mip RGBA budget. All other1,601 OBJ vertex/normal streams match56e936b;
original source properties, hashes, catalogue and exclusions match. All196
regressions pass; the final two alias bindings repeat all five relevant shelf
probes and the full native loader. RuffF821/F823 passes. New probes cover no
duplicated world triangles/whole-run dimensions, independent-build materials,
source-identical geometry/drift rejection, actual open cubbies and fascia-only
price prints/open shelf bays. No remaining static findings. In-game placement,
pickup, storage access, cell alignment/camera appearance and measured frame times
remain pending. No runtime Lua/game behavior added.

Rollback: `.runtime/model-quality/raccoon-shelving-six-before-20261116-175112/`
(1,668 mod files plus seven configs SHA-verified at56e936b), created before all
seven families changed. No live, map, load-list or save changes; live remains
23726e0. Seven released builders now start different initial families; parent
continues timber-case and office-cabinet finishing.

Approved seven-shelf checkpoint: `e9fd8d92308128994b6c3cfe062e9586f43353c7`.


Timber/records checkpoint: two families/twelve sprites approved. Timber Crate7
has closed individual long boards/upright ends, sealed plank lid/floor, corner
stiles, framing rails and raised lid battens. Parent corrected its excessive
length/narrow depth using the original100x90-pixel projected silhouette, and
rectified larger source grain fields continuously across boards instead of
stretching/repeating a complete patch on every thin plank. All four supplied
positions/poses remain distinct. Fine chips and hidden underside are simplified.
The two-cell records cabinet has actual upper shelf contents, open lower-left
paper/book pile, closed lower-right sliding door, tracks/pulls, right upper
glazing/frame and plain seamed rear. Parent grounded every record/stack and the
loose sheet, replaced solid binder cover blocks with separate covers around
visible page edges, shaded the inner backing and attached glass/pulls to their
mounts. Hidden front contents remain present when turning N/W rear sprites.
Exact small record counts/wear and glass interpretation remain inferred.

All eight source/before/actual exported front/rear/side comparisons across both
pages of `.runtime/model-quality/raccoon-timber-records-review-v1/` were inspected,
including all four complete cabinet assemblies. Native loading passes1,621
bindings, zero unresolved,522,287 triangles, max4,912 and unchanged17-page/
106.25MiB four-mip RGBA budget. All other1,609 OBJ vertex/normal streams match
e9fd8d9; original source properties, hashes, catalogue and exclusions match.
All201 regressions and RuffF821/F823 pass. New checks protect exposed binder
pages, grounded records/paper, pane/frame attachment, exclusive cabinet sections
with preserved whole surface area in every facing, and measured crate projection.
No remaining static findings. In-game placement/pickup, storage access, cell
alignment, glass blending/camera appearance and measured frame times remain
pending. No runtime Lua/game behavior added.

Rollback: `.runtime/model-quality/raccoon-timber-records-before-20261116-180531/`
(1,668 mod files plus seven configs SHA-verified ate9fd8d9). No live, map,
load-list or save changes; live remains23726e0 and its direct-child symlink
resolves to the unchanged project main. Two released builders start different
medicine-cabinet and remaining gun-case families.

Approved timber/records checkpoint: `a69117aeda07ee769c5d7c2ebac0b56d69f21ec8`.


Individual Searchlight checkpoint: one family/four sprites approved. The actual
reference is a four-panel mast on a stepped square base, replacing the baseline
tripod/cylinder. Parent attached the yoke, added a continuous frame joining both
lamp crossbars, seated lens/rear plates and cable ends, added the grounded black
plinth and pale base bands, and replaced noisy procedural paint with verified
source green/yellow samples. Finite housings, mast, head, fasteners and cables
retain the four supplied poses. Tiny hardware and hidden routing are inferred.
Original light-switch/radius/color properties remain unchanged; no lighting Lua
or emissive behavior was added.

The builder was immediately reassigned after parent family-only native/export
review, before shared pack integration. Evidence:
`.runtime/model-quality/searchlight-parent/final-v1/` (all four actual exported
source/before/front/rear/side views inspected; native4 bindings/4,768 triangles).
The final shared-atlas views in
`.runtime/model-quality/raccoon-searchlight-pack-review-v1/00.png` were also
inspected. Full native loading passes1,621 bindings, zero unresolved,526,463
triangles, max4,912 and unchanged17-page/106.25MiB four-mip RGBA budget. All other
1,617 OBJ vertex/normal streams matcha69117a; source properties/hashes/catalogue
and exclusions match. All204 regressions and RuffF821/F823 pass, including
grounded black base, connected lamp frame and opaque source-paint checks. No
remaining static findings. In-game placement/pickup, actual lighting/appearance
and measured frame times remain pending.

Rollback: `.runtime/model-quality/raccoon-searchlight-before-20261116-182831/`
(1,668 mod files plus seven configs SHA-verified ata69117a). No live, map,
load-list or save changes; live remains23726e0. Parent now approves handoffs
individually and immediately reassigns each builder; shared pack integration
never gates reassignment. Medicine Cabinet and TreasureBox have separate final
family approval evidence but receive completion credit only when committed.

Approved individual Searchlight integration: `a864e413787c7147df46f9dd1d18f4d243adbb44`.


Individual Medicine Cabinet checkpoint: one family/two sprites approved. The
empty ivory cupboard retains separate lower doors/pulls, actual upper storage
volume, two glass shelves plus floor, upper glazing/pulls, toe plinth and both
source faded red markings. Parent attached shelf pegs to the carcass and reduced
excessive shelf opacity; final Viewpoint glass blending remains a runtime check.
Original dirty paint and source-specific emblems are retained. No medicines or
bottles invented. Hidden rear construction and glass treatment are inferred.

The builder was immediately reassigned after its own family-only final exported
source/before/front/rear/side review and native pass2 bindings/888 triangles at
`.runtime/model-quality/medicine-parent/final-v1/`; both views were inspected.
Empty-bay ray probes and floorZ0 passed. Both final shared-atlas views in
`.runtime/model-quality/raccoon-medicine-pack-review-v1/00.png` were inspected.
Full native loading passes1,621 bindings, zero unresolved,527,327 triangles,
max4,912 and unchanged17-page/106.25MiB four-mip budget. All other1,619 OBJ
vertex/normal streams matcha864e41; source properties/hashes/catalogue/exclusions
match. RuffF821/F823 passes; the existing204 regression checkpoint remains
green and relevant new empty-bay/floor probes pass. No remaining static findings.
In-game placement/pickup, storage access, glass appearance and measured frame
times remain pending. No runtime Lua/game behavior added.

Rollback: `.runtime/model-quality/raccoon-medicine-before-20261116-183435/`
(1,668 mod files plus seven configs SHA-verified ata864e41). No live, map,
load-list or save changes; live remains23726e0. Builder reassignment occurred
before pack integration; other families continue independently.

Approved individual Medicine integration: `36bc9c04f4ba8142d5a2b2a26f56906c65e41b6d`.


Individual TreasureBox checkpoint: one family/two sprites approved. The actual
open dark wooden chest retains its hollow body, padded satin floor, thick
vaulted hinged lid, original lining/fold artwork, brass edging/straps, clasp and
physical drop handle. Parent attached front hardware/straps to the shell and
removed translucent cloth crop fringes before opacity. The source rear/lid
construction is inferred; fine textile folds remain source finish on real
padded/lid volumes. No contents invented.

The builder was immediately reassigned after its own two-facing actual exported
source/before/front/rear/side review and native pass2 bindings/1,192 triangles at
`.runtime/model-quality/treasure-parent/final-v1/`; both views were inspected.
Open-cushion ray, floorZ0 and solid-finish opacity probes passed. Both final
shared-atlas views in `.runtime/model-quality/raccoon-treasure-pack-review-v1/00.png`
were inspected. Full native loading passes1,621 bindings, zero unresolved,528,391
triangles, max4,912 and unchanged17-page/106.25MiB four-mip budget. All other
1,619 OBJ vertex/normal streams match36bc9c0; original source properties/hashes/
catalogue/exclusions match. RuffF821/F823 passes; the existing204 regression
checkpoint remains green and relevant new cavity/floor/opacity probes pass. No
remaining static findings. In-game placement/pickup, storage access, camera
appearance and measured frame times remain pending. No runtime Lua/game behavior
added.

Rollback: `.runtime/model-quality/raccoon-treasure-before-20261116-190116/`
(1,668 mod files plus seven configs SHA-verified at36bc9c0). No live, map,
load-list or save changes; live remains23726e0. Parent family approval/reassignment
is independent of pack integration; Bookstore, gun-case families and Metal Drum
have individual evidence and receive completion credit only after integration.

Approved individual Treasure integration: `a2ff1880f352860076787a126e7840581c4b025e`.


Individual Bookstore Bookshelf checkpoint: one family/six sprites approved.
The three-cell wooden display retains source-specific asymmetrical end ledges,
open shelves and solid rear. Parent restored lighter source grain with physical
UV axes, completed the rear and removed coincident shelf/fascia join faces.
Both whole source/before/exported front/rear/side views and all six native models
were inspected at `.runtime/model-quality/bookstore-parent/final-v2/`; floor
and duplicate-surface probes passed. Builder was immediately reassigned.

Full shared native loading passes1,621 bindings, zero unresolved,529,343 triangles,
max4,912,17 atlas pages/106.25MiB with four mip levels. Both final shared-atlas
views in `.runtime/model-quality/raccoon-bookstore-pack-review-v1/00.png` were
inspected. Delta receipt `raccoon-bookstore-geometry-delta.json` verifies all
1,615 other vertex/normal streams unchanged againsta2ff188, and original source
properties/hashes/catalogue/exclusions unchanged. Existing204 regression
checkpoint remains green; family-specific native/geometry probes pass. No
remaining static findings. In-game assembly, pickup, camera appearance and frame
times remain pending. No runtime Lua/gameplay added.

Rollback: `.runtime/model-quality/raccoon-bookstore-before-20261116-192917/`
(1,668 mod files plus seven configs SHA-verified ata2ff188). No live, map,
load-list or save changes; live remains23726e0.

Approved individual Bookstore integration: `6bea4429918b1186469f0327cb800366a2c30653`.


Four individually approved hazard gun-case families integrated: Random Gun,
Rifle, Shotgun and Sniper Rifle, eight sprites. Source artwork is byte-identical
per facing; aliases validate identity and preserve separate source IDs/properties.
Parent reconciled the initial drafts into the actual empty inclined wooden rack,
low forward storage cavity, triangular cheeks, drilled holder rail, worn green
paint, warning/stencil graphics and physical handles on both ends. Printed handles
were removed beneath real fittings. Hidden rear construction and exact hole count
are inferred. Every family received separate parent source/before/exported
front/rear/side and native approval with immediate builder reassignment, before
shared integration. Evidence: `.runtime/model-quality/hazard-case-parent/`
random-final-v2, rifle-final-v1, shotgun-final-v1 and sniper-final-v1.

All eight final shared-atlas comparisons in
`.runtime/model-quality/raccoon-hazard-cases-pack-review-v1/` were inspected.
Native loading passes1,621 bindings, zero unresolved,537,471 triangles,max4,912,
17 atlas pages/106.25MiB four-mip budget. All207 regression tests and RuffF821/F823
pass, including new real cavity, inclined back/holder opening and alias-drift
regressions. Delta receipt `raccoon-hazard-cases-geometry-delta.json` verifies
all1,613 other vertex/normal streams unchanged against6bea442, original source
properties/hashes/catalogue/exclusions unchanged. No remaining static findings.
In-game placement/pickup, storage access, appearance and measured frame times
remain pending. No runtime Lua or gameplay changes.

Rollback: `.runtime/model-quality/raccoon-hazard-cases-before-20261116-200235/`
(1,668 mod files plus seven configs SHA-verified at6bea442). No live, map,
load-list or save changes; live remains23726e0.

Approved hazard-case integration: `56503fc0a25eaadf523db1ba41044583fc22095b`.


Individual Metal Drum checkpoint: one family/ten variants approved. Parent
reworked all five empty/full finish pairs against their actual silhouettes,
anchors, hoops, rolled rims, inner floors and liquid art. Removed mirrored rear
paint folds and repeated rear stencils; clean source paint continues across
periodic seams. Yellow/red and orange/white bands remain continuous, source labels
remain on the observed front. Empty floors follow visible source depth; hidden
paint/depth are inferred. Rounded cross-sections stay in object space.

All ten native/exported source/before/front/rear/side comparisons and projection,
ground, seam and stencil probes passed at
`.runtime/model-quality/drum-parent/final-v2/`; builder immediately reassigned.
All ten final shared-atlas comparisons in
`.runtime/model-quality/raccoon-metal-drum-pack-review-v1/` were inspected.
Native loading passes1,621 bindings, zero unresolved,542,261 triangles,max4,912,
17 atlas pages/106.25MiB four-mip budget. All210 regression tests and RuffF821/F823
pass, including new source-width/ground, empty/full surface and periodic paint
regressions. Delta receipt `raccoon-metal-drum-geometry-delta.json` verifies
all1,611 other vertex/normal streams unchanged against56503fc, original source
properties/hashes/catalogue/exclusions unchanged. No remaining static findings.
In-game placement/pickup, container use, lighting and measured frame times remain
pending. No runtime Lua/gameplay changes. Cylinder finishing guidance recorded
in the model skill to prevent repeated projection errors.

Rollback: `.runtime/model-quality/raccoon-metal-drum-before-20261116-200558/`
(1,668 mod files plus seven configs SHA-verified at56503fc). No live, map,
load-list or save changes; live remains23726e0.

Approved individual Metal Drum integration: `75572cb60b43d90ce0710acf80ff13ea5b338615`.


Individual Metal Tool table1 checkpoint: one family/four sprites approved.
Parent reconstructed the open knee bay between separate cabinets, heavier source
proportions, worn canopy and green paint, open brown case, hammer and attached
shelf/hanging tools. Drill press has a real column, foot, table/throat, connected
head and outward beveled motor casing, spindle and three-spoke feed lever.
Round cross-sections remain in object space. E geometry was corrected to put
the press in source42; source controls/details and unseen rear remain simplified
or inferred.

Exact-four native and both whole source/before/exported front/rear/side views,
no-duplicate/ground, open-knee and outward motor-shell probes passed at
`.runtime/model-quality/tooltable-parent/final-v3/`; builder immediately reassigned.
Both final shared-atlas comparisons in
`.runtime/model-quality/raccoon-tool-table-pack-review-v1/00.png` were inspected.
Native loading passes1,621 bindings, zero unresolved,549,461 triangles,max4,912,
17 atlas pages/106.25MiB four-mip budget. All213 regression tests and RuffF821/F823
pass, including new clear-knee, source-oriented drill-cell and outward casing
regressions. Delta receipt `raccoon-tool-table-geometry-delta.json` verifies
all1,617 other vertex/normal streams unchanged against75572cb, original source
properties/hashes/catalogue/exclusions unchanged. No remaining static findings.
In-game assembly, pickup, workbench/container use, camera appearance and measured
frame times remain pending. No runtime Lua/gameplay changes.

Rollback: `.runtime/model-quality/raccoon-tool-table-before-20261116-200924/`
(1,668 mod files plus seven configs SHA-verified at75572cb). No live, map,
load-list or save changes; live remains23726e0.

Approved individual Metal Tool Table integration: `9dc7be681396aa8a0cc7eb55e4229275c9dac24e`.


Three individually approved market-display families integrated, sixteen sprites.
Rack1 is a double-sided A-frame with six divided trays and distinct produce on
each face. Parent broadened timber, refined rounded produce and irregular stock
placement; absent-Facing sprites4/5 retain their opposite visible stock. Rack2
is the bread/preserves/cheese/corn trestle: parent tilted the complete bread
basket, matched two broad scored loaves, added tabletop planks, heavier trestles
and knife blade. Rack3 is the bottled-drink trestle with two lower stocked crates;
parent rounded upright bottles and corrected front/rear label colors instead of
full blue wraps. Source-art E rotations90 preserve content positions. Tiny stock
counts/species, label text, cloth folds and unseen structure remain inferred or
simplified. No source properties or inventory semantics changed.

Each family passed its own exact native audit and source/before/actual exported
front/rear/side whole-assembly checks, then its builder immediately received a
different family. Independent evidence: vegetable1-parent/final-v1 (four
separate review-S/E/N-art/W folders), vegetable2-parent/final-v2 and
vegetable3-parent/final-v1 under`.runtime/model-quality/`. Actual-export duplicate
triangle and floorZ0 probes pass for all eight whole poses. All eight final
shared-atlas whole comparisons across six subfolders in
`.runtime/model-quality/raccoon-market-displays-pack-review-v1/` were inspected;
4/5 were rendered separately to avoid grouping absentFacing withS0/1.

Full native loading passes1,621 bindings, zero unresolved,602,609 triangles,
max4,912 and unchanged17-page/106.25MiB four-mip budget. RuffF821/F823 passes.
Delta receipt `raccoon-market-displays-geometry-delta.json` verifies all1,605
other vertex/normal streams unchanged against9dc7be6, original source properties/
hashes/catalogue/exclusions unchanged. No remaining static findings. In-game
assembly/placement, pickup, container use, camera appearance and measured frame
times remain pending. No runtime Lua/gameplay changes.

Rollback: `.runtime/model-quality/raccoon-market-displays-before-20261116-201329/`
(1,668 mod files plus seven configs SHA-verified at9dc7be6). No live, map,
load-list or save changes; live remains23726e0.

All213 offline regressions pass after market-display integration.

Approved market-display integration: `1cf0b2e62e8de5236bc93377dc5df67ebcf38c77`.


Three individually approved Navy graphic/sign families integrated, sixteen
sprites. The eagle/anchor/trident is actual wall-mounted gold silhouette relief,
not an airplane. Its six source sprites retain complete art, open alpha contours,
finite12mm edges and plain inferred gold rear. Parent required complete artwork
and deterministic source order. Plaque1 and Plaque2 form one freestanding
five-cell rusty cutout-letter United States/Navy Seals sign. Parent reconciled
the join and removed Plaque1's internal cap; both preserve letter counters,
source wear and true end stands. Projected right-leg pixels are removed before
building actual rear support. Hidden rear finish and stand dimensions inferred.

Every family had independent exact native/source-before-front-rear-side approval
and immediate builder reassignment. Evidence under`.runtime/model-quality/`:
navy-insignia-parent/final-v1, navy-sign-parent/plaque1-final-v1 and
navy-sign-parent/plaque2-final-v1. The complete5-cell sign at
navy-sign-parent/final-combined-review/ also passed no-duplicate and floorZ0
probes inS/E. Render-only global offsets join the two original property groups;
original source/grid properties remain unchanged. Final shared-atlas six own
assembly views on both pages and both full sign views in
`.runtime/model-quality/raccoon-navy-signs-pack-review-v1/` were inspected.

Full native loading passes1,621 bindings, zero unresolved,631,445 triangles,
max4,912 and unchanged17-page/106.25MiB four-mip budget. All213 offline regressions
and RuffF821/F823 pass. Delta receipt `raccoon-navy-signs-geometry-delta.json`
verifies all1,605 other vertex/normal streams unchanged against1cf0b2e, original
source properties/hashes/catalogue/exclusions unchanged. No remaining static
findings. In-game wall mounting, full sign assembly, pickup, camera appearance
and measured frame times remain pending. No runtime Lua/gameplay changes.

Rollback: `.runtime/model-quality/raccoon-navy-signs-before-20261116-201949/`
(1,668 mod files plus seven configs SHA-verified at1cf0b2e). No live, map,
load-list or save changes; live remains23726e0.

Approved Navy sign/relief integration: `0d1d9baca77e62e266278f0017f69f059050a28c`.


Two independently approved families integrated: KunKun collectible figure/two
sprites and Ammo Exhibition/four sprites. Parent shortened/widened the chick's
body, refined its bob shell, lowered the head, resized the held basketball and
kept hand/ball attached. Original clothing, face, piping and gray hair remain;
fine expression and unseen clothing/hair are simplified or inferred. The actual
Ammo case stays empty: parent corrected base/glass proportions, strengthened
edge posts and retained original green front emblem. Fine silver tray grain is
distributed deterministically from unobstructed original source colors to avoid
baked frame shadows and tiled seams; its exact layout is inferred.

Both families received independent exact native/exported source-before-front/
rear/side approval and immediate builder reassignment. Evidence under
`.runtime/model-quality/`: kunkun-parent/final-v1 and ammo-parent/final-v5, with
source projection/ground/hand attachment and empty-tray/ground/alpha probes.
All six final shared-atlas comparisons on both pages and all four supplemental
alpha-aware actual-export case views at
`.runtime/model-quality/raccoon-figure-display-pack-review-v1/` were inspected.
Alpha previews approximate compositing; runtime glass sorting remains pending.

Full native loading passes1,621 bindings, zero unresolved,639,861 triangles,
max4,912 and unchanged17-page/106.25MiB four-mip budget. All214 offline regressions
and RuffF821/F823 pass, including a new four-facing empty-tray/transparent-wall
regression. Delta receipt `raccoon-figure-display-geometry-delta.json` verifies
all1,615 other vertex/normal streams unchanged against0d1d9ba, original source
properties/hashes/catalogue/exclusions unchanged. No remaining static findings.
In-game placement/pickup, retained bed metadata interactions, glass appearance
and measured frame times remain pending. No runtime Lua/gameplay changes.

Rollback: `.runtime/model-quality/raccoon-figure-display-before-20261116-202711/`
(1,668 mod files plus seven configs SHA-verified at0d1d9ba). No live, map,
load-list or save changes; live remains23726e0.

Approved figure/display integration: `0e15c7f93be7cc4ea4daa5128fe6c34d9848145d`.


Two independently approved single-sprite families integrated: Birdcage3 and
Fish Tank5. The tabletop cage has real open silver wires, segmented round dome,
blue/yellow bird, perch, hanging eye and feed cup. Parent raised/enlarged the
pale cup to source height and attached its bracket, smoothed dome ribs and
lightened edge metal. Tabletop flags remain unchanged; no table invented.
The floor-standing column aquarium retains heavy octagonal hood/base and actual
glazing/water, gravel, rocks, rooted leaves and six fish. Parent added denser
foliage, enlarged the pale rock, brightened leaf/water colors, source-colored
variable-alpha glass reflections with continuous cylindrical UVs, and fitted
the3px source anchor. Reflection pattern, exact wire count/tiny bird details,
fish poses and concealed structure remain inferred.

Independent exact native and actual-export source-before-front/rear/side checks
passed at birdcage-parent/final-v1 and fishtank5-parent/final-v3 under
`.runtime/model-quality/`; builders immediately received different new families.
Open-wire/base and rooted-leaf containment/glazing-alpha probes pass. Both final
shared-atlas views plus the aquarium's alpha-aware front/rear/side views in
`.runtime/model-quality/raccoon-cage-aquarium-pack-review-v1/` were inspected.
Low-alpha geometry is intentionally absent in threshold previews; blended
previews show the actual exported glass. Runtime sorting remains pending.

Full native loading passes1,621 bindings, zero unresolved,645,845 triangles,
max4,912 and unchanged17-page/106.25MiB four-mip budget. All216 offline regressions
and RuffF821/F823 pass, including new open-wire and rooted/contained-leaf tests.
Delta receipt `raccoon-cage-aquarium-geometry-delta.json` verifies all1,619 other
vertex/normal streams unchanged against0e15c7f, original source properties/hashes/
catalogue/exclusions unchanged. No remaining static findings. In-game tabletop
snapping, placement/pickup, transparency, camera appearance and measured frame
times remain pending. No runtime Lua/gameplay changes.

Rollback: `.runtime/model-quality/raccoon-cage-aquarium-before-20261116-203336/`
(1,668 mod files plus seven configs SHA-verified at0e15c7f). No live, map,
load-list or save changes; live remains23726e0.

Approved cage/aquarium integration: `dd8b79549e8ee963b45ae810f7c1c1afaf3902f3`.


Two individually approved Patriot Gun Shop Sign families integrated, sixteen
sprites. Together they form one eight-cell freestanding cutout PATRIOT/GUNSHOP
sign with original round rifle emblem and distressed yellow lettering. Parent
refined contours to1px, removed internal join caps, corrected three rear rail
heights/deeper braces from original projection, and concealed the left rear
rail behind the emblem. Sign2's last source crop is90px wide, exceeding the
assumed64px cell width: parent restored the26px overhang/final letter, removed
its flattened rear brace pixels, then reconstructed that true end stand in
depth. Original source properties/grid groups remain unchanged. Hidden metal
backs, source-facing light differences and bracket details are inferred.

Every family passed its own exact-eight native and complete S/E source-before/
actual-export front/rear/side review, then its builder immediately received a
different family. Independent evidence under`.runtime/model-quality/`:
 gun-sign-parent/sign1-final-v5 and gun-sign-parent/sign2-final-v1. The joined
eight-cell sign in gun-sign-parent/final-combined-review passed both full facing
comparisons and no-duplicate/floorZ0 probes. Open seam and restored overhang
probes pass. All four own-family final shared-atlas views and both joined views
at`.runtime/model-quality/raccoon-gun-shop-signs-pack-review-v1/` were inspected.

Full native loading passes1,621 bindings, zero unresolved,672,357 triangles,
max4,912 and unchanged17-page/106.25MiB four-mip budget. All217 offline regressions
and RuffF821/F823 pass, including a new last-tile overhang regression. Delta
receipt `raccoon-gun-shop-signs-geometry-delta.json` verifies all1,605 other
vertex/normal streams unchanged againstdd8b795, original source properties/
hashes/catalogue/exclusions unchanged. No remaining static findings. In-game
full assembly, placement/pickup, camera appearance and measured frame times
remain pending. No runtime Lua/gameplay changes.

Rollback: `.runtime/model-quality/raccoon-gun-shop-signs-before-20261116-204532/`
(1,668 mod files plus seven configs SHA-verified atdd8b795). No live, map,
load-list or save changes; live remains23726e0.

Approved Patriot sign integration: `b8faaf24e31199a95d1835ea5224ec8df36cd55d`.


Individual Tire5 checkpoint: one family/one sprite approved. Three horizontal
off-road wheels retain real annular casings, dished rusty rims, small open axle
bores and visible sloped bolt marks. Parent replaced the initial many skinny
blocks with16 broad curved closed tread lobes per wheel, reduced the oversized
bore, corrected source-width/anchor/height, and used actual source wear on
observed rubber surfaces. Foreground metal pixels are replaced with clean rubber
in the finish, not extended into sidewall streaks. Occluded lower rear surfaces
retain inferred rubber rather than duplicated rim/photo details. Fine unseen
wear and exact hidden rim construction remain inferred.

Independent exact-one native4908-triangle and source-before/actual exported
front/rear/side review passed at`.runtime/model-quality/tire5-parent/final-v8/`.
Builder immediately received a different family before pack integration.
All48 tread shells have paired edges, consistent directed winding and positive
signed volume. Ray probes confirm the axle bore stays clear through the stack;
baseZ0, opaque finish and source-projected137px top/width checks pass.
Final shared-atlas front/rear/side views in
`.runtime/model-quality/raccoon-tire5-pack-review-v3/00.png` were inspected.

Full native loading passes1,621 bindings, zero unresolved,676,881 triangles,
max4,912 and unchanged17-page/106.25MiB four-mip budget. All220 offline regressions
and RuffF821/F823 pass, including new closed/outward tread, clear-bore/source-scale
and metal-to-rubber mask regressions. Delta receipt
`raccoon-tire5-geometry-delta.json` verifies all1,620 other vertex/normal streams
unchanged againstb8faaf2, original source properties/hashes/catalogue/exclusions
unchanged. No remaining static findings. In-game placement/pickup, camera
appearance and measured frame times remain pending. No runtime Lua/gameplay.

Rollback: `.runtime/model-quality/raccoon-tire5-before-20261116-205941/`
(1,668 mod files plus seven configs SHA-verified atb8faaf2). No live, map,
load-list or save changes; live remains23726e0.

Approved individual Tire5 integration: `cdc6b44c99b22bc8130b7c918942d7da90faaf23`.


Individual Tire6 checkpoint: one family/one sprite approved. Two stacked off-road
wheels retain annular casings, open axle bores, dished rusty rims and visible
bolt marks. Parent replaced narrow block treads with broad curved closed lobes,
raised the overdeep hub floor, calibrated width/anchor/height to source art and
projected observed rubber wear without extending foreground rim pixels into it.
Hidden wear remains inferred. Independent exact-one native and actual-export
front/rear/side review passed at `.runtime/model-quality/tire6-parent/final-v4/`;
contact, floor, bore and source-scale evidence is in its parent probes.json.
Builder immediately received Stack Tire1 before shared integration.

Shared-atlas views `.runtime/model-quality/raccoon-tire6-pack-review-v1/00.png`
were inspected. Full native loading passes 1,621 bindings, zero unresolved,
680,917 triangles, maximum 4,912 and unchanged seventeen-page/106.25 MiB four-mip
budget. All 222 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tire6-geometry-delta.json` verifies all 1,620 outside-target vertex/normal
streams and source properties/hashes/catalogue/exclusions unchanged at cdc6b44.
No remaining static findings. Placement/pickup, camera appearance and measured
runtime frame times remain pending. No runtime Lua or gameplay changes.

Rollback: `.runtime/model-quality/raccoon-tire6-before-20261116-213314/`
(1,668 mod files plus seven configs SHA-verified at cdc6b44). No live, source,
map, load-list or save changes; live remains 23726e0.

Approved individual Tire6 integration: `4e14522c97531dddce7ba313cf10753497a63392`.


Individual Tire7 checkpoint: one family/one sprite approved. Parent rebuilt broad closed curved tread, fitted the two-wheel rigid poses and rim floor, removed alpha fallback and separated rubber wear from foreground metal. The tilted wheel contacts the lower wheel within 1.32mm; both axle bores remain open. Hidden wear and rear details remain inferred.
Independent exact-one native and source-before/actual-export front/rear/side
review passed at `.runtime/model-quality/tire7-parent/final-v2/`.
Parent contact/bore/floor probes passed; builder immediately received a different
family before shared pack integration. Shared-atlas views in
`.runtime/model-quality/raccoon-tire7-pack-review-v1/00.png` were inspected.

Full native loading passes all 1,621 bindings, zero unresolved,
685,037 triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 224 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tire7-geometry-delta.json` verifies all 1,620 outside-target vertex/
normal streams and original source properties/hashes/catalogue/exclusions unchanged.
No remaining static findings. In-game placement/pickup, camera appearance and
measured frame times remain pending. No runtime Lua/gameplay changes.
Rollback `.runtime/model-quality/raccoon-tire7-before-20261116-215200/`
contains 1,668 mod files plus seven configs SHA-verified before integration.
No live, map, source, load-list or save changes; live remains23726e0.

Approved individual Tire7 integration: `fa5dc1b3573233f1c76bb3d3735ef552606875a3`.


Individual Tire8 checkpoint: one family/one sprite approved. Parent replaced narrow block treads with broad curved closed lobes, corrected recessed wheel dishes and visible hub floors, and fitted wheel contact without flattening the rigid tilt. Both axle bores remain clear; the sampled wheel contact gap is 1.06mm. Observed rubber wear excludes foreground rim pixels. Hidden rear wear is inferred.
Independent exact-one native and source-before/actual-export front/rear/side
review passed at `.runtime/model-quality/tire8-parent/final-v2/`.
Parent contact/bore/floor probes passed; builder immediately received a different
family before shared pack integration. Shared-atlas views in
`.runtime/model-quality/raccoon-tire8-pack-review-v1/00.png` were inspected.

Full native loading passes all 1,621 bindings, zero unresolved,
689,461 triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 226 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tire8-geometry-delta.json` verifies all 1,620 outside-target vertex/
normal streams and original source properties/hashes/catalogue/exclusions unchanged.
No remaining static findings. In-game placement/pickup, camera appearance and
measured frame times remain pending. No runtime Lua/gameplay changes.
Rollback `.runtime/model-quality/raccoon-tire8-before-20261116-215523/`
contains 1,668 mod files plus seven configs SHA-verified before integration.
No live, map, source, load-list or save changes; live remains23726e0.

Approved individual Tire8 integration: `a7171bd9fccf43c3edb3b6317121031ba9e813c8`.


Individual Tire9 checkpoint: one family/one sprite approved. Parent replaced thin tread sticks with sixteen broad curved closed shoulder lobes, calibrated height to the source silhouette and projected observed rubber wear while masking foreground rim pixels. The single flat wheel retains its recessed rusty bowl, worn bead, five small bolt marks and real open axle bore. Source top182.75px and grounded base verified. Hidden wear remains inferred.
Independent exact-one native and source-before/actual-export front/rear/side
review passed at `.runtime/model-quality/tire9-parent/final-v2/`.
Parent contact/bore/floor probes passed; builder immediately received a different
family before shared pack integration. Shared-atlas views in
`.runtime/model-quality/raccoon-tire9-pack-review-v1/00.png` were inspected.

Full native loading passes all 1,621 bindings, zero unresolved,
691,969 triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 227 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tire9-geometry-delta.json` verifies all 1,620 outside-target vertex/
normal streams and original source properties/hashes/catalogue/exclusions unchanged.
No remaining static findings. In-game placement/pickup, camera appearance and
measured frame times remain pending. No runtime Lua/gameplay changes.
Rollback `.runtime/model-quality/raccoon-tire9-before-20261116-215809/`
contains 1,668 mod files plus seven configs SHA-verified before integration.
No live, map, source, load-list or save changes; live remains23726e0.

Approved individual Tire9 integration: `2cffbc43e8fb91ed051d8c1e08e1c634937cd0ee`.


Two families/six sprites integrated after separate individual approvals and immediate
builder reassignment. Steel columns have genuine open I-section channels, two
splice plates and six raised washer/hex-head fasteners. Parent aligned chipped
source edge paint vertically instead of flat clean strips. Exact-two native888,
both actual-export facing reviews and open-channel/floor probes passed at
`.runtime/model-quality/steel-column-parent/final-v2/`.
The slightly tilted wooden drawing board retains one continuous original car
chalk drawing on a finite supported panel. Both two-cell S/E assemblies have
exclusive partitions, zero duplicate triangles, grounded T-feet and connected
uprights. Independent exact-four native360 and actual-export complete front/
rear/side views passed at `.runtime/model-quality/car-board-parent/final-v1/`.
Its initial geometry needed no corrective rebuild after parent inspection.
Hidden column/rear-board hardware and unseen wear remain inferred. All four
shared-atlas comparison rows were inspected in the steel-board pack review.
New regressions protect open beam channels and exclusive board partitions.

Full native loading passes 1,621 bindings, zero unresolved, 692,809
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 229 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-steel-board-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 2cffbc4. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-steel-board-before-20261116-220050/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved steel-board integration: `65fee5332887ec8daa02083753f290fef8e1b7d1`.


One Tool Box1 family/four facings integrated after individual parent approval and
immediate reassignment to Model Ship2. The rolling chest has two extended empty
trays with finite walls/floors and exposed slides, four other closed drawers,
separate silver pulls, a side push handle and four grounded casters. Parent
removed scratch exporting code, corrected up-to15px source anchor errors and
fitted per-facing source proportions while excluding the small ground shadow.
Original properties remain unchanged. Open-tray ray probes reach both floors,
all four bases stay atZ0 and measured source bounds match their supplied art.
Independent exact-four native3824 and actual-export front/rear/side reviews
passed at `.runtime/model-quality/tool-box-parent/final-v1/`; all four final
shared-atlas rows were inspected. New regression protects both empty drawers.
Hidden internal slides and fine folded-edge/caster hardware remain inferred.

Full native loading passes 1,621 bindings, zero unresolved, 696,585
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 230 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tool-box-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 65fee53. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-tool-box-before-20261116-220459/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved tool-box integration: `339f4d447aee1ea6b312b8338d5f9ffa5c97af97`.


One portable-generator family/two facings integrated after separate individual
approval and immediate reassignment to Gun Exhibition. Actual source is a petrol
generator despite the Alternator label. It retains a rounded tubular yellow cage,
ribbed tank/cap, printed control plate and geometric knobs, exposed engine,
source-facing round starter cover, lower engine ribs, grille, rusty platform,
two rear wheels and front feet. Parent replaced rust/control crops containing
alpha1/0 pixels with verified opaque interior regions, corrected the starter
axis and fitted originally oversized geometry to each source silhouette/anchor.
Both floors remainZ0; original properties are unchanged. Hidden cast-engine
internals, fine cage chips and rear details remain inferred.
Independent exact-two native5452 and every source-before/actual-export front/
rear/side review passed at `.runtime/model-quality/generator-parent/final-v2/`.
Opaque finish/source silhouette/floor probes and starter-direction regression
pass. Both shared-atlas rows were inspected.

Full native loading passes 1,621 bindings, zero unresolved, 701,749
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 231 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-generator-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 339f4d4. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-generator-before-20261116-221047/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved generator integration: `743c7b907eb47df9d1f28775992c9b1eece3b2b6`.


One Stack Tire4 family/sprite integrated after individual approval and immediate
builder reassignment to Solar Panel1. The reference contains four close-contact
flat off-road wheels, each with a genuine hollow curved casing and broad tread
relief; only the top wheel exposes its rusty dish. Parent projected observed
rubber wear without foreground rim pixels, restored the pale worn bead and
reduced the axle opening to source size. Hidden wear remains inferred.
Independent exact-one native4220 and source-before/actual-export front/rear/side
review passed at `.runtime/model-quality/stack-tire4-parent/final-v2/`.
The bore stays open through the full stack; floorZ0 and projected source top
120.10px agree with the original120px. Final shared-atlas views were inspected.
New regression protects the through-bore, grounding and source scale.

Full native loading passes 1,621 bindings, zero unresolved, 705,201
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 232 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-stack-tire4-geometry-delta.json` verifies all 1,620 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 743c7b9. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-stack-tire4-before-20261116-221316/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved stack-tire4 integration: `cae7139efaa54a540e7fd16f9d664ee6c70e31dd`.


One Tire Machine family/four sprites integrated after individual parent approval
and immediate reassignment to Solar Panel2. The two-cell changer retains an empty
clamp turntable, tall rear post, swing arm, threaded shaft/tool, cabinet, feet,
regulator/hoses, pedals and pneumatic bead-breaker. Parent replaced the incorrect
E reflection with a real90-degree rotation: source E exposes the opposite rusty
side and bead-breaker. The original brand plate and CE artwork replace drawn
substitutes, with CE confined to its one real panel. Cabinet and post/rust fields
use separate alpha-checked source regions. Scratch exporting code was removed.
Independent exact-four native4008 and both complete S/E source-before/actual-
export front/rear/side views passed at tire-machine-parent/final-v4. Both2004-
triangle assemblies have zero duplicate triangles and floorZ0; mechanism-side
probe and regression catch the former reflection error. Final shared-atlas
views were inspected. Exact hidden hydraulic details, some worn-paint coverage,
thread pitch and small control graphics remain simplified/inferred.

Full native loading passes 1,621 bindings, zero unresolved, 708,937
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 233 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tire-machine-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against cae7139. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-tire-machine-before-20261116-222015/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved tire-machine integration: `6d019f9c7ad0d0220949e70673f8971cb3f8f262`.


One Stack Tire3 family/sprite integrated after individual parent approval and
immediate reassignment to Bird Cage1. Actual source has five wheels. Parent
replaced small sharp separate tread tabs with broad integral curved relief,
corrected upper shoulders/width and overdeep top rim floor, sampled original
rust, fitted its rubber/metal mask and projected observed rubber wear. Hidden
rear rubber uses a clean inferred field, avoiding repeated baked highlight bands.
Independent exact-one native4820 and source-before/actual-export front/rear/side
review passed at `.runtime/model-quality/stack-tire3-parent/final-v5/`.
Axle is open through the stack, floorZ0, projected width17.95..106.97px and top
97.76px closely match the original18..107px/96px. Final shared-atlas views were
inspected after full promotion. New regression protects bore, grounding and
source scale. Fine unseen wear and lower concealed wheel internals are inferred.

Full native loading passes 1,621 bindings, zero unresolved, 713,181
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 234 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-stack-tire3-geometry-delta.json` verifies all 1,620 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 6d019f9. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-stack-tire3-before-20261116-222712/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved stack-tire3 integration: `8e47be44d85f8dbe0aac57bca0aa53f2ceaba314`.


One Solar Panel1 family/two facings integrated after individual parent approval
and immediate reassignment to Luxury Fish Tank1. A finite framed/backed sloping
panel retains original rectified photovoltaic cell art on a real open triangular
stand with rear posts, front brackets, ground rails, feet and crossbrace. Parent
corrected E high-edge height while keeping supports connected and grounded, and
matched warmer aluminum and worn stand tones. Original properties are intact.
Independent exact-two native556 and all source-before/actual-export front/rear/
side reviews passed at `.runtime/model-quality/solar-panel1-parent/final-v1/`.
Projected high edges122.58/119.03px match source122/119px; both floorZ0 and open
stand probes passed. New regression verifies open stand apertures and actual
solid panel backing from below. Both final shared-atlas rows were inspected.
Fine grid softness from original oblique pixels and hidden rear hardware remain
limitations; unseen backside construction is inferred.

Full native loading passes 1,621 bindings, zero unresolved, 713,649
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 235 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-solar-panel1-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 8e47be4. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-solar-panel1-before-20261116-223047/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved solar-panel1 integration: `d92face8293a81005eb5b84f30fc33a1a7170759`.


One Tool Box2 family/two facings integrated after individual parent approval
and immediate reassignment to Luxury Fish Tank2. The closed rolling chest has
five separate drawer fronts and pulls, a lock fascia, source-handed side grip
and four forked casters. Parent restored original lower side scuffs without
baking foreground handles into them, added dark finite grip mounts, and corrected
horizontal source anchors. Side wear remains confined to its correct exposed
panel; hidden rear wear and fine folded hardware are inferred.
Independent exact-two native1840 and both source-before/actual-export front/
rear/side reviews passed at `.runtime/model-quality/tool-box2-parent/final-v2/`.
Both floorsZ0, source top137.65/135.73px versus138/136px and clear actual handle-
grip apertures passed parent probes. Both final shared-atlas rows inspected.
Existing235 regressions were rerun; no implementation-mirroring test was added
for this asset-only closed chest. Original container/gameplay properties remain
unchanged.

Full native loading passes 1,621 bindings, zero unresolved, 715,465
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 235 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tool-box2-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against d92face. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-tool-box2-before-20261116-223641/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved tool-box2 integration: `4f783ffe44ae331409013492b50d2b7250698b1e`.


One Solar Panel2 family/four sprites integrated after separate individual parent
approval and immediate reassignment to Lizard Tank. The two-cell object has one
six-by-ten source-faced panel, finite backing/frame, open green braced stand,
closed horizontal tank, rounded caps, retaining rings, saddles and pipe. Parent
restored observed tank patina and distinct original cap markings, removed source
strap paint beneath separate retaining geometry, and inset the cell crop away
from169-alpha edge pixels. Scratch exporter/path injection were removed. Hidden
rear patina, some stand fittings and fine pipe details remain inferred.
Independent exact-four native2968 and both complete source-before/actual-export
front/rear/side views passed at solar-panel2-parent/final-v5. Each assembly1484
triangles, zero duplicate world triangles, floorZ0 and clear stand aperture were
verified. New regression protects exclusive partition, open support and finite
panel backing. Both final shared-atlas rows inspected. An elevated rear view can
see a thin strip of the actual PV face at this shallow angle; its physical rear
backing is present and verified.

Full native loading passes 1,621 bindings, zero unresolved, 718,257
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 236 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-solar-panel2-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 4f783ff. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-solar-panel2-before-20261116-225346/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved solar-panel2 integration: `cb8e53488da4aad986b6b738630204da9d674191`.


One Gun Exhibition family/four facings integrated after individual parent
approval and immediate reassignment to Luxury Fish Tank4. Actual reference is
empty: a black plinth with original faint green emblem, finite clear framed
case and an inclined white perforated insert. Tiny board perforations remain
source surface detail to keep geometry bounded; no displayed guns are invented.
Parent removed138-alpha source border pixels from the board crop, corrected
source width/height and silver trim. All four bases remainZ0 and glass alpha70
is retained. Rear finish/hardware are inferred from the limited source views.
Independent exact-four native1208 and all actual-export source/before/front/
rear/side comparisons passed at gun-case-parent/final-v2. Separate per-pixel
sorted alpha-aware actual-export front/rear/side sheets were inspected for all
four facings, both independently and after shared-atlas promotion. These are
supplementary optical checks, not game-runtime proof. Opaque upper-interior rays
remain clear while the lower plinth is solid; new regression protects that
empty transparent interior and original alpha. Final shared standard rows and
`raccoon-gun-case-pack-review-v1/alpha-aware.png` were inspected.

Full native loading passes 1,621 bindings, zero unresolved, 719,081
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 237 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-gun-case-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against cb8e534. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-gun-case-before-20261116-230036/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved gun-case integration: `3992b0e826ddb9c2555714a5439f6731dba8aa92`.


One Stack Tire1 family/sprite integrated after individual approval and immediate
reassignment to Video Shelves1. Actual source is seven slightly offset flat
wheels. Parent strengthened broad curved tread relief and upper shoulders,
rebalanced casing/rim segments to stay4908 triangles, corrected source height/
width/anchor, raised the overdeep hub floor and restored the worn pale rim.
Observed rubber wear excludes foreground metal; unseen rear rubber uses a clean
inferred finish. Hidden lower wheel interiors remain hollow without invented
concealed detail. Fine unseen wear and exact buried geometry remain inferred.
Independent exact-one native4908 and all source-before/actual-export front/rear/
side views passed at stack-tire1-parent/final-v3. FloorZ0 and through-bore rays
passed; source-projected20..113px width matches exactly and57.65px top matches
original58px. Final shared-atlas views were inspected. New regression protects
source scale, grounding and open axle through the seven-wheel stack.

Full native loading passes 1,621 bindings, zero unresolved, 723,797
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 238 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-stack-tire1-geometry-delta.json` verifies all 1,620 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 3992b0e. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-stack-tire1-before-20261116-230745/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved stack-tire1 integration: `d741a58c1397b78f8c52024a6e6ddc3fd7986461`.


One Stack Tire2 family/sprite integrated after individual parent approval and
immediate reassignment to Special Tire10. Parent corrected the high inner bead,
recessed rusty dish, pale rim width and overdeep/occluded center plate, while
retaining the actual axle and five lug openings. Rust now maps continuously
rather than repeating per tiny face. Source wear stays on observed rubber;
hidden rubber is inferred clean. Silent finish fallback was removed. Removing
unseen inferred lower steel rims allowed smoother casings while reducing4936
to4872 triangles. All six real annular casings and swept closed lugs remain.
Independent exact-one native4872 and source-before/actual-export front/rear/side
review passed at stack-tire2-parent/final-v4. Width19..111px matches source;
top76.12px matches76px. FloorZ0 and actual rim-centered through-bore ray pass.
Both handed tread prototypes have paired directed edges and positive signed
volume, protecting against inside-out closed shells; new regressions cover that
and the grounded source-sized open stack. Final shared-atlas views inspected.
Unseen wear, hidden wheel internals and exact tiny hole outlines remain inferred.

Full native loading passes 1,621 bindings, zero unresolved, 728,285
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 240 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-stack-tire2-geometry-delta.json` verifies all 1,620 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against d741a58. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-stack-tire2-before-20261116-231920/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved stack-tire2 integration: `d5b3511232889037ee659aa24126c1a6bb22ecf6`.


One Model Ship1 family/two facings integrated after individual parent approval
and immediate reassignment to The Ring. Parent increased finite cloth resolution
and billow, narrowed the source's long thin fore jibs, added stern gallery/window
and trim detail plus rope ladders, and seated broader gray hull bands on the real
lofted section widths. Actual hull/deck, three masts, six square courses, fore/
aft triangular cloth, bowsprit, rigging and small supported lanterns remain real
geometry. Source wood/linen finishes are retained. Both source silhouettes and
anchors were fitted; keel stays locallyZ0 with original tabletop flags intact.
Independent exact-two native4376 and both actual-export source/before/front/
rear/side reviews passed at ship1-parent/final-v2. Finite square cloth has paired
directed edges and positive volume; new regression protects square/triangular
cloth from inside-out closed shells. Both source bounding boxes match at pixel
scale and both final shared-atlas rows were inspected. Tiny historical ornament,
exact rigging routes and hidden stern/hull detail remain simplified/inferred.

Full native loading passes 1,621 bindings, zero unresolved, 732,525
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 241 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-ship1-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against d5b3511. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-ship1-before-20261116-233057/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved ship1 integration: `6ddf43f5e7fc583f96e29761724e9eb3061351a8`.


One Model Ship2 family/two facings integrated after individual parent approval
and immediate reassignment to Morgue White Cloth. Parent rounded the previously
hatchet-like bow/stern underside while preserving a localZ0 keel, mapped source
wood continuously instead of repeating dark streaks per hull panel, increased
finite cloth resolution/billow, smoothed source finishes and connected square
cloth to its yards with explicit ties. The distinct three-mast/four-main-course
layout, aft triangular sail, low bowsprit sail, deck/rails/cabins and standing
rigging remain. No pedestal was invented; original tabletop flags stay intact.
Independent exact-two native5264 and all source-before/actual-export front/rear/
side views passed at ship2-parent/final-v3. Closed cloth has consistent paired
directed edges and positive signed volume; its new regression excludes attached
rope geometry so rope volume cannot mask an inward cloth shell. Both source
bounding boxes match at pixel scale; both final shared-atlas rows inspected.
Fine concealed deck/historical rigging details remain inferred, not exact
historical reconstruction. No animation or runtime behavior was added.

Full native loading passes 1,621 bindings, zero unresolved, 737,653
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 242 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-ship2-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 6ddf43f. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-ship2-before-20261116-234319/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved ship2 integration: `5a505486bd1b0651c575e57aff476483e6a52aff`.


One Bird cage1 family/two facings passed individual parent review; its builder immediately moved to Morgue Corpse Bag. Parent restored original roof finish/molding, fitted the source silhouette and local Z0, replaced the floating horizontal handle with a mounted vertical carrying loop, seated all perches on actual wire coordinates and retained two observed occupants. Finer darker real wire plus faint alpha50 side layers match the original translucent gray coverage; fine screen/glazing material is inferred from pixels, not confirmed glass. Exact native2/5744 and both actual-export front/rear/side, including transparency-aware previews, passed independently and after full shared-atlas integration. Eleven of fifteen opaque-grid rays clear in each facing; both birds remain inside, source bounds match and original tabletop/surface flags remain unchanged. Concealed anatomy, roof grain continuation and perch layout are approximated.

Full native loading passes 1,621 bindings, zero unresolved, 742,285
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 243 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-bird-cage1-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 5a50548. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-bird-cage1-before-20261116-235443/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved bird-cage1 integration: `11e2cc5388b834df4f71fc8ba14b6c623a895b19`.


One Video Shelves1 family/eight variants passed individual parent review, followed immediately by assigning its builder StreetBin3. Parent rectified the original blank rear plane and top board separately, corrected grain direction/scale, mapped wood continuously over full height instead of repeating each segment, rejected transparent crop edges and adjusted source lighting. The empty two-column display retains seven shallow open bays per column, four closed lower drawers and oval pulls, real curved side caps and a full solid back. Exact native8/3912 and all four source/before/actual-export whole front/rear/side comparisons passed independently and after full integration. Every assembly has978 triangles, zero duplicate triangles, floorZ0 and partition surface area within0.000001 of the whole. Ray probes confirm seven recessed openings above real shelf decks. Two regressions protect openings and exclusive split ownership. Fine handle shapes, board-specific grain and concealed construction remain inferred.

Full native loading passes 1,621 bindings, zero unresolved, 745,429
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 245 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-video-shelves1-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 11e2cc5. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-video-shelves1-before-20261117-001339/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved video-shelves1 integration: `b0fd37f3eb32e78cc31cc2bb04a5d52ff930270c`.


One Special Tire10 family/two facings passed parent review and its builder immediately moved to StreetBin4. Parent rounded tread cross-sections with actual closed bevels and preserved the rounded annular body, broad hooked tread, rusty deep-dish front rim, pale lip and center/lug openings. Observed source wear is mapped onto real visible casing/tread and front rim. Alpha-edge samples fade into clean inferred rubber instead of stretching bands beyond the source silhouette; front rim markings never paint reverse-facing dish surfaces. Exact native2/7208 and both actual-export front/rear/side reviews passed independently and after integration. Both floorZ0 and open axle bores verified; a regression checks closed paired directed tread shells with positive signed volume for both handed pads. The small original per-facing scale difference remains to preserve source bounds. Concealed rear finish and tread wear are inferred; rear deliberately lacks copied front markings.

Full native loading passes 1,621 bindings, zero unresolved, 752,253
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 246 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-special-tire10-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against b0fd37f. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-special-tire10-before-20261117-001958/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved special-tire10 integration: `3673849f4d3f112256217fabd2678ca1b6b639e5`.


One The Ring family/two facings passed parent review; its builder immediately moved to StreetBin5. Parent removed repeated garment stripes with a continuous source-derived stain field excluding foreground colours, rectified a clean directional roof-plank finish, softened repeated stone finish and corrected the oversized source width/height/anchors using opaque alpha bounds. Real annular masonry/open water, pitched individual boards/ridge, supports/braces, windlass/rope and side crank remain. The finite bent figure retains visible hands/arms and long face-obscuring hair, with no invented face. Exact native2/4816 and both actual-export front/rear/side passed independently and after shared-atlas integration. Zero duplicate triangles, floorZ0, open water-cavity rays and source bounds within numerical precision verified; regression protects hollow masonry. Pose/anatomy, hair detail and concealed construction remain approximate. Original waterAmount/waterMaxAmount and all placement/gameplay properties remain unchanged; no runtime behavior was added.

Full native loading passes 1,621 bindings, zero unresolved, 756,853
triangles, max 4,912, seventeen pages and 111.56 MiB four-mip RGBA.
All 247 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-the-ring-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 3673849. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-the-ring-before-20261117-002641/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved the-ring integration: `72b4b1f2d02e208dbf11fd3882e5a9e07c538ff7`.


One Morgue bed / Wrap Corpse Bag family/four variants passed parent review, followed immediately by assigning its builder Fishing Guy Chair. Parent deepened actual gathered-end creases, recessed the wrap end caps, fitted source whole-object width/height/anchors and projected observed wrap detail onto real visible fabric. The source blue-gray rusted lower shelf was rectified after removing its photographed upright beneath the real frame; metal tones were corrected. Scratch exporter and unused shelf texture were removed. Original cart, tray, lower shelf, braces, straps and four real casters remain; no anatomy was invented. Exact native4/5200 and both actual-export whole front/rear/side reviews passed independently and after integration. Every assembly2600, zero duplicates, floorZ0, partition area within0.000001 and all15 undertray rays clear. Wrapped shell closed/paired/directed with positive signed volume0.096012; regression protects end caps. Source E90 interpretation retained without changing original grid/facing properties. Concealed wrinkles, rust continuation and cart construction remain approximate.

Full native loading passes 1,621 bindings, zero unresolved, 761,909
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 248 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-morgue-bag-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 72b4b1f. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-morgue-bag-before-20261117-003335/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved morgue-bag integration: `a2f3407dc056148424fd5fcd0a84d38af44d8212`.


One Fish Tank4 family/two facings depicts a dry reptile terrarium, not an aquarium. After individual parent approval its builder immediately moved to Fishing Rod. Parent added curved tapered knotted driftwood, fuller lizard body/head, a finite crest and curled tail near the sand. Four feet now contact actual perch surfaces at about2mm center clearance rather than floating. Parent rectified the full source hood, replaced the wall crop containing a foreground rock, mapped source stone continuously instead of repeating per facet, and fitted both source silhouettes/anchors. Sand, varied rocks, shallow dish, glass and original tabletop flags remain. Exact native2/4704 and all actual-export front/rear/side, including alpha-aware glass, passed independently and after integration. All contents stay inside the glass/hood, localbaseZ0 and alpha34 verified; two regressions protect containment and actual foot support. Reptile anatomy, wood knots, concealed finish and glass tint remain approximate. No invented water/fish or runtime behavior.

Full native loading passes 1,621 bindings, zero unresolved, 766,213
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 250 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-tank4-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against a2f3407. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-tank4-before-20261117-004724/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-tank4 integration: `6d8b4a87531e20694694ae61871ad17a7d073d07`.


One StreetBin4 family/two variants passed parent review and its builder immediately moved to Fishing Guy Shelf. Parent rounded body/lid corners, built shallow twin lid panels with a center channel and raised perimeter bead, restored source blue wear with distinct original sticker fields, corrected baked lighting and added original wheel finish plus worn outer tread edges. Real front molding/recess/lifting bar, rear hinge/knuckles, axle/wheels and the observed takeaway cup remain. Exact native2/3592 and both actual-export front/rear/side passed independently and after shared-atlas integration. Zero duplicate triangles and floorZ0 verified; cup base seats about3mm into the actual lid rather than floating. Original container/bin/facing properties remain. Concealed paint, precise molding and fine cup/wheel wear are approximate; no contents or behavior invented. No additional low-value unit tests were added for these reversible shape refinements; all250 existing regressions rerun.

Full native loading passes 1,621 bindings, zero unresolved, 769,629
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 250 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-street-bin4-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 6d8b4a8. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-street-bin4-before-20261117-005357/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved street-bin4 integration: `9d500470922af789dcc443379a145f0427909263`.


One StreetBin5 family/two facings passed parent review, and its builder immediately moved to Humanoid Target. Parent lowered the exaggerated lid rails/stops and pyramid, corrected source width/height/anchors, seated the isolated original stencil directly along the sloping body and added observed faint lower-edge wear. Source white marks retain their original shapes and alpha rather than invented lettering. Closed tapered body, stepped X-relief lid, perimeter rails, hinges, axle/wheels and grounded front shoes remain. Exact native2/1280 and both actual-export front/rear/side passed independently and after integration. Zero duplicates, floorZ0, closed-lid ray and exact opaque source bounds verified. Fine lid heights/hidden finish remain inferred. All250 existing regressions rerun; no additional low-value test mirrors this shape refinement.

Full native loading passes 1,621 bindings, zero unresolved, 770,733
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 250 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-street-bin5-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 9d50047. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-street-bin5-before-20261117-005915/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved street-bin5 integration: `a330e76be28099ee87ce37f3ba5984e6e3448aa1`.


One StreetBin3 family/two facings passed parent review, followed immediately by assigning its builder Knight Sculpture. Parent replaced disconnected rings with continuous winding along the curved pale member. A redundant second strand was removed, reducing4904 to2984 triangles per facing while retaining the small observed pattern. Front/side finish quadrilaterals were inset away from translucent source fringes before opacity conversion; original green rust, logo and stickers remain. Both source silhouette/anchors were fitted while retaining floorZ0. Real tapered dumpster, closed corrugated gray lid, hinge details and four caster assemblies remain. Exact native2/5968 and both actual-export front/rear/side passed independently and after integration; zero duplicate triangles, closed-lid ray and exact source bounds verified. The pale member reads as coiled/braided retaining material; its exact material and hidden construction are inferred. All250 existing regressions rerun; no additional low-value shape test added.

Full native loading passes 1,621 bindings, zero unresolved, 776,581
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 250 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-street-bin3-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against a330e76. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-street-bin3-before-20261117-010655/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved street-bin3 integration: `9c8fa1ee2ab4f8c60c36b3e7fc8d48e55cb405a1`.


One Fishing Guy Chair family/four facings passed parent review and its builder immediately moved to Vending Machine5. Parent built genuinely curved closed quilt cushions and a rounded rectangular seat, separated coplanar bolsters/upper upholstery, rectified the original head motif and rear fabric, sampled actual tan arm finish and corrected metal tones. Duplicate pouch rim faces were removed. Bottles now rest on pocket floors; pivots, front brace and rear arm supports connect to actual tubes. Original unoccupied chair, two pockets/bottles, open X frame and grounded rear U runner remain. Per-facing source image/trim was kept separate from shared finish artwork after the all-facing bounds probe exposed argument shadowing. Exact native4/8528 and all four actual-export front/rear/side passed independently and after shared integration. Zero duplicates, floorZ0, exact source bounds, open underseat, bottle base/pocket floorZ.395 and closed directed outward quilt volume0.00099047 verified. Two regressions protect cushion shells and nonduplicated solid-bottom pockets. Fine upholstery/head-logo detail and hidden construction remain approximate; original bed/badBed/IsLow properties remain unchanged.

Full native loading passes 1,621 bindings, zero unresolved, 784,725
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 252 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-fishing-chair-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 9c8fa1e. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-fishing-chair-before-20261117-011826/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved fishing-chair integration: `c160c736304d9dec6a2924c84e5361601232a7ab`.


One Humanoid Target family/two facings passed parent review, and its builder immediately moved to Vending Machine6. This is a finite steel shooting-target cutout, not a person. Parent corrected inward-facing thickness edges on both concave torso/neck and round head plates, retained fainter original rings/crosshair/impact pixels, tightened stand-finish alpha rejection, corrected silver tone and fitted source width/height/anchors. Real twin rectangular uprights, open stand/crossbars/T-feet and inferred rear mounts remain; markings are front-only. Exact native2/532 and both actual-export front/rear/side passed independently and after shared integration. Zero duplicates, floorZ0, open lower stand, solid chest and source bounds verified. Torso and head independently have closed paired directed edges and positive volumes0.010199/0.00109454; regression prevents inward plate-edge winding. Fine impact antialiasing, outline details and hidden mounts remain approximate. No gameplay/target behavior was added.

Full native loading passes 1,621 bindings, zero unresolved, 784,073
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 253 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-humanoid-target-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against c160c73. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-humanoid-target-before-20261117-012531/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved humanoid-target integration: `3bd62758ccb00355db03110ef6f70ab9e4af6a4b`.


One Luxury Fish Tank1 family/four variants passed parent review; its builder immediately moved to Vending Machine7. Parent restored broad source-derived gray rear coverage, interpreted as a thin backing; its exact material is inferred from flat gray coverage, not confirmed. Denser curved plant ribbons/floating leaves are concentrated at the ends, preserving a clearer central view of two observed fish. Added source-toned/finer substrate, rock and wood finishes, angelfish markings, continuous tapered curved driftwood with substrate supports, physical hood mounts, corrected hood brightness and a darker hollow tube interior. Thin rounded base, real glass/water, source tube/shell ornament and original tabletop flags remain. Exact native4/10644 and both whole actual-export front/rear/side plus alpha-aware glass passed independently and after integration. Each assembly5322, zero duplicates, localbaseZ0, all contents contained, exact source bounds and partition area within0.000004 verified. Leaf/ribbon/root/tube closed paired directed outward surfaces and open tube bore verified; regression protects organic shell geometry. Fine botanical/anatomical detail, natural wear, backing material and runtime transparency remain approximations/pending runtime checks. No extra occupants or floor cabinet invented.

Full native loading passes 1,621 bindings, zero unresolved, 793,917
triangles, max 4,912, seventeen pages and 116.88 MiB four-mip RGBA.
All 254 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-tank1-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 3bd6275. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-tank1-before-20261117-014513/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-tank1 integration: `73a2628f0aaf1067027ce1a8de5c1fc6c04e11fa`.


One Fish Tank2 family/two facings passed parent review; its builder immediately moved to Woodiness Bookshelf3. Parent replaced regular reef lobes with irregular higher-resolution closed forms, sampled actual source pale/stone palettes for softer pitted finishes, raised the white coral cluster toward the source height, added faint finite edge glints and fitted both original silhouettes/anchors. Matching D-shaped dark cabinet, curved glass/rear pane, pale substrate, red/turquoise growths and two observed orange starfish remain. No unambiguous fish is visible, so none were added. Exact native2/8400 and both actual-export front/rear/side, including alpha-aware glass, passed independently and after shared integration. Cabinet, curved glass and reef independently have closed paired directed outward edges/positive volume; all contents stay inside, floorZ0, zero duplicate triangles and exact source bounds verified. Regression protects irregular reef and curved glass shells. Fine coral species/forms, hidden cabinet finish and runtime transparency remain approximate/pending in-game checks.

Full native loading passes 1,621 bindings, zero unresolved, 801,917
triangles, max 4,912, 17 pages and 116.88 MiB four-mip RGBA.
All 255 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-tank2-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 73a2628. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-tank2-before-20261117-020216/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-tank2 integration: `556ce6abfd574542e2d30f1b632ff21dea115759`.


One Lizard Tank family/two facings passed parent review; its builder immediately moved to Bookshelf5 before integration. Parent replaced coarse rods with closed curved tapered and knotted pale branches, corrected original clean stone/wood finishes, varied leaves and extended the rear vine to the substrate. All four lime-green lizard feet sit within 2.1mm of the actual perch; all contents remain inside the finite glass/frame. Beveled hood/base, perforated rail, bowl and rock remain; parent seated the silver latch flush and aligned rail/latch height to measured source hardware. Exact native2/9372, both actual-export front/rear/side and alpha-aware views passed independently and in the shared atlas; source silhouettes/anchors, floorZ0 and zero duplicate faces verified. Regression protects all four physical foot contacts. Fine animal anatomy, inferred hidden finish and runtime glass remain approximate/pending game checks.

Full native loading passes 1,621 bindings, zero unresolved, 810,889
triangles, max 4,912, 17 pages and 116.88 MiB four-mip RGBA.
All 256 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-lizard-tank-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 556ce6a. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-lizard-tank-before-20261117-022708/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved lizard-tank integration: `1ea42b7b37e89ea37b4282efbb7e547249f5613b`.


One covered morgue trolley family/four sections passed parent review; its builder immediately moved to Backpack Shelves. Parent rebuilt the finite cloth surface with a finer closed grid, source-view stains/folds masked to actual cloth outlines, plain hidden linen, corrected short hanging hand, source blue-gray tray finish and articulated rusted casters. All actual-export S/E whole front/rear/side passed independently and after shared integration. Cloth has closed paired directed edges/positive volume0.0131712; reconstructed assemblies have zero duplicate triangles, floorZ0 and exact native4/9010. Original E86/E87 both claim grid0,1; original properties remain unchanged. Render-only interpretation places complementary87 at0,0; zero-offset bindings retained. Regression protects closed cloth and narrowly scoped immutable source-grid interpretation. Fine folds/hidden finish and actual map placement/pickup remain pending game checks; this pack does not repair upstream moveable metadata. Review helper now records render interpretation and preserves native failure logs before raising.

Full native loading passes 1,621 bindings, zero unresolved, 819,707
triangles, max 4,912, 17 pages and 116.88 MiB four-mip RGBA.
All 258 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-morgue-white-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 1ea42b7. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-morgue-white-before-20261117-023525/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved morgue-white integration: `a58ce52ad85bcbc85f80738dab29765ac9db2522`.


One Fishing Rod family/eight cell/facing variants passed parent review; builder immediately moved to Colorful Balloon1. Parent shortened pole to source proportions, reduced/darkened the overlarge guides, removed the unsupported full-length loose line and added a fine physical route from reel through the guides plus a short float leader. Black grip, silver/blue spinning reel, bail/crank and red/cyan float retained. Bright N/W source finish and all four physical source silhouettes/anchors fitted excluding painted ground shadows. Projection-depth ambiguity is resolved along the unchanged source view ray to retain the intended two world cells; all sections remain nonempty and each reconstructed facing has zero duplicate triangles. Source intentionally depicts a suspended rod with no person/stand, so none invented; inferred minimumZ varies by facing0.265..0.910. Native8/7216 plus all actual-export front/rear/side whole assemblies pass independently and in shared atlas. Tapered oblique tube is independently closed/directed-outward with positive volume and regression. Fine rig placement, actual runtime assembly/pickup and subpixel line appearance remain pending game checks.

Full native loading passes 1,621 bindings, zero unresolved, 826,571
triangles, max 4,912, 17 pages and 116.88 MiB four-mip RGBA.
All 259 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-fishing-rod-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against a58ce52. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-fishing-rod-before-20261117-024125/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved fishing-rod integration: `a04d4371d0f340ab2403f63b2c0c6e8f4c7db104`.


One Fishing Shelf family/four facings passed parent review; builder immediately moved to Military Crate8. Parent smoothed the upturned canopy from four coarse spans into sixteen joined spans with continuous finite thickness, corrected sampled wood brightness and fitted each original visible-alpha silhouette/anchor. Original FISHING GEAR lettering, pale perforated pegboard finish, orange weathered solid wood back/posts, tray wedge and real inset rim retained. Source shows an empty fixture, so no stock/rods invented. Exact native4/968 and every actual-export front/rear/side pass independently and in shared atlas; curved canopy independently closed with paired directed edges/positive volume0.054442, all facings floorZ0/exact source bounds/zero duplicates. Regression protects finite outward curved canopy edges. Tiny peg holes are a source finish backed by solid wood; hidden fasteners omitted, fine wear and runtime placement/pickup pending game checks.

Full native loading passes 1,621 bindings, zero unresolved, 826,883
triangles, max 4,912, 17 pages and 116.88 MiB four-mip RGBA.
All 260 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-fishing-shelf-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against a04d437. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-fishing-shelf-before-20261117-024433/` contains 1,668 mod files and seven configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved fishing-shelf integration: `a4146db4a5d6e3c2d70ac68383da08ef840799f7`.


One equestrian sculpture family/six sections passed parent finishing; its builder immediately moved to Bar Stool. Parent rejected the coarse initial anatomy and rebuilt from a reduced licensed Scan-the-World anatomical starting scan (Louis XIV at the Louvre, Zenodo21354125, CC BY-NC-SA4.0), then adapted arm/head/tail to reference, capped sole cuts and removed collapsed double faces. The scan is not asserted to be the exact historical source sculpture. Added attached reins, beveled separate stone plinth/brass plaque, clean original stone finish, original S/E silver surface detail and smooth inferred rear reflections. Every export ships creator/license/change attribution and checked source/derived-hash provenance; no runtime dependency/download. E90/source original grids retained and exclusively partitioned. Native6/13474, all actual-export front/rear/side whole assemblies, both actual supports, tail clearance, zero open/unpaired edges, positive volume1.00724 and zero duplicate assembly triangles pass; area errors below6e-7. Nine inherited paired self-contact edges remain documented, without open boundaries. Cropped unused finish margins preserve full detail and avoid an otherwise extra atlas page: final17/116.875MiB versus uncropped18/127.5MiB. Regressions protect closed/outward geometry and physical sole/tail support. Fine anatomy/pose are adaptations; source-invisible surfaces, actual runtime placement/pickup/transparency and measured frame times remain pending.

Full native loading passes 1,621 bindings, zero unresolved, 838,813
triangles, max 4,912, 17 pages and 116.88 MiB four-mip RGBA.
All 262 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-knight-sculpture-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against a4146db. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-knight-sculpture-before-20261117-031920/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved knight-sculpture integration: `822e162e4a3e7db12d87ca5cdc18607acaf2ee85`.


One Coca-Cola glass-door refrigerator family/two facings passed parent review; builder immediately moved to Bookshelf4. Parent rounded the cabinet/header shoulders with finite closed outward profile extrusions, seated every product on actual shelf tops, increased stock to source proportions and represented observed layered depth with72 three-row volumes while simplifying rear stock. Removed source gasket/glare from product-label crops; original Coca-Cola header wordmark supplies correct red-can/cola branding and cans have metal end caps. Both original broad side graphics/header, four actual shelves, finite glass, mounted pull and physical lower louvers retained; no invented coin/payment machinery. Native2/9336, all actual-export front/rear/side and alpha-aware views pass independently and in shared atlas. Source bounds/anchors, floorZ0, zero duplicate triangles, glassalpha40, true recessed cavity back and closed outward rounded profiles verified. Regressions cover header closure and support/bounds of all six product types at both detail levels. Exact depth stock quantity, tiny product identities/glare and hidden hardware remain inferred; runtime glass sorting/placement/pickup and measured frame times pending.

Full native loading passes 1,621 bindings, zero unresolved, 848,125
triangles, max 4,912, 17 pages and 116.88 MiB four-mip RGBA.
All 264 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-vending5-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 822e162. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-vending5-before-20261117-033929/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved vending5 integration: `a13a492f0e618b25dda4edd21e616c8847465a6d`.


One Pepsi glass-door merchandiser family/two facings passed parent review; builder immediately moved to Guitar Amplifier. Parent restored the missed fourth can row/fifth shelf level, filled observed layered stock depth using detailed front cans and cheaper closed rear cans (112 modeled cans plus four lower bottles; exact depth quantity remains inferred). Original Pepsi globe/wordmark and source white label detail replace generic bands while observed blue/green/red/yellow groups remain. Parent removed advertisement contamination from the rear paint, used clean sampled cyan, rebuilt the lower bottle shoulder/neck/cap into one connected closed profile without internal caps and fitted both original alpha silhouettes/anchors. Both independent portrait/straw/can side ads, actual header, mounted pull, finite door and physical lower louvers preserved. Exact native2/8356, all actual-export front/rear/side plus alpha-aware views pass independently and in shared atlas; floorZ0, source bounds, zero duplicates, glassalpha28, true cavity and supported stock verified. Regressions protect drink shell closure and shelf contact. Ads retain full source detail; final pack18 pages/119.53125MiB four-mip RGBA is a static budget, with no runtime frame-time claim. Fine label identities/glare and rear surfaces are approximations; actual in-game placement/pickup/glass sorting pending.

Full native loading passes 1,621 bindings, zero unresolved, 856,457
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 266 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-vending6-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against a13a492. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-vending6-before-20261117-035320/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved vending6 integration: `b59059c54544d9ea34a9f5d86efefb334e3f7cef`.


Parent corrective review of already-approved Coca-Cola family: replaced floating tangent can-label rectangles with three actual body facets and a genuine original can-label crop. Labels retain source reading direction; radial clearance is below 1 mm instead of up to 13 mm. Regression covers clearance and UV direction; model skill records this recurring check. Exact native2/9352 and full native1621/856473 pass, all267 offline regressions pass, original source properties/coverage unchanged. This correction does not add completed families. All shared actual-export front/rear/side and alpha-aware views inspected; no new runtime behavior. Runtime placement/pickup/glass sorting pending.

Full native loading passes 1,621 bindings, zero unresolved, 856,473
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 267 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-vending5-label-wrap-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against b59059c. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-vending5-label-wrap-before-20261117-042809/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved vending5-label-wrap integration: `6ff63b57875ccad11553f1063c82fa305d1f8a04`.


One Fanta glass-door merchandiser family/two facings passed parent review; builder immediately moved to Black Drum Stool before shared integration. Parent added original source-sampled paper labels following actual bottle/can facets with correct reading direction and sub-mm clearance, removed redundant collinear body rings, restored orange header surround, excluded source-alpha edges from opaque side art and used a clean dark rear/cavity finish. Four source tiers retained with28 detailed front products and28 simpler closed rear products; hidden stock depth and rear finish are inferred. Both original side illustrations/headers and source roof colors preserved. Exact independent native2/9620, all actual-export front/rear/side/alpha-aware views and probes pass; original bounds/floorZ0, no duplicates, closed outward positive-volume drink shells, shelf contact, glassalpha36 and true rear cavity verified. All269 regressions plus full native1621/866069 pass;119.53125MiB four-mip RGBA/static budget. In-game placement/pickup/glass sorting and frame times remain pending.

Full native loading passes 1,621 bindings, zero unresolved, 866,069
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 269 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-vending7-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 6ff63b5. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-vending7-before-20261117-043817/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved vending7 integration: `d70bd5069954e08ac12db88562ddcdfd6a0ecca8`.


One empty ornate ivory bookcase family/four facings passed parent review; builder immediately reassigned to BlackFloorTom Drum. Parent reduced excessive depth so five bays read as openings, applied source-sampled dark-to-light recessed shelf shading, attached previously floating crown end rails and lower bead trim, and fitted each original alpha silhouette/anchor. Actual curved crown, scalloped shelf-end trim, four cabriole feet and plain rear remain finite geometry; original ivory grain and dark interior sampled separately. Exact native4/6816 and all actual-export front/rear/side views pass independently and in shared atlas; floorZ0, zero duplicates, original bounds, actual recessed back and closed outward positive-volume foot/shaped trim verified. All270 regressions and full native1621/872357 pass. Carving and hidden finish are approximations; runtime placement/pickup and frame-time measurements pending.

Full native loading passes 1,621 bindings, zero unresolved, 872,357
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 270 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-wood-bookshelf3-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against d70bd50. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-wood-bookshelf3-before-20261117-044242/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved wood-bookshelf3 integration: `6882db291fb689b1f2e1f37482cfdc143db50575`.


One empty honey-wood inclined literature display family/four sprites across S/E two-cell assemblies passed parent review; builder immediately moved to Black HiHat. Parent removed scratch export/dependency code, enforced alpha>=240 on solid source finish crops before opacity, adjusted sampled wood brightness and shaded the observed underside/recess, fitted each whole original source silhouette/anchor before exclusive grid partition. Actual two sloped finite trays, retaining lips, lower fascia and shaped end/rear supports retained, without invented books or upright shelf substitution. Exact native4/448, all whole actual-export front/rear/side views pass independently and in shared atlas. Both224-triangle assemblies have zero duplicates and floorZ0; whole source bounds within1e-5pixel, actual sloped tray top and open recess to rear panel verified. All270 existing offline regressions and full native1621/872277 pass. Narrow end-grain and hidden rear finish remain approximations; in-game two-cell placement/pickup/storage and runtime performance pending.

Full native loading passes 1,621 bindings, zero unresolved, 872,277
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 270 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-wood-bookshelf5-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 6882db2. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-wood-bookshelf5-before-20261117-044537/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved wood-bookshelf5 integration: `dc0f274f116857f0867cf46d7f904ecb39af5d81`.


One light oak glazed two-door bookcase family/two facings passed parent review; builder immediately moved to BlackKick Drum. Parent rebuilt the outer case as one finite closed chamfered ring instead of overlapping beveled panels (27 duplicate triangles removed), recolored the actual inner back face instead of floating a liner, sampled genuine shaded shelf wood and moved observed asymmetric stock forward. All standing books, stacked books/containers and beige object now contact their shelves. Both original alpha silhouettes/anchors fitted; separate doors/glass/pulls and five bays preserved. Original finish textures resized to retain actual source pixel detail without redundant interpolation. Independent native2/3896, all actual-export front/rear/side and alpha-aware views pass; floorZ0, original bounds, zero duplicates, recessed back/shelf rays and positive closed case volume0.0928714 verified. All271 regressions plus full native1621/875909 pass. Fine book covers/counts/carving, glass glare and hidden rear finish remain approximations; runtime placement/pickup/glass sorting and frame times pending.

Full native loading passes 1,621 bindings, zero unresolved, 875,909
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 271 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-wood-bookshelf4-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against dc0f274. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-wood-bookshelf4-before-20261117-045135/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved wood-bookshelf4 integration: `2b05c40b0225894f1bbffd94020355e2d0c6a0ee`.


One stocked luggage rack family/four sprites across S/E two-cell assemblies passed parent review; builder immediately moved to BlackRide Cymbal. Parent rounded actual bag depth, seated all nine bags/cases on wire shelves/trays/top, connected the base frame to caster mounts, corrected overlong wires and redundant rear rails, enforced opaque source finish margins and matched frame/bin brightness. Large backpack gained observed upper pockets, source lower patch, webbing following the actual body/pocket contour and mounted zipper cord; hidden straps/rear bag arrangement remain inferred. Original empty center/tower bins and three upper/two middle/two lower bags plus tower backpack/bottom case preserved. Whole source silhouettes fitted before exclusive partition. Exact native4/11158 and all whole actual-export front/rear/side views pass; source bounds, floorZ0, zero assembly duplicates, closed outward soft bag body, open bins and supported stock verified. Full native1621/886683 and all272 regressions pass;18 atlas pages/119.53125MiB four-mip RGBA static budget. Small cloth wear, bag silhouettes and hidden hardware remain approximations; in-game two-cell placement/pickup/storage and frame times pending.

Full native loading passes 1,621 bindings, zero unresolved, 886,683
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 272 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-backpack-shelves-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 2b05c40. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-backpack-shelves-before-20261117-045849/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved backpack-shelves integration: `833d7c05d000362418ef13fdd9236e333a04cb0a`.


One closed green plank ammunition crate family/four facings passed parent review; builder immediately moved to BlackSnare Drum. Parent softened real raised battens, seated the right-hand recess border, fitted each actual alpha silhouette/anchor and retained real source resolution without unnecessary texture interpolation. Original pale lid stencil, five lid planks, three side plank bands and both finite carry recesses retained; no external hinges/latches/contents invented. Corrected UV cardinality for eight-vertex bevel caps before approval; regression prevents malformed native OBJ UV indices. Exact native4/2160, all actual-export front/rear/side views pass independently and in shared atlas; original bounds/floorZ0, zero duplicates, left/right recessed handhold rays and all face UV counts verified. Full native1621/888803 and all273 offline regressions pass. Fine chipped corners, narrow grain samples and hidden underside remain approximations; runtime stacking/pickup/container behavior and frame times pending.

Full native loading passes 1,621 bindings, zero unresolved, 888,803
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 273 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-military-crate8-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 833d7c0. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-military-crate8-before-20261117-050211/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved military-crate8 integration: `1c3f484f1b9ab278f9e95aba3e37a77ab40489c3`.


One backless teal pedestal stool family/four facings passed parent review; builder immediately moved to Bar Cammy White. Parent restored original cushion wear using planar cap UVs with metal-rim pixels excluded, improved round outlines and fitted all original alpha silhouettes/anchors. Smooth periodic offline metal finish adds restrained highlights without a runtime shader; rejected a faceted reflection trial before approval. Actual closed pad/rim with16 dark oval marks, telescoping collars, shallow pedestal and the single angled T footrest retained; no extra footrest ring/backrest. Exact native4/7536, actual-export front/rear/side views, floorZ0, original bounds, zero duplicates and positive closed pedestal volume verified. Regression protects shared periodic reflection UV continuity. Full native1621/895491 and all274 offline regressions pass. Fine upholstery/rim wear and static metal reflections remain approximations; runtime placement/pickup and frame-time measurements pending.

Full native loading passes 1,621 bindings, zero unresolved, 895,491
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 274 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-bar-stool-geometry-delta.json` verifies all 1,617 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 1c3f484. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-bar-stool-before-20261117-050828/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved bar-stool integration: `577c89fc55ba884eb403bbfd97deaf20ce750c2d`.


One compact guitar amplifier family/two facings passed parent review; builder immediately moved to a different family, then Arcade Machine5 after Kitagawa exclusion. Parent softened the actual head edges, restored observed tiny rear roof nub without inferring a new mechanism, tightened gold control-strip proportions and fitted original alpha bounds. Original white script logos and cleaned gold finish retained with physical controls, inset slanted cloth grille/piping and genuine recessed side grips. Exact native2/1000 and all actual-export front/rear/side views pass; original bounds, localZ0, zero duplicates and both handle/case-wall rays verified; original tabletop flags unchanged and no stand added. Regression protects25mm actual handle recesses. Full native1621/896267 and275 offline regressions pass. Fine knobs/source scripts and hidden rear are approximations; runtime tabletop placement/pickup and frame times pending. The separate Kitagawa family is explicitly blocked as a sexualized depiction of a named minor, unchanged and not counted completed; trackers retain the exclusion while its builder continues other furniture.

Full native loading passes 1,621 bindings, zero unresolved, 896,267
triangles, max 4,912, 18 pages and 119.53 MiB four-mip RGBA.
All 275 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-guitar-amplifier-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 577c89f. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-guitar-amplifier-before-20261117-051345/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved guitar-amplifier integration: `dbe20434df73822709d43b63d410ac4a68e9dc49`.


One black drum throne family/two facings passed parent review; builder immediately moved to Arcade Machine1. Parent restored the original full mottled seat-cap field rather than stretching a small patch, improved the round padded outline and reused smooth shared offline metal finish on chrome legs/stem. Actual three-leg folding tripod, attached braces, rubber feet and height clamp preserved; the original cast shadow is not a solid disc/base, and original physical anchors/scale retained instead of fitting shadow pixels. Exact native2/1204, all actual-export front/rear/side views pass independently and in shared atlas; floorZ0, zero duplicates, positive closed seat volume0.0214838 and true opening between legs verified. Regression prevents a source shadow from filling that floor opening. Full native1621/897047 and all276 offline regressions pass. Fine upholstery wear/chrome and inferred toe orientation remain approximate; in-game placement/pickup and frame times pending.

Full native loading passes 1,621 bindings, zero unresolved, 897,047
triangles, max 4,912, 18 pages and 124.84 MiB four-mip RGBA.
All 276 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-black-drum-stool-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against dbe2043. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-black-drum-stool-before-20261117-051924/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved black-drum-stool integration: `15d63d7b622d01d19a9f686b0138f93eecf04bea`.


One upright black floor tom family/two source poses passed parent review; builder immediately moved to Arcade Machine2. Parent joined the head and shell into one finite closed body, removed redundant membrane underside/perimeter geometry, refined actual hoop/fitting/support metal with shared smooth offline finish and calibrated each head center from original pale-cap pixels instead of fitting the cast floor shadow. Actual pale head, bright upper/lower annular hoops, eight tension-fitting pairs, three mounted splayed support legs/rubber feet and source black shell finish retained. Exact native2/3000 and actual-export front/rear/side views pass independently and in shared atlas; floorZ0, zero duplicates and positive closed head/shell and hoop volumes verified. Regression protects joined body closure. Full native1621/899687 and277 offline regressions pass. Fine drum finish, source-specific toes and hidden underside remain approximate; in-game placement/pickup and measured frame times pending.

Full native loading passes 1,621 bindings, zero unresolved, 899,687
triangles, max 4,912, 18 pages and 124.84 MiB four-mip RGBA.
All 277 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-black-floor-tom-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 15d63d7. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-black-floor-tom-before-20261117-052438/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved black-floor-tom integration: `9fd5acf5ad211df88db1b0af52aa5f814c7239c2`.


One colorful balloon family/two independently source-fitted poses passed parent review; builder immediately moved to Arcade Machine3. Parent sampled original latex colors and added opt-in smooth OBJ vertex normals without increasing triangles. Shared exporter, actual OBJ reader, transforms and assembly renderer preserve optional normals; default hard-edge exports remain byte-identical on representative box/ellipsoid/segment/transform/add fixtures, and all1619 outside-target position/normal streams remain identical in the complete pack. UV-count guard now rejects incomplete face records before malformed OBJ output. Three regressions protect material-boundary hard edges, normal roundtrip/rotation/assembly and UV cardinality; model skill updated/validated. Both poses retain eleven closed ovoids (2yellow/blue/red/purple plus white/green/orange), actual necks, eleven continuously connected three-segment strings and common tie. Exact native2/9296, all actual-export front/rear/side views, floor/localZ0, zero duplicates, positive closed balloon/neck volume and33 connected segments per pose verified. Full native1621/907975 and280 offline regressions pass. Hidden depths/contact deformation and source gloss remain inferred; actual tabletop placement/pickup and runtime frame times pending.

Full native loading passes 1,621 bindings, zero unresolved, 907,975
triangles, max 4,912, 18 pages and 124.84 MiB four-mip RGBA.
All 280 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-colorful-balloon1-geometry-delta.json` verifies all 1,619 outside-target
vertex/normal streams and original source properties/hashes/catalogue/exclusions
unchanged against 9fd5acf. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-colorful-balloon1-before-20261117-053617/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved colorful-balloon1 integration: `5c6880502e8164219bc8ec75ff19bb58b0d81044`.


One paired hi-hat family/two facings passed parent review; builder immediately moved to Arcade Machine4. Parent connected previously detached footboard/rails to the actual fulcrum/heel, removed fallback source mirroring and alpha-edge contamination, cropped unused source margins with an exact UV remap, smoothed finite cymbal shells and refined metal finish. Original printed cymbal art, paired closed thin shells/bells, clutch, stem and tripod/braces preserved. Exact native2/3592 and all actual-export front/rear/side views pass; floorZ0, no duplicates, positive closed paired-shell volume and footboard at the fulcrum verified. Pedal regression detects the original gap. Explicit generation exclusion now omits Kitagawa36..39, their four OBJ files/bindings and associated unused atlas art; these variants remain blocked, not completed, in the original1621-variant ledger. Regression restricts the exclusion to exactly those source-owner/IDs. Full native1617/909447 and282 regressions pass. Delta confirms1615 remaining outside-family geometry streams and source metadata unchanged, with only the four explicit scope exclusions added. Additional fresh SHA rollback for that scope correction: .runtime/model-quality/raccoon-kitagawa-exclusion-before-20261117-054904/ (1672 files/seven configs). Native binding total is1617 after the exclusion; no live/source/save changes. Fine pedal mechanics, hidden plate finish and static reflections remain approximate; actual placement/pickup and runtime performance pending.

Full native loading passes 1,617 bindings, zero unresolved, 909,447
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 282 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-black-hi-hat-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 5c68805. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-black-hi-hat-before-20261117-054206/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved black-hi-hat integration: `78ea5b44d5ca8a0bad07b7ff18c0075c6b0d0481`.


One bronze ride cymbal family/two facings passed parent review; builder immediately moved to Industrial Plank. Parent corrected source plate tilt to9/5 degrees on two axes, calibrated each original bronze-plate center without fitting cast shadows, preserved original maker mark at genuine source resolution96square and removed nearest-color spreading through transparent margins. Actual finite formed bell/top/underside/rim use opt-in smooth normals; shared offline metal refines stand hardware. Parent added the missing tilted stud connecting the stand to the bell/felt/wingnut (the draft had a gap). Original diagonal boom/counterweight, adjustable collars, braced tripod and rubber sleeves retained. Exact native2/3440, actual-export front/rear/side views, floorZ0, zero duplicates, positive closed cymbal-shell volume and stud cross-section contact verified. Regression protects that mount. Full native1617/912607 and283 offline regressions pass. Fine knurling, static shine and hidden finish are approximate; runtime placement/pickup and frame times pending. Existing four-variant Kitagawa exclusion remains enforced and unchanged.

Full native loading passes 1,617 bindings, zero unresolved, 912,607
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 283 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-black-ride-cymbal-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 78ea5b4. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-black-ride-cymbal-before-20261117-055459/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved black-ride-cymbal integration: `0ff62717c10215b7b2d4e0cf6e533b1452cc135a`.


One black kick-drum family/two facings passed parent review; builder immediately moved to Industrial Cement. Actual source assembly contains a bass drum plus two mounted rack toms; no absent pedal invented. Parent tilted the bass drum5 degrees and refined lug phase so its real rear hoop and both front spur feet share Z0, seated the lower trim and refined tom/head angles. Original crown-like head motif remains on its actual head plane; source-resolution texture replaces excess interpolation. Parent replaced tiny pale head-ring toruses with printed surface annuli and improved the main circular outline, removing unnecessary triangles. Smooth shell and shared metal finish preserve actual cylindrical volume and mounted fittings. Exact native2/7804, all actual-export front/rear/side views, floorZ0, zero duplicates, three positive closed drum volumes and rear-hoop/spur ground contact verified. Regression protects that support. Full native1617/919819 and284 offline regressions pass. Fine head motif, clamp/rod phases and hidden rear finish remain approximations; in-game placement/pickup and frame-time measurements pending. Existing four-variant exclusion unchanged.

Full native loading passes 1,617 bindings, zero unresolved, 919,819
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 284 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-black-kick-drum-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 0ff6271. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-black-kick-drum-before-20261117-060848/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved black-kick-drum integration: `601ee226037474f2f4d3236634d6bef86a6dcad9`.


One snare/cymbal family/two facings passed parent review; builder immediately moved to Industrial ConcreteCasing. Parent joined the snare shell and heads into one closed body, seated its lever, refined the curved bronze source finish and original maker ink while masking foreground clutch pixels, and retained two physical grounded tripods and boom counterweight. Smoothed finite shell and metal surfaces use source-resolution textures. Exact native2/7408, actual-export front/rear/side views, positive closed snare volume0.0271493373 and cymbal volume0.0025785030, six ground contacts, floorZ0 and zero duplicates pass. Shared native1617/926867 and285 offline regressions pass; all1615 outside-target vertex/normal streams and source metadata unchanged. Four excluded variants remain excluded. Fine fittings and hidden finish inferred; in-game placement/pickup, lighting and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 926,867
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 285 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-black-snare-drum-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 601ee22. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-black-snare-drum-before-20261117-062430/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved black-snare-drum integration: `68a91d909511a3e15d03ba43bacb3e3d0cf21d42`.


One Industrial ConcreteCasing family/one sprite passed parent review; builder immediately moved to Industrial WoodCore. Actual object is an open precast concrete ring with beveled rim and four embedded rusty U-shaped lifting eyes. Parent replaced repeated finish bands with clean original-source cylindrical paint fields, removed baked lighting gradients while retaining aggregate, added planar annular UVs and reduced64 to40 smooth sides. Exact native1/1200 and actual-export front/rear/side views pass. Export probe verifies unobstructed center bore, paired closed edges,40 outward outer walls/40 inward inner walls and floorZ0. Shared native1617/927939 and285 regressions pass; all1616 outside-target vertex/normal streams and original source metadata unchanged. Four excluded variants remain excluded. Bore depth, wall thickness and hidden finish inferred; runtime pickup/placement and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 927,939
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 285 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-industrial-concrete-casing-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against 68a91d9. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-industrial-concrete-casing-before-20261117-063936/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved industrial-concrete-casing integration: `1a149530393f19255059f11a76e26c6a3c7c9591`.


One ArcadeMachine5 family/two facings passed parent finishing; builder immediately moved to Industrial Casing. Parent rebuilt closed sloping gun housings/rails/pivot grips/hoses, rounded the cabinet and wrapped original flame/robot graphics onto its real curved facets. Physical skull jaw/teeth/eyes/shoulders and original source head paint replace the coarse crest, with source-resolution screen/marquee graphics and added screen braces/speakers/feet. Foot below floor was corrected; smooth normals applied after all shape fitting so actual exports retain them. Exact native2/7858, actual-export front/rear/side both facings, positive closed gun0.024091525/base0.359125838 volumes, floorZ0 and zero duplicates pass. Two regressions protect gun/base closure. Full native1617/935629 and287 offline regressions pass;1615 outside-target vertex/normal streams and source metadata unchanged. Four excluded variants unchanged. Fine mechanical anatomy, cabinet trim and hidden rear remain approximations; runtime placement/pickup/camera/lighting and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 935,629
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 287 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-arcade-machine5-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against e992eb5. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-arcade-machine5-before-20261117-064644/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved arcade-machine5 integration: `4671d16b0a8962e17edf3f02dc234f6205d5937d`.


One Industrial Plank family/four sprites passed parent finishing; builder immediately moved to Sculpture Knight2. Source shows broad rough timber planks stacked without an extra frame, with hammer/screwdriver and a gray hardware block at one end. Parent revised broad board widths, sampled original clean full-length grain and real end grain without photographed seams or tools, reduced excess texture interpolation, and fit each whole facing to the original source anchor before exclusive two-cell partition. Actual source E90 tool placement preserved. Exact native4/1992, both complete actual-export front/rear/side views, positive closed bevel-board volume0.016780236, floorZ0, zero assembly duplicates and tool end in the correct positive-axis cell pass. Full native1617/937189 and287 regressions pass;1613 outside-target vertex/normal streams and source metadata unchanged. Four excluded variants unchanged. Hidden board count/irregularities and gray block function inferred; in-game cell seams, pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 937,189
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 287 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-industrial-plank-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 4671d16. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-industrial-plank-before-20261117-065156/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved industrial-plank integration: `4a943311541874169b4792415e6bf687324bde7a`.


One Industrial Cement family/four sprites passed parent finishing; builder immediately moved to Sculpture People1. E90 whole assembly preserves original cell placement and Cement container properties. Parent fit original whole source silhouettes, alternated sack orientation, replaced stretched photographed side pixels with source-sampled blue/cream wrapper fields and real side ink on their actual facets, reduced oversampled print textures and restored original chipped pallet edge paint. Rounded sacks are closed volumes with no floating labels. Smooth normals are transformed through final fitting and barycentrically preserved across exclusive cell partitions. Exact native4/3472, all whole actual-export front/rear/side views, closed positive sack volume0.02107646, floorZ0/zero duplicates, partition area error<4e-7,3744 unit normals per assembly and two clear fork-axis rays pass. New regression protects interpolated seam normals. Full native1617/939509 and288 regressions pass;1613 outside-target vertex/normal streams and source metadata unchanged. Four excluded variants unchanged. Hidden course/count details, paper crumpling and lower supports inferred; runtime placement/container/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 939,509
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 288 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-industrial-cement-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 4a94331. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-industrial-cement-before-20261117-065910/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved industrial-cement integration: `9a14b1146827c75ec4151cccddd2ef9449e61fa2`.


One Industrial WoodCore family/one sprite passed parent finishing; builder immediately moved to Sculpture People2. Actual reference is an empty wooden cable spool, with crossed planked flanges, separate barrel staves, metal-lined axle opening and four upper fasteners. Parent aligned four seam cuts with original plank boundaries, removed artificial sampled seam-retouch bands, reduced48 to32 circumference and24 collar sides, reduced cap paint192 to96 pixels and projected original curved stave grain with baked shading reduced. Photographed fittings are removed from underlying wood and supplied by actual hardware. Exact native1/3088 versus draft4224, actual-export front/rear/side, clear vertical axle ray, every geometric edge paired and floorZ0 pass. Full native1617/942433 and288 regressions pass;1616 outside-target vertex/normal streams/source metadata unchanged. Four excluded variants unchanged. Barrel underside, hidden interior and fine wear inferred; runtime placement/stacking/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 942,433
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 288 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-industrial-wood-core-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against 9a14b11. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-industrial-wood-core-before-20261117-070338/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved industrial-wood-core integration: `878afff8cc0c796ed1f211fe1c86f6bb8d0a9a52`.


One Industrial Casing family/four sprites passed parent finishing; builder immediately moved to Wooden Tool table. Three actual hollow socket pipes, two below and one above, are built once and exclusively divided between source length cells; original E90 end layout and properties preserved. Parent refined24-sided circular outlines, used uniform whole-source fit with dark floor shadow excluded, projected original weathered outer concrete onto the actual cylindrical profile and added recessed inner/socket depth shading. Cross-sections remain circular in object space. Exact native4/4032, both whole actual-export front/rear/side views, three closed positive pipe volumes0.0874321, three clear through-axis rays per facing, floorZ0/zero duplicates and3456unit vertex normals per facing pass. Regression protects open bores and closed outward walls for both socket directions. Full native1617/945953 and289 regressions pass;1613 outside-target vertex/normal streams and source metadata unchanged. Four excluded variants unchanged. Hidden far sockets, fine chipped wear and support slopes inferred; runtime cell seams/placement/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 945,953
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 289 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-industrial-casing-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 878afff. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-industrial-casing-before-20261117-070855/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved industrial-casing integration: `cb09066fef408b5ee05374bcc7d966dad333824f`.


One ArcadeMachine3 family/four sprites passed parent finishing; builder immediately moved to Bar Table1. Original SILENT SCOPE X graphics remain on the actual concave cabinet and separate rifle pedestal. Parent refined chamfered pedestal/connected red rails, scoped controller casting with physical lens/muzzle, attached support rails and thin warning-edge paint instead of raised checkerboard strips. Both original facings now supply the observed opposite-side cabinet and pedestal illustrations; genuinely unseen rear remains plain. Unused art margins cropped with stable UV remapping and source pixels intact. Exact native4/1784, both actual-export whole front/rear/side views, closed concave cabinet volume1.382125, floorZ0/zero duplicates, partition area error<1e-7 and cold/warm cache/source integrity pass. Regression protects cached crop UVs/both livery sources. Modeling skill updated to recover known sides from other facings, validated. Full native1617/947401 and290 regressions pass;1613 outside-target vertex/normal streams and source metadata unchanged. Four excluded variants unchanged. Fine receiver/cast hardware and unseen rear inferred; runtime assembly/placement/pickup/camera and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 947,401
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 290 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-arcade-machine3-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against cb09066. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-arcade-machine3-before-20261117-071621/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved arcade-machine3 integration: `d883fa13fd60b693136b4138e6bded32897406d4`.


One ArcadeMachine2 family/four sprites passed parent finishing; builder immediately moved to Bar Table2. Two-cell military flight simulator retains original monitor/marquee scenes, shark arch, star/stripe livery and real open entry. Parent aligned arch/lower-wall interfaces, refined20-sided curved forms, added sloping seat back/yoke grips/chassis fittings and source-resolution seat badge, recovered both observed livery sides and corrected source monitor-occlusion rays to avoid stamping foreground screens on underlying metal. Exact native4/2192, both whole actual-export front/rear/side views, floorZ0/zero duplicates, partition area error<1e-7, cold/warm mesh/source integrity and entry ray reaching actual inner back .71m beyond mouth pass. Two regressions protect entry and known opposite-side art. Full native1617/949257 and292 regressions pass;1613 outside-target vertex/normal streams/source metadata unchanged. Four excluded variants unchanged. Small rivets/dials and truly unobserved rear details remain approximations; runtime placement/seating/pickup/camera and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 949,257
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 292 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-arcade-machine2-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against d883fa1. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-arcade-machine2-before-20261117-072500/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved arcade-machine2 integration: `97122e871c4d8ccc8c5be2865b9f05f7d40a60cc`.


One ArcadeMachine4 family/four sprites passed parent finishing; builder immediately moved to Bar Speaker Cabinet. Parent corrected the simulator diagonal source anchor/body height while preserving a truly round rear tire, grounded tire treads and cabinet, aligned axle attachment, replaced oversized full floor slab with source-metal side footboards, built fuller faired body/molded tank and original fuel-cap graphic/finite fitting. Both observed body and cabinet livery sides remain on real surfaces. Cutout marquee has matching masked rear; small photo fields are cropped/source-resolution. Each original cell owns its complete cabinet or simulator component including overhangs, avoiding sliced tank/cabinet mismatch; all faces have one owner. Parent corrected inward cabinet/fairing edge faces detected by closure/winding probes. Exact native4/5104, every actual-export whole front/rear/side, positive closed cabinet0.940764/tire0.03494057 volumes, both components floorZ0/zero duplicates/cold-warm/source integrity pass. Two regressions protect outward cabinet and circular grounded tread. Full native1617/954025 and294 regressions pass;1613 outside-target vertex/normal streams/source metadata unchanged. Four excluded variants unchanged. Fine fairing casting, hidden engine/supports and tire tread detail inferred; runtime placement/pickup/camera and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 954,025
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 294 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-arcade-machine4-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 97122e8. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-arcade-machine4-before-20261117-074458/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved arcade-machine4 integration: `4a7ac3b41565e5c679c28be9846c69f9eccf4e62`.


One BarTable1 family/four sprites passed parent finishing; builder immediately moved to KFC Chair. Oval low teal table retains open angular metal base, actual newspaper/magazine and folded red-white tabletop tent. Original S/E content layouts and observed tent faces preserved. Parent recovered each full source teal finish with printed items explicitly masked out before hidden-field continuation, removing photo/edge contamination and retaining genuine broad reflections. Printed textures reduced to source resolution, E paper crop corrected to stay within opaque original art, and magazine/newspaper/tent seated on real surface. Exact native4/932, every actual-export whole front/rear/side, positive closed top0.0517861/tent0.00076375/paper volumes, floorZ0/zero duplicates, content contactZ0.53 and cold/warm/source integrity pass. Full native1617/954813 and294 regressions pass;1613 outside-target vertex/normal streams/source metadata unchanged. Four excluded variants unchanged. Base topology, hidden tabletop under papers and fine metal wear inferred; runtime placement/pickup/surface behavior and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 954,813
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 294 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-bar-table1-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 4a7ac3b. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-bar-table1-before-20261117-075351/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved bar-table1 integration: `5b6df80a0c651f05ed498b3e33ca1599f9ac85e1`.


One BarTable2 family/four sprites passed independent parent review; builder immediately moved to KFC Table1. Actual thin rounded rectangular low table has two slim square posts and transverse flat ground plates. Both original distressed white/black and red handprint-like top layouts retained independently, with source-derived slab bounds/anchors and dark edge finish. Parent reduced oversampled top fields to128x80 and required both complete original facings. Exact native4/632 and all actual-export whole front/rear/side views pass. Both reassembled exports are closed outward positive volumes0.06850323, with floorZ0/zero duplicates, clear horizontal under-table ray and cold/warm/source integrity. Full native1617/955301 and294 regressions pass;1613 outside-target vertex/normal streams/source metadata unchanged. Four excluded variants unchanged. Height/metal scuffs/precise pedestal positions inferred from sprites; runtime placement/pickup/surface behavior and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 955,301
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 294 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-bar-table2-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 5b6df80. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-bar-table2-before-20261117-075822/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved bar-table2 integration: `6e5cb1cc8eb461d2a3c4a968b36bb0e9d6dc5140`.


One Wooden Tool Table family/four sprites passed parent finishing; builder immediately moved to KFC Table2. Full two-bay timber bench retains pegboard/hanging and loose tools, red wheeled seven-drawer chest, open blue shelf, real jaw-gap vise/spindle, tape roll and mounted twin-tube work light. Parent fit whole source proportions/anchors while keeping casters circular, sampled full original top-plank and separate vertical-post grain, brightened source pegboard/tube finish and removed the tape rolls internal sector caps by rebuilding one closed annulus. Exact native4/4200, both actual-export whole front/rear/side views, positive closed tape volume0.000252, clear tape bore to tabletop and vise gap to lower body, open right bay, floorZ0/no duplicates, circular caster dimensions and cold/warm/source integrity pass. New regression protects closed outward tape roll with no internal caps. Full native1617/959357 and295 regressions pass;1613 outside-target vertex/normal streams/source metadata unchanged. Four excluded variants unchanged. Fine tools/pegboard wear, rear drawer finish and hidden support details inferred; runtime placement/container/bench surface/pickup/lighting and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 959,357
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 295 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-wooden-tool-table-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 6e5cb1c. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-wooden-tool-table-before-20261117-081704/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved wooden-tool-table integration: `aa2932f17b0b9b4af0aa1bb02c1b7d46b7c8a0f5`.


One Arcade Machine1 family/eight sprites passed parent finishing; builder immediately moved to Luxury TV Cabinet. Twin seated driving cabinet retains both stepped molded monitor pods, concave ribbed seat backs, source screen/header/notice artwork, pedal stations, speakers and miniature figures. Parent restored source yellow/orange finishes, closed shaped monitor/seat shells, mounted speaker cones, connected steering shafts through the console and into hubs, seated pedals and added service/coin hardware and figure limbs. Exact native8/6544 and actual exported whole front/rear/side both facings pass. Closed monitor pod volume0.1218315 and seat back0.029068, both steering columns penetrate console0.007956m and overlap hubs0.010m; source origins, floor0, no duplicate faces, cold/warm and source integrity pass. The original painted two-dimensional cell cuts differ from physical three-dimensional cell slices: original origins and exclusive surface ownership are preserved, with complete whole assemblies checked. Source-depth feature matching is approximate. Full native1617/965229 and296 regressions pass;1609 outside-target vertex/normal streams/source metadata unchanged, including four exclusions. Fine screen art, figurine anatomy and hidden service hardware simplified/inferred. Runtime seating, placement, pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 965,229
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 296 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-arcade-machine1-geometry-delta.json` verifies all 1,609 outside-target
vertex/normal streams and source metadata against aa2932f. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-arcade-machine1-before-20261117-083804/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved arcade-machine1 integration: `21fd39a2dfe7e7a8cd794c6e9987bbbd61a10001`.


One KFC Chair family/four original facings passed parent finishing; builder immediately moved to Luxury Desk Lamp Holder. Real cream molded wraparound shell, orange upholstered cushion, seat pan, swivel post and four-spoke caster base. Parent reshaped source back/arm height, recovered cream edge and original inner/outer/orange finishes at source resolution, replaced point-contact rounded cushion underside with closed flat supported base at panZ0.393 and translated facing anchors without distorting round components. Exact native4/5840 and all four actual exported front/rear/side rows pass. Positive closed shell0.0030745/cushion0.0067797, ray-confirmed supported underside, floor0/no duplicates and cold/warm/source integrity pass. New regression protects closed flat cushion underside. Full native1617/971053 and297 regressions pass;1613 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Hidden pan/caster hardware and fine upholstery wear inferred. Runtime seating, pickup/placement and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 971,053
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-kfc-chair-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 21fd39a. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-kfc-chair-before-20261117-085128/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved kfc-chair integration: `f0cf4a8cce38a7412aa26299a68b88646572a9cc`.


One KFC Table2 family/two source cells passed parent finishing; builder immediately moved to Luxury Table Lamp1. Original FacingS cells assemble one empty rectangular continuous wood-grain top above one square post and one beveled rectangular steel plate. Parent retained source grain projection, rejected translucent finish margins, removed base texture oversampling and required complete source data. Exact native2/120 and actual whole source/before/front/rear/side pass. All four component solids have positive paired outward volumes; actual exclusive partition loses zero surface area, has no duplicates, floor0 and clear under-table path. Cold/warm/source integrity pass. Full native1617/971165 and297 regressions pass;1615 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Small repeated base finish, underside and bevel inferred. Runtime two-cell placement/surface/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 971,165
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-kfc-table2-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against f0cf4a8. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-kfc-table2-before-20261117-085420/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved kfc-table2 integration: `f896a4bddb2d7ca135de282cfe7d9864f19b2c66`.


One KFC Table1 family/four source cells passed parent finishing; builder immediately moved to Luxury Tea Table1. Two empty rectangular pale timber dining-table orientations retain each original grain layout and four real tapered/splayed square wooden legs under a finite thin top. Parent required all original sources and removed invented leg-finish fallback. Exact native4/136, both actual exported whole front/rear/side rows and all original source cells pass. Closed outward leg volume0.00175526, both assemblies68 triangles/no duplicates/floor0/open under-table centre, cold/warm/source integrity pass. Full native1617/971285 and297 regressions pass;1613 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Fine cut-edge finish, underside and exact splay inferred from limited original perspectives. Runtime two-cell placement/surface/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 971,285
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-kfc-table1-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against f896a4b. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-kfc-table1-before-20261117-085804/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved kfc-table1 integration: `0c7e4f6645d04f636703ae67c944a103faf17003`.


One Bar Speaker Cabinet family/two facings passed parent finishing; builder immediately moved to Black Piano. Tall dual-woofer cabinet retains actual open baffles, recessed horn and structural carry pockets beside a separate small single-woofer cabinet. Parent recovered original top and both observed worn side fields, removed original handle ink where real pockets replace it, continued finish behind occlusion, reduced driver32 to24 sectors and source image oversampling, and shifted E small cabinet behind the tall one to match its narrower original grouping. Exact native2/7816 and both actual exported front/rear/side rows pass. Driver shells have paired outward edges/positive combined volume0.0250896; real side-pocket depth0.027m and horn depth0.083m, no duplicate actual faces/floor0 and cold/warm/source integrity pass. Full native1617/978877 and297 regressions pass;1615 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Original photo lighting, small box reused cone finish, precise relative pose and hidden cabinet details remain approximations. Runtime placement/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 978,877
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-bar-speaker-cabinet-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 0c7e4f6. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-bar-speaker-cabinet-before-20261117-090121/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved bar-speaker-cabinet integration: `90b199287d57b02f9dd195f689da14c5d91719f3`.


One Luxury Desk Lamp Holder family/two facings passed parent finishing; despite the source label this is a tall hexagonal two-tier side table and standing gold/black triangle-art picture frame. Builder immediately moved to Piano Chair1. Parent brightened original cream frame finish, widened shelf rims and reduced source/art texture oversampling. Six finite legs support two real dark hexagonal shelves; the tilted frame retains original art and a finite standing easel. Exact native2/328 and both actual exported front/rear/side views pass. Closed outward upper/lower shelf volumes0.021894/0.025543 and frame/easel0.002949, clear storage bay, all feet floor0/no duplicates and cold/warm/source integrity pass. Full native1617/978805 and297 regressions pass;1615 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Hidden frame rear/easel, precise trim reflectance and shelf undersides inferred. Runtime placement/surface/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 978,805
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-desk-lamp-holder-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 90b1992. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-desk-lamp-holder-before-20261117-090409/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-desk-lamp-holder integration: `ec8f320c49209210cd2c9b20bc7b964640d8c88b`.


One Luxury Table Lamp1 family/two facings passed parent finishing; builder immediately moved to Luxury Floor Lamp1. Original ivory cylindrical drum shade replaces generic tapered lamp; real closed inner/outer wall and rims, twelve rods around supported central stem/collars, turned round foot, three radial shade supports and thin inset pale diffuser. Parent restored original drum height, changed one unsupported crossbar to three radial supports, kept source-resolution finishes and corrected metal crop to reject translucent pixels. Exact native2/2328 and both actual exported front/rear/side views pass. Closed outward shade/base volumes0.0117113/0.00239592; ray confirms inset diffuserZ1.241, floor0/no duplicates and cold/warm/source integrity pass. Full native1617/980901 and297 regressions pass;1615 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Diffuser/radial supports and rod-versus-fluted-solid interpretation inferred. Original tabletop/light properties unchanged; no runtime code. Runtime placement/surface/pickup/light appearance and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 980,901
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-table-lamp1-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against ec8f320. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-table-lamp1-before-20261117-090716/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-table-lamp1 integration: `ba270f543c6234cdf14b55549239ad12ed6f8db1`.


One Luxury Tea Table1 family/three standalone original variants passed parent finishing; builder immediately moved to Medical Shelves2. Three distinct observed tables: thin circular marble cap on crossed black wire frames; blue-gray inset top with pale thick rim and crossed pale wire frames; blue-gray inset top on real64-flute cylindrical drum. Parent removed dark rim/shadow contamination from original cap sampling and retained actual cap colors. Exact native3/2292 and all three actual exported front/rear/side rows pass. Closed outward disc/rim/drum volumes0.0156631/0.0108063/0.386596, real open wire-frame bays, floor0/no duplicates and cold/warm/source integrity pass. Full native1617/983013 and297 regressions pass;1614 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Fine marble antialiasing, blue rim/reflection samples, hidden undersides and exact wire anchors inferred. Runtime surface/placement/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 983,013
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-tea-table1-geometry-delta.json` verifies all 1,614 outside-target
vertex/normal streams and source metadata against ba270f5. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-tea-table1-before-20261117-091259/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-tea-table1 integration: `08bdbcd6d6fbefe86303c300861e990807489af8`.


One Luxury TV Cabinet family/six original cells passed parent finishing; builder immediately moved to Luxury Couch1. Actual object is a three-cell rounded ivory four-door credenza with gray top/brown edge, two long pulls and four short black/gold feet, retaining its vase/coral bouquet, tiny blue ornament, round clock and leaning bridge photograph. Parent brightened source ivory paint/coral flowers, reduced top/photo/clock finish oversampling and required all original source cells. Both known exterior ends remain ivory. Exact native6/8132 and both actual exported whole front/rear/side rows pass. Positive closed rounded-case volume0.875528/rose0.00035838, exclusive three-cell partition surface area error1.46e-7, no duplicates/floor0 and cold/warm/source integrity pass. Full native1617/991073 and297 regressions pass;1611 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Fine petal arrangement/hidden cabinet rear/frame support, blue ornament identity and precise reflectance inferred. Runtime three-cell placement/storage/surface/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 991,073
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-tv-cabinet-geometry-delta.json` verifies all 1,611 outside-target
vertex/normal streams and source metadata against 08bdbcd. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-tv-cabinet-before-20261117-092001/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-tv-cabinet integration: `12425f76c2fb9093b01b7a74f2a20facab81806c`.


One Piano Chair1 family/two facings passed parent finishing; actual source is a low piano bench. Builder immediately moved to Oxygen Tube. Rounded burgundy cushion has real depressed tuft surface and12 physically inset buttons, white painted apron/four turned legs and supported short-end silver adjustment wheel. Parent brightened original painted frame/legs, reduced source tuft/side oversampling, required both original source views and retained E90 so the wheel changes observed sides correctly. Exact native2/3412 and both actual exported front/rear/side rows pass. Closed outward cushion/buttons volume0.0273790/turned leg0.000405963, all12 buttons ray-confirmed seated on actual cushion, no duplicates/floor0/cold-warm/source integrity pass. Full native1617/994365 and297 regressions pass;1615 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Fine carved leg ornament, exact button relief and hidden underside/adjuster details inferred. Runtime seating/placement/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 994,365
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-piano-chair1-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 12425f7. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-piano-chair1-before-20261117-092711/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved piano-chair1 integration: `8d13623558be9d4ec076db948ac4cf68c356b7bf`.


One Luxury Floor Lamp1 family/one sprite passed parent finishing; builder immediately moved to Tool Box. Actual source is an ornate brass candelabrum with14 visible pale tips, interpreted as8 outer lower and6 inner raised lights. Real curved closed arms attach to the turned main stem, each supports a finite cup/candle sleeve/ivory tip; elaborate finite turned pedestal reaches floor0. Parent removed exaggerated repeated source-metal bands with per-channel contrast normalization preserving original gold hue. Exact native1/4544 and actual exported source/before/front/rear/side pass. Closed outward swept-arm volume0.000190825, no duplicate actual triangles/floor0 and cold/warm/source integrity pass. Full native1617/998361 and297 regressions pass;1616 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Exact tier routing/filigree and physical ivory tips inferred from softly translucent source glow; no runtime light code added and original light properties unchanged. Runtime placement/pickup/light appearance and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 998,361
triangles, max 4,912, 18 pages and 123.52 MiB four-mip RGBA.
All 297 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-luxury-floor-lamp1-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against 8d13623. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-luxury-floor-lamp1-before-20261117-093414/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved luxury-floor-lamp1 integration: `dfa72e2dadf565fa554253b24f5517188c15c576`.


One Sculpture Knight2 family/two facings passed parent finishing; builder immediately moved to Medical Shelves3. Rearing horse and adult cavalry rider retain original wide hat, pleated sleeves, saber/reins, saddle/stirrups, grounded hind hooves and stepped round plinth. Parent replaced the invented shield with observed puffed sleeves, joined the main anatomical figure into one closed connected1950-triangle body from own procedural geometry, retained explicit finer fittings, corrected pale stone and per-facing plinth finish, and fitted figure pose against fixed-scale S/E silhouettes while preserving circular base. Own compressed body asset has source-geometry hash guard and provenance; no external mesh or new runtime dependency. Source wear retains only restrained fine detail on an opaque stone field; original alpha masks remain separate. Parent fixed out-of-range fallback UVs and added independent per-material UV validation before atlas packing. Exact native2/9876 and both actual exported whole front/rear/side views pass. Closed main-body volume0.3563364 before calibrated0.92 height scale/0.3278294 after, plinth diameters0.86 each axis, no duplicate actual triangles/floor0/cold-warm/source integrity pass. New regressions protect closed connected reduced anatomy, opaque wear with unchanged source mask and rejection of unsafe local UVs. Full native1617/1006837,max4938 and301 regressions pass;1615 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Facial likeness, fine garment carving, precise pose/foreleg anatomy and unseen sculptural detail remain bounded approximations; silhouette overlays are evidence of fit rather than exact photographic reconstruction. Runtime placement/pickup/lighting and measured frame times pending. Model skill updated with fixed-scale overlay and local-UV lessons; skill validator passes.

Full native loading passes 1,617 bindings, zero unresolved, 1,006,837
triangles, max 4,938, 18 pages and 123.52 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-sculpture-knight2-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against dfa72e2. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-sculpture-knight2-before-20261117-094241/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved sculpture-knight2 integration: `c54661480fe1a6146e3aeabe99fbce52536a2950`.


One Tool Box family/two facings passed builder self-refinement and parent final review. Builder corrected measured lid position, replaced generic tools with finite original metal contours, traced real tray tools and three actual pockets, and refined hardware/both observed wood sides. Parent independently checked both actual front/rear/side views, native loading,60 positive closed components/facing and real tray/plier-jaw openings; geometry needed no parent rebuild. Parent finishing composited eight cutout-painted faces over matching opaque wood and cropped unused source fields with remapped UVs. Builder immediately moved to Tool Shelves before shared integration. Exact native2/4624, no duplicate/degenerate/uncancelled faces, floor0, local UV/cold-warm/source integrity and three empty-well/jaw-gap rays toZ0.456 below rim0.505 pass. Full native1617/1011437,max4938 and301 regressions pass;1615 outside-target vertex/normal streams/source metadata and four exclusions unchanged. Tiny tool identities/source-density stepped contours, unseen rear lid/lower contents and subpixel filigree remain inferred or simplified. Runtime container/placement/pickup and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 1,011,437
triangles, max 4,938, 18 pages and 128.83 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-tool-box-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against c546614. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-tool-box-before-20261117-102234/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved tool-box integration: `7a418236bfb67be83f38f98b56dbe07c49dcfdc7`.


Three individually self-refined families/eight sprites passed independent parent review. Tool Shelves recovered rustic timber boards, open shelf bays, rear posts, low two-knob drawer cabinet and both observed wood finishes; native2/544,10 positive closed components/facing, real opening/thickness/recess probes and opaque finish/source/cold-warm checks pass. Luxury Couch1 is a backless cognac six-channel ottoman with pale sole: exact4/2872, closed whole body and sole, fixed-scale S/E IoU.9677/.9760,14 shared cut vertices with identical normals and exclusive cell ownership. These needed no parent shape/finish fixes. Medical Shelves2 recovered five blue/white drawers, three canisters, two open bins, opposite wire basket, five hooks, guards and four rounded fork casters. Parent restored the observed blank white panel over the basket plus a small inferred mounting clip. Final exact2/9040,170 positive closed parts, real bin/basket/hook rays and four floor contacts pass. Each builder immediately received a different family after individual approval, before shared integration. Parent inspected every serialized front/rear/side and whole-assembly view. All301 regressions, Ruff and full native1617/1023365 pass;1609 outside-target vertex/normal streams, all original properties/source metadata and exclusions unchanged. Hidden undersides/interiors/fasteners and subpixel source detail remain inferred; in-game placement/container/seating/lighting and measured frame times remain pending.

Full native loading passes 1,617 bindings, zero unresolved, 1,023,365
triangles, max 4,938, 18 pages and 128.83 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-shelves-ottoman-cart-geometry-delta.json` verifies all 1,609 outside-target
vertex/normal streams and source metadata against 7a41823. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-shelves-ottoman-cart-before-20261117-104702/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-shelves-ottoman-cart integration: `58a3dc30edf1d08ce10638ce3fe483fcdaf101c3`.


Three self-refined families/six sprites passed independent parent review. People1 is a grounded pale hooded robed sculpture with bowed gaunt face, one front hood recess, real drapery, feet and thin held object; native2/7968 and36 closed positive components/facing. Builder iterated11 times to fixed-scale S/E silhouette overlap.9005/.9094. Parent restricted projected finish on unseen rear facets and smoothed continuous stone across paint boundaries; actual views and hood orientation/localUV/opaque finish/source/cold-warm checks pass. Medical Shelves3 is an olive workstation with recessed tray, genuine open bay, two real concave basins, bottles/vials and both physical glass sides/labels; shared physical contents explain occlusion and painted reflections. Native2/5376, closed outward vessels/rim, actual basin/front-bay/tray ray probes,115-alpha intentional glass and otherwise opaque paints, original metadata/repeatability pass. Oxygen Tube is a marked green/black cylinder on grounded two-wheel trolley with circular-section handle, toe cage and regulator. Original E is a near-mirrored art pose with distinct regulator, preserved without assuming270. Native2/6608, closed positive cylinder/handles/dished wheels, exact printed-facet contact/localUV/source/cache pass. Medical and oxygen needed no parent geometry/finish changes. Every released builder immediately received another family before integration. Parent inspected every serialized front/rear/side. Unseen sculpture carving and concealed mounts/valve internals remain inferred; tiny original labels/baked lighting and reflections constrain matching. Runtime placement/pickup/containers/glass lighting and measured frame times remain pending.

Full native loading passes 1,617 bindings, zero unresolved, 1,042,013
triangles, max 4,938, 18 pages and 134.14 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-sculpture-medical-oxygen-geometry-delta.json` verifies all 1,611 outside-target
vertex/normal streams and source metadata against 58a3dc3. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-sculpture-medical-oxygen-before-20261117-105659/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-sculpture-medical-oxygen integration: `0ff3d03f5322b3c1c93b6864efeff8999a9441bc`.


Two independently self-refined families/four sprites passed parent final review. Construction barrier native2/1416 has five red/white slats, sloped shoulders, original sign pixels, two mounted round lamps, coupling nubs and two dark feet. All six serialized gap rays are clear; post/slat/rail thickness, both true floor contacts,21 closed positive parts/facing, directed-edge cancellation/no duplicates, opaque paints/localUV/cold-warm/source checks pass. No parent correction needed. Thin1–3px antialiased source members make raw silhouette IoU.65/.58; symmetric two-pixel coverage is98.7–99.2%S/97.6–98.2%E, and fixed-scale overlays/actual views were inspected. People2 native2/9968 is a pale carved woman with corset, puffed sleeves, layered asymmetric drapery, tilted flower/ribbon hat, actual fingers and stemmed goblet. Builder refined through seven evidence iterations to fixed-scale silhouette IoU.8823S/.8655E. Parent prevented source projections on unseen rear stone facets; no anatomy rebuild. Both serialized figures have zero unpaired/multiply-owned geometric edges, floor0, valid localUV/opaque materials, unchanged source and cold/warm/reverse-order outputs. Each builder immediately received a different family after individual approval. Every actual front/rear/side was independently inspected. Original unreadable tiny sign text is retained, concealed couplers and rear carving/hat underside are inferred; subpixel facial/lace/finger detail and baked lighting remain simplified. In-game placement/pickup/lighting and measured frame times remain pending.

Full native loading passes 1,617 bindings, zero unresolved, 1,052,469
triangles, max 4,984, 18 pages and 134.14 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-barrier-gowned-sculpture-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 0ff3d03. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-barrier-gowned-sculpture-before-20261117-110144/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-barrier-gowned-sculpture integration: `a22af7416246ac6001df6b0d2acf0a6fd3b2f531`.


Black Piano family/twelve original sections passed builder15-iteration refinement and independent parent final review without correction. Recovered curved black grand case with true hollow finite rim, measured37.312-degree raised lid/hinges/stay, both observed orange/gold cast-plate finishes, music desk/folding wings, exact52-white/36-black A0–C8 keys, three tapered legs/double gold casters and three-pedal lyre. Whole geometry is exclusively partitioned into six source-grid cells per facing; original59/60 rear caster ownership restored. Fixed-scale silhouette overlap improved.7144/.7737 to.8976/.9281. Native12/9252,max1586; parent inspected both actual whole front/rear/side views and every actual source/export section. Independent serialized/key-top region/area/pattern checks verify88 real keys, zero assembly duplicates, true floor0 and finite nondegenerate outward geometry; source/localUV/cold-warm/reverse generation pass. The released builder immediately began the different ornate White Piano family before integration. Original facing-specific case/feet/keyboard poses remain as authored; hidden joinery/socket/caster depth inferred. Original fine strings/cast relief remain pixels on the real plate rather than invented microscopic geometry. Runtime placement/pickup/multi-piece camera appearance and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 1,059,689
triangles, max 4,984, 18 pages and 134.14 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-black-piano-geometry-delta.json` verifies all 1,605 outside-target
vertex/normal streams and source metadata against a22af74. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-black-piano-before-20261117-110623/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-black-piano integration: `1e4bec9c83bdb05378a5093e46b3b8339ec9602b`.


Three separately self-refined families/sixteen sprites passed independent parent final review without correction. Couch2 is a three-cell asymmetric cognac sofa with two backed seats, left arm, unbacked end extension, pale frame/grounded feet and original brown/sage/blush loose cushions. Builder refined twelve checkpoints including pillow occlusion/position, seat finishes and flat foot caps. Native12/27904,max3300; parent inspected all four actual whole front/rear/side views and twelve section comparisons. Independent18 closed positive parts, true floor0, zero assembly duplicate faces/T-junctions, exact surface-area preservation and254 shared cut vertices with normaldelta0/source/localUV/cache checks pass. Easel has three real grounded legs, leaning finite original horror painting, clipped printed note, tray/mast/rails/hinge/spreader; native2/664,13 closed positive components/facing, zero duplicate/unpaired/multiply-owned edges and24 floor vertices; fixed silhouette overlap.8752/.8766. Obstacle Prohibit is a folding timber A-frame with three signed boards, one mounted round lamp, four splayed legs and real spreaders; native2/792,15 closed positive parts/facing, actual front-gap/underboard/A-side rays, board thickness and four foot contacts pass. Source letters retained as tiny pixels, not invented text. Every released builder immediately began another family before pack integration. Hidden sofa underside/joinery, easel rear board and coupler/lamp hardware remain inferred; subpixel printed signs and baked lighting constrain detail. Cammy remains unapproved in the parent finishing queue and receives no completion credit. Runtime seating/placement/pickup/lighting and measured frame times remain pending.

Full native loading passes 1,617 bindings, zero unresolved, 1,088,257
triangles, max 4,984, 18 pages and 134.14 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-sofa-easel-barricade-geometry-delta.json` verifies all 1,601 outside-target
vertex/normal streams and source metadata against 1e4bec9. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-sofa-easel-barricade-before-20261117-111122/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-sofa-easel-barricade integration: `996ee431c79796d9433cbdd2a87de734932c4ed7`.


Microscope family/two facings passed eleven builder refinement stages and independent parent review without correction. Recovered source binocular tube/eyepiece pose, rounded common objective housing, focus hardware, genuine open under-head space, oval stage and long beveled base. Restricted grazing/rear source finish avoids projected paint artifacts; original pale paint/highlights retained. Native2/5656,2828each,23 closed positive parts/facing, actual recessed eyepiece lens-floor and under-head air-gap rays, zero duplicates, floor0, localUV/unit outward normals/source/cold-warm-reverse pass. Fixed source bounds match both originals; silhouette overlap improved.7002/.6292 to.8866/.8871. Parent inspected every actual front/rear/side. Builder immediately began Tea family before integration. Original43x78 artwork cannot resolve hidden rear mechanics/lens innards or readable tiny markings; those remain inferred or simplified. Runtime placement/pickup/optical lighting and measured frame times pending.

Full native loading passes 1,617 bindings, zero unresolved, 1,093,561
triangles, max 4,984, 18 pages and 134.14 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-microscope-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 996ee43. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-microscope-before-20261117-111557/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-microscope integration: `9d66670a126cfb1769e31564738c1b400a6dbb61`.


Two self-refined families/three sprites passed independent parent final review without correction. Wall Lamp1 is a gilt floral wall sconce with four translucent blue-gray flower heads/green hubs, leaves and actual curled metal arms/mounting boss. Native2/6752,3376each;52 closed positive shells/facing, no duplicate faces, exact original wall planes−.5 and properties, localUV/cache/source identity pass. Parent independently inspected both actual front/rear/side and separately alpha-aware serialized views, preserving supported flower translucency instead of source-mask holes in metal. Pendant4 is a source-measured twelve-light brass chandelier with staggered cups/frosted globes, upper six-bar cage, turned spindle/finial, rings, arms/scrolls/diagonal supports and real ceiling suspension. Native1/4986;73 positive closed shells, zero unpaired/multiply-owned edges/duplicates, original metadata/source/localUV/cold-warm pass, actual top2.58/lower.77. Fixed-scale outer bounds within.25sourcepx; thin wirework silhouette IoU.6620 versus initial.5773 is reported descriptively, not substituted for actual visual review. Every actual view was inspected; hidden source single-view supports and subpixel filigree remain simplified/inferred. Each builder immediately began a different family before integration. Runtime wall/ceiling placement, pickup, transparency sorting/dynamic light and measured frame times remain pending. Source-identical Pendant5 is separately approved/awaiting reuse integration, not counted in this commit; Cammy remains unapproved.

Full native loading passes 1,617 bindings, zero unresolved, 1,104,783
triangles, max 4,986, 18 pages and 134.14 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-floral-wall-chandelier-geometry-delta.json` verifies all 1,614 outside-target
vertex/normal streams and source metadata against 9d66670. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-floral-wall-chandelier-before-20261117-112133/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-floral-wall-chandelier integration: `83845e0b95092481e563401a5f968c2d45da00d3`.


Five separately self-refined families/twenty original sprites passed independent parent final review. Tool Table is a two-cell timber workbench with one consistent opposite-view layout of books/bottles/toolbox/hanging tools, finite tabletop hand tools, middle stored implements, open crate/cans/blue bin/handled jug. Native4/12928; real bowl/crate cavities/jug handle/hacksaw gaps, finite outward primitives, zero sprite/whole duplicates, floor/source/localUV/cache pass. Parent changed broad timber from crate paint to restrained original post grain; all4 vertex/normal streams unchanged. Research Platform has a rounded recessed plinth/walkway/raised examination bed, source-shaped clinical patient/harness, two original medical displays, articulated manipulator/scanner/slotted fins/probes with real bores, console/ports. Native12/26755,278S/281E positive closed parts, exact original articulated poses and source UI retained. Parent inspected both whole and all12 sections; actual channel/walkway/under-bed/fin-slot/nozzle rays, area conservation1.46e-6/volume1.26e-8, exclusive grid ownership/floor/source/localUV/cache pass; no final correction. Pendant3 native1/3088 has true open tapered black drum shade/double gold rims, source-profile asymmetric curls and finial;25 positive closed components/no duplicate/open edges, source-ceiling linkZ2.5 and actual mouth/source-fit bounds pass, silhouette.8946. Wooden Fence1 native2/1896 has8 leaning sharpened stakes,2 end props/rails/raised spreaders/ties,16 positive closed components,7 actual stake-gap/side-void rays and10 true floor contacts. Parent shortened pale cut length.115→.085 and used the full original cut-color sample mean. Thin-AA raw overlap is reported descriptively; all actual/fixed views inspected. Pendant5 livingroom39 sourceRGBA/trim and parent OBJ/MTL/PNG were independently proved byte-identical to approved114, exact39 metadata preserved. Production reuses the same generator/materials with an explicit originalRGBA guard, avoiding redundant textures/code; native2/9972 identity review passes. Every builder received a different family immediately after individual review, independently of this shared integration. Hidden anatomy/joinery/wiring/undersides and subpixel signs/filigree remain inferred or simplified from available source; runtime placement/pickup/containers/lighting/alpha and measured frame times pending. Cammy remains unapproved and uncounted.

Full native loading passes 1,617 bindings, zero unresolved, 1,152,164
triangles, max 4,986, 18 pages and 134.14 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-lab-bench-shade-fence-alias-geometry-delta.json` verifies all 1,597 outside-target
vertex/normal streams and source metadata against 83845e0. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-lab-bench-shade-fence-alias-before-20261117-113427/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-lab-bench-shade-fence-alias integration: `ab1e9ce7b52e846332794fbb56186db859167fe1`.


Six individually self-refined families/fifteen original sprites passed independent parent review without final corrections. Couch3 is a two-cell cognac chaise/divan with high headboard, low rear rail, pale frame/feet and three supported loose cushions; native8/19536,max3260,11 closed positive parts,194 shared vertices normaldelta0, floor0 and zero duplicates/T-junctions/source/localUV/cache pass. All four whole and eight actual section views inspected. Art Painting is a finite floor-leaning white/black frame around each original monochrome architectural photo, not assumed wall art; native2/72, one closed positive frame/back/print volume per facing, exact rear floor contact and fresh parent fixed-source projections pass. Plant2 is the original broadleaf arrangement with37 finite attached blades/petioles, real trunk/soil/beige cylindrical planter and four grounded legs; native1/3860,85 closed positive shells with paired directed edges,32 floor vertices, opaque original local leaf fields/source/localUV/cache pass. Fixed-source comparison resolved the misleading independently fitted thumbnail density difference; no generic foliage substitution. Tea native1/3480 has one hollow pear-shaped pouring vessel, four handleless cups and a finite tray; six positive closed parts, five actual mouth rays reach inner floors, exact vessel/tray seating and cup spacing pass. Wall Lamp3 native2/8580 is the original ornate gilt sconce with a3mm hollow translucent ivory globe/open neck and cream lower light assembly;33 positive closed shells/facing, exact wall planes−.5, native smooth normals, opaque metal/62alpha glass, source/cache and independently viewed alpha-aware actual exports pass. Pendant1 native1/3692 is the source blue-crystal two-basket hanging fixture with gold rims/cap, actual ceiling anchor2.5 and lower drop1.297;43 positive closed parts, no duplicate/open edges, original glass/opaque-metal distinction and separate alpha-aware actual views/source/localUV/cache pass. Every source/before/actual front/rear/side was inspected; each builder immediately received a different family after its own review. Hidden backs/leaf undersides/routing, concealed crystal attachments/refraction and subpixel details remain inferred or simplified from the original rasters. Runtime placement/pickup/seating/container/lighting/alpha and measured frame times pending. Cammy remains unapproved; separately discovered Mural Scenery wall-anchor correction is pending its own integration and not counted here.

Full native loading passes 1,617 bindings, zero unresolved, 1,190,256
triangles, max 4,986, 18 pages and 132.81 MiB four-mip RGBA.
All 301 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-lounge-frames-foliage-ceramics-glass-geometry-delta.json` verifies all 1,602 outside-target
vertex/normal streams and source metadata against ab1e9ce. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-lounge-frames-foliage-ceramics-glass-before-20261117-120127/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-lounge-frames-foliage-ceramics-glass integration: `70d95b3244039df7a439f3f44ba3b054a264c11a`.


Eight individually refined families,27 original sprites independently reviewed. Parent corrected Mural Scenery wall depth from near0 to centered wall rear−.497/front−.476 after current installed-JAR bytecode verification; diagonal XY/Z compensation preserves original source projection to2.85e−14 with unchanged artwork/UV. Two focused regressions protect actual wall contact and original projected bounds. Native2/88, two closed positive frame/board parts/facing. Mural Poster preserves the original worn sepia print and irregular paper outline on finite anchored sheets; native2/368, positive closed shells/source/localUV/cache pass. KFC Poster1 preserves both original artworks/lettering on finite panels rear−.5; native2/24, one positive closed shell/facing and original fixed bounds pass. Plant1 has20 finite rolled variegated leaves, original sampled fields, real soil/pot and four-legged stand; native1/4892,57 positive closed parts, soil/leg contact and source/cache/localUV pass; parent independently inspected smooth alpha-aware actual views. Shop Shelves native4/624 has upper wood boxes, empty gray metal shelf, lower cabinet and real T-frame/feet;22 closed parts,34 bearing contacts, actual open bays, floor0, no co-oriented overlap, exclusive area/volume conservation and shared-normal delta0. Wooden Fence2 native4/1296 has nine closed timbers per facing, four crossed pointed pairs plus central spine, exclusive per-timber source-cell cuts; lattice rays/eight floor contacts and surface conservation pass. Photo Wall native4/1472 preserves all11 original prints in finite beveled frames with clean backs and actual wall-contact pads;38 positive closed parts/facing before exclusive partition,16 actual hanger contacts, gallery gaps and serialized volume pass. Sword Rack native8/12418 retains the original five sheathed weapons in order, curved finite scabbards/guards/tassel/hooks/rack, all four facing-specific authored poses; actual open bays/thickness, floor0 and shared normals/source/cache/localUV pass. Parent fresh exact-family native exports match the tested builder OBJ/MTL/PNG bytes for unchanged candidates. Parent inspected all supplied facings and actual whole/section front/rear/side, fixed-source evidence, closure/ownership/contact proofs; builders were individually reassigned immediately after review. Only Mural Scenery needed a parent correction in this integration. Hidden timber/leaf depths, unseen paper/frame rear hardware, source-antialias cell edges and facing-dependent sword bundle poses remain inferred or constrained by the rasters. No runtime placement/lighting or measured frame-time claim; Cammy, Doctor and White Piano remain unapproved parent work.

Full native loading passes 1,617 bindings, zero unresolved, 1,210,026
triangles, max 4,986, 19 pages and 144.77 MiB four-mip RGBA.
All 303 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-mounted-prints-shelves-plants-fences-swords-geometry-delta.json` verifies all 1,590 outside-target
vertex/normal streams and source metadata against 70d95b3244039df7a439f3f44ba3b054a264c11a. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-mounted-prints-shelves-plants-fences-swords-before-20261117-125408/` contains 1,668 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-mounted-prints-shelves-plants-fences-swords integration: `b6e1dcc4943e1196fa6975c9a67c729d1596d5bf`.


Eight families/seventeen original sprites independently reviewed after builder refinement. Product Display1 and Display2 are distinct original blue food-ad and pale illustrated-menu art in finite black annular frames/inset boards; native1/44 each, two closed positive parts each, exact wallX−.5 and observed height2.39144, original content/width differences and source/localUV/cache pass. Poster2 and Poster3 preserve the original yellow and blue meal-ad facings/lettering on finite wall-contact panels; native2/24 each, original fixed bounds, closed positive volume/rear−.5/source/cache/localUV pass. Poster4 native1/148 retains three original print fields in one finite closed recessed dark panel, real frame/dividers, actual print/frame/rear X rays and wall−.5 pass. Logo native2/5768 is three individual finite ivory serif letters per facing, original pixel contours and actual letter openings, paired directed edges, positive components, actual wall−.5 and empty-cell rays/source/cache/localUV pass. For unchanged artwork candidates parent fresh native OBJ/MTL/PNG bytes equal the checked builder exports; actual all-facing source/before/front/rear/side and fixed overlays inspected. Doctor native4/11240: parent removed hidden upper-arm skin hulls, shortened/aligned neck to the independently lowered head, excluded skin pixels from cap finish, and reduced/buried sleeve roots. Fresh exact serialized closed-positive/component/floor/gap/localUV/source/cache and fixed overlays pass; new regression checks exposed arm skin begins below the covered shoulder in all four poses. Nurse native4/9832: parent reduced/buried high sleeve roots into torso; fresh50 closed positive parts/facing, two sole contacts, actual leg/armpit gaps, serialized20 neck vertices inside collar and35/76 covered arm-edge samples inside actual sleeve envelopes/bore pass. Known gray fabric, cap/mask/gloves/shoes/relaxed arms retained. Parent inspected all actual clinician views and fixed source overlays after correction; builders immediately received different families without returning fixes. Tiny lettering remains original raster content; hidden substrate/fasteners and clinician sleeve interiors/face/shoe treads are inferred. Source lighting and finite polygon resolution limit exact photographic reproduction from novel views. No runtime placement/lighting or measured frame-time claim. Cammy and White Piano remain unapproved parent work, not credited here.

Full native loading passes 1,617 bindings, zero unresolved, 1,234,202
triangles, max 4,986, 19 pages and 144.77 MiB four-mip RGBA.
All 304 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-advertising-lettering-clinicians-geometry-delta.json` verifies all 1,600 outside-target
vertex/normal streams and source metadata against b6e1dcc4943e1196fa6975c9a67c729d1596d5bf. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-advertising-lettering-clinicians-before-20261117-130742/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-advertising-lettering-clinicians integration: `b65ba766d7be926545ecb52d1ff01fea064c56c4`.


White Piano family/twelve original multi-cell sprites independently reviewed after parent finishing. Native12/17346,max2629; two whole actual source/before/front/rear/side views and all12 individual front/rear/side sections inspected. Parent restricted white finish recovery seeds to the real raised-lid footprint so unrelated white keyboard pixels cannot form false stripes; shared measured lid outlines/poses keep mask and physical geometry coherent. Correct observed E top/S underside finishes are mapped through each authored hinge pose, preserving known opposite-side appearance. Parent removed front-photo imprints from concealed leg/stretcher faces, retaining physical ivory/gold finish, and constrained new smooth normals to outward facet agreement after a caught native winding failure. Two regressions protect lid-only sampling and original trim offsets; native check was never bypassed. Final refactor OBJ/PNG/MTL bytes equal reviewed v6. All actual face coordinates match the initial native candidate; only materials/UV/normals changed, preserving source-pose geometry and ownership. Fresh actual-export localUV/source/cold-warm-reverse/shared-normal/gap/finite/positive signed volume and oriented area-flux checks pass. All88 keys(A0-C8),52 white/36 black top columns and exact top areas are verified from actual exported geometry; no duplicate world triangles, floor0 and exact assigned leg/score/lid strips pass. Source S/E lid/case outlines intentionally retain the two different photographed poses. Original score/filigree, ornate knee mounts, cabriole legs, scalloped stretcher/pedals and white/gold source finishes remain. Unseen support backs/undersides are inferred clean ivory/gold; microfiligree, refraction and photographic lighting are limited by the source/triangle budget. No runtime placement/pickup/lighting or measured frame-time claim. Cammy remains unapproved parent work; KFC K is independently approved but pending a later integration and is not credited here.

Full native loading passes 1,617 bindings, zero unresolved, 1,249,516
triangles, max 4,986, 19 pages and 144.77 MiB four-mip RGBA.
All 306 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-white-piano-geometry-delta.json` verifies all 1,605 outside-target
vertex/normal streams and source metadata against b65ba766d7be926545ecb52d1ff01fea064c56c4. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-white-piano-before-20261117-131442/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-white-piano integration: `fbfc794d6407b109e1004056c8a50c4462528af8`.


Five independently self-refined families/nineteen original sprites passed parent review without final corrections. KFC K native3/1676 preserves the original three Chinese channel-letter glyphs and nine true counters, seven closed positive front regions and six narrow source-constrained rear structural links; actual counter rays/floor0/source/localUV/cache pass. Floor placement follows non-wall metadata/visible baseline; unseen linking and architectural context remain explicitly inferred. Counter1 native4/8288,max2072 has tapered purple body, beveled tan slab, original cyan graphic, actual upper service recess/lower panel, supported opaque ribbed tread, three original bottles(one lying), amber drink and ashtray.52 closed positive components/facing, actual bay/stile recess.0892, bracket/tread/slab/floor/support/object seating/open-drink-rim rays and exact source metadata/lighting/cache/localUV pass. Counter3 native4/4992 has shared counter-height/slab dimensions, original decal and original per-facing bottle/can/ashtray layouts, real upper service bay/lower door/hinges/step with raised posts;58 closed positive authored solids and52 positive connected components/facing, no duplicates/degens/uncancelled edges, actual bowl/recess/door/slab/floor/contact/source/cache/localUV pass. Arcade Machine1 native4/5568 has original four-view blue/green cabinet/stripes/marquee/screen art, a true recessed monitor, sloped joystick/buttons/ring panel, actual open equipment bay/case/red cable, rear carry pockets/vent and supported base;39 positive closed parts/facing, real recess/opening/contact/source/cache/localUV pass. Bar Couch native4/7952 is the source armless charcoal vinyl booth with raked back, rounded seat/back pads, real head channel, worn gray ends/black rear and dark plinth; one coherent canonical geometry with observed anchors/finish fields, four closed positive parts/facing, actual floor and support overlaps.020/.00250/.03554/head-channel depth.01717/source/cache/localUV pass. Parent fresh exact-family native OBJ/MTL/PNG bytes equal every tested builder candidate; all original facings and actual source/before/front/rear/side inspected, plus fixed source evidence/actual closed-support probes. Builders were immediately individually assigned different families; no final fixes returned. Hidden cabinet depth, bottle circumference, source-resolution tiny labels and unseen letter supports remain inferred or simplified from source. No in-game placement/pickup/lighting or measured frame-time claim. Sign1/2 combined join remains pending separate parent verification, and Cammy remains unapproved; neither credited here.

Full native loading passes 1,617 bindings, zero unresolved, 1,277,164
triangles, max 4,986, 19 pages and 150.08 MiB four-mip RGBA.
All 306 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-bar-cabinets-booth-arcade-glyphs-geometry-delta.json` verifies all 1,598 outside-target
vertex/normal streams and source metadata against fbfc794d6407b109e1004056c8a50c4462528af8. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-bar-cabinets-booth-arcade-glyphs-before-20261117-133427/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-bar-cabinets-booth-arcade-glyphs integration: `2462f7519e9901dfb590a22450c71e8eb37e5eec`.


Six independently self-refined families/eighteen original sprites passed parent review without final corrections. Sign1 native3/1116 and Sign2 native3/734 form one finite slatted red KFC fascia with original lettering/emblem, grooves, raised trim and raked source-constrained floor/wall support. Parent independently assembled all six fresh serialized exports(Sign1+3Y):1850tri, one closed physical surface with all paired opposite directed edges, no multiple/duplicate faces or internal join caps,96 exact shared normal sets, positive signed volume.72679017 and area26.22837048 within six-decimal snap tolerance, floor0/top-back wallX−.5. Both whole and all6 section actual views and combined original-art/front/rear/side inspected. Two regressions now protect complete six-cell closure/connectedness/no cap duplication and shared normals. CornerCounter1 native4/9464 preserves actual mirrored corner pedestal/chamfer/rounded top/silver rim/purple-brown taper/floor post/raised footrest, source gold coiled horned dragon on plinth and sparse woody potted plant;70 positive closed shells/facing, actual empty coil/soil recess/floor/source/cache/localUV/opaque source-domain finish pass. Counter2 native4/5392 retains actual tapered purple counter/slab, customer placard/graphics, upper service bay/lower panel, opaque ribbed footrest, two round labeled bottles and finite glass wall+filled amber drink;59 positive closed components/facing, actual .11 bay/.012 panel recess and tread-body/slab/bottle/glass support/floor/source/cache/localUV pass. Parent separately inspected actual alpha-aware glass views. DJ Audio1 native2/2176 is the covered source PA cabinet on telescoping tripod, finite curved grille/original badges and actual carry recesses/grips;43 positive closed authored parts and31 positive connected components/facing, actual pole/socket/three grounded feet and open tripod air, no shadow card/source/cache/localUV pass. DJ Controller native2/5032 is the source MUSE booth with finite tapered shroud/column/base, sloped tray and three actual equipment cases, twin round jogs,4x4 original-colored sampler pads, knobs/faders and supported displays;95 positive closed parts/facing, actual host/column/tray/shroud/pad/jog contacts/floor/source/cache/localUV pass. Original artwork and physical-footprint-only finish recovery retained. Parent fresh native OBJ/MTL/PNG bytes equal all tested candidates; every supplied facing and actual front/rear/side plus fixed-source/support/closure evidence inspected. Builders were individually released to different families as reviews completed; no fixes returned. Hidden rear fascia joinery, tiny dragon carving/plant antialiasing, unobserved bottle-label circumference/PA internals and console underside details remain inferred or source-resolution limited. No runtime placement/pickup/lighting or measured frame-time claim. Cammy remains unapproved parent anatomy repair and is not credited here.

Full native loading passes 1,617 bindings, zero unresolved, 1,300,222
triangles, max 4,986, 19 pages and 150.08 MiB four-mip RGBA.
All 308 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-joined-fascia-bar-audio-geometry-delta.json` verifies all 1,599 outside-target
vertex/normal streams and source metadata against 2462f7519e9901dfb590a22450c71e8eb37e5eec. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-joined-fascia-bar-audio-before-20261117-135407/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-joined-fascia-bar-audio integration: `0407d04bc0dd8374e9d24160962fe0c80d23d805`.


Four self-refined families/twelve original variants independently reviewed by parent. Bar / Corner Counter2: Parent fresh exact native, actual all-facing whole/section source/before/front/rear/side and exact tested export byte identity inspected. Closed positive parts/partition conservation/no duplicates/source/cache/localUV and actual floor/support/opening probes pass; no final correction needed. Source silhouettes and inferred hidden details documented. DJ / Audio2: Parent fresh native2/3404, both actual source/before/front/rear/side and identical current generator inspected.18 closed positive parts/facing, actual handle cavities/grip contacts, three grounded feet/brace joints and pole/cabinet overlap; canonical facing/source/cache/localUV pass. Original covered PA grille retained; no correction needed. BarMetal / Bucket: Parent fresh native4/11376 and all4 actual source/before/front/rear/side inspected. Current generator/OBJ bytes and atlas RGBA identical to tested candidate; MTL only adds explicit default d1 and names its atlas differently. Four positive closed parts/facing, actual pierced guard-slot/deck/bung/overlap/floor/source/cache/localUV/periodic opaque wraps pass. All originals share front pose; neutral unseen rear steel inferred. No correction needed. Bar / Middle Counter N1: Parent fresh exact native, actual all-facing whole/section source/before/front/rear/side and exact tested export byte identity inspected. Closed positive parts/partition conservation/no duplicates/source/cache/localUV and actual floor/support/opening probes pass; no final correction needed. Source silhouettes and inferred hidden details documented. All supplied actual original/front/rear/side and fixed-scale source comparisons inspected; MiddleCounterN1 whole and both individual sections inspected. Original IDs/properties/source RGBA retained. Builders immediately assigned different families after individual reviews. Inferred unobserved rear internals/joinery and tiny source antialiasing remain limited by artwork; no runtime placement or measured performance claims. Cammy remains unapproved parent finishing and is not credited. Parent also corrected source review painter order to world grid depth gx+gy instead of arbitrary sprite numeric order. A regression protects reversed IDs and negative grid positions;308 existing tests plus the new review regression pass. No asset geometry changes from this tool correction.

Full native loading passes 1,617 bindings, zero unresolved, 1,317,944
triangles, max 4,986, 19 pages and 150.08 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-corner-keg-counter-speaker-geometry-delta.json` verifies all 1,605 outside-target
vertex/normal streams and source metadata against 0407d04bc0dd8374e9d24160962fe0c80d23d805. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-corner-keg-counter-speaker-before-20261117-141258/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-corner-keg-counter-speaker integration: `c7ad57dabc9cfd5876cb5abe37e8cec5f33311c2`.


Two self-refined families/four original variants independently reviewed by parent. Bar / Middle Counter N2: Parent fresh native2/2884 and exact tested OBJ/MTL/PNG bytes independently verified. Actual whole/both sections source-before/front/rear/side/fixed overlays inspected.103 closed positive authored shells, assembled paired oriented edges/no duplicates/degens/zero area loss, actual floor0/raised cantilever-rail-body-seat contacts, wells/stem-vessel/rim/horizontal item support and annular ashtray rays/source/cache/localUV/unit normals pass. Original appliance/control art and per-cell contents retained; no final correction needed. Bar / Middle Counter W1: Parent fresh native2/3798 and exact tested OBJ/MTL/PNG bytes independently verified. Actual correct-source-order whole, both sections front/rear/side and alpha-aware glass views inspected.146 closed positive raw parts, balanced assembled directed edges/no duplicates/partition volume error -2.51e-8, actual four raised cantilever/case anchors and seat mounts,12 real open mug mouths/two ashtray recesses/trough/floor/source/cache/localUV pass. Perpendicular source geometry preserves original FacingN/grid40(0,1)/41(0,0). No final correction needed. Parent removed scratch workspace-discovery/sys.path setup from the promoted W1 generator; standard helper imports retain identical models. Source painter order regression fixes the shared review source column. Both builders immediately assigned different families after review, independent of pack integration. Unobserved rear joinery/finishes, tiny-item function and glass optical properties remain conservative inferences. No runtime or measured frame-time claim. Cammy remains unapproved parent finishing and is not credited.

Full native loading passes 1,617 bindings, zero unresolved, 1,324,482
triangles, max 4,986, 19 pages and 150.08 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-joined-counter-n2-w1-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against c7ad57dabc9cfd5876cb5abe37e8cec5f33311c2. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-joined-counter-n2-w1-before-20261117-141951/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-joined-counter-n2-w1 integration: `d19ee9e4d4ebb34581d1a9fbfc4ad87bce9de80e`.


Four self-refined families/nine original variants independently reviewed by parent. Bar / Middle Counter E1: Parent fresh native4/9072, exact tested OBJ/MTL/PNG and current generator verified. Actual both whole assemblies and all4 individual source/before/front/rear/side views inspected.117 closed positive parts/whole, no duplicate/unmatched/nonmanifold edges after clip subdivision, floor0/area conservation and actual pan recess/mug mouth/pump/slab/tread-bracket-body contacts/source/cache/localUV pass. Original artwork/three beer engines/six mugs/bottle and source-specific ownership retained. Physical structural world-grid seam differs from original painter masks; quantified whole IoU .939/.948 and individual .804/.902/.905/.861; alternate screen cut worsened3of4. No final correction needed. Bar / Middle Counter S1: Parent fresh native2/2956, exact tested OBJ/MTL/PNG bytes and current generator independently verified. Actual whole and both section original/before/front/rear/side plus alpha-aware glass inspected.86 closed positive outward components, zero duplicates, area/volume partition error below2e-7/5e-8, actual floor0/body-slab/elevated annular stool base and tread-cabinet overlaps/base apertures/C spaces/open tumbler/dish rays/source/cache/localUV/unit normals pass. Original contents/graphics and worn cushions retained; no final correction needed. Bar / Middle Counter S3: Parent fresh native2/2512 and exact tested OBJ/MTL/PNG/current generator verified. Actual whole/both sections original-before/front/rear/side, alpha-aware and fixed projection inspected.20 closed positive raw/actual parts, no duplicate geometry, area conservation2.132e-7, actual beam-end recesses .095/open vessel floor/closed bottle/seat-arm-beam-body-rail overlap, air below raised seats/floor0/source/cache/localUV/unit normals pass. Original graphics/wear/irregular mats/printed marks retained; hidden rear inferred. No final correction needed. Bar / Middle Counter S4: Parent fresh native1/452 and exact tested OBJ/MTL/PNG/current generator verified. Actual original-before/front/rear/side and fixed source evidence inspected.27 closed positive shells, no duplicates, floor0/actual two tread mounts embedded in sloped case and rail overlap/ashtray .014 recess/slab seating/source/cache/localUV/unit normals pass. Original mint-white-yellow marks and both graphics retained; no invented stool/service bay/Facing/Grid. No final correction needed. Parent removed scratch workspace-discovery/sys.path setup from promoted S4; standard helper imports retain identical models. All builders immediately assigned different families independently of pack integration. E1 physical structural seams differ from original painter masks; exact known contents, source art and whole closure preserved rather than duplicate geometry. Tiny chrome/glass optical appearance and unseen rear construction remain limited by source evidence. No runtime placement or measured performance claim. Cammy and Crane remain unapproved parent finishing and are not credited.

Full native loading passes 1,617 bindings, zero unresolved, 1,339,150
triangles, max 4,986, 19 pages and 150.08 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-service-taps-raised-seats-counter-geometry-delta.json` verifies all 1,608 outside-target
vertex/normal streams and source metadata against d19ee9e4d4ebb34581d1a9fbfc4ad87bce9de80e. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-service-taps-raised-seats-counter-before-20261117-142858/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-service-taps-raised-seats-counter integration: `57bc1c3883bdbd2612baf8bd444b1aab5a26d379`.


Two families/three original variants independently reviewed and final-finished by parent. Crane: Parent fresh native finish-v2 2/9442 (4530/4912), actual both front/rear/side and new fixed-source overlays inspected. Independent Boolean contact audit caught4/2 disconnected solids in builder exports. Parent personally translated raised arm/hand, fine tip and other upper core along source camera rays to join them without shearing cross-sections; removed2 tiny redundant body-ROI islands already carried by arm. Final actual serialized Boolean union yields exactly1 floor-connected solid per variant, positive volume .0695826/.0266926.22/7 closed outward raw shells, zero unpaired/multiple/duplicate edges/faces, finite floor contact, source/cache/localUV and all21 original-finish footprint checks pass. Whole fixed IoU .86137/.93200 and source anchors retained; hidden rear/slender membrane depth remains inferred. No edits returned to builder. Bar / Middle Counter N3: Parent fresh native1/1340 and actual original-before/front/rear/side plus alpha-aware views inspected. Current generator/OBJ/atlas RGBA identical; MTL only names atlas differently/adds default d1.51 closed positive parts, floor0/no duplicates/actual open bay/two glass mouths/floors/raised tread-body overlap/source/cache/localUV/unit normals pass. Source-specific shallow raked back and booklet/packets retained. Circular-section bottle leans forward to preserve observed cap with actual base shelf contact, <=.100mm header overlap and >=26.89mm neck/slab clearance; inferred depth explicitly documented. No final correction needed. Parent changed only the Crane generator to correct independently found floating parts; builders kept different families and no final fixes were returned. Updated model skill and builder contract explicitly require actual intended limb/core/fixture joints rather than treating closed positive shells and floor contact as sufficient. Manifold3D used only as an ephemeral audit dependency; production generation/game require no such dependency. Original sprite IDs/properties/RGBA and all other models preserved. Hidden rear depth and N3 bottle lean remain documented conservative inferences. No runtime placement or measured performance claim. Cammy remains unapproved parent anatomy/material work and is not credited.

Full native loading passes 1,617 bindings, zero unresolved, 1,349,360
triangles, max 4,986, 20 pages and 166.02 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-supported-sculptures-and-service-cabinet-geometry-delta.json` verifies all 1,614 outside-target
vertex/normal streams and source metadata against 57bc1c3883bdbd2612baf8bd444b1aab5a26d379. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-supported-sculptures-and-service-cabinet-before-20261117-143729/` contains 1,670 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-supported-sculptures-and-service-cabinet integration: `91b5ed018310a14c4546baf549004da78a571a12`.


Four self-refined families/four original variants independently reviewed by parent without final corrections. Bar / Middle Counter EN: Parent fresh native1/128 and exact tested OBJ/MTL/PNG/current generator verified. Actual source-before/front/rear/side and fixed source evidence inspected.4 closed positive parts/no duplicates/degens/uncancelled edges, actual floor0, cheek-top inside cap with .004 overlap, plate-joint-cheek overlap .20..235/open undercap/source/cache/localUV/opaque pass. Empty source end-cap/raised silver plate preserved. Original left crop obscures broad inclined cheek extent; finite constant-width hidden completion and reverse paint explicitly inferred. No final correction needed. Bar / Middle Counter ES: Parent fresh native1/3020 and exact tested OBJ/MTL/PNG/current generator verified. Actual source-before/front/rear/side/fixed-source evidence inspected.13 closed positive outward parts/no duplicates/localUV/unit normals/cache/source/metadata/floor0 pass. Actual component-isolated plinth-plate-pedestal-slab and bottle/ashtray contacts, real ashtray cavity/four finite backed plate dimples verified. Source gold bottle labels/rounded cap/edge wear retained. Hidden broad grounded lower plinth and rear depth explicitly inferred from one source; no invented stools/neighbor contents. No final correction needed. Bar / Middle Counter WN: Parent fresh native1/336 and exact tested OBJ/MTL/PNG/current generator verified. Actual source-before/front/rear/side/fixed source evidence inspected.20 positive closed parts, no duplicates/unmatched/nonmanifold edges/floor0/source/cache/localUV/opaque checks; actual body-rim-wood/footplate-body/rib-plate/mat-wood contacts pass. Original cap print/black mat and source-shaped chamfer retained. Narrow dark source extension below243 inferred floor shadow; hidden rear purple inferred. No final correction needed. Bar / Middle Counter WS: Parent fresh native1/368 and exact tested OBJ/MTL/PNG/current generator verified. Actual original-before/front/rear/side and fixed-source views inspected. Four closed positive raw/actual parts, no duplicates, actual post floor0/post-body .045/shelf-body full .032/slab-body .002 overlap/open underside/source/cache/localUV/unit normals/opaque/source metadata pass. Original colored top graphics, source-handed taper/chamfer and raised silver foot shelf retained; hidden faces inferred, IoU .8924 with exact source bounds. No final correction needed. All exact tested export bytes, original IDs/properties/sourceRGBA and actual original/before/front/rear/side/fixed-source/support evidence independently inspected. Each builder immediately received a different Product Display family before integration. Hidden/cropped support completion, unseen rear paint and original shadow interpretation remain explicit source constraints. No runtime or measured performance claims. Cammy remains unapproved parent anatomy/material work and is not credited.

Full native loading passes 1,617 bindings, zero unresolved, 1,353,068
triangles, max 4,986, 20 pages and 166.02 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-four-counter-end-profiles-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 91b5ed018310a14c4546baf549004da78a571a12. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-four-counter-end-profiles-before-20261117-144307/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-four-counter-end-profiles integration: `c49871831f42cf3ca46f3fcd89a06232102601f6`.


Eight independently reviewed families/twelve original variants, including parent final corrections to menu6/7. Bar / Middle Counter S2: Parent fresh native2/1938 and exact tested OBJ/MTL/PNG/current generator verified. Actual whole/both sections original-before/front/rear/side and alpha-aware/fixed source views inspected.41 positive closed whole components/no duplicates/floor0 and13 paired shared-cut edges/section, partition area error4.09e-14. Actual raised frame-body .02005 embedding/post-base-seat/tread bracket/bottle-coaster/tap tray-mast-head-lever-grip contacts, beam .013 recess and both real glass mouths/source/cache/localUV pass. Original posters/papers/wear retained and source occluder ghosts removed. Original isolated slab masks overlap; exclusive X.5 partition deliberately preserves whole without doubled surfaces. No final correction needed. Bar / Middle Counter N4: Parent fresh native1/1320 and exact tested OBJ/MTL/PNG/currentgenerator verified. Actual source-before/front/rear/side/fixed source inspected.53 closed positive outward parts/no duplicates/source/cache/localUV/unit normals/opaque/metadata pass. Actual slab-cheeks/plinth-core floor0/tread-body/20ribs/8hatch fixtures/bottle and both cup-base-shell-fill joints, open bay and actual recessed cup floors/fill .015 belowrim pass. Original sticker/green bottle/two dark vessels/pale bases/worn edge retained, hidden rear plain purple inferred. Source bounds differ one lower pixel, IoU .96285. No final correction needed. Casino / logo: Parent fresh native4/10956, exact tested OBJ/MTL/PNG/current generator verified. Actual both whole and all4 sections original-before/front/rear/side/fixed source inspected. Each assembled crest1 closed positive component/eight real holes/Euler-14/no duplicate/unpaired/multiple edges. Actual reverse support planeY/X-.5 with3.3029/3.3035 area, relief .040..110, source-column ownership exclusive/no caps/shared normals/source/cache/localUV/opaque same-component finish seeds pass. OwnS/E original crown/shield/CASINO/scroll artwork retained, whole IoU .9847/.9852; hidden wall mounting/rear depth inferred without changing metadata. No final correction needed. KFC / Product Display3: Parent fresh native1/44 and identical currentgenerator/OBJ/atlasRGBA verified; MTL only atlas filename/defaultd1 differ. Actual own42 source-before/front/rear/side/fixed-source evidence inspected.2 closed positive annular frame/inset board components, rabbet overlap, actual rear wallX-.5/front-.45/renderer support/height<storey/source/cache/localUV/opaque pass. Own yellow bucket-meal print retained; 99.9407% silhouette IoU. Measured physical preview light compensation reduces RGBMAE33.23->10.23;8-bit highlight clipping28.63% remains documented, no invented emission or normals. No final correction needed. KFC / Product Display4: Parent fresh native1/44 and exact tested OBJ/MTL/PNG/currentgenerator verified. Actual own-source original-before/front/rear/side/fixed-source evidence inspected.2 closed positive frame/board components/no duplicates/localUV/source/cache/opaque pass. Actual four rail rays show rear wallX-.5/front-.45 and four board rabbet overlaps; renderer center+.5/localwall-.5 matches parent current installed bytecode evidence. Own43 art differs from41 and retained; half-source-pixel vertical correction yields .999704 IoU with one extra cornerpixel, no missing source. No final correction needed. KFC / Product Display5: Parent fresh native1/44, exact tested OBJ/MTL/PNG/currentgenerator verified. Actual own44 source-before/front/rear/side/fixed source inspected.2 closed positive annular frame/inset board parts/no duplicates/source/cache/localUV/unit normals/opaque pass. Actual rear wallX-.5 area .0562795, roomside-only and four 2mm rabbet overlaps through .046boarddepth pass against current renderer proof. Original yellow/blue food-menu content retained, silhouette3373pixels/bounds exact/IoU1.0. Measured preview exposure compensation RGBMAE33.80->3.45, real +X normals and documented clipped highlights. No final correction needed. KFC / Product Display6: Parent fresh finish-v2 and independent repeat native1/56, exact repeat exports and actual allviews inspected. Parent personally corrected printed field exposure only, measured actual standard-lit source-interior RGBMAE46.8028->20.641 over2478 pixels at gain1/.755;61.61% source channels exceed standard-lit8bit range and clipping is documented. Exact native OBJ geometry/UV/normals unchanged vsfirst-v1;3 closed positive parts/actual four wallX-.5 rays/print-carrier-frame joints/.004recess/source/cache/localUV/opaque/metadata/exactrepeat export pass. Original45 menu retained; no fake normals/emission/runtime lighting. No final fix returned to builder. KFC / Product Display7: Parent fresh finish-v2 native1/36 and actual allviews/new fixed source inspected. Parent personally fitted finite frame Y1 .44140625, TOP185.75/K, BOTTOM138/K, retaining actual rear wallX-.5/3mm print recess and geometry-derived own46 artwork rectification. Independent same-raster alpha128 IoU .9568866->.99911085 (3372 source/3373 actual pixels). Final1 positive closed solid/no duplicates/source/cache/localUV/area-volume conservation/actual wall-border-recess-outside rays pass. Source antialias and clipped bright print highlights remain raster/material limits. No final fix returned to builder. All actual whole/individual source-before/front/rear/side/fixed-source and relevant alpha/support evidence inspected; exact original IDs/properties/RGBA retained. Original source print and natural finite normal/geometry preserved; brightness correction uses measured derived-texture gain only, with standard-lit highlight clipping documented rather than fake emission. Source2D fit and actual renderer wall/joint support checked separately. Builders immediately received different families after each individual review; no final fixes returned. Updated skill records lit-versus-albedo print review/measurement. Hidden support/relief/rear construction and source overdraw/antialias limitations remain explicit. Native/static checks do not establish runtime placement/pickup/glass sorting/lighting or measured performance. Cammy remains unapproved parent anatomy/material work and is not credited.

Full native loading passes 1,617 bindings, zero unresolved, 1,367,362
triangles, max 4,986, 20 pages and 166.02 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-casino-counters-framed-advertisements-geometry-delta.json` verifies all 1,605 outside-target
vertex/normal streams and source metadata against c49871831f42cf3ca46f3fcd89a06232102601f6. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-casino-counters-framed-advertisements-before-20261117-145151/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-casino-counters-framed-advertisements integration: `7d29a8c0600f3283ac22cc0010c595669b0ad7ff`.


Four independently self-refined and parent-reviewed families/nine original variants. Bar / Robot: Parent fresh native1/3688 and exact tested OBJ/MTL/PNG/currentgenerator verified. Actual source-before/front/rear/side/fixed-source evidence inspected.92 closed positive outward parts/no duplicates/floor0/source/cache/localUV/opaque pass; actual one physical graph of92parts/186 contact witnesses,20 named anatomical joints/two positive sole floorareas/open pincer ray/bottle contacts six grip-arm components pass. Real gold-black bartender robot/turned visor+red sensor/pale harness/checkered finite apron/green bottle/heel housings match source; no generic photo mannequin. Original goodBed/bed metadata remains. Thin articulated silhouette IoU .83477 with source boundswithin1pixel; hidden back/joint depths and tiny engravings inferred. No final correction needed. Decorative / Light: Parent fresh native2/7592, exact tested OBJ/MTL/PNG/currentgenerator verified. Actual both source-before/front/rear/side/fixed-source inspected. Actual object is thick weathered marquee A, real triangular aperture/lower foot notch, gold backing and161/139 finite domed bulbs, source-specific S/E outline/side wear retained.163/141 closed positive parts/no duplicates/floor0/source/cache/localUV pass; each actual bulb center has backing triangle/cap seating, backing-shell .002 embed and real aperture/notch rays pass. Source baked glow/shadow and aliasing limit fixed IoU .9059/.8672; no new emission/runtime light, original Radius4/R240G240B26 preserved. Hidden rear finish inferred. No final correction needed. Juke / Box: Parent fresh native4/3886, exact tested OBJ/MTL/PNG/currentgenerator verified. Actual both whole/all4 sections source-before/front/rear/side/fixedsource and registered vent closeup inspected. Each assembled facing11 closed positive components/no duplicate/unpaired/multiple edges/11 real staggered vent holes;16 actual interior-overlap links connect all components to housing, actual plinth floor0/area .9983/area-volume partition conservation/source-cache-localUV and eight physical finish seed domains pass. Original leaning magenta electronic jukebox, recessed album/control display, lettering/wear, folded lifting loop and both known sticker/warning sides retained. Source ownership piecewise cap/front/base cuts no internalcaps, whole IoU .9712/.9700; unknown rear/loopcrosssection inferred. No final correction needed. Metal / Stove1: Parent fresh native2/1032, exact tested OBJ/MTL/PNG/currentgenerator verified. Actual both source-before/front/rear/side/fixed source inspected.35 closed positive parts/facing/no duplicates/source/cache/reverse/localUV/normal/metadata pass; actual48 positive-interior joints/facing connect every component to floor, vent clear to recessed back and empty griddle probes pass. Source-specific shared rigid S/E cooker, eighteen real vent slats/three controls/empty cooking deck/three tapered splash rims, observed opposite-side grime retained. Source IoU .9815/.9879; hidden rear plain metal inferred. No final correction needed. Parent removed scratch workspace-discovery/sys.path setup from promoted Robot; standard helper imports retain identical models. Every original/before/actual front-rear-side and fixed-source comparison, whole and individual pieces where relevant, tested native export identity/source/cache/localUV and actual intended support proofs reviewed. All builders immediately received different individual families before shared integration. Native geometry and all original metadata preserved; no new light, stove or robot behavior. Inferred unseen rear/joint internals, baked source glow/shadow/antialias and fine engraving limits remain explicit, with no runtime/performance claim. Cammy and Searchlight remain unapproved parent final fixes and are not credited.

Full native loading passes 1,617 bindings, zero unresolved, 1,382,800
triangles, max 4,986, 20 pages and 166.02 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-grounded-marquee-and-griddle-geometry-delta.json` verifies all 1,608 outside-target
vertex/normal streams and source metadata against 7d29a8c0600f3283ac22cc0010c595669b0ad7ff. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-grounded-marquee-and-griddle-before-20261117-151117/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-grounded-marquee-and-griddle integration: `0cca8a1a2f5b0feb3bb2a75db025882750c9254b`.


Three self-refined families/eight original sprites, independently parent-reviewed. Pachinko (original Pinball metadata retained): actual finite upright cabinet/R ornament, genuine bowl/openings/support, recessed display/payment housing/three controls, original graphics and raised side panels. Parent fresh native2/1040 and exact tested exports/current generator verified; all facings actual front/rear/side/fixed-scale source inspected,29 closed positive parts/facing,63 actual positive-interior joints connect fixtures to floor, real openings/localUV/source/cold-warm/reverse pass; source silhouette .9559/.9593. Purple bird sculpture: actual tapered tail/rounded breast/curved neck/head/hook, two bent legs and flattened feet supported on round plinth, original two wing finishes retained. Parent fresh native2/4384 and exact tested exports/current generator verified, all actual facings/fixed source inspected.9 closed positive parts,9 intended body/neck/beak/hip/leg/foot/plinth contact pairs pass; floor0/feet3mm embed/localUV/source/cache pass; thin source legs/shadows reduce mask IoU .7262/.7446 despite fixed bounds within1pixel, no independent refitting. Metal LowRack: parent fresh native4/8320 and byte-identical OBJ/MTL/PNG/current generator verified; all actual whole/individual section front/rear/side and fixed source overlays inspected. Three continuous shelves/four corner posts, truly slatted crate/open liner/folded flap and printed food bin, empty left bays, no middle posts/walls invented. Parent reran actual raw/S/E checks:126 closed positive parts, no duplicate triangles, exclusive partition areaerror8.26e-7, outward/unit normals/localUV/source/cache/reverse and all four floor/post/shelf/collar/apron/48bolt/crate/liner/flap/binfeet joints plus true openings pass. Whole fixed IoU .9361/.9322; original baked per-cell ownership differs from physically isolated cuts, recorded section-context evidence retained. Parent removed unused standalone scratch path setup from promoted rack; no geometry changes. Hidden rear details and exact tiny bird toes/source antialias/baked shadows inferred. All builders immediately handed different families; Cammy/Searchlight stay parent finishing and uncredited. No gameplay/runtime changes or measured in-game performance claims.

Full native loading passes 1,617 bindings, zero unresolved, 1,395,520
triangles, max 4,986, 20 pages and 166.02 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-pachinko-bird-open-rack-geometry-delta.json` verifies all 1,609 outside-target
vertex/normal streams and source metadata against 0cca8a1a2f5b0feb3bb2a75db025882750c9254b. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-pachinko-bird-open-rack-before-20261117-153342/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-pachinko-bird-open-rack integration: `bcf7257bd680921e225d4f129d64a414a7383686`.


Two self-refined families/six original sprites independently parent reviewed. Vending Machine4: original selection photographs and weathered cabinet/header/two known side finishes retained, finite recessed selection/payment fixtures and real rounded pickup cup air space/solid back,14 exposed shallow keypad caps and real embedded adverts/header. Parent fresh native2/1544 and exact OBJ/MTL/PNG/generator identity; actual both facings front/rear/side and fixed-scale source overlays inspected. Parent reran serialized23 closed positive components/no duplicate or unpaired edges,23 strict interior witness links connect every part to housing, actual pickup air/solidback and four floorvertices/.588area/floor0/source-cache-localUV/reverse pass. Fixed source .9870/.9887 with boundswithin .25pixel. Stocked Metal Kitchen Rack: parent fresh native4/13308,max4000 and exacttested OBJ/MTL/PNG/generator identity; both whole/all4sections actualfront-rear-side and fixed overlays inspected. Actual5decks/fourposts/real upper endgrids/lower solidends, nine finite bottles/curved cookware/attached utensils/stripedstacks/dishes/realtray with3labelled cans. Original each-facing visible bowl pose retained where source S exterior/E interior differ, no invented shared contents pose. Parent reran actual109closedpositive authoredparts/eachwhole/no duplicates/unitnormals/localUV/source/cold-warm/opaque; all five deck-post joints/fourfloorfeet/grid-rootroof andpan-stem-grip/scoop-handle/tray-cans actualcontacts, clear grid/bay/bowl mouths/cavity rays and exclusivepartition areaerror<2e-8 pass. Fixedwhole source .9450/.9528, mean roof/end luma within.34/255, measured label pixelerror documented. Source bottles/utensil identities/hidden rear and exact tray depth inferred. Parent also corrected a read-only-discovered offline Pachinko finish cache guard from nonexistent field_body to field_case, verifying actual reused image identities and unchanged output; no asset geometry change. All builders handed nextdifferent family immediately; Cammy/Searchlight unapproved parentfinal queue. No new gameplay/lighting/runtime scans or measured performance claim.

Full native loading passes 1,617 bindings, zero unresolved, 1,409,868
triangles, max 4,986, 21 pages and 170.66 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-vending-and-stocked-kitchen-rack-geometry-delta.json` verifies all 1,611 outside-target
vertex/normal streams and source metadata against bcf7257bd680921e225d4f129d64a414a7383686. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-vending-and-stocked-kitchen-rack-before-20261117-154016/` contains 1,672 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-vending-and-stocked-kitchen-rack integration: `69439d651409f6cbd335b6864254d487b24c6006`.


Two source-refined families/two original sprites independently parent reviewed. Plant3: glossy strap leaves and tall ribbed beige open cylindrical pot/dark soil,15 finite folded tapered blades and15 actual supported petioles, pale highlights correctly preserved rather than invented flowers. Parent fresh native1/3650/exacttested OBJ/MTL/PNG/currentgenerator identity, actualfront-rear-side/fixedfocus inspected; parent reran32positiveclosedparts/no duplicate/floor0/localUV/source-coldwarm/opaque and31 actual leaf-petiole/soil/pot-floor volume joints plus real pot mouth/soil-floor rays. Own physical-footprint paint recovery, measured589claypixels gain1.25 mean93.37→116.66 vsoriginal117.63/zero clipping/normals intact/noemission. Fixed boundswithin1pixel; baked source castshadow/foliage antialias limits rawalphaIoU.6656. Work-light tower: two separate finite frosted columns/open longitudinal gaps with jointed yellowtripod/redcollars/cable/realstand openings. Parent personally replaced overlyround topcap/header/threebands with finite angular source-fit housing, nestedtopmetal avoids4coincident edges, adjusted lowerhousing reach to keeptrue tube-overlap; round tube/legcrosssections and stand unchanged. Freshnative1/3824, actualallviews/fixedsource inspected; improvedsourceIoU .81462→.82088. Parent actual audit66positiveclosedparts/no duplicate/floor0/sourcecachelocalUV;58 actual strict interior-joint witnesses linkALL66parts to onegroundedgraph,3feet/loadwithinsupporttriangle and3real opening rays pass. Namedheaderjoint witnesses remeasured onactualnewgeometry, preservingstrictintersection tests. Source thinstructure/antialias/bakedshadow/unknown rear and tiny crosssection details explicit; no runtime lighting change or measuredgame performance claim. Builders immediately assignednewdifferentfamilies; Cammyremainsparentfinalqueue/unapproved/uncredited.

Full native loading passes 1,617 bindings, zero unresolved, 1,417,062
triangles, max 4,986, 21 pages and 170.66 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-strap-leaf-plant-and-work-light-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 69439d651409f6cbd335b6864254d487b24c6006. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-strap-leaf-plant-and-work-light-before-20261117-154702/` contains 1,674 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-strap-leaf-plant-and-work-light integration: `fdc115f5b9228117a8759fd0c2f411cf98696818`.


One source-refined family/two original sprites independently parent-reviewed. Wire Mesh Restricted2: real two-sided tapered weathered concrete barrier, finite yellow-black hazardplate, upright rusty pin and actual chain-link field/flat barbedupperband, sourceoppositeEweavedirection retained. Builder corrected initialcoil interpretation toobservedflatupperband, realtwomounttabs ratherthaninventedbackposts, genuineopenwiregaps. Parentfresh native2/5584(2792each), exacttestedOBJ/MTL/PNG/currentgeneratoridentity; actualbothfront/rear/side andfixed-scale originalsource inspected. Parentreran actual232positiveclosedprimitives/226weldedgroups/facing,zero duplicate or unpairededges,842strict positiveinteriorjoints perfacing connect everyprimitive topositive-area floor0; eachmounttab independently plate/concrete and pin/concrete witnesses pass. Actual21mainfield+16upperband airrays perfacing pass. LocalUV/unitnormals/opaque/coldwarm/reverse/sourcehashes/originalprops/alteredsource-rejection andactualexistingmaterialobjects reused pass. EnvelopeIoU .9924/.9759 withboundswithin1sourcepixel; rawpixelmask .6857/.6400 honestlylower becauseoriginalstrokealpha~140/antialiasphase differsfromfiniteopaquesubpixelwires. Hiddenrearpaint/mountcrosssection/finetwistedjunctions conservative, sourceartuntouched. Builderimmediately movedPlant8;parentonlyfinalreviewfixes. No new runtimecode/lighting or measuredgame-performanceclaim.

Full native loading passes 1,617 bindings, zero unresolved, 1,422,626
triangles, max 4,986, 21 pages and 170.66 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-supported-chain-link-barrier-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against fdc115f5b9228117a8759fd0c2f411cf98696818. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-supported-chain-link-barrier-before-20261117-155458/` contains 1,674 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-supported-chain-link-barrier integration: `67017bbb4e2e4464ba7596fa570d4a5bd3a4d27f`.


One self-refined family/four original sprites independently parent-reviewed. Yellow Kings Treasure Box prize vending cabinet: actual shared rounded lower case/finite projecting pale rounded bezel/recessed original illustrated panel, .100pickup well/.030payment pocket/.030beveled latch and20original selectorcaps .004proud. Printed header/instructions/originalJapanese/English graphics retained, no invented products/labels. Known original two side finishes/roofs retained, hidden rearplain. S16+17/E19+18 exclusive2cell ownership, nointernalcaps/duplicatewholes. Parentfresh native4/2088(220/824/220/824), exacttestedOBJ/MTL/PNG/currentgeneratoridentity; actualbothwhole/all4section front/rear/side andfixedsource overlays inspected. Parentreran serialized singleconnectedclosedpositive1044trianglemanifold/facing withbalancededges/zero duplicateworldtriangles, orientedflux<2e-6, independentlyintegratedvolume3.25482144/partitionerror<2.4e-7, actualfloor0positivecontactarea1.3617903. Actual24frontnormalrays/facing verify displaypickup/payment/beveledhousing/all20keys, plus two rounded bezel profile rays verify true inset-return/projection; localUV/unitcurvednormals/opaque/source-properties-images-coldwarmreversefresh/exactidentity pass. SourcefixedIoU .98705/.98403, boundsidenticalS/one Etop pixel. Recoveryseeds limitedphysicalsurfaces/pickupback/housing neutralpaint exclude foregroundfascia/text; nofalsegraphicsinventedbehindhardware orunknownrear. Hiddenrecess/projectiondimensions/mechanisms conservative, sourceAA/viewprojectionlimitsdocumented. Builder immediatelyassignedPlant9; parent finalreview/fixes only. No gameplay/illumination/runtimecodescans or measuredgameperformanceclaim.

Full native loading passes 1,617 bindings, zero unresolved, 1,424,666
triangles, max 4,986, 21 pages and 170.66 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-yellow-prize-vending-cabinet-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 67017bbb4e2e4464ba7596fa570d4a5bd3a4d27f. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-yellow-prize-vending-cabinet-before-20261117-160041/` contains 1,674 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-yellow-prize-vending-cabinet integration: `6db9d22a32deb48268b7071cefe4b8c724a4e55e`.


Four independently self-refined families/ten original sprites parent-reviewed. Metal Locker: source-shaped weathered finite case/dividers/open andcloseddoors/realventslats/openairgaps/hinges/pulls/carrygrips, supported roofspeaker withrecesseddriver/cap/fittings, original footwear/thinroundedsole andactualsourcecloth. Bothknownside/rear/interiorfinishes recovered physicalsurface masks exclude fixture/cloth contamination. Parentfresh6/12858 exacttestedOBJMTLPNG/currentgenerator;3actualwholes/all6sections FRS/fixed and enlarged originalcontents inspected. Parentactualrerun102closedoutwardpositiveparts/facing/no duplicate/floor0/153actualjoints andindependentopenbay/vent/pullclearance/speaker rays, exclusivepartition areaerror~1.35e-6 volume<5.8e-8/sourcecachelocalUV/unitnormal pass. SourceIoU .981996/.963131/.979387; sourcefootwearsubtype/garment/hiddenmiddlebay inference explicit. VendingMachine3: finite redwhite-dotted case/display/pickup pockets/slopedjambs/3shelves/27sourceforms(9/9/9)+27buttons/3clear35alphapanes/roofrails/payment/grillelouvers/inwardtiltedflap+realhinge. Bothoriginalsidewraps andperfacingfrontlabelart retained; unknownrearplainred. Parentfresh2/7448 exactexports/generator; bothactualFRS/truealpha-aware glass andfixedsource reviewed. Reran78positiveclosedparts/93actualjointwitnessesperfacing/all27products+buttons+panes+frame+pickup+case/plinth/supportedrails/control/grille, actualdisplaydepth .05775/pickup .11025/openmouthrays/floor0/localUV/sourcecache pass. FixedIoU .974831/.975506; tinyproductmechanism/hidden depthsconservative. Plant6: eightobservedleafregions+archedstalk, realcurvedperforatedfinite leafshells/fineveins/petioles/sourcewovenplanter/realriminnerfloorsoil/crossrails4feet, originalpaleveins/ownsourcepaint retained. Parentfresh1/4824 exactexports/gen/currentactualpositions-atlasidentity; allactualFRS/fixedsource inspected; reran52positiveclosedparts/54actualjoints onefloorgraph/4feetrays/35leaf-hole rays/openmouth-soil support/40totalprobes/sourcecachelocalUV/unitnormals/opaque pass. PhysicalmaskIoU .8588/raw .8374 inclbakedshadow,2pxcoverage .9887/.9987; original/litmean foliage91.36/90.84,planter99.63/97.29,pixelMAE23.30/15.21honest. Plant7: dense56finitevariegatedmain/crownblades+56petioles/2runners+crowns/14tinyplantletblades, trueopenmetalbowl/soil/4leg-ring-Xbracestand. Parentfresh1/4992 exactexports/gen,actualFRS/fixedsource inspected; reran139positiveclosedparts/no dup/140actualintendedvolumejoints everycomponentfloor-supported/openmouthinnerfloor/4actualfloorfeet/sourcecachelocalUV pass. Source-fitfeet(53,218)(57,228)(78,226)(74,216); measured823sameactualOBJleafpixels84.09source/64.30before/77.43aftergain1.25rolloff,zero clipping/normalsunchanged/noemission. Sourcefine-strands-AA+bakedshadowrawIoU.6130,boundswithin2pixels; hiddenleafdepth/undersides/bowlrear andtinyplantlet anatomy inferred. Everyoriginal/actualsourcefixed andeveryfacing viewed, sourceIDs/properties preserved, no runtimeeffects/scans/gameplay added. Builders immediately receiveddifferentfamilies; Cammyremainsunapprovedparentfinalqueue. No in-game or measuredperformanceclaim.

Full native loading passes 1,617 bindings, zero unresolved, 1,454,412
triangles, max 4,992, 22 pages and 181.29 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-locker-dotted-vending-and-planters-geometry-delta.json` verifies all 1,607 outside-target
vertex/normal streams and source metadata against 6db9d22a32deb48268b7071cefe4b8c724a4e55e. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-locker-dotted-vending-and-planters-before-20261117-161047/` contains 1,674 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-locker-dotted-vending-and-planters integration: `e33f6039397f2381a8374edcd8f360198673742b`.


Two independently self-refined families/two original sprites parent-reviewed. Plant4: seven finite curved split-leaf skins with originalpaledetails and alpha-tested fineapertures, actual visible petioles/branchedstem/finite openribbed brown-goldplanter/rim/innerfloor/recessedsoil/floor0. Parentfreshnative1/2984/exacttestedOBJMTLPNG/currentgeneratoridentity, actualFRS/truealpha-aware/allfoliage-only/fixed-source inspected. Parentreran rawandserialized31positiveclosedparts/no duplicates/unitoutwardnormals/localUV/sourcehash/trim/properties/coldwarmfresh/fullatlasidentity. Actual stem/petiole segmentintersections, rootembeddedsoil/firststem andall7leafroots withvisibleleafalpha, 7actualmaterialcutoutpassagerays and3clearplantermouthrays/floorarea/innerfloor .025 pass. Eachfineaperture usesactualtransparent exportedmaterialoncurvedfiniteclosedleafskin, explicitlynotagenuinelygeometricthrough-hole; allnonfoliagealpha255 and14foliagefields clear+opaque. SourcefixedIoU .9752042 from.8547, originalsourcebbox[27,114,123,229] retained; sourcebakedshadow excludedphysicalgeometry. Plant5:14finitecurvedvariegatedblades/petioles/crown/solidsoil/openwovenbasket withoriginalown-surfacefields. Parentfreshnative1/4120/exacttestedexports/generator; actualFRS/fixedsource inspected. Reran31positiveclosedparts/no dup/unpaired/multipleedges,108strictpositiveinterioroverlaplinks andall30intendedbasket-soil-crown-eachpetiole-itsOWNblade witnesses; fourconceptualsupportpathsgroundedby21actualfloorvertices/area.0482839153/floor0. Sourcecache/reverse/localUV/excluded-scopeguard pass. PhysicalmaskIoU .9067/boundswithin.5sourcepixel; identicalactualOBJleafexposuregain1.08 reducesRGBMAE7.220→5.953over52004pixels/no clippedchannels/emission. Sourceoneview limits leafdepth/hiddenorder/undersides/soil/rearweave; original highlights/AA/bakedshadow cannotbeuniquephysicalmeasurements. Parent removedunusedstandalone scratchreviewsetupfrompromotedPlant4; geometryunchanged. Buildersimmediatelyreceiveddifferentwirefamilies. Plant9needsparentcrown-depthcorrectionandCammyneedsparentanatomyfinish; neithercredited. No runtimecode/effects/scans or measuredgame-performanceclaim.

Full native loading passes 1,617 bindings, zero unresolved, 1,461,236
triangles, max 4,992, 22 pages and 181.29 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-split-and-variegated-leaf-planters-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against e33f6039397f2381a8374edcd8f360198673742b. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-split-and-variegated-leaf-planters-before-20261117-162752/` contains 1,676 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-split-and-variegated-leaf-planters integration: `e4ee253377289a86c83f3ace4e708a90ad391f6a`.


Five families/eight original sprites independently reviewed by parent. KitchenRack actual four native sections/8110 triangles: all two whole facings and four section views/fixed details inspected; parent reran 35 positive parts/facing and 46 actual support joints/facing, five genuine pan mouths with 9mm floors, two ear apertures, no pan-pan collisions, shared-cut UV/normal continuity and source/cache/localUV checks. WireMesh pillar native496tri: four positive closed parts with actual fork/trunk/concrete joints, two hollow 6.5mm pipe walls, floor area .12086483. Wire corner native4120tri: 258 positive parts all supported through 1086 actual triangle-intersection witnesses, 40 aperture and 40 wire hit rays, exact floor/wall plane, no duplicate surfaces. Plant11 native4984tri: 146 positive closed parts/145 intended actual support joints, five spiky crowns with 134 finite leaves on three trunks/two forks, open pot and soil/floor checks; actual all views and fixed source inspected. Source fine-AA shadow limits raw IoU .5337, no misleading match metric. Plant9 parent personally corrected screen-aligned crown shear into genuinely rounded object-space depth while preserving source projection, cleaned transparent-black foliage RGB and trunk-contaminated planter fields, corrected branch positions and added one inferred hidden 3mm support branch for an isolated crown island. Final native4480tri, 160 positive closed parts all supported with 377 actual intersection witnesses, real planter mouth/soil depth .0663 and three floor contacts, source/cache/localUV/current generator versus actual OBJ/MTL/PNG verified. Final actual front/rear/side and fixed overlay inspected: raw physical-source IoU .8767097 with bounds within 1px. Dense foliage represented with finite leaflets and crown mass; hidden shape/branches inferred from one source view. All original properties, trim/source art and four excluded sprite scope preserved. No final fixes returned to builders; their next assignments continue independently. Static/native evidence does not establish runtime placement or measured frame times.

Full native loading passes 1,617 bindings, zero unresolved, 1,482,876
triangles, max 4,992, 23 pages and 203.20 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-cookware-wire-pieces-and-topiaries-geometry-delta.json` verifies all 1,609 outside-target
vertex/normal streams and source metadata against e4ee253377289a86c83f3ace4e708a90ad391f6a. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-cookware-wire-pieces-and-topiaries-before-20261117-170800/` contains 1,676 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-cookware-wire-pieces-and-topiaries integration: `4cd950481a90279ad620c2df79380f0ce974784d`.


Five families/twelve original sprites independently parent-reviewed. Plant10 parent fresh native1/4944tri; exact final generator/OBJ/MTL/PNG and actual front/rear/side/fixed source inspected. Parent reran 340 positive closed parts, 45 branch/trunk and 289 leaf/ownbranch actual intersections plus soil/pot/trunk and all three foldedpanel/pot joints, three actual floor feet enclose load, actual soil .398 versus rim .412 and lower-opening rays pass, no dup/openedges/localUV/source/cache. Used installed Pillow10.2.0/numpy1.26.4 matching export toolchain; disposable Pillow12 changes polygon rasterization and correctly fails raw identity; no tolerance/assertion relaxation. KunKun signs01/02/03 are actual thin printed unframed sheets, preserve original artwork rather than extruding printed figures or text. Parent fresh native nine sections100tri total with exact generator/OBJ/MTL/PNG identity; actual whole/allsections/front/rear/side/fixed-source overlays inspected; source/cache/localUV/properties checks rerun. All three actual geometric backplanes Y=-.5 supported by installed renderer pXYZ-versus-qUV evidence and current JAR SHA; not misplaced at q=-.4375. Direct raw-source placement retains genuine measured lateral overhang, original grid/source-column roles, and positive above-floor/below-storey bounds without registration or Z trade. Each whole one positive closed sheet/no dup/seamcaps/Tjunctions, exact shared normals, exclusivecuts. Sign01 native28/wallarea4.30454818; sign02 native44/rawsourceIoU1.0 eachsectionandwhole/areaerror3.74e-7/printprojectionerror1.43e-14; sign03 native28/36actualthicknessandwallrays/wallarea4.651848075/conservation4.66e-12/rawIoU.99872. Source omits WallOverlay/attached flags for these signs: wallmount, hidden thickness/reverse inferred; supporting wall continuation behind observed overhang required. Original diffuse-lit bright print ceiling limits documented, no emission/false normals; unlit print diagnostic not substituted for actuallit fit. WireMesh Restricted1 native2/6772(3236S/3536E), exact source-end-specific geometry rather than naive facing rotation; parent actual everyview/fixedoverlay inspected, reran actual253S/278Epositiveclosedcomponents and fullygrounded intendedjointgraph, 293/318 intended positive overlap witnesses plus 569/709 actual overlap graph edges, true hollowfork mouths/sourcecachelocalUV/floor/metadata. Parent caught an ambiguous builder opacity boolean checking unused transparent atlas gutters; independently verified every actual generated material field equals its opaque exported atlas region. Actual whole-mesh rays verify all45 main-strand midpoints/facing and191S/217E upper-strand midpoints hit finite wire, with40main+40upper clear-passage rays/facing. No alpha cutout substitutes for mesh holes. Original photo AA/wiretwist highlights not exactly reproduced by finite wires, silhouette rawIoU .7567/.7372 and alphaaware regionalfinish errors honest. Originaltrim/sourceproperties/excluded4scope unchanged; no finalfixes returned tobuilders, no live/save/config/source/map changes or runtimeperformanceclaim.

Full native loading passes 1,617 bindings, zero unresolved, 1,494,496
triangles, max 4,992, 23 pages and 203.20 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-leafy-tree-signs-and-barrier-geometry-delta.json` verifies all 1,605 outside-target
vertex/normal streams and source metadata against 4cd950481a90279ad620c2df79380f0ce974784d. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-leafy-tree-signs-and-barrier-before-20261117-171637/` contains 1,678 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-leafy-tree-signs-and-barrier integration: `80d3ffbcf308125a96f1f57a9699596941bc89e8`.


Six families/twenty-five original sprites independently parent-reviewed. Every frozen generator and exact parent fresh native OBJ/MTL/PNG verified against child independent native exports. Parent personally inspected all original/before/actual front/rear/side images, all multi-cell sections and fixed-source overlays. Parent reran actual source/cache/localUV/native/closure/winding/duplicates/intendedsupport/openings checks in isolated family-parent directories. Plant8 native4848:870 positive closed primitives,379 weldedgroups,869 actual intended positive interior joints root all 662 finite lanceleaves/171sprays/192twigs/14barkpaths through trueopenpedestalurn/soil into positive-area floorfoot. Allfinishesopaque/samplefootprints verified; source groundshadow alpha89 excludedphysical. Plant12 native4472:155 positiveclosedparts154actual intendedjoints connect 127 curved finitefrondskins/woodybranches/petioles/sourcebudroots/soil/openpot tofloor. Fine needle fringe uses exactlytwo shared originalalpha materialfields oncurvedskins;16structuralfieldsopaque. Trueplantermouth+fourmacrogeometricgaps raytested, no claimfinealpha detailisgeometricholes. Plant13 native3618:76positiveclosedparts/75actualsupportcontacts/62curvedlanceblades/fivepaleprimarycanes+sidebranch/sixnodes/openwhitepot andsoil, realbasenick/oppositewall ray andpositivefloorarea.01039586, threeclearintercrownrays; exact ownsurface sampledwhite/bark/leafmaterials. SourcefitIoU.784719 refinedfrom.573, oneviewhiddenleafdepthinferred. FallenLeaves native14/15736:14 distinctsourcegroundpatterns all retained,99closedpositiveleaf/overlapclumps eachwithactualdownwardpositivefloorcontactatZ0, no belowfloor/duplicate/Tjunctions;finite0.6mmboundary andfolds≤8.6mm. Fineinternalfringe/originalfractionalalpha preserved onsource-shaped finite groundcontours, notrectangularcards; installedshaderdither sourcechecked, alphaawareall14fixedIoU.988..9964/RGB2.09..3.04. Ordinary hardalpha previews andactualalpha-awareviews bothinspected;softedgemetricsnotfalse geometriccontourclaim. HospitalSign1 native4/3404:fivepositiveclosed turquoise/medicalgraphiccutoutparts withgenuinecounterholes/exclusive4cellcuts, rearX-.5/front-.475;parentactualfivewallcontacts/fourcounterrays/zerobindingoffsets/sourcecacheUV/wholeclosurepass. Thevialsareoriginalprintedmedicalillustrationonasigncutout, notfreestandingbottles. FinalfixedIoU.986785. HospitalSign2 native4/4128:13positiveclosedglyphparts allhavepositive-areaactualwallcontact atrearX-.5/front-.46875;minZ.0701677 nofloorlift. Fouractualcounterrays, allunitnormals/localUV/exclusive4sections, surfaceareaerror5.366e-8 andsourceprintroundtrip4.236e-6 pass. CorrectEsourceinverse uses256anchor, preservesallobservedlettering/fixtures andbounds. RawfixedIoU.962887;truefinitesilverrim/sourceAAdoesnotmatcheverypixel. Wallmount independently checkedfrominstalledrenderer center+.5/actualgeometric-.5/currentJARhash; source UV reference q notmistakenforgeometry. Unseenreversefinishes/depth/occludedleafrouting conservativeinferences; alpha/glyphAA/bakedshadows/lightinglimits honest. No finalfixes returnedtobuilders; no perframe/runtimecode or measuredgameFPSclaim. Originalmetadata/sourceart/trim/excludedfour unchanged; no live/save/config/source/map/loadlist mutation.

Full native loading passes 1,617 bindings, zero unresolved, 1,530,222
triangles, max 4,992, 23 pages and 209.84 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-leaf-scatters-cane-plants-and-clinic-signs-geometry-delta.json` verifies all 1,592 outside-target
vertex/normal streams and source metadata against 80d3ffbcf308125a96f1f57a9699596941bc89e8. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-leaf-scatters-cane-plants-and-clinic-signs-before-20261117-172422/` contains 1,678 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-leaf-scatters-cane-plants-and-clinic-signs integration: `58dd5a75415fb4fe9e4aa95ece66ca946ef80509`.


Eight families/twenty original sprites independently parent-reviewed. Exact current frozen generators/native-tested OBJ/MTL/PNG identity confirmed in parent fresh exports; parent inspected all original/installed-before/actualfront/rear/side whole assemblies and every section and fixed-source overlay. Reran actualserialized source/cache/localUV/properties, closure/outwardpositivevolumes/duplicates/seams/wallorfloorsupport/opening checks personally. SixKunKunPoster families retain original complete printedgraphics and plainhiddenreverse onfinite thinpanels/paper; no modeledhuman/text or inventedframe/backingbox. Poster1-1 sprites16/17 native20tri;Poster1-2 sprites18..20 native28tri: actualbackY-.5/front-.4921875,floor0/topbelowstorey,exclusivecells,onepositiveclosedwhole each,rawsourcefixedIoU1.0 eachwhole/section;physicallightgamut limits visiblebrightwhiteprint. Poster2-1 sprites8/9 native20,Poster2-2 sprites10..12 native28,Poster3-1 sprites0/1 native28,Poster3-2 sprites2..4 native28: actualsupported1mmpaper rearY-.5/front-.499,floor0/storeyheight2.4494896,exact2/3metrecellwidths,onepositiveclosedwhole each,novisibleinternalcaps/duplicates/Tjunctions,exclusivegridcuts/continuousUVandnormals,actualwallareas4.8989792or7.3484688/floorstripspositive. Sourcefullstoreyquad reflects q=-.4375 UVreference, independentlytracedinstalledMeshBuilder pXYZ actualwall-.5. Preserveoriginalgraphic/scale/physicalwallheight, document measuredraw (+3.936,-1.968)pixel displacementratherthaninventing6.25cmbackingortradingdepth/Z. Registered print diagnosticsseparatelylabeled; notclaimedrawIoU1. Poster2-1 rawwholeIoU.9001/registered.9880;Poster2-2 rawwhole.9209/registered.994819;Poster3-1 registered.992208/MAE.661(original Korean lime/pinktext,notperson);Poster3-2 raw.913724/registered.988480. SourcealphaAA/diffusehighlightgamut constraints explicitlyretained, noemission/false normals. MingChuBillboard native4/280tri: two whole facings each8positiveclosedparts with9actualsupportintersections, twoactualfloorrails/openunderboard+braces/supportedsolidprintedpanel+finiteannularmiterframe/uprights;sourcechef/car/textremainprintedart. OriginalEroles26chefgrid0,1/27vehiclegrid0,0retained. All4section+wholeactualFRS/fixedreviewed,exclusivegridcuts/12pairedUVcontinuousedges/conservedarea7.414e-8/nocaps/sourcecacheopaquechecks;sourcegroundstripeispaintedshadow,notinventedcrossbar. Hiddenreversewood inferred;sourcephotographicAA/lightinglimits honest. DirectorsOfficeCabinet exactrpd4_7 native1/4756: completevignettepaneledcabinet+beveltop/raisedlegs,turnedfloorlampwithrealopenshade/supports/bulb,realopenvase/24finitecurvedleaves/16cuppedmixedblooms/rootedstemsandfinitefloor-sidered-goldcase(originalmarking,identityambiguous). Parentactual113positiveclosedparts/878strictactualoverlapcontacts/threegroundedsupportgroups(106cabinet-vase-bouquet/6lamp/1redcase),sixpositiveZ0feet,actualshadecenteropen/radialwall/vaseinnerfloor/undercabairprobes/sourcecacheUVarea-volume/no dup allpass. FixedsourceIoU.88922 refinedfrom.8595,actualFRS/fixedpersonallyinspected. Woodbarrier3stillneedsparentfinishandCammyanatomyremainsunapproved;neithercredited. Buildersimmediatelyreassigned tootherfamilies;no finalfixesreturned. No live/save/config/source/map/loadlist changes or runtimecode/FPSclaim.

Full native loading passes 1,617 bindings, zero unresolved, 1,535,162
triangles, max 4,992, 23 pages and 209.84 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-wall-posters-billboard-and-cabinet-geometry-delta.json` verifies all 1,597 outside-target
vertex/normal streams and source metadata against 58dd5a75415fb4fe9e4aa95ece66ca946ef80509. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-wall-posters-billboard-and-cabinet-before-20261117-173355/` contains 1,678 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-wall-posters-billboard-and-cabinet integration: `f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b`.


## Refined clocks, coat tree and wall art

Six families /14 sprites independently parent-reviewed after repeated builder refinement. Sign04 retains its direct lossless original graphic on a real 2mm wall sheet, observed lateral overhang and exclusive UV-continuous seam (raw source IoU .99198). Seafood1/2 preserve the continuous original Crab+SeafoodCity lettering, silver bevels/navy finish and wall mounting. Parent actual six-native join is closed two-manifold: 5,672 triangles, 8,508 paired edges, no orientation errors; all 14 positive components contact the wall. The unnecessary unified-generator trial is not integrated. Source IoU .9520/.9491; original per-section ownership stays intact.

Four clock facings preserve wood case/plinth, recessed circular dial, alpha100 arched glass, crown and original rear finishes: 19 positive supported parts per facing, source IoU .9662–.9724. Coat tree has eight curled hooks, two forks, an open-hem draped coat, round floor base and 12 actual support joints; source fit .8705. Locker2 preserves its globe, open tray, 25 supported closed parts and four floor feet. Parent checks cover exact fresh native/OBJ/MTL/PNG identity, closure/positive volumes, intended support contacts and openings, floor/wall placement, original source/cache/local UV behavior. All original facings, whole/section front-rear-side exports and fixed overlays personally inspected. Hidden reverse finishes and attachments where source flags are absent remain explicitly inferred. No animation, emission or source-art edits. The unrelated ornament remains unapproved while the parent restores source-visible faint gold strands. Builder contract now forbids treating alpha128 as an object classifier.

Full native loading passes 1,617 bindings, zero unresolved, 1,549,182
triangles, max 4,992, 23 pages and 209.84 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-clocks-coat-tree-and-wall-art-geometry-delta.json` verifies all 1,603 outside-target
vertex/normal streams and source metadata against f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-clocks-coat-tree-and-wall-art-before-20261117-185419` contains 1,678 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-clocks-coat-tree-and-wall-art integration: `778f4c61d67bee2467d3bdd11056b3ef29b8ce9a`.


## Director's desk, display racks, flower cabinet and sculptures

Six families /14 sprites received independent parent native/geometry/source/visual review after builder refinement. Display Rack1: turned two-shelf case rack with all eight cases, books, ribbed stack, two trophies and real hollow4mm hourglass glass; 118 closed positive components,195 actual support contacts,six grounded posts and all bays/grips/trophy loops/glass rays pass. Source fit .86043. Rack2 preserves crocodilian head with real open jaws/teeth and a physical mounted drip coffee maker with glass carafe, coffee/headspace and empty handle. Its measured source-column ownership X-Y=-.40625,302 opposing cut edges,134 positive components,209 actual supports,six feet and opening/containment probes pass; source whole .90651. All whole/section FRS, fixed and alpha-aware views checked against exact fresh native OBJ/MTL/PNG bytes.

Parent restored eight source-visible finite gold strands on the two-antelope-head wood ornament, reduced radius after supersampled alpha-aware comparison; actual23 positive parts/74 contacts,1384 triangles, floor/horn/head openings pass. Thin source subpixel coverage is retained without invented arrowheads. Parent added conservative unobserved anterior contours to the classical bronze fragment while preserving observed back stance, source bounds,8 positive parts/eight true volumetric intended joins and2896 triangles; raw source fit .93851. Hidden anatomy/materials are inferred.

Flower cabinet: parent rounded observed colored flower cores without extra triangles;2 facings4964 triangles each/264 actual supported positive parts,265 intended overlap witnesses,4 grounded feet,12 actual vase-mouth rays and two pull clearances pass. Source fit .94860/.95303. Desk:6 exact cells14822triangles,133/134 positive closed parts with208/215 actual support contacts and251/257 semantic witnesses, real clear kneehole/hollow banker shade,typewriter and supported raccoon contents; source .8918/.8856. Parent removed a pale source-photo bleed on the high rear crest, substituting clean own-desktop wood; all six serialized vertex/normal streams stayed identical, final native/UV/cache/source/finish checks passed. Source-specific accessory differences and exact original metadata preserved. Hidden reverse construction, blurred tiny details, alpha optics and finite source-edge limits documented. Static checks do not establish in-game placement, pickup, blending or measured performance.

Full native loading passes 1,617 bindings, zero unresolved, 1,589,892
triangles, max 4,992, 25 pages and 224.45 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-directors-desk-and-displays-geometry-delta.json` verifies all 1,603 outside-target
vertex/normal streams and source metadata against 778f4c61d67bee2467d3bdd11056b3ef29b8ce9a. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-directors-desk-and-displays-before-20261117-190650` contains 1,678 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-directors-desk-and-displays integration: `56820f96850c72b7eab23bc4ec03b187c3001471`.


## Reception electronics, wall sconces and cartons

Seven families /16 exact sprites independently parent-reviewed. Every current generator and independently native-tested OBJ/MTL/PNG matched the builder's frozen exports before reviewing actual source/before/front/rear/side and raw fixed-scale comparisons. Original metadata/art/source hashes/cache/local UV behavior preserved.

Carton1: two76-triangle empty hollow cartons with four finite hinged flaps, five positive parts/facing, four actual hinge witnesses, floor .1113m2 and true open mouth, no coplanar overlaps. Source .9589/.9545. Carton2:204tri two angled closed scored cartons, actual broad upper/lower support714/1296 positive slices, two closed positive parts and true floor. Source .9497. Carton3:910tri thirteen individually posed cartons including separate ochre base under blue case and two genuinely hollow top trays;13 positive shells/nine intended support joins/all grounded; original pale rims/prints retained and 4x alpha-aware checked, source .9491. Unknown rear printing is not invented.

Speakers: two1096tri shared physical cabinets, opposite wood finishes, actual through-baffle holes/finite recessed drivers/empty interior, seven positive parts/six intended volumetric joints/facing. Source .9337/.9664. Monitors: two816tri ceiling-suspended CRT/hanger assemblies,14 positive parts/19 actual joints/facing; parent recompiled native PackLoads proof verifies actual upward cap Z2.4494896 with .00318037m2 contact, every part connected to ceiling root. Original static green screen131/21 pixels maxRGBerror1, no emission; real9mm recess and hanger window. Observed noncardinal yaw differences preserved without changing original S/E labels. Source .8980/.9124.

Camera: four2004tri complete camcorder/tripod variants,43 positive parts/54 volumetric intended joints/facing, real carry handle/objective19mm/finder7mm recesses and all observed opposite finishes/blue optic. Parent recompiled native PackLoads floor test verifies three separate downward .006-radius feet/facing, actual heights1.382..1.423. Thin-line strict IoU .585..641 with symmetric one-pixel source coverage91..96%; original painted shadow excluded and inferred finder articulation documented. No alpha-cutoff dismissal of supported pale hardware.

Sconces: four2788tri fixtures with opaque opal globes, real hollow cups/curved arms/oval plate/finial;11 positive parts/10 intended actual overlap joints/six cup rays per facing. Parent recompiled installed edgeQuad→Cooker.emit and PackLoads→Recipe.model→Cooker.models proof in SAME final native basis: all192 back vertices per facing have zero wall-plane error. S/E use own north/west walls; N/W use south/east-adjacent walls. Raw source anchors retained, source .786..853. Missing source attachment flags are not changed; actual map neighbor wall presence/pickup behavior remains unproven. Original lightRGB/switch properties unchanged, no emission or runtime behavior added. All part sections/whole FRS/rawfixed reviewed. Hidden finishes/construction are conservative source-based inferences. These native/static checks do not prove in-game behavior, alpha optics or measured frame times. WoodenFence3 remains unapproved pending parent material correction and is not included.

Full native loading passes 1,617 bindings, zero unresolved, 1,612,898
triangles, max 4,992, 25 pages and 235.08 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-reception-electronics-lights-and-cartons-geometry-delta.json` verifies all 1,601 outside-target
vertex/normal streams and source metadata against 56820f96850c72b7eab23bc4ec03b187c3001471. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-reception-electronics-lights-and-cartons-before-20261117-191801` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-reception-electronics-lights-and-cartons integration: `9c8b7958c92dc94d6d581449bd4e45f57540f6ac`.


## Reception desks, bookcases, tables and stored furniture

Six families /23 sprites independently parent-reviewed through fresh native exports, source hashes/cache/local UV checks, actual front/rear/side sections and complete assemblies, and fixed-scale original-art overlays. Source sprite IDs, original properties and bindings retained. Inferred hidden surfaces remain conservative and source based.

Platform: six sections/4,620 triangles; two whole assemblies each50 positive parts/52 intended actual contacts. Five metal uprights, stepped wooden counter, stone surround, U-shaped rim and shield relief preserved. Parent independently proved every serialized native-assembly vertex and triangle centroid lies on the closed whole-witness surfaces, with matching surface area, no duplicate faces and valid open support boundaries. Source fit .9386/.9331; actual floor and component support verified.

Police reception desk: four sections/4,742 triangles;54 positive parts/66 actual intended support overlaps, .91497 square-unit floor contact. Open staff gap, under-worktop space and fixture head loops retained. Parent reran coplanar/closure/connectivity and six physical cut-plane position/UV/normal seam checks. Whole source fit .96941; section fits .965/.928/.941/.833. Sprite99 owns the complete right overhanging fixture;98 is plain, matching original art. The isolated painted-cut/physical-ownership discrepancy is recorded, without changing IDs or metadata.

Bookcase1: nine sections/9,524 triangles, max1,490, three genuinely distinct stocked E/W/S assemblies.148/88/151 closed positive parts,752 actual support witnesses across the three assemblies, four floor roots each;18 shelf apertures/18 U-grips, two organizer bins and bag-handle openings. Parent corrected texture sampling to true pixel centers and half-texel UV centers, retaining every native vertex/normal. All nine source-owned section cuts and original packages/lid/bag contents preserved. Raw whole fit .901/.898/.905; unlit overlays are geometric evidence, not a claim of lit photometric equality.

Table4: one2,660-triangle model,11 positive parts/14 volumetric intended joints/four floor feet. Pierced heart pedestal, scalloped top, apron, beveled base and curved splayed feet modeled. Parent independently recompiled native PackLoads floor proof for all four pads and .68 height; actual heart-ray opening and350 outward cap triangles pass. Fixed-scale source fit .8995, low-alpha pale foot detail retained using composited source context.

Table3: one2,404-triangle model,21 positive parts/34 actual support contacts/four feet. Turned wooden table with ivory mechanism, upright dark panel, ridged gray header, controls, lever and fastener; no unsupported function assigned. Parent filtered only recovered own-source tabletop and hidden bare wood to remove oversampled blotches. Native vertices/normals unchanged, hardware/controls unaltered. Fresh native validation and fixed/4x-alpha-aware actual comparison pass; geometric IoU .90087, source coverage within two pixels1.0/model .99334. Unknown reverse construction is inferred.

Sundries: two sections/4,352 triangles;86 positive parts,193 actual contacts,23 ground roots. Three folded chairs with pale finite U-frames, six tied bag lobes/knots/tails, edge-on brown folding board and two nested silver frames. Parent reran actual support and opening proofs: mechanism-specific chair probes explicitly exclude foreground bags, while full assembly is separately inspected. Exclusive X-Y=.21875 bag cut has no caps or duplicates. Source fit .79795; unobserved board width and bag rear depth are documented conservative inferences. All whole/section front/rear/side and final fixed-scale views inspected. Static checks do not establish in-game placement, pickup or frame-time performance.

Full native loading passes 1,617 bindings, zero unresolved, 1,639,816
triangles, max 4,992, 25 pages and 241.72 MiB four-mip RGBA.
All 309 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-reception-desks-bookcases-and-tables-geometry-delta.json` verifies all 1,594 outside-target
vertex/normal streams and source metadata against 9c8b7958c92dc94d6d581449bd4e45f57540f6ac. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-reception-desks-bookcases-and-tables-before-20261117-195526` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-reception-desks-bookcases-and-tables integration: `ef931850126667d0dfb876104d87887f17ba53f1`.


## Flag, curtains, swivel chair and reception table vignette

Four families/nine exact sprites independently parent-reviewed, source/metadata untouched. No frozen-family fixes delegated back.

### directors_vertical_american_flag

Fresh first-v1 native export:1 binding/3,352 triangles. Generator/OBJ/MTL/PNG exact identity against latest frozen Luna output verified. Parent reran validate.py:14 positive closed parts/14 actual positive-overlap support witnesses, floor area .09004, continuous finite return-fold seam, real staff-side opening, bounded local UVs, source/cache/reverse generation unchanged. Parent independently compiled NativeFloorProbe against installed Viewpoint and actual native PackLoads→Recipe.model→Cooker.models: grounded0..1.937999964 height,48 downward floor triangles/.090043686595 contact. Full actual front/rear/side, separately supported pole/base/ornament/cloth views, fresh lit fixed zoom and4x coverage-aware source comparison inspected. Source IoU .902386 and exact bounds. Inferred reverse cloth and bird-like finial construction retain source silhouette; source small/blurred. No remaining obvious source-resolvable mismatch. No game/performance claim; no production integration or completion credit yet.


### reception_room_curtain

Fresh first-v1 native load2 bindings/8,152 triangles,4,076 each. Parent verified exact latest generator/OBJ/MTL/PNG identity, reran validate/check/thin_proof on actual parent exports. Five closed positive parts/four actual pin-cloth contacts/facing, zero unsupported groups, real fold relief .0374 and thickness .0025..006, source/cache/UV/opacity checks pass. Parent independently recompiled native loaded cap-area proof AND actual MeshBuilder.edgeQuad→Cooker.emit vs PackLoads→Recipe.model→Cooker.models in the same final renderer basis:72 back vertices/facing zero wall-plane error, all contact caps inside wall patch. Source fit .9838/.9829. Both actual whole FRS, gray front/backlit/edge geometry and fresh4x source-coverage comparisons inspected. Source-supported low-alpha returned edge preserved, no rod or gap invented. Hidden pins/lining construction are conservative inferences; cropped far continuation unknown. No remaining source-resolvable static finding. In-game behavior/frame times not claimed; awaiting integration, no completion credit.


### directors_boss_chair1

Current rounded-arms-v3 independently native-tested4/16,720tri (4,180 each). Parent corrected source raster sampling and UV half-texel centers and modeled rounded arm-cushion roofs while retaining observed width/height. Fresh validate_candidate, actual support and opening probes pass:48 positive closed components/facing, zero duplicates/invalid edges,107 actual triangle support intersections, five grounded wheels/open star spaces, seat gap and6.676mm tuft relief. All four current front/rear/side renders, current section sheet and4x coverage-aware source comparisons on three backgrounds inspected. Actual fixed-scale source IoUs S.8842/E.8956/N.8424/W.8445, source painted shadows excluded as physical form. Actual source and cold/warm/reverse cache/localUV checks pass; source metadata unchanged. Inferred fifth hidden spoke and minor carving/rear construction explicitly limited by low-resolution source. No remaining source-resolvable static finding. In-game placement/pickup/frame times pending. No completion credit until integration.


### reception_room_table1

Fresh first-v1 independent native2/4,520tri,3,234/1,286 sections; currentgenerator/actualOBJMTLPNG byte identity verified before inspecting source/actual whole and both section FRS, whole fixed and4x low-alpha comparisons. Parent reran validator on actual independent serialized assembly:47 positive closed parts/53 actual intended supports with2–3 assembled solid intersections at each witness, exclusive no-duplicate/no-uncancelled cuts, floor0, real under-chair/table gaps, untouched source/context/caches/localUV. Medicine containers/thermos and open handle, supported cloth/folded pieces, actual curved continuous chair frame and distinct lower rails, cream-blue soft container retained. Whole source IoU .8683, section .877/.858. Source small white cap/label boundaries and unknown reverse construction remain conservative inferences. No remaining static finding; no game/performance claim. Awaiting integration with no completion credit yet.


Parent corrected shared actual-OBJ preview sampling: normalized atlas UVs from read_obj now map directly to full texture dimensions rather than receiving a second half-texel/material-rectangle remap. A real OBJ write/read rendered-texture round-trip regression protects this. Pending pack comparisons were regenerated after this correction. Geometry/source metadata/bindings unaffected.

Full native loading passes 1,617 bindings, zero unresolved, 1,672,092
triangles, max 4,992, 25 pages and 241.72 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-flags-curtains-and-reception-seating-geometry-delta.json` verifies all 1,608 outside-target
vertex/normal streams and source metadata against ef931850126667d0dfb876104d87887f17ba53f1. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-flags-curtains-and-reception-seating-before-20261117-200813` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-flags-curtains-and-reception-seating integration: `b2481d713bfc4293ec2898d3f3108eb1fb25d186`.


## Exported atlas preview follow-up

Corrected both individual OBJ and assembled multi-page preview sampling to preserve globally normalized source-page UVs without a second local-material half-texel transform. One actual OBJ write/read render round-trip regression also checks preview_assembly. All310 offline tests and Ruff F821/F823 pass. Regenerated all17 facing/whole comparisons for the last32 committed sprites under `.runtime/model-quality/recent-commits-corrected-assembly-preview`; parent inspected all four PNG pages after the assembly correction. No new visual findings, model geometry, bindings, source data or live changes.


## Boiler cabinets, police flag and cleaning sign

Four families/eight exact sprites independently parent-reviewed and finished. All source IDs, props and artwork preserved; no frozen-family fixes returned to agents.

### police_billboard

Fresh independent first-v1 native4 bindings/1,112tri,278each. Parent verified latestgenerator/OBJMTLPNG exactidentity, reran actual serialized validate on all original sections and bothwholefacings: six positiveclosedparts/fiveintendedactualjoints/twofloorfeet perwhole, noinvalidorientededges/duplicates, exclusiveS/Esourcecolumncuts, area/volumeconservation, actualtwoemptybays/blockingpanel rays, originalsource/cache/localUV unchanged. Parent recompiled nativeFloorProbe: each originalsprite has finite .04759999solearea atnativefloor0 withdownwardnormal, actualmaxheight1.6449999. Allfoursection+twowholeFRS and both fresh4x sourcefixedoverlays inspected with corrected actual-globalUV sampler. Original CLEANING IN PROGRESS artwork and lowalpha metal retained; no shadow cards or replacementtext. Whole rawfit .89663/.87407 including originalpaintshadowomittedfromgeometry. Tube/weldconstructioninferred; no remaining source-resolvable finding. No in-game/frame-time claim. Awaitingproductionintegration/commit, no completioncredit yet.


### boiler_room_device3

Final rectified-paper-v8 native1binding/1,556tri. Parent personally corrected vertically reversed cabinet/paper and bin finishes; rectified paper from its own physical source plane and removed adjoining cabinet paint; repaired inward ribbed cap via outward center-fan triangulation/radial lid UV; preserved finite opaque sheets with real cabinet overlap; sampled hidden metal from the observed side with directional rectangle UV; seated two speaker trim rings into their backing. All38 actual serialized parts are closed, consistently oriented and positive; zero invalid edges/duplicates. Parent actual triangle support graph has130 contacts/all38partsgrounded, including finite radio/cabinet planar seating .03636 atZ.8165 rather than invented penetration. Parent independently compiled installed PackLoads→Recipe.model→Cooker.models floor proof:26 downward caps/.149500534123 totalfloorarea, height0..1.130499959. Final v7/v8 source-finish edits preserve every actual native vertex/normal from that floor test. Fresh actual currentFRS and actual-OBJ fixed source overlay inspected. Original blank papers/pale tabs, yellow four-blade fan/finite thin guard, handled twin-speaker radio, two-door weathered cabinet and ribbed lidded bin retained. Final source/cache/localUV/name rejection checks pass; allsourcepixels/props unchanged. Hidden construction/metal wear is conservatively inferred; no invented radio labels or controls. No remaining source-resolvable static finding; game/frame times untested. Awaitingintegration/commit, no completioncredit.


### directors_vertical_police_flag

Fresh independent first-v1native1/2732; exactcurrentgen/OBJMTLPNGidentityconfirmed. Parentreranvalidate.py onactualparentexport:13closedpositiveparts/12actualpositive-volumejoint witnesses, originalfrontgraphic1633RGBsamplesunchanged, localUV andactualtexel-centerroundtripmaxerror.00000512, coldwarmfresh/sourceprops/capwinding/duplicatespass. Parentcompiled actualnativefloorprobe PackLoads→Recipe.model→Cooker.models:38downwardfloortriangles/.101369527033contact,0.18radius atsourcecenter(.00390625,-.28515625),trueheight0..1.931434155. ActualcurrentFRS/freshfixed/3palehemfringeslight+dark4xcontextinspected. Reargoldshadowstreakremoved bybuilderbeforefreeze. Originalnavycloth/emblem/hem, blackpole andhookedgoldfinial retained; unknownreversecloth/plainnavy andhiddenhardwareareinferences. No remaining source-resolvable staticfinding; game/frame times untested. Awaitingintegration/commit, no completioncredit.


### boiler_room_device5

Final wall-pads-v2 freshnative2/344tri,172each. Initial builder assumed wall-.47, leaving .03 gap to actualwall-.5. Parent preserved visiblecabinet/sourceanchor/bodyfront and addedfour concealed finite standoffsperface extendingto-.5 with .001positivebodyoverlap. Fiveclosedpositiveparts/facing, boundedsource/coldwarmreverse/localUV/exportidentity validated. Parentproved8actualsharedinteriorpad/bodycontacts onserializedsurfaces. Independentlycompiled actualMeshBuilderedgeQuad→Cooker.emit andPackLoads→Recipe.model→Cooker.models SAMEFINALbasis:48backvertices/facingzeroactualwallplaneerror, mountsinsideactualwallpatch and .0064finitewallcaparea. ActualnewwholeFRS andtwo fresh4xAA/sourcefixedcomparisons inspected; sourcefit .94835/.94509 andsourcepixel-centerRGB .97075/.96978retained,opaqueoriginalcontrolgraphics unchanged. Originalreference supports low-relief panel/waisttrim/enamelbody; detailedunresolvedcontrolmarkingsretainedasoriginalsurfaceart. Fourhiddenstandoffs/backhardwaredesigninferredminimalattachment, not sourceclaim. No remainingstaticfinding; game/renderperformanceunproven. Awaitingintegration/commit,nocredit yet.


Full native loading passes 1,617 bindings, zero unresolved, 1,677,512
triangles, max 4,992, 25 pages and 241.72 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-boiler-cabinets-police-flag-and-cleaning-sign-geometry-delta.json` verifies all 1,609 outside-target
vertex/normal streams and source metadata against b2481d713bfc4293ec2898d3f3108eb1fb25d186. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-boiler-cabinets-police-flag-and-cleaning-sign-before-20261117-203110` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-boiler-cabinets-police-flag-and-cleaning-sign integration: `387a28218b36b898ffefb3c4024c4528d0391562`.


## Stocked angle rack and industrial bench

Two families / six original sprites independently reviewed and finished by the parent. Source IDs, properties, artwork and cell origins are unchanged. Every actual whole and section front/rear/side view, fixed-scale source overlay and fourfold coverage comparison was inspected.

The stocked Rack1 preserves its three finite sheet-metal tray shelves, four perforated angle posts, six parcels, two strapped crates, nine folded textile pieces, loose/draped cloth and leather bag with two open handles. Native loading passes four bindings / 13,334 triangles, maximum 3,873 per section. Each facing has 33 closed, consistently oriented positive components, no duplicate or unmatched edges at the actual seven-decimal export precision, and 38 verified intended volumetric contacts. Four posts provide 0.003852 total floor area per whole assembly. The four posts retain genus-16 openings; all four closed straps retain genus 1. Independent actual handle rays verify empty space and both physical arch borders. Parent reran source/property/cache/local-UV and serialized half-texel checks, and area/volume conservation errors remain below 5.1e-9 relative. Independent native PackLoads → Recipe.model → Cooker.models verifies downward floor caps, about 0.001926 contact area per original cell, and maximum height 2.307. Parent corrected the custom actual-OBJ sampler before regenerating the source comparisons. Original S/E parcel and folded-stack variations and source-derived exclusive piecewise cuts are retained; hidden finishes are sampled from the corresponding observed object.

The bench required parent geometry corrections: its initial 0.20-thick cushions were reduced to source-matched rounded 0.07-thick cushions at Z0.37..0.44; the metal frame and legs now support them at Z0.36. The parent recovered the apron from its physical source footprint and measured its Z0.14..0.35 span, removed three redundant overlapping crossrails, and moved the apron behind coincident end-cap planes. Actual exported geometry now has 20 closed, positive, consistently oriented parts, zero invalid edges/duplicates, 48 verified contacts, six grounded feet and three clear under-bench rays. Native loading passes two bindings / 918 triangles. A separately compiled native floor probe checks the original E-facing cell offsets, 18 downward floor triangles and 0.001663115516 contact area per cell, with actual height 0..0.439999998. Cold/warm/reversed/fresh source/cache/local-UV checks pass, and source sampling sorted by name produces identical geometry/material hashes across separate processes using hash seeds 17 and 923. The parent replaced the builder's face-averaged/painter-order fixed preview with actual barycentric textured/depth/normal rasterization and inspected the corrected views. All three original cushion-top finishes remain distinct. Unknown reverse construction remains a restrained source-based inference.

These are offline/native checks; in-game placement, pickup and measured frame times remain untested. Rack2 remains unapproved while the parent corrects its source-owned section split and is excluded from this change.

Full native loading passes 1,617 bindings, zero unresolved, 1,691,380
triangles, max 4,992, 25 pages and 241.72 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-stocked-rack-and-industrial-bench-geometry-delta.json` verifies all 1,611 outside-target
vertex/normal streams and source metadata against 387a28218b36b898ffefb3c4024c4528d0391562. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-stocked-rack-and-industrial-bench-before-20261117-205602` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-stocked-rack-and-industrial-bench integration: `789f367c9fd978fdbe471c321567b0832e4e0219`.


## Source-owned stocked wire rack

One family / four unchanged original sprites independently reviewed and finished by the parent. The builder whole assembly was close, but its half-tile cuts did not match the source pieces. Parent recovered the actual piecewise source boundary from all four original RGBA images: south left is U<=236 OR U+2V<=404; east left is U<=212 AND U-2V<=45. Original IDs, Facing, SpriteGridPos, source pixels and tile properties are retained. Parent clips convex physical faces before triangulation and partitions both boundary planes to preserve conforming assembly edges while meeting the existing budget. No observed holes, wires or stock were removed. Fresh native candidate passes four bindings / 19,436 triangles, individually 4,771 / 4,933 / 4,918 / 4,814.

Parent inspected whole S/E front/rear/side views, all four section front/rear/side views, and fixed-scale whole/individual-source overlays. Each actual serialized assembly has 169 closed consistently oriented positive parts, zero duplicate/unpaired/multiple edges or within-part T junctions, four grounded posts and 1,129 verified component contacts; all parts reach floor through those contacts. Seven stocked packages have direct wire contacts. Eight actual slot rays and four empty-bay rays per facing remain clear. Cut normals agree exactly at 345 south / 346 east shared vertices. Relative area and volume conservation errors are below 8.4e-9. Source hashes/properties, cold/warm/repeated texture cache and all local UV bounds pass. Evidence: parent-source-owned-v5-validation.json, v5-physical-probes.json, v5-t-junction-probe.json, v5-conservation.json, v5-fixed-sections.png, v5-fixed-comparison.png and v5-parent-sections-all-views.png in the parent lane.

A separate native PackLoads -> Recipe.model -> Cooker.models probe verifies the original four cell origins, floor Z0, 28 downward floor triangles and 0.001248002674 contact area per cell, with native height 0..2.140000105. Physical wire decks, perforated angle posts, original cartons, cream-blue cooler and strapped package remain finite geometry. Hidden reverse finishes are restrained source-based inferences. Generation is bounded offline work with no extra runtime hooks/scans. In-game placement, pickup, individual-piece handling and measured frame times remain untested. No live installation, saves or mod lists are changed.


Full native loading passes 1,617 bindings, zero unresolved, 1,710,576
triangles, max 4,992, 25 pages and 241.72 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-source-owned-wire-rack-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 789f367c9fd978fdbe471c321567b0832e4e0219. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-source-owned-wire-rack-before-20261117-210710` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-source-owned-wire-rack integration: `3613d5a4e15329f6e26032237f6230ca9eea084e`.


## RPD crest pictures, leaning ladder and rusted oil drum

Three independently parent-reviewed and finished families / four original sprites.

# Parent approval: framed RPD crest pictures

Parent independently reviewed both original source images and fresh whole front/rear/side exports and fixed-scale 4x source overlays. The builder rail boxes/backing had incidence-4 intersections and all four print-panel side faces wound inward. Parent replaced both rail assemblies with finite closed genus-1 rings, overlapped the backing in depth by 0.01 to avoid shared exterior edges, corrected the four panel-side windings, and recovered the dark mat finish from the actual facing source instead of a flat gray fill. Source IDs, original properties and both wall anchors are unchanged.

Fresh source-finish-v4 native export passes 2 bindings / 176 triangles (88 each). Actual serialized closure checks give four consistently oriented closed positive parts per facing, no duplicate/degenerate/multiple/unpaired edges. The wood and mat rings each retain genus 1. Three actual component contacts connect every part to the wall-supported backing. Actual local rear wall area is 0.86292 per facing. Independently compiled native PackLoads check verifies the rear contact at native Z=0.5 for S and X=0.5 for E with outward wall normals. Source property/hash, local UV, cold/reversed mesh and texture cache checks pass. Fixed source silhouette IoUs remain 0.911/0.916; original low-resolution art and lighting limit edge exactness. Hidden solid wood back construction is inferred conservatively. Every actual source overlay and whole front/rear/side view was inspected after parent corrections.

No remaining static findings. In-game placement, wall behavior, pickup and measured frame times remain untested. Parent owns production integration and Git. No live/save/config changes.


# Parent approval: side-on timber ladder

Parent independently inspected original art, source trim, first actual FRS export, and fixed-scale original-camera render. The initial source texture made transparent black pixels opaque; its bare-rail sample included green wrap and its blue crop missed the label. Parent corrected pixel-center UVs, composited actual source alpha over a wood finish, recovered a bare-rail-only grayscale/weathered strip, sampled the wrap and blue label from their own physical patches, narrowed rail spacing .15 -> .10, reduced the oversized wrap, moved the upper lean Y.75 -> .71 and aligned the blue collar. Base Z.0072 keeps inclined rail corners above the floor while the original two flat pads remain grounded. Source IDs/properties/art/anchor are unchanged.

Latest pose-finish-v4 passes one native binding / 156 triangles. Actual OBJ has 13 positive consistently wound closed parts, no duplicates/unpaired/multiple edges, 19 verified component contacts and both original foot roots; every rung and both fittings reach the floor through real joints. Source/cache/local UV, all 13-shell closure and exact trim checks pass. Separately compiled PackLoads -> Recipe.model -> Cooker.models proves floor Z0, four downward triangles and 0.004499999836 contact area, native height 0..2.047888279. Parent inspected all final actual FRS and full original-camera 4x comparisons. Source silhouette IoU improved .597 -> .671; the source mask includes a cast floor shadow omitted from physical geometry. Source physical rail bounds and cap/collar now closely align, with original low-resolution edge softness retained as a limitation. Seven hidden rungs/reverse details are inferred conservatively from the single source view. No remaining static findings; game placement/pickup and measured frame times remain untested.


# Parent approval: rusted closed steel drum

Parent independently inspected original source pixels and fresh source/actual whole front/rear/side and fixed-scale 4x AA comparisons. Parent corrected the source half-texel UV convention and camera normal basis, replaced separate front/back material smoothing with a continuous actual steel normal field across paint/rust seams, and recovered the inferred reverse paint field between the two physical source silhouette seams. This removes the visible hard color seam while preserving the observed front paint, rusted hoops, lid and capped bung. Duplicate identical front and reverse textures are now shared; unused fitting-center material was removed. Original source/IDs/properties/anchor remain unchanged.

Latest shared-finish-v4 passes one native binding / 934 triangles. The actual OBJ has three closed consistently wound positive components, no duplicate/degenerate/unpaired/multiple edges, two physical support contacts and a grounded body; both fitting steps connect through finite lid/cap contact. Source/cache/localUV checks pass. Native PackLoads -> Recipe.model -> Cooker.models proves floor Z0, 22 downward triangles and 0.178895719061 contact area; height0..0.814000010. Fixed original-camera source silhouette IoU .9583, with one-pixel top difference. All final original-camera and actual FRS views were inspected. Reverse corrosion is a restrained inference using the drum's own observed paint at corresponding physical heights; no labels or lid paint are mirrored onto hidden sides. No remaining static findings; placement/pickup, game lighting and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,711,566
triangles, max 4,992, 25 pages and 247.03 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-rpd-crest-ladder-and-drum-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 3613d5a4e15329f6e26032237f6230ca9eea084e. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-rpd-crest-ladder-and-drum-before-20261118-013127` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-rpd-crest-ladder-and-drum integration: `98d6aa0de3348f8b93dfe2faa136a6ed106f79c6`.


# Parent approval: paired boiler control cabinets

Parent personally rebuilt the cabinet as a closed continuous shell with ten true backed vent mouths, corrected the source positions and counts of indicators/buttons/knobs, added angled toggle levers and corrected the blue equipment finish. Original facings retain their distinct observed control placement. Own-surface steel finish excludes foreground hardware and transparent margins; blue surface samples use the actual final footprint, 323–335 eligible pixels and zero clipped exposure channels. Actual normals remain physical, without emission. Hidden rear steel is restrained inferred finish.

Fresh final-surface-v6 native load: 2 bindings / 4,208 triangles. Both actual serialized meshes have 80 consistently wound positive closed components, no duplicate/unpaired/multiple edges, 88/95 physical contacts and all components connected to the grounded shell. Each facing has ten independently ray-tested open mouths ending at real backplanes 0.012 deep. Native Cooker floor contact area 0.33600003, height 0..1.417777777. Source/cache/local UV repeat checks pass. Final source/actual fixed-camera and front/rear/side views personally inspected; silhouette IoU about .95. Original IDs/properties/art unchanged. No remaining static findings; in-game pickup/placement, lighting and measured frame times remain untested.


# Parent approval: closed military storage crate

Parent rejected disappearing source-alpha sides and invented large handle holes. Rebuilt a source-sized low chamfered solid body, three finite lid boards, four corner reinforcements, six supported thin straps and black clasp fittings. All four cardinal rotations and source anchors are preserved. Original observed finishes map to their corresponding actual faces, with own opaque green paint outside observed art. No transparent RGB is forced into black body seams.

Fresh source-fit-v3 native load: 4 bindings / 1,024 triangles. Each actual serialized model has 20 consistently wound positive closed parts, 33 physical contacts, five floor roots and all parts supported. Native floor area .52932445, height 0..0.349999994. Source/cache/localUV/repeated export checks pass. All four original source, fixed-camera and actual front/rear/side renders personally inspected. Fixed silhouette IoU .924/.924/.935/.928; source bounds within one pixel vertically, exact horizontally. Source baked shadows and tiny indistinct latch details are retained conservatively. Original IDs/properties/art unchanged. No remaining static findings; in-game pickup/placement, lighting and frame times remain untested.


# Parent approval: two-cell office noticeboard

Parent independently regenerated the worker candidate and verified identical OBJ/MTL/PNG/package bytes. The source is a thin noticeboard with printed papers/photos on a finite closed board, with exclusive original grid-cell cuts and no internal duplicate caps. Printed tiny papers appropriately remain surface artwork. Hidden rear brown finish is inferred from the board palette.

Fresh first-v1 native load: 4 bindings / 128 triangles. Assembled S/E each form one positive closed consistently wound shell with no duplicate/unpaired/multiple edges. Native wall probe verifies every section has actual outward backfaces on wall .5, positive contact areas 1.0987/1.3084/1.1845/1.2211. Source/cache/localUV/repeat checks pass. Parent front-print roundtrip has zero RGB error, exact nonzero-alpha silhouette and zero clipped exposure channels for both facings; this metric applies to front print, not inferred edges/back. Both whole and every individual section front/rear/side and source overlays personally inspected. Original source properties/IDs/art unchanged. No remaining static findings; in-game alignment, placement/pickup and lighting remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,716,614
triangles, max 4,992, 26 pages and 250.35 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-control-cabinet-crate-and-noticeboard-geometry-delta.json` verifies all 1,607 outside-target
vertex/normal streams and source metadata against 98d6aa0de3348f8b93dfe2faa136a6ed106f79c6. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-control-cabinet-crate-and-noticeboard-before-20261118-024308` contains 1,682 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-control-cabinet-crate-and-noticeboard integration: `46ee0fdc9a67e7e8f8108ebce25f076d3a1f4859`.


# Parent approval: conference lectern and laptop

Parent independently inspected both original facings, then corrected the backward laptop, closed inverted screen shell, wrong desktop pitch, inverted crown side faces, edge-pinched cabinet, unsupported perimeter rails and microphone, and a rounding-sized door-pull gap. Rebuilt the lid/display and finite keyboard, fitted the source-visible equipment to the final supported worktop, and removed bright foreground pixels from gray laptop finish. Each facing owns stable finishes; reversed build order no longer changes the atlas. The two true open cubbies, sloped crown, back rim, side panel and small microphone are finite geometry. Hidden rear joinery is restrained inference.

Fresh own-gray-v9 native loading passes 2 bindings / 2,080 triangles. Both actual serialized models have 69 positive consistently wound closed components, no duplicate/unpaired/multiple edges, 97/105 actual contacts and all parts connected to one finite grounded plinth. Two independent mouth rays per facing traverse each open cubby and first hit the real back wall at segment fraction .9203125. Native Cooker floor area .237669126435 each, height 0..1.118552804. Source/cache/localUV cold/warm/reverse checks pass. Every original-source, actual front/rear/side and fixed-camera view personally inspected; source silhouette IoU .895/.905. Observed grain is sampled from each facing's own wood; small pixel-level paint/edge differences remain in the low-resolution source interpretation. No remaining static findings. Original IDs/art/properties unchanged; in-game placement/pickup, lighting and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,718,646
triangles, max 4,992, 26 pages and 250.35 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-conference-lectern-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 46ee0fdc9a67e7e8f8108ebce25f076d3a1f4859. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-conference-lectern-before-20261118-025817` contains 1,684 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-conference-lectern integration: `0b091ea42c64f9359a5220d7b5b71bc0e3cb55ca`.


# Parent approval: four-cell library painting

Parent independently rejected the worker's apparent source fit: the model was shifted 64 local pixels, while a second 64 in the source composite masked that placement error. Original individual-camera projection found zero overlap for section0. Parent corrected the real local anchor/half-texel convention and rebuilt one continuous finite board per facing, with source-derived exclusive section cuts, parallel real wall backing and no internal caps or inter-section gaps. The full original S/E art is preserved in its authored order. Physically shaded original print receives bounded exposure compensation with gamut-limited highlights, no emission or altered normals. Hidden backing is a restrained source-palette inference.

Fresh continuous-board-v3 passes native loading: 8 bindings / 144 triangles. Actual assembled S/E each have one closed consistently wound positive shell, no duplicate/degenerate/unpaired/multiple edges. Native loader verifies all eight sections have outward backfaces on wall .5 and positive support areas1.072..2.556. Source/cache/localUV cold/warm/reversed checks pass. Independent corrected whole source-camera silhouettes IoU .99651/.99773; source bounds differ only by half-pixel raster coverage. Independently projected all eight original local128x256 sprites, every whole/section front/rear/side and original-camera comparison were personally inspected. Local source IoUs .888..985 include finite end thickness beyond planar source art; the assembled print matches. Opaque front RGB mean absolute errors .554/.578, with larger edge/highlight outliers up to52/45; these are measured lit-export values, not a zero-error claim. The carved frame remains source print detail on finite frame backing. Original IDs/properties/art remain unchanged. No remaining static findings; game placement/pickup/lighting and measured frame times remain untested.

The proven source-composite origin pitfall is now recorded in the model skill and builder contract and communicated to active builders. Frozen family fixes remained parent-owned.


Full native loading passes 1,617 bindings, zero unresolved, 1,718,758
triangles, max 4,992, 26 pages and 250.35 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-library-wall-painting-geometry-delta.json` verifies all 1,609 outside-target
vertex/normal streams and source metadata against 0b091ea42c64f9359a5220d7b5b71bc0e3cb55ca. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-library-wall-painting-before-20261118-030918` contains 1,684 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-library-wall-painting integration: `5a2e8c3d3f9c436be8bbd3b9df02aba5799c45b0`.


# Parent approval: round water cooler and braced stand

Parent rejected the boxed cooler body, coarse domed jug, floating spigot and open outlet-wall edges. Rebuilt a round white tank with observed shoulder/bands, a flatter source cap and thin rim, twelve finer jug ribs with physical azimuth normals, corrected E spigot orientation and real case connection, and closed annular outlet walls. Reduced bracing and stand width against the original silhouette. Source grime maps onto the actual visible casing; hardware/transparent pixels are excluded. Label-free inferred rear paint joins the two actual observed finish seams at matching physical heights. Real normals and bounded exposure remain; no emission or invented rear labels. Bottle sides use24 segments to keep source-scale curvature with bounded geometry.

Final continuous-paint-v8 native load passes2 bindings /6,864 triangles (3,432 each). Exact serialized geometry/normals equal independently probed cap-rim-stand-v7. Each has28 positive closed consistently wound parts, no duplicate/degenerate/unpaired/multiple edges,51/50 actual contacts and four grounded pads. Both bores have clear actual mouth rays whose first backing hit is .62857143 of the tested segment, depth .01394/.01445. Native Cooker floor areas .000986925353/.000775643803,24 downward triangles each, heights0..1.224670053/1.269474983. Source/cache/localUV cold/warm/reversed checks pass. All final source-scale and actual FRS views personally inspected; source masks .781/.785 include thin stand/low-alpha painting differences; major case/jug bounds are within a few pixels. Hidden stand/rear paint is conservative inference. Original IDs/art/properties unchanged. No remaining static findings; in-game placement/pickup/lighting and measured frame times remain untested.


# Parent approval: source-corner cabinet and open receptacle

Parent independently corrected a mismatch that whole bounds had hidden: carcass front/side widths, top height and bin placement. The cabinet now follows the observed original floor/cap corners; the skewed receptacle follows its own projected lower/rim corners rather than an axis-aligned guessed box. Removed floating alpha skins, hidden duplicate panels and nonmanifold four-box bin corners. Finishes belong directly to closed supported surfaces, retain original gray wear/rust and tan folds, exclude transparent RGB and use bounded physical exposure. Its real shallow interior remains empty; exact hidden liner depth/material are inferred. Small source-owned crops bound texture memory. Cabinet1/2 share the measured shell builder with independent source specs and material namespaces.

Final observed-rust-v8 loads1 binding /64 triangles. Exact geometry/normals equal independently probed source-finish-v7. Actual4 positive closed consistently wound parts,3 physical contacts,grounded base,zero duplicate/degenerate/unpaired/multiple edges. The actual mouth ray first hits floor1.69 at segment fraction .46666667; rim1.81 gives .12 open depth. Native floor area .432128906250,2 downward triangles,height0..1.809999943. Source/cache/localUV cold/warm/reversed checks pass. Original source, final actual whole FRS and fixed-source body/opening views personally inspected; source IoU .9811 and exact overall bounds. Original IDs/art/properties unchanged. No remaining static findings; game placement/pickup/lighting/performance remain untested. A second SHA-verified mod/config rollback was taken before the reopened corner correction.


# Parent approval: cabinet with navy pulls and open receptacle

Parent rebuilt the carcass/receptacle from original observed floor/cap/rim corners, removed guessed door panel divisions, nonmanifold box-wall joins and unsupported invented paper contents. The observed navy handles are real supported standoffs and vertical grips, with measured source positions, lengths, depth/width and pale sampled end caps. Their mounting stems penetrate the closed metal shell and overlap the grips. Shared source-corner shell code keeps the two genuine cabinet variants consistent while their art, geometry specs and texture namespaces stay distinct. Hidden rear and liner depth are restrained inference.

Final observed-rust-v4 loads1 binding /136 triangles. Exact geometry/normals equal independently probed source-pulls-v3. Actual10 positive closed consistently wound parts,11 physical contacts,grounded base,zero duplicate/degenerate/unpaired/multiple edges. Actual mouth ray first hits real floor1.67 at fraction .825; rim1.79 gives .12 open depth. Native floor area .450927734375,2 downward triangles,height0..1.789999962. Source/cache/localUV cold/warm/reversed checks pass. All original source, actual FRS and independent source-camera views personally inspected; source IoU .9570 with exact bounds. Original IDs/art/properties unchanged. No remaining static findings; game placement/pickup/lighting/performance remain untested.


# Parent approval: rust-edged blue-gray cabinet

Parent removed six floating rear rust boxes; corrosion remains sampled finish on finite cabinet surfaces. Corrected the physical front/side width split and foot anchor from the original corner positions, recovered the actual rusted corner seam, and mapped top/base paint onto their real surfaces with the source-camera sampler. The base is a thinner supported folded lip, with observed blue paint/rust instead of a uniform brown skirt. Source-projected front exposure uses real normals; hidden rear finish is restrained inference. No handle or open contents were invented.

Final observed-base-v4 native load:1 binding /100 triangles. Actual7 positive closed consistently wound parts,14 physical contacts,one grounded base; no duplicates/degenerate/unpaired/multiple edges. Native floor area .146891491634,2 downward triangles,height0..1.509999990. Source/cache/localUV cold/warm/reversed checks pass. Original source, every final actual FRS and fixed-camera view personally inspected; source mask IoU .9408,anchor within1–2pixels. Original source IDs/properties/art unchanged. No remaining static findings; game placement/pickup/lighting/performance remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,725,678
triangles, max 4,992, 26 pages and 250.35 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-water-cooler-and-office-cabinets-geometry-delta.json` verifies all 1,612 outside-target
vertex/normal streams and source metadata against 5a2e8c3d3f9c436be8bbd3b9df02aba5799c45b0. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-water-cooler-and-office-cabinets-before-20261118-033956` contains 1,684 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-water-cooler-and-office-cabinets integration: `5267d2d9e619d5eb3fb9fd8496fec72ece7a4338`.


# Parent approval: three measured Art Room portraits

Parent replaced open/disconnected rails, random swatches, a detached backing and coincident rear caps with one continuous source-carved shell per portrait. Raised two-stage frame rings, recessed original prints, finite beveled edges and full wall-contact backing form one outward positive closed component each. Real normal-depth extrusion keeps lateral coordinates fixed rather than shearing along the camera ray. Source corners and openings are independently measured; no print or carved frame is replaced by a generic texture. Actual original-source projection uses the established half-texel convention and real normal shading with bounded exposure, documented per physical face in parent-exposure.json. Hidden backing finish is inferred from the source wood; no emission is used.

Native loading passes 3 bindings /108 triangles (36 each). Serialized topology independently passes positive volume, consistent winding, no open/multiple/duplicate/degenerate edges and one continuous component per model. The installed native loader confirms finite outward wall contact for E axis0 and S axis2 at native0.5, areas .376052115910/.541180342493/.335364477015. Source/cache/localUV cold/warm/reverse checks pass with unchanged source hashes. All source art, actual exported front/rear/side and fixed-scale source comparisons personally inspected. Silhouette IoU .9271/.9121/.9688, source corners within1pixel overall; source antialiasing and finite sides account for residual contour differences. Original IDs/metadata/art remain unchanged. No remaining static findings. In-game placement/pickup/lighting and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,725,774
triangles, max 4,992, 26 pages and 255.66 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-art-room-portraits-geometry-delta.json` verifies all 1,614 outside-target
vertex/normal streams and source metadata against 5267d2d9e619d5eb3fb9fd8496fec72ece7a4338. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-art-room-portraits-before-20261118-042623` contains 1,684 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-art-room-portraits integration: `1a30353c926da5ec7cd12d8aba114ee771f93a03`.


# Parent approval: Art Room timber crate

Parent recovered the true floor/cap corners, long/end aspect ratio, four original facing anchors and floor height. Replaced guessed dark swatches, repeated generic boards and disconnected/floating details with a finite core, fitted lid, grounded corner reinforcement, physically joined side/end runners and narrow raised lid braces. Original visible grain, labels, nails and iron stains remain on their own physical surfaces. Hidden opposing faces are recovered from the other actual source orientations; only the unseen underside and antialiased out-of-art margins use inferred timber paint. Real normals and bounded exposure recover source paint from the original observed face lighting; hidden export faces then receive their own physical lighting, with no emission. Exact serialized vertices/normals match independently probed measured-v3. Geometry remains 204 triangles per facing; texture work is offline only.

Final observed-light-v4 native loader passes4bindings/816triangles. All4 actual serialized models have17 closed positive consistently wound solids,42 true contacts and one grounded root, no duplicates/degenerate/unpaired/multiple edges. Installed Cooker floor probe confirms0..0.573210001 height,2 downward floor triangles and .471699966955 finite contact area each. Source/cache cold/warm/reversed and localUV checks pass. All four source facings, actual exported front/rear/side and fixed-source original-camera comparisons personally inspected. Source silhouette IoU is approximately.96, with original floor/cap/panel corners retained to1–2pixels. Original source art/IDs/properties unchanged. No remaining static findings; in-game placement/pickup/lighting and measured frame times remain untested.


# Parent approval: vertical-board banded crate

Parent replaced generic flat median-colored planks, disconnected bands and invented latch/rivets with the actual source structure: a .5x.5x.7 vertical-board case, worn opaque lid and two slender continuous reinforcing loops. Individual shallow boards penetrate the closed core; both closed annular loops overlap the supported boards. Original source wood grain and gray bands map onto their actual physical surfaces with the pixel-center convention and observed-surface normal exposure. The sole source view leaves the opposite grain inferred from its own unlabelled wood, with real export lighting; no unseen label or latch is invented.

Final measured-v2 native loads1binding/424triangles. Actual serialized proof:32 positive closed consistently wound solids,119 physical contacts,one finite grounded root,zero duplicate/degenerate/unpaired/multiple edges. Installed Cooker confirms0..0.699999988 height,2 downward floor triangles and .238144005352 floor contact area. Source/cache/cold/warm/reverse/localUV checks pass. Original source, actual FRS and fixed-camera source comparisons personally inspected. Source IoU.96038, overall bounds within1pixel. Source art/IDs/properties unchanged. No remaining static findings; in-game placement/pickup/lighting and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,726,714
triangles, max 4,992, 27 pages and 260.98 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-art-room-timber-crate-geometry-delta.json` verifies all 1,612 outside-target
vertex/normal streams and source metadata against 1a30353c926da5ec7cd12d8aba114ee771f93a03. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-art-room-timber-crate-before-20261118-043308` contains 1,684 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-art-room-timber-crate integration: `f247fa096faa51a3139fea83dade97409b6a8ce8`.


# Parent approval: two narrow art shipping cases

Parent replaced the single deep box and floating rails/nails with two independently grounded narrow art cases measured from original front floor/cap corners. Their long edges use the observed physical yaw, finite depth and independent anchors. Each has a closed core, continuous annular front rail with correct outward winding, recessed original panel, joined lid cleats and finite observed clips. The rear case is a distinct real object. The original UP stencil stays on the front case; its actual projected footprint is excluded from rear-case texture recovery. Rear finish is conservative own-source unlabelled timber, with stencil/corrosion pixels excluded and physical grain scale retained. Actual source-plane normals determine bounded paint exposure; no emission or view-ray shearing.

Final wood-only-v7 loads1binding/208triangles. Exact serialized vertices/normals equal independently probed twin-fittings-v5 and native-floor-probed clean-rear-v6. Actual14 positive closed consistently wound parts,18 physical contacts,four finite grounded parts across both cases,zero duplicate/degenerate/unpaired/multiple edges. Native Cooker confirms0..0.955801010 height,8 downward floor triangles and .536238619094 finite contact area. Source/cache/cold/warm/reverse/localUV checks pass; source hashes unchanged. Original art, final actual FRS and fixed-source comparison personally inspected. IoU.9496, overall bounds within1pixel. Original IDs/properties/art unchanged. No remaining static findings; in-game placement/pickup/lighting and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,726,850
triangles, max 4,992, 27 pages and 260.98 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-art-room-narrow-cases-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against f247fa096faa51a3139fea83dade97409b6a8ce8. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-art-room-narrow-cases-before-20261118-044410` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-art-room-narrow-cases integration: `8d487787e54258fd1266e1447a0864bdbb56b68d`.


# Parent approval: three stacked art cases

Parent corrected the source interpretation from two generic boxes to three separate cases: two tall framed crates and a shallow case turned across the top. Recovered individual floor/cap corners, physical yaw, dimensions and supported stack heights from the original art. Each case is a continuous closed shell with recessed front/rear/end/top boards; the two large cases also have finite supported central end rails. Original wood, metal fittings and panel paint land on actual source-facing surfaces. Higher-case silhouettes are excluded from lower-case finish recovery. Hidden rear boards and framing use separate conservative own-source timber tones/grain, with label/corrosion pixels filtered, consistent physical grain placement, real normal lighting and bounded original-view exposure. Hidden rear construction/material detail remains inferred.

Final own-grain-v6 native loads1binding/324triangles; exact geometry/normals match independently probed own-timber-v5. Actual seven positive closed consistently wound components,six physical contacts,one finite grounded root; zero duplicate/degenerate/unpaired/multiple edges. Independent serialized triangle clipping proves finite area at both stack joints:.142224223239 atZ.7016768 and.056709605161 atZ1.326807. Native Cooker confirms0..1.518173456 height,2 downward floor triangles and.468107988184 finite contact area. Source/cache/cold/warm/reverse/localUV checks pass. All original art, actual final FRS and fixed-source comparison personally inspected. IoU.9648,overall bounds within1pixel; no view-ray shearing or per-view fitted thumbnails. Source art/IDs/properties unchanged. No remaining static findings; in-game placement/pickup/lighting and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,727,102
triangles, max 4,992, 27 pages and 261.64 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-stacked-art-cases-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against 8d487787e54258fd1266e1447a0864bdbb56b68d. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-stacked-art-cases-before-20261118-045407` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-stacked-art-cases integration: `d4e230286a68428d6b397233a564835e0a4dc7d3`.


# Parent approval: continuous cloth-covered crate assembly

Parent replaced duplicated generic covered boxes, open cloth panels and incorrect grid anchoring with one continuous volumetric drape across both source cells. Measured original source floor hems on the actual Z0 plane; retained a rounded crown, lower right plateau, genuine pleated curtains and a folded front cape ledge. Corrected oversized crown/waist/hem and repaired angular floor ordering after the native floor probe exposed inward cap triangles. Actual triangle/corner-angle normals preserve soft fabric curvature with explicit splitting only at reversed creases. No emission or invented view-facing normals. Both local meshes own exclusive halves at worldX.5, without duplicate/internal caps; smooth normals and UVs interpolate exactly across the cut.

The original cloth paint maps onto actual source-facing surfaces. Two bounded shared material fields replace per-triangle images; isolated atlas1024x2048 becomes1024x256 (87.5% less allocation) with identical serialized vertices/normals and effectively unchanged source-view color error. Hidden cloth/depth/folds are conservative source-owned fabric inference. White baked-reference highlights exceed physical eight-bit albedo in13509/34872 sampled source RGB channels; compensation is clamped, with real shade.65.. .999 and no emission. Actual source-camera overlap RGB MAE7.95; the remaining highlight and hidden-fold differences are disclosed rather than masked by fake lighting.

Final shared-fields-v12 native loads2bindings/2772triangles (1354/1418). Exact vertex/normal equality to independently floor-probed ordered-floor-v11. Actual whole assembly is one closed positive genus0 shell, volume.741417222875, zero duplicate/degenerate/unpaired/multiple edges. All154 serialized seam edges and endpoint normals match exactly; individual open edges occur only on their shared plane. Installed Cooker confirms both feetZ0,110/114 downward triangles, finite floor areas.537831784617/.563517907355 and heights.932127416/.919083893. Source/cache/cold/warm/reverse/localUV checks pass. Every original source, final actual whole/section FRS and independent fixed-camera comparison personally inspected. Whole maskIoU.92299 and boundswithin1pixel; local partial-sprite masks.831/.878 include the different physical half-cut and inferred folds, with one3pixel cap-edge difference. Original IDs/properties/sourceart unchanged. No remaining static findings; in-game placement/pickup/lighting and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,729,754
triangles, max 4,992, 27 pages and 261.64 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-continuous-draped-crate-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against d4e230286a68428d6b397233a564835e0a4dc7d3. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-continuous-draped-crate-before-20261118-052811` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-continuous-draped-crate integration: `cb39ba9f7403c6c0a070e85200eb371bf1998d3a`.


# Parent approval: weathered pail with lowered wire bail

Parent restored the visible lowered forward bail that the draft omitted, replacing the original installed raised loop with a curved finite wire and two supported annular mounting eyes. Rebuilt the rim, subtle pressed body flutes and beaded inner wall. Replaced alpha/clamped body projection and front-only flat shading with opaque source-owned material fields, genuine curved normals and the correct source-camera facing test. The actual projected wire/eyes are excluded from underlying case paint and filled from bounded opaque own-metal neighbors, so the handle is not painted twice. Hidden rear finish uses an opaque clean body crop; unseen inner wall/floor use their own observed gray/dark metal tones instead of exterior olive paint or a second lighting compensation. The deep empty floor and exact hidden depth are inferred; the visible rim/wall bands and lowered handle are observed. Source IDs/properties/art are preserved.

Final clean-cavity-v4 native loads1binding/1736triangles. Exact serialized vertices/normals match independently support-probed observed-bail-v3. Actual4 positive closed consistently wound components(body,two genus1 eyes,wire),5 physical contacts,one finite grounded body; zero duplicate/degenerate/unpaired/multiple edges. Both eye center holes are clear in actual serialized ray tests. Five clear mouth rays first hit real floorZ.06 at fraction.90769231, depth.442 below the.502 rim, proving an open cavity. Native Cooker floor probe confirms0..0.538999975 height,30 downward floor triangles and.070232490315 contact area. Source/cache/cold/warm/reverse/localUV checks pass. Original source and every final actual FRS/fixed-source view personally inspected; source IoU.95471,exactYbounds andXwithin1pixel. Hidden finish/depth remain conservative inference. No remaining static findings; in-game placement/pickup/lighting and measured frame times remain untested.

Added the proven shared-texture memory guidance to the model skill/builder contract: measure allocated atlas pages, retain physical normals and verify color after shared exposure baking.


Full native loading passes 1,617 bindings, zero unresolved, 1,731,270
triangles, max 4,992, 27 pages and 261.64 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-lowered-bail-pail-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against cb39ba9f7403c6c0a070e85200eb371bf1998d3a. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-lowered-bail-pail-before-20261118-055953` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-lowered-bail-pail integration: `ff8f4f2b61246cc347cabf23a3f27f48337eda51`.


# Parent approval: continuous freestanding city signs

Parent rebuilt the thin board with normal-only thickness, eliminating the draft's view-ray-sheared rear, corrected the east seam using measured source half-pixel alignment, fixed padded source UVs and post-grain axes, and replaced mirrored label fragments on the back with conservative opaque own-green paint. A single measured pale-paper gain preserves source antialiased lettering that independent channel clipping erased. Actual outward normals and native lighting remain intact. Original front print, IDs, artwork and properties are unchanged; unseen rear finish and board thickness are inferred. Painted source ground shadows are not geometry.

Final legible-print-v6 loads4bindings/88triangles. Each actual serialized whole sign has3 positive closed components(board plus2posts),2 real board/post contacts and2 finite grounded feet; zero duplicate/degenerate/unpaired/multiple edges. Each native Cooker section has2 outward floor triangles and approximately.00616 contact area; heights2.201989412(S),2.194079638/2.155806303(E). Exact final vertices/normals match independently probed thin-panel-v5. Source/cold/warm/reverse/cache/localUV checks pass. Personally inspected original, actual whole front/rear/side and all4 fixed-scale section overlays. Whole source IoU.938736(S)/.916899(E), board bounds within1pixel; bottom difference is the excluded painted ground shadow. No remaining static findings. In-game placement, pickup, camera appearance and frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,731,182
triangles, max 4,992, 27 pages and 261.64 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-continuous-city-sign-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against ff8f4f2b61246cc347cabf23a3f27f48337eda51. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-continuous-city-sign-before-20261118-063912` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-continuous-city-sign integration: `527615ee0c21177bb1918da9815918af0ad72819`.


# Parent approval: beveled wall badge and raised medallion

Parent replaced the draft's camera-ray depth extrusion with real wall-normal thickness, added a continuous beveled ornate perimeter and tapered substrate, corrected half-texel source UVs and lit brass exposure, and rebuilt the medallion lip in the physical wall plane. Corrected inward torus winding. The original engraving remains exact source artwork; hidden rear, shallow thickness and relief depth are conservative inferences. The artwork does not resolve individual embossed letter outlines. Actual plane-light compensation clips1.03%/1.61% of opaque source RGB channels(S/E), measured and disclosed in parent-exposure-limits.json; no emission or altered normals. No invented text or decal transparency; source IDs/properties/finishes remain intact.

Final tapered-body-v5 native loads4bindings/4368triangles. Each serialized assembled facing contains2 positive closed shells(beveled plate and genus1 medallion lip) with a verified real intersection; zero duplicate/degenerate/unpaired/multiple edges. Wall backs are exactly sourceX/Y=-.5: actual native loader confirms outward finite contact for all4 sections, contact areas .373369657526/.404540481518(S) and .367798808318/.410283773674(E). No floor furniture interpretation. Source/cache/cold/warm/reverse/localUV checks pass. Original full canvases, whole actual front/rear/side, all4 serialized section views and fixed source overlays personally inspected. Whole fixed IoU.961269(S)/.962793(E), section IoU0.967905/0.925451/0.967937/0.922952(see exact per-section receipts); outer discrepancies at most2pixels on visible filigree/edge thickness. Original facings preserve their own source material. No remaining static findings. In-game placement, pickup, wall appearance and measured frame times remain pending.


Full native loading passes 1,617 bindings, zero unresolved, 1,735,534
triangles, max 4,992, 27 pages and 261.64 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-beveled-police-badge-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 527615ee0c21177bb1918da9815918af0ad72819. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-beveled-police-badge-before-20261118-064453` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-beveled-police-badge integration: `8c4de587bdae9615a9e16eb5da902b97e10a418c`.


# Parent approval: two finite irregular wasteland boulders

Parent replaced the thin screen-facing draft forms with substantial three-dimensional stone bodies, retaining the taller left crown ofRock5 and lower right ridge ofRock6. Refit physical width, vertical profile and ground position without camera-ray depth shearing. Added finite floor footprints, correct padded half-texel material coordinates and source-facing paint. Replaced mirrored full-object rear paint, repeated checkerboard grain and stretched edge texture with a bounded opaque own-stone field, projected by the actual dominant physical surface axis. Only opaque source stone seeds fill unseen field margins; cast shadows do not add geometry. Hidden depth, backside grain arrangement and underside remain inferred from the one original view. Source IDs, properties and pixels unchanged. Verified full-build private _GridCells/_GridBounds enrichment is ignored only for the strict source-properties identity comparison; actual source-property changes still raise, and the enriched call produces identical geometry. Shared generator reproduces both reviewed individual meshes, normals, UVs and image bytes exactly; no added runtime work.

Final bounded-stone-v10/combined-v1 native loads2bindings/432triangles(216each). Actual serialized shells are single closed positive genus0 volumes; zero duplicates, degenerate/unpaired/multiple edges. Actual floor caps18 outward triangles each, areas.234666986653/.340720385439. Native Cooker proves exact floor0, heights.577245712/.448677897 and finite native contact areas.234666979855/.340720390529. Source/cache/cold/warm/reverse/localUV checks pass. Personally inspected original source, all final actual front/rear/side and fixed-scale source pairs. Source bounds differ at most2pixels, IoU.869595/.854148 including painted shadow/edge differences. The broad observed silhouettes and distinct crown positions are retained; small source contour and unobserved rear-shape uncertainty remain disclosed. No remaining static findings. In-game placement, pickup and measured frame times remain untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,735,774
triangles, max 4,992, 27 pages and 262.97 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-solid-wasteland-boulders-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 8c4de587bdae9615a9e16eb5da902b97e10a418c. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-solid-wasteland-boulders-before-20261118-065505` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-solid-wasteland-boulders integration: `4df0ea820dd0567684d702a27fd1e1f1fb457330`.


# Parent approval: opaque office copier with real paper cavities

Parent rebuilt the source-masked draft into opaque geometry. Refit cabinet width/depth/cover corners, enlarged the paper bay to the actual source opening, modeled a sloped open receiver and its separate thin projecting guide, restored both right-side trays, built a sloping feeder with a physical throat and supported paper fins, and replaced the raised green control box with a source-shaped sloped white bezel. Forward molded feet follow the source positions rather than guessed cabinet corners. Removed fully hidden duplicate rubber pads. Corrected cavity wall winding; edge valence2 and positive total volume had missed reversed surfaces in the draft. Own-source cream/brown fields exclude foreground feeder, basket, guide and control pixels from underlying paint. Hidden rear/underside, exact cavity depths and concealed support are restrained inferences. Source IDs, properties and artwork preserved.

Final molded-feet-v15 native loads1binding /762triangles. Actual serialized geometry has17 positive closed parts,18 physical contacts and4 finite floor roots; zero duplicate/degenerate/unpaired/multiple edges. Native Cooker verifies exact floor0 and1.154999971 height, 16 outward floor triangles and0.055100002044 contact area. Ray checks pass through the real basket mouth to its sloped inner floorZ.203390808, through the paper bay toY.2675 and through the feeder throat toZ1.038. Source/cache/cold/warm/reverse/localUV checks pass. Original, actual final front/rear/side and fixed-source pair personally inspected: IoU.908010, source bounds7,119..122,249 versus actual7,119..123,247 (painted shadow excluded); measured case, tray and foot corners retain the observed source pose. Real normals retained; no emission. Exposure diagnostic over all opaque original channels records16.42%/10.97%/0% exceeding gamut at X/Y/Z gains; this is a conservative whole-source diagnostic, not a per-face exact print claim. Small baked-shading/edge-contrast and hidden-surface uncertainty remain disclosed.

Cropped the shared projected fields to their used source regions: isolated atlas1024x1024→1024x512,50%allocated pixel reduction. Added the demonstrated directed-edge/cavity-winding requirement to model instructions. No remaining static findings. In-game placement, pickup, appearance and measured frame times remain pending.


Full native loading passes 1,617 bindings, zero unresolved, 1,736,500
triangles, max 4,992, 27 pages and 262.97 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-opaque-office-copier-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against 4df0ea820dd0567684d702a27fd1e1f1fb457330. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-opaque-office-copier-before-20261118-072419` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-opaque-office-copier integration: `ab9214c04677ac6930258054f688d62d50655cc1`.


# Parent approval: office wood counter with real leaning file and binders

Parent corrected the misleading Lockers2 draft interpretation from its actual source: a wooden counter with stacked papers, a leaning red file, two upright navy binders and a cream parcel. Draft binder geometry projected onto the wrong side of the tile and its blue detail was printed on an oversized parcel. Rebuilt those as separate correctly placed volumes, narrowed/repositioned the parcel, modeled a closed leaning page block with red cover and its observed pale rear leaf, refit the paper stack and slender ground feet, and removed a fully hidden lower rail. The file is actually supported by its rear leaf and the countertop. Replaced samples outside the physical source silhouette and the alleged navy crop(which was brown); sampled true navy/pale paper/wood/cardboard patches. Underlying wood fields exclude foreground contents with a small border and retain only own wood-colored samples. All surfaces are opaque; exact source art is not used to hide wrong silhouette geometry. Hidden rear finish, rear-leaf depth and underlying tabletop grain are restrained inferences; the latter uses own front grain matched to observed clear-top color. Source IDs/properties/art remain unchanged.

Final own-paper-v7 native loads1binding/204triangles. Actual serialized17 positive closed components,14 real support contacts and4 finite floor roots; zero duplicate/degenerate/unpaired/multiple edges. Native Cooker confirms floor0, height1.129999995,8 outward floor triangles and.014399999356 finite contact area. Source/cache/cold/warm/reverse/localUV checks pass. Personally inspected original, final actual front/rear/side and fixed-source pair. Whole source bounds0,140..93,254 versus actual0,140..92,253; IoU approximately.898, with original painted ground shadow excluded from geometry. Corresponding paper, box, cap and feet anchors were measured independently of fitted previews. Real normals retained, no emission; source-facing paint has bounded native-plane exposure compensation, whose lightest paper highlights can clip. No remaining static findings. In-game placement, pickup/container use and measured frame times remain pending.


Full native loading passes 1,617 bindings, zero unresolved, 1,736,692
triangles, max 4,992, 27 pages and 268.28 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-office-counter-contents-geometry-delta.json` verifies all 1,616 outside-target
vertex/normal streams and source metadata against ab9214c04677ac6930258054f688d62d50655cc1. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-office-counter-contents-before-20261118-074801` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-office-counter-contents integration: `0366a37fe77c0aabd89d1423bcacc18d5c745971`.


# Parent approval: closed gilt portrait bodies and recessed print

Parent replaced the draft's one-sided alpha sheet, approximate separate rails/bosses and cleats with a source-contoured finite gilt body, real beveled perimeter, continuous raised inner lip and opaque original portrait. Rear construction is a plain own-gilt-toned backing tapering to the actual wall plane; it does not mirror the portrait or leave an empty rear. Depth changes follow the physical wall normal. Split weakly simple source-contour touches before extrusion: coincident contour vertices had produced four-use edges despite loading successfully. Tiny antialias-scale contour artifacts are regularized; source does not establish rear carving or exact moulding depth. Source metadata lacks explicit wall-attachment semantics; this is a render-only wall-art interpretation, with no gameplay/property changes.

Final separate-scrolls-v3 native loads2bindings/2744triangles. Each actual serialized facing has2 positive closed parts(body and genus1lip),1 real intersection and a finite wall-root backing; zero duplicate/degenerate/unpaired/multiple edges. Actual native loader confirms outward wall contacts: S214faces/1.302541410938area, E230faces/1.307385356093area at native+.5. Physical rays pass the inner window to retained print plane-.454,10mm below the highest lip. Original-photo footprint clipping measured.96085%S/10.40213%E with real normals and no emission; physical native diffuse lighting limits the brightest E backdrop highlights. Source/cache/cold/warm/reverse/localUV checks pass. Original and final actual front/rear/side plus both fixed-source views personally inspected: IoU.984678S/.968389E, bounds within1pixel. Hidden rear form and fine carved relief remain conservative inferences. No remaining static findings. Actual placement/pickup/lighting and frame times remain untested.

Extended the rolling tracker to show each family's model pack and all pending parent findings. Freed builders now own separate Erika’s Tiles families while parent Raccoon City reviews continue; draft work is still uncredited.


Full native loading passes 1,617 bindings, zero unresolved, 1,739,428
triangles, max 4,992, 27 pages and 268.28 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-closed-gilt-portrait-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 0366a37fe77c0aabd89d1423bcacc18d5c745971. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-closed-gilt-portrait-before-20261118-082400` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-closed-gilt-portrait integration: `38fe6f7a20398f77f1532c363cccfdaa06614fb5`.


# Parent approval: source-contoured carved and gilt portrait frames

Parent rebuilt both portrait families from draft photo-alpha rectangles, inaccurate openings and detached/thick frame boards. Each facing now has a closed source-contoured beveled body, continuous raised inner moulding, recessed original print, own observed edge tone and inferred plain rear backing tapering to the wall plane. Depth follows the physical wall normal. Measured photo apertures preserve the full portraits; DingZhen E no longer cuts across the picture. Wood/gilt finishes are sampled from each source independently. No source/ID/gameplay/property changes.

All original canvases, four actual-export front/rear/side sets and all four fixed-source comparisons personally inspected. Native isolated build4bindings/4096triangles, all local UV/source/cache/reverse checks pass. Each actual serialized facing has2 positive closed parts, zero degenerate/duplicate/multiple/unpaired edges, one actual physical contact and finite outward wall root. Native wall areas S54=1.453027132885,E55=1.452219776798,S62=1.384242875995,E63=1.326438272247. Physical rays through all inner windows reach retained print plane-.454 below highest lip-.444. Fixed source IoU .984573/.992781/.991376/.985770, bounds within1pixel. Own-photo RGB clipping2.304%/14.809%/2.589%/9.137% with actual normals and no emission; brightest print highlights are diffuse-gamut limited. Shared explicit frame helper retains previously approved XianBei and all four scratch exports exactly: vertices/normals/UV/material names/image bytes verified equal. Hidden rear construction and fine carving depth inferred. No remaining static findings. In-game placement/pickup/lighting and frame times untested.


Full native loading passes 1,617 bindings, zero unresolved, 1,743,508
triangles, max 4,992, 27 pages and 268.28 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-carved-portrait-pair-geometry-delta.json` verifies all 1,613 outside-target
vertex/normal streams and source metadata against 38fe6f7a20398f77f1532c363cccfdaa06614fb5. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-carved-portrait-pair-before-20261118-083745` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-carved-portrait-pair integration: `88990abc02201a02a3af8c4e03bd6c47631dcb19`.


# Parent approval: clinic boards, arrows and finite turned posts

Parent replaced the draft's square sloped shafts, rectangular lower boards, alpha-painted solids and misplaced caps. Measured actual upper plank outlines and pointed lower direction boards, modeled finite thin wood thickness along the physical normal, shaped two turned wooden posts per facing with worn pointed caps, true smooth geometric post normals and real ground disks. Both actual boards intersect both posts. Retained original wording/arrows/nails/weathering on opaque source-owned front fields, corrected pixel-center UVs and normal-dependent post exposure, excluded board foreground pixels from underlying post paint, and sampled own wood for inferred rear finishes. Source properties/art/IDs unchanged. Exact rear construction and fine worn edge form remain conservative inference.

Final848triangles across2bindings. Each actual serialized facing has4 positive closed consistently wound parts,4 physical contacts and2 grounded roots; no degenerate/duplicate/unpaired/multiple edges. Native Cooker floor passes28 downward triangles/facing, area.011321304632S/.011321304182E and heights1.608294249/1.649221182. Original source, actual FRS and fixed-source comparisons personally inspected. Fixed silhouettes .904599S/.878751E, all bounds within1pixel; slightly different painted/smooth post edges and worn plank contours remain a source-raster limitation. Printed-board gamut clipping .5948%S/.6131%E, physical normals/no emission. Source/cache/cold/warm/reverse/localUV pass. Actual geometry and normals match support/native-probed v7 exactly after hidden-grain-only refinements. No remaining static findings. In-game placement/pickup/camera appearance and measured frame times pending.


Full native loading passes 1,617 bindings, zero unresolved, 1,744,268
triangles, max 4,992, 27 pages and 268.28 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-clinic-direction-signs-geometry-delta.json` verifies all 1,615 outside-target
vertex/normal streams and source metadata against 88990abc02201a02a3af8c4e03bd6c47631dcb19. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-clinic-direction-signs-before-20261118-085132` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-clinic-direction-signs integration: `975d2d214d63ae4cfc28fd105420643d5931e4be`.


# Parent approval: continuous six-cell Solar Energy wall logo

Inspected all six original canvases and complete composite: Sign1 and Sign2 form one Raccoon Solar Energy logo. Parent replaced draft Sign1 coarse 3pixel block contours, screen-ray sheared thickness and incorrect UV convention; corrected Sign2 half-tile wall gap and independently built family seams. Reconstructed the complete six-cell lettering/mascot/panel/cables from supersampled source contours with real counters, finite normal-only depth(frontY-.475/backY-.5), opaque own-source print, observed pale edges and inferred neutral backing. Partitioned the continuous geometry exclusively at the actual source trim joins(U124+64*i), retaining original per-family three-cell grid metadata and IDs. No duplicated full-object sections or internal cut caps. Rear construction/thickness are inferred wall-logo relief; no backing board or unsupported stand invented.

Final source-seams-v2 native6bindings/8784triangles, each below5000; whole actual export5 positive closed consistently wound parts,14 total genus/counter openings, zero degenerate/duplicate/unpaired/multiple edges, each component has finite outward wall root. Actual normal ray tests through14 original counters/cable windows all clear. All six native sections have outward contacts at wall+.5, areas1.438060058287/1.061464794789/.803375475086/.653822056953/.681260581429/.367189142778. Source/cache/cold/warm/reverse/localUV pass. Full original source, both family comparisons, every actual section FRS/fixed-source pair and complete actual front/rear/side/fixed assembly personally inspected. Whole fixed-source silhouette .990027 with exact bounds. Section IoUs .996065/.988265/.987740/.985187/.982374/.974395; a tiny source29 top-edge sliver is produced by the neighboring section's physical edge in the closed assembly. No missing whole-logo pixels at that seam. Original bright yellow/white artwork is diffuse-gamut limited: approximately32.07% source-footprint RGB channels clip at physical .79 shade, overlapRGB MAE10.03. Retained real normals and no emission; do not claim exact photometric equality. Unseen backing finish inferred. No remaining static findings. In-game placement/pickup/camera appearance and measured frame times pending.


Full native loading passes 1,617 bindings, zero unresolved, 1,753,028
triangles, max 4,992, 27 pages and 268.28 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`raccoon-refined-continuous-solar-logo-geometry-delta.json` verifies all 1,611 outside-target
vertex/normal streams and source metadata against 975d2d214d63ae4cfc28fd105420643d5931e4be. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/raccoon-refined-continuous-solar-logo-before-20261118-085959` contains 1,686 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live23726e0.

Approved refined-continuous-solar-logo integration: `a78e2c46fa5feb3049329096019ba89586d61848`.


## Boiler-room machinery and Friendship Hall

Reviewed 12 families and all 23 original sprite bindings. The boiler group now
has a rolling chair, framed yellow drums, a four-cell pipe manifold with
green control banks, wall controls and vents, two barrels with scrap, and
the wood worktable and office desk. The Hall group has a wooden armchair,
a framed tabletop easel, a brass vase with modeled stems and petals, and a
bronze unicorn with a stepped pedestal. Paper, books, switches, pipe bores,
caster housings, and supporting feet use finite geometry.

Reviewed the original artwork, exported front, side and rear views, and fixed
placement views for each variant. Adjusted the easel's location and scale,
matched steel and bronze finishes more closely, and removed extra uprights in
the pipe manifold. The fixed-camera overlap across 17 scenes ranges from
0.40 to 0.75. The compact wire runs, statue musculature and hidden faces are
approximations. Cast shadows in the source sprites remain lighting details.

Both isolated exports passed the actual native loader. All 17 assembled scenes
have closed outward geometry and physical support. The source test rejected
168 altered crop, metadata, or source-set inputs and reproduced the same
geometry and paint in reverse order. Family preview and pack export now call
one source-texture sizing function, which preserves the established pack
budget. Exact packed verification matched 86,144 target samples and
1,749,848 samples from the other 1,594 assets, plus 112 samples at rounding
boundaries after normalization. The atlas uses 27 pages, the same as the
previous pack. In-game placement, pickup and measured frame times are pending.

The native pack passed all 1,617 bindings at 1,778,656
triangles, with a 4,992 triangle maximum and 27
shared atlas pages. The four-mip unpadded budget is 268.28 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-boiler-and-hall-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-boiler-and-hall-before-20261120-053356` holds 1,686 verified mod files
and 7 verified configurations.

Approved boiler-and-hall integration: `c2213c7489a52e4b7938990548528b779d4e15d0`.


## Signs, flags, standing boards, and placeable furnishings

Reviewed 36 families and 95 sprite variants. Joined original sign and wallboard
artwork across its original tile seams. Gave display lettering real depth and
open counters, and each paper decoration a finite backing. Both styles of
standing board have continuous frames and grounded feet. The rolling
whiteboard's panel dimensions were corrected against the original S and E
source crops. Flags have folded cloth, supported staffs, and fitted bases or
mounting hardware. Corrected the reverse of the USA flag so the stripes and
stars remain visible from behind. For several flags and signs without explicit
facing or wall attachment metadata, the mounted geometry follows the source
artwork and inferred mounting points. Existing tile metadata is preserved.

Reviewed both original and actual exported views of the seating, reception
tables, shelves, fixtures, timber barricades and wall-mounted taxidermy. The
deep reception desk has fitted rails, a two-sided notice board, paper and
small accessories across its original sections. Existing source patterns
remain on the upholstery and shelf contents. The opposite view of the mounts
and hidden hardware use sampled finishes and conservative inferred shapes.

All 68 actual exported scenes have closed outward geometry and physical
support. Guard tests rejected 840 changed source crops, metadata and missing
source pieces. Geometry and textures reproduced identically in reverse
order. Exact packed verification matched 277,268 target samples and 1,766,735
samples from the other 1,522 assets, plus 6,765 normalized samples at texture
rounding boundaries. The atlas now uses 30 pages and about 286.88 MiB of
unpadded four-mip textures. In-game placement, pickup and frame times remain
pending. The progress table shows the in-scope Raccoon City denominator and
keeps its four omitted variants in the scope list.

The native pack passed all 1,617 bindings at 1,865,864
triangles, with a 4,992 triangle maximum and 30
shared atlas pages. The four-mip unpadded budget is 286.88 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-displays-and-furnishings-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-displays-and-furnishings-before-20261120-055111` holds 1,686 verified mod files
and 7 verified configurations.

Approved displays-and-furnishings integration: `993d40b43669e966629fd551fee230e11c916913`.


## Office seating, library furniture and workroom storage

Reviewed 12 families and all 24 variants against their source sprites. Three
office swivel chair styles now have fitted upholstery, armrests and grounded
caster wheels. Four library chair facings use the original solid and open
backs. The sloped library writing desk has joined trestles, individual pages
and a rounded green shade on the banker lamp. The low drawing-room platform,
rolling tool cabinet and wheeled bookshelf have modeled supports.

Reviewed the two utility carts, cleaning tools, open cartons, and both cells
of the wood wardrobe. The four safe facings use bolted hinges and raised brass
lock and dial hardware. The shelves, cabinet sides, drawer backs and fabric
undersides use finishes sampled from the same source family or subdued
inferred colors. The original reference silhouettes and artistic details
match most closely from the source-facing camera.

All 21 assembled OBJ scenes have closed outward geometry and physical
support. Guard tests rejected 186 changed crop, property and source-set
inputs and reproduced the same geometry and materials in reverse order.
Exact packed verification matched 54,780 target samples and 1,864,324
samples from the other 1,593 bindings. A further 80 neighboring samples
matched after normalizing atlas rounding boundaries. Native checks covered
the full pack. In-game placement, pickup and measured frame times remain
pending.

The native pack passed all 1,617 bindings at 1,882,664
triangles, with a 4,992 triangle maximum and 30
shared atlas pages. The four-mip unpadded budget is 286.88 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-seating-storage-and-fixtures-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-seating-storage-and-fixtures-before-20261120-055850` holds 1,692 verified mod files
and 7 verified configurations.

Approved seating-storage-and-fixtures integration: `ac382eabd1e6af69c61fadda2c715d948773ee58`.


## Conference worktops, office fixtures and site props

Reviewed 15 families and 55 source variants. The five conference assemblies
now carry the original papers, cabinet hardware and notices across continuous
table frames. The scenes include a lined open case, pinned display board,
archival binders, a floor fan, beverage cups, files and a desk phone. Thin
items are seated on supporting surfaces. The archival carton and briefcase
retain their physical openings.

Reviewed the copper and frosted-glass wall sconces, Stars office award
displays, guitar with its floor stand, carved library table with lamp, and
West District executive desk. The garage tank has closed ends and two fitted
saddles. The globe stand, timber barricade and cast-iron bench retain the
source's visible shape and material groups. Several thin attachments, back
faces and temporary fixture supports are inferred from the visible fronts.

All 32 exported scenes passed outward-winding and physical-support checks.
Verified 534 source mutation cases and identical output in reverse source order.
Exact package checks matched 200,954 target samples and 1,874,388 samples across
the other 1,562 bindings. A further 8,560 samples at atlas rounding boundaries
matched after normalization. Staged model bindings and source properties
were verified against the isolated export before commit. In-game placement,
pickup and measured frame times remain pending.

The native pack passed all 1,617 bindings at 1,944,262
triangles, with a 4,992 triangle maximum and 30
shared atlas pages. The four-mip unpadded budget is 294.84 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-offices-and-site-props-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-offices-and-site-props-before-20261120-061048` holds 1,692 verified mod files
and 7 verified configurations.

Approved offices-and-site-props integration: `1b36301a4f1e4f689ad3a473c13745eb3b1a0b66`.


## Library and office casework, garage equipment and yard props

Compared 55 source variants across 18 families and 30 assembled scenes.
The library cases have separate shelves, books, bulkheads and sliding doors.
The Stars office desks retain the computer, keyboard, cables and drawer
hardware. The office cabinet has a continuous base and attached display
objects, and the steel lockers have a supported open door and carton.

The voltage converter has visible inspection windows, hardware, louvers,
display, switches and warning labels on its raised front. The record cabinet
has a turntable and a hollow horn seated at its throat. The potted stand
and wheeled book cart retain their visible proportions and open structure.
Outside fixtures include four rock groups, a worn concrete barrier, a pile
of discarded tires and an open-wire fence. Rear finishes and some narrow
supports are inferred where the original sprite leaves them hidden.

The isolated exports passed winding and physical support checks. The source
checks passed 526 drift cases and reproduced the same meshes and materials
in reverse order. Packed sampling matched 162,498 points across the 55
target bindings and 1,932,964 points across the other 1,562. An additional
3,658 points matched after texture-atlas boundary normalization.

The native pack passed all 1,617 bindings at 1,990,236
triangles, with a 4,992 triangle maximum and 30
shared atlas pages. The four-mip unpadded budget is 300.16 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-library-office-and-yard-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-library-office-and-yard-before-20261120-062450` holds 1,692 verified mod files
and 7 verified configurations.

Approved library-office-and-yard integration: `ab8843ce61af092e16b805b93a1a79ec5713b19a`.


## Workshop equipment, hall furniture and display props

Compared 55 variants across 23 source families and 40 assembled scenes.
The yard workshop has a fitted refueling machine and its roof and hose,
a stocked workbench, layered lumber on crosswise runners, and a suit of
armor on a wooden plinth. The hall tables keep their open steel legs and
drawer pedestals. The medical screens use measured source points for the
hinge, outer rails and feet. The dark sofa has a closed tufted back and
padded arms, and the three oxygen cylinders have connected brass valves.

The display props include two vending-machine styles, the open cage,
mounted tiger and wolf, carved stone forms, open wooden shelves, and a
potted plant. The shroud and rubbish bags are now closed volumes with
folded surfaces on every side. A few texture transitions, hidden surfaces,
and small silhouette details are inferred from the visible source.

All reviewed models passed source identity, repeatability, winding and
support checks. The source guards rejected 456 altered inputs. Packed
verification matched 201,001 target samples and 1,980,344 samples across
the remaining 1,562 bindings. It matched a further 1,981 samples after
normalizing atlas texel boundaries.

The native pack passed all 1,617 bindings at 2,049,322
triangles, with a 4,992 triangle maximum and 34
shared atlas pages. The four-mip unpadded budget is 326.72 MiB.
All 316 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-workshop-and-city-decor-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-workshop-and-city-decor-before-20261120-063446` holds 1,692 verified mod files
and 7 verified configurations.

Approved workshop-and-city-decor integration: `7321ff2cbece1a69a8a5d6d0d19037afcade48f4`.


## Office desks, utility fixtures, seating and painted figurines

Reviewed 61 source variants across 31 families and 55 isolated scenes.
The East Office desk now has working-room-sized drawer pedestals, files,
open frames and paper trays. The review tool checks each source alternative
independently when two variants occupy the same tile. The Stars office
desk keeps the raised privacy rim, drawers, modesty panel and sculpted end.
Its unseen faces use an inferred wooden finish. The conference chair has
one writing tablet, and the director's cabinet has a supported vase,
separate stems, and a framed front.

The portable air conditioner has actual intake and outlet recesses and a
closed flex duct. The vending machine retains its painted face, fitted
controls, and rear service recess across all four facings. The measured
barbed fence footing and coil use closed geometry. A continuous mesh for
the straight coil reduces the complete fence section from 4,288 to 2,562
triangles. Compared the corner and pillar sections alongside both straight
facings, and retained the original visible tabletop finish on the West
District table.

The character-decor slots now use original painted figurines. The models
follow the source's display footprint and broad pose or prop category.
Their clothing, facial styling, accessories and finishes are original.
They include standing musicians and travellers, a dancer, and seated
figures on round stools or a banded barrel.

Verified 518 altered source cases, deterministic material reuse, and
native geometry and support for the isolated scenes. Packed verification
matched 371,207 target samples and 2,035,015 samples across the other
1,556 bindings. A further 418 samples matched after normalizing atlas
texel boundaries.

The native pack passed all 1,617 bindings at 2,159,168
triangles, with a 4,992 triangle maximum and 34
shared atlas pages. The four-mip unpadded budget is 326.72 MiB.
All 317 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-desks-seating-and-utilities-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-desks-seating-and-utilities-before-20261120-064903` holds 1,700 verified mod files
and 7 verified configurations.

Approved desks-seating-and-utilities integration: `649f4e179635561ce51e40be24eb59b52d46b0ed`.


## Remaining indoor, outdoor and display furnishings

Completed the final 31 in-scope families and 105 source variants across
62 isolated scenes. The two executive desks retain their cabinet sides,
hardware, drawers and desktop accessories. The back-room bookcases
have separate books, shelf rails and cabinet feet. The storage fixtures
include framed metal cases, open cabinets and an amber bench base.
The stone displays, mounted stag, carved owl and planter have supported
geometry and original source-referenced colors.

The outdoor assemblies include one continuous masonry wall with raised
courses and open wire, concrete and corrugated barricades, layered
sandbags, worn pallet boards, steeled roadblocks and open torch baskets.
The rowboat has supported seats and stern fittings within its open
wooden hull. The theatrical displays are original geometry with bounded
forms and independent finishes. Some hidden surfaces, support hardware
and small decorative details are inferred.

Checked 1,002 source mutations and verified deterministic materials.
All 62 assembled scenes and individual exports passed the physical
support and outward-winding checks. The native packed comparison
matched 427,306 target samples and 2,119,282 samples from the other
1,512 bindings, with a further 5,186 matches after texture-atlas boundary
normalization. The complete in-scope coverage is 567 families and
1,617 bindings. The separately documented scope exclusion remains in
the progress ledger.

The native pack passed all 1,617 bindings at 2,265,578
triangles, with a 4,992 triangle maximum and 34
shared atlas pages. The four-mip unpadded budget is 329.38 MiB.
All 317 offline regressions and the Ruff undefined-name checks passed.
The delta receipt is `raccoon-final-furnishings-geometry-delta.json`.
Rollback `.runtime/model-quality/raccoon-final-furnishings-before-20261120-071225` holds 1,700 verified mod files
and 7 verified configurations.

Approved final-furnishings integration: `6872716863cb507fa62d0ede0ec5b46939209a8e`.

## Live installation

Installed checked commit `6872716863cb507fa62d0ede0ec5b46939209a8e` with Project Zomboid closed.
The standalone model mod's existing live symlink resolves to the reviewed
repository. All 1,617 bindings match the reviewed worktree. Rollback
`.runtime/model-quality/raccoon-live-before-20261120-072151` contains 1,667 verified mod files and
7 verified configurations. The package passed
native loading at 2,265,578 triangles, with 4,992 in the largest mesh.
In-game placement, pickup and representative frame-time checks remain pending.

## Security double gate at (9939, 10430)

Added 16 `shisan_metalfence_8..23` bindings covering both orientations and all
open and closed sections. The original hazard bands and weathered center rail
are mapped onto solid steel rails with open wire mesh above and below.

The active engine supplied all sprite offsets and square relocations. The native
headless Viewpoint mesher gathered all four sections in each pose. The assembled
open leaves cleared the passage in both orientations. The complete pack passed
the native loader at 1,633 bindings, 2,278,442 triangles and 35 atlas pages.
All previously installed meshes, textures and bindings were verified unchanged.
Evidence is under `.runtime/raccoon-gate-diagnosis/`.

Installed `2c6a8a5539cf0f81f4d549a18de5dab8557d84e0` through the existing live mod symlink while
the game was running. The rollback copy at
`.runtime/model-quality/raccoon-gate-live-before-20261120-155622`
contains 1,700 verified mod files and
7 verified config files. In-game appearance
after Viewpoint reloads the pack remains pending.

## Spiked-log perimeter

The active Raccoon City lots and their same-token tweaks mirror place 2,350
instances of six `shisan_otherfurniture` variants (0–3, 26–27). All six now
have models with individual pointed logs and source bark and rope detail.
Straight runs use 110 triangles per tile. The two-sided corner uses 220 and
the single junction post uses 22. The assembled corner and post were checked
at (9910, 9900) and (10495, 10499).

The full pack passed native loading and catalogue validation at 1,698
bindings. The native world mesher gathered all six source variants. Preview
and test evidence is under `.runtime/raccoon-palisade`. First-person visual confirmation in the
save remains pending until Viewpoint reloads the pack.

Installed commit `dcb92366a012b889036a146596f751623b66aafd` through the existing mod symlink.
Rollback at `.runtime/custom-door-audit/palisade-install-before-20261120-202429` holds
1,779 verified mod files and
7 verified configuration files.
