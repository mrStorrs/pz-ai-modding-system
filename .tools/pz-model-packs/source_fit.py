"""Fixed-projection source fitting: score, overlay, fit and rectify printed art.

Models are compared with their sprite in the game's own tile projection, never
in an auto-fitted preview. For a world point (X, Y, Z) in tile units, with the
origin at the tile centre and Z up, the 2x (128x256) canvas position is

    screenX = 64*(X-Y) + 64
    screenY = 224 + 32*(X+Y) - K*Z

scaled by canvas_width/128 for other canvas sizes. Pixel i covers [i, i+1].

Use it while building (`fit` + `overlay`), when mapping prints (`rectify`) and
in review (`evaluate`, which `review_family.py` calls and gates on).

CLI, for quick iteration without the native loader:

    python3 source_fit.py MODULE SPRITE... --output .runtime/... --pack PACK_DIR
"""

import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

K = 78.383666
VIEW_Z = 64 / K  # the camera looks along -(1, 1, 64/K): larger depth is nearer
MIN_SILHOUETTE_IOU = 0.85  # informational; thin parts lose most IoU to 1 px offsets
MIN_FIT = 0.95  # gate: boundary-tolerant F-score (pack median 0.99; the broken
# Block1 barricade scored 0.90-0.91), see `tolerant_fit`
TOLERANCE_PX = 1
ROOT = Path(__file__).resolve().parents[2]


def canvas_scale(values):
    return values[6] / 128


def project(p, values=None):
    """World point to continuous source-canvas coordinates."""
    s = 1 if values is None else canvas_scale(values)
    x, y, z = p
    return s * (64 * (x - y) + 64), s * (224 + 32 * (x + y) - K * z)


def depth(p):
    return p[0] + p[1] + VIEW_Z * p[2]


def source_canvas(values, image):
    """Place the trimmed sprite on its full canvas as an RGBA int array."""
    _, _, w, h, ox, oy, cw, ch = values
    canvas = np.zeros((ch, cw, 4), int)
    canvas[oy : oy + h, ox : ox + w] = np.array(image.convert("RGBA")).astype(int)
    return canvas


def source_silhouette(values, image, min_alpha=40):
    """Opaque object pixels, excluding the sprite's translucent dark floor shadow."""
    c = source_canvas(values, image)
    rgb_max = c[..., :3].max(axis=2)
    shadow = (c[..., 3] < 200) & (rgb_max < 90)
    return (c[..., 3] >= min_alpha) & ~shadow


def row_span_mask(values, image, predicate, gap=26, min_run=4):
    """Canvas mask of a printed region: per row, the largest run of matching pixels.

    `predicate(r, g, b)` selects the print's ground colour. Print details inside
    the run (text, figures) are kept; separate objects in the same row, further
    than `gap` pixels away, are not.
    """
    c = source_canvas(values, image)
    mask = np.zeros(c.shape[:2], bool)
    for y in range(c.shape[0]):
        xs = [
            x
            for x in range(c.shape[1])
            if c[y, x, 3] >= 200 and predicate(*c[y, x, :3])
        ]
        runs = []
        for x in xs:
            if runs and x - runs[-1][-1] < gap:
                runs[-1].append(x)
            else:
                runs.append([x])
        run = max(runs, key=len, default=[])
        if len(run) >= min_run:
            mask[y, run[0] : run[-1] + 1] = True
    return mask


def _faces(mesh):
    for face in mesh.faces:
        yield face[0], face[1]


