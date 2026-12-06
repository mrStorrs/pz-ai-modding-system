#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
base='/home/cjstorrs/games/Project Zomboid Linux 42.20.0'
game="$base/game/projectzomboid"
jar="$base/user-data/Zomboid/mods/Viewpoint/42/media/java/client/Viewpoint.jar"
classes="$(mktemp -d "$here/native.XXXXXXXX")"
trap 'rm -rf "$classes"' EXIT
javac --release 17 -d "$classes" "$here/ConverterAudit.java"
"$game/jre64/bin/java" -Djava.awt.headless=true -cp "$classes:$jar:$game/projectzomboid.jar" ConverterAudit "$here/assets"
