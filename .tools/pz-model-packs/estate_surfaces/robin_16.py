"""Finite source-owned sections of Estate 39 periodic-table wall art."""

from collections import defaultdict
import hashlib
import statistics

from PIL import Image

from model_geometry import Mesh

SPRITES = {
    "robin_16": (
        "E",
        (0, 1),
        "attachedW",
        "6aa069e9be19af509cebf89a347b7e8e229c399af65f275c070fcf6ac6049f73",
    ),
    "robin_17": (
        "E",
        (0, 0),
        "attachedW",
        "f1d50c145b86a6af8817e7dc5205695041a9ec2df80da06b126bb0880782eee9",
    ),
    "robin_18": (
        "S",
        (0, 0),
        "attachedN",
        "fd8d46dde34a802e2fa4d3c579c3abbd6c091c5a17d860c040dd816e7320ff7b",
    ),
    "robin_19": (
        "S",
        (1, 0),
        "attachedN",
        "fb3b6440780f7d843c8adc256294f4723bdb9bda28a2c5b9ed301c3a6d1d2375",
    ),
}
FRONT, WALL, K = -0.47, -0.5, 78.383666
PREFIX = "estate_ro_periodic_table_"


def _point(u, v, facing, depth):
    if facing == "E":
        x, y = depth, depth + 1.0 - u / 64.0
    else:
        x, y = u / 64.0 + depth - 1.0, depth
    return x, y, (224.0 + 32.0 * (x + y) - v) / K


def _cross(a, b, c):
    ab, ac = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _area(points):
    return (
        sum(
            points[i][0] * points[(i + 1) % len(points)][1]
            - points[(i + 1) % len(points)][0] * points[i][1]
            for i in range(len(points))
        )
        / 2
    )


def _outline(image):
    w, h = image.size
    alpha = image.getchannel("A")
    mask = [[alpha.getpixel((x, y)) >= 128 for x in range(w)] for y in range(h)]
    edges = set()
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.add(((x, y), (x + 1, y)))
            if x == w - 1 or not mask[y][x + 1]:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y == h - 1 or not mask[y + 1][x]:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not mask[y][x - 1]:
                edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for start, end in edges:
        outgoing[start].append(end)
    loops = []
    while edges:
        start, point = next(iter(edges))
        loop = [start]
        while (start, point) in edges:
            edges.remove((start, point))
            loop.append(point)
            following = next(
                ((point, nxt) for nxt in outgoing[point] if (point, nxt) in edges), None
            )
            if following is None:
                break
            start, point = following
        if loop[-1] == loop[0]:
            loop.pop()
        loops.append(loop)
    if len(loops) != 1:
        raise ValueError(f"Expected one contiguous section outline, found {len(loops)}")
    loop = loops[0]
    return [
        p
        for i, p in enumerate(loop)
        if (
            (p[0] - loop[i - 1][0]) * (loop[(i + 1) % len(loop)][1] - p[1])
            - (p[1] - loop[i - 1][1]) * (loop[(i + 1) % len(loop)][0] - p[0])
        )
        != 0
    ]


def _inside(p, a, b, c, sign):
    def side(x, y, z):
        return (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])

    return all(sign * side(x, y, p) >= -1e-8 for x, y in ((a, b), (b, c), (c, a)))


def _triangulate(poly):
    sign = 1.0 if _area(poly) > 0 else -1.0
    pending, triangles = list(range(len(poly))), []
    while len(pending) > 3:
        for pos, current in enumerate(pending):
            previous, following = pending[pos - 1], pending[(pos + 1) % len(pending)]
            a, b, c = poly[previous], poly[current], poly[following]
            turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if sign * turn <= 1e-8:
                continue
            if any(
                _inside(poly[i], a, b, c, sign)
                for i in pending
                if i not in (previous, current, following)
            ):
                continue
            triangles.append((previous, current, following))
            del pending[pos]
            break
        else:
            raise ValueError("Section outline could not be triangulated")
    triangles.append(tuple(pending))
    return triangles


