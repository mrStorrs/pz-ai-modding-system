# Rocco reference review — in progress

2026-11-16. **226/269 semantic families, 787/1,007 sprite variants reviewed.**
Approved asset checkpoint: `066cff4db3d89cb635412c613ec36c742901f54e`.
The earlier approved furniture checkpoint was `0a7c8ed`.
Installed commit remains `8a54519c2a44aa6680b4c417b43b7e061e446046`.
This checkpoint is not the completed pack and has not been installed.

Reviewed source art against old and rebuilt whole assemblies from front, rear
and side. Preserve the first-pass 100 variants: their OBJ vertices and normals
are unchanged. The per-family ledger records exact approved membership.

Approved reference rebuilds include all kitchen counters, filing cabinets,
lockers, small boxes/crates, bathroom sections, office desks, rolling whiteboards,
folding steps, radiators, slot machines, storage racks, shop counters, retail
shelving/carts/produce bins, portable pipe barriers and the cable reel. Retained
usable source-shaped timber, boards, cloth doors, wall frames, posters, rugs and
the standing store sign after visual review.

The review corrected wrong object types, mirrored storage openings, three-drawer
filing layouts, two-by-eight mail compartments, full multi-square assemblies,
source mounting offsets and several mislabeled colors. Painted counter tops and
locker palettes now follow the artwork. Solid surfaces replace alpha holes;
containers and trays retain their real openings. Pipework, hardware, deck edges,
feet and cable loops are actual geometry. No runtime generation or scans added.

Approved-checkpoint build: native Viewpoint loader accepts all 1,007 model/binding pairs;
source hashes, Lua parsing and registration checks pass; zero unresolved entries.
530,630 triangles total, maximum 3,720 per model. Eleven atlas pages use
24,545,280 bytes at four RGBA mip levels (23.41 MiB). All 36 then-current regression tests pass,
including grid sections, real tray counts, source-axis foliage placement,
mislabeled locker colors and drawer layouts. Undefined-name checks pass.

Evidence, relative to workspace root:

- `.runtime/model-quality/rocco-reference-review/`: 237 source/before/front/rear/
  side comparisons. Earlier Coffee/painted-counter and locker palettes in this
  broad gallery are superseded by `rocco-palette-review-0.png` and `-1.png`.
- `.runtime/model-quality/rocco-displays-review/`: 28 display/rack/barrier/reel
  comparisons, with the exact sprite groups in `comparisons.json`.
- `.runtime/model-quality/rocco-retained-review/`: 30 comparisons for retained
  construction, poster, rug and sign families; concrete remains under review.
- `.runtime/model-quality/rocco-reference-catalogue/`: all 1,007 bindings viewed
  front/rear, zero empty/near-empty flags; generated before the display rebuild.
- `.runtime/model-quality/rocco-checkpoint-build.log`: full native validation.

Remaining **220 variants**: 216 planter/window-box variants undergoing visual
refinement and four special planted props. Generated assets for some remaining variants are provisional; an
`authored_shape` label does not count as approval. Do not install this worktree
until the remaining catalogue meets the visual gate.

Review gate: only model assets, coverage/docs and offline generator tooling
changed. Source IDs/properties, map payloads, collision, loot and save data are
unchanged. Active payload remains `42.22/` with lowercase `common/`; dependency
IDs and registration are unchanged. The live direct symlink still resolves to
the installed project, not this staging worktree. No game was launched or closed,
and no test objects were injected. Wall/grid alignment, pickup/replacement,
container interaction and measured frame times remain in-game checks, pending.

Verified mod rollback: `.runtime/model-quality/rocco-before-20261116-074925/`
(1,042 files). No unsolicited save backups or save mutation.

## Special-prop checkpoint

All 36 Props_02 variants and both concrete chunks passed source/front/rear/side
review, including every supplied facing and complete two-cell dumpster assemblies.
Evidence: `.runtime/model-quality/rocco-remaining-review-v4/comparisons.json`,
pages 00 and 21–24 and 37–39. The radio-table placard was then moved clear of
the radio and checked in `.runtime/model-quality/rocco-table-native-proof.png`.
These plant views are provisional; later plant galleries supersede them.

Corrected solid rounded chair backs and outward edge normals, open oven and
mailbox cavities, charge wiring, dumpster bedding/canopies, barrel contents,
pointed stakes, tire base, circular table stacks, sandbags and real shelf backs.
Hidden surfaces are inferred from the visible materials. Native validation passes
for 1,007 bindings: 578,104 triangles, maximum 4,624, eleven atlas pages totaling
32,901,120 bytes (31.38 MiB) at four mip levels. All 41 regression tests and
undefined-name checks pass. All earlier 749 approved models retained their vertex
and normal geometry through the special-prop rebuild.

Plants remain unapproved: source-empty-planter subtraction now preserves pale
flowers, while pot styles, lined rims, cloth folds, trimmed hedge volume, pea
trellises and straw are refined. The current 220 plant variants still need the
final source/every-facing/whole-assembly visual gate. No live install occurred.
Latest verified rollback: `.runtime/model-quality/rocco-special-before-20261116-100020/`
(1,042 files, copied from `0a7c8ed`).

Latest unapproved botany draft: `a3b770180a18532db9ce06551627cf146c3342eb`; see [botany review](rocco-botany-review.md).
