"""Verify closure, orientation, contacts, and delivered preview dimensions."""

from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
NAME = "shisan_resident_52"

vertices, uvs = [], []
groups = defaultdict(list)
for line in (HERE / "assets" / f"{NAME}.obj").read_text().splitlines():
    match line.split():
        case ["v", *xyz]:
            vertices.append(np.array(xyz, dtype=float))
        case ["vt", *uv]:
            uvs.append(tuple(map(float, uv)))
        case ["g", group]:
            pass
        case ["f", a, b, c]:
            refs = [tuple(map(int, part.split("/"))) for part in (a, b, c)]
            assert all(0 < v <= len(vertices) and 0 < uv <= len(uvs) for v, uv in refs)
            groups[group].append(tuple(v - 1 for v, _ in refs))

assert set(groups) == {"printed_board", "left_folded_foot", "right_folded_foot"}
assert np.isfinite(vertices).all() and np.isfinite(uvs).all()
assert np.all((np.array(uvs) > 0) & (np.array(uvs) < 1))
triangles = 0
for name, faces in groups.items():
    edges = Counter((a, b) for face in faces for a, b in zip(face, face[1:] + face[:1]))
    assert all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items()), name
    component = {i for face in faces for i in face}
    # The board has one through-hole at the bent elbow, giving Euler number 0.
    assert len(component) - len(edges) // 2 + len(faces) == (0 if name == "printed_board" else 2)
    volume = 0
    for i, j, k in faces:
        a, b, c = (vertices[n] for n in (i, j, k))
        assert np.linalg.norm(np.cross(b - a, c - a)) > 1e-9, (name, i, j, k)
        volume += a @ np.cross(b, c) / 6
    assert volume > 0, (name, volume)
    assert min(vertices[i][2] for i in component) == 0
    triangles += len(faces)
    print(f"{name}: {len(faces)} triangles, signed volume {volume:.8f}")
bounds = np.array(vertices)
assert np.abs(bounds[:, :2]).max() < 0.7 and bounds[:, 2].max() < 2.0
assert np.abs(bounds[bounds[:, 2] < 0.1, :2]).max() < 0.5
assert triangles <= 400
print(f"Total: {triangles} triangles, bounds {bounds.min(axis=0)} to {bounds.max(axis=0)}")
with Image.open(HERE / "assets/standee.png") as atlas:
    assert atlas.size == (256, 256) and atlas.getchannel("A").getextrema() == (255, 255)
with Image.open(HERE / "new" / f"{NAME}.webp") as image:
    assert image.size == (900, 200) and image.format == "WEBP"
