# cjsHavenFall3DModels source quality review

2026-11-19. **57/252 families and 97/836 variants reviewed.**

195 families and 739 variants are not yet completed. In-game checks remain pending.

Current native budget: 133,844 triangles, maximum 3,980, 9 atlas pages, 66,846,720 RGBA
bytes with four mip levels (63.75 MiB).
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


### HavenFall five steel shelving families

I compared every original short and wide facing and all six two-cell assemblies. The short racks have four full-height uprights and both source-visible end guards. All racks have three actual pressed-metal decks with shallow folded lips. The wide decks meet at the exact source cell plane without overlapping top faces, and 198 vertical probes through and around the seams found the same three deck surfaces. Distinct source IDs and metadata are retained. Six exact visual aliases share geometry and material fields after checking both the original crop placement and the pixel digest.

The palette uses the actual source metal. The deck projection rejects baked leg shadows, and separate rail and rim materials maintain those edges in rear and side views. This avoids stretched dark bars that were visible on the draft deck surfaces. Faint rust spots, rim labels and the unseen texture are simplified. Whole-assembly source silhouette overlap is 0.768–0.780, with identical textured and neutral masks. Individual sections average 0.734 and matched RGB error averages 20.16. The six family comparisons account for assembly-level placement as well as single-cell cutoffs.

Sixteen native models contain 2,992 triangles and 52 closed supported parts. All 96 source drift cases were rejected and 82 opaque material fields rebuild identically in reverse order. Packed joins passed the same deck probes. All 8,976 family and 66,678 outside-family RGBA samples match. The other 820 geometry and normal streams are unchanged.

Full native loading passes 836 bindings, zero unresolved, 69,670
triangles, max 2,614, 9 pages and 58.44 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-steel-rack-families-geometry-delta.json` verifies all 820 outside-target
vertex/normal streams and source metadata against d059673dec9f8ae9ddf58e2222d4e40f04a51c1e. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-steel-rack-families-before-20261119-201444` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved steel-rack-families integration: `0588f44128dbb64655d699515bb218ae77044164`.


### HavenFall baskets, pails, urns, cases and sacks

I independently compared all 14 original artwork variants and the front, rear and side exports. The woven basket uses an economical weave and a textured inner lining. The pail has a rolled lip, real basin and continuous weathered finish. The porcelain urn retains the original visible flower pattern with a continuous inferred rear band, while using half the draft's radial tessellation. The braced crate and tool cases have grain on hidden faces. The military case's raised cleats are lower and closer to the original section. Burlap sacks now have fuller square corners, a more aligned stack, and textured rear cloth.

The 14 models use 13,252 triangles and contain 243 closed, positive, supported parts. Direct center rays reach the basket, pail and urn interior floors at 0.035, 0.05786 and 0.70 respectively before meeting their actual undersides. The same probe passes in the full package. All 84 source drift cases were rejected, with deterministic geometry and all 47 materials opaque. Mean fixed-source overlap is 0.922, with 13.15 average RGB error across overlap. The sack stacks have the weakest fit at 0.778–0.804. Their rear stitching, cloth transitions and the hidden reverse paint on the urn are inferred.

The packed atlas matched 39,552 target sample points and all 69,342 outside sample points. A further 204 target sample points are within integer-texel boundary tolerance after UV serialization. All 822 outside vertex and normal streams are unchanged.

Full native loading passes 836 bindings, zero unresolved, 82,594
triangles, max 3,308, 9 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-storage-containers-geometry-delta.json` verifies all 822 outside-target
vertex/normal streams and source metadata against 0588f44128dbb64655d699515bb218ae77044164. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-storage-containers-before-20261119-202001` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved storage-containers integration: `bf0bd998f2bad485927aeb0a51a1db0cd607ad73`.


### HavenFall four fractured floor openings

I reviewed all four named source tiles. Their packed coordinates and metadata differ, while the visible crop and placement are byte-identical. They share a single source-shaped recessed floor model under their original IDs. The source depicts dark fractured ground without visible animals. The geometry has a 0.005-unit lip, 0.0015-unit basin floor and exact zero underside. Gaps through the radial cracks remain physically unfilled. I retriangulated the panels around their perimeter vertices, reducing each from the chosen candidate's 4,038 to 3,110 triangles. The six omitted diagonal-only low-alpha pixels are confined to antialias fragments. The original image bytes remain intact.

