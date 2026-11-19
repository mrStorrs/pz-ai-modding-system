# cjsErikasTiles3DModels source quality review

2026-11-18. **6/6 families and 76/76 variants reviewed.**

0 families and 0 variants are not yet completed. In-game checks remain pending.

Current native budget: 50,982 triangles, maximum 3,424, 1 atlas pages, 11,141,120 RGBA
bytes with four mip levels (10.62 MiB).
These are static asset checks; in-game checks remain pending.
All 310 offline regressions.


# Parent approval: three-bay white bookcase with observed surfaces

Independent source-grid inspection found THREE real bays: the child four-bay geometry was hidden by raw projected paint and a high outer alpha IoU. Parent removed the false shelf, recovered actual two interior shelf heights and opening depth from source front/back corners, retained one joined closed carcass/back and grounded base, and corrected small observed E/N horizontal origin offsets without changing physical height or lifting the floor. Kept external overall dimensions, source IDs/properties and all four observed content/facing variants. Rear plenum depth/hidden construction remain inferred.

Replaced front-only alpha photo mapping and uniform hidden surfaces with opaque physical-plane paint. All four original facings supply observed side/back/wear. Actual source-camera visibility buffers restrict sampling to each owning plane, and only that plane's observed paint seeds fill its unobserved portion. This removes projected foreground shelves and triangle ghosts on backing/interior walls, preserves rear weathering from supplied rear views, and avoids empty alpha surfaces. Actual geometric normals and source-view diffuse exposure are retained, with brightest white paint bounded by physical albedo; no emission or exact photometric-equality claim. Textures are cropped physical-plane fields with a shared per-build geometry/visibility cache, not per-triangle images or per-frame work.

Final source-density-v5 isolated native4bindings/752triangles(188/facing),1024x1024atlas. Increased physical paint sampling from64to80pixels/metre to retain original vertical source detail; final full-pack atlas allocation must remain modest. Geometry/normals exactly equal independently support/native-probed v4. Each serialized facing is one positive closed consistently wound connected shell, zero duplicate/degenerate/unpaired/multiple edges, finite ground root. Native Cooker all4 confirms height2.003000021,12 outward floor triangles and.431256018561 contact area. Actual normal rays9/facing traverse all THREE bays to inner backingY-.29;3 vertical rays/facing hit true shelf topsZ1.431/.772/.105. Nine independently marked sourceS interior corners within1.6px. Original four source images, original source grid, all actual front/rear/side and fixed-source pairs personally inspected. Fixed outlineIoUs .988473/.987545/.989312/.988410 with all bounds within1pixel. Source/cache/cold/warm/reverse/localUV checks pass. No remaining static findings. Runtime placement/pickup/camera and measured frame times pending.

Added explicit original bay/shelf/support counting and interior landmark checks to the model skill and builder contract, because high silhouette overlap had concealed an extra shelf.


Full native loading passes 76 bindings, zero unresolved, 3,968
triangles, max 256, 1 pages and 5.31 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`erikas-refined-three-bay-white-bookcase-geometry-delta.json` verifies all 72 outside-target
vertex/normal streams and source metadata against de5de1a7ccd9d4a6a1614dd4abcd6b902558ee47. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/erikas-refined-three-bay-white-bookcase-before-20261118-091529` contains 90 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de5de1a7ccd9d4a6a1614dd4abcd6b902558ee47` unchanged.

Approved refined-three-bay-white-bookcase integration: `8034e699177a4d03f7a9cc5d6ed5b9150cf68bae`.


# Parent approval: dark three-bay bookcase with observed wood surfaces

Parent replaced draft overlapping boxes, slightly misplaced shelf/depth/cap landmarks, raw front alpha projection, and undifferentiated hidden rear finish. Original images establish the same three-bay carcass as the white case; built one joined closed body with two correctly positioned shelves, actual recessed back plane and finite grounded base. Recovered opaque plane-owned wood/grain from every original facing, including opposite-side and rear appearance. Source-camera visibility buffers restrict paint sampling to each physical plane and extend only that plane's own observed paint into hidden portions. This prevents foreground shelf projections and triangular finish ghosts across the rear/interior. Actual normals and physical source-view exposure retained. No source art/properties/IDs changed. Hidden rear plenum/underside construction remains inferred.

