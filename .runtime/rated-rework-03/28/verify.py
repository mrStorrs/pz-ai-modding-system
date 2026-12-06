"""Verify the serialized shells and run the installed Viewpoint OBJ loader."""

from collections import defaultdict
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from build import CENTER, HERE, ROOT, TURN, rotate
from preview_pack import read_obj


def triangles(points):
    return [(points[0], b, c) for b, c in zip(points[1:], points[2:])]


def shell_components(mesh):
    faces = [t for points, _, _ in mesh.faces for t in triangles(points)]
    edges = defaultdict(list)
    for i, (a, b, c) in enumerate(faces):
        assert np.linalg.norm(np.cross(np.subtract(b, a), np.subtract(c, a))) > 1e-10
        for u, v in ((a, b), (b, c), (c, a)):
            edges[tuple(sorted((u, v)))].append((i, u, v))
    adjacency = defaultdict(set)
    for occurrences in edges.values():
        assert len(occurrences) == 2
        (i, a, b), (j, v, u) = occurrences
        assert (a, b) == (u, v)
        adjacency[i].add(j)
        adjacency[j].add(i)

    remaining = set(range(len(faces)))
    shells = []
    while remaining:
        seed = min(remaining)
        pending = [seed]
        remaining.remove(seed)
        triangles_in_shell = []
        while pending:
            i = pending.pop()
            triangles_in_shell.append(faces[i])
            neighbors = adjacency[i] & remaining
            pending.extend(neighbors)
            remaining -= neighbors
        shell = np.array(triangles_in_shell)
        a, b, c = shell.transpose(1, 0, 2)
        assert np.sum(a * np.cross(b, c)) / 6 > 0
        shells.append(shell)
    return shells


def contains(shell, point):
    a, b, c = (shell - point).transpose(1, 0, 2)
    la, lb, lc = [np.linalg.norm(v, axis=1) for v in (a, b, c)]
    numerator = np.sum(a * np.cross(b, c), axis=1)
    divisor = la * lb * lc + np.sum(a * b, axis=1) * lc
    divisor += np.sum(a * c, axis=1) * lb + np.sum(b * c, axis=1) * la
    return abs(np.arctan2(numerator, divisor).sum()) > math.pi


def check_support(shells, number, turn):
    cx, cy, _ = rotate((*CENTER, 0), turn)
    nx, ny = (.37, .929) if number in (32, 34) else (.929, .37)
    tangent, d, z = {
        32: (0, .209, .815),
        33: (0, .209, .815),
        34: (-.06, .096, .819),
        35: (.06, .096, .819),
    }[number]
    joint = (cx + nx * d + ny * tangent, cy + ny * d - nx * tangent, z)
    assert sum(contains(s, joint) for s in shells) == (3 if number < 34 else 2), (number, joint)
    if number < 34:
        rim_joint = (cx + nx * .182, cy + ny * .182, .815)
        assert sum(contains(s, rim_joint) for s in shells) == 2


def main():
    layout = json.loads((HERE / "source-layout.json").read_text())
    metrics = json.loads((HERE / "fit" / "metrics.json").read_text())
    for name, spec in layout.items():
        mesh, atlas = read_obj(HERE / "assets" / f"{name}.obj")
        number = int(name.rsplit("_", 1)[1])
        shells = shell_components(mesh)
        points = np.concatenate(shells)
        assert len(shells) == (10 if number < 34 else 9)
        assert np.isfinite(points).all()
        assert points[..., 2].min() == 0
        assert (np.abs(points[..., :2]) < .61).all() and points[..., 2].max() < 2
        assert sum(len(shell) for shell in shells) == metrics[name]["triangles"]
        assert metrics[name]["fit"] >= .95
        assert atlas.image.size == (256, 256)
        assert Image.open(HERE / "new" / f"{name}.webp").size == (900, 200)
        check_support(shells, number, TURN[spec["facing"]])
        print(f"{name}: {len(shells)} closed outward shells, board mounted, {metrics[name]['triangles']} triangles")

    install = Path.home() / "games" / "Project Zomboid Linux 42.20.0"
    game = install / "game/projectzomboid"
    viewpoint = install / "user-data/Zomboid/mods/Viewpoint/42/media/java/client/Viewpoint.jar"
    audit = ROOT / "cjsRaccoonCity3DModels/tests/ModelPackAudit.java"
    with TemporaryDirectory(prefix="native-audit-", dir=HERE) as directory:
        subprocess.run(["javac", "--release", "17", "-d", directory, audit], check=True)
        subprocess.run([
            game / "jre64/bin/java", "-Djava.awt.headless=true", "-cp",
            f"{directory}:{viewpoint}:{game}/projectzomboid.jar", "ModelPackAudit",
            HERE / "assets", str(len(layout)),
        ], check=True)


if __name__ == "__main__":
    main()
