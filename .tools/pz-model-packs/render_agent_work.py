"""Render the current model-work checkpoint from the retained work ledger."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def render():
    ledger = ROOT / ".model-quality/agent-work.json"
    checkpoint = json.loads(ledger.read_text())["finishing_checkpoint"]
    pack = checkpoint["pack"]
    commit = checkpoint["last_approved_asset_commit"]
    lines = [
        "# CJS model work checkpoint",
        "",
        "Codex handles the catalogue solo.",
        "",
        f"**Current pack** `{pack}` at reviewed asset commit `{commit}`.",
        "",
        checkpoint["status"],
        "",
        f"[Latest visual evidence]({checkpoint['visual_evidence']}) · "
        f"[Native verification]({checkpoint['native_log']}) · "
        "[Pack progress](MODEL_QUALITY_PROGRESS.md)",
        "",
        "## Resume work",
        "",
        "Read this checkpoint and query the current pack from the workspace root.",
        "Add `--family` with the ledger ID or exact sprite ID to show one family's evidence.",
        "",
        "```sh",
        f"python3 .tools/pz-model-packs/quality_tracker.py --pack {pack} --limit 12",
        "```",
        "",
        "- Compare every variant to its source and inspect the actual exported front, rear, "
        "side and assembled views. Run native loading and relevant geometry checks per family.",
        "- Group visually reviewed families from the same pack into one integration. Before "
        "committing, build the whole pack and run native, atlas, regression and outside-family "
        "checks once for that integration. Fix and recheck any failures before crediting the families.",
        "- Keep detailed evidence on disk and fetch only the entries needed for the current work. "
        "Preserve verified mod/config rollback copies and install complete packs with the game closed.",
        "",
        "The [family ledger](.model-quality/progress.json) records exact completion. "
        "The [builder archive](.model-quality/agent-work.json) preserves earlier drafts and handoffs.",
    ]
    (ROOT / "MODEL_AGENT_WORK.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    render()
