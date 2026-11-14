# Viewpoint nightly compatibility follow-up

The supplied crash report identifies PVNV (ProjectViewpointNearVegetation) as the fatal renderer blocker: its AlphaSampling.onSource tries to replace an old inline block in lib/sample_sprite.glsl. Viewpoint 0.1.7-rc4 instead includes lib/sample_sprite_body.glsl, with ART_* sampler macros and an additional dithered filter.

Installed viewpointCjsTweaks commit `abb098b` (1.0.1). It adapts the existing Near Vegetation hook to the nightly include/body layout, preserving UV correction, wireframe behavior, all filtering choices and the complete original translucent path. Cutout rejection precedes filtered color sampling as upstream intended. Unknown layouts fail explicitly; application is idempotent. Upstream JARs are unchanged. Only shader preparation is affected; no per-frame scan or polling added.

Both affected upstream Workshop manifests were checked against current Steam API/local download state: Near Vegetation 8039257081111920343 remains 0.3.16; Visceral 2986379335750370 remains 1.3.0. Neither supplies the rc4 fix. Records/decompiled reference and previous tweak JAR/approval configuration are under `.runtime/viewpoint-nightly-compat/`. No saves or save backups were made.

Review/validation: reproduced original exception using the installed AlphaSampling class and actual nightly shader; regression checks pass for wrapper routing, cutout ordering, complete translucent preservation, filters/macros, repeated application, and unknown-layout rejection. Existing two-class list port and three game descriptors still pass. Syntax/build, diff whitespace, metadata/dependencies and direct-child project symlink verified. Exact new JAR hash approved with the default prompt policy unchanged. GPU shader linking and first-person gameplay still require a full restart; the active game was not closed or controlled.

Add-on redundancy: compared old/new core class sets and inspected implementations. New DoorModels/DoubleDoors support third-party models rather than supplying the add-ons' assets. Tree rendering classes predate this nightly; Near Vegetation still adds unique animated seasonal near-tree models. ArtShelves is a texture-atlas allocator, not furniture content. No proven fully redundant add-on was removed.

Remaining known limitation: Visceral reports changed model shader layout and falls back to plain/uncut models; this patch does not restore wound shaders. Its vertexPath reflection error occurred in the retry path after renderer-program failures. This follow-up does not claim complete rc4 compatibility for every visual add-on.

Undo: revert abb098b in viewpointCjsTweaks or restore the previous JAR from the rollback directory, then restart. Preserve later configuration changes when reverting native approvals.