def render(mesh, values, labels=None):
    """Rasterize a Mesh (or anything with .faces) in the source projection.

    Returns (silhouette, label_map). `labels(material)` maps each face to an
    int label; the label map holds the nearest face's label (-1 empty).
    """
    cw, ch = values[6], values[7]
    sil = np.zeros((ch, cw), bool)
    lab = np.full((ch, cw), -1)
    dep = np.full((ch, cw), -1e9)
    yy, xx = np.mgrid[0:ch, 0:cw]
    cx, cy = xx + 0.5, yy + 0.5
    for points, material in _faces(mesh):
        q = [project(p, values) for p in points]
        d = [depth(p) for p in points]
        code = 0 if labels is None else labels(material)
        for i in range(1, len(points) - 1):
            (x0, y0), (x1, y1), (x2, y2) = q[0], q[i], q[i + 1]
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12:
                continue
            xa = max(0, int(math.floor(min(x0, x1, x2))))
            xb = min(cw, int(math.ceil(max(x0, x1, x2))) + 1)
            ya = max(0, int(math.floor(min(y0, y1, y2))))
            yb = min(ch, int(math.ceil(max(y0, y1, y2))) + 1)
            if xa >= xb or ya >= yb:
                continue
            X, Y = cx[ya:yb, xa:xb], cy[ya:yb, xa:xb]
            w0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
            w1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * d[0] + w1 * d[i] + w2 * d[i + 1]
            sub = dep[ya:yb, xa:xb]
            nearer = inside & (z > sub)
            sub[nearer] = z[nearer]
            lab[ya:yb, xa:xb][nearer] = code
            sil[ya:yb, xa:xb] |= inside
    return sil, lab


def iou(a, b):
    union = (a | b).sum()
    return float((a & b).sum() / union) if union else 1.0


def _dilate(mask, radius):
    out = mask.copy()
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            shifted = np.zeros_like(mask)
            ys = slice(max(0, dy), mask.shape[0] + min(0, dy))
            yd = slice(max(0, -dy), mask.shape[0] + min(0, -dy))
            xs = slice(max(0, dx), mask.shape[1] + min(0, dx))
            xd = slice(max(0, -dx), mask.shape[1] + min(0, -dx))
            shifted[ys, xs] = mask[yd, xd]
            out |= shifted
    return out


def tolerant_fit(model, source, radius=TOLERANCE_PX):
    """F-score of model/source pixels lying within `radius` px of the other.

    Unlike IoU it forgives sub-pixel edge placement on thin legs and rails,
    while missing or extra parts still cost their full area.
    """
    if not model.any() or not source.any():
        return 0.0
    precision = (model & _dilate(source, radius)).sum() / model.sum()
    recall = (source & _dilate(model, radius)).sum() / source.sum()
    return float(2 * precision * recall / (precision + recall))


def score(mesh, values, image, parts=None):
    """Silhouette IoU, plus optional per-part IoU.

    `parts` maps a name to (material predicate, source canvas mask); a part's
    model mask is the visible faces whose material matches.
    """
    names = list(parts or {})
    labels = None
    if names:

        def labels(material):
            for index, name in enumerate(names):
                if parts[name][0](material):
                    return index
            return -1

    sil, lab = render(mesh, values, labels)
    src = source_silhouette(values, image)
    result = {
        "fit": round(tolerant_fit(sil, src), 4),
        "silhouette_iou": round(iou(sil, src), 4),
        "model_only_px": int((sil & ~src).sum()),
        "source_only_px": int((~sil & src).sum()),
    }
    for index, name in enumerate(names):
        result[name + "_iou"] = round(iou(lab == index, parts[name][1]), 4)
    return result


def overlay(mesh, values, image, path, parts=None, zoom=3):
    """Save source | silhouette diff [| part diffs] at fixed scale.

    Grey: both. Red: model only. Blue: source only.
    """
    names = list(parts or {})

    def labels(material):
        for index, name in enumerate(names):
            if parts[name][0](material):
                return index
        return -1

    sil, lab = render(mesh, values, labels if names else None)
    src = source_silhouette(values, image)
    canvas = source_canvas(values, image)
    alpha = canvas[..., 3:4] / 255
    panels = [(canvas[..., :3] * alpha + 30 * (1 - alpha)).astype(np.uint8)]

    def diff(model, source, both):
        out = np.full(model.shape + (3,), 30, np.uint8)
        out[model & source] = both
        out[model & ~source] = (230, 40, 40)
        out[~model & source] = (40, 90, 230)
        return out

    panels.append(diff(sil, src, (200, 200, 200)))
    for index, name in enumerate(names):
        panels.append(diff(lab == index, parts[name][1], (230, 210, 40)))
    rows = np.nonzero(sil | src)[0]
    top = max(0, int(rows.min()) - 4) if len(rows) else 0
    strip = np.concatenate(panels, 1)[top:]
    picture = Image.fromarray(strip)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    picture.resize((picture.width * zoom, picture.height * zoom), 0).save(path)
    return path


