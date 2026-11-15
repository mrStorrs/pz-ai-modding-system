"""Regenerate native geometry exports using the installed game/Viewpoint parsers."""

from pathlib import Path
import hashlib, json, subprocess

WORKSPACE = Path(__file__).resolve().parents[2]
GAME = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid")
MODS = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods")


def main():
    audit = WORKSPACE / ".runtime/model-map-audit"
    report = json.loads((audit / "audit.json").read_text())
    classes = audit / "classes"
    classes.mkdir(exist_ok=True)
    output = audit / "geometry"
    output.mkdir(exist_ok=True)
    subprocess.run(
        [
            "javac",
            "--release",
            "17",
            "-d",
            str(classes),
            str(WORKSPACE / ".tools/ModelGeometryExport.java"),
        ],
        check=True,
    )
    cp = f"{classes}:{MODS}/Viewpoint/42/media/java/client/Viewpoint.jar:{GAME}/*"
    roots = {k: v["roots"] for k, v in report["active_mods"].items()}
    roots["game"] = [str(GAME)]
    index = []
    for owner in [
        *json.loads((Path(__file__).parent / "owners.json").read_text()),
        "game",
    ]:
        for i, root in enumerate(roots[owner]):
            source = Path(root) / "media/tileGeometry.txt"
            if not source.exists():
                continue
            destination = output / (
                "".join(c if c.isalnum() else "_" for c in owner) + f"-{i}.json"
            )
            result = subprocess.run(
                [
                    str(GAME / "jre64/bin/java"),
                    "-Xmx1024m",
                    "-Djava.awt.headless=true",
                    "-cp",
                    cp,
                    "ModelGeometryExport",
                    str(source),
                    str(destination),
                ],
                capture_output=True,
                text=True,
            )
            ok = result.returncode == 0
            if ok:
                ok = not json.loads(destination.read_text())["errors"]
            index.append(
                {
                    "owner": owner,
                    "source": str(source),
                    "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                    "output": str(destination.relative_to(WORKSPACE)),
                    "ok": ok,
                    "summary": result.stdout.strip(),
                    "error": result.stderr.strip(),
                }
            )
            print(owner, result.stdout.strip(), result.stderr.strip(), flush=True)
            if not ok:
                raise RuntimeError(f"Native conversion failed for {source}")
    (output / "index.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    main()
