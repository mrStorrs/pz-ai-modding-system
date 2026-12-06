"""Recover labels for verified pixel-identical renamed Community tile sprites."""

from pathlib import Path
import hashlib, json
from source_assets import texturepack

WORKSPACE = Path(__file__).resolve().parents[2]
AUDIT = WORKSPACE / ".runtime/model-map-audit"


def art_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def load_art(report, owner, wanted):
    result = {}
    for root in report["active_mods"][owner]["roots"]:
        for stem in dict.fromkeys(report["active_mods"][owner]["meta"].get("pack", [])):
            p = Path(root) / "media/texturepacks" / (stem + ".pack")
            if p.exists():
                result.update(texturepack(p, wanted))
    return result


def main():
    report = json.loads((AUDIT / "audit.json").read_text())
    owner = "Willowbrook Bastion!"
    coverage = json.loads(
        (WORKSPACE / "mods" / "cjsWillowbrookBastion3DModels/coverage.json").read_text()
    )
    names = {
        n: "Dylans" + n[2:]
        for n in coverage["requested_candidates"]
        if n.startswith("ZD") and "Dylans" + n[2:] in report["custom_moveables"]
    }
    targets = load_art(report, owner, set(names))
    providers = {}
    result = {}
    for provider in {report["custom_moveables"][n]["owner"] for n in names.values()}:
        providers.update(load_art(report, provider, set(names.values())))
    hashes = {e["path"]: e["sha256"] for e in report["tilefiles"]}
    for name, original in names.items():
        if name not in targets or original not in providers:
            continue
        values, image = targets[name]
        other, pixels = providers[original]
        if art_hash(values, image) != art_hash(other, pixels):
            continue
        entry = report["custom_moveables"][original]
        props = entry["properties"]
        result[name] = {
            "source_sprite": original,
            "source_owner": entry["owner"],
            "properties": {
                k: props.get(k, "")
                for k in ("CustomName", "GroupName", "Facing", "SpriteGridPos")
            },
            "target_art_sha256": art_hash(values, image),
            "tiledef": entry["tiledef"],
            "tiledef_sha256": hashes[entry["tiledef"]],
        }
    (AUDIT / "semantic-matches.json").write_text(json.dumps(result, indent=2) + "\n")
    print(len(result), "pixel-identical renamed sprites with verified source labels")


if __name__ == "__main__":
    main()
