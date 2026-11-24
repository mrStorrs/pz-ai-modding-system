#!/usr/bin/env bash
set -euo pipefail

if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    cat <<'USAGE'
Usage: .tools/pz-check-continue-mods.sh [saved-mods.txt]

Compare the stored main-menu mod list with the Continue save, or with an
explicit save mod-list file. Uses Project Zomboid's parser and Lua reload check.

Exit status: 0 = match, 1 = reload required, 2 = check failed.
Overrides: PZ_GAME_DIR (directory containing projectzomboid/), PZ_USER_DATA_DIR.
USAGE
    exit 0
fi
if (( $# > 1 )) || [[ ${1:-} == -* ]]; then
    printf 'Run %s --help for usage.\n' "$0" >&2
    exit 2
fi

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
install_dir='/home/cjstorrs/games/Project Zomboid Linux 42.20.0'
game_dir="${PZ_GAME_DIR:-$install_dir/game}/projectzomboid"
user_data_dir="${PZ_USER_DATA_DIR:-$install_dir/user-data/Zomboid}"

if [[ ! -x "$game_dir/jre64/bin/java" || ! -r "$game_dir/projectzomboid.jar" ]]; then
    printf 'Cannot find the game JRE and JAR in %s\n' "$game_dir" >&2
    exit 2
fi
if ! command -v javac >/dev/null; then
    printf 'Cannot find javac on PATH.\n' >&2
    exit 2
fi

classes=$(mktemp -d) || exit 2
trap 'rm -rf -- "$classes"' EXIT
javac -d "$classes" "$script_dir/PzContinueMods.java" || exit 2

status=0
"$game_dir/jre64/bin/java" -Djava.awt.headless=true \
    -cp "$classes:$game_dir/projectzomboid.jar:$game_dir/*" \
    PzContinueMods "$user_data_dir" "$@" || status=$?
case "$status" in
    0) exit 0 ;;
    10) exit 1 ;;
    *) exit 2 ;;
esac
