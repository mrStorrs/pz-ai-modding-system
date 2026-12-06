"""Build and preview the Leon standee from the assigned Workshop sprite crop."""

from collections import Counter
import importlib.util
import json
from math import atan, cos, degrees, sin
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CATALOG = ROOT / ".runtime/all-model-family-review"
SPRITE = "shisan_resident_52"
PACK = "cjsRaccoonCity3DModels"
MODEL = HERE / "assets" / f"{SPRITE}.obj"
SOURCE = CATALOG / "refs" / PACK / f"{SPRITE}.png"
CROP_ORIGIN = (37, 100)
ATLAS = (256, 256)
BACK_X = 84
EDGE_X = 164
MARGIN = 4
THICKNESS = 0.012
LEFT_SOLE, RIGHT_SOLE = (5.0, 121.2), (33.4, 132.4)
GROUND_SLOPE = (RIGHT_SOLE[1] - LEFT_SOLE[1]) / (RIGHT_SOLE[0] - LEFT_SOLE[0])
BOARD_YAW = atan((2 * GROUND_SLOPE - 1) / (2 * GROUND_SLOPE + 1))

# Split at the elbow opening so both face polygons are simple.
UPPER = [
    (0.8, 30.5), (13.0, 30.5), (14.6, 28.9), (15.3, 30.5),
    (47.9, 30.5), (45.4, 25.1), (44.5, 22.5), (40.8, 18.3), (35.1, 15.8),
    (34.2, 14.8), (35.8, 11.1), (36.4, 7.7), (35.3, 4.5), (32.4, 1.7),
    (28.3, 0.8), (24.9, 2.5), (22.8, 5.6), (21.0, 8.7), (21.5, 15.8),
    (15.0, 17.1), (9.5, 21.2), (5.4, 25.9), (2.1, 28.4),
]
LOWER = [
    (0.8, 30.5), (0.4, 32.7), (2.0, 35.9), (7.1, 38.4), (12.5, 40.7),
    (16.8, 43.1), (17.6, 46.6), (16.0, 49.1), (13.2, 51.1), (10.0, 54.2),
    (9.0, 68.7), (11.3, 69.1), (12.7, 66.6), (13.6, 71.6), (12.9, 77.1),
    (11.1, 85.8), (11.8, 92.3), (11.1, 101.0), (10.2, 110.0), (6.1, 114.0),
    (3.0, 117.6), (3.2, 120.2), (5.0, 121.2), (8.2, 121.8), (11.2, 120.6),
    (14.8, 117.2), (19.0, 116.0), (20.7, 113.6), (19.6, 106.8),
    (21.9, 96.1), (23.2, 87.4), (26.0, 81.8), (27.0, 73.1), (28.1, 78.4),
    (28.2, 84.1), (30.3, 88.0), (30.7, 104.0), (29.7, 111.8),
    (31.3, 120.5), (32.2, 131.0), (33.4, 132.4), (36.6, 132.8),
    (39.4, 131.3), (39.4, 121.8), (41.3, 114.2), (41.1, 107.9),
    (42.4, 90.2), (40.8, 86.4), (43.2, 85.1), (45.8, 75.1), (46.0, 70.0),
    (44.4, 67.3), (43.9, 60.7), (44.6, 59.1), (46.9, 59.6), (49.5, 64.8),
    (53.9, 65.9), (55.6, 65.0), (55.7, 62.7), (67.2, 72.9), (68.6, 72.4),
    (65.5, 69.1), (56.0, 61.4), (56.2, 57.7), (54.3, 55.8), (51.0, 54.2),
    (50.6, 49.2), (47.5, 41.2), (48.0, 35.4), (47.9, 30.5),
    (15.3, 30.5), (15.8, 32.8), (13.0, 30.5),
]


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def triangle_indices(points):
    """Ear-clip a simple counterclockwise polygon without removing shared edges."""
    remaining = list(range(len(points)))
    area = sum(cross((0, 0), a, b) for a, b in zip(points, points[1:] + points[:1]))
    if area < 0:
        remaining.reverse()
    while len(remaining) > 3:
        for index, b in enumerate(remaining):
            a, c = remaining[index - 1], remaining[(index + 1) % len(remaining)]
            if cross(points[a], points[b], points[c]) <= 1e-8:
                continue
            if any(
                min(cross(points[i], points[j], points[k]) for i, j in ((a, b), (b, c), (c, a)))
                >= -1e-8
                for k in remaining if k not in (a, b, c)
            ):
                continue
            yield a, b, c
            del remaining[index]
            break
        else:
            raise ValueError("Cutout outline is self-intersecting or degenerate")
    if cross(*(points[i] for i in remaining)) <= 1e-8:
        raise ValueError("Degenerate final ear")
    yield tuple(remaining)