Extracted an explicit shared bookcase build helper rather than duplicating the previously approved white generator. The four approved white variants preserve exact vertices/normals/UV/material names/image bytes across extraction, independently compared against the pre-refactor module. Dark wood fallback is sampled from the observed opaque outer-side wood, independently of white paint.

Final three-observed-bays-v1 native4bindings/752triangles(188/facing). Each actual serialized facing is one positive closed consistently wound connected shell with finite ground root; zero duplicate/degenerate/unpaired/multiple edges. Native Cooker all4 confirms height2.003000021,12 outward floor triangles and.431256018561contact area. Nine normal rays/facing pass through all THREE bays to backingY-.29;3 vertical rays/facing hit the actual shelf tops1.431/.772/.105. Original source4facings/sourcegrid and all actual FRS/fixed-source pairs personally inspected. Fixed outlineIoUs .988470/.987729/.989557/.988407; all bounds within1pixel. Source/cache/cold/warm/reverse/localUV pass. No remaining static findings. In-game placement/pickup/camera and measured frame times pending.


Full native loading passes 76 bindings, zero unresolved, 4,192
triangles, max 256, 1 pages and 10.62 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`erikas-refined-dark-three-bay-bookcase-geometry-delta.json` verifies all 72 outside-target
vertex/normal streams and source metadata against 8034e699177a4d03f7a9cc5d6ed5b9150cf68bae. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/erikas-refined-dark-three-bay-bookcase-before-20261118-092316` contains 91 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de5de1a7ccd9d4a6a1614dd4abcd6b902558ee47` unchanged.

Approved refined-dark-three-bay-bookcase integration: `d7f91d667eeeeb7123bbc45881d36cb14afe7e4e`.


# Parent approval: two-bay medium oak bookcase and shared paint

Independent original-grid inspection confirms TWO bays and ONE central shelf; the draft's three-bay/two-shelf construction was hidden by projected artwork and outer alpha scores. Parent rebuilt source-measured height1.480, top underside1.425, one shelf .700.. .755, grounded base top.105 and opening backingY-.29. Joined all boards into one closed finite carcass, retained source-facing origins and original properties/IDs/art, and recovered surface-owned opaque oak from all four original views. Opposite-side and rear grain/wear now come from those supplied references. Per-source visibility buffers restrict paint to its physical plane; hidden portions extend only that plane's observed finish. Hidden rear plenum/underside joinery remain inferred.

Extended the existing explicit bookcase helper to accept this observed board layout. Shared byte-identical paint fields by deterministic content keys and collapsed uniform fields to identical one-pixel colors. Independently proved every face of all12 white/dark/oak variants retains exact vertices/normals/UV and identical material image size/RGBA bytes, except uniform images collapsed to the same constant color. White/dark generated images61->24 each and pixels284905->124148 each; oak53->22 images/213225->93924pixels. Cold/warm/reverse/source/localUV all12 pass. No per-frame work added. Actual full-pack allocated memory and before/after approved-surface views are checked separately.

Final shared-paint-v2 isolated native4bindings/560triangles(140/facing). Each actual serialized facing is one positive closed consistently wound shell with finite ground root; zero duplicate/degenerate/unpaired/multiple edges. Actual native Cooker all4 confirms height1.480000019,12 outward floor triangles and.431256018561 contact area. Six normal rays/facing traverse the TWO real bays to backingY-.29;2 vertical rays/facing hit the actual shelf tops.755/.105. Nine independently marked sourceS interior/cap corners within1.6px. All original4facings/sourcegrid and actual front/rear/side/fixed-source pairs personally inspected. OutlineIoUs .985002/.984042/.986424/.985083, all bounds within1pixel. No remaining static findings. In-game placement/pickup/camera and measured frame times pending.


