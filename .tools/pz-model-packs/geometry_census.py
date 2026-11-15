from pathlib import Path
import json, re, collections, os

os.chdir(Path(__file__).resolve().parents[2])
r = json.loads(Path(".runtime/model-map-audit/audit.json").read_text())
index = json.loads(Path(".runtime/model-map-audit/geometry/index.json").read_text())
geos = {}
aliases = {}
for e in index:
    if e["ok"]:
        geos.setdefault(e["owner"], {}).update(
            json.loads(Path(e["output"]).read_text())["meshes"]
        )
roots = {owner: v["roots"] for owner, v in r["active_mods"].items()}
roots["game"] = [
    "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid"
]
for owner, rs in roots.items():
    for root in rs:
        p = Path(root) / "media/tileDepthTextureAssignments.txt"
        if p.exists():
            aliases.setdefault(owner, {}).update(
                re.findall(
                    r"^\s*([\w.-]+)\s*=\s*([\w.-]+)\s*,",
                    p.read_text(errors="replace"),
                    re.M,
                )
            )


def resolve(owner, name, seen=None):
    seen = set() if seen is None else set(seen)
    if (owner, name) in seen:
        return None
    seen.add((owner, name))
    if name in geos.get(owner, {}):
        return owner, name
    target = aliases.get(owner, {}).get(name)
    if target:
        result = resolve(owner, target, seen) or resolve("game", target, seen)
        if result:
            return result
    if owner != "game" and name in geos.get("game", {}):
        return "game", name
    return None


needed = {n for m in r["maps"] if m["id"] != "42Grapeseed" for n in m["missing"]}
result = {}
for name in needed:
    e = r["custom_moveables"][name]
    source = resolve(e["owner"], name)
    result[name] = {"owner": e["owner"], "geometry": source}
Path(".runtime/model-map-audit/geometry/census.json").write_text(
    json.dumps(result, indent=2)
)
for owner in sorted({e["owner"] for e in result.values()}):
    values = [e for e in result.values() if e["owner"] == owner]
    counts = collections.Counter(
        "exportable" if e["geometry"] else "needs-authored-shape" for e in values
    )
    print(owner, dict(counts))
print(
    "TOTAL",
    collections.Counter(
        "exportable" if e["geometry"] else "needs-authored-shape"
        for e in result.values()
    ),
)
