from pathlib import Path
import json

root = Path(__file__).resolve().parents[2]
data = json.loads((root / ".model-quality/agent-work.json").read_text())
pending = [
    a
    for a in data["assignments"]
    if not a["status"].startswith(("Approved", "Excluded", "Parent finishing"))
]
assert data["thread_limit"] <= 10 and len(pending) <= data["build_slots"] <= 9
assert len({a["agent"] for a in pending}) == len(pending)
if data.get("builder_model"):
    assert all(
        a.get("model") == data["builder_model"]
        and a.get("reasoning_effort") == data["builder_reasoning_effort"]
        for a in pending
    )
assert data["finishing_owner"] == "parent" and data["fixes_returned_to_agents"] is False
lines = ["# Model agent work tracker", ""]
if data["build_slots"]:
    lines += [
        "Builders refine each family before handoff. The parent reviews, fixes, validates and integrates each candidate.",
        f"Builder limit {data['build_slots']}. Model `{data.get('builder_model', 'inherited')}`, reasoning `{data.get('builder_reasoning_effort', 'inherited')}`.",
        "Builder refinement follows [the handoff contract](.model-quality/BUILDER_CONTRACT.md).",
    ]
else:
    lines += [
        "Current workflow is solo. Codex handles each model from construction through review and integration.",
        data["finishing_checkpoint"]["status"],
        "The assignments below preserve prior builder evidence for direct review.",
    ]
lines += [
    "",
    "Only approved commits count toward [model completion](MODEL_QUALITY_PROGRESS.md).",
    "",
    "## Recorded family assignments",
    "",
    "| Builder / refiner | Pack | Family | Variants | Status | Artifacts | Parent approval |",
    "|---|---|---|---:|---|---|---|",
]
seen = set()
for a in data["assignments"]:
    assert not seen.intersection(a["sprites"]), a["family"]
    seen.update(a["sprites"])
    lines.append(
        f"| {a['agent']} | {a.get('pack', 'cjsRaccoonCity3DModels')} | {a['family']} | {len(a['sprites'])} | {a['status']} | [{a['slug']}]({a['artifacts']}/REPORT.md) | {a['approved_commit'] or 'Pending'} |"
    )
lines += ["", "## Pending parent findings", ""]
for a in data["assignments"]:
    if not a["status"].startswith(("Approved", "Excluded")):
        for finding in a.get("parent_findings", []):
            lines.append(f"- **{a['slug']}**: {finding}")
lines += ["", "## Parent finishing queue", ""]
for a in data["parent_queue"]:
    lines.append(f"- **{a['family']}** — {a['status']}; `{a['artifacts']}`.")
lines += [
    "",
    "## Model review and integration",
    "",
    "- Compare all supplied art variants and inspect exported front, rear and side views, including assemblies.",
    "- Check source fidelity, geometry, UVs, winding, floor/grid alignment, overlapping faces and budgets.",
    "- Run family-only native loading and relevant offline probes. Record remaining in-game checks separately.",
    "- Validate the full pack and exported atlas before committing. Install a fully reviewed pack with the game closed and fresh verified mod/config rollback.",
    "",
    "Starting checkpoint: Raccoon City 58/568 families, 198/1,621 variants; 3/14 packs complete.",
    "The approved Raccoon asset worktree begins at `10cd8f5`; live remains at `23726e0`.",
    "",
    "The structured assignment record is `.model-quality/agent-work.json`; only the parent updates it.",
    "Each builder owns only its isolated artifact directory. No builder edits production code or the shared ledger.",
    "",
]
(root / "MODEL_AGENT_WORK.md").write_text("\n".join(lines))
