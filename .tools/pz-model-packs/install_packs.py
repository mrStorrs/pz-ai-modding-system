"""Install validated model packs after game exit, preserving map lists and consent."""

import argparse, datetime, difflib, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[2]
USER = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid")
MODS = USER / "mods"


def game_running():
    for path in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            args = path.read_bytes().decode(errors="replace").split("\0")
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        if any(
            Path(a).name in ("ProjectZomboid64", "ProjectZomboid64.sh")
            for a in args[:2]
        ):
            return True
    return False


def eligible(ids, owners):
    if "Viewpoint" not in ids:
        return []
    return [mod for owner, mod in owners if owner in ids and mod not in ids]


def update_mods(text, owners):
    lines = text.splitlines(keepends=True)
    ids = []
    positions = {}
    indent = "    "
    for i, line in enumerate(lines):
        match = re.match(r"^(\s*)mod\s*=\s*(.*?),\s*$", line)
        if match:
            ids.append(match[2])
            positions[match[2]] = i
            indent = match[1]
    additions = eligible(ids, owners)
    if not additions:
        return text
    anchor = positions.get("cjsGrapeseed3DModels", positions["Viewpoint"]) + 1
    newline = "\r\n" if "\r\n" in text else "\n"
    lines[anchor:anchor] = [
        indent + "mod = " + mod + "," + newline for mod in additions
    ]
    return "".join(lines)


def update_presets(text, owners):
    result = []
    for line in text.splitlines(keepends=True):
        if ":" not in line or line.startswith("!fav!:"):
            result.append(line)
            continue
        key, value = line.rstrip("\r\n").split(":", 1)
        ids = value.split(";")
        additions = eligible(ids, owners)
        if not additions:
            result.append(line)
            continue
        anchor = (
            ids.index("cjsGrapeseed3DModels") + 1
            if "cjsGrapeseed3DModels" in ids
            else ids.index("Viewpoint") + 1
        )
        ids[anchor:anchor] = additions
        ending = line[len(line.rstrip("\r\n")) :]
        result.append(key + ":" + ";".join(ids) + ending)
    return "".join(result)


def main(dry_run):
    config = json.loads((Path(__file__).parent / "owners.json").read_text())
    owners = [(owner, pair[1]) for owner, pair in config.items()] + [
        ("RavenCreekB42", "cjsRavenCreek3DModels")
    ]
    files = [MODS / "default.txt", USER / "Lua/pz_modlist_settings.cfg"]
    saves = sorted(
        (USER / "Saves").glob("*/*/mods.txt"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if saves:
        files.append(saves[0])
    plans = []
    diff = []
    for path in files:
        before = path.read_bytes()
        text = before.decode()
        after = (
            update_presets(text, owners)
            if path.suffix == ".cfg"
            else update_mods(text, owners)
        ).encode()
        if before != after:
            plans.append((path, before, after))
            diff.extend(
                difflib.unified_diff(
                    text.splitlines(True),
                    after.decode().splitlines(True),
                    str(path),
                    str(path) + " (proposed)",
                )
            )
    audit = WORKSPACE / ".runtime/model-map-audit"
    audit.mkdir(exist_ok=True)
    (audit / "install-plan.diff").write_text("".join(diff))
    for owner, mod in owners:
        root = WORKSPACE / "mods" / mod
        info = dict(
            line.split("=", 1)
            for line in (root / "42.22/mod.info").read_text().splitlines()
            if "=" in line
        )
        assert info["id"] == mod and set(
            i.lstrip("\\") for i in info["require"].split(",")
        ) == {owner, "Viewpoint"}
        assert not subprocess.check_output(
            ["git", "-C", str(root), "status", "--porcelain"]
        )
    print(
        f'{len(owners)} model packs; {len(plans)} configuration files; plan: {audit/"install-plan.diff"}'
    )
    if dry_run:
        return
    if game_running():
        raise RuntimeError("Project Zomboid is running; install only after game exit")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup = audit / ("preinstall-" + stamp)
    backup.mkdir()
    receipts = []
    backup_files = {path for path, before, after in plans} | set(
        USER.glob("viewpoint*.properties")
    )
    for path in sorted(backup_files):
        target = backup / "configuration" / path.relative_to(USER)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert hashlib.sha256(target.read_bytes()).hexdigest() == digest
        receipts.append({"path": str(path), "backup": str(target), "sha256": digest})
    (backup / "configuration.json").write_text(json.dumps(receipts, indent=2) + "\n")
    (backup / "links.json").write_text(
        json.dumps(
            [
                {
                    "path": str(MODS / mod),
                    "target": str(WORKSPACE / "mods" / mod),
                    "existed": (MODS / mod).exists() or (MODS / mod).is_symlink(),
                }
                for owner, mod in owners
            ],
            indent=2,
        )
        + "\n"
    )
    for owner, mod in owners:
        if game_running():
            raise RuntimeError(
                "Game started during installation; remaining work stopped"
            )
        destination = MODS / mod
        root = WORKSPACE / "mods" / mod
        if destination.exists() or destination.is_symlink():
            if not destination.is_symlink() or destination.resolve() != root:
                raise RuntimeError("Unexpected existing entry: " + str(destination))
        check = subprocess.run(
            [str(WORKSPACE / "link-project-mod.sh"), mod],
            env=dict(os.environ, DRY_RUN="1"),
            capture_output=True,
            text=True,
            check=True,
        )
        if "would remove" in check.stdout:
            raise RuntimeError("Conflicting live entry: " + check.stdout)
        subprocess.run(
            [str(WORKSPACE / "link-project-mod.sh"), mod],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        assert destination.is_symlink() and destination.resolve() == root
    if game_running():
        raise RuntimeError(
            "Game started before configuration updates; remaining work stopped"
        )
    for path, before, after in plans:
        if path.read_bytes() != before:
            raise RuntimeError("Configuration changed during preparation: " + str(path))
    for path, before, after in plans:
        with tempfile.NamedTemporaryFile(
            dir=path.parent, prefix=".cjs-models-", delete=False
        ) as stream:
            temporary = Path(stream.name)
            os.fchmod(stream.fileno(), path.stat().st_mode & 0o777)
            stream.write(after)
        try:
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        assert path.read_bytes() == after
    result = {
        "backup": str(backup),
        "packs": [mod for owner, mod in owners],
        "configuration_files": [str(p) for p, b, a in plans],
        "save_data_changed": False,
        "viewpoint_consent_changed": False,
    }
    (audit / "installed-model-packs.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print("Installed and load lists verified. Configuration rollback:", backup)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    main(args.dry_run)
