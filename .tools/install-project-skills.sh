#!/usr/bin/env bash
# Install the parent repository's committed Zomboid skills into a mod checkout.
set -euo pipefail

workspace=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
project=$(realpath -- "${1:-$workspace/cjsRaccoonCity3DModels}")
if [[ $# -gt 1 || $(git -C "$project" rev-parse --show-toplevel) != "$project" || $project == "$workspace" ]]; then
    echo "Usage: install-project-skills.sh [mod-repository-root]" >&2
    exit 2
fi
if [[ -L "$project/.agents" ]]; then
    echo "Refusing to install through symlink: $project/.agents" >&2
    exit 1
fi
snapshot=$(mktemp -d)
trap 'rm -rf -- "$snapshot"' EXIT
git -C "$workspace" archive HEAD .codex/skills | tar -x -C "$snapshot"

for skill in "$snapshot"/.codex/skills/zomboid-*; do
    name=${skill##*/}
    dest=".codex/skills/$name"
    [[ -f "$skill/SKILL.md" ]]
    for entry in .codex .codex/skills "$dest"; do
        if [[ -L "$project/$entry" ]]; then
            echo "Refusing to install through symlink: $project/$entry" >&2
            exit 1
        fi
    done
    if [[ -d "$project/$dest" ]] && ! diff -qr "$skill" "$project/$dest" >/dev/null; then
        if [[ -n $(git -C "$project" status --porcelain --ignored --untracked-files=all -- "$dest") ]]; then
            echo "Preserve local changes in $dest before refreshing this skill." >&2
            exit 1
        fi
    fi
done
mkdir -p "$project/.codex/skills"
for skill in "$snapshot"/.codex/skills/zomboid-*; do
    dest="$project/.codex/skills/${skill##*/}"
    rsync -rcpt --delete -- "$skill/" "$dest/"
done
if [[ ! -e "$project/.agents/skills" && ! -L "$project/.agents/skills" ]]; then
    mkdir -p "$project/.agents"
    ln -s ../.codex/skills "$project/.agents/skills"
fi
