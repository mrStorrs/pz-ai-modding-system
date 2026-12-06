"""Build the two hanging cardboard props and render the exported meshes."""

import importlib.util
import json
import sys
from collections import defaultdict
from math import cos, hypot, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CATALOG = ROOT / ".runtime/all-model-family-review"
PACK = "cjsRaccoonCity3DModels"
ASSETS = HERE / "assets"
NEW = HERE / "new"
FACING = {
    "shisan_resident_14": ((37, 3), 65, (25.5, 72), (1, 0)),
    "shisan_resident_15": ((35, 3), 74, (32.5, 78), (0, -1)),
}
BOARD_THICKNESS = 0.026
ISO_Z = 78.383666
ATLAS_SIZE = (256, 256)
PAD = 6


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def ring_area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) / 2


def trace(mask):
    edges = defaultdict(set)
    for y, x in zip(*np.where(mask)):
        for delta, a, b in (
            ((0, -1), (x, y), (x + 1, y)),
            ((1, 0), (x + 1, y), (x + 1, y + 1)),
            ((0, 1), (x + 1, y + 1), (x, y + 1)),
            ((-1, 0), (x, y + 1), (x, y)),
        ):
            nx, ny = x + delta[0], y + delta[1]
            if not (0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and mask[ny, nx]):
                edges[a].add(b)
    rings = []
    while edges:
        start = min(edges)
        a, b = start, min(edges[start])
        ring = []
        while True:
            ring.append(a)
            edges[a].remove(b)
            if not edges[a]:
                del edges[a]
            if b == start:
                break
            dx, dy = b[0] - a[0], b[1] - a[1]
            b, a = next(
                p for tx, ty in ((-dy, dx), (dx, dy), (dy, -dx))
                if (p := (b[0] + tx, b[1] + ty)) in edges[b]
            ), b
        rings.append(ring)
    return sorted(rings, key=ring_area, reverse=True)


def simplify_line(points, tolerance):
    a, b = points[0], points[-1]
    distance = hypot(b[0] - a[0], b[1] - a[1])
    errors = [abs(cross(a, b, p)) / distance for p in points[1:-1]]
    if not errors or max(errors) <= tolerance:
        return [a, b]
    split = 1 + errors.index(max(errors))
    return simplify_line(points[:split + 1], tolerance)[:-1] + simplify_line(points[split:], tolerance)


def simplify_ring(ring):
    a = ring[0]
    split = max(range(1, len(ring)), key=lambda i: hypot(ring[i][0] - a[0], ring[i][1] - a[1]))
    p = simplify_line(ring[:split + 1], 0.78)
    q = simplify_line(ring[split:] + ring[:1], 0.78)
    outline = p[:-1] + q[:-1]
    return [
        b for a, b, c in zip(outline[-1:] + outline[:-1], outline, outline[1:] + outline[:1])
        if cross(a, b, c) != 0
    ]


def triangulate(outline):
    pending = list(range(len(outline)))
    while len(pending) > 3:
        for index, b in enumerate(pending):
            a, c = pending[index - 1], pending[(index + 1) % len(pending)]
            p, q, r = (outline[i] for i in (a, b, c))
            if cross(p, q, r) <= 0:
                continue
            if any(
                min(cross(p, q, outline[i]), cross(q, r, outline[i]), cross(r, p, outline[i])) >= 0
                for i in pending if i not in (a, b, c)
            ):
                continue
            yield a, b, c
            del pending[index]
            break
        else:
            raise ValueError("Could not triangulate cardboard outline")
    yield tuple(pending)


def analyze(sprite, neck_row, tie):
    rgba = np.array(sprite.convert("RGBA"))
    mask = rgba[:, :, 3] >= 112
    mask[:neck_row] = False
    tie_x, tie_y = tie
    # Keep the cord out of the printed silhouette above its mounting point.
    for y in range(neck_row, tie_y):
        mask[y, round(tie_x) - 1:round(tie_x) + 3] = False
    return rgba, mask, trace(mask)


