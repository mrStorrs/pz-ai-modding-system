# cjsPertsPartyTiles3DModels source quality review

2026-11-20. **8/8 families and 22/22 variants reviewed.**

0 families and 0 variants are not yet completed. In-game checks remain pending.

Current native budget: 16,828 triangles, maximum 1,896, 1 atlas pages, 2,785,280 RGBA
bytes with four mip levels (2.66 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


All eight Pert’s Party Tiles families now use source-measured physical models. The four yellow drum sprites retain warning art, closed hoop profiles, recessed lids, separate bungs and rear wear. The three two-cell wraps follow their individual silhouettes and join across the tile plane in both orientations. A supported pair of bent legs, separate hat and hands distinguish the crouching skeleton from the two standing figures. The stacked desk has an open knee space, grounded panels, distinct drawer pulls, and upper barricade boards.

All 15 assembled or standalone scenes pass closure and support checks across 226 components. Fixed-camera silhouette overlap ranges from .900 to .957 for drums, .778 to .794 for wraps, and .863 for the desk. The two crouching facings and Lloyd range from .737 to .794. The raised-arm figure reaches .594, with the main differences on its thin limbs. All 132 tested source drifts were rejected. All meshes and 51 material fields reproduce in reverse generation order. All 50,484 atlas samples match the isolated exports byte for byte. Hidden faces use finishes inferred from the visible sources.

Full native loading passes 22 bindings, zero unresolved, 16,828
triangles, max 1,896, 1 pages and 2.66 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`perts-reference-geometry-delta.json` verifies all 0 outside-target
vertex/normal streams and source metadata against e52fcc056accc84a67a0b86323a4bd4eec7f3282. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/perts-reference-before-20261120-000726` contains 36 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `e52fcc056accc84a67a0b86323a4bd4eec7f3282` unchanged.

Approved reference integration: `e7c243fd5028c3b1afd13010c265a60295f39b33`.

## Live installation

Installed commit `e7c243fd5028c3b1afd13010c265a60295f39b33` through the existing live symlink with the game closed. The live pack contains all 22 reviewed bindings. The rollback `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/perts-live-before-20261120-001958` contains 36 verified mod files and 7 verified configurations. Configuration hashes were identical after installation. In-game placement and camera appearance remain pending.
