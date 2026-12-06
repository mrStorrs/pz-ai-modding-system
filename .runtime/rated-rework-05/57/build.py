"""Rebuild Willowbrook's two-tile workshop table and render the serialized OBJ."""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CATALOGUE = ROOT / ".runtime/all-model-family-review"
PACK = "cjsWillowbrookBastion3DModels"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
sys.path.insert(0, str(CATALOGUE))
import source_fit
import previews

CROPS = {
    41: (123, 102, 0, 135),
    42: (127, 122, 1, 131),
    43: (122, 101, 6, 135),
    44: (128, 122, 0, 131),
}
SPRITES = {index: f"zhb9_{index}" for index in CROPS}
P = dict(
    x0=-0.405, x1=1.465, y0=-0.535, y1=0.480, height=0.750,
    top=0.054, apron=0.075, x_inset=0.093, y_inset=0.082,
    post_x=0.105, post_y=0.107, rail=0.037,
    shelf_z=0.224, shelf_thickness=0.066, shelf_inset=0.029,
)
NORMALS = np.array([(0, 0, -1), (0, 0, 1), (0, -1, 0),
                    (1, 0, 0), (0, 1, 0), (-1, 0, 0)])
SIDES = ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
ATLAS_SIZE = (256, 128)
REGIONS = {
    "wood": (2, 2, 128, 64),
    "edge": (2, 70, 128, 14),
    "shelf": (2, 88, 128, 36),
    "steel": (134, 2, 72, 96),
}

@dataclass
class Mesh:
    faces: list


def artwork(index):
    path = CATALOGUE / "refs" / PACK / f"{SPRITES[index]}.png"
    return (0, 0, *CROPS[index], 128, 256), Image.open(path).convert("RGBA")


def rotate(points, index):
    points = np.array(points, dtype=float, copy=True)
    if index <= 42:
        points[:, :2] = np.column_stack((-points[:, 1], points[:, 0]))
    if index == 42:
        points[:, 1] -= 1
    elif index == 44:
        points[:, 0] -= 1
    return points


def parts(p):
    x0, x1, y0, y1, height = (p[n] for n in ("x0", "x1", "y0", "y1", "height"))
    underside = height - p["top"]
    left, right = x0 + p["x_inset"], x1 - p["x_inset"]
    front, rear = y0 + p["y_inset"], y1 - p["y_inset"]
    px, py = p["post_x"], p["post_y"]
    rail, bottom = p["rail"], underside - p["apron"]
    inset = p["shelf_inset"]
    yield "top", (x0, x1, y0, y1, underside, height)
    for x in (left, right - px):
        for y in (front, rear - py):
            yield "post", (x, x + px, y, y + py, 0, underside)
    for y in (front, rear - rail):
        yield "apron", (left + px, right - px, y, y + rail, bottom, underside)
    for x in (left, right - rail):
        yield "apron", (x, x + rail, front + py, rear - py, bottom, underside)
    # Shelf reaches the inner post shoulders and bears on four short ledgers.
    # The perimeter ledgers cross the center seam without a center leg.
    for y in (front + py, rear - py - rail):
        yield "ledger", (left, right, y, y + rail, p["shelf_z"] - p["shelf_thickness"] - 0.028,
                         p["shelf_z"] - p["shelf_thickness"])
    yield "shelf", (left + inset, right - inset, front + py, rear - py,
                    p["shelf_z"] - p["shelf_thickness"], p["shelf_z"])


def face_uv(name, side, coords, bounds, p):
    x0, x1, y0, y1, z0, z1 = bounds
    x, y, z = coords.T
    span = p["x1"] - p["x0"]
    along = (x - p["x0"]) / span
    across = (y - p["y0"]) / (p["y1"] - p["y0"])
    if name == "top":
        if side in (0, 1):
            return "wood", along, across if side == 1 else 1 - across
        return "edge", along if side in (2, 4) else across, (z1 - z) / (z1 - z0)
    if name == "shelf":
        if side in (0, 1):
            return "shelf", along, across
        return "shelf", along if side in (2, 4) else across, 0.5 + (z1 - z) / (z1 - z0) * 0.5
    u = (x - x0) / (x1 - x0) if side in (0, 1, 2, 4) else (y - y0) / (y1 - y0)
    v = (y - y0) / (y1 - y0) if side in (0, 1) else 1 - z / p["height"]
    if name != "post" and side in (2, 4):
        u = along
    if name == "post":
        u = (u + (0.16 if x0 > 0.5 else 0.0) + (0.2 if y0 > 0 else 0.0)) * 0.69
    return "steel", u, v


