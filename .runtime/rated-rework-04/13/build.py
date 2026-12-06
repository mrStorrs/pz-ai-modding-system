"""Build and preview the family 13 boiler-room ladder from the workspace root."""

import argparse
from dataclasses import asdict, dataclass
import json
import math
import os
from pathlib import Path
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent.parent / "all-model-family-review"
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / ".tools/pz-model-packs"), str(REVIEW)]
import previews
import source_fit
from match_semantics import load_art
from model_geometry import Mesh

SPRITE = "shisan_rpd5_30"
PACK = "cjsRaccoonCity3DModels"


@dataclass
class Dimensions:
    yaw: float = 46.0
    across: float = 0.21
    setback: float = 0.050
    lean: float = 0.466
    height: float = 1.78
    spacing: float = 0.35
    stile_width: float = 0.041
    stile_depth: float = 0.073
    cap_height: float = 0.125
    cap_depth: float = 0.094


def geometry(d):
    mesh = Mesh()
    shells = {}
    c, s = math.cos(math.radians(d.yaw)), math.sin(math.radians(d.yaw))

    def world(u, v, z):
        u += d.across
        v += d.setback + z * d.lean / d.height
        return (u * c - v * s, u * s + v * c, z)

    def solid(name, center, width, depth, z0, z1, finish, end_finish, outer=None, inner=None, bevel=0):
        u = width / 2
        v = depth / 2
        if bevel:
            profile = [(-u + bevel, -v), (u - bevel, -v), (u, -v + bevel),
                       (u, v - bevel), (u - bevel, v), (-u + bevel, v),
                       (-u, v - bevel), (-u, -v + bevel)]
        else:
            profile = [(-u, -v), (u, -v), (u, v), (-u, v)]
        first_face = len(mesh.faces)
        lower, upper = [[world(center + x, y, z) for x, y in profile] for z in (z0, z1)]
        cap_uv = [(0.5 + x / width, 0.5 + y / depth) for x, y in profile]
        mesh.face(lower[::-1], end_finish, cap_uv[::-1])
        mesh.face(upper, end_finish, cap_uv)
        for i, (x, y) in enumerate(profile):
            j = (i + 1) % len(profile)
            material = finish
            if outer and x == profile[j][0] == u:
                material = outer
            elif inner and x == profile[j][0] == -u:
                material = inner
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material,
                      [(0, 1), (1, 1), (1, 0), (0, 0)])
        shells[name] = (first_face, len(mesh.faces))

    half = d.spacing / 2
    top = d.height - 0.012
    for sign, side in ((-1, "far"), (1, "near")):
        u = sign * half
        solid(side + "_stile", u, d.stile_width, d.stile_depth, 0.014, top,
              "timber", "endgrain",
              outer="near_edge" if sign == 1 else "inner_timber",
              inner="inner_timber" if sign == 1 else "timber")
        solid(side + "_shoe", u, d.stile_width + 0.004, d.stile_depth + 0.004, 0, 0.095,
              "shoe", "shoe", bevel=0.006)
    for i in range(7):
        z = 0.20 + i * 0.208
        solid(f"rung_{i + 1}", 0, d.spacing - d.stile_width + 0.010, 0.054,
              z, z + 0.037, "rung", "tread")
    solid("green_top", 0, d.spacing + d.stile_width + 0.012, d.cap_depth,
          d.height - d.cap_height, d.height, "green_side", "green_top", bevel=0.008)
    return mesh, shells