def _frame_colors(image):
    pix = image.load()
    edge = []
    for y in range(image.height):
        for x in range(image.width):
            color = pix[x, y]
            if color[3] < 128:
                continue
            is_edge = any(
                nx < 0
                or nx >= image.width
                or ny < 0
                or ny >= image.height
                or pix[nx, ny][3] < 128
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_edge:
                edge.append(color[:3])
    if not edge:
        raise ValueError("Could not sample the picture-frame finish")
    sample = lambda values: tuple(
        round(statistics.median(p[i] for p in values)) for i in range(3)
    )
    frame = sample(edge)
    return frame, tuple(round(channel * 0.62) for channel in frame)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in SPRITES:
        return None
    facing, grid, attachment, source_hash = SPRITES[name]
    if props.get("Facing") != facing or attachment not in props:
        raise ValueError(f"Unexpected source Facing or attachment for {name}")
    if tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))) != grid:
        raise ValueError(f"Unexpected source grid position for {name}")
    if (props.get("GroupName"), props.get("CustomName"), props.get("MoveType")) != (
        "Ro-Periodic Table",
        "Painting",
        "WallObject",
    ) or tuple(values[-2:]) != (128, 256):
        raise ValueError(f"Unexpected source family or canvas for {name}")
    canvas = Image.new("RGBA", (int(values[6]), int(values[7])))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    if hashlib.sha256(canvas.tobytes()).hexdigest() != source_hash:
        raise ValueError(f"Restored source canvas hash changed for {name}")

    front_key, edge_key, back_key = (
        PREFIX + suffix for suffix in (name + "_print", "frame_edge", "frame_back")
    )
    if front_key not in images:
        light = 0.65 + 0.35 * (0.30 if facing == "E" else 0.40)
        channels = [
            canvas.getchannel(i).point(lambda c: min(255, round(c / light)))
            for i in range(3)
        ]
        images[front_key] = Image.merge(
            "RGBA", (*channels, Image.new("L", canvas.size, 255))
        )
        finishes = [_frame_colors(source_art[n][1]) for n in sorted(SPRITES)]
        edge, back = [
            tuple(round(statistics.median(c)) for c in zip(*samples))
            for samples in zip(*finishes)
        ]
        images[edge_key] = Image.new("RGBA", (1, 1), (*edge, 255))
        images[back_key] = Image.new("RGBA", (1, 1), (*back, 255))

    outline = _outline(canvas)
    front = [_point(u, v, facing, FRONT) for u, v in outline]
    axis = 0 if facing == "E" else 1
    back = [
        tuple(WALL if i == axis else value for i, value in enumerate(p)) for p in front
    ]
    normal = (1, 0, 0) if facing == "E" else (0, 1, 0)
    total = tuple(
        sum(
            _cross(front[0], front[i], front[i + 1])[k]
            for i in range(1, len(front) - 1)
        )
        for k in range(3)
    )
    if sum(total[k] * normal[k] for k in range(3)) < 0:
        outline.reverse()
        front.reverse()
        back.reverse()

    mesh = Mesh()
    for tri in _triangulate(outline):
        points = [front[i] for i in tri]
        uv = [
            ((outline[i][0] - 0.5) / 127.0, (outline[i][1] - 0.5) / 255.0) for i in tri
        ]
        if sum(_cross(*points)[k] * normal[k] for k in range(3)) < 0:
            points.reverse()
            uv.reverse()
        mesh.face(points, front_key, uv)
        mesh.face(
            [back[tri[0]], back[tri[2]], back[tri[1]]], back_key, [(0.5, 0.5)] * 3
        )
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[j], front[i], back[i], back[j]], edge_key, [(0.5, 0.5)] * 4)
    return mesh, (
        f"Closed source-owned periodic-table painting section {grid}, Facing {facing}; "
        f"front {FRONT}, physical backing contacts wall plane {WALL}"
    )
