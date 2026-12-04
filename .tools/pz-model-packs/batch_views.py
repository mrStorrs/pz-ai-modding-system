"""Render the source tile and four matched views from two exported Viewpoint packs."""

import json
import math
from pathlib import Path
import subprocess
import tarfile
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont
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


def view(p, angle):
    a = math.radians(angle)
    x, y, z = p
    x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    return np.array([64 * (x - y), 32 * (x + y) - sf.K * z, x + y + sf.VIEW_Z * z])


def raster(obj, angle, scale, mid, size):
    mesh, tex = obj
    t = np.asarray(tex)
    w, h = size
    im = np.empty((h, w, 3), dtype=np.uint8)
    im[:] = bg
    depth = np.full((h, w), -1e20)
    for pts, _, uv in mesh.faces:
        q = np.array([view(p, angle) for p in pts])
        q[:, :2] = (q[:, :2] - mid) * scale + [w / 2, h / 2]
        cross = np.cross(q[1] - q[0], q[2] - q[0])
        normal = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
        if cross[2] <= 0:
            continue
        normal /= np.linalg.norm(normal)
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
            ok &= colors[:, :, 3] >= 128
            im[y0:y1, x0:x1][ok] = (colors[ok, :3] * light).astype(np.uint8)
            sub[ok] = z[ok]
    return Image.fromarray(im)


def render_group(label, name, art, old, new):
    ref = art[name][1]
    cur = scene(new, name)
    prev = scene(old, name)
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
                    render_group(label, name, art, old, new)
                )
        sheet(rows, out / "designs.png", recipe["title"])
        if variants:
            sheet(variants, out / "variants.png", recipe["title"])
    print(f"{len(rows)} designs, {len(wanted)} sprites; baseline {commit}")
