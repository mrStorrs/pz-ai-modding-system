# cjsHavenFall3DModels source quality review

2026-11-20. **252/252 families and 836/836 variants reviewed.**

All families and variants passed source and native checks. Fresh-world registration and seven inventory probes passed.

Current native budget: 896,042 triangles, maximum 4,964, 13 atlas pages, 128,122,880 RGBA
bytes with four mip levels (122.19 MiB).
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


### HavenFall Storage-01 shelving, cabinets, counters and displays

I compared the 46 exact source images to the packed and standalone models, including both teapotcase assemblies and the four-cell clothesline. I added the missing third intermediate shelf to the medium bookcase, preserving its four open bays, and attached the cabinet doors to their side jambs. Captured wood paint on the visible surfaces in a single compact field per sprite while retaining separate rear and hidden wood finishes. Kept real empty cartons, fitted flaps, recessed greengrocer bins and two offset trays. The 32 cabinet, tray and carton variants average .905 fixed-source overlap, with matching textured and opaque silhouettes. Mean RGB error drops from 10.16 to 2.24 after finish and shelf corrections. Some dark baked shadows and painted rim edges on the tall bookcases and double counters still fall outside the reconstructed wood.

The 8 teapotcase sections retain the source books, pottery, drawers and open compartments. I attached the door and drawer faces, knobs and trim to the frame through physical mounts. The two assembled facings match .956 and .955 silhouette overlap, respectively. Isolated sections match less closely because the source crops assign parts of adjacent cabinets differently. The clothesline assembles into 25 supported outward closed components and reaches the floor through two finite timber bases. I simplified the thin span from 9,156 to 1,764 triangles while retaining its source braid in the material, coiled rope and the fitted post geometry. The original braid and floor shadows limit whole silhouette overlap to .657. For the vending machines, I retained translucent glazing and real prize recesses, restored the red and cream source details on their opaque panels, and reduced small prize and hardware tessellation.

All 42 independently supported variants contain 1,086 closed supported parts. The four clothesline sections pass assembled closure and support. The 46 native bindings use 25,908 triangles. The exact source guard rejects 276 perturbed inputs and the 144 material fields rebuild identically in reverse order. The packed atlas check matches 59,583 target and 129,973 outside RGBA samples directly. A further 18,141 target and 71 outside samples match once both atlases use the same side of a rounded texel boundary. The four twin-tray variants use the existing half-resolution sampling for hidden source-projected faces; the independent verification reproduces that filter. Atlas memory rises by 11,141,120 bytes across the pack, and neither static validation nor allocated bytes establishes in-game frame times.

Full native loading passes 836 bindings, zero unresolved, 155,952
triangles, max 3,980, 10 pages and 74.38 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-storage01-furniture-geometry-delta.json` verifies all 790 outside-target
vertex/normal streams and source metadata against e1c01cbab360f2a268fe1cdd0becf07020c9d244. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-storage01-furniture-before-20261119-212853` contains 867 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved storage01-furniture integration: `c94796ad2731ac8d35b8a413bf419a3fd9f6ba3e`.


### HavenFall freestanding counters and hanging cabinets

I compared all 49 exact source sprites and their exported front, rear and side views. The three original finish sets include straight and L-shaped cabinets, recessed open cubbies, worn wood and stone-topped counters, and the hanging sets. Original colors, door styles and observed contents remain distinct. The dark straight counter now has a shared rectangular carcass instead of a square cabinet. Source-camera silhouette overlap for its four facings improved from .828–.835 to .934–.949. Mean overlap is .949 across the six straight and corner groups, .904 for the end units and worn worktops, and .965 for the hanging cabinets. Shadow fringes and tiny wood grain are still approximate. Unobserved rear construction is inferred.

The 34 floor variants contain 237 outward closed supported parts. The 15 raised variants contain 131 closed supported parts on finite wall-contact surfaces at or within .0002 of the observed local wall plane. All 49 exact models use 13,628 triangles. The source guard rejects 294 drift cases and all 191 local material fields reproduce in reverse order. Packed checks match 40,592 target and 149,072 outside RGBA samples directly. Another 292 target and 6,204 outside samples match after resolving both atlases to the same side of a texel boundary.