def finishes(source):
    rng = random.Random(111)
    rgba = source.convert("RGBA")

    def sampled(box, predicate):
        colors = [p[:3] for p in rgba.crop(box).getdata() if p[3] >= 200 and predicate(*p[:3])]
        return tuple(round(float(np.median(ch))) for ch in zip(*colors))

    wood = sampled((12, 40, 43, 114), lambda r, g, b: 55 < r < 170 and 0 <= r - b < 40)
    green = sampled((1, 5, 12, 22), lambda r, g, b: g > r + 24 and b > r + 20)
    blue = sampled((12, 46, 21, 57), lambda r, g, b: b > r + 13)
    blue = tuple(min(255, c + boost) for c, boost in zip(blue, (8, 15, 23)))
    dirt = sampled((38, 128, 49, 151), lambda r, g, b: r > b + 8)

    def finish(size, rgb, *, streak=0, lower_dirt=0, top_dirt=0, marked=False):
        width, height = size
        image = Image.new("RGBA", size)
        grain = [rng.uniform(-streak, streak) for _ in range(width)]
        knots = [(rng.random(), rng.random(), rng.uniform(-22, 10)) for _ in range(12)]
        for y in range(height):
            v = y / (height - 1)
            for x in range(width):
                u = x / (width - 1)
                age = (lower_dirt * v**6 + top_dirt * (1 - v)**7)
                rub = 5 * (1 - min(u, 1 - u) * 2)**3
                base = rgb
                if marked:
                    scrape = math.exp(-((u - 0.37 - 0.045 * math.sin(v * 34)) / 0.18)**2)
                    rub += 46 * scrape * math.exp(-((v - 0.60) / 0.17)**4)
                    if 0.17 < u < 0.76 and 0.25 < v < 0.33:
                        mixed = 0.92 if 0.25 < u < 0.69 and 0.26 < v < 0.32 else 0.39
                        base = tuple((1 - mixed) * a + mixed * b for a, b in zip(rgb, blue))
                mottle = sum(amount * math.exp(-((u - ku) / 0.23)**2 - ((v - kv) / 0.032)**2)
                             for ku, kv, amount in knots)
                shade = grain[x] * (0.7 + 0.3 * math.sin(31 * v + x)) + mottle + rng.uniform(-8, 8)
                image.putpixel((x, y), tuple(
                    max(0, min(255, round(c + shade + rub - age))) for c in base
                ) + (255,))
        return image

    return {
        "timber": finish((12, 112), wood, streak=10, lower_dirt=37, top_dirt=16),
        "near_edge": finish((14, 112), wood, streak=8, lower_dirt=37, top_dirt=25, marked=True),
        "inner_timber": finish((12, 112), tuple(c - 18 for c in wood),
                               streak=13, lower_dirt=29, top_dirt=18),
        "endgrain": finish((10, 10), wood, streak=4),
        "rung": finish((12, 12), wood, streak=7),
        "tread": finish((14, 12), tuple(c + 9 for c in wood), streak=9),
        "shoe": finish((12, 16), dirt, streak=4, lower_dirt=10),
        "green_side": finish((16, 18), green, streak=5, lower_dirt=17),
        "green_top": finish((18, 16), green, streak=4, top_dirt=9),
    }


class LadderAtlas:
    def __init__(self, finishes):
        self.image = Image.new("RGBA", (128, 128), (106, 99, 83, 255))
        self.rects = {}
        slots = [(6, 8), (31, 8), (55, 8), (79, 8), (79, 32),
                 (79, 58), (79, 84), (104, 8), (104, 38)]
        for (key, image), (x, y) in zip(finishes.items(), slots, strict=True):
            w, h = image.size
            # Extend each tile past its UV edges for filtered sampling.
            ys = np.clip(np.arange(-4, h + 4), 0, h - 1)
            xs = np.clip(np.arange(-4, w + 4), 0, w - 1)
            self.image.paste(Image.fromarray(np.asarray(image)[ys[:, None], xs]), (x - 4, y - 4))
            self.rects[key] = x, y, w, h

    def uv(self, key, u, v):
        x, y, w, h = self.rects[key]
        return ((x + 0.5 + u * (w - 1)) / 128, 1 - (y + 0.5 + v * (h - 1)) / 128)


