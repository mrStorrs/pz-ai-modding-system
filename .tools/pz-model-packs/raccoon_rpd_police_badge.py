"""Finite, source-textured RPD badge plates split across the observed wall grids."""

import math
from collections import defaultdict

from PIL import Image, ImageChops
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd2_71", "shisan_rpd2_77", "shisan_rpd2_78", "shisan_rpd2_79"}
PREFIX = "rpd_police_badge_"
K = 78.383666
U0 = -64
FRONT = -0.46875
BACK = -0.5
VARIANT_DATA = {}


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _area(ring):
    return sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(ring, ring[1:] + ring[:1])) / 2


def _simplify(points, tolerance=0.45):
    def rdp(seq):
        a, b = seq[0], seq[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        if length < 1e-9:
            return seq
        distances = [
            abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length for p in seq[1:-1]
        ]
        if not distances or max(distances) <= tolerance:
            return [a, b]
        i = 1 + distances.index(max(distances))
        return rdp(seq[: i + 1])[:-1] + rdp(seq[i:])

    j = max(range(1, len(points)), key=lambda i: math.dist(points[0], points[i]))
    return rdp(points[: j + 1])[:-1] + rdp(points[j:] + [points[0]])[:-1]


def _contours(mask):
    edges = set()
    w, h = mask.size

    def filled(x, y):
        return 0 <= x < w and 0 <= y < h and mask.getpixel((x, y)) > 0

    for y in range(h):
        for x in range(w):
            if not filled(x, y):
                continue
            if not filled(x, y - 1):
                edges.add(((x, y), (x + 1, y)))
            if not filled(x + 1, y):
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if not filled(x, y + 1):
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if not filled(x - 1, y):
                edges.add(((x, y + 1), (x, y)))
    links = defaultdict(list)
    for a, b in edges:
        links[a].append(b)
    rings = []
    while edges:
        a, b = min(edges)
        first, ring = a, [a]
        edges.remove((a, b))
        while b != first:
            ring.append(b)
            choices = [c for c in links[b] if (b, c) in edges]
            if not choices:
                raise ValueError("open badge silhouette contour")
            dx, dy = b[0] - a[0], b[1] - a[1]
            c = max(
                choices,
                key=lambda c: math.atan2(
                    dx * (c[1] - b[1]) - dy * (c[0] - b[0]),
                    dx * (c[0] - b[0]) + dy * (c[1] - b[1]),
                ),
            )
            edges.remove((b, c))
            a, b = b, c
        ring = _simplify(ring)
        if abs(_area(ring)) > 4:
            rings.append(ring)
    return rings


def _ear(ring):
    ids, result = list(range(len(ring))), []
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if _cross(ring[a], ring[b], ring[c]) <= 1e-9:
                continue
            if any(
                all(
                    _cross(ring[t], ring[u], ring[v]) >= -1e-9
                    for t, u in ((a, b), (b, c), (c, a))
                )
                for v in ids
                if v not in (a, b, c) and ring[v] not in (ring[a], ring[b], ring[c])
            ):
                continue
            result.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("badge outline is not a simple polygon")
    return result + [tuple(ids)]


def _clip_raised(face, boundary, keep_greater):
    out = []
    for a, b in zip(face, face[1:] + face[:1]):
        ina = a[0] >= boundary - 1e-8 if keep_greater else a[0] <= boundary + 1e-8
        inb = b[0] >= boundary - 1e-8 if keep_greater else b[0] <= boundary + 1e-8
        if ina:
            out.append(a)
        if ina != inb:
            t = (boundary - a[0]) / (b[0] - a[0])
            out.append(tuple(a[i] + t * (b[i] - a[i]) for i in range(3)))
    return out


def _composite(art, east):
    selected = (
        ("shisan_rpd2_78", "shisan_rpd2_77")
        if east
        else ("shisan_rpd2_71", "shisan_rpd2_79")
    )
    out = Image.new("RGBA", (256, 192))
    mask = Image.new("L", out.size)
    for name in selected:
        values, image = art[name]
        gx, gy = (
            map(int, ("0,1" if name.endswith("77") else "0,0").split(","))
            if east
            else map(int, ("1,0" if name.endswith("79") else "0,0").split(","))
        )
        x = values[4] + 64 * (gx - gy) - U0
        y = values[5] + 32 * (gx + gy)
        out.alpha_composite(image, (x, y))
        layer = image.getchannel("A").point(lambda a: 255 if a >= 32 else 0)
        mask.paste(
            ImageChops.lighter(
                mask.crop((x, y, x + image.width, y + image.height)), layer
            ),
            (x, y),
        )
    box = mask.getbbox()
    if not box:
        raise ValueError("empty badge composite")
    return out, mask, box


def _make_variant(art, images, east):
    prefix = PREFIX + ("east_" if east else "south_")
    if prefix + "plate" in images:
        return
    source, mask, box = _composite(art, east)
    # Close only antialiased pixel gaps; the original alpha-composited silhouette owns the outline.
    outline = mask.crop(box)
    rings = _contours(outline)
    if not rings:
        raise ValueError("badge has no closed physical silhouette")
    ring = max(rings, key=lambda r: abs(_area(r)))
    if _area(ring) < 0:
        ring.reverse()
    crop = source.crop(box).convert("RGBA")
    rgb = list(crop.getdata())
    # Badge face is opaque metal; remove source antialias alpha only within its physical silhouette.
    shade = 0.755 if east else 0.79
    crop.putdata(
        [
            tuple(min(255, round(c / shade)) for c in (r, g, b)) + (255,)
            for r, g, b, a in rgb
        ]
    )
    images[prefix + "plate"] = crop
    visible = [p[:3] for p in rgb if p[3] >= 220]
    if not visible:
        raise ValueError("badge source has no opaque finish samples")
    med = tuple(sorted(c[i] for c in visible)[len(visible) // 2] for i in range(3))
    images[prefix + "edge"] = Image.new(
        "RGBA", (2, 2), tuple(min(255, round(c * 1.08)) for c in med) + (255,)
    )
    images[prefix + "back"] = Image.new(
        "RGBA", (2, 2), tuple(round(c * 0.78) for c in med) + (255,)
    )
    images[prefix + "raised"] = Image.new(
        "RGBA", (2, 2), tuple(min(255, round(c * 1.18)) for c in med) + (255,)
    )
    VARIANT_DATA[prefix] = (box, [(p[0] + box[0], p[1] + box[1]) for p in ring], east)


def _point(p, depth, east):
    px, py = p
    u, v = U0 + px, py
    if east:
        x = depth
        y = x - (u - 64) / 64
    else:
        y = depth
        x = (u - 64) / 64 + y
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(p, box):
    u = (p[0] - box[0] - 0.5) / max(1, box[2] - box[0] - 1)
    v = (p[1] - box[1] - 0.5) / max(1, box[3] - box[1] - 1)
    return (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))


def _face(mesh, points, key, uv):
    if len(points) < 3:
        return
    for i in range(1, len(points) - 1):
        ps = [points[0], points[i], points[i + 1]]
        tex = [uv[0], uv[i], uv[i + 1]]
        a, b, c = ps
        v1 = [b[j] - a[j] for j in range(3)]
        v2 = [c[j] - a[j] for j in range(3)]
        n = (
            v1[1] * v2[2] - v1[2] * v2[1],
            v1[2] * v2[0] - v1[0] * v2[2],
            v1[0] * v2[1] - v1[1] * v2[0],
        )
        length = math.sqrt(sum(v * v for v in n))
        if length < 1e-10:
            continue
        mesh.face(ps, key, tex, [tuple(v / length for v in n)] * 3)


def _part(art, images, east, cell):
    prefix = PREFIX + ("east_" if east else "south_")
    _make_variant(art, images, east)
    box, ring, _ = VARIANT_DATA[prefix]
    if _area(ring) < 0:
        ring = ring[::-1]
    seam = (2 if east else 122) - U0
    keep_greater = (cell == 1 and not east) or (cell == 0 and east)
    offset_x, offset_y = (0, cell) if east else (cell, 0)
    out = Mesh()

    def local(p):
        x, y, z = _point(p[:2], FRONT, east)
        # Depth changes follow the wall normal, never the camera ray.
        if east:
            x += p[2] - FRONT
        else:
            y += p[2] - FRONT
        return x - offset_x, y - offset_y, z

    def emit(face, key, uv=True):
        clipped = _clip_raised(face, seam, keep_greater)
        if len(clipped) < 3:
            return
        _face(
            out,
            [local(p) for p in clipped],
            key,
            [_uv(p, box) if uv else (0.5, 0.5) for p in clipped],
        )

    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    inner = [(cx + 0.975 * (u - cx), cy + 0.975 * (v - cy)) for u, v in ring]
    top = [(u, v, FRONT + 0.008) for u, v in inner]
    edge = [(u, v, FRONT - 0.007) for u, v in ring]
    back = [(cx + 0.93 * (u - cx), cy + 0.93 * (v - cy), BACK) for u, v in ring]
    for a, b, c in _ear(inner):
        emit([top[a], top[b], top[c]], prefix + "plate")
    for a, b, c in _ear(ring):
        emit([back[c], back[b], back[a]], prefix + "back", False)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        emit([top[i], edge[i], edge[j], top[j]], prefix + "plate")
        emit([edge[i], back[i], back[j], edge[j]], prefix + "edge", False)

    # The observed medallion is approximately round in the actual wall plane.
    center_u = 66 if east else 186
    center_v = 84 if east else 83
    composite_cx = (box[0] + box[2]) / 2
    slope = -0.5 if east else 0.5
    center_v += slope * (center_u - composite_cx)
    sides, sections = 48, 8
    points = []
    for i in range(sides):
        t = math.tau * i / sides
        for j in range(sections):
            q = math.tau * j / sections
            u = center_u + (22 + 0.9 * math.cos(q)) * math.cos(t)
            v = (
                center_v
                + slope * (u - center_u)
                + (26 + 1.1 * math.cos(q)) * math.sin(t)
            )
            points.append((u, v, FRONT + 0.008 + 0.013 * math.sin(q)))
    for i in range(sides):
        for j in range(sections):
            # Parameter order is the outward surface order for the S/E plane.
            face = [
                points[i * sections + j],
                points[i * sections + (j + 1) % sections],
                points[((i + 1) % sides) * sections + (j + 1) % sections],
                points[((i + 1) % sides) * sections + j],
            ]
            emit(face[::-1], prefix + "raised", False)

    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four exact source sprites are required")
    east = name in {"shisan_rpd2_78", "shisan_rpd2_77"}
    expected = (
        ("E", "attachedW", "0,0" if name.endswith("78") else "0,1")
        if east
        else ("S", "attachedN", "0,0" if name.endswith("71") else "1,0")
    )
    if (
        props.get("Facing"),
        "attachedW" if "attachedW" in props else "attachedN",
        props.get("SpriteGridPos"),
    ) != expected:
        raise ValueError(
            "RPD badge facing, wall attachment, or grid differs from inspected source"
        )
    cell = int(
        props["SpriteGridPos"].split(",")[1]
        if east
        else props["SpriteGridPos"].split(",")[0]
    )
    mesh = _part(source_art, images, east, cell)
    return (
        mesh,
        "Source-textured, finite sculpted brass RPD badge plate; exact two-cell wall placement with a watertight no-cap join and attached raised medallion lip",
    )
