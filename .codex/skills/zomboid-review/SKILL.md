---
name: zomboid-review
description: Performance-first Vigil review for Project Zomboid B42.20 mod code changes, bug fixes, live installs, and post-change audits. Use after any code changes made while using zomboid-modding or zomboid-bug-fixing; use when asked to review or audit Project Zomboid mod changes; use for B42.20 packaging, Lua/Kahlua API, Java bridge calls, loot/EasyDistro, save data, scripts, sandbox options, UI, world entities, economy, or live-install risk checks.
---

# Zomboid Review

Use this skill as a focused review gate for Project Zomboid mods. The goal is to catch failures that local syntax checks miss: active load roots, B42 packaging, live-install drift, Kahlua/Java API mismatches, save-state shape, loot paths, and end-to-end gameplay contracts.

## Run the Review

The calling agent delegates every review to one subagent using `spawn_agent` with `agent_type: "vigil"`. Use Vigil directly for this skill. Assign a fresh absolute report path under the target worktree’s `.dreamers/reviews/` and request the complete report in both the artifact and Vigil’s final reply.

Include the following in the prompt, even when Vigil inherits the conversation:

- **Context and review basis** — the user’s requested behavior, acceptance criteria, and additional review notes. Include the absolute plan path and any applicable verbatim Grill transcript if available. Otherwise say `no plan binding` and summarize the agreed requirements.
- **Prior work and evidence** — the worktree and base ref or exact diff scope, changed file paths, relevant game and loadout details, known risks, and absolute paths to available logs, tests, and profiling results. Distinguish verified results from assumptions.
- **Performance and Zomboid constraints** — include the full Performance Gate below verbatim and state that it takes priority. Provide this skill’s absolute path and direct Vigil to read it in full and apply the Baseline Gate, Causality Review, and all applicable packaging and domain checks. Pass task-specific instructions and exceptions explicitly.
- **Deliverable and definition of done** — review the scoped change using Vigil’s report format and the Findings Format below. Report the performance gate result and evidence even when there are zero findings. Include any remaining in-game verification. Vigil may inspect files and run read-only checks. Its assigned report is its only write, with code, tests, live installs, saves, and Git changes owned by the calling agent.

Wait for Vigil’s report before closing the review. For implementation work, the calling agent applies focused fixes for confirmed findings, reruns the relevant checks, and sends the revised diff and evidence to Vigil for follow-up. If Vigil cannot run or return a report, record the review as pending.

## Performance Gate

Performance is the highest engineering priority. Review it first on every change. Favor stable frame times, responsive input, low allocation and GC pressure, and bounded CPU and memory use over extra features, convenience, implementation speed, and cosmetic polish. Preserve correct gameplay and save integrity as minimum requirements. Simplify or defer behavior that cannot meet both requirements.

- Trace every changed runtime entry point. Identify how often it runs, what its work scales with, what it allocates or retains, and how it behaves when events arrive in bursts. Pay particular attention to render, tick, input, inventory refresh, chunk streaming, and loops over players, entities, containers, or items.
- Flag per-frame scans, sorting, reflection discovery, filesystem access, repeated logging, and avoidable Lua–Java calls or allocations. Prefer existing events, cheap early exits, bounded work, and caches with explicit invalidation and limits. Trace cache cleanup on world unload, session change, or entity removal when relevant.
- For material changes to hot paths or resource use, compare before and after under the same workload. Use representative late-game saves and supported speed multipliers where relevant. Check frame-time spikes, input responsiveness, allocation and memory growth, or the specific metric that reflects the affected path. A successful functional test or average FPS alone does not establish performance.
- Treat a demonstrated material regression or an unbounded hot path as at least High severity. If measurements are unavailable and static review cannot bound a credible material risk, leave the performance gate open and state the exact workload and metric needed. Changes with no runtime impact need only a brief explanation.

## Baseline Gate

Run these checks before domain-specific review:

- Read and apply `b42.20-codex-instructions.md`; review evidence only from the active B42.20 game and user-data tree.
- Identify the changed files: `git status --short`, `git diff --stat`, and targeted `git diff` in the mod repo. Preserve unrelated user changes.
- Identify the mod root, mod ID, version folder selected by B42.20, and live install path. Prefer `42.20/mod.info`, but recognize a compatible generic `42/mod.info` fallback; do not rely only on root metadata.
- For third-party or Workshop-backed mods, verify that the local Workshop source was checked before local patching or closeout. Inspect `/media/cjstorrs/windows/Program Files (x86)/Steam/steamapps/workshop/content/108600`, match by `mod.info` `id=`, active version folder, and relevant files, and flag the change if Workshop already contains the compatible fix/update.
- For project-backed live installs, verify the live entry is a direct child symlink under `/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods`, its name matches the project folder casing, `readlink -f` resolves to the project mod folder, and the symlink resolves to the expected versioned `mod.info` and assets. If a project-backed live entry must be repaired, use `~/projects/game-mods/zomboid/link-project-mod.sh <modFolder>`.
- Inspect the latest relevant logs before declaring success. Prefer `/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/console.txt`.
- Search logs for families of errors, not one line only: `ERROR`, `Exception`, `stack traceback`, `attempted index`, `No implementation found`, `Recipe.Load`, `ItemPickInfo`, `unknown SandboxOption`, `Could not assign`, `cannot get ID`.
- Run Lua syntax checks for changed Lua files when possible, but treat `lua5.1 loadfile` as syntax-only. It does not validate PZ globals, Kahlua userdata, Java method signatures, event payloads, or live render behavior.
- Check line endings in touched hunks for Windows-origin mods. Mixed CRLF/LF or broad newline churn is a review finding unless intentionally normalized.