def preview(obj, job, destination, cell_width=180, cell_height=200):
    _, angle, scale, ref, factor, _, _ = job
    texture = previews.texture(previews.atlas(obj))
    w, h = cell_width, cell_height
    source = Image.open(ROOT / ref).convert("RGBA")
    limit = min((w - 18) * factor / source.width, (h - 18) * factor / source.height) * scale
    frames = np.empty((4, h, w, 3), np.uint8)
    frames[:] = (43, 49, 55)
    zoom = previews.native(os.fsencode(obj), angle, texture.ctypes.data,
                           texture.shape[1], texture.shape[0], frames.ctypes.data, w, h, limit)
    if zoom <= 0:
        raise ValueError(f"Native preview failed for {obj}: {zoom}")
    out = Image.new("RGB", (5 * w, h), (43, 49, 55))
    source = source.resize(tuple(round(dim * zoom / scale / factor) for dim in source.size),
                           Image.Resampling.NEAREST)
    out.paste(source, ((w - source.width) // 2, (h - source.height) // 2), source)
    for i, frame in enumerate(frames, 1):
        out.paste(Image.fromarray(frame), (i * w, 0))
    out.save(destination, format="WEBP", quality=92, method=4)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fit", action="store_true", help="Refit the silhouette from the saved dimensions")
    args = parser.parse_args()
    report = json.loads((HERE.parent.parent / "model-map-audit/audit.json").read_text())
    values, source = load_art(report, "RaccoonCityB42", {SPRITE})[SPRITE]
    dimensions_file = HERE / "dimensions.json"
    d = Dimensions(**json.loads(dimensions_file.read_text())) if dimensions_file.exists() else Dimensions()
    if args.fit:
        base = asdict(d)
        offsets = dict.fromkeys(base, 0.0)
        scales = dict.fromkeys(base, 0.01)
        scales["yaw"] = 1.0
        bounds = [(34, 56), (0.02, 0.29), (-0.05, 0.10), (0.38, 0.55),
                  (1.60, 1.92), (0.27, 0.46), (0.032, 0.062), (0.050, 0.117),
                  (0.050, 0.25), (0.075, 0.140)]
        source_mask = source_fit.source_silhouette(values, source)
        colors = source_fit.source_canvas(values, source)
        green_source = (colors[..., 1] - colors[..., 0] > 24) & source_mask

        def candidate():
            return {key: base[key] + offset * scales[key] for key, offset in offsets.items()}

        def objective():
            params = candidate()
            if any(not lo <= value <= hi for value, (lo, hi) in zip(params.values(), bounds, strict=True)):
                return -1
            mesh, _ = geometry(Dimensions(**params))
            silhouette, labels = source_fit.render(mesh, values, lambda name: int(name.startswith("green")))
            return (source_fit.tolerant_fit(silhouette, source_mask)
                    + 0.20 * source_fit.iou(silhouette, source_mask)
                    + 0.12 * source_fit.iou(labels == 1, green_source))

        source_fit.fit(objective, offsets, list(offsets), step=2, rounds=6)
        d = Dimensions(**candidate())
    dimensions_file.write_text(json.dumps(asdict(d), indent=2) + "\n")
    mesh, shells = geometry(d)
    assets = HERE / "assets"
    assets.mkdir(exist_ok=True)
    atlas = LadderAtlas(finishes(source))
    obj = assets / (SPRITE + ".obj")
    mesh.write(obj, atlas)
    atlas.image.save(assets / "ladder.png")
    (assets / "placeables.mtl").write_text("newmtl atlas\nKd 1 1 1\nmap_Kd ladder.png\n")
    (assets / "package.properties").write_text(
        "id=family-13-ladder-review\nname=Family 13 ladder review\nformat=1\n"
        f"model.{SPRITE}={obj.name}\nbind.{SPRITE}={SPRITE},0,0,0,0,1\n")
    (HERE / "shells.json").write_text(json.dumps(shells, indent=2) + "\n")
    exports = HERE / "new"
    exports.mkdir(exist_ok=True)
    job = next(row for row in json.loads((REVIEW / "jobs.json").read_text()) if row[-2:] == [PACK, SPRITE])
    fitted = source_fit.ObjMesh(obj)
    baseline = source_fit.ObjMesh(ROOT / job[0])
    print("previous\t", source_fit.score(baseline, values, source))
    print("exported\t", source_fit.score(fitted, values, source))
    source_fit.overlay(fitted, values, source, HERE / "fit.png")
    preview(obj, job, exports / (SPRITE + ".webp"))
    close = preview(obj, job, HERE / "detail.webp", 360, 400)
    before = Image.open(REVIEW / "images" / PACK / (SPRITE + ".webp"))
    before = before.resize((1800, 400), Image.Resampling.NEAREST)
    sheet = Image.new("RGB", (1800, 852), (43, 49, 55))
    sheet.paste(before, (0, 26))
    sheet.paste(close, (0, 452))
    draw = ImageDraw.Draw(sheet)
    for y, row in ((7, "Current"), (433, "Rebuilt")):
        for i, label in enumerate(("Source", "0 degrees", "90 degrees", "180 degrees", "270 degrees")):
            draw.text((i * 360 + 12, y), f"{row} / {label}", fill="white")
    sheet.save(HERE / "comparison.webp", quality=94)


if __name__ == "__main__":
    main()