The first atlas build allocated 93,306,880 RGBA bytes. A measured packing change uses 11 pages and 75,202,560 bytes with four mip levels. It preserves full texture sampling and brings total allocation below the preceding pack checkpoint. This verifies atlas allocation, with in-game frame times still pending.

Full native loading passes 836 bindings, zero unresolved, 168,904
triangles, max 3,980, 11 pages and 71.72 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-counters-geometry-delta.json` verifies all 787 outside-target
vertex/normal streams and source metadata against c94796ad2731ac8d35b8a413bf419a3fd9f6ba3e. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-counters-before-20261119-213636` contains 869 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved counters integration: `a53a36e2216122da335d9aa1dfe64b5897ee9989`.


### HavenFall molded chairs, pedestal tables, wine cart and hammock

I built and compared all 34 exact placeable variants. The 24 molded chairs share a fitted low seat, four bent legs and a real opening in the molded back. Their red, green, blue, purple and yellow finishes and four original lettered designs stay distinct. The final fixed-camera overlap averages .782, with matched RGB error 2.15. Baked chair shadows are retained in the source data and excluded from the physical model. The four round pedestal tables have three grounded feet and source-specific physical edge breaks, including the loose plank supported at the pedestal on the most heavily damaged table. Their overlap averages .850 and matched RGB error .43.

The two wine cart views have three open shelves, angled bottle supports, grouped dinner plates, framed stemware and the upper bottle display. I reduced the initial export to 3,800 triangles per facing and refitted the frame and anchor. Overlap improved from .592 to .669. Its finest printed labels and thin tableware remain approximate. The hammock uses a continuous finite cloth shell, bent timber beam and 20 suspension cords. The real per-cell cuts join without duplicate surfaces. Both assembled facings have 32 positive closed parts, two finite grounded braces and no unsupported parts. Whole-source overlap is .653, including the original thin rope and painted floor shadow. Hidden finishes remain inferred.

All 30 independent models close and reach support through 389 finite parts. All 34 exact native exports use 30,340 triangles, reject 204 source disturbances and rebuild all 76 material fields identically in reverse order. The packed atlas matches 91,018 target and 165,182 outside samples directly. Two samples in each group also match after resolving their texel-boundary rounding.

Full native loading passes 836 bindings, zero unresolved, 195,524
triangles, max 3,980, 11 pages and 74.38 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-tables-and-chairs-geometry-delta.json` verifies all 802 outside-target
vertex/normal streams and source metadata against a53a36e2216122da335d9aa1dfe64b5897ee9989. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-tables-and-chairs-before-20261119-215226` contains 871 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved tables-and-chairs integration: `79b50cc189eb42e9e0a443e80cb4ab6e605ee2e8`.


### HavenFall overturned furniture, slate boards, and buffet

I compared every one of the 33 original sprites and the actual exported front, rear and side views. The overturned wooden and patio chairs, folded upholstered seats, round table wrecks and stacked tables retain distinct physical assemblies. I fitted each pose against the source projection and grounded every folded frame in the stacks. Fixed-source overlap averages .746 for seating and .803 for the five tipped and stacked tables. The four boards average .908, including the displaced slate board with a leaning finite frame and independent floor feet. The three raised frames seat against the wall. Invisible brackets and fine wood joinery are inferred.

The two-by-four buffet preserves the marked cloth trim, a real gathered hem, separate plates and serving stands, flower stems, candles and a pair of strung fabric garlands. It uses 10,324 triangles. Source-camera overlap for the whole assembly is .829, with matched RGB error 17.19. The remaining differences are chiefly source-painted trim folds, white highlight clipping and small printed food details. All 304 closed parts physically reach one of eight grounded supports, with no duplicated grid surfaces.

The independent furniture, wall frames and leaning board contain 618 closed supported parts, and the 33 native exports use 28,824 triangles. All 198 altered-source cases are rejected, and the 50 material fields rebuild identically in reverse order. The packed atlas matches all 86,472 target and 190,059 outside RGBA samples. One outside sample also matches after resolving its texel-boundary rounding.

