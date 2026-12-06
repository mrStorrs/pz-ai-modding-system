"""Build the four source-printed Cammy boards and their shared pedestal stool."""

import ctypes
import json
import math
import os
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / ".tools/pz-model-packs"
BASELINE = ROOT / ".runtime/all-model-family-review"
PACK = "cjsRaccoonCity3DModels"
sys.path.insert(0, str(TOOLS))

from cathaya_emoji_panic import simplify_closed
from model_geometry import Mesh
from raccoon_juke_box import area, triangulate
from raccoon_kfc_k import components
from source_fit import K, ObjMesh, overlay, score

TURN = {"S": 0, "E": 270, "N": 180, "W": 90}
CENTER = (-0.012, 0.253)
BOARD_DEPTH = 0.013
BACKGROUND = (43, 49, 55)
STATES = {
    32: (67, ((5, 78), (16, 76), (23, 80), (44, 85), (50, 91),
              (49, 100), (57, 103), (56, 110), (54, 121), (44, 122),
              (38, 112), (33, 109), (25, 113), (21, 104), (13, 94), (4, 84))),
    33: (66, ((27, 83), (47, 77), (62, 78), (60, 86), (50, 96),
              (43, 112), (35, 113), (35, 101), (32, 107), (25, 116), (23, 122),
              (13, 122), (9, 115), (10, 106), (19, 101), (23, 95))),
    34: (69, ((54, 76), (66, 72), (68, 80), (62, 92), (54, 103),
              (48, 112), (48, 121), (43, 121), (35, 112), (38, 105),
              (45, 98), (50, 88))),
    35: (68, ((5, 74), (19, 76), (23, 84), (27, 93), (31, 101), (39, 112),
              (36, 116), (29, 124), (23, 124), (23, 114), (21, 106),
              (15, 96), (9, 86), (4, 81))),
}
HIDDEN_SHOES = {
    34: ((24, 77), (28, 82), (28, 89), (30, 97), (26, 112), (20, 112),
         (13, 106), (15, 98), (20, 89)),
    35: ((48, 77), (53, 78), (53, 87), (57, 92), (61, 100), (60, 108),
         (53, 113), (48, 110), (46, 99), (47, 92)),
}
SEAT_SUPPORT = {
    34: ((45, 74), (56, 71), (56, 82), (53, 87), (48, 84)),
    35: ((15, 71), (22, 76), (22, 86), (16, 85), (10, 79)),
}


def polygon_mask(size, points):
    mask = Image.new("1", size)
    ImageDraw.Draw(mask).polygon(points, fill=1)
    return np.array(mask)


def print_mask(image, number):
    src = np.asarray(image).astype(int)
    r, g, b, a = src.transpose(2, 0, 1)
    yy, xx = np.mgrid[:image.height, :image.width]
    opaque = a >= 108
    start, boot = STATES[number]
    skin_and_braid = (r > g + 8) & (r > b + 14)
    palette_boot = (r > b - 2) & (r < 74) & (g < 68)
    feet = polygon_mask(image.size, boot) & palette_boot
    join = np.zeros(opaque.shape, bool)
    if number in HIDDEN_SHOES:
        hidden = polygon_mask(image.size, HIDDEN_SHOES[number])
        feet |= hidden & palette_boot & (yy >= 89)
        join = (hidden | polygon_mask(image.size, SEAT_SUPPORT[number])) & (yy <= 93)
    braid_band = yy < {32: 96, 33: 96, 34: 87, 35: 88}[number]
    if number == 34:
        braid_band &= (xx <= 11) | (xx >= 15)
    if number == 35:
        braid_band &= (xx >= 42) | (yy <= 78)
    visible = opaque & ((yy < start) | (skin_and_braid & braid_band) | feet)
    eligible = visible | join
    region = components(set(zip(*np.nonzero(eligible)[::-1])))[0]
    mask = np.zeros_like(eligible)
    for x, y in region:
        mask[y, x] = True
    filled = Image.fromarray(mask).convert("L").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    small_gaps = np.asarray(filled) > 0
    bounded_gaps = [g for g in components(set(zip(*np.nonzero(~mask)[::-1])))
                    if len(g) < 16 and not any(x in (0, image.width - 1) or y in (0, image.height - 1) for x, y in g)]
    for gap in bounded_gaps:
        for x, y in gap:
            region.add((x, y))
            mask[y, x] = True
    cleaned = np.array(image)
    cleaned[~(visible | (mask & small_gaps & opaque & ~join))] = (29, 23, 20, 255)
    # Edge texels sample the nearest print color rather than the fixture paint.
    for y, x in zip(*np.nonzero(~mask)):
        neighbors = [
            (dx * dx + dy * dy, y + dy, x + dx)
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
            if 0 <= y + dy < image.height
            and 0 <= x + dx < image.width
            and mask[y + dy, x + dx]
        ]
        if neighbors:
            _, iy, ix = min(neighbors)
            cleaned[y, x] = cleaned[iy, ix]
    cleaned[:, :, :3] = np.minimum(255, np.rint(cleaned[:, :, :3] * 1.10))
    cleaned[:, :, 3] = 255
    return region, Image.fromarray(cleaned)


