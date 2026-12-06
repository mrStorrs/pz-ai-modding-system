"""Maintain the per-family visual review ledger independently of model coverage."""

import argparse
import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / ".model-quality/progress.json"
REPORT = ROOT / "MODEL_QUALITY_PROGRESS.md"


def families(coverage):
    groups = defaultdict(list)
    for name, entry in coverage["sprites"].items():
        props = entry.get("properties", entry)
        key = (
            name.rsplit("_", 1)[0],
            props.get("GroupName", ""),
            props.get("CustomName", ""),
        )
        groups[key].append(name)
    result = {}
    for key, names in sorted(groups.items()):
        label = " / ".join(p for p in key if p)
        result[hashlib.sha256(label.encode()).hexdigest()[:12]] = {
            "label": label,
            "sprites": sorted(names),
            "status": "unreviewed",
            "evidence": [],
        }
    return result


def initialize():
    if DATA.exists():
        raise RuntimeError("Tracker already exists; do not erase review evidence")
    packs = {}
    for path in sorted(ROOT.glob("mods/cjs*3DModels/coverage.json")):
        mod = path.parent.name
        staged = ROOT / ".runtime/begonia-model-quality/worktrees" / mod
        source = staged if (staged / "coverage.json").exists() else path.parent
        c = json.loads((source / "coverage.json").read_text())
        groups = families(c)
        for group in groups.values():
            if all(
                c["sprites"][n]
                .get("authored_shape", "")
                .startswith("Begonia detailed ")
                for n in group["sprites"]
            ):
                group["status"] = "reviewed"
                group["evidence"] = ["BEGONIA_MODEL_QUALITY.md"]
        commit = (
            subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"])
            .decode()
            .strip()
        )
        packs[mod] = {
            "source": str(source.relative_to(ROOT)),
            "review_commit": commit,
            "installed_commit": subprocess.check_output(
                ["git", "-C", str(path.parent), "rev-parse", "HEAD"]
            )
            .decode()
            .strip(),
            "runtime": "pending",
            "families": groups,
        }
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps({"schema": 1, "packs": packs}, indent=2) + "\n")