def make_atlas(rgba, mask, top):
    height, width = rgba.shape[:2]
    yy, xx = np.indices((height - top + 2 * PAD, width + 2 * PAD))
    sx = np.clip(xx - PAD, 0, width - 1)
    sy = np.clip(yy + top - PAD, top, height - 1)
    front = rgba[sy, sx, :3].copy()
    missing = ~mask[sy, sx]
    seeds = np.argwhere(mask)
    for y, x in zip(*np.where(missing)):
        distance = (seeds[:, 0] - sy[y, x]) ** 2 + (seeds[:, 1] - sx[y, x]) ** 2
        seed_y, seed_x = seeds[distance.argmin()]
        front[y, x] = rgba[seed_y, seed_x, :3]

    rng = np.random.default_rng(124)
    damp = 24 * np.exp(-((xx - 26) / 19) ** 2 - ((yy - 134) / 34) ** 2)
    scuff = 10 * np.exp(-((xx - 46) / 15) ** 2 - ((yy - 53) / 32) ** 2)
    crease = 5 * np.exp(-((yy - 88 - 0.30 * xx) / 1.15) ** 2)
    pulp = rng.normal(0, 2.4, yy.shape) + rng.normal(0, 1.7, (1, xx.shape[1]))
    tone = pulp + scuff - damp - crease - 0.105 * yy
    back = np.clip(np.array([147, 112, 73]) + tone[:, :, None], 0, 255).astype(np.uint8)

    atlas = Image.new("RGB", ATLAS_SIZE, (85, 64, 42))
    atlas.paste(Image.fromarray(front), (0, 0))
    atlas.paste(Image.fromarray(back), (80, 0))
    edge_y, edge_x = np.indices((160, 34))
    layers = np.where(edge_x % 6 <= 1, -22, 9)
    print_edge = 50 * np.exp(-((edge_x - 5) / 9) ** 2)
    shade = layers - print_edge + 4 * np.sin(edge_y * 0.73) + rng.integers(-7, 8, edge_y.shape)
    edge = np.clip(np.array([139, 108, 70]) + shade[:, :, None], 0, 255).astype(np.uint8)
    atlas.paste(Image.fromarray(edge), (160, 0))

    rope_y, rope_x = np.indices((168, 48))
    ridges = 4 * np.cos(rope_y * 1.1 + rope_x * 0.85)
    highlight = 3 * np.sin(rope_x * tau / 24)
    shade = ridges + highlight + rng.integers(-2, 3, rope_y.shape)
    rope = np.clip(np.array([47, 36, 25]) + shade[:, :, None], 0, 255).astype(np.uint8)
    atlas.paste(Image.fromarray(rope), (201, 0))
    return atlas


class Obj:
    def __init__(self):
        self.points = []
        self.uvs = []
        self.faces = []

    def vertex(self, point):
        self.points.append(point)
        return len(self.points)

    def triangle(self, indices, texels):
        corners = []
        for index, (s, t) in zip(indices, texels):
            self.uvs.append((s / ATLAS_SIZE[0], 1 - t / ATLAS_SIZE[1]))
            corners.append(f"{index}/{len(self.uvs)}")
        self.faces.append("f " + " ".join(corners))

    def save(self, folder, name):
        with (folder / (name + ".obj")).open("w") as out:
            print(f"mtllib {name}.mtl", file=out)
            for x, y, z in self.points:
                print(f"v {x:.7f} {y:.7f} {z:.7f}", file=out)
            for u, v in self.uvs:
                print(f"vt {u:.7f} {v:.7f}", file=out)
            print("usemtl prop", *self.faces, sep="\n", file=out)
        (folder / (name + ".mtl")).write_text(
            f"newmtl prop\nKd 1 1 1\nmap_Kd {name}.png\n"
        )