def build(p, index=None):
    mesh = Mesh([])
    for name, bounds in parts(p):
        x0, x1, y0, y1, z0, z1 = bounds
        lo, hi = x0, x1
        if index in (41, 43):
            hi = min(hi, 0.5)
        elif index in (42, 44):
            lo = max(lo, 0.5)
        if hi - lo < 1e-6:
            continue
        points = np.array([(lo, y0, z0), (hi, y0, z0), (hi, y1, z0), (lo, y1, z0),
                           (lo, y0, z1), (hi, y0, z1), (hi, y1, z1), (lo, y1, z1)])
        for side, corners in enumerate(SIDES):
            xyz = points[list(corners)]
            material, u, v = face_uv(name, side, xyz, bounds, p)
            local = rotate(xyz, index) if index is not None else xyz
            mesh.faces.append((local, f"{name}/{material}", np.column_stack((u, v))))
    return mesh


def masks(values, image):
    canvas = source_fit.source_canvas(values, image)
    r, g, b, a = canvas.transpose((2, 0, 1))
    valid = a >= 200
    return {
        "top": (lambda m: m.startswith("top/"), valid & (r > 101) & (r - b > 42)),
        "frame": (lambda m: m.startswith(("post/", "apron/")), valid & (b > r + 3)),
        "shelf": (lambda m: m.startswith(("shelf/", "ledger/")),
                  valid & (r < 101) & (r >= b) & (a >= 200)),
    }


def composite(index):
    offset = 100 if index == 41 else 24
    dx = -64 if index == 41 else 64
    full = Image.new("RGBA", (256, 320))
    for variant, world_x, world_y in ((index, offset, 16), (index + 1, offset + dx, 48)):
        values, image = artwork(variant)
        full.alpha_composite(image, (world_x + values[4], world_y + values[5]))
    return (0, 0, 256, 320, 0, 0, 256, 320), full


def composite_mesh(p, index, models=None):
    offset = 100 if index == 41 else 24
    dx = (offset + 64 - 128) / 256
    dz = (448 - 224 - 16) / (2 * source_fit.K)
    faces = []
    if models is None:
        models = {variant: build(p, variant) for variant in (index, index + 1)}
    for variant, model in models.items():
        world = np.zeros(3)
        if variant == index + 1:
            world[1 if index == 41 else 0] = 1
        for xyz, label, *_ in model.faces:
            points = (xyz + world) / 2 + (dx, -dx, dz)
            faces.append((points, label))
    return Mesh(faces)


def fit():
    sources = {index: composite(index) for index in (41, 43)}
    target_parts = {index: masks(*src) for index, src in sources.items()}
    p = P.copy()

    def objective():
        if not (0.025 < p["top"] < 0.09 and 0.02 < p["shelf_thickness"] < 0.10
                and 0.02 < p["rail"] < 0.07 and p["shelf_inset"] < p["post_x"]
                and 0.065 < p["post_x"] < 0.17 and 0.065 < p["post_y"] < 0.17
                and p["y0"] >= -0.57 and p["y1"] <= 0.55
                and p["x0"] >= -0.55 and p["x1"] <= 1.53):
            return -1.0
        total = 0.0
        for index, (values, image) in sources.items():
            result = source_fit.score(composite_mesh(p, index), values, image, target_parts[index])
            total += result["silhouette_iou"] + result["top_iou"] * 0.6
            total += result["frame_iou"] * 0.65 + result["shelf_iou"] * 0.38
        return total

    def log(step, score, params):
        print(step, round(score, 4), params, flush=True)

    source_fit.fit(objective, p, list(P), step=0.024, rounds=4, log=log)
    (HERE / "dimensions.json").write_text(json.dumps(p, indent=2) + "\n")


