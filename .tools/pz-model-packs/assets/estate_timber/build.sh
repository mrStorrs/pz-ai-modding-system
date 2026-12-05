#!/bin/bash
set -eu
src=$(dirname "$0")
build=$(mktemp -d)
trap 'rm -rf -- "$build"' EXIT
zb='/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid/ZombieBuddy.jar'
mkdir "$build/stubs" "$build/classes"
find "$src/stubs" -name '*.java' -print0 | xargs -0 javac --release 17 -d "$build/stubs"
javac --release 17 -cp "$build/stubs:$zb" -d "$build/classes" "$src/src/TimberFloor.java" "$src/src/cjs/estate/timber/Main.java" "$src/src/cjs/estate/timber/LatticePatch.java" "$src/src/EstateLattice.java"
jar --create --file "$1" --date=2000-01-01T00:00:00Z -C "$build/classes" cjs -C "$build/classes" viewpoint/world
