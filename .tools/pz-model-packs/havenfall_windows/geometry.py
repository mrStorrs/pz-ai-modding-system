"""Finite window frames and independently open, glazed or fractured sashes."""

from collections import Counter, defaultdict
from statistics import median
from hashlib import sha256

from PIL import Image, ImageFilter

from havenfall_fanzong_wall_art import _components, _profile
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_source_windows_"
K = 78.383666
WALL = -0.50
FRAME = -0.462
GLASS = -0.479
TILTED = {42, 43, 50, 51}


def tilespace(point, facing, depth, values, tilt=None):
    u, v = point[0] + values[4], point[1] + values[5]
    if facing == "W":
        x, y = depth, depth + 1 - u / 64
    else:
        x, y = depth - 1 + u / 64, depth
    z = (224 + 32 * (x + y) - v) / K
    if tilt is not None:
        pivot, slope = tilt
        offset = max(0, min(0.14, (pivot - z) * slope))
        x += offset
        y += offset
        z += offset * 64 / K
    return x, y, z


def albedo(source, alpha):
    updated = []
    for r, g, b, a in source.getdata():
        updated.append(
            (
                min(255, round(r / 0.755)),
                min(255, round(g / 0.755)),
                min(255, round(b / 0.755)),
                alpha(a),
            )
        )
    output = Image.new("RGBA", source.size)
    output.putdata(updated)
    return output


def store(images, role, image):
    digest = sha256(image.tobytes()).hexdigest()
    name = f"{PREFIX}{role}_{image.width}x{image.height}_{digest[:20]}"
    images.setdefault(name, image)
    return name


def indexed_mask(alpha, predicate):
    output = Image.new("RGBA", alpha.size, (255, 255, 255, 0))
    output.putalpha(alpha.point(lambda a: 255 if predicate(a) else 0))
    return output


def span_profile(group):
    """Build a conforming cap tessellation when a narrow frame has touching holes."""
    occupied = set(group)
    for x, y in sorted(occupied):
        for left, top in ((x, y), (x - 1, y), (x, y - 1), (x - 1, y - 1)):
            a, b, c, d = (
                (left, top),
                (left + 1, top),
                (left + 1, top + 1),
                (left, top + 1),
            )
            observed = {q for q in (a, b, c, d) if q in occupied}
            if observed == {a, c}:
                occupied.add(b)
            elif observed == {b, d}:
                occupied.add(a)
    rows = defaultdict(list)
    for x, y in occupied:
        rows[y].append(x)
    active = {}
    rectangles = []
    for y in range(min(rows), max(rows) + 2):
        xs = sorted(rows[y])
        spans = []
        for x in xs:
            if spans and spans[-1][1] == x:
                spans[-1] = (spans[-1][0], x + 1)
            else:
                spans.append((x, x + 1))
        for left, right in set(active) - set(spans):
            rectangles.append((left, right, active.pop((left, right)), y))
        for span in spans:
            active.setdefault(span, y)
    xs = defaultdict(set)
    ys = defaultdict(set)
    for x0, x1, y0, y1 in rectangles:
        xs[y0].update((x0, x1))
        xs[y1].update((x0, x1))
        ys[x0].update((y0, y1))
        ys[x1].update((y0, y1))
    indices = {}
    triangles = []
    count = Counter()
    orientation = {}

    def put(point):
        return indices.setdefault(point, len(indices))

    for x0, x1, y0, y1 in sorted(rectangles):
        rings = (
            [(x, y0) for x in sorted(xs[y0]) if x0 <= x < x1]
            + [(x1, y) for y in sorted(ys[x1]) if y0 <= y < y1]
            + [(x, y1) for x in sorted(xs[y1], reverse=True) if x0 < x <= x1]
            + [(x0, y) for y in sorted(ys[x0], reverse=True) if y0 < y <= y1]
        )
        mid = put(((x0 + x1) / 2, (y0 + y1) / 2))
        for p, q in zip(rings, rings[1:] + rings[:1]):
            triangles.append((mid, put(p), put(q)))
            edge = tuple(sorted((p, q)))
            count[edge] += 1
            orientation[edge] = (p, q)
    boundary = [orientation[key] for key, uses in count.items() if uses == 1]
    return boundary, list(indices), triangles


