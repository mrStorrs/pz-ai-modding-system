# Family 28 · Bar / Cammy White

Reviewed four Raccoon City variants. The installed model pack was the comparison baseline. The local Workshop version of `shisantiles.tiles` parsed through the last byte and identified the four facings as S, E, N and W. Trimmed pixels from its `shisantiles.pack` matched all four catalogue references byte for byte.

The source depicts a seated Cammy White figure with a red beret, red gauntlets, green costume, long blonde braids and black boots. The figure sits on a backless teal cushion with a silver seat rim, narrow dark pedestal, silver collar, flared metal floor plate and an open T-shaped footrest. The footrest crosses the view on S/N, foreshortens toward the viewer on W and recedes behind the boots on E. The four sprites are facings of the same design and finish.

The rebuild traces a 0.013-tile-thick cardboard shell for each source pose, keeping the visible arm openings and the original artwork on the exposed face. The reverse and cut edges use a kraft finish. Each direction turns the same solid stool geometry. Its textures sample the original teal cover, metal collar, footrest and base, with localized grain and wear on the inferred kraft backing. The stool profile, the hidden boot connections in N/W and the small rim clips that support the S/E boards are inferred from the visible construction and the cutout conversion.

## Visual self-review

Opened the enlarged [source sprites](source-detail.png), then compared all four source/current/export rows in the [comparison sheet](review-sheet.png) and opened the [edge and reverse sheet](edge-sheet.png). Every model view was rendered from the exported OBJ with depth testing and backface culling. The final sheets show both face orientations and both narrow edges of each board.

- **S / 32** shows both boots, the teal rim behind the thighs and the footrest extending to the right. The printed gauntlets and cap remain distinct from the cardboard edge.
- **E / 33** retains both bent knees and boots. The T bar recedes behind the figure in the source view and becomes visible in rotation.
- **N / 34** shows the print's braid and back detail above the rim, the long boot to the right and the footrest to the left.
- **W / 35** shows the opposite braid and knee arrangement, with the footrest bar across the foreground.
- The first pass clipped the S/E thighs and boots. The next pass brought them back but allowed the seat to cover the near thigh. Retuned the board mount and restored the knee gaps. A close reverse view exposed a print atlas overlap that had colored the metal pedal joint red. Moved the print and fixture materials into non-overlapping rectangles and reopened both sheets.

The cutout was fitted to each source-facing sprite. Printed depth cues compress in oblique views and collapse to the finite edge when viewed side-on. The source's cast shadow and baked metallic highlight are approximated by solid geometry and sampled finishes. In-world placement and lighting remain unverified.

## Verification

| Sprite | Facing | Source-fit F-score | Raw IoU | Exported triangles |
| --- | --- | ---: | ---: | ---: |
| shisan_furniture_5_32 | S | 0.9924 | 0.9140 | 1,536 |
| shisan_furniture_5_33 | E | 0.9919 | 0.9159 | 1,464 |
| shisan_furniture_5_34 | N | 0.9907 | 0.8922 | 1,548 |
| shisan_furniture_5_35 | W | 0.9904 | 0.9031 | 1,560 |

All four 900 × 200 WebP strips and their OBJ/MTL/PNG assets regenerated with identical hashes. The installed Viewpoint manifest parser and mesh loader passed all four model bindings, 6,108 triangles, texture/mip checks, finite vertices and UVs, and native normal winding. Independent serialized geometry checks passed paired directed edges, positive volume in every shell, floor contact and board-to-seat support. Every model uses one 256 × 256 atlas and fewer triangles than its 2,616-triangle predecessor. The draft adds no runtime code. Frame time was outside the offline review scope.

[Generator](build.py) · [Verification script](verify.py) · [Native and mesh check log](validation.log) · [Rebuild hashes](repro.sha256) · [Asset manifest](assets/package.properties)