Full native loading passes 836 bindings, zero unresolved, 218,884
triangles, max 3,980, 11 pages and 79.69 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-table-accessories-geometry-delta.json` verifies all 803 outside-target
vertex/normal streams and source metadata against 79b50cc189eb42e9e0a443e80cb4ab6e605ee2e8. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-table-accessories-before-20261119-220430` contains 871 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved table-accessories integration: `a21d571b6adda8dc0560b519d89c45ee34589c5b`.


### HavenFall planted porcelain, cabinets, tubs, and shower tray

I compared all 34 source sprites and the actual front, rear and side exports. The planter toilets and sinks have real porcelain bowls, finite foliage and supported stems. The mirrors retain the individual open or closed leaves, wall-seated carcasses and source cracks. The trays have real recessed basins. I seated the shower head and each control on its actual placement wall with a finite flange and joined the remaining head casing with a short connected fitting. The upper fixtures in the two-cell tubs attach to the adjacent wall at the measured placement plane. The tubs retain their original individual clutter and open interior. Source metadata, including tabletop and wall behavior, is preserved.

I applied an observed source finish to the physical opaque surfaces, keeping inferred rear finishes. Mean fixed-source RGB error is 3.99 and overlap averages .783. The four full tubs have source overlap .895–.926. Fine foliage edges and clipped porcelain highlights remain approximate. The 26 independent fixtures have 1,197 closed and supported parts. Across all four assembled tubs, 76 closed parts reach the wall or grounded tub with no duplicate grid surfaces. The packed shower and tub checks repeat those contacts.

The full group uses 49,772 triangles, rejects 204 source disturbances, and reproduces 212 local material fields in reverse order. The packed atlas matches 148,388 target and 215,142 outside samples directly. An additional 928 target and six outside samples match on the same side of the rounded texel boundaries. The whole pack uses 12 atlas pages and 94,699,520 RGBA bytes with four mip levels.

Full native loading passes 836 bindings, zero unresolved, 264,920
triangles, max 3,980, 12 pages and 90.31 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-bathroom-fixtures-geometry-delta.json` verifies all 802 outside-target
vertex/normal streams and source metadata against a21d571b6adda8dc0560b519d89c45ee34589c5b. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-bathroom-fixtures-before-20261119-221057` contains 871 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved bathroom-fixtures integration: `603fff45bf21d108bbbce299af980c423a43b3ee`.


### HavenFall arcade machines, planted beds, dress forms, and studio props

I compared the 56 exact source variants and actual front, rear and side renders. All six planted beds have finite soil, wooden retaining panels and supported growth. Individual source sections have different border ownership from the physical grid cuts. The assembled layouts have source overlap .764–.908 and all their parts are supported. The arcade models retain their specific marquees, cabinets, controls and raised cabinet pieces. The exact source geometry pairs, including the alternate arcade half, assemble without duplicates or unsupported parts. The visible source finish improves the three arcade groups from mean RGB error 22.80 to 2.43.

The dress forms and two dolls keep their different original garments and lace, with finite support stands and skirt volumes. Their source overlap averages .915. Unseen cloth surfaces and some fine transparent lace remain approximate. The remaining props retain the exact books, gilt figures, flowers and studio instruments. I rebuilt the two studio strobes from the source's three measured feet, mast and inclined head. Their overlap improves from .436 to .537 with fine dark rods in the silhouette, and the full props group averages RGB error 4.45. It has 667 supported closed parts. The display group has 85 supported closed parts.

All 56 native exports use 129,080 triangles, reject 336 altered source cases and reproduce all 344 local material fields in reverse order. The full atlas check matches 387,190 target and 261,290 outside samples directly. Another 50 target and 22 outside samples match on the same side of the texel boundary. The new maximum is 4,856 triangles per variant, and total texture allocation grows by 16,711,680 RGBA bytes.

Full native loading passes 836 bindings, zero unresolved, 390,392
triangles, max 4,856, 14 pages and 106.25 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-decoration-sheet-one-geometry-delta.json` verifies all 780 outside-target
vertex/normal streams and source metadata against 603fff45bf21d108bbbce299af980c423a43b3ee. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-decoration-sheet-one-before-20261119-221739` contains 873 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved decoration-sheet-one integration: `0a5235f34a55625fb668935107201e773fb835e4`.