## B42 Packaging And Load State

Check packaging and enablement when files, installs, or mod lists changed:

- Confirm the B42.20-selected version folder and lowercase `common/` companion folder. Require `42.20/` for new or B42.20-specific CJS payloads; allow a verified generic `42/` fallback from an otherwise compatible upstream mod.
- Confirm poster/icon paths exist relative to the `mod.info` that PZ will actually load.
- Verify dependency IDs and B42 `require=\ModID` syntax against installed mod IDs.
- Check every active load point touched by the task: save `mods.txt`, `mods/default.txt`, and `Lua/pz_modlist_settings.cfg`. Do not use `saved_builds.txt` as a mod list.
- Distinguish installed from enabled. Evidence from an installed folder is not active-cause proof unless the mod is enabled in the relevant save/loadout.
- For live-only Workshop/direct mods that are not project-backed, do not assume project symlink behavior applies. Use targeted copy/dry-run logic and verify the live folder shape.

## Causality Review

Use this before accepting a root cause:

- Rank explicit Lua errors, stack traces, missing assets, and parser errors above noisy debug spam.
- Check log category/config problems before patching mod code for spam or lag.
- Match the suspected code to the user action, timing, enabled state, load order, and exact entity/item/container ownership.
- For cleanup/despawn bugs, prove whether the code touches ordinary game entities or only mod-tagged entities.
- Classify the failure phase: app boot, new-game/world-dictionary load, in-world runtime, context menu, timed action, or save/load.
- Flag defensive fixes that hide symptoms instead of proving the cause: broad nil guards, catch-all `pcall`, silent skips, fallback ladders, deleting bad items/entities/save data, or swallowing impossible states. Allow defensive handling only when it is narrowly tied to an absolute-must boundary such as persisted save/modData, sandbox values, client/server command payloads, optional dependencies, real Workshop/API drift, or proven nullable PZ API returns.
- If a stack trace remains for the same user action, closeout is not clean.

## Domain Probes

Run only the probes relevant to the changed files and user request.

### Loot, EasyDistro, Capsules, Wrappers

- Read and apply `/home/cjstorrs/projects/game-mods/zomboid/.codex/instructions/easy-distributions.md` only when reviewing task changes that modify an item's loot distribution, such as adding or removing that item from loot tables or changing how often it appears there.
- Do not invoke the guide merely because an installed or reviewed mod contains capsules, packs, boxes, wrappers, recipes, contained item definitions, or other spawning code.
- Audit all active spawn paths in repo and live install: versioned folders, root `media`, `ProceduralDistributions`, `SuburbsDistributions`, `VehicleDistributions`, `OnFillContainer`, zombie inventory, EasyDistro calls, and custom roll code.
- For wrapper/capsule loot, prove raw contents cannot spawn directly. Check item tags, display categories, memento tags, fuel/tinder tags, old root loot files, and upstream compatibility patches.
- Treat EasyDistro injection logs as necessary but insufficient. Review effective probability after sandbox/category multipliers.
- Sandbox option changes require compatibility review for existing saves, startup logs, UI labels, translations, and active presets.

### Lua, Kahlua, Java Bridge, Vanilla Overrides

- When a shared game method changes signature, audit callers and wrappers across selected live version folders plus common, including CJS patches. Test the current argument identities; a mock copied from the old implementation cannot validate API compatibility.

- PZ Kahlua does not provide standard Lua `package.loaded` or global `next`. Cache modules returned by `require`; use the iterator returned by `pairs` for resumable table traversal. Compatibility tests must run with `package=nil` and `next=nil` so standard Lua cannot hide these runtime mismatches.

- Verify Java-exposed method names and signatures from active local vanilla usage, decompiled/bytecode evidence, or known working mods before approving new calls. Public Java methods alone do not prove Lua exposure: verify the owner is exposed and prefer the wrapper API used by current vanilla Lua (for example, WorldMapSymbolsV2 instead of raw WorldMapSymbols).
- For compile-only Java engine stubs, verify class versus interface ownership and emitted invocation opcodes against the active JAR. Matching descriptors and successful advice weaving alone do not prevent runtime `IncompatibleClassChangeError`.
- For ZombieBuddy advice, successful weaving does not prove member access: the advice runs inlined in the game class, so any non-public mod method, field, class or lambda it reaches throws `IllegalAccessError` on first call. Inspect the compiled advice or require a test that enforces public access.
- Flag dynamic Java userdata probes such as `object[methodName]`, `if object.someMethod then`, or dot-style method guards. Known PZ userdata may not support them reliably.
- Prefer direct colon calls only after verifying the method owner and signature. Be cautious with `pcall` ladders; Kahlua may still log Java binding errors.
- For ISUI integration tests, load the active game's actual Lua wrappers where practical. Do not mock a Java method onto ISUIElement merely because UIElement exposes it; verify the Lua call path as well as the native descriptor.
- For passive ISUIElement HUD overlays, explicitly return false from onRightMouseDown/onRightMouseUp. B42.22 native routing treats nil from inherited handlers as consumed even when setConsumeMouseEvents(false) is set. Verify world-input pass-through as well as rendering.

