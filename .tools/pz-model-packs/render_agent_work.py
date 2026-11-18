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
lines = [
    "# Model agent work tracker",
    "",
    "User-authorized workflow: at most nine builders/refiners plus the parent (ten active threads total).",
    "Builders iteratively refine to the reference before handoff. The parent owns final independent review, final fixes, integration and commit.",
    f"Current builder model: `{data.get('builder_model', 'inherited')}`; reasoning: `{data.get('builder_reasoning_effort', 'inherited')}`. Configure explicitly rather than relying on defaults.",
    "Builder refinement follows [the current contract](.model-quality/BUILDER_CONTRACT.md). Final-review fixes stay with the parent.",
    "",
    "A draft is not a completed model. Only parent-approved commits enter [the completion ledger](MODEL_QUALITY_PROGRESS.md).",
    "Continuous workflow: after reviewing and finishing a handoff, immediately assign a different family to that released builder. Checkpoints do not stop the work.",
    "",
    "## Rolling family assignments",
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
    "## Gate before immediate reassignment",
    "",
    "- Builders must iterate actual-export/source comparisons and resolve visible mismatches before handoff.",
    "- Compare all supplied art variants and assembled source/before/exported front, rear and side views.",
    "- Fix source fidelity, geometry, UVs, winding, floor/grid alignment, overlapping faces and budgets inline.",
    "- Run family-only native loading and relevant offline probes; record remaining in-game checks separately.",
    "- Immediately give that builder a DIFFERENT family after parent approval; do not wait for other handoffs or a shared pack rebuild.",
    "- Integration is separate: validate the full shared pack and exported atlas views, commit approved assets/generators, then credit exact sprite coverage. Install only a complete reviewed pack with the game closed and fresh verified rollback.",
    "",
    "Starting checkpoint: Raccoon City 58/568 families, 198/1,621 variants; 3/14 packs complete.",
    "The approved Raccoon asset worktree begins at `10cd8f5`; live remains at `23726e0`.",
    "",
    "The structured assignment record is `.model-quality/agent-work.json`; only the parent updates it.",
    "Each builder owns only its isolated artifact directory. No builder edits production code or the shared ledger.",
    "",
]
(root / "MODEL_AGENT_WORK.md").write_text("\n".join(lines))