def suspension(obj, axis, lo, hi):
    rows = ((lo - 0.036, 0.012), (lo, 0.021), (lo + 0.067, 0.009), (hi, 0.010))
    sides = 8
    rings = [
        [obj.vertex((axis[0] + radius * cos(i * tau / sides),
                     axis[1] + radius * sin(i * tau / sides), z)) for i in range(sides)]
        for z, radius in rows
    ]
    for row, (lower, upper) in enumerate(zip(rings, rings[1:])):
        y0, y1 = (157, 153, 144, 7)[row:row + 2]
        for i in range(sides):
            j = (i + 1) % sides
            s0, s1 = 211 + 3 * i, 214 + 3 * i
            obj.triangle((lower[i], lower[j], upper[i]), ((s0, y0), (s1, y0), (s0, y1)))
            obj.triangle((lower[j], upper[j], upper[i]), ((s1, y0), (s1, y1), (s0, y1)))
    for i in range(1, sides - 1):
        cap_uv = ((220, 80), (223, 83), (219, 83))
        obj.triangle((rings[0][0], rings[0][i + 1], rings[0][i]), cap_uv)
        obj.triangle((rings[-1][0], rings[-1][i], rings[-1][i + 1]), cap_uv)


def build(name, image):
    (offset_x, offset_y), top, tie, tangent = FACING[name]
    rgba, mask, rings = analyze(image, top, tie)
    if len(rings) > 1 and max(abs(ring_area(r)) for r in rings[1:]) > 6:
        raise ValueError(f"{name}: unexpected opening or disconnected print")
    outline = simplify_ring(rings[0])
    atlas = make_atlas(rgba, mask, top)
    obj = Obj()
    dx, dy = tangent
    nx, ny = -dy, dx
    _, tie_y = tie
    cord_pixel = round(float(np.median(np.where(rgba[8:50, :, 3] >= 128)[1])) * 2) / 2 + 0.5
    # The old pack supplies the shared depth datum. Only the planar print is rectified.
    origin_sum = 0.189
    origin_diff = (offset_x + cord_pixel - 64) / 64
    origin = ((origin_sum + origin_diff) / 2, (origin_sum - origin_diff) / 2)

    def at_screen(px, py, depth):
        shift = (px - cord_pixel - 64 * (nx - ny) * depth) / (64 * (dx - dy))
        x = origin[0] + shift * dx + depth * nx
        y = origin[1] + shift * dy + depth * ny
        z = (224 + 32 * (x + y) - offset_y - py) / ISO_Z
        return x, y, z

    front = [at_screen(x, y, BOARD_THICKNESS / 2) for x, y in outline]
    back = [(x - BOARD_THICKNESS * nx, y - BOARD_THICKNESS * ny, z) for x, y, z in front]
    front_vertices = [obj.vertex(p) for p in front]
    back_vertices = [obj.vertex(p) for p in back]
    front_uv = [(x + PAD, y - top + PAD) for x, y in outline]
    back_uv = [(x + 80, y) for x, y in front_uv]
    for tri in triangulate(outline):
        obj.triangle([front_vertices[i] for i in tri], [front_uv[i] for i in tri])
        obj.triangle([back_vertices[i] for i in tri[::-1]], [back_uv[i] for i in tri[::-1]])

    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        y0 = 7 + (outline[i][1] - top) * 0.96
        y1 = 7 + (outline[j][1] - top) * 0.96
        obj.triangle((front_vertices[j], front_vertices[i], back_vertices[i]),
                     ((165, y1), (165, y0), (186, y0)))
        obj.triangle((front_vertices[j], back_vertices[i], back_vertices[j]),
                     ((165, y1), (186, y0), (186, y1)))

    lower = (224 + 32 * origin_sum - offset_y - tie_y) / ISO_Z
    upper = (224 + 32 * origin_sum - offset_y) / ISO_Z
    suspension(obj, origin, lower, upper)
    obj.save(ASSETS, name)
    atlas.save(ASSETS / (name + ".png"))
    print(f"{name}: {len(outline)} profile points, {len(obj.faces)} triangles")