### HavenFall window frames, glazing, and open states

All 66 variants retain their source placement, trim, mullions, and the specific glazing and breakage state. Open and broken sections have physical gaps. Four lower tilted panes follow the source inclination. The assembly checks found 199 closed pieces supported at the source wall plane. Packed-mesh ray probes found no intersections across 995 empty aperture samples and physical glazing at 904 of 914 translucent source samples. The three source comparison groups average .973, .980 and .988 opaque-frame overlap.

The 66 standalone exports use 93,600 triangles. The source guard rejected 396 altered cases and reproduced the same geometry and RGBA materials in reverse order. The repacked atlas preserved 280,512 target samples and 389,731 outside samples directly, with another 288 and one respectively verified at texel boundaries. Texture allocation grew by 8,355,840 four-mip RGBA bytes.

Full native loading passes 836 bindings, zero unresolved, 483,332
triangles, max 4,856, 14 pages and 114.22 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-window-states-geometry-delta.json` verifies all 770 outside-target
vertex/normal streams and source metadata against 0a5235f34a55625fb668935107201e773fb835e4. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-window-states-before-20261119-222656` contains 877 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved window-states integration: `2bc0d75b8b06a601f653c43931ed8c8206216cd0`.


### HavenFall wall prints and recessed frames

The 90 source prints now have finite wall-seated backing, independently mapped original artwork, and preserved placement and facing. The four carved gold frames have a raised front and a recessed print, verified by rays at depth −.439 and −.470. Two source silhouettes with paper sections touching at one pixel now bridge that point in the backing so the mesh stays closed. The original visible artwork is preserved. The reference camera comparison averages .9987 opaque silhouette overlap and 6.47 RGB mean absolute error. Unseen back surfaces use a source-colored backing.

The three standalone native batches use 49,536 triangles and contain 107 supported closed pieces. The source guard rejected 540 altered cases and verified the same 155 material fields in reverse generation order. The repacked atlas matched 148,476 target samples directly and another 132 at texel boundaries, and matched all 482,972 outside samples directly. Atlas allocation changed by +0 four-mip RGBA bytes.

Full native loading passes 836 bindings, zero unresolved, 532,508
triangles, max 4,856, 14 pages and 114.22 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-wall-prints-geometry-delta.json` verifies all 746 outside-target
vertex/normal streams and source metadata against 2bc0d75b8b06a601f653c43931ed8c8206216cd0. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-wall-prints-before-20261119-223359` contains 877 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved wall-prints integration: `21ee0771442a0a50164092cce2fc78ac91d0baa9`.


### HavenFall worn seating, display freezer and storefront signs

The four upholstered chairs have separate rounded cushions, arms and stable low bases. The two-cell sofa joins across all four source facings and retains different worn fabric and tears on each piece. The assembled chairs and sofas achieve .931–.966 source silhouette overlap and mean RGB error under 1.4. All their pieces are closed and grounded through the base.

Both assembled freezer facings have closed and supported geometry, including four feet, individual recessed trays, their shelf rails, and physical sloped glazing with source-derived translucent materials. The two assemblies achieve .888 opaque overlap in the static preview. Glazing color in that renderer remains approximate.

All 25 shop-sign variants retain their lettering and graphics. The wall signs seat against their source plane. The sidewalk signs have two hinged faces and feet. The cone display has molded tiers and a closed waffle cone. The bell now has a source-traced scroll bracket, four suspended bells, clappers, and petals. Its tightly overlapping ornamentation remains approximate at .57 opaque overlap. The sign group averages .925 silhouette overlap, and all 367 pieces pass closure and support.

All 41 native exports use 32,302 triangles, with 246 altered source cases rejected. The atlas matches 96,883 target pixels and 530,848 outside pixels directly, plus 23 and two at rounding boundaries. Texture allocation grew by 5,570,560 four-mip RGBA bytes.