- Treat global monkey-patches of vanilla UI, build, context-menu, timed-action, render, and inventory methods as high-risk. Trace an unrelated vanilla object through the fallback path.
- For event hooks, verify event timing and payloads before keying logic to strings or nullable values.

### Save Data, modData, Persistence

- Treat persisted `modData` and sandbox values as hostile input. Guard nil, sparse arrays, legacy strings/numbers, and truthy non-table containers before indexing, but do not silently delete or rewrite user state unless the migration path is explicit and justified.
- Review every reader and writer of the same save key, not just the stack-trace line.
- For save-compatible fixes, preserve item IDs, mod IDs, perk IDs, sandbox option IDs, and existing serialized field meanings unless the user approved a break.
- Setter availability is not persistence proof. Consider save/load, item transfer, floor drops, nested bags, world containers, and rehydration.

### Inventory, Containers, Timed Actions, Economy

- Trace context-menu offer, selected object, queued `isValid`, action completion, item removal, reward, and UI refresh as one path.
- For world inventory items with storage, resolve the actual storage path, such as `IsoWorldInventoryObject -> InventoryItem -> item inventory`, instead of the wrapper container.
- For sale, payout, contract, mailbox, XP, and reward flows, prove the resource still exists and is removed before granting rewards.
- Preserve existing bonuses and compatibility behavior unless the user explicitly asked to remove them.
- Disable or refresh stale UI rows after successful one-shot actions.

### Body Parts, Wounds, Combat, Movement

- Require bytecode/API or active-source verification for damage events, wound setters, infection fields, movement speed, and combat trigger logic.
- Distinguish lethal zombification infection from normal wound infection. Review setter overloads before copying, clearing, or rerouting wounds.
- For new limb/body-part support, check data, UI, perks/XP, movement, equipment/prosthetics, translations, save reset/rehydration, and tests.
- Do not infer combat behavior from one script flag. Compare vanilla fields and actual engine gates.

### World Objects, Rendering, Entities, Spawns

- For visual/tile changes, trace the B42 render path for base sprites, attached sprites, overlays, alpha, target alpha, and chunk invalidation.
- For scanners, verify object classification and identifiers against the dependency or vanilla path that already recognizes the target.
- For spawn/restore helpers, compare preview output to actual spawn output. Defaults must not defeat the requested workflow.
- When building or room metadata is suspect, require coordinate or volume targeting fallback.
- Entity cleanup predicates need session/provenance/owner discriminators; do not delete all entities with a broad tag.

### Scripts, Recipes, Assets, Text

- For `media/scripts/*.txt`, validate the exact item, recipe, or block changed. Broad greps can false-pass when helper items share values.
- Check B42 script compatibility for recipe syntax, result references, categories, tags, display names, and item inheritance.
- Verify icon/model/texturepack references against actual files or pack contents.
- For generated `.tiles`, validate each tileset number is 1–512 (not zero-based), as well as count limits. Run the active engine's property-string and tile loaders headlessly and assert expected sprite/grid counts; a custom parser round trip alone can accept engine-invalid data.
- After broadening a feature, grep stale nouns in tooltips, context labels, debug labels, translations, and docs.

## Findings Format

Report findings first, ordered by severity, with performance findings first within each severity. State the performance gate result and the evidence behind it, including any missing measurements.

- `Critical` or `High`: blocks closeout until fixed or explicitly accepted by the user.
- `Medium`: likely user-facing bug, compatibility risk, or incomplete requested behavior.
- `Low`: polish, validation weakness, line-ending churn, stale text, or maintainability issue.

For each finding, include:

- Severity
- File/path and line when available
- Concrete risk
- Evidence from diff, log, live install, or known PZ behavior
- Required fix or validation

If no findings are found, say so clearly and list the checks actually performed. Always state remaining in-game validation that cannot be proven outside Project Zomboid.

## Instruction Maintenance

- If the work reveals a new recurring Project Zomboid problem, compatibility pitfall, validation pattern, or durable fix that future sessions should remember, update the relevant workspace or skill instructions while the context is fresh.
- Keep durable generic guidance in `b42.20-codex-instructions.md`; do not recreate one-off current-state notes unless the user explicitly asks.
- Keep instruction updates concise, evidence-backed, and separate from unrelated refactors or historical cleanup.