def tabletop(p):
    samples = {}
    for index in SPRITES:
        values, art = artwork(index)
        canvas = source_fit.source_canvas(values, art)
        r, g, b, a = canvas.transpose((2, 0, 1))
        samples[index] = canvas, (a >= 200) & (r > 151) & (g > 100) & (g - b > 38)
    image = np.zeros((64, 128, 4), dtype=np.uint8)
    fallback = 0
    for row in range(64):
        y = p["y0"] + (p["y1"] - p["y0"]) * (row + 0.5) / 64
        for col in range(128):
            x = p["x0"] + (p["x1"] - p["x0"]) * (col + 0.5) / 128
            for index in ((43, 41) if x < 0.5 else (44, 42)):
                canvas, mask = samples[index]
                sx, sy = np.floor(source_fit.project(rotate([(x, y, p["height"])], index)[0])).astype(int)
                if 0 <= sx < 128 and 0 <= sy < 256 and mask[sy, sx]:
                    image[row, col] = canvas[sy, sx]
                    break
            if not image[row, col, 3]:
                fallback += 1
    known = np.argwhere(image[..., 3] != 0)
    for row, col in np.argwhere(image[..., 3] == 0):
        y, x = known[((known - (row, col)) ** 2).sum(axis=1).argmin()]
        image[row, col] = image[y, x]
    print(f"Top grain retained from source at {image.shape[0] * image.shape[1] - fallback}/8192 texels")
    return image


def make_atlas(p, dest):
    wood = tabletop(p)
    rng = np.random.default_rng(5704)
    grain = wood[:14, :, :3].astype(float)
    edge = grain * (0.69, 0.56, 0.56) + np.linspace(9, -8, 14)[:, None, None]
    shelf = wood[:36, :, :3].astype(float) * (0.18, 0.164, 0.155)
    y, x = np.mgrid[0:96, 0:72]
    mottling = rng.normal(0, 1.6, x.shape) + np.cos(x * 0.23 + y * 0.041) * 2.1
    rub = np.exp(-((x - 13 - y * 0.055) / 2.2) ** 2) * 6.0
    feet = np.maximum(0, y - 82) * -0.30
    steel = np.array((47, 48, 55)) + (mottling + rub + feet)[..., None]
    atlas = Image.new("RGBA", ATLAS_SIZE, (47, 48, 55, 255))
    for key, pixels in dict(wood=wood[..., :3], edge=edge, shelf=shelf, steel=steel).items():
        left, top, w, h = REGIONS[key]
        rgb = np.uint8(np.clip(pixels, 0, 255))
        padded = np.pad(rgb, ((2, 2), (2, 2), (0, 0)), mode="edge")
        assert rgb.shape == (h, w, 3)
        atlas.paste(Image.fromarray(padded).convert("RGBA"), (left - 2, top - 2))
    atlas.save(dest / "table.png")


def export(path, mesh):
    lines = ["mtllib table.mtl", "usemtl table"]
    points, uv = {}, {}
    faces = []
    for polygon, label, local_uv in mesh.faces:
        left, top, w, h = REGIONS[label.split("/")[1]]
        n = np.cross(polygon[1] - polygon[0], polygon[2] - polygon[0])
        normal = int(np.argmax(NORMALS @ n)) + 1
        tokens = []
        for point, (u, v) in zip(polygon, local_uv):
            assert -1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8, (label, u, v)
            position = tuple(round(float(a), 7) for a in point)
            texel = ((left + 0.5 + u * (w - 1)) / ATLAS_SIZE[0],
                     1 - (top + 0.5 + v * (h - 1)) / ATLAS_SIZE[1])
            pi = points.setdefault(position, len(points) + 1)
            ti = uv.setdefault(texel, len(uv) + 1)
            tokens.append(f"{pi}/{ti}/{normal}")
        faces.extend(f"f {tokens[0]} {tokens[i]} {tokens[i + 1]}"
                     for i in range(1, len(tokens) - 1))
    lines.extend("v {:.7f} {:.7f} {:.7f}".format(*p) for p in points)
    lines.extend("vt {:.7f} {:.7f}".format(*t) for t in uv)
    lines.extend("vn {} {} {}".format(*n) for n in NORMALS)
    path.write_text("\n".join(lines + faces) + "\n")


