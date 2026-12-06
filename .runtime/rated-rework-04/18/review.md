# Family 18 · Garage voltage converter

Reviewed all six exports for queue item 1145. The Workshop and active local
`shisantiles.tiles` matched byte-for-byte. The parser consumed all 3,520
entries and confirmed three two-tile facings. The source comparisons use the
catalogue's original packed crops.

The source shows a floor-mounted, green painted steel electrical enclosure.
The tall bay has a raised, sloping hood, two dark inspection windows, paired
metal pulls, a red warning placard and a projecting dark concrete footing.
The short bay has a flat lid, upper vertical louvers, framed dark display,
yellow-edged placard, two lower rectangular ports and its own smaller footing.
The rear art shows panel seams, streaks and grime at the base. The six images
are cuts of this one finish and assembly. The two panels' hidden returns and
the exact depth of the glazing and ports are inferred. The ports and grille
have dark backing behind their relief. Roof and footing wear uses
source-matched material colors and generated patches. The labels, glazing
color, and exposed panel wear use rectified source pixels.

| Facing | Grid tiles in order | Fit of joined exports | Raw IoU |
| --- | --- | ---: | ---: |
| South | 112 at 0,0 · 113 at 1,0 | 0.9872 | 0.9493 |
| North | 110 at 0,0 · 111 at 1,0 | 0.9957 | 0.9597 |
| East | 115 at 0,0 · 114 at 0,1 | 0.9837 | 0.9413 |

The fixed projection uses the original packed offsets and a padded canvas.
The lower individual fits for 110 (0.8072), 113 (0.8476), 114 (0.8735) and
115 (0.9421) reflect screen-space cuts through the source assembly. Their
closed world-space parts meet on the tile plane and the joined meshes meet
the 0.95 fit gate in all three facings. The largest remaining assembly
silhouette discrepancy is the short concrete pad's front projection,
particularly from the south and east. See [fit overlays](assembly-fit.png).

## Visual self-review

Opened the enlarged source crops, the original model renders, the six final
WebP comparison rows at 0°, 90°, 180° and 270°, and the larger front, reverse
and side views rendered from each pair of joined exported OBJ files. The old
rear cuts exposed transparent areas and repeated controls in some orientations.
The final rear is closed and carries the source's service-panel wear. The
slope was too wide and the handles too long in the first pass. Tightened both,
added the source fascia markings, and removed a thin sprite-cut artifact from
the back finish before rebuilding and reopening the comparison sheets.
The final front shows two framed inspection windows and one control section.
The hood, footing and panel continue across the join in each assembled view.
The concrete grain and unobserved end faces remain approximations.

## Mesh and load checks

- The six 900×200 WebP strips decode successfully. Every strip uses the job's
  angle, scale and source reference.
- Checked all exported solids for finite positions, interior UVs, non-zero
  triangle area, paired opposing edges and positive signed volume. The installed
  Viewpoint manifest and OBJ/MTL/PNG loader accepted all six assets and returned
  finite vertex data, outward triangle normals and four mip levels.
- Each installed pair would contain 940 triangles across its two tiles.
  The candidate uses one shared 512×512 RGBA atlas with 1 MiB of base-level
  pixels. There is no new runtime code. Runtime render and upload costs remain
  unmeasured. An integration run should check pickup and placement in the three
  facings, inspect the tile join, and compare chunk-streaming frame times in a
  representative location with several cabinets.
- The nine exported asset files and six WebPs reproduced byte-for-byte. Run
  `python3 -B build.py` and `bash check-native.sh` from this directory.
- This directory contains a preview pack. Pack integration and live
  validation remain pending.

[All before and after strips](comparison.png) · [Joined exported models](assembly-comparison.png) · [Native loading](native.log) · [Per-variant fit and bounds](checks.json)
