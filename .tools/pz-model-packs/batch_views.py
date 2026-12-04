"""Render the source tile and four matched views from two exported Viewpoint packs."""

import json
import math
from pathlib import Path
import subprocess
import tarfile
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from model_geometry import Mesh
from preview_pack import read_obj
from source_assets import texturepack
import source_fit as sf

bg = (43, 49, 55)


def font(size, bold=False):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans"
        + ("-Bold" if bold else "")
        + ".ttf",
        size,
    )


def manifest(root):
    files = list(root.rglob("package.properties"))
    if len(files) != 1:
        raise ValueError(
            f"Expected one Viewpoint manifest under {root}, found {len(files)}"
        )
    path = files[0]
    return path.parent, dict(
        line.split("=", 1)
        for line in path.read_text().splitlines()
        if "=" in line and not line.lstrip().startswith("#")
    )


def scene(pack, name):
    directory, entries = pack
    binding = entries.get("bind." + name)
    if binding is None:
        return None
    model, angle, x, y, z, scale = binding.split(",")
    mesh, atlas = read_obj(directory / entries["model." + model])
    return mesh.transformed(*map(float, (angle, x, y, z, scale))), atlas.image


def native_scene(vertices, values, sprite, glass=False):
    """Reconstruct an upstream MeshBuilder export with its full logical texture frame."""
    width, height = values[-2:]
    texture = Image.new("RGBA", (width, height))
    texture.paste(sprite, tuple(values[4:6]))
    mesh = Mesh()
    for face in np.asarray(vertices).reshape((-1, 3, 8)):
        points = face[:, [0, 2, 1]]
        uv = face[:, 3:5] / [64, 128]
        normal = face[0, [5, 7, 6]]
        if np.dot(np.cross(points[1]-points[0], points[2]-points[0]), normal) < 0:
            points, uv = points[::-1], uv[::-1]
        mesh.face(points.tolist(), "native_glass" if glass else "native", uv.tolist())
    return mesh, texture


def view(p, angle):
    a = math.radians(angle)
    x, y, z = p
    x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    return np.array([64 * (x - y), 32 * (x + y) - sf.K * z, x + y + sf.VIEW_Z * z])


def covers_edge(weight, a, b):
    # Assign shared diagonal samples to one triangle before transparency accumulation.
    inclusive = a[1] < b[1] or (a[1] == b[1] and a[0] > b[0])
    return (weight > 1e-10) | (inclusive & (np.abs(weight) <= 1e-10))