def profiles(group, tag):
    try:
        candidates = list(_profile(group, tag, True))
    except ValueError:
        return [span_profile(group)]
    return [
        (
            [(a, b) for ring in rings for a, b in zip(ring, ring[1:] + ring[:1])],
            points,
            triangles,
        )
        for rings, points, triangles in candidates
    ]


def solid(
    mesh,
    group,
    tag,
    facing,
    values,
    width,
    height,
    near,
    far,
    material,
    edge,
    tilt=None,
):
    def vertex(point, depth):
        return tilespace(point, facing, depth, values, tilt)

    for edges, points, triangles in profiles(group, tag):
        front = [vertex(p, near) for p in points]
        reverse = [vertex(p, far) for p in points]
        uv = [
            (
                max(0, min(1, (u - 0.5) / max(1, width - 1))),
                max(0, min(1, (v - 0.5) / max(1, height - 1))),
            )
            for u, v in points
        ]
        for tri in triangles:
            mesh.face([front[i] for i in tri], material, [uv[i] for i in tri])
            mesh.face(
                [reverse[i] for i in reversed(tri)],
                material,
                [uv[i] for i in reversed(tri)],
            )
        for a, b in edges:
            mesh.face(
                [vertex(b, near), vertex(a, near), vertex(a, far), vertex(b, far)],
                edge,
                [(0.5, 0.5)] * 4,
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-windows-01_"):
        return None
    facing = props["Facing"]
    if facing not in ("N", "W"):
        raise ValueError(f"Unexpected window wall orientation for {name}")
    alpha = image.getchannel("A")
    groups = _components(indexed_mask(alpha, lambda a: a >= 166))
    frame_colors = [p[:3] for p in image.getdata() if p[3] >= 166]
    tint = tuple(round(median(p[i] for p in frame_colors)) for i in range(3))
    frame_material = store(images, "frame", albedo(image, lambda a: 255))
    frame_edge = store(images, "rebate", Image.new("RGBA", (1, 1), (*tint, 255)))
    mesh = Mesh()
    w, h = image.size
    for group in groups:
        solid(
            mesh,
            group,
            name,
            facing,
            values,
            w,
            h,
            FRAME,
            WALL,
            frame_material,
            frame_edge,
        )

    palette = Counter(a for a in alpha.getdata() if 45 <= a <= 145)
    if palette:
        opacity, count = palette.most_common(1)[0]
        if count >= 15:
            mask = indexed_mask(alpha, lambda a: abs(a - opacity) <= 13)
            expanded = mask.getchannel("A").filter(ImageFilter.MaxFilter(3))
            glazing = indexed_mask(expanded, lambda a: a != 0)
            glass_groups = [group for group in _components(glazing) if len(group) >= 17]
            glass_material = store(
                images, "pane", albedo(image, lambda a: min(opacity, max(0, a)))
            )
            colors = [p for p in image.getdata() if abs(p[3] - opacity) <= 13]
            glass_tint = tuple(round(median(p[i] for p in colors)) for i in range(3))
            glass_edge = store(
                images, "pane_edge", Image.new("RGBA", (1, 1), (*glass_tint, opacity))
            )
            number = int(name.rsplit("_", 1)[1])
            max_area = max(map(len, glass_groups), default=0)
            for index, group in enumerate(glass_groups):
                tilt = None
                if number in TILTED and len(group) == max_area:
                    top = max(
                        tilespace((u + 0.5, v + 0.5), facing, GLASS, values)[2]
                        for u, v in group
                    )
                    tilt = (top, 0.17)
                # Neighboring panes can meet at one image-space corner without
                # sharing a welded glass edge through the solid mullion.
                seat = GLASS + 0.00017 * index
                solid(
                    mesh,
                    group,
                    name,
                    facing,
                    values,
                    w,
                    h,
                    seat,
                    seat - 0.008,
                    glass_material,
                    glass_edge,
                    tilt,
                )
    if not mesh.faces or mesh.triangles() > 5000:
        raise ValueError(f"Window frame triangle budget rejected {name}")
    return (
        mesh,
        "Wall-seated window frame with finite sash profiles and source-specific glazing and break openings",
    )
