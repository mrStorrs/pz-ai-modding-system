# cjsHavenFall3DModels source quality review

2026-11-19. **4/252 families and 9/836 variants reviewed.**

248 families and 827 variants are not yet completed. In-game checks remain pending.

Current native budget: 68,214 triangles, maximum 2,614, 9 atlas pages, 61,276,160 RGBA
bytes with four mip levels (58.44 MiB).
These are static asset checks; in-game checks remain pending.
All 316 offline regressions.


### HavenFall strapped shipping crate piles

I reviewed both exact source facings and their front, rear and side renders. The approved assembly keeps separate tall and short cases, a four-post crate with an open top and a real interior floor, and raised straps wrapping from the sides to the tops. I replaced the original through-body band boxes with shallow strips that avoid coincident caps, removed mutable geometry-build state, and added source-sampled board seams and separate wood finishes across the previously flat backs. Exact source art and tile properties are required for both facings.

The overlap with the original canvas is 0.9405 in S and 0.9294 in E, with mean overlapping RGB error 1.43 and 2.56. Each facing has 588 triangles and 49 supported positive-volume components with paired directed edges and no duplicates. Vertical rays enter the open crate and reach its floor. The original tabletop/surface-offset metadata stays intact, with authoring roots at the corresponding 30- and 28-pixel support planes. Cold, warm and reverse-order builds agree. Hidden grain and band finishes are inferred from the visible source wood.

All 3,528 family RGBA samples and all 60,100 retained outside-family samples matched. Retained geometry is identical. The regenerated shared grid splitter drops one duplicate interior placement-plane quadrilateral from arcade section 104. The identical polygon remains on neighboring section 105 in world coordinates, and the ordered remaining faces stayed identical. No arcade family is credited.

Full native loading passes 836 bindings, zero unresolved, 61,276
triangles, max 748, 9 pages and 58.44 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-storage-crates-first-geometry-delta.json` verifies all 833 outside-target
vertex/normal streams and source metadata against 099833d6b7ef70094593b8bf52dc9f39effc2ef1. 1 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-storage-crates-first-before-20261119-200149` contains 866 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved storage-crates-first integration: `f1e9bd57ae1bf4d331a39ac563da7aee3f502639`.


### HavenFall two-column bookcases 05 and 06

I compared both source facings for the 16-cubby and 14-cubby designs. The production models join the dividers, shelves, backboard and side frame in one closed timber shell per facing with a finite floor. The source paint projects on the visible wood, and sampled grain continues around the sides and rear. The oak board spacing and tint are inferred on surfaces hidden by the original camera.

The four original properties and source canvases pass 24 drift tests, with byte-identical reverse cooking and 12 opaque local material fields. Fixed-camera overlap runs from 0.937 to 0.970. Mean overlapping RGB error is 0.87. The neutral and textured silhouettes agree. All 60 rays through the cubby centers enter the recesses before meeting actual backboards, with at least 0.028 model units of clear depth. The same checks pass after package export.

The integrated bake retains the other 832 geometry and normal streams. All 7,296 target and 61,236 outside-family RGBA sample points match. The nine-page texture memory remains unchanged.

Full native loading passes 836 bindings, zero unresolved, 63,668
triangles, max 748, 9 pages and 58.44 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-recessed-bookcase-pair-geometry-delta.json` verifies all 832 outside-target
vertex/normal streams and source metadata against f1e9bd57ae1bf4d331a39ac563da7aee3f502639. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-recessed-bookcase-pair-before-20261119-200746` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved recessed-bookcase-pair integration: `d337661f0d1d38863ffabff4ec588c23872aec3a`.


### HavenFall fireplace hutch and corner bookcase

I compared both fireplace facings and the corner unit against all three original canvases. The original shelf rows, gilded arch and dark ash remain visible. A shallower grounded sill follows the source, with the corner unit kept open instead of filled volume. Both fireplace facings have an actual 0.077-unit recess behind the surround, and rays through both inside corner arms reach their backboards unobstructed. The ash geometry connects to the firebox bed. All three exports are outward closed grounded solids.

After the corrected source projection, mean overlapping RGB error fell from 11.59 to 0.95 relative to the frozen exports, at 0.905–0.914 fixed-camera silhouette overlap. Neutral and painted silhouettes match. Lighting and the unseen grain on the back of each timber case remain inferred. Eighteen source drift cases were rejected, and all 25 opaque material fields and geometry rebuild identically in reverse order.

Packed floor and recess checks pass. The final atlas matched 14,084 target RGBA samples and all 63,516 outside samples. Ten target samples fall on integer-texel boundaries after UV serialization. All 833 outside-family vertex and normal streams are unchanged.

Full native loading passes 836 bindings, zero unresolved, 68,214
triangles, max 2,614, 9 pages and 58.44 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-fireplace-corner-shelves-geometry-delta.json` verifies all 833 outside-target
vertex/normal streams and source metadata against d337661f0d1d38863ffabff4ec588c23872aec3a. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-fireplace-corner-shelves-before-20261119-201012` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved fireplace-corner-shelves integration: `d059673dec9f8ae9ddf58e2222d4e40f04a51c1e`.