def outline(region):
    edges = defaultdict(set)
    for x, y in region:
        for neighbor, a, b in [
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ]:
            if neighbor not in region:
                edges[a].add(b)
    loops = []
    while edges:
        start = current = min(edges)
        previous = (start[0] - 1, start[1])
        ring = []
        while True:
            ring.append(current)
            ax, ay = current[0] - previous[0], current[1] - previous[1]

            def rank(point):
                bx, by = point[0] - current[0], point[1] - current[1]
                return (-(ax * by - ay * bx), -(ax * bx + ay * by), point)

            following = min(edges[current], key=rank)
            edges[current].remove(following)
            if not edges[current]:
                del edges[current]
            previous, current = current, following
            if current == start:
                break
        if abs(area(ring)) >= 3:
            loops.append(simplify_closed(ring, tolerance=0.77))
    outside, *holes = sorted(loops, key=area, reverse=True)
    assert all(area(ring) < 0 for ring in holes)
    return outside, holes


def rotate(point, turn):
    x, y, z = point
    return {0: (x, y, z), 90: (-y, x, z), 180: (-x, -y, z), 270: (y, -x, z)}[turn]


def board(mesh, number, values, image, turn):
    cx, cy, _ = rotate((*CENTER, 0), turn)
    # Print projection is fit to one vertical plane through the stool, facing the reference.
    nx, ny = ((0.37, 0.929) if turn in (0, 180) else (0.929, 0.37))
    seat_offset = .220 if number < 34 else .102
    anchor_x, anchor_y = cx + nx * seat_offset, cy + ny * seat_offset
    pixels, print_image = print_mask(image, number)
    outer, holes = outline(pixels)
    poly, triangles = triangulate(outer, holes)

    def point(pixel, back=0):
        u, v = pixel
        d = (u + values[4] - 64) / 64
        offset = (d - anchor_x + anchor_y) / (nx + ny)
        x = anchor_x + ny * offset
        y = anchor_y - nx * offset
        z = (224 + 32 * (x + y) - values[5] - v) / K
        return (x - back * nx, y - back * ny, z)

    w, h = image.size
    for tri in triangles:
        px = [poly[i] for i in tri]
        mesh.face([point(p) for p in px], f"print{number}", [(u / w, v / h) for u, v in px])
        mesh.face([point(p, BOARD_DEPTH) for p in px[::-1]], "kraft", [
            (u / w, v / h) for u, v in px[::-1]
        ])
    for ring in [outer, *holes]:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            mesh.face([point(b), point(a), point(a, BOARD_DEPTH), point(b, BOARD_DEPTH)],
                      "edge", [(0, 0), (1, 0), (1, 1), (0, 1)])
    if number < 34:
        # The seat rim carries a clip where the front print projects beyond the cushion.
        def clip_point(tangent, depth, z):
            return (cx + ny * tangent + nx * depth, cy - nx * tangent + ny * depth, z)

        clip = Mesh()
        clip.box(-.035, .035, .172, .212, .797, .834, "underside")
        for points, material, uv in clip.faces:
            mesh.face([clip_point(*p) for p in points], material, uv)
    return print_image, len(holes)


