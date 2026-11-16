# Raven Creek visual review — 2026-11-15

Model-complete at installed local commit f7cea8c. All four custom source sprites
are covered: aaaa_RC_0 and _1 are solid freestanding sign bodies; _4 and _5 are
thin cutout Arsenal artwork. No geometry replacement was needed after comparison.

Original packed artwork and actual front/rear meshes were inspected in
`.runtime/model-map-audit/raven/`; original source tiledefs/pack match Workshop.
Native installed Viewpoint parser/OBJ/MTL/PNG checks rerun successfully: four
models, four bindings and forty triangles. Registration syntax and packaging are
unchanged. The installed direct-child project link resolves to this clean commit.
Source text, cutout transparency and separate panels are preserved. There are no
per-frame scans, gameplay changes or source-map mutations.

This certification covers the four custom sign models, not every Raven Creek
scenery tile. Floor alignment, pickup and the source light behavior remain
pending in-game checks. No new live files were written and no save backup made.
