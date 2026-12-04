"""Compare two built model packs model by model, independent of atlas layout.

Two packs are equivalent when every bound model has the same geometry and
every face samples the same texture colours, whichever atlas page or position
holds them, and the manifests bind the same models the same way. Use it to
prove a pack build reproduces the committed pack:

    python3 pack_equivalence.py COMMITTED_PACK REBUILT_PACK

Exit status 0 means equivalent, 1 lists the differences.
"""

import json
import sys
from pathlib import Path

from PIL import Image

MODELS = Path("42.22/media/models")
PLACES = 5
COLOUR_TOLERANCE = 2


def manifest(root, models_dir=MODELS):
    entries = {}
    for line in (root / models_dir / "package.properties").read_text().splitlines():
        if line.startswith(("model.", "bind.")) and "=" in line:
            key, value = line.split("=", 1)
            entries[key] = value
        elif "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            entries["meta." + key] = value
    return entries


class Model:
    def __init__(self, path, pages):
        v, vt, vn = [], [], []
        self.faces = []
        texture = None
        for line in path.read_text().splitlines():
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "mtllib":
                texture = _texture(path.parent / parts[1], pages)
            elif parts[0] == "v":
                v.append(tuple(round(float(q), PLACES) for q in parts[1:4]))
            elif parts[0] == "vt":
                vt.append(tuple(float(q) for q in parts[1:3]))
            elif parts[0] == "vn":
                vn.append(tuple(round(float(q), 3) for q in parts[1:4]))
            elif parts[0] == "f":
                corners = [q.split("/") for q in parts[1:]]
                self.faces.append(
                    (
                        tuple(v[int(c[0]) - 1] for c in corners),
                        tuple(vt[int(c[1]) - 1] for c in corners if len(c) > 1 and c[1]),
                        tuple(vn[int(c[2]) - 1] for c in corners if len(c) > 2 and c[2]),
                    )
                )
        self.texture = texture

    def colours(self):
        """Texture colour at each face corner and centroid."""
        if self.texture is None:
            return []
        image = self.texture
        w, h = image.size
        out = []
        for _, uv, _ in self.faces:
            if not uv:
                out.append(())
                continue
            cu = sum(p[0] for p in uv) / len(uv)
            cv = sum(p[1] for p in uv) / len(uv)
            samples = []
            for u, t in [*((0.8 * p[0] + 0.2 * cu, 0.8 * p[1] + 0.2 * cv) for p in uv), (cu, cv)]:
                # Sample points can fall exactly on a texel edge; the small
                # bias keeps float rounding in the UVs from flipping texels.
                x = min(w - 1, max(0, int(u * w + 1e-3)))
                y = min(h - 1, max(0, int((1 - t) * h + 1e-3)))
                samples.append(image.getpixel((x, y)))
            out.append(tuple(samples))
        return out


def _texture(mtl, pages):
    if mtl not in pages:
        png = None
        for line in mtl.read_text().splitlines():
            if line.startswith("map_Kd"):
                png = mtl.parent / line.split(None, 1)[1].strip()
        pages[mtl] = Image.open(png).convert("RGBA") if png else None
    return pages[mtl]


def _close(a, b):
    return len(a) == len(b) and all(
        abs(x - y) <= COLOUR_TOLERANCE
        for pa, pb in zip(a, b)
        for x, y in zip(pa, pb)
    )


def compare(left, right, models_dir=MODELS):
    left, right = Path(left), Path(right)
    problems = []
    ml, mr = manifest(left, models_dir), manifest(right, models_dir)
    for key in sorted(ml.keys() | mr.keys()):
        if ml.get(key) != mr.get(key):
            problems.append(f"manifest {key}: {ml.get(key)!r} != {mr.get(key)!r}")
    models = sorted(
        value.split("=", 1)[-1]
        for key, value in ml.items()
        if key.startswith("model.")
    )
    lp, rp = {}, {}
    for obj in models:
        a, b = left / models_dir / obj, right / models_dir / obj
        if not b.is_file():
            problems.append(f"{obj}: missing from rebuilt pack")
            continue
        ma, mb = Model(a, lp), Model(b, rp)
        if [f[0] for f in ma.faces] != [f[0] for f in mb.faces]:
            problems.append(f"{obj}: geometry differs")
            continue
        if [f[2] for f in ma.faces] != [f[2] for f in mb.faces]:
            problems.append(f"{obj}: normals differ")
            continue
        ca, cb = ma.colours(), mb.colours()
        bad = sum(1 for x, y in zip(ca, cb) if not _close(x, y))
        if bad or len(ca) != len(cb):
            problems.append(f"{obj}: texture differs on {bad} of {len(ca)} faces")
    for name in ("coverage.json",):
        a, b = left / name, right / name
        if a.is_file() and b.is_file():
            ja, jb = json.loads(a.read_text()), json.loads(b.read_text())
            if ja.get("sprites") != jb.get("sprites"):
                diff = [
                    k for k in ja["sprites"].keys() | jb["sprites"].keys()
                    if ja["sprites"].get(k) != jb["sprites"].get(k)
                ]
                problems.append(f"coverage sprites differ: {sorted(diff)[:8]} ({len(diff)})")
    return problems


if __name__ == "__main__":
    found = compare(*sys.argv[1:])
    for line in found:
        print(line)
    print(f"{len(found)} differences")
    sys.exit(1 if found else 0)