def fit(objective, params, keys, step=0.04, rounds=6, log=None):
    """Coordinate descent maximizing `objective()` by editing `params` in place.

    The objective reads `params` (e.g. a generator's module-level dict) and
    should return a sum of IoUs; exceptions count as a rejected step.
    """
    best = objective()
    for _ in range(rounds):
        improved = True
        while improved:
            improved = False
            for key in keys:
                for delta in (step, -step):
                    old = params[key]
                    params[key] = old + delta
                    try:
                        value = objective()
                    except Exception:
                        value = -math.inf
                    if value > best + 1e-6:
                        best, improved = value, True
                    else:
                        params[key] = old
        step /= 2
        if log:
            log(step, best, {k: round(params[k], 4) for k in keys})
    return best


def _sample(px, w, h, x, y):
    """Bilinear RGBA sample at continuous coordinates (pixel i spans [i,i+1])."""
    x, y = x - 0.5, y - 0.5
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    total, weight = [0.0] * 4, 0.0
    for dx, dy, wt in (
        (0, 0, (1 - fx) * (1 - fy)),
        (1, 0, fx * (1 - fy)),
        (0, 1, (1 - fx) * fy),
        (1, 1, fx * fy),
    ):
        xi, yi = x0 + dx, y0 + dy
        if 0 <= xi < w and 0 <= yi < h and wt > 0:
            c = px[xi, yi]
            for i in range(4):
                total[i] += c[i] * wt
            weight += wt
    return tuple(t / weight for t in total) if weight else (0, 0, 0, 0)


