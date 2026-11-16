# Rocco botany review — in progress

Current unapproved asset commit: `a3b770180a18532db9ce06551627cf146c3342eb`.

Approval remains 787/1,007 variants and 226/269 semantic families. The remaining
220 plant variants are generated and native-validated but not visually approved.

The source matching now subtracts the empty wooden planter or the exact matching
wall-box color/facing, aligned using packed trim offsets. Pale cream/yellow
petals survive; container paint and source shadows are removed from foliage.
Flower beds have two shallow rows, and actual source leaves retain their cutouts
with modeled stems. Snake plant/aloe/grass/withered leaves use continuous folded
blades; the connectivity regression rejects detached tips.

Wall boxes use the empty artwork's 52×42 opaque-pixel silhouette: approximately
0.68×0.19×0.22 world units, mounted at Z .65–.87 with source-specific E/S anchors.
Trailing foliage bounds no longer shift the container. Empty-container reference
sprites are read for masks only, without adding unrequested model bindings.
The hand props have four fingers and a thumb; duck toys have golden bodies,
beaks/eyes and different orientations.

The wooden Tainted Water source is a tarp-lined rubbish box, not a water-filled
container. It now has folded rubbish, cartons and exterior patches; the separate
Trash planter has a sack, dead stems, cans and trailing ivy. Plain water keeps
the source's blue-gray water and green liner. Coffin cloth has folds and drapes,
with larger flower clusters; decorated pots retain source exterior patterns,
plain inner glaze and actual carved/printed details.

Validation: 1,007 native model/binding pairs; source hashes and Lua checks pass;
zero unresolved. 571,124 triangles, maximum 4,744, eleven atlas pages totaling
32,901,120 bytes at four RGBA mip levels (31.38 MiB). All 45 offline regression
tests pass. All earlier 787 approved models have unchanged vertex/normal geometry.
Budgets are static counts, not measured in-game frame times.

Current visual gate: `.runtime/model-quality/rocco-botany-review-v7/` contains 156 comparisons of
source/before/front/rear/side for every supplied facing and complete grid assembly.
Inspect every page before approving the remaining family ledger. Earlier v4/v5
plant views are superseded by the current native assets. The wall-box and blade
probes are useful draft diagnostics, not final approval.

Potential follow-ups to assess in the new gallery: the kale's underlying three
rounded cores may look too smooth; the discarded rose-can heads may be too small;
check flower density, all decorated-pot seams, and multi-pot arrangement spacing.
Do not mark these complete until the source comparisons support that conclusion.

No live install, game launch/closure, save mutation or automatic save backup.
Source IDs/properties, maps, gameplay and collision remain unchanged.
Verified phase rollback: `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/rocco-botany-before-20261116-112319`
(1,042 copied files checked against `066cff4`).
