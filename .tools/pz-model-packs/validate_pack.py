"""Check catalogue accounting, source bytes and native loader behavior."""

from pathlib import Path
import hashlib, json, subprocess, tempfile


def validate(root):
    coverage = json.loads((root / "coverage.json").read_text())
    version = root / "42.22"
    info = dict(
        line.split("=", 1)
        for line in (version / "mod.info").read_text().splitlines()
        if "=" in line
    )
    expected = {coverage["source_owner"], "Viewpoint"}
    requires = {name.lstrip("\\") for name in info.get("require", "").split(",")}
    if requires != expected:
        raise ValueError("Incorrect source/Viewpoint dependency IDs")
    if not (root / "common").is_dir() or info.get("versionMin") != "42.22.0":
        raise ValueError("Incorrect active-build packaging")
    poster = (version / info["poster"]).resolve()
    if not poster.is_relative_to(version.resolve()) or not poster.is_file():
        raise ValueError("Missing or escaping poster path")
    states = [
        set(coverage.get(key, {}))
        for key in ("sprites", "already_supported", "unresolved", "out_of_scope")
    ]
    if set.union(*states) != set(coverage["requested_candidates"]):
        raise ValueError("Incomplete catalogue accounting")
    if any(states[i] & states[j] for i in range(len(states)) for j in range(i)):
        raise ValueError("Duplicate catalogue state")
    for group in ("source_packs", "source_tiledefs", "source_geometry"):
        for entry in coverage[group]:
            if (
                hashlib.sha256(Path(entry["path"]).read_bytes()).hexdigest()
                != entry["sha256"]
            ):
                raise ValueError("Source drift: " + entry["path"])
    providers = {
        entry["semantic_source"]["tiledef"]: entry["semantic_source"]["tiledef_sha256"]
        for entry in coverage["sprites"].values()
        if "semantic_source" in entry
    }
    for path, expected in providers.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise ValueError("Semantic provider drift: " + path)
    game = Path(
        "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid"
    )
    mods = Path(
        "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods"
    )
    with tempfile.TemporaryDirectory(prefix="viewpoint-model-audit-") as temp:
        subprocess.run(
            [
                "javac",
                "--release",
                "17",
                "-d",
                temp,
                str(root / "tests/ModelPackAudit.java"),
            ],
            check=True,
        )
        cp = f"{temp}:{mods}/Viewpoint/42/media/java/client/Viewpoint.jar:{game}/projectzomboid.jar"
        subprocess.run(
            [
                str(game / "jre64/bin/java"),
                "-Xmx1024m",
                "-Djava.awt.headless=true",
                "-cp",
                cp,
                "ModelPackAudit",
                str(root / "42.22/media/models"),
                str(len(coverage["sprites"])),
            ],
            check=True,
        )
    client = root / "42.22/media/lua/client"
    registration = client / (info["id"] + ".lua")
    if not registration.is_file():
        raise ValueError(f"Missing model pack registration: {registration}")
    for path in client.glob("*.lua"):
        subprocess.run(
            ["lua5.1", "-e", "assert(loadfile(" + json.dumps(str(path)) + "))"],
            check=True,
        )
        if path != registration:
            continue
        stub = (
            "local callback; Events={OnGameStart={Add=function(f) assert(not callback); callback=f end}}; "
            "local calls=0; Viewpoint={ModelPacks={register=function(id,path) "
            "assert(id==" + json.dumps(info["id"]) + "); "
            'assert(path=="media/models/package.properties"); calls=calls+1; return true end}}; '
            "dofile(" + json.dumps(str(path)) + "); assert(calls==0); "
            "assert(callback); callback(); assert(calls==1)"
        )
        subprocess.run(["lua5.1", "-e", stub], check=True)
    print("Catalogue/source hashes/Lua syntax passed; unresolved:", len(states[2]))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    validate(args.root.resolve())