def profile(mesh, rows, sides=24):
    cx, cy = CENTER
    rings = [
        [
            (cx + radius * math.cos(i * math.tau / sides),
             cy + radius * math.sin(i * math.tau / sides), height)
            for i in range(sides)
        ]
        for height, radius, _ in rows
    ]
    mesh.face(rings[0][::-1], rows[0][2])
    mesh.face(rings[-1], rows[-1][2])
    for k, (lower, upper) in enumerate(zip(rings, rings[1:])):
        color = rows[k][2]
        for i in range(sides):
            j = (i + 1) % sides
            u0, u1 = i / sides, (i + 1) / sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], color,
                      [(u0, 1), (u1, 1), (u1, 0), (u0, 0)])


def stool(parameters):
    mesh = Mesh()
    base, seat_bottom, seat_rim, seat_height, pedal_radius, pedal_height = parameters
    profile(mesh, [
        (0.000, base * .92, "chrome_edge"),
        (0.018, base, "chrome"),
        (0.040, base * .98, "chrome"),
        (0.075, base * .78, "chrome"),
        (0.110, base * .44, "chrome_body"),
        (0.124, .056, "chrome_body"),
    ])
    profile(mesh, [(0.116, .042, "collar"), (.225, .042, "collar")], 12)
    profile(mesh, [(.217, .029, "grease"), (seat_bottom + .025, .029, "grease")], 12)
    profile(mesh, [
        (seat_bottom - .095, .040, "collar"),
        (seat_bottom - .035, .070, "underside"),
        (seat_bottom + .021, .093, "underside"),
    ], 12)
    profile(mesh, [
        (seat_bottom, seat_rim * .91, "underside"),
        (seat_bottom + .028, seat_rim, "rim"),
        (seat_bottom + .054, seat_rim, "rim"),
        (seat_bottom + .057, seat_rim * .99, "teal_piping"),
        (seat_bottom + .083, seat_rim, "teal"),
        (seat_height - .014, seat_rim * .91, "teal"),
        (seat_height, seat_rim * .76, "teal_top"),
    ])
    cx, cy = CENTER
    foot = (cx + pedal_radius, cy - pedal_radius, pedal_height)
    base_joint = (cx + .022, cy - .022, .155)
    elbow = (cx + .091, cy - .091, .169)
    mesh.segment(base_joint, elbow, .016, "chrome_body", 8)
    shaft_start = (elbow[0] - .010, elbow[1] + .010, elbow[2] - .002)
    mesh.segment(shaft_start, foot, .014, "pedal_rod", 8)
    mesh.segment((foot[0] - .081, foot[1] - .081, foot[2]),
                 (foot[0] + .081, foot[1] + .081, foot[2]),
                 .027, "chrome_edge", 10)
    return mesh


def source_crop(image, bounds):
    patch = np.asarray(image.crop(bounds).convert("RGB")).astype(float)
    median = np.median(patch, axis=(0, 1))
    patch = np.clip(median + np.clip(patch - median, -14, 14), 0, 255).astype(np.uint8)
    # Alternating hand-sized source strips keep the photographed wear without copying contours.
    tiles = [patch, patch[:, ::-1], np.roll(patch, 1, axis=0)]
    surface = np.concatenate(tiles, axis=1)
    return Image.fromarray(surface).resize((48, 16), Image.Resampling.BILINEAR).convert("RGBA")