def atlas(source):
    """Bleed nearby opaque print pixels past the traced edge for texture filtering."""
    pixels = np.asarray(source.convert("RGBA"))
    width, height = source.size
    valid = np.argwhere(pixels[:, :, 3] >= 128)
    print_rgb = np.zeros((height, width, 3), dtype=np.uint8)
    for y, x in np.ndindex(height, width):
        sy, sx = (y, x) if pixels[y, x, 3] >= 128 else valid[
            np.argmin(np.sum((valid - (y, x)) ** 2, axis=1))
        ]
        print_rgb[y, x] = np.minimum(pixels[sy, sx, :3] * 1.10, 255).round()
    rng = np.random.default_rng(52)
    yy, xx = np.mgrid[:height, :width]
    fibres = rng.normal(0, 2.7, (height, width)) + rng.normal(0, 0.8, (height, 1))
    foot_dirt = 22 * np.clip((yy - 102) / 35, 0, 1)
    rubbed = 9 * np.exp(-((xx - 35) / 15) ** 2 - ((yy - 55) / 22) ** 2)
    stains = (
        9 * np.exp(-((xx - 20) / 8) ** 2 - ((yy - 104) / 21) ** 2)
        + 8 * np.exp(-((xx - 44) / 8) ** 2 - ((yy - 76) / 6) ** 2)
    )
    grain = fibres + rubbed - foot_dirt - stains
    back = np.clip(np.array((153, 126, 91)) + grain[:, :, None], 0, 255).astype(np.uint8)
    edge_x = np.arange(80)
    edge_y = np.arange(12)[:, None]
    layers = np.where(edge_y == 2, -22, np.where(edge_y == 9, 5, 0))
    flute = np.where(edge_x % 4 == 0, -12, 0)
    edge = np.clip(
        np.array((97, 75, 53)) + (layers + flute + rng.normal(0, 3, (12, 80)))[:, :, None],
        0, 255,
    ).astype(np.uint8)
    result = Image.new("RGBA", ATLAS, (117, 91, 61, 255))
    for image, x in ((print_rgb, MARGIN), (back, BACK_X), (edge, EDGE_X)):
        padded = np.pad(image, ((2, 2), (2, 2), (0, 0)), mode="edge")
        result.paste(Image.fromarray(padded), (x - 2, MARGIN - 2))
    return result


class Export:
    def __init__(self):
        self.vertices = {}
        self.uvs = {}
        self.triangles = []
        self.components = []

    @staticmethod
    def index(mapping, item):
        return mapping.setdefault(tuple(round(float(v), 8) for v in item), len(mapping) + 1)

    def triangle(self, points, uvs):
        self.triangles.append(tuple(
            (self.index(self.vertices, p), self.index(self.uvs, uv)) for p, uv in zip(points, uvs)
        ))

    def component(self, name):
        self.components.append((len(self.triangles), name))

    def write(self, path):
        rows = ["mtllib standee.mtl", "usemtl atlas"]
        rows.extend("v %.8f %.8f %.8f" % p for p in self.vertices)
        rows.extend("vt %.8f %.8f" % uv for uv in self.uvs)
        groups = dict(self.components)
        for i, triangle in enumerate(self.triangles):
            if i in groups:
                rows.append(f"g {groups[i]}")
            rows.append("f " + " ".join(f"{v}/{uv}" for v, uv in triangle))
        path.write_text("\n".join(rows) + "\n")


def uv(x, y):
    return x / ATLAS[0], 1 - y / ATLAS[1]


def project_to_board(x, y, depth=0):
    # The two boot soles constrain the ground line of the one planar print.
    right_xy = np.array((cos(BOARD_YAW), sin(BOARD_YAW)))
    normal = np.array((-right_xy[1], right_xy[0]))
    sx, sy = (LEFT_SOLE[i] + CROP_ORIGIN[i] for i in range(2))
    delta, total = (sx - 64) / 64, (sy - 224) / 32
    origin = np.array(((total + delta) / 2, (total - delta) / 2))
    xy = origin + (x - LEFT_SOLE[0]) / (64 * (right_xy[0] - right_xy[1])) * right_xy
    z = max(0.0, (LEFT_SOLE[1] + GROUND_SLOPE * (x - LEFT_SOLE[0]) - y) / 78.383666)
    return (*(xy + depth * normal), z)