def verify_geometry(obj, distinct_components):
    vertices, normals, texture, refs = [], [], [], []
    for line in obj.read_text().splitlines():
        head, *items = line.split()
        if head == "v":
            vertices.append(tuple(map(float, items)))
        elif head == "vn":
            normals.append(tuple(map(float, items)))
        elif head == "vt":
            texture.append(tuple(map(float, items)))
        elif head == "f":
            refs.append([tuple(int(i) - 1 for i in s.split("/")) for s in items])
    vertices = np.array(vertices)
    assert np.isfinite(vertices).all()
    assert np.isfinite(texture).all() and ((np.array(texture) > 0) & (np.array(texture) < 1)).all()
    assert vertices[:, 2].min() == 0
    assert (np.abs(vertices[:, :2]) <= 0.56).all()
    assert len(refs) == distinct_components * 12
    for start in range(0, len(refs), 12):
        directed = Counter()
        volume = 0
        for triangle in refs[start:start + 12]:
            pids, tids, nids = zip(*triangle)
            a, b, c = vertices[list(pids)]
            assert all(0 <= i < len(texture) for i in tids)
            assert len(set(nids)) == 1
            assert np.dot(np.cross(b - a, c - a), normals[nids[0]]) > 1e-9
            volume += np.dot(a, np.cross(b, c)) / 6
            directed.update(zip(pids, (*pids[1:], pids[0])))
        assert volume > 0
        assert all(count == directed[b, a] == 1 for (a, b), count in directed.items())
    return len(refs)


def verify_joins(p):
    for index in (41, 43):
        other = index + 1
        axis = 1 if index == 41 else 0
        joins = []
        for variant, at in ((index, 0.5), (other, -0.5)):
            joins.append({
                tuple(sorted(tuple(np.round(v, 7)) for v in np.delete(face, axis, axis=1)))
                for face, _, _ in build(p, variant).faces
                if np.allclose(face[:, axis], at)
            })
        assert joins[0] == joins[1] and len(joins[0]) == 6


def verify_support(p):
    solids = list(parts(p))
    bounds = np.array([b for _, b in solids]).reshape(-1, 3, 2)
    reached = {i for i, b in enumerate(bounds) if b[2, 0] == 0}
    assert len(reached) == 4
    while True:
        connected = reached.copy()
        for i in reached:
            for j, b in enumerate(bounds):
                shared = np.minimum(bounds[i, :, 1], b[:, 1]) - np.maximum(bounds[i, :, 0], b[:, 0])
                if (shared >= -1e-7).all() and (shared > 1e-7).sum() >= 2:
                    connected.add(j)
        if connected == reached:
            break
        reached = connected
    assert len(reached) == len(solids)


def joined_obj(root, index):
    path = HERE / ("assembly-east.obj" if index == 41 else "assembly-south.obj")
    lines = ["mtllib assets/table.mtl", "usemtl table"]
    offsets = np.zeros(3, dtype=int)
    kinds = ("v", "vt", "vn")
    for sprite in (index, index + 1):
        counts = np.zeros(3, dtype=int)
        for line in (root / f"{SPRITES[sprite]}.obj").read_text().splitlines():
            head, *data = line.split()
            if head in kinds:
                counts[kinds.index(head)] += 1
                if head == "v" and sprite == index + 1:
                    data[1 if index == 41 else 0] = f"{float(data[1 if index == 41 else 0]) + 1:.7f}"
                lines.append(" ".join([head, *data]))
            elif head == "f":
                refs = ["/".join(str(int(i) + o) for i, o in zip(token.split("/"), offsets))
                        for token in data]
                lines.append(" ".join([head, *refs]))
        offsets += counts
    path.write_text("\n".join(lines) + "\n")
    return path