def render():
    data = json.loads(DATA.read_text())
    text = [
        "# CJS model quality progress",
        "",
        "All 14 model packs created for this project are in scope. Work one pack at a time.",
        "Reference target: the original Grapeseed toolbox/cabinet/safe, preserving actual",
        "source shapes, proportions, colors and characteristic details. Do not infer",
        "visual completion from parser success, coverage counts or empty-view checks.",
        "",
        "**Model-complete** means every in-scope family has passed source/front/rear/side/assembly",
        "review and native validation at the recorded commit. Installation and in-game",
        "verification are separate columns; unfinished runtime checks remain explicit.",
        "Shared libraries are reviewed once for every map that uses them.",
        "",
        "| Pack | Families reviewed | Sprite variants reviewed | Model status | Installed reviewed commit | In-game |",
        "|---|---:|---:|---|---|---|",
    ]
    complete = 0
    for mod, pack in data["packs"].items():
        fs = {key: family for key, family in pack["families"].items() if family["status"] != "excluded"}
        reviewed = [v for v in fs.values() if v["status"] == "reviewed"]
        count = sum(len(v["sprites"]) for v in reviewed)
        total = sum(len(v["sprites"]) for v in fs.values())
        done = len(reviewed) == len(fs)
        complete += done
        state = "Model-complete" if done else "In progress" if reviewed else "Not reviewed"
        installed = (
            (
                "Yes"
                if pack["review_commit"] == pack["installed_commit"]
                else "Pending update"
            )
            if reviewed
            else "Baseline installed"
        )
        text.append(
            f"| {mod} | {len(reviewed)}/{len(fs)} | {count}/{total} | {state} | {installed} | {pack['runtime']} |"
        )
    text += [
        "",
        f'**{complete}/{len(data["packs"])} packs model-complete.**',
        "",
        "Resume from the [solo work checkpoint](MODEL_AGENT_WORK.md). Keep the",
        "original three Grapeseed models unchanged.",
        "",
        "The structured [family ledger](.model-quality/progress.json) records exact",
        "sprite membership, status and review evidence. A family remains unreviewed until",
        "all its variants and parts meet the standard. Same-label artwork can conceal",
        "different colors/contents: compare each variant, not only one label representative.",
        "",
        "No automatic save backups. Keep verified mod/config rollback copies before",
        "changes and live installs, use isolated worktrees while the game runs, commit",
        "only task files locally, and do not push.",
        "",
        "## Current evidence",
        "",
        "- [LiuDing review](.model-quality/liuding-review.md): furniture and custom Begonia doors reviewed.",
        "- [Rocco review](.model-quality/rocco-review.md): all 1,007 variants model-complete.",
        "- [Raccoon review](.model-quality/raccoon-review.md): furniture, gates, and the spiked-log perimeter reviewed and installed.",
        "- [Willowbrook review](.model-quality/willow-review.md): all 986 variants reviewed and installed.",
        "- [Community review](.model-quality/community-review.md): source comparisons and installation evidence.",
        "- [Cathaya review](.model-quality/cathaya-review.md): source comparisons and installation evidence.",
        "- [Constown review](.model-quality/constown-review.md): all 231 variants reviewed and installed.",
        "- [Melos review](.model-quality/melos-review.md): furniture and custom Blackpine County doors reviewed.",
        "- [Estate 39 review](.model-quality/estate-review.md): furniture, sliding doors, stairs, and roofs reviewed and installed.",
        "- [Grapeseed review](.model-quality/grapeseed-review.md): all 267 variants reviewed and installed.",
        "- [Erika review](.model-quality/erikas-review.md): completed model review and installation evidence.",
        "- [Raven Creek review](.model-quality/raven-creek-review.md): completed model review and installation evidence.",
        "- [Begonia first pass](BEGONIA_MODEL_QUALITY.md): original 160-variant review and install history.",
        "- [Custom map doors and gates](.model-quality/map-doors.md): 143 new bindings across five packs.",
        "- Initial installed payload and pack inventory: [rollout](MODEL_MOD_ROLLOUT.md).",
    ]
    companions = [
        (mod, companion)
        for mod, pack in data["packs"].items()
        for companion in pack.get("companion_mods", [])
    ]
    if companions:
        text += ["", "## Companion placement repairs", ""]
        for mod, companion in companions:
            text.append(
                f"- {mod}: [{companion['mod']}]({companion['evidence']}), "
                f"reviewed commit `{companion['review_commit']}`. {companion['installation']}"
            )
    exclusions = [
        (mod, family)
        for mod, pack in data["packs"].items()
        for family in pack["families"].values()
        if family["status"] == "excluded"
    ]
    if exclusions:
        text += ["", "## Scope exclusions", ""]
        for mod, family in exclusions:
            text.append(
                f"- {mod}: **{family['label']}** ({len(family['sprites'])} variants). {family['blocker']} Omitted from the review totals."
            )
    REPORT.write_text("\n".join(text) + "\n")


def query(pack_id, family_id, limit):
    data = json.loads(DATA.read_text())["packs"]
    if pack_id not in data:
        raise ValueError(f"Unknown model pack: {pack_id}")
    entries = data[pack_id]["families"]
    if family_id:
        for key, entry in entries.items():
            if key == family_id or family_id in entry["sprites"]:
                return {"id": key, **entry}
        raise ValueError(f"Unknown family ID or sprite in {pack_id}: {family_id}")

    pending = [
        {"id": key, "label": entry["label"], "variants": len(entry["sprites"])}
        for key, entry in entries.items()
        if entry["status"] == "unreviewed"
    ]
    return {"pack": pack_id, "unreviewed": len(pending), "families": pending[:limit]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--initialize", action="store_true")
    parser.add_argument("--pack", help="List unreviewed families without rewriting the tracker")
    parser.add_argument("--family", help="Show one family by ledger ID or exact sprite ID")
    parser.add_argument("--limit", type=int, default=12, help="Number of families to list")
    args = parser.parse_args()
    if args.pack:
        if args.initialize or args.limit < 1:
            parser.error("--pack requires an existing ledger and a positive --limit")
        try:
            print(json.dumps(query(args.pack, args.family, args.limit), indent=2))
        except ValueError as error:
            parser.error(str(error))
    else:
        if args.family:
            parser.error("--family requires --pack")
        if args.initialize:
            initialize()
        render()