Final full-pack allocation76bindings/4224triangles/max256 remains one atlas page, falling from11141120to5570560RGBAfour-mip bytes(10.625to5.3125MiB), a50%reduction while adding all4oak models. All72outside-target vertex/normal streams and original source metadata unchanged. All8previously approved white/dark actual before/after front/rear/side comparison rows personally inspected, alongside the final4oak rows.

Actual approved serialized before/after appearance check renders all8white/dark models from front/rear/side: all24rendered images have0changedpixels and0RGBerror. The material sharing is a measured memory saving with identical actual exported appearance in those views.


Full native loading passes 76 bindings, zero unresolved, 4,224
triangles, max 256, 1 pages and 5.31 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`erikas-refined-two-bay-oak-bookcase-geometry-delta.json` verifies all 72 outside-target
vertex/normal streams and source metadata against d7f91d667eeeeb7123bbc45881d36cb14afe7e4e. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/erikas-refined-two-bay-oak-bookcase-before-20261118-093255` contains 91 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de5de1a7ccd9d4a6a1614dd4abcd6b902558ee47` unchanged.

Approved refined-two-bay-oak-bookcase integration: `39d28c54b7dfaa6c521cebfe4c063bec49bb4879`.


# Parent review: grey and black folding chairs

Rebuilt all eight source facings from the frozen candidates. Corrected the grey candidate's wrong facing order, oversized height and backwards frame; replaced coarse projected strips with finite molded pan/back shells, a rounded raised seat pad, bent continuous tubular U-frames, real folding hinges, pan supports, back mounts and four grounded feet. Preserved original source art, all sprite IDs and properties. Own observed grey/black plastic, coated steel and dark foot materials remain separate; native lighting retains true normals. Kept rounded parts in physical object space and removed protruding support rails.

Every restored original, source landmark grid, actual serialized front/rear/side and fixed original-camera pair was independently inspected. Source front and rear pairs show different backrest inclination and foot stance. The rear construction is explicitly inferred as a separate open-chair pose, with narrower primary lower frame and finite transverse hinge axles, not a claim that these are four identical rigid rotations. Hidden joinery/undersides are inferred; source baked wear, soft shadow and subtle pad shaping are approximated by the finite geometry and sampled colors. No ground-shadow rectangle is modeled. Fixed original alpha IoUs S .740036/E .739401/N .711661/W .667963; outer bounds within two pixels. These are honest residual source differences, not a claim of pixel-exact reconstruction.

Final isolated padded-pan-v13 passes native loading eight bindings/13,696 triangles (1,712 each). Actual serialized directed topology: each model20 closed positive components; no duplicate, degenerate, unpaired or multiple edges, finite unit normals. Independent triangle-contact graph connects every part to four finite floor roots,41 contacts in S/E and39 N/W. Actual native Cooker confirms all eight at floor Z0,32 correctly wound finite floor triangles each; see parent-native-floor.json for exact heights/areas. Cold/warm/reversed-order geometry and image bytes identical; local UVs valid and all original source bytes unchanged. Geometry-support and source-cache receipts are in erikas-chair-parent. This adds offline geometry/materials only, with no per-frame work. In-game placement, pickup, camera and measured frame times remain pending.


Full native loading passes 76 bindings, zero unresolved, 15,872
triangles, max 1,712, 1 pages and 5.31 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`erikas-refined-molded-folding-chairs-geometry-delta.json` verifies all 68 outside-target
vertex/normal streams and source metadata against 39d28c54b7dfaa6c521cebfe4c063bec49bb4879. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/erikas-refined-molded-folding-chairs-before-20261118-102312` contains 91 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de5de1a7ccd9d4a6a1614dd4abcd6b902558ee47` unchanged.

Approved refined-molded-folding-chairs integration: `0aea7ea6839065a421b0d56ab36059925602afbf`.


### Erika litter: parent reconstruction and final review

Completed all 56 trash_erika_01 variants from the original packed art. I replaced the shallow candidate slabs with separate supported cans and recessed ends, actual bottles with shoulders/necks/caps and fallen orientations, crumpled and folded papers, printed packets, hollow snack and paper bags, an open food tray with individual contents, joined woody stems, two/four stones and curved individual fallen leaves. The final paper19/21 correction inserts a real single crease into both caps and boundary; actual exported tops fit two planes within 4.9e-8 world units, eliminating rear-view triangulation artifacts. All object parts use finite physical surfaces and real outward normals.