def rectify(
    image,
    values,
    corners,
    region,
    width,
    height,
    min_coverage=0.75,
    ring=3,
    nearest=False,
    fill=None,
):
    """Rectify a visible planar print onto its modeled face.

    `corners` are the face's world corners (bottom-left, bottom-right,
    top-right, top-left) in the sprite's facing; texel (0,0) is top-left.
    `region` is a canvas mask of the source print (see `row_span_mask`):
    samples outside it belong to whatever is behind and are rejected. The thin
    unprinted margin left by rounded corners or edge disagreement is painted
    with the median colour of the bordering print ring, never with streaks.
    `nearest` keeps the sprite's pixel grain (grime, dither) that bilinear
    sampling averages away; `fill` is an image painted into texels the sprite
    does not show, for faces that are only partly visible.
    """
    bl, br, tr, tl = corners
    ox, oy = values[4], values[5]
    src = image.convert("RGBA")
    spx = src.load()
    out = Image.new("RGBA", (width, height))
    px = out.load()
    valid = []
    for j in range(height):
        v = (j + 0.5) / height
        for i in range(width):
            u = (i + 0.5) / width
            top = [tl[k] + (tr[k] - tl[k]) * u for k in range(3)]
            bottom = [bl[k] + (br[k] - bl[k]) * u for k in range(3)]
            p = [top[k] + (bottom[k] - top[k]) * v for k in range(3)]
            sx, sy = project(p, values)
            cx, cy = math.floor(sx), math.floor(sy)
            inside = 0 <= cy < region.shape[0] and 0 <= cx < region.shape[1]
            if inside and region[cy, cx]:
                if nearest:
                    qx, qy = math.floor(sx - ox), math.floor(sy - oy)
                    c = spx[qx, qy] if 0 <= qx < src.width and 0 <= qy < src.height else (0, 0, 0, 0)
                else:
                    c = _sample(spx, src.width, src.height, sx - ox, sy - oy)
                if c[3] >= 200:
                    px[i, j] = tuple(round(q) for q in c[:3]) + (255,)
                    valid.append((i, j))
                    continue
            px[i, j] = (0, 0, 0, 0)
    if len(valid) < width * height * min_coverage:
        raise ValueError(
            f"Print rectification covers {len(valid) / (width * height):.2f}"
            f" of the face (< {min_coverage}); check the face fit"
        )
    empty = {(i, j) for j in range(height) for i in range(width) if px[i, j][3] == 0}
    if empty and fill is not None:
        fpx = fill.convert("RGBA").resize((width, height)).load()
        for i, j in empty:
            px[i, j] = fpx[i, j][:3] + (255,)
        empty = set()
    if empty:
        steps = (-ring, 0, ring)
        border = [
            px[i, j]
            for i, j in valid
            if any((i + di, j + dj) in empty for di in steps for dj in steps)
        ]
        if not border:
            raise ValueError("Print margin has no bordering print")
        rim = tuple(sorted(c[k] for c in border)[len(border) // 2] for k in range(3))
        for i, j in empty:
            px[i, j] = rim + (255,)
    return out


class ObjMesh:
    """Minimal OBJ reader exposing `.faces` as (points, material) for scoring."""

    def __init__(self, path, degrees=0.0, dx=0.0, dy=0.0, dz=0.0, scale=1.0):
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        vertices, self.faces = [], []
        for line in Path(path).read_text().splitlines():
            if line.startswith("v "):
                x, y, z = map(float, line.split()[1:4])
                vertices.append(
                    (
                        dx + scale * (x * c - y * s),
                        dy + scale * (x * s + y * c),
                        dz + scale * z,
                    )
                )
            elif line.startswith("f "):
                ids = [int(t.split("/")[0]) for t in line.split()[1:]]
                self.faces.append(
                    ([vertices[i - 1 if i > 0 else i] for i in ids], "obj")
                )


def pack_meshes(models_dir):
    """Built pack meshes per bound sprite, with each bind's turn/offset/scale."""
    props = (Path(models_dir) / "package.properties").read_text().splitlines()
    files = {}
    meshes = {}
    for line in props:
        if line.startswith("model."):
            key, value = line[6:].split("=", 1)
            files[key] = value
    for line in props:
        if line.startswith("bind."):
            sprite, value = line[5:].split("=", 1)
            model, deg, x, y, z, scale = value.split(",")
            meshes[sprite] = ObjMesh(
                Path(models_dir) / files[model],
                float(deg),
                float(x),
                float(y),
                float(z),
                float(scale),
            )
    return meshes


def evaluate(meshes, artwork, output=None, minimum=MIN_FIT):
    """Score every sprite; optionally save overlays. Returns (scores, failures)."""
    scores, failures = {}, []
    for name, mesh in meshes.items():
        values, image = artwork[name]
        scores[name] = score(mesh, values, image)
        if output is not None:
            overlay(mesh, values, image, Path(output) / (name + ".png"))
        if scores[name]["fit"] < minimum:
            failures.append(name)
    return scores, failures


def _load(module_path, names, pack):
    from match_semantics import load_art

    coverage = json.loads((pack / "coverage.json").read_text())
    owner = coverage["source_owner"]
    report = json.loads((ROOT / ".runtime/model-map-audit/audit.json").read_text())
    artwork = load_art(report, owner, set(coverage["sprites"]) | set(names))
    spec = importlib.util.spec_from_file_location("source_fit_target", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    images, meshes = {}, {}
    for name in names:
        props = report["custom_moveables"][name]["properties"]
        values, image = artwork[name]
        result = module.make(owner, name, props, values, image, images, artwork)
        if result is None:
            raise ValueError("Generator rejected sprite: " + name)
        meshes[name] = result[0]
    return meshes, artwork


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("module", type=Path, help="generator, or 'built' to score the pack's OBJs")
    parser.add_argument("sprites", nargs="*", help="default with 'built': every bound sprite")
    parser.add_argument("--pack", type=Path, required=True, help="model pack dir")
    parser.add_argument("--output", type=Path, help="overlay directory")
    parser.add_argument("--minimum", type=float, default=MIN_FIT)
    args = parser.parse_args()
    if str(args.module) == "built":
        from match_semantics import load_art

        meshes = pack_meshes(args.pack / "42.22/media/models")
        if args.sprites:
            meshes = {n: meshes[n] for n in args.sprites}
        owner = json.loads((args.pack / "coverage.json").read_text())["source_owner"]
        report = json.loads((ROOT / ".runtime/model-map-audit/audit.json").read_text())
        artwork = load_art(report, owner, set(meshes))
        meshes = {n: m for n, m in meshes.items() if n in artwork}
    else:
        meshes, artwork = _load(args.module.resolve(), args.sprites, args.pack)
    scores, failures = evaluate(meshes, artwork, args.output, args.minimum)
    print(json.dumps(scores, indent=2) if len(scores) <= 8 else "")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / "scores.json").write_text(json.dumps(scores, indent=2) + "\n")
    if failures:
        raise SystemExit(f"Below fit {args.minimum}: {', '.join(failures)}")


if __name__ == "__main__":
    main()
