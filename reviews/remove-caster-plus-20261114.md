# Caster Plus removal and remaining fishing audit

## Result

Removed CasterPlus from mods/default.txt, Lua/pz_modlist_settings.cfg and four current Sandbox save loadouts listed in loadouts/remove-caster-plus-20261114.json. Unlinked the live Caster Plus project symlink; source project and Workshop subscription remain untouched. Default and Continue lists match at 424 entries. All four remaining fishing IDs remain enabled. No installed mod.info dependency on CasterPlus found.

SHA-256 verified copies of all four saves, affected configurations and removed mod payload: `.runtime/remove-caster-plus/20261114-235556/`. Caster-specific saved items/trophies may lose their definitions when loading without the mod; no inventory or world data was rewritten.

## Findings

- Medium, balance overlap: TwisTonFire - Better Fishing/42.18/media/lua/shared/BetterFishing.lua sets skillSizeLimit[8] and [9] to 45. PeixesBRExpansion/42/media/lua/shared/Fishing/PeixesBRX_Lendarios.lua sets legendary maxWeight to 45 expecting level 10. Active vanilla shared/Fishing/Fish.lua:91–97 checks maxWeight <= skillSizeLimit, so these fish become eligible at level 8. This does not guarantee a catch; lure/location and other gates still apply.
- Medium, upstream setting bug: BetterFishingSandBoxShim.lua _bool uses `type(v) == "boolean" and v or default`; explicit false with default true returns true. Disabling custom size tables therefore does not restore vanilla progression. No patch applied in this removal/audit task.
- Low, Viewpoint validation gap: ShowFishAbundance SFA_Render.lua uses IsoUtils.XToScreenExact/YToScreenExact and isometric zoom, without an explicit Viewpoint projection path. Overlay placement needs in-game confirmation.

## Compatibility traced

Knox Aquarium KA_Compat_PeixesBR.lua explicitly registers BR species/art. KA_Catches.lua wraps ISPickupFishAction.PickupFishUpdate and forwards to the original. BR CatchScreen wraps Fishing.States.PickupFish.start and forwards to upstream; BR PegadaGrande is disabled and does not replace the pickup action. BR Fish.new/createFish hooks preserve upstream functions. Better Fishing changes Fishing.Utils catch conditions and size tables; Show Fish Abundance reads abundance and renders an overlay. No direct destructive hook collision found across these paths. BR supplies a vanilla FishWindow replacement; actual UI layout alongside Better Fishing and Viewpoint remains untested. Knox Aquarium tank rendering in Viewpoint remains a known limitation from the installation review.

## Verification and limits

Compared every affected list to its backup, verified CasterPlus absent and remaining fishing IDs present; default and Continue list order matches. No relevant fishing ERROR/Exception lines found in current console.txt, but that log is not a post-removal run. No game launch, fishing session, save reload or performance measurement performed. Fully exit/restart the game before testing. No production Lua changes or unrelated files staged.