def raster(obj, angle, scale, mid, size):
    mesh, tex = obj
    t = np.asarray(tex)
    w, h = size
    im = np.empty((h, w, 3), dtype=np.uint8)
    im[:] = bg
    depth = np.full((h, w), -1e20)
    # Viewpoint's model_gbuffer uses screen-space coverage for translucent model texels.
    py, px = np.ogrid[:h, :w]
    noise = (52.9829189 * (((px + 0.5) * 0.06711056 + (h - py - 0.5) * 0.00583715) % 1)) % 1
    native = bool(mesh.faces) and mesh.faces[0][1] in ("native", "native_glass")
    if native:
        sums = np.zeros((h, w, 3))
        weights = np.zeros((h, w))
        reveal = np.ones((h, w))
        eye_depth = 12 + max(view(p, angle)[2] for pts, _, _ in mesh.faces for p in pts)
    for translucent in ((False, True) if native else (False,)):
        for pts, material, uv in mesh.faces:
            q = np.array([view(p, angle) for p in pts])
            q[:, :2] = (q[:, :2] - mid) * scale + [w / 2, h / 2]
            cross = np.cross(q[1] - q[0], q[2] - q[0])
            normal = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            if cross[2] <= 0 and not translucent:
                continue
            length = np.linalg.norm(normal)
            if length <= 1e-12:
                continue
            normal /= length
            if cross[2] < 0:
                normal = -normal
            light = 0.79 + 0.21 * max(0, normal @ [0.25, 0.33, 0.91])
            for j in range(1, len(q) - 1):
                a, b, c = q[[0, j, j + 1]]
                x0, y0 = np.maximum(
                    0, np.floor(np.minimum.reduce([a, b, c])[:2]).astype(int)
                )
                x1, y1 = np.minimum(
                    [w, h], np.ceil(np.maximum.reduce([a, b, c])[:2]).astype(int)
                )
                if x0 >= x1 or y0 >= y1:
                    continue
                yy, xx = np.mgrid[y0:y1, x0:x1]
                xx = xx + 0.5
                yy = yy + 0.5
                denom = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(denom) < 1e-9:
                    continue
                i0 = ((b[1] - c[1]) * (xx - c[0]) + (c[0] - b[0]) * (yy - c[1])) / denom
                i1 = ((c[1] - a[1]) * (xx - c[0]) + (a[0] - c[0]) * (yy - c[1])) / denom
                i2 = 1 - i0 - i1
                sub = depth[y0:y1, x0:x1]
                z = i0 * a[2] + i1 * b[2] + i2 * c[2]
                ok = (i0 >= 0) & (i1 >= 0) & (i2 >= 0) & (z > sub)
                if translucent:
                    edges = ((b, c), (c, a), (a, b)) if denom > 0 else ((c, b), (a, c), (b, a))
                    ok = z > sub
                    for bary, (start, end) in zip((i0, i1, i2), edges):
                        ok &= covers_edge(bary, start, end)
                if not ok.any():
                    continue
                uv0, uv1, uv2 = np.array(uv)[[0, j, j + 1]]
                coords = i0[:, :, None] * uv0 + i1[:, :, None] * uv1 + i2[:, :, None] * uv2
                tx, ty = np.moveaxis(
                    np.clip(
                        coords * [tex.width, tex.height],
                        [0, 0],
                        [tex.width - 1, tex.height - 1],
                    ).astype(int),
                    2,
                    0,
                )
                colors = t[ty, tx]
                alpha = colors[:, :, 3] / 255.0
                if translucent:
                    ok &= (alpha >= 0.04) & (alpha < 0.85)
                    # Use a fixed orthographic eye distance for matched comparison lighting.
                    weight = alpha[ok] / np.sqrt(np.maximum(0.01, eye_depth - z[ok]))
                    sums[y0:y1, x0:x1][ok] += colors[ok, :3] * light * weight[:, None]
                    weights[y0:y1, x0:x1][ok] += weight
                    reveal[y0:y1, x0:x1][ok] *= 1 - alpha[ok]
                    continue
                if native:
                    ok &= alpha >= 0.85
                else:
                    ok &= (alpha >= 0.99) | ((alpha >= 0.01) & (alpha > noise[y0:y1, x0:x1]))
                im[y0:y1, x0:x1][ok] = (colors[ok, :3] * light).astype(np.uint8)
                sub[ok] = z[ok]
    if native:
        mask = weights > 0
        tint = sums[mask] / weights[mask, None]
        transmittance = reveal[mask, None]
        im[mask] = im[mask] * transmittance + tint * (1 - transmittance)
    return Image.fromarray(im)


