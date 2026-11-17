"""Three-cell gold insignia wall relief, preserving original alpha cutout artwork."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from mesh_clip import partition

NAMES = {"shisan_furniture_3_" + str(i) for i in range(58, 64)}
PREFIX = "navy_seals_plane_"
GROUPS = {"S": [58, 59, 60], "E": [61, 62, 63]}
POSITIONS = {58: (0, 0), 59: (1, 0), 60: (2, 0), 61: (0, 2), 62: (0, 1), 63: (0, 0)}


def artwork(facing, name, values, image, images, source_art):
    group = {"shisan_furniture_3_" + str(i) for i in GROUPS[facing]}
    if source_art is None or not group.issubset(source_art):
        raise ValueError("Insignia requires complete original facing artwork")
    entries = {n: source_art[n] for n in sorted(group)}
    key = PREFIX + "whole_" + facing
    bounds = []
    for n, (v, im) in entries.items():
        gx, gy = POSITIONS[int(n.rsplit("_", 1)[1])]
        bounds.append(
            (v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy), im.width, im.height)
        )
    x0 = min(x for x, y, w, h in bounds)
    y0 = min(y for x, y, w, h in bounds)
    x1 = max(x + w for x, y, w, h in bounds)
    y1 = max(y + h for x, y, w, h in bounds)
    if key not in images:
        out = Image.new("RGBA", (x1 - x0, y1 - y0))
        for (n, (v, im)), (x, y, w, h) in zip(entries.items(), bounds):
            out.alpha_composite(im, (x - x0, y - y0))
        images[key] = out
    return key, images[key], x0, y0


def relief(image, key, sx0, sy0, facing, edge):
    width, height = image.size
    alpha = image.getchannel("A")
    mask = [[alpha.getpixel((x, y)) >= 96 for x in range(width)] for y in range(height)]
    m = Mesh()
    used = set()

    def point(x, y, front):
        px, py = x + sx0, y + sy0
        if facing == "S":
            wx = px / 64 - 1.5
            wy = -0.488 if front else -0.50
        else:
            wx = -0.488 if front else -0.50
            wy = 0.5 - px / 64
        # Derive the graphic's vertical placement from its original wall plane.
        plane_sum = (wx - 0.5) if facing == "S" else (wy - 0.5)
        z = (224 + 32 * plane_sum - py) / 78.383666
        return wx, wy, z

    def rectangle(x0, y0, x1, y1):
        screen = [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]
        m.face(
            [point(x, y, True) for x, y in screen],
            key,
            [(x / width, y / height) for x, y in screen],
        )
        m.face([point(x, y, False) for x, y in screen[::-1]], edge, [(0.5, 0.5)] * 4)

    # Greedy cap rectangles retain printed internal holes without a box behind them.
    for y in range(height):
        for x in range(width):
            if not mask[y][x] or (x, y) in used:
                continue
            w = 1
            while x + w < width and mask[y][x + w] and (x + w, y) not in used:
                w += 1
            h = 1
            while y + h < height and all(
                mask[y + h][xx] and (xx, y + h) not in used for xx in range(x, x + w)
            ):
                h += 1
            used.update((xx, yy) for yy in range(y, y + h) for xx in range(x, x + w))
            rectangle(x, y, x + w, y + h)
    # Merge adjacent boundary edges into runs, with one outward face per run.
    edges = {}
    for y in range(height):
        for x in range(width):
            if not mask[y][x]:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.setdefault(("top", y), []).append(x)
            if y == height - 1 or not mask[y + 1][x]:
                edges.setdefault(("bottom", y + 1), []).append(x)
            if x == 0 or not mask[y][x - 1]:
                edges.setdefault(("left", x), []).append(y)
            if x == width - 1 or not mask[y][x + 1]:
                edges.setdefault(("right", x + 1), []).append(y)
    for (kind, line), starts in edges.items():
        starts.sort()
        runs = []
        a = b = starts[0]
        for t in starts[1:]:
            if t == b + 1:
                b = t
            else:
                runs.append((a, b + 1))
                a = b = t
        runs.append((a, b + 1))
        for a, b in runs:
            if kind == "top":
                p, q = (a, line), (b, line)
            elif kind == "bottom":
                p, q = (b, line), (a, line)
            elif kind == "left":
                p, q = (line, b), (line, a)
            else:
                p, q = (line, a), (line, b)
            # Reversed front edge then rear edge closes the cap's outward boundary.
            m.face(
                [point(*q, True), point(*p, True), point(*p, False), point(*q, False)],
                edge,
                [(0.5, 0.5)] * 4,
            )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props["Facing"]
    key, art, x0, y0 = artwork(facing, name, values, image, images, source_art)
    edge = material(images, PREFIX + "gold_edge", (177, 144, 28))
    mesh = relief(art, key, x0, y0, facing, edge)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = (
        ((0, 0), (1, 0), (2, 0)) if facing == "S" else ((0, 0), (0, 1), (0, 2))
    )
    return (
        partition(mesh.transformed(dx=-gx, dy=-gy), p),
        "Source gold eagle-anchor-trident insignia, shallow wall-mounted silhouette relief",
    )