def preview_renderer():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("catalog_preview", CATALOG / "previews.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def render(renderer, name, job, ref):
    _, angle, scale, _, factor, _, _ = job
    obj = ASSETS / (name + ".obj")
    texture = renderer.texture(renderer.atlas(obj))
    w, h = 180, 200
    pixels = np.full((4, h, w, 3), (43, 49, 55), np.uint8)
    limit = min((w - 18) * factor / ref.width, (h - 18) * factor / ref.height) * scale
    zoom = renderer.native(
        str(obj).encode(), angle, texture.ctypes.data, texture.shape[1],
        texture.shape[0], pixels.ctypes.data, w, h, limit,
    )
    if zoom <= 0 or any(not np.any(view != (43, 49, 55)) for view in pixels):
        raise ValueError(f"{name}: renderer failed or produced an empty angle")
    sprite = ref.resize(
        tuple(max(1, round(i * zoom / scale / factor)) for i in ref.size),
        Image.Resampling.NEAREST,
    )
    strip = Image.new("RGB", (w * 5, h), (43, 49, 55))
    strip.paste(sprite, ((w - sprite.width) // 2, (h - sprite.height) // 2), sprite)
    for i, view in enumerate(pixels, 1):
        strip.paste(Image.fromarray(view), (w * i, 0))
    strip.save(NEW / (name + ".webp"), quality=89, method=0)


def inspect_edges(renderer, names):
    w, h = 244, 284
    sheet = Image.new("RGB", (4 * w, 2 * (h + 22)), (43, 49, 55))
    draw = ImageDraw.Draw(sheet)
    for row, name in enumerate(names):
        obj = ASSETS / (name + ".obj")
        texture = renderer.texture(renderer.atlas(obj))
        pixels = np.full((4, h, w, 3), (43, 49, 55), np.uint8)
        zoom = renderer.native(
            str(obj).encode(), 45, texture.ctypes.data, texture.shape[1],
            texture.shape[0], pixels.ctypes.data, w, h, 1.2,
        )
        if zoom <= 0 or any(not np.any(view != (43, 49, 55)) for view in pixels):
            raise ValueError(f"{name}: edge review failed")
        for column, view in enumerate(pixels):
            x, y = column * w, row * (h + 22)
            draw.text((x + 7, y + 4), f"{name}   {45 + column * 90}°", fill="white")
            sheet.paste(Image.fromarray(view), (x, y + 22))
    sheet.save(HERE / "edge-review.png")


def comparison(names):
    sheet = Image.new("RGB", (1170, len(names) * 572), (43, 49, 55))
    draw = ImageDraw.Draw(sheet)
    labels = ("Source", "0°", "90°", "180°", "270°")
    for i, name in enumerate(names):
        for row, (label, folder) in enumerate((("Before", CATALOG / "images" / PACK), ("After", NEW))):
            y = i * 572 + row * 286
            strip = Image.open(folder / (name + ".webp"))
            sheet.paste(strip.resize((1170, 260), Image.Resampling.NEAREST), (0, y + 22))
            for j, angle in enumerate(labels):
                title = f"{name}   {label}   {angle}" if j == 0 else angle
                draw.text((234 * j + 7, y + 5), title, fill="white")
    sheet.save(HERE / "comparison.png")


def main():
    ASSETS.mkdir(exist_ok=True)
    NEW.mkdir(exist_ok=True)
    jobs = {row[-1]: row for row in json.loads((CATALOG / "jobs.json").read_text()) if row[-2] == PACK}
    renderer = preview_renderer()
    assignment = json.loads((HERE / "assignment.json").read_text())
    names = [name for name, _ in assignment["variants"]]
    manifest = ["id=raccoon-hanging-cardboard-proof", "name=Hanging cardboard proof", "format=1"]
    for name in names:
        job = jobs[name]
        image = Image.open(ROOT / job[3]).convert("RGBA")
        build(name, image)
        render(renderer, name, job, image)
        manifest.extend((f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"))
    (ASSETS / "package.properties").write_text("\n".join(manifest) + "\n")
    comparison(names)
    inspect_edges(renderer, names)


if __name__ == "__main__":
    main()