def render_group(label, name, art, old, new, native_before=None, native_glass=False, native_after=None):
    ref = art[name][1]
    cur = scene(new, name)
    prev = scene(old, name)
    if prev is None and native_before is not None:
        prev = native_scene(native_before, *art[name], glass=native_glass)
    if cur is None and native_after is not None:
        cur = native_scene(native_after, *art[name], glass=native_glass)
    if cur is None:
        raise ValueError(f"Missing updated binding for {name}")
    cols = 9
    w, h = 204, 228
    row = Image.new("RGB", (w * cols, h + 47), bg)
    d = ImageDraw.Draw(row)
    d.rectangle((0, 0, row.width, 44), fill=(33, 38, 44))
    d.text((14, 8), label, font=font(20, True), fill="white")
    d.text((row.width - 12, 14), name, font=font(15), fill="#bdc8ce", anchor="rt")
    # The first source cell uses the same scale as the exported meshes.
    views = (0, 90, 180, 270)
    bounds = []
    for angle in views:
        points = [
            view(p, angle)[:2]
            for obj in (cur, prev)
            if obj
            for pts, _, _ in obj[0].faces
            for p in pts
        ]
        points = np.array(points)
        bounds.append((points.min(axis=0), points.max(axis=0)))
    scale = min(
        min((w - 20) / (hi - lo)[0], (h - 20) / (hi - lo)[1]) for lo, hi in bounds
    )
    # Low-alpha atlas bleed can be a full tile away from the object.
    visible = ref.getchannel("A").point(lambda a: 255 if a >= 24 else 0).getbbox()
    src = ref.crop(visible or ref.getbbox())
    factor = art[name][0][-2] / 128
    scale = min(scale, (w - 20) * factor / src.width, (h - 20) * factor / src.height)
    src = src.resize(
        tuple(max(1, round(x * scale / factor)) for x in src.size),
        Image.Resampling.NEAREST,
    )
    row.paste(src, ((w - src.width) // 2, 45 + (h - src.height) // 2), src)
    for group, obj in enumerate((prev, cur)):
        for j, angle in enumerate(views):
            x = (1 + group * 4 + j) * w
            if obj:
                row.paste(
                    raster(
                        obj, angle, scale, (bounds[j][0] + bounds[j][1]) * 0.5, (w, h)
                    ),
                    (x, 45),
                )
            elif j == 1:
                d.text(
                    (x + w, 45 + h // 2),
                    "No prior 3D binding",
                    font=font(18),
                    anchor="mm",
                    fill="#b1bdc3",
                )
    for x in (w, 5 * w):
        d.line((x, 45, x, h + 45), fill="#67747a", width=2)
    return row


def sheet(rows, path, title):
    out = Image.new(
        "RGB", (rows[0].width, 130 + len(rows) * rows[0].height), (27, 32, 37)
    )
    d = ImageDraw.Draw(out)
    d.text((14, 12), title, font=font(34, True), fill="white")
    d.text((14, 59), "Isometric source", font=font(18), fill="#d7e4df")
    for j, label in enumerate(["Before", "After"]):
        x = 204 * (1 + j * 4)
        d.text((x + 12, 58), label, font=font(24, True), fill="#d7e4df")
        for k, title in enumerate(
            ("Source angle", "Quarter turn", "Reverse", "Opposite side")
        ):
            d.text((x + 12 + 204 * k, 96), title, font=font(17), fill="#d1d9df")
    for j, r in enumerate(rows):
        out.paste(r, (0, 130 + j * r.height))
    out.save(path)


def batch(args):
    recipe = json.loads(args.batch.read_text())
    designs = recipe["designs"]
    if not designs or not all(
        isinstance(ids, list) and ids for ids in designs.values()
    ):
        raise ValueError("Each design needs at least one sprite ID")
    wanted = [name for names in designs.values() for name in names]
    if len(set(wanted)) != len(wanted):
        raise ValueError("Duplicate sprite in batch")
    fallbacks = recipe.get("native_fallbacks", {})
    if not set(fallbacks).issubset(wanted) or any(v not in ("solid", "glass") for v in fallbacks.values()):
        raise ValueError("Native fallbacks must identify a batch sprite and its solid or glass pass")
    native = {}
    if fallbacks:
        if not args.native_geometry:
            raise ValueError("Native fallback comparisons require --native-geometry")
        export = json.loads(args.native_geometry.read_text())
        if export["errors"]:
            raise ValueError("Native geometry export reported errors")
        native = {name: export["meshes"][name] for name in fallbacks}
    art = texturepack(args.art, set(wanted))
    missing = set(wanted) - art.keys()
    if missing:
        raise ValueError(f"Missing source sprites: {sorted(missing)}")
    commit = subprocess.check_output(
        [
            "git",
            "-C",
            str(args.before),
            "rev-parse",
            "--verify",
            "--end-of-options",
            args.revision + "^{commit}",
        ],
        text=True,
    ).strip()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with subprocess.Popen(
            ["git", "-C", str(args.before), "archive", commit], stdout=subprocess.PIPE
        ) as proc:
            with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
                archive.extractall(root, filter="data")
            if proc.wait():
                raise ValueError("Could not export baseline")
        old = manifest(root)
        new = manifest(args.after)
        rows = []
        variants = []
        for label, names in designs.items():
            for index, name in enumerate(names):
                (variants if index else rows).append(
                    render_group(label, name, art, old, new,
                                 native_before=native.get(name), native_after=native.get(name),
                                 native_glass=fallbacks.get(name) == "glass")
                )
        sheet(rows, out / "designs.png", recipe["title"])
        if variants:
            sheet(variants, out / "variants.png", recipe["title"])
    print(f"{len(rows)} designs, {len(wanted)} sprites; baseline {commit}")