Each of the four models has five outward closed grounded shells. The exact pack passed 33 dark-floor, 13 rim and 33 transparent-gap rays. Fixed-source textured overlap is 0.985 and overlapping RGB error is 4.44. Original partial alpha is retained on the fractured surface, so a fully opaque neutral render shows more of the thin underlying perimeter. The antialiased neutral footprint overlap under the same renderer is 0.724 with the any-alpha threshold. Twenty-four source drift cases were rejected, and reverse builds produce identical geometry and three material fields.

The packed atlas matched 37,318 target and all 82,578 outside RGBA samples. Two target samples are within UV integer-texel boundary tolerance. All other 832 geometry and normal streams are unchanged.

Full native loading passes 836 bindings, zero unresolved, 95,018
triangles, max 3,308, 9 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-floor-fractures-geometry-delta.json` verifies all 832 outside-target
vertex/normal streams and source metadata against bf0bd998f2bad485927aeb0a51a1db0cd607ad73. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-floor-fractures-before-20261119-202607` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved floor-fractures integration: `a15b86d23491a168ba137f0620c89c816f23740b`.


### HavenFall bicycle parking rack

I compared all eight source sections and both world-grid assemblies. The original images show two narrow bent bars per tire slot. The rebuilt profiles follow that pair, use a continuous curved bend with the correct slope and locate both feet in real runner mounts. The gold rails retain their original owning cells and ground contact. I kept the isolated red two-pixel atlas mark outside the modeled geometry. Its source bytes remain unchanged.

The final 3,904 triangles are 23.3% fewer than the frozen draft despite representing both bars per slot. All closed parts are outward and supported. Whole S/E fixed-source overlap improved from approximately 0.492/0.454 to 0.687/0.694. Roughly 91% of the source silhouette and 98.5–98.7% of the model silhouette are within one source pixel in both facings. Thin painted edge transitions, individual weld details and undersides remain approximate. All 48 exact source drift cases were rejected. Three opaque materials rebuild deterministically.

Packing preserved all 828 outside geometry and normal streams. All 11,712 target and 93,140 outside RGBA samples match, with another 38 outside samples at the packed UV integer-texel boundary. The targeted packed support checks passed. This completes the model review for HavenFall Storage-02.

Full native loading passes 836 bindings, zero unresolved, 97,082
triangles, max 3,308, 9 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-bicycle-rack-geometry-delta.json` verifies all 828 outside-target
vertex/normal streams and source metadata against a15b86d23491a168ba137f0620c89c816f23740b. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-bicycle-rack-before-20261119-203025` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved bicycle-rack integration: `502c0ce33adcf88d8c85383c42e836ebe15d8fa0`.


### HavenFall Fanzong wall art, first nineteen panels

I compared each source crop, direct textured and neutral render, and front, rear and side output. The finite mounts hold the source artwork at X=-0.47, the same position as the existing unit-scale zero-offset native bindings, and seat at the actual X=-0.50 wall plane. The same source trims align all three six-panel murals when placed adjacent. Wood-grain backs are inferred. The art's transparent edges and holes remain visible, and disconnected handfuls of atlas specks were excluded from the physical backing. Some original low fringe extends by up to 0.051 below the nominal tile-floor plane. The source mount height was retained.

Nineteen bindings use 9,312 triangles and 21 outward closed shells, with finite wall-contact areas. One hundred fourteen source drift cases were rejected. The artwork alpha bytes remain exact, and 38 material fields rebuild identically in reverse order. Average fixed-source textured overlap is 0.993. Average opaque-neutral overlap is 0.929 at the same alpha threshold, with the largest difference on the wispy outer sections. The three assembled mural silhouettes overlap 0.993–0.997. Mean overlapping RGB error is 14.22. The brightest pigments remain slightly muted by the measured diffuse lighting ceiling, with hue retained.

Packed wall contact and adjacent mural comparisons pass. The packed atlas matches 27,924 selected RGBA samples, with twelve at integer-texel boundaries, and all 97,006 outside samples. All 817 outside vertex and normal streams remain unchanged.

Full native loading passes 836 bindings, zero unresolved, 106,318
triangles, max 3,308, 9 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-fanzong-wall-art-first-geometry-delta.json` verifies all 817 outside-target
vertex/normal streams and source metadata against 502c0ce33adcf88d8c85383c42e836ebe15d8fa0. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-fanzong-wall-art-first-before-20261119-203830` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved fanzong-wall-art-first integration: `e9db6169c72c64fa08589c82bfbd7d28ecba4147`.


### HavenFall Fanzong wall art, remaining five panels