def finishes(sources):
    crops = {
        "chrome": (35, (29, 137, 55, 145)),
        "chrome_edge": (34, (28, 140, 42, 146)),
        "chrome_body": (35, (30, 139, 45, 145)),
        "collar": (32, (36, 123, 42, 128)),
        "grease": (32, (37, 111, 41, 117)),
        "underside": (34, (31, 97, 35, 103)),
        "rim": (34, (25, 86, 39, 89)),
        "teal_piping": (34, (30, 82, 42, 84)),
        "teal": (34, (27, 80, 44, 83)),
        "teal_top": (34, (29, 81, 45, 83)),
        "pedal_rod": (34, (11, 119, 14, 122)),
    }
    images = {key: source_crop(sources[n], bounds) for key, (n, bounds) in crops.items()}
    for key in ("chrome", "chrome_body", "chrome_edge"):
        images[key] = images[key].convert("RGB").point(lambda x: min(255, round(x * 1.16))).convert("RGBA")
    rng = np.random.default_rng(280818)
    grain = rng.normal(0, 2.6, (64, 64))
    grain += rng.normal(0, 1.8, (64, 1))
    yy, xx = np.mgrid[:64, :64]
    wear = 16 * np.exp(-((xx - 24) ** 2 / 385 + (yy - 42) ** 2 / 210))
    scuff = (np.abs(yy - 42 - .05 * xx) < .55) & (xx > 19) & (xx < 43)
    kraft = np.clip(np.array([153, 119, 77]) + (grain - wear + 13 * scuff)[..., None], 0, 255)
    images["kraft"] = Image.fromarray(kraft.astype(np.uint8)).convert("RGBA")
    edge = np.tile(np.array([[115, 80, 46], [174, 134, 86], [124, 89, 48],
                             [156, 115, 68]], dtype=np.uint8), (2, 24, 1))
    images["edge"] = Image.fromarray(edge).convert("RGBA")
    return images


