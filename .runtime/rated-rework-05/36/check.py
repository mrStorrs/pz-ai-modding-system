"""Verify the serialized standee, its welded shells, and the review delivery."""

from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def geometry(path):
    vertices, uvs, triangles = [], [], []
    for line in path.read_text().splitlines():
        token, *fields = line.split()
        if token == "v":
            vertices.append(tuple(map(float, fields)))
        elif token == "vt":
            uvs.append(tuple(map(float, fields)))
        elif token == "f":
            indices = [tuple(map(int, field.split("/")[:2])) for field in fields]
            assert all(0 < v <= len(vertices) and 0 < uv <= len(uvs) for v, uv in indices)
            a, *rest = [vertices[v - 1] for v, _ in indices]
            triangles.extend((a, b, c) for b, c in zip(rest, rest[1:]))
    assert np.isfinite(vertices).all() and np.isfinite(uvs).all()
    assert np.min(uvs) >= 0 and np.max(uvs) <= 1
    return triangles


def closed_shells(triangles):
    edges = defaultdict(list)
    neighbors = defaultdict(set)
    volumes = []
    for index, triangle in enumerate(triangles):
        a, b, c = map(np.asarray, triangle)
        assert np.linalg.norm(np.cross(b - a, c - a)) > 1e-9, triangle
        volumes.append(np.dot(a, np.cross(b, c)) / 6)
        for start, end in zip(triangle, triangle[1:] + triangle[:1]):
            edges[tuple(sorted((start, end)))].append((index, start, end))

    for edge, uses in edges.items():
        assert len(uses) == 2, (edge, uses)
        (i, a, b), (j, c, d) = uses
        assert (a, b) == (d, c), edge
        neighbors[i].add(j)
        neighbors[j].add(i)

    remaining = set(range(len(triangles)))
    shells = []
    while remaining:
        stack = [remaining.pop()]
        shell = []
        while stack:
            index = stack.pop()
            shell.append(index)
            unvisited = neighbors[index] & remaining
            stack.extend(unvisited)
            remaining.difference_update(unvisited)
        volume = sum(volumes[i] for i in shell)
        assert volume > 0
        points = np.reshape([triangles[i] for i in shell], (-1, 3))
        assert abs(points[:, 2].min()) < 1e-6, "Shell misses floor"
        shells.append((len(shell), round(volume, 8)))
    return sorted(shells)


def main():
    assets = HERE / "assets"
    triangles = geometry(assets / "zhb7_39.obj")
    shells = closed_shells(triangles)
    assert len(shells) == 2 and shells[0][0] == 8
    assert len(triangles) < 1952
    bounds = np.reshape(triangles, (-1, 3))
    print("Bounds:", bounds.min(axis=0), bounds.max(axis=0))
    print("Closed shells (triangles, signed tile³):", shells)

    with Image.open(assets / "cardboard.png") as atlas:
        assert atlas.size == (256, 256)
        atlas.verify()
    with Image.open(HERE / "new/zhb7_39.webp") as preview:
        assert preview.size == (900, 200) and preview.format == "WEBP"
        preview.load()


if __name__ == "__main__":
    main()
