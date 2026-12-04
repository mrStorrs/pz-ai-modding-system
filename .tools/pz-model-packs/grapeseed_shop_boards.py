"""Placed contiguous storefront boards registered against complete source facades."""

from PIL import Image
from statistics import median
from model_geometry import Mesh
from source_fit import K
from grapeseed_prints_and_fabric.geometry import layer

D = "grapeseed_deco_01_"
C = "location_restaurant_cheese_01_"

# Front bounds are measured in the assembled sprite after removing the wall slope.
BOARDS = (
    ("Tristan's Tools", D, range(5), False, (60, 367, -21, 39), 4),
    ("Ava & Harleys", D, (7, 6, 5), True, (56, 214, 247, 286), 4),
    ("The Slushpuppy", D, range(13, 7, -1), True, (64, 402, 279, 363), 6),
    ("Flux Electronics", D, range(32, 36), False, (58, 289, 53, 101), 3),
    ("Choob FM", D, range(43, 39, -1), True, (18, 305, 225, 328), 5),
    ("Em's Stables", D, range(47, 43, -1), True, (35, 304, 227, 298), 6),
    ("Royale With Cheese", C, range(5, -1, -1), True, (21, 369, 271, 377), 6),
    ("Royale With Cheese", C, range(8, 14), False, (45, 439, 29, 151), 5),
)
BY_NAME = {board[1] + str(n): board for board in BOARDS for n in board[2]}
NAMES = tuple(BY_NAME)


def make(owner, name, props, values, image, images, source_art):
    label, prefix, ids, west, (left, right, top, bottom), rim = BY_NAME[name]
    group = [prefix + str(n) for n in ids]
    index = group.index(name)
    art, offset = layer(source_art, group, west, wide=True)
    slope = -0.5 if west else 0.5
    key = group[0]
    face = key + "_art"
    metal = key + "_case"
    if face not in images:
        field = Image.new("RGBA", (right - left, bottom - top))
        case = Image.new("RGBA", (right - left, 3))
        for x in range(field.width):
            u = left + x
            for y in range(field.height):
                rgb = art.getpixel((u, round(top + y + slope * u)))
                field.putpixel((x, y), rgb[:3] + (255,))
            for y in range(3):
                # Sample the exposed top rail inward from the end caps.
                sx = max(left + rim, min(right - rim - 1, u))
                c = art.getpixel((sx, round(top - 2 - y * 0.5 + slope * sx)))
                case.putpixel((x, y), c[:3] + (255,))
        images[face] = field
        # Atlas trimming leaves occasional dark slivers between adjacent source cells.
        dominant = tuple(median(ch) for ch in zip(*[p[:3] for p in case.getdata()]))
        good = [
            x
            for x in range(case.width)
            if sum(abs(v - w) for v, w in zip(case.getpixel((x, 1)), dominant)) < 40
        ]
        for x in range(case.width):
            if x not in good:
                nearest = min(good, key=lambda candidate: abs(candidate - x))
                for y in range(3):
                    case.putpixel((x, y), case.getpixel((nearest, y)))
        images[metal] = case
    gx, gy = (0, index) if west else (index, 0)
    origin = offset + 64 * (gx - gy)
    spans = []
    for i, sprite in enumerate(group):
        packed, cut = source_art[sprite]
        x0 = offset + (-64 if west else 64) * i + packed[4]
        spans.append((x0, x0 + cut.width, sprite))
    spans.sort()
    k = next(i for i, s in enumerate(spans) if s[2] == name)
    lo = left if k == 0 else (spans[k - 1][1] + spans[k][0]) / 2
    hi = right if k + 1 == len(spans) else (spans[k][1] + spans[k + 1][0]) / 2
    mesh = Mesh()
    bracket = label == "The Slushpuppy"
    depth = -0.5 + rim / 64 + (0.32 if bracket else 0)

    def pos(u, v, d):
        delta = (u - origin - 64) / 64
        x, y = (depth, depth - delta) if west else (depth + delta, depth)
        z = (224 + 32 * (x + y) - v - slope * u + 32 * (gx + gy)) / K
        return (x + d, y, z) if west else (x, y + d, z)

    def uv(u, v):
        return ((u - left) / (right - left), (v - top) / (bottom - top))

    def front(u, v):
        dist = min(u - left, right - u, v - top, bottom - v)
        return pos(u, v, -0.012 if dist >= rim else 0)

    def back(u, v):
        return pos(u, v, -rim / 64)

    xs = sorted(
        {
            lo,
            hi,
            *[
                x
                for x in (left + rim - 1, left + rim, right - rim, right - rim + 1)
                if lo < x < hi
            ],
        }
    )
    ys = (top, top + rim - 1, top + rim, bottom - rim, bottom - rim + 1, bottom)
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            points = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            tex = [uv(*p) for p in points]
            a = [front(*p) for p in points]
            b = [back(*p) for p in points]
            mesh.face(a, face, tex)
            mesh.face(b[::-1], metal, tex[::-1])
            edges = []
            if i == 0:
                edges.append((3, 0))
            if i == len(xs) - 2:
                edges.append((1, 2))
            if j == 0:
                edges.append((0, 1))
            if j == len(ys) - 2:
                edges.append((2, 3))
            for t, e in edges:
                mesh.face(
                    [a[e], a[t], b[t], b[e]],
                    metal,
                    [(tex[e][0], 0), (tex[t][0], 0), (tex[t][0], 1), (tex[e][0], 1)],
                )
    if bracket and (k == 0 or k == len(spans) - 1):
        u = lo + 4 if k == 0 else hi - 4
        wall = pos(u, bottom - 12, -rim / 64 - 0.32)
        for p in (pos(u, bottom - 12, -rim / 64), pos(u, top + 14, -rim / 64)):
            mesh.segment(wall, p, 0.027, metal, 4)
    return (
        mesh,
        label
        + " storefront sign with its source lettering, recessed face and continuous casing",
    )