I compared all five exact source trims and front, rear and side renders. Narrow artwork receives duplicated edge texels so the five-pixel-wide strip retains its shape without stretching either edge. The same contour pipeline keeps substantial islands separate and seats each finite backing against X=-0.50 with the art still at the installed X=-0.47 plane. Detached low-opacity specks are absent from the modeled backing, while their original source data is unchanged. Thin partly transparent brushes and high diffuse highlights remain the main residual. Some extracted source fringe remains just below the nominal tile-floor plane.

The five new panels average 0.974 textured silhouette overlap, 0.910 opaque-neutral overlap and 17.74 matched RGB error. All 24 Fanzong panels contain 11,100 triangles across 30 outward closed wall-backed shells. All 144 audited drift tests pass, with byte-exact artwork alpha and 48 deterministic material fields. The four complete six-panel packed murals placed side by side match their original source silhouettes above 0.992 in the textured fixed camera. The opaque bodies remain finite around the authentic irregular contours.

Packed connectivity, wall contact and mural comparisons pass. The atlas matched 5,362 new-family and 106,296 outside sample points. Two points in each group fall at the integer-texel boundary after serialization. The remaining 831 vertex and normal streams are exactly unchanged.

Full native loading passes 836 bindings, zero unresolved, 108,086
triangles, max 3,308, 9 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-fanzong-wall-art-final-geometry-delta.json` verifies all 831 outside-target
vertex/normal streams and source metadata against e9db6169c72c64fa08589c82bfbd7d28ecba4147. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-fanzong-wall-art-final-before-20261119-204528` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved fanzong-wall-art-final integration: `f30b1477b54a07e4b92a8b647a9be8bcf8346c43`.


### HavenFall six green produce basket arrangements

I compared all six original views and their neutral, front, rear and side renders. The original crates are empty. I rebuilt the two arrangements that had shallow trays and invented produce as actual tapered empty crates. The six source arrangements are represented as two, three or four separate baskets, with the visibly tipped crates turned and seated against the supporting rims. Each basket has real intersecting lattice, a thick upper rim and an open floor grating. The side and rear finish follows the green colors sampled from the source.

The six exact exports use 17,208 triangles and 1,386 outward closed supported parts. All twelve base-basket rays reach their actual floor gratings through open mouths. The same support and cavity checks pass after packing. Thirty-six source drift cases were rejected, and the 54 opaque local material fields and all models rebuild identically in reverse order. Fixed-source overlap ranges from 0.745 to 0.804, averaging 0.779 with matched RGB error 3.48. The original dark painted interiors and fine lattice shadows read denser than the physically open side lattice.

The packed atlas matched all 51,624 family RGBA samples and 106,785 outside-family samples. Forty-one outside samples are within integer-texel boundary tolerance after serialization. All 830 other geometry and normal streams remain unchanged.

Full native loading passes 836 bindings, zero unresolved, 124,034
triangles, max 3,824, 9 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-green-produce-baskets-geometry-delta.json` verifies all 830 outside-target
vertex/normal streams and source metadata against f30b1477b54a07e4b92a8b647a9be8bcf8346c43. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-green-produce-baskets-before-20261119-205339` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved green-produce-baskets integration: `acd0557e4f6553f0d7a26cabe2346523e33e8cd2`.


### HavenFall market and storage props

I compared all sixteen sprites with their individual source art and neutral, front, rear and side renders. The fallen crates have shaped frames, real slats and an attached back wall. The collapsed display has two broad fitted panels, lower bracing and short feet. The carton has an actual recessed handle and a tape strip on its lid seam. The loose produce has small solid contact patches with the original leaf-edge transparency. I joined the turntable controls and kettle handle and lid details to their housings. The toy car has supported wheel hubs, axles, bumpers, seat, steering wheel, headlights and fenders.

The packed builds use 10,704 triangles. All 476 outward closed parts pass the ground and physical support checks. The fixed-camera source overlap averages 0.845, with matched RGB error 6.60. Thin source-painted fruit leaves and the two partly collapsed boxes account for the largest silhouette differences. The four opposite view tests use individually sampled colors; the smallest hardware and the unseen surfaces are inferred. All 96 mutated source inputs were rejected and the 108 local material fields were identical in reversed generation order.

The packed atlas matched 32,108 target and 123,137 outside-family RGBA samples. Seven further samples are within rounding tolerance at texel boundaries.

Full native loading passes 836 bindings, zero unresolved, 133,844
triangles, max 3,980, 9 pages and 63.75 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-market-storage-props-geometry-delta.json` verifies all 820 outside-target
vertex/normal streams and source metadata against acd0557e4f6553f0d7a26cabe2346523e33e8cd2. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-market-storage-props-before-20261119-205547` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved market-storage-props integration: `e1c01cbab360f2a268fe1cdd0becf07020c9d244`.