def reviews(root):
    new = HERE / "new"
    new.mkdir(exist_ok=True)
    jobs = {j[-1]: j for j in json.loads((CATALOGUE / "jobs.json").read_text()) if j[-2] == PACK}
    strips = Image.new("RGB", (900, 1680), "#2b3137")
    pen = ImageDraw.Draw(strips)
    old_ref = previews.R
    for row, (index, name) in enumerate(SPRITES.items()):
        job = jobs[name].copy()
        job[0] = str(root / (name + ".obj"))
        job[5] = "new"
        previews.R = HERE
        staged = HERE / "images/new" / (name + ".webp")
        staged.unlink(missing_ok=True)
        try:
            previews.run(job)
        finally:
            previews.R = old_ref
        staged.replace(new / staged.name)
        y = row * 420
        pen.text((7, y + 4), f"{name}   current", fill="white")
        strips.paste(Image.open(CATALOGUE / "images" / PACK / (name + ".webp")), (0, y + 17))
        with Image.open(new / (name + ".webp")) as rebuilt:
            assert rebuilt.format == "WEBP" and rebuilt.size == (900, 200)
            strips.paste(rebuilt, (0, y + 217))
        pen.text((7, y + 222), f"{name}   rebuilt", fill="white")
    (HERE / "images/new").rmdir()
    (HERE / "images").rmdir()
    strips.save(HERE / "comparison.png")
    tex = previews.texture(root / "table.png")
    width, height = 375, 260
    image = Image.new("RGB", (width * 2, (height * 2 + 22) * 2), "#2b3137")
    labels = ImageDraw.Draw(image)
    for row, (index, facing) in enumerate(((41, "East"), (43, "South"))):
        assembly = joined_obj(root, index)
        views = np.empty((4, height, width, 3), np.uint8)
        views[:] = (43, 49, 55)
        zoom = previews.native(os.fsencode(assembly), 0, tex.ctypes.data, tex.shape[1],
                               tex.shape[0], views.ctypes.data, width, height, 3)
        assert zoom > 0
        y = row * (height * 2 + 22)
        labels.text((7, y + 5), facing, fill="white")
        for i, arr in enumerate(views):
            image.paste(Image.fromarray(arr), (width * (i % 2), y + 22 + height * (i // 2)))
    image.save(HERE / "assemblies.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit", action="store_true")
    args = parser.parse_args()
    if args.fit:
        fit()
    p = P | json.loads((HERE / "dimensions.json").read_text()) if (HERE / "dimensions.json").exists() else P
    root = HERE / "assets"
    root.mkdir(exist_ok=True)
    make_atlas(p, root)
    (root / "table.mtl").write_text("newmtl table\nKd 1 1 1\nmap_Kd table.png\n")
    manifest = ["id=family57-table", "name=Willowbrook yellow table review", "format=1"]
    stats = {}
    exported = {}
    for index, name in SPRITES.items():
        mesh = build(p, index)
        obj = root / (name + ".obj")
        export(obj, mesh)
        manifest.extend((f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"))
        values, artwork_image = artwork(index)
        serialized = source_fit.ObjMesh(obj)
        exported[index] = serialized
        fit_stats = source_fit.score(serialized, values, artwork_image)
        source_fit.overlay(serialized, values, artwork_image, HERE / f"fit-{name}.png")
        stats[name] = fit_stats | {"triangles": verify_geometry(obj, 9),
                                    "source_sha256": hashlib.sha256(artwork_image.tobytes()).hexdigest()}
    (root / "package.properties").write_text("\n".join(manifest) + "\n")
    verify_support(p)
    verify_joins(p)
    for index, label in ((41, "east"), (43, "south")):
        values, source = composite(index)
        mesh = composite_mesh(p, index, {i: exported[i] for i in (index, index + 1)})
        projected = [source_fit.project(v, values) for face, _ in mesh.faces for v in face]
        assert all(0 <= x <= values[6] and 0 <= y <= values[7] for x, y in projected)
        stats[label] = source_fit.score(mesh, values, source)
        source_fit.overlay(mesh, values, source, HERE / f"fit-{label}.png", zoom=2)
    reviews(root)
    (HERE / "checks.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
