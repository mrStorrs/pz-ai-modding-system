# Zomboid Workspace Instructions

Independent mod repositories live under `mods/<project-folder>/`. Create and import mod projects there. Run workspace tools from the workspace root. The Codex Zomboid skills are project-local in `.codex/skills/` so they only apply when Codex is working from this repo.

## Project-Local Codex Skills

Before Project Zomboid mod or save work in this workspace, read the relevant local skill completely:

- `.codex/skills/zomboid-modding/SKILL.md` for mod creation, maintenance, packaging, live linking, load-list updates, and general mod workflow.
- `.codex/skills/zomboid-model/SKILL.md` for Project Viewpoint 3D furniture/decor model packs, custom-tile coverage, model validation, and inventory spawn commands.
- `.codex/skills/zomboid-bug-fixing/SKILL.md` for logs, Lua errors, broken behavior, missing assets, save-compatible fixes, and loot/spawn bugs.
- `.codex/skills/zomboid-revive/SKILL.md` for safely reviving and fully healing a dead local B42.20 character in a backed-up save.
- `.codex/skills/zomboid-review/SKILL.md` after any Project Zomboid mod code, packaging, live-install, mod-list, or asset-reference change.
Whenever adding mods, run the `zomboid-review` skill before reporting completion. Include every newly added mod in the review scope, including unmodified Workshop installs and newly enabled mods already on disk.

Do not recreate symlinks from `~/.codex/skills` unless the user explicitly asks. Global symlinks make these skills active outside this workspace.

## B42.20 Migration

Before doing Project Zomboid B42.20 migration, compatibility, live-install,
mod-list, tile-definition, Java-agent, native-patch, or log-error work in this
workspace, read and apply:

`b42.20-codex-instructions.md`

Treat B42.20 as the only active and supported build. Use the game and user-data
roots defined in `b42.20-codex-instructions.md`; do not target retired Project
Zomboid installations or user-data trees.

## Mod Loadouts and Continue

- For every loadout change, resolve Continue's save from the active user-data
  `latestSave.ini` (save name, then mode). Update its `Saves/<mode>/<save>/mods.txt`,
  the main-menu list in `mods/default.txt`, and the intended preset in
  `Lua/pz_modlist_settings.cfg` (normally `b42-4`), unless the user narrows the
  scope. Preserve other saves and presets.
- Use the ID from the selected `mod.info`. Check for existing entries before
  editing. Add or remove `mod = ModId,` inside each game list's `mods { }` block
  and edit the named semicolon-delimited preset line. Preserve load order and
  dependencies. Verify each enabled ID appears once and each disabled ID is
  absent from the intended lists.
- Before reporting a loadout change complete, run
  `.tools/pz-check-continue-mods.sh`. It parses both game lists with
  `ActiveModsFile.read` and checks the full ordered mod lists with
  `ActiveMods.requiresResetLua`. Exit 0 means a match, 1 means a reload is
  required, and 2 means the check failed. Reconcile unintended differences
  within the authorized scope and rerun the check. Report any intentional or
  unresolved difference and the expected Lua reload. If the check could not
  run, report that verification gap.
- Use the active load points above. `Lua/saved_builds.txt` stores character
  builds. Legacy B41 mod-manager files are relevant only when named by the user.

## Map Mods

Before discovering, evaluating, installing, updating, patching, enabling,
disabling, or debugging a map mod, read and apply:

`.codex/instructions/maps.md`

For multi-map work, also read `MAP_MOD_ROLLOUT.md` and `MAP_MOD_CELLS.tsv`
after every context compaction or new session. The map guide defines the
one-at-a-time workflow, dependency and Steam-comment review, physical-cell
ledger, incompatibility handling, same-token whole-directory override rule,
per-map tweaks convention, save safety, and fresh-world validation.

## Patch Mods For Existing Mods

When adding CJS-only behavior to a third-party or Workshop-backed mod, prefer a separate patch/tweaks mod over overwriting the target mod. Overwrite only when a patch cannot safely layer the change, when refreshing from a verified current Workshop payload, or when the user explicitly asks.

Patch/tweaks repos must be named `pz-<mod-name>-cjs-tweaks`, with `<mod-name>` in kebab-case, e.g. CleanUI -> `pz-clean-ui-cjs-tweaks`. Use the same words without `pz-` for the project folder and `mod.info` `id=`, converted to lower camelCase, e.g. CleanUI -> `cleanUiCjsTweaks`.

## CJS 3D Model Mods

Keep Viewpoint models in a separate model mod from the target map/mod's CJS
tweaks. Use display name `CJS <Target Name> 3D Models`, folder and `mod.info`
ID `cjs<TargetName>3DModels`, and repository `pz-cjs-<target-name>-3d-models`.
Example: Grapeseed -> `CJS Grapeseed 3D Models`, `cjsGrapeseed3DModels`,
`pz-cjs-grapeseed-3d-models`.

The model mod owns geometry, textures, Viewpoint bindings, registration code,
and model build/validation tools. Keep gameplay, map, and compatibility repairs
in the separate tweaks mod. Require the target and Viewpoint, without requiring
the tweaks mod, and load after both dependencies. Use the model mod's own ID
for Viewpoint registration so it can be selected independently.

For the active CJS model quality rollout, start with `MODEL_AGENT_WORK.md`.
Query `quality_tracker.py` by pack or sprite and read only the evidence relevant
to the current family.

## Easy Distributions

Only when a task modifies an item's loot distribution, including adding or removing that item from loot tables or changing how often it appears there, read and apply:

`.codex/instructions/easy-distributions.md`

That guide defines how EasyDistro multipliers work, what distribution tables EasyDistro actually scans, how to handle capsule/wrapper loot, and how to preserve sandbox compatibility.

Do not invoke this guide merely because a mod contains loot-related items, capsules, packs, boxes, wrappers, recipes, or other spawning code. Installing, packaging, enabling, reviewing, or changing non-loot behavior does not trigger the guide.

## Workspace Tools

- `.tools/decompile-pz.sh` is a tracked helper for decompiling Project Zomboid Java classes into the ignored `.pz-reference/` tree. It requires a local Vineflower jar at `.tools/vineflower.jar` or `VINEFLOWER_JAR=/path/to/vineflower.jar`.
- `.tools/pz-continue-debug.sh` is a tracked local debug launcher that starts Project Zomboid, clicks through Continue, and captures diagnostics under ignored `.runtime/`.
- `.lua-scripts/` is scratch space for one-off in-game Lua repair snippets. Do not track it unless a script is deliberately promoted into reusable tooling.

## Backups and rollback

Use the existing Git commit as the rollback for committed mod files. Make a
verified timestamped copy before changing affected files Git cannot restore,
such as live configuration, direct installs, or uncommitted content at risk.

CJ manages Zomboid save backups separately. Create a save backup only when CJ
explicitly requests one. This rule also applies when another local workflow
calls for an automatic save backup.
