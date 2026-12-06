"""Audit the exact OBJ/PNG assets, strips, and tile ownership for family 41."""

from collections import Counter
import math

import numpy as np
from PIL import Image

from build import ASSETS, NAMES, NEW, PREVIOUS, SOURCE


def check_obj(name):
    vertices, normals, uv, faces = [], [], [], []
    for line in (ASSETS / f"{name}.obj").read_text().splitlines():
        row = line.split()
        if row[0] in ("v", "vt", "vn"):
            vec = tuple(map(float, row[1:]))
            assert all(map(math.isfinite, vec))
            {"v": vertices, "vt": uv, "vn": normals}[row[0]].append(vec)
        if row[0] == "f":
            faces.append(
                [
                    tuple(int(index) - 1 for index in token.split("/"))
                    for token in row[1:]
                ]
            )
    xyz = np.array(vertices)
    assert np.all(np.abs(xyz[:, :2]) <= 0.5)
    assert abs(xyz[:, 2].min()) < 1e-8 and xyz[:, 2].max() < 1
    assert all(0.0 < c < 1 for pair in uv for c in pair)
    assert len(faces) == len(vertices) // 8 * 12
    assert len(faces) <= 520
    for start in range(0, len(faces), 12):
        edges, volume = Counter(), 0.0
        shell = faces[start : start + 12]
        used = set()
        for triangle in shell:
            assert len(triangle) == 3
            corners = []
            for vi, ti, ni in triangle:
                assert (
                    0 <= vi < len(vertices)
                    and 0 <= ti < len(uv)
                    and 0 <= ni < len(normals)
                )
                corners.append(vi)
            used.update(corners)
            a, b, c = xyz[corners]
            cross = np.cross(b - a, c - a)
            assert np.linalg.norm(cross) > 1e-8
            assert all(np.dot(cross, normals[ni]) > 0 for _, _, ni in triangle)
            volume += np.dot(a, np.cross(b, c)) / 6
            edges.update(zip(corners, corners[1:] + corners[:1]))
        assert len(used) == 8 and volume > 0
        assert all(n == edges[(v, u)] == 1 for (u, v), n in edges.items())
    return len(faces)


def main():
    atlas = Image.open(ASSETS / "bar.png")
    assert atlas.size == (256, 256) and atlas.mode == "RGB"
    total = 0
    before = 0
    for name in NAMES:
        count = check_obj(name)
        total += count
        old = sum(
            len(line.split()) - 3
            for line in (PREVIOUS / f"{name}.obj").read_text().splitlines()
            if line.startswith("f ")
        )
        before += old
        art = Image.open(NEW / f"{name}.webp")
        assert art.size == (900, 200)
        assert all(
            art.crop((j * 180, 0, (j + 1) * 180, 200)).getextrema()[0][1] > 70
            for j in range(5)
        )
        print(name, SOURCE[name][3]["SpriteGridPos"], count, "triangles, was", old)
    assert len(list(NEW.glob("*.webp"))) == len(NAMES) == 8
    print(
        f"{total} triangles across 8 bound meshes, previously {before}. All component shells closed."
    )


if __name__ == "__main__":
    main()
