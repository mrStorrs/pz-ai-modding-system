# Family 13 boiler-room ladder

One variant, `shisan_rpd5_30`. Started December 5, 2026 at 19:29 PST.

The Workshop and installed `shisantiles.tiles` both identify this as the only Boiler room Ladder, with no Facing, grid, or wall-attachment property. The adjoining tiles are other fixtures, including the two table facings at 28 and 29. The Workshop and installed ladder art agree pixel for pixel, including trim metadata.

The one available sprite shows an almost edge-on leaning ladder. The readable features are two weathered gray-brown members, a teal-green top, a faded blue rectangle on the near edge, a pale longitudinal scrape and dark brown feet. The slatted cast shadow helps establish the open rung structure. I inferred the exact width, seven-rung layout, gray-brown timber finish, full-width molded top, short protective shoes, and the wear on unseen faces. The cast shadow remains part of the reference sprite.

I opened `source-current.png` and `source-close.png` before modeling. I opened `comparison.webp`, the 900 × 200 `new/shisan_rpd5_30.webp`, and the fixed-canvas `fit.png` after rendering the actual exported OBJ with backface culling from 0°, 90°, 180°, and 270°. The old asset read as two narrow sticks from every angle. The front and reverse now show the complete assembly and open bays, with both shoes visible. The two edge views show the lean and cap depth. I strengthened the blue patch and pale scrape after the first review, varied the darker rail finish, then reopened the rebuilt comparison. The blue patch reads only on the observed edge. The side view still compresses the secondary rail into a darker edge, and the fixed-scale overlay shows the largest remaining mismatch near the feet.

- Fixed-game-projection silhouette fit rose from 0.9147 to 0.9819. Raw IoU rose from 0.6756 to 0.8442. The entire mesh fits inside the 128 × 256 source canvas.
- Parsed the exported OBJ and confirmed 12 closed shells with paired directed edges, positive volume per shell and nondegenerate triangles. Both shoes touch Z=0. All 14 rung-to-stile joints and both cap and shoe joints overlap in ladder-local coordinates.
- The installed Viewpoint loader parsed the one-binding manifest, loaded OBJ/MTL/PNG, and validated finite vertices, winding, UVs, 192 triangles and four mip levels from the 128 × 128 atlas. The previous mesh was 156 triangles.
- Repeated the build and matched asset and preview bytes. All five cells in the requested 900 × 200 export contain rendered content.
- Offline model only. The generator adds no runtime hooks. In-world placement and runtime frame time remain unmeasured.

To reproduce from the workspace root, run `python .runtime/rated-rework-04/13/build.py`. The script uses the saved dimensions and existing audit, source art, and review renderer. The optional `--fit` reruns dimensional fitting.
