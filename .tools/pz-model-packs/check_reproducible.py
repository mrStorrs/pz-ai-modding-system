"""Prove a model pack's committed files are exactly what its build produces.

Checks out the pack's HEAD in a temporary worktree under .runtime, runs
`build_native.py` into it and requires a clean `git status`. On a difference
it lists the changed files and runs `pack_equivalence.py` so the report says
whether models changed or only atlas layout did.

    python3 .tools/pz-model-packs/check_reproducible.py OWNER PACK_DIR

Run from the workspace root. Exit status 0 means reproducible.
"""

import os
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]


def main(owner, pack):
    pack = Path(pack).resolve()
    tree = WORKSPACE / ".runtime/claude-worktrees" / f"reproduce-{pack.name}-{os.getpid()}"
    subprocess.run(
        ["git", "-C", str(pack), "worktree", "add", "-q", "--detach", str(tree), "HEAD"],
        check=True,
    )
    try:
        builder = (["build_grapeseed_reference.py"] if owner == "42Grapeseed" else
                   ["build_native.py", "--owner", owner, "--update-unlinked"])
        subprocess.run(
            [sys.executable, str(TOOLS / builder[0]), *builder[1:], "--output", str(tree)],
            check=True, cwd=WORKSPACE, stdout=subprocess.DEVNULL,
        )
        changed = subprocess.check_output(
            ["git", "-C", str(tree), "status", "--porcelain"], text=True
        ).splitlines()
        if not changed:
            print(f"{pack.name}: build reproduces HEAD exactly")
            return 0
        print(f"{pack.name}: build differs from HEAD in {len(changed)} files")
        for line in changed[:20]:
            print("  " + line)
        subprocess.run(
            [sys.executable, str(TOOLS / "pack_equivalence.py"), str(pack), str(tree),
             *(["42.22/media/grapeseed-viewpoint"] if owner == "42Grapeseed" else [])]
        )
        return 1
    finally:
        subprocess.run(
            ["git", "-C", str(pack), "worktree", "remove", "--force", str(tree)],
            check=False,
        )


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