Full native loading passes 836 bindings, zero unresolved, 563,152
triangles, max 4,856, 14 pages and 119.53 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-seating-signs-and-freezer-geometry-delta.json` verifies all 795 outside-target
vertex/normal streams and source metadata against 21ee0771442a0a50164092cce2fc78ac91d0baa9. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-seating-signs-and-freezer-before-20261119-224515` contains 877 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved seating-signs-and-freezer integration: `52f3f7be9c025da369a65489231c85abcb18fcd1`.


### HavenFall awnings and sliding bookcase door

All 50 awnings use the measured sloped cloth, scalloped hem, and real metal brackets seated on the source wall plane. Original patches remain tied to their individual variants. The ten torn variants have physical holes. Packed-geometry probes found 30 clear aperture rays and 270 opaque fabric rays in intact or neighboring cloth. All 350 awning pieces are closed and supported. Source silhouette overlap averages .948 and RGB mean absolute error .54.

The four bookshelf-door models have individual shelves, books, brass details, and a recessed sliding panel supported by its timber frame. The open states pass all 48 aperture probes, and all 72 solid probes intersect geometry in the closed states and remaining panel. All 604 pieces are closed and supported. The source camera check averages .934 silhouette overlap and RGB mean absolute error 2.38.

The 54 standalone native exports use 27,008 triangles. The source guard rejected 324 drift cases and reproduced the same 69 material fields in reverse order. The atlas matched 80,987 target and 560,905 outside samples directly, plus 37 and seven at texel boundaries. Texture allocation grew by 13,926,400 four-mip RGBA bytes.

Full native loading passes 836 bindings, zero unresolved, 587,920
triangles, max 4,856, 14 pages and 132.81 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-awnings-and-bookcase-door-geometry-delta.json` verifies all 782 outside-target
vertex/normal streams and source metadata against 52f3f7be9c025da369a65489231c85abcb18fcd1. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-awnings-and-bookcase-door-before-20261119-225653` contains 877 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved awnings-and-bookcase-door integration: `b48dc103f3c699688d809eeafc4d7773185462e7`.


### HavenFall display lighting, wire fences, and masonry well

The two-cell illuminated display counter has open shelving, a continuous rack, and three supported hanging lights. Its assembled source overlap improved from .779 to .904 with mean RGB error 2.29. The tabletop lantern and studio softbox use their measured supports, separate glass or diffuser and grounded stands. The source-styled wall fixtures and brass dial segments retain original art and wall placement.

The fence models have a grounded concrete base and real individual diamond wires. I measured the wire pitch and changed which side carries the frame post where the source calls for it. Probe samples distinguish occupied wire from open space in all seven exported wire panels, including the corner. The individual belt and overhang tiles are closed without added support posts. The traced ropes now achieve .825 and .868 source overlap. The complete fence group averages .719 including fine near-edge wire and belt differences.

The well has a raised brick rim, open shaft and water surface, a suspended bucket, and a pitched roof with individual tiles. Its three meshes average .943 silhouette overlap. Native 36-model exports use 22,644 triangles. The source guard rejected 216 altered records and checked 71 material fields in reverse build order. The atlas matched 67,928 target samples and 585,603 outside samples directly, plus four and three at the corresponding texel boundaries. Atlas allocation stayed at 139,264,000 RGBA bytes with four mip levels.

Full native loading passes 836 bindings, zero unresolved, 608,250
triangles, max 4,856, 14 pages and 132.81 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-lighting-fences-well-geometry-delta.json` verifies all 800 outside-target
vertex/normal streams and source metadata against b48dc103f3c699688d809eeafc4d7773185462e7. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-lighting-fences-well-before-20261119-231113` contains 877 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved lighting-fences-well integration: `88aef8f79c6477006f5ea450d963568718edc816`.


### HavenFall climbers and wall flowers

All 60 variants retain their own source art, including blossoms, faint leaves, and bare stems. The new meshes use independently supported finite contour sections with a source-colored reverse. All 78 components are closed and wall-seated. Their actual textured silhouettes retain average overlap .987. The opaque geometry without its original alpha averages .838 overlap, and mean visible RGB error is 3.42.

