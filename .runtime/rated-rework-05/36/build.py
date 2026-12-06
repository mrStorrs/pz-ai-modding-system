"""Rebuild the zhb7_39 mage standee and render its exported OBJ."""

from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
import math
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CATALOGUE = ROOT / ".runtime/all-model-family-review"
sys.path[:0] = [str(HERE / ".deps"), str(ROOT / ".tools/pz-model-packs"), str(CATALOGUE)]

import shapely
from model_geometry import Mesh
import previews
import source_fit

NAME = "zhb7_39"
PACK = "cjsWillowbrookBastion3DModels"
VALUES = (0, 0, 128, 198, 0, 28, 128, 256)
SOURCE_HASH = "ef781a9902054547b4c01b364486131b4938cea11818b9484f320b1f297a1d6a"
BACKGROUND = (43, 49, 55)
YAW = math.radians(-37)
AXIS = np.array((math.cos(YAW), math.sin(YAW)))
NORMAL = np.array((-AXIS[1], AXIS[0]))
BOARD_DEPTH = .032
REGIONS = {
    "print": (5, 5, 128, 198),
    "kraft": (143, 5, 106, 198),
    "flute": (5, 215, 133, 30),
    "brace": (150, 215, 95, 32),
}


def cutline(rgba):
    alpha = rgba[:, :, 3]
    mask = alpha >= 128
    # Join diagonal contacts before extrusion so each cut edge has two faces.
    for y in range(mask.shape[0] - 1):
        for x in range(mask.shape[1] - 1):
            a, b = mask[y, x:x+2]
            c, d = mask[y+1, x:x+2]
            if a == d and b == c and a != b:
                gaps = ((y, x+1), (y+1, x)) if a else ((y, x), (y+1, x+1))
                mask[max(gaps, key=lambda p: alpha[p])] = True

    def runs(row):
        ends = np.flatnonzero(np.diff(row, prepend=False, append=False))
        return tuple(zip(ends[::2], ends[1::2]))

    stripes = []
    y = 0
    for spans, rows in groupby(map(runs, mask)):
        height = sum(1 for _ in rows)
        stripes.extend(shapely.box(left, y, right, y + height) for left, right in spans)
        y += height
    shape = shapely.simplify(shapely.union_all(stripes), .73, preserve_topology=True)
    assert shape.geom_type == "Polygon" and shape.is_valid
    triangles = shapely.get_parts(shapely.constrained_delaunay_triangles(shape))
    return [tuple(shapely.orient_polygons(t).exterior.coords[:-1]) for t in triangles]


class Atlas:
    def uv(self, material, u, v):
        x, y, width, height = REGIONS[material]
        return (x + u * width) / 256, 1 - (y + v * height) / 256


def texture(rgba):
    rng = np.random.default_rng(3639)
    atlas = Image.new("RGB", (256, 256), (108, 79, 51))

    def paste(material, rgb):
        x, y, _, _ = REGIONS[material]
        padded = np.pad(rgb, ((3, 3), (3, 3), (0, 0)), mode="edge")
        atlas.paste(Image.fromarray(padded), (x - 3, y - 3))

    print_rgb = rgba[:, :, :3].copy()
    ink = rgba[:, :, 3] >= 64
    # Extend the print past the cutline to avoid black fringe in texture filtering.
    for _ in range(4):
        padded = np.pad(ink, 1)
        rgb = np.pad(print_rgb, ((1, 1), (1, 1), (0, 0)), mode="edge")
        h, w = ink.shape
        for y, x in ((0, 1), (1, 0), (1, 2), (2, 1)):
            bleed = padded[y:y+h, x:x+w] & ~ink
            print_rgb[bleed] = rgb[y:y+h, x:x+w][bleed]
            ink |= bleed
    paste("print", np.clip(print_rgb * 1.10, 0, 255).astype(np.uint8))

    for material, color in (
        ("kraft", (153, 117, 77)),
        ("flute", (116, 85, 54)),
        ("brace", (120, 88, 56)),
    ):
        _, _, w, h = REGIONS[material]
        y, x = np.mgrid[:h, :w]
        grain = rng.normal(0, 2.8, (h, w)) + rng.normal(0, 1.1, (1, w))
        noise = Image.fromarray(rng.integers(0, 256, (h, w), dtype=np.uint8))
        wear = grain + (np.asarray(noise.filter(ImageFilter.GaussianBlur(3)), float) - 128) * .85
        wear -= 22 * np.exp(-((x / w - .48) / .22)**2 - ((y / h - .96) / .13)**2)
        wear -= 10 * np.exp(-((x / w - .68) / .26)**2 - ((y / h - .52) / .11)**2)
        if material == "flute":
            wear += 12 * np.cos(x * math.tau / 5) - 5 * np.cos(y * math.tau / h)
        paste(material, np.clip(np.array(color) + wear[:, :, None], 0, 255).astype(np.uint8))
    return atlas


