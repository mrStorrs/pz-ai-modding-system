#!/usr/bin/env bash
set -euo pipefail

family=$(cd "$(dirname "$0")" && pwd)
game="${PZ_GAME_ROOT:-/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid}"
mods="${PZ_MODS_ROOT:-/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods}"
classes=$(mktemp -d "$family/.audit.XXXXXX")
trap 'rm -rf "$classes"' EXIT
javac --release 17 -d "$classes" "$family/TableAudit.java"
"$game/jre64/bin/java" -Djava.awt.headless=true \
    -cp "$classes:$mods/Viewpoint/42/media/java/client/Viewpoint.jar:$game/projectzomboid.jar" \
    TableAudit "$family/assets"