The native exports use 39,444 triangles, down from 181,524 for the earlier drafts. The source guard rejected 360 changed inputs and reproduced 120 identical material fields in reverse build order. The new atlas matched 104,287 target and 608,006 outside samples directly. An additional 14,045 target and four outside samples matched at the same texel boundary. Texture allocation increased by 5,570,560 RGBA bytes with four mip levels.

Full native loading passes 836 bindings, zero unresolved, 647,454
triangles, max 4,856, 14 pages and 138.12 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-wall-foliage-geometry-delta.json` verifies all 776 outside-target
vertex/normal streams and source metadata against 88aef8f79c6477006f5ea450d963568718edc816. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-wall-foliage-before-20261119-231900` contains 877 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved wall-foliage integration: `65534392fc8c4776c049bfbd215a3a21c1559738`.


### HavenFall garden furniture, floral displays, racks, sculpture and rubbish

The 71 garden variants include table and bench surfaces, planted boxes, potted flowers, a hanging basket, a two-cell trellis and an oval floral display. All 59 assembled or single-tile cases passed geometry closure and support checks. The worktable retained its gameplay surface height and gained grounded feet. The hanging basket connects to a supported bracket, and the two-cell pieces use source finish from both tiles to avoid visible color seams. The models preserve fine petals and foliage. The floral display reaches .816–.817 assembled silhouette overlap, and the thin trellis has small cord and slat differences.

The 26 hide-rack sections retain their distinct frame sizes, irregular hide shapes, and individual lacing cords. All 14 assembled and single-cell cases passed support. Thin cords and branch edges remain approximate. The 12 ornaments and statues have closed grounded geometry, including the porcelain vase mouth, carved angel wings, linked figure details and the clock dial. All 31 rubbish models pass support checks. Individual bottle, can and rock poses are taken from the source. The rubbish group averages .774 silhouette overlap and RGB error 2.00. The ash stands and floral bins are at .86–.90 source overlap.

The 140 changed exports use 274,050 triangles. The garden source guard validates 426 altered-input cases and 490 material fields. The other source guard validates 414 altered-input cases and 121 material fields. The final atlas matches 780,420 target and 615,782 outside samples directly. Another 41,730 target and 6,210 outside samples match at the same texel boundary. The finished catalogue uses 13 pages and 128,122,880 RGBA bytes with four mip levels, down from the measured 16-page plan at 155,975,680 bytes for the same materials. The pre-final candidate also has a SHA-verified rollback snapshot at `.runtime/model-quality/havenfall-pre-final-candidate-before-20261119-234715`.

Full native loading passes 836 bindings, zero unresolved, 896,042
triangles, max 4,964, 13 pages and 122.19 MiB four-mip RGBA.
All 316 offline regressions and Ruff F821/F823 pass. Delta receipt
`havenfall-finish-catalogue-geometry-delta.json` verifies all 696 outside-target
vertex/normal streams and source metadata against 65534392fc8c4776c049bfbd215a3a21c1559738. 0 separately audited duplicate shared cap removals retain identical neighboring world surfaces. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/havenfall-garden-and-florals-before-20261119-232757` contains 877 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `099833d6b7ef70094593b8bf52dc9f39effc2ef1` unchanged.

Approved finish-catalogue integration: `b7345a0748cdd156bb89c91bb8a2b531f4cf6537`.

## Live installation and fresh-world smoke test

Installed commit `b7345a0748cdd156bb89c91bb8a2b531f4cf6537` by fast-forwarding the live-linked project with Project Zomboid closed. The loader registered all 836 models and 836 sprites in the isolated Build 42.22.2 HavenFall world. The first inventory probe attempted to construct a script item by tile name. The corrected probe constructed a Moveable and read the matching world sprite. All seven inventory checks passed with the installed commit. The offscreen graphics driver reported unreliable video-memory values, so placement, camera appearance and measured frame times remain pending. Test log `.runtime/model-quality/havenfall-offscreen-test/installed-smoke.log`.

Live rollback `/home/cjstorrs/projects/game-mods/zomboid/.runtime/model-quality/havenfall-live-before-20261120-000208` contains 866 checked mod files and 7 checked configs. The configuration hashes match before and after installation. The isolated test used only its own cachedir and save.