Personally inspected every original and all 56 actual front/rear/side exports plus fixed-scale original-camera pairs. Serialized final geometry passes directed closed-shell, positive-volume, duplicate and finite-normal checks. All 56 final vertex/normal streams exactly match the independently probed supported candidates (54 from final-shaped-litter-v7 and corrected19/21 from single-crease-v9). Candidate probes establish finite floor contact and actual part connectivity; ray intersections verify tray/bag cavities, snack mouths, recessed can ends, and the original six twig group counts. Source/cache/reverse-order/localUV checks pass for all56; production and tested generators are AST-identical. Final metadata/source hashes/native loader pass. All60 actual front/rear/side renders of the already approved20 shelves/chairs are pixel-identical to the SHA rollback, despite repacked UVs.

Opaque sampled bottle finish, unseen backs, thickness and organic folds are inferred from the available single sprites. These remain lightweight reconstructions; tiny printed/organic silhouettes are approximations, not exact recovered source geometry. Fixed-camera alpha IoU ranges roughly .595–.980 across the56; rounded cans, crumpled paper and twigs retain small contour differences. Own-surface exposure uses shared fields; no emission, false normals, alpha-hidden bodies or per-frame work. Four lying bottle/packet finishes were adjusted after lit comparison, with improved measured footprint RGB error and unchanged geometry. Bright baked source art cannot be reproduced under every light; measured saturation and final per-sprite source/camera metrics are recorded under erikas-trash-parent/fixed-final. Hidden surfaces remain an honest source limitation.

Evidence: erikas-trash-parent/parent-final-serialized-geometry-v9.json, parent-single-crease-v9.json, parent-source-cache.json, parent-production-equivalence-v9.json, parent-geometry-support.json, parent-native-floor.json, parent-openings-and-joins.json, independent-source-wood-components.json, parent-approved-20-appearance-v9.json; final actual pack comparisons erikas-refined-litter-objects-pack-review-v1/00..11.png. Full native build log erikas-refined-litter-objects-v9-build.log;310-test log erikas-refined-litter-objects-v9-tests.log. No remaining fixable static review findings; no claim of in-game validation or measured game performance.

Full native loading passes 76 bindings, zero unresolved, 50,982
triangles, max 3,424, 1 pages and 10.62 MiB four-mip RGBA.
All 310 offline regressions and Ruff F821/F823 pass. Delta receipt
`erikas-refined-litter-objects-geometry-delta.json` verifies all 20 outside-target
vertex/normal streams and source metadata against 0aea7ea6839065a421b0d56ab36059925602afbf. No remaining static findings. In-game placement,
pickup, camera appearance and measured frame times remain pending.
Rollback `.runtime/model-quality/erikas-refined-litter-objects-before-20261118-114831` contains 91 mod files and 7 configs SHA-verified
before integration. No live, source, map, load-list or save changes. Live commit `de5de1a7ccd9d4a6a1614dd4abcd6b902558ee47` unchanged.

Approved refined-litter-objects integration: `739177dfc0167a820e6a761cca91349b13f4cd40`.


## Completed pack installation

The closed-game installation fast-forwarded the clean primary and existing live symlink to approved `739177dfc0167a820e6a761cca91349b13f4cd40`. All 76 variants across six families are reviewed. Every installed file matches the private reviewed worktree byte-for-byte. Active native parser, source hashes, registration, 42.22/common packaging and dependencies pass again on the installed path; 76 bindings, 50,982 triangles, zero unresolved. No game was launched; in-game behavior and measured frame times remain pending.

Rollback `.runtime/model-quality/erikas-preinstall-20261118-202848` contains 90 previous mod files and seven configuration files, all SHA-verified. All seven live configuration files remain unchanged. No map, load-list or save changes. Receipt `.runtime/model-quality/erikas-install-rollback.json`; installed validation `.runtime/model-quality/erikas-installed-validation.log`.
