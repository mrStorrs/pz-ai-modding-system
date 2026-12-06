"""Audit the exported rack pieces and load their local manifest in Viewpoint."""

from collections import Counter, defaultdict
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from build import HERE, NAMES, PACK, PLACEMENT, ROOT, checked_source
from source_assets import tiledefs

ASSETS = HERE / "assets"
GAME = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0")
MODS = GAME / "user-data/Zomboid/mods"
BIN = GAME / "game/projectzomboid"


def triangles(path):
    points, texture, faces = [], [], []
    for line in path.read_text().splitlines():
        kind, *values = line.split()
        if kind == "v":
            points.append(tuple(map(float, values)))
        elif kind == "vt":
            texture.append(tuple(map(float, values)))
        elif kind == "f":
            corners = [tuple(int(i) - 1 for i in token.split("/")) for token in values]
            assert all(
                0 <= v < len(points) and 0 <= w < len(texture) for v, w in corners
            )
            for index in range(1, len(corners) - 1):
                faces.append(
                    tuple(points[corners[i][0]] for i in (0, index, index + 1))
                )
    assert np.isfinite(points).all()
    assert np.isfinite(texture).all()
    assert np.all((0 <= np.array(texture)) & (np.array(texture) <= 1))
    return faces


def closed_shells(faces):
    graph = defaultdict(set)
    edges = Counter()
    volume = defaultdict(float)
    for tri in faces:
        a, b, c = np.asarray(tri)
        area = np.cross(b - a, c - a)
        assert np.linalg.norm(area) > 1e-9, tri
        volume[tri[0]] += float(np.dot(a, area)) / 6
        for p, q in zip(tri, tri[1:] + tri[:1]):
            edges[p, q] += 1
            graph[p].add(q)
            graph[q].add(p)
    assert all(n == edges[q, p] == 1 for (p, q), n in edges.items()), (
        "open or inconsistent edge"
    )
    remaining = set(graph)
    shells = 0
    while remaining:
        frontier = [remaining.pop()]
        signed_volume = 0
        while frontier:
            current = frontier.pop()
            signed_volume += volume[current]
            neighbors = graph[current] & remaining
            remaining.difference_update(neighbors)
            frontier.extend(neighbors)
        assert signed_volume > 0, "inward shell"
        shells += 1
    return shells


def verify():
    definitions = tiledefs(checked_source("source_tiledefs", "shisantiles.tiles"))
    by_name = {}
    for name, (angle, gx, gy) in zip(NAMES, PLACEMENT):
        props = definitions[name]
        assert props["Facing"] == ("E" if angle else "S")
        assert props["SpriteGridPos"] == f"{gx},{gy}"
        assert (
            props["CustomName"] == "Knife Shelf" and props["container"] == "knifeshelf"
        )
        faces = triangles(ASSETS / f"{name}.obj")
        by_name[name] = faces
        shells = closed_shells(faces)
        points = np.array(faces).reshape(-1, 3)
        assert points[:, 2].min() == 0
        assert 2.55 <= points[:, 2].max() <= 2.7
        with Image.open(HERE / "new" / f"{name}.webp") as preview:
            assert preview.size == (900, 200)
            preview.verify()
        print(
            f"{name}: {len(faces)} triangles, {shells} closed outward shells, Z 0–{points[:, 2].max():.2f}"
        )

    # Undo each grid origin and 270° turn to recover exactly the same authored half.
    for s, e in ((NAMES[0], NAMES[2]), (NAMES[1], NAMES[3])):
        south = np.array(by_name[s])
        east = np.array(by_name[e])
        np.testing.assert_allclose(
            south,
            np.stack((-east[..., 1], east[..., 0], east[..., 2]), axis=-1),
            atol=1e-7,
        )

    with Image.open(ASSETS / "placeables.png") as atlas:
        assert atlas.width == 256 and atlas.height <= 512
        print(f"Shared atlas: {atlas.width}×{atlas.height} RGBA")
        atlas.verify()

    with TemporaryDirectory(prefix="java-", dir=HERE) as classes:
        audit = ROOT / PACK / "tests/ModelPackAudit.java"
        subprocess.run(
            ["javac", "--release", "17", "-d", classes, str(audit)], check=True
        )
        jars = (
            MODS / "Viewpoint/42/media/java/client/Viewpoint.jar",
            BIN / "projectzomboid.jar",
        )
        cp = ":".join((classes, *(str(jar) for jar in jars)))
        subprocess.run(
            [
                str(BIN / "jre64/bin/java"),
                "-Djava.awt.headless=true",
                "-cp",
                cp,
                "ModelPackAudit",
                str(ASSETS),
                str(len(NAMES)),
            ],
            check=True,
        )


if __name__ == "__main__":
    verify()