def make_board(source):
    rgba = np.asarray(source)
    triangles = cutline(rgba)
    width, height = source.size

    def front_xy(x):
        horizontal = (VALUES[4] + x - 64) / 64
        return AXIS * horizontal / (AXIS[0] - AXIS[1])

    # The mesh is one vertical plane; the cutline is mapped in that plane only.
    floor_shift = min(
        224 + 32 * front_xy(x).sum() - VALUES[5] - y
        for tri in triangles for x, y in tri
    )
    anchor = -floor_shift / 64

    def point(p, depth=0):
        x, y = p
        front = front_xy(x) + anchor
        z = (224 + 32 * front.sum() - VALUES[5] - y) / source_fit.K
        return (*(front - NORMAL * depth), max(0., z))

    mesh = Mesh()
    edges = Counter()
    for tri in triangles:
        edges.update(zip(tri, tri[1:] + tri[:1]))
        uv = [(x / width, y / height) for x, y in tri]
        mesh.face([point(p) for p in tri], "print", uv)
        mesh.face([point(p, BOARD_DEPTH) for p in reversed(tri)], "kraft",
                  [(1 - u, v) for u, v in reversed(uv)])
    for a, b in edges:
        if (b, a) in edges:
            continue
        start = ((a[0] * 17 + a[1] * 11) % 105) / REGIONS["flute"][2]
        end = start + min(math.dist(a, b), 25) / REGIONS["flute"][2]
        mesh.face([point(b), point(a), point(a, BOARD_DEPTH), point(b, BOARD_DEPTH)],
                  "flute", [(end, .18), (start, .18), (start, .82), (end, .82)])

    # A narrow kraft easel meets the back of the robe and bears on the floor.
    center = np.array(point((42.5, height - 1), BOARD_DEPTH)[:2])
    brace = []
    for lateral in (-.031, .031):
        hinge = center + AXIS * lateral + NORMAL * .003
        heel = hinge - NORMAL * .165
        brace.extend(((*hinge, 0.), (*heel, 0.), (*hinge, .58)))
    a, b, c, d, e, f = brace
    for face in ((a, b, c), (f, e, d), (a, d, e, b), (b, e, f, c), (c, f, d, a)):
        mesh.face(face, "brace")
    return mesh, texture(rgba)


def strip(obj, source, angle, scale, factor, size):
    w, h = size
    tex = previews.texture(previews.atlas(obj))
    views = np.full((4, h, w, 3), BACKGROUND, np.uint8)
    limit = min((w - 18) * factor / source.width, (h - 18) * factor / source.height) * scale
    zoom = previews.native(os.fsencode(obj), angle, tex.ctypes.data, tex.shape[1],
                           tex.shape[0], views.ctypes.data, w, h, limit)
    assert zoom > 0 and all(np.any(view != BACKGROUND) for view in views)
    output = Image.new("RGB", (5 * w, h), BACKGROUND)
    ref = source.resize(tuple(round(n * zoom / scale / factor) for n in source.size),
                        Image.Resampling.NEAREST)
    output.paste(ref, ((w - ref.width) // 2, (h - ref.height) // 2), ref)
    for i, view in enumerate(views, 1):
        output.paste(Image.fromarray(view), (i * w, 0))
    return output


def main():
    os.chdir(ROOT)
    job, = (j for j in json.loads((CATALOGUE / "jobs.json").read_text()) if j[-2:] == [PACK, NAME])
    previous, angle, scale, ref, factor, _, _ = job
    source = Image.open(ref).convert("RGBA")
    assert sha256(source.tobytes()).hexdigest() == SOURCE_HASH
    mesh, atlas = make_board(source)
    assets = HERE / "assets"
    assets.mkdir(exist_ok=True)
    obj = assets / f"{NAME}.obj"
    mesh.write(obj, Atlas())
    atlas.save(assets / "cardboard.png")
    (assets / "placeables.mtl").write_text("newmtl atlas\nKd 1 1 1\nmap_Kd cardboard.png\n")
    (assets / "package.properties").write_text(
        "id=family36\nname=Family 36 review model\nformat=1\n"
        f"model.{NAME}={NAME}.obj\nbind.{NAME}={NAME},{angle:g},0,0,0,{scale:g}\n"
    )

    (HERE / "new").mkdir(exist_ok=True)
    strip(obj, source, angle, scale, factor, (180, 200)).save(
        HERE / "new" / f"{NAME}.webp", lossless=True
    )
    w, h = 288, 335
    sheet = Image.new("RGB", (5 * w, 2 * (h + 23)), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    for row, (caption, path) in enumerate((("Current OBJ", Path(previous)), ("Rebuilt OBJ", obj))):
        top = row * (h + 23)
        draw.text((8, top + 5), "Original sprite", fill="white")
        for i in range(4):
            draw.text(((i + 1) * w + 8, top + 5), f"{caption} / {angle + i * 90:g}°", fill="white")
        sheet.paste(strip(path, source, angle, scale, factor, (w, h)), (0, top + 23))
    sheet.save(HERE / "comparison.png")

    exported = source_fit.pack_meshes(assets)[NAME]
    projected = [source_fit.project(p, VALUES) for points, _ in exported.faces for p in points]
    bounds = np.array(projected)
    # Any extension outside the native canvas must stay short of the next pixel center.
    assert np.all(bounds.min(axis=0) > -.5)
    assert np.all(bounds.max(axis=0) < np.array(VALUES[6:8]) + .5)
    source_fit.overlay(exported, VALUES, source, HERE / "source-fit.png")
    fit = source_fit.score(exported, VALUES, source)
    print(mesh.triangles(), "triangles", fit)
    assert fit["fit"] >= source_fit.MIN_FIT


if __name__ == "__main__":
    main()