class Atlas:
    def __init__(self, finishes, number, print_image):
        self.image = Image.new("RGBA", (256, 256))
        self.positions = {}
        self.name = f"print{number}"
        positions = [(88 + 54 * (i % 3), 6 + 24 * (i // 3)) for i in range(11)]
        positions.extend(((88, 110), (160, 110), (8, 8)))
        materials = {**finishes, self.name: print_image}
        for (key, patch), (x, y) in zip(materials.items(), positions, strict=True):
            w, h = patch.size
            rect = (x, y, x + w, y + h)
            for left, top, right, bottom in self.positions.values():
                assert right + 4 <= x or rect[2] + 4 <= left or bottom + 4 <= y or rect[3] + 4 <= top
            assert rect[2] <= 256 and rect[3] <= 256
            self.image.paste(patch, (x, y))
            self.positions[key] = rect

    def uv(self, key, u, v):
        x, y, right, bottom = self.positions[key]
        w, h = right - x, bottom - y
        if key == self.name:
            u = min(w - .5, max(.5, u * w))
            v = min(h - .5, max(.5, v * h))
        else:
            u, v = .5 + u * (w - 1), .5 + v * (h - 1)
        return (x + u) / 256, 1 - (y + v) / 256


def views(path, angle, texture, w, h, limit):
    native = ctypes.CDLL(str(BASELINE / "render.so")).render
    native.argtypes = [ctypes.c_char_p, ctypes.c_double, ctypes.c_void_p,
                       ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                       ctypes.c_int, ctypes.c_int, ctypes.c_double]
    native.restype = ctypes.c_double
    pixels = np.ascontiguousarray(texture)
    rendered = np.empty((4, h, w, 3), np.uint8)
    rendered[:] = BACKGROUND
    zoom = native(os.fsencode(path), angle, pixels.ctypes.data, texture.width,
                  texture.height, rendered.ctypes.data, w, h, limit)
    assert zoom > 0, (path, zoom)
    assert all(np.any(frame != BACKGROUND) for frame in rendered)
    return zoom, [Image.fromarray(frame) for frame in rendered]


def strip(path, job, texture, ref):
    _, angle, scale, _, factor, _, _ = job
    width, height = 180, 200
    limit = min((width - 18) * factor / ref.width, (height - 18) * factor / ref.height) * scale
    zoom, rendered = views(path, angle, texture, width, height, limit)
    out = Image.new("RGB", (5 * width, height), BACKGROUND)
    ref = ref.resize(tuple(round(d * zoom / scale / factor) for d in ref.size), Image.Resampling.NEAREST)
    out.paste(ref, ((width - ref.width) // 2, (height - ref.height) // 2), ref)
    for i, frame in enumerate(rendered, 1):
        out.paste(frame, (i * width, 0))
    return out


def main():
    layout = json.loads((HERE / "source-layout.json").read_text())
    jobs = {j[-1]: j for j in json.loads((BASELINE / "jobs.json").read_text()) if j[-2] == PACK}
    sources = {int(name.rsplit("_", 1)[1]): Image.open(ROOT / jobs[name][3]).convert("RGBA")
               for name in layout}
    common = finishes(sources)
    for directory in ("assets", "new", "fit"):
        (HERE / directory).mkdir(exist_ok=True)
    manifest = ["id=family-28-review", "name=Family 28 review", "format=1"]
    comparisons = Image.new("RGB", (900, 4 * 444), BACKGROUND)
    alternate = Image.new("RGB", (1200, 4 * 324), BACKGROUND)
    metrics = {}
    for row, (name, meta) in enumerate(layout.items()):
        number = int(name.rsplit("_", 1)[1])
        source = sources[number]
        values, turn = meta["values"], TURN[meta["facing"]]
        mesh = stool((.236, .752, .220, .878, .205, .344)).transformed(turn)
        art, holes = board(mesh, number, values, source, turn)
        atlas = Atlas(common, number, art)
        path = HERE / "assets" / f"{name}.obj"
        mesh.write(path, atlas)
        path.write_text(path.read_text().replace("mtllib placeables.mtl", f"mtllib {name}.mtl", 1))
        (path.with_suffix(".mtl")).write_text(f"newmtl atlas\nKd 1 1 1\nmap_Kd {name}.png\n")
        atlas.image.save(path.with_suffix(".png"))
        manifest.extend((f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"))
        out = strip(path, jobs[name], atlas.image, source)
        out.save(HERE / "new" / f"{name}.webp", lossless=True)
        old = Image.open(BASELINE / "images" / PACK / f"{name}.webp")
        y = row * 444
        draw = ImageDraw.Draw(comparisons)
        draw.text((8, y + 4), f"{name} ({meta['facing']})  |  source / current +0, +90, +180, +270", fill="white")
        comparisons.paste(old, (0, y + 19))
        draw.text((8, y + 222), "Source / exported +0, +90, +180, +270", fill="white")
        comparisons.paste(out, (0, y + 239))
        y = row * 324
        edge_angle = math.degrees(math.atan2(.929, .37)) - 45
        if number in (32, 34):
            edge_angle = -edge_angle
        _, extra = views(path, jobs[name][1] + edge_angle, atlas.image, 300, 300, 1000)
        ImageDraw.Draw(alternate).text(
            (8, y + 4), f"{name}  |  true edges and face views from {edge_angle:+.1f}°", fill="white"
        )
        for i, im in enumerate(extra):
            alternate.paste(im, (i * 300, y + 20))
        exported = ObjMesh(path)
        overlay(exported, values, source, HERE / "fit" / f"{name}.png")
        metrics[name] = dict(score(exported, values, source), triangles=mesh.triangles(), holes=holes)
    comparisons.save(HERE / "review-sheet.png")
    alternate.save(HERE / "edge-sheet.png")
    (HERE / "assets" / "package.properties").write_text("\n".join(manifest) + "\n")
    (HERE / "fit" / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")


if __name__ == "__main__":
    main()