def geometry():
    export = Export()
    export.component("printed_board")
    edges = Counter()
    for polygon in (UPPER, LOWER):
        for indices in triangle_indices(polygon):
            points = [polygon[i] for i in indices]
            for a, b in zip(points, points[1:] + points[:1]):
                edges[a, b] += 1
            for depth, atlas_x, order in ((0, MARGIN, points), (-THICKNESS, BACK_X, points[::-1])):
                export.triangle(
                    [project_to_board(x, y, depth) for x, y in order],
                    [uv(atlas_x + x, MARGIN + y) for x, y in order],
                )
    for (a, b), _count in edges.items():
        if edges[b, a]:
            continue
        af, bf = (project_to_board(*p) for p in (a, b))
        ar, br = (project_to_board(*p, -THICKNESS) for p in (a, b))
        length = min(76, max(2, round(np.linalg.norm(np.subtract(b, a)) * 3)))
        t0, t1, t2, t3 = (uv(x, y) for x, y in (
            (EDGE_X + 1, 5), (EDGE_X + length, 5),
            (EDGE_X + length, 15), (EDGE_X + 1, 15),
        ))
        export.triangle((bf, af, ar), (t1, t0, t3))
        export.triangle((bf, ar, br), (t1, t3, t2))

    for x, name in ((7.0, "left_folded_foot"), (35.5, "right_folded_foot")):
        export.component(name)
        # Thin heel wedges touch the rear skin, with the open stance left clear.
        xs = (x - 1.7, x + 1.7)
        section = ((-0.011, 0.0), (-0.064, 0.0), (-0.011, 0.076))
        points = [(*project_to_board(u, 150, d)[:2], z) for u in xs for d, z in section]
        faces = (
            (0, 1, 2), (3, 5, 4), (0, 4, 1), (0, 3, 4),
            (1, 5, 2), (1, 4, 5), (2, 3, 0), (2, 5, 3),
        )
        for face in faces:
            export.triangle([points[i] for i in face], (uv(175, 6), uv(199, 12), uv(183, 14)))
    return export


def four_views(renderer, obj, source, angle, scale, factor):
    art = renderer.texture(renderer.atlas(obj))
    width, height = 180, 200
    frames = np.full((4, height, width, 3), (43, 49, 55), np.uint8)
    limit = min((width - 18) * factor / source.width, (height - 18) * factor / source.height) * scale
    zoom = renderer.native(os.fsencode(obj), angle, art.ctypes.data, art.shape[1], art.shape[0],
                           frames.ctypes.data, width, height, limit)
    if zoom <= 0 or not all(np.any(frame != (43, 49, 55)) for frame in frames):
        raise ValueError(f"Could not render four visible views at {angle} degrees")
    strip = Image.new("RGB", (5 * width, height), (43, 49, 55))
    size = tuple(max(1, round(i * zoom / scale / factor)) for i in source.size)
    sample = source.resize(size, Image.Resampling.NEAREST)
    strip.paste(sample, ((width - size[0]) // 2, (height - size[1]) // 2), sample)
    for i, frame in enumerate(frames, 1):
        strip.paste(Image.fromarray(frame), (i * width, 0))
    return strip


def preview(source):
    os.chdir(ROOT)
    spec = importlib.util.spec_from_file_location("catalog_preview", CATALOG / "previews.py")
    renderer = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(renderer)
    (job,) = [j for j in json.loads((CATALOG / "jobs.json").read_text()) if j[-2:] == [PACK, SPRITE]]
    _, angle, scale, _, factor, _, _ = job
    new = HERE / "new" / f"{SPRITE}.webp"
    new.parent.mkdir(exist_ok=True)
    four_views(renderer, MODEL, source, angle, scale, factor).save(new, quality=89, method=0)
    rows = [
        ("Source and current model | catalogue angles 0, 90, 180, 270",
         Image.open(CATALOG / "images" / PACK / f"{SPRITE}.webp")),
        ("Source and exported OBJ | catalogue angles 0, 90, 180, 270", Image.open(new)),
        ("Source and exported OBJ | square-on face, edge, reverse, edge",
         four_views(renderer, MODEL, source, -45 - degrees(BOARD_YAW), scale, factor)),
    ]
    sheet = Image.new("RGB", (1800, 3 * 427), (43, 49, 55))
    labels = ImageDraw.Draw(sheet)
    for i, (title, strip) in enumerate(rows):
        y = i * 427
        labels.text((14, y + 7), title, fill="white")
        sheet.paste(strip.resize((1800, 400), Image.Resampling.NEAREST), (0, y + 25))
    sheet.save(HERE / "comparison.png")


def source_fit(source):
    sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
    from source_fit import ObjMesh, overlay, score

    values = (0, 0, *source.size, *CROP_ORIGIN, 128, 256)
    mesh = ObjMesh(MODEL)
    print("Source fit:", score(mesh, values, source))
    overlay(mesh, values, source, HERE / "source-fit.png", zoom=4)


def main():
    MODEL.parent.mkdir(exist_ok=True)
    source = Image.open(SOURCE).convert("RGBA")
    atlas(source).save(MODEL.parent / "standee.png")
    (MODEL.parent / "standee.mtl").write_text("newmtl atlas\nKd 1 1 1\nmap_Kd standee.png\n")
    (MODEL.parent / "package.properties").write_text(
        f"id=family49-review\nname=Family 49 Review\nformat=1\n"
        f"model.{SPRITE}={MODEL.name}\nbind.{SPRITE}={SPRITE},0,0,0,0,1\n"
    )
    geometry().write(MODEL)
    source_fit(source)
    preview(source)


if __name__ == "__main__":
    main()
