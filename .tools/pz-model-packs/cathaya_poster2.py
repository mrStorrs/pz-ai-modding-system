"""Finite, source-faithful four-cell It's a Wonderful Life poster panels."""

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {f"cathaya_furniture_02_{i}" for i in range(8, 16)}
PREFIX = "cathaya_poster2_"
WALL = -0.5
PAPER_FRONT = -0.496
K = 78.383666
GRID = {
    **{f"cathaya_furniture_02_{i}": (0, 11 - i) for i in range(8, 12)},
    **{f"cathaya_furniture_02_{i}": (i - 12, 0) for i in range(12, 16)},
}


def _cross(a, b, c):
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _hull(image):
    alpha = image.getchannel("A")
    points = set()
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x, y)):
                points.update(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    points = sorted(points)
    if len(points) < 3:
        raise ValueError("Poster source has no printable paper silhouette")

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in points:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(points):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _clip_right(polygon, x_limit):
    clipped = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        a_inside, b_inside = a[0] <= x_limit, b[0] <= x_limit
        if a_inside:
            clipped.append(a)
        if a_inside != b_inside:
            t = (x_limit - a[0]) / (b[0] - a[0])
            clipped.append((x_limit, a[1] + t * (b[1] - a[1])))
    return clipped


def _clip_left(polygon, x_limit):
    return [
        (-p[0], p[1]) for p in _clip_right([(-q[0], q[1]) for q in polygon], -x_limit)
    ]


def _world(u, v, facing, wall_axis):
    if facing == "S":
        y = wall_axis
        x = (u - 64) / 64 + y
    else:
        x = wall_axis
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _triangle_normal(a, b, c):
    return _cross(a, b, c)


def _uv(p, image):
    return p[0] / image.width, p[1] / image.height


def _whole_source(source_art, facing):
    ids = [
        name
        for name in sorted(NAMES, key=lambda item: GRID[item], reverse=(facing == "E"))
        if (int(name.rsplit("_", 1)[1]) >= 12) == (facing == "S")
    ]
    bounds = [10**9, 10**9, -(10**9), -(10**9)]
    layers = []
    intervals = []
    for name in ids:
        values, image = source_art[name]
        gx, gy = GRID[name]
        du, dv = 64 * (gx - gy), 32 * (gx + gy)
        box = image.getchannel("A").getbbox()
        intervals.append((values[4] + du + box[0], values[4] + du + box[2]))
        bounds = [
            min(bounds[0], values[4] + du + box[0]),
            min(bounds[1], values[5] + dv + box[1]),
            max(bounds[2], values[4] + du + box[2]),
            max(bounds[3], values[5] + dv + box[3]),
        ]
        layer = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        layer.alpha_composite(image, (values[4], values[5]))
        layers.append((layer, du, dv, gx + gy))
    result = Image.new(
        "RGBA", (bounds[2] - bounds[0], bounds[3] - bounds[1]), (0, 0, 0, 0)
    )
    for layer, du, dv, _ in sorted(layers, key=lambda row: row[3]):
        result.alpha_composite(layer, (du - bounds[0], dv - bounds[1]))
    return result, (bounds[0], bounds[1]), ids, intervals


def _clip_x(polygon, low, high):
    polygon = _clip_left(polygon, low)
    polygon = _clip_right(polygon, high)
    compact = []
    for point in polygon:
        if not compact or any(abs(point[i] - compact[-1][i]) > 1e-9 for i in range(2)):
            compact.append(point)
    if len(compact) > 1 and all(
        abs(compact[0][i] - compact[-1][i]) <= 1e-9 for i in range(2)
    ):
        compact.pop()
    changed = True
    while changed and len(compact) >= 3:
        changed = False
        for i in range(len(compact)):
            a, b, c = compact[i - 1], compact[i], compact[(i + 1) % len(compact)]
            if (
                abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]))
                <= 1e-8
            ):
                del compact[i]
                changed = True
                break
    return compact


def _median_paper(image):
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 250
    ]
    light = [p for p in pixels if min(p) >= 150 and max(p) - min(p) <= 100]
    candidates = light or pixels
    return tuple(
        sorted(p[i] for p in candidates)[len(candidates) // 2] for i in range(3)
    )


def _mesh(name, values, props, image, images, source_art=None):
    facing = props["Facing"]
    expected = (
        "S" if name in {f"cathaya_furniture_02_{i}" for i in range(12, 16)} else "E"
    )
    wall_key = "attachedN" if facing == "S" else "attachedW"
    if (
        facing != expected
        or props.get("MoveType") != "WallObject"
        or props.get(wall_key) != ""
        or props.get("GroupName") != "Cathaya"
        or props.get("CustomName") != "Poster2"
        or props.get("SpriteGridPos") != ",".join(map(str, GRID[name]))
    ):
        raise ValueError(f"Unexpected wall poster metadata for {name}: {props}")
    if image.size != (values[2], values[3]) or values[6:] != [128, 256]:
        raise ValueError(f"Unexpected original art dimensions for {name}: {values}")

    art_key = PREFIX + facing + "_whole_art"
    back_key = PREFIX + name + "_paper_back"
    edge_key = PREFIX + name + "_paper_edge"
    art_source = source_art if source_art else {name: (values, image)}
    whole, origin, ordered, intervals = _whole_source(art_source, facing)
    images.setdefault(art_key, whole.copy())
    paper = _median_paper(whole)
    images.setdefault(back_key, Image.new("RGBA", (8, 8), paper + (255,)))
    edge = tuple(max(0, round(c * 0.8)) for c in paper)
    images.setdefault(edge_key, Image.new("RGBA", (8, 8), edge + (255,)))

    gx, gy = GRID[name]
    du, dv = 64 * (gx - gy), 32 * (gx + gy)
    section = ordered.index(name)
    low = intervals[section][0]
    high = (
        intervals[section + 1][0]
        if section + 1 < len(intervals)
        else intervals[section][1]
    )
    if section and low < intervals[section - 1][1]:
        low = intervals[section][0]
    if high <= low:
        raise ValueError(f"Invalid projected section range for {name}: {low}..{high}")
    full_hull = _hull(whole)
    local_low, local_high = low - origin[0], high - origin[0]
    hull = _clip_x(full_hull, local_low, local_high)
    if len(hull) < 3:
        raise ValueError(f"Empty paper partition for {name}")

    def point(pixel, axis):
        u = origin[0] + pixel[0] - du
        v = origin[1] + pixel[1] - dv
        return _world(u, v, facing, axis)

    front = [point(p, PAPER_FRONT) for p in hull]
    back = []
    for x, y, z in front:
        back.append((x, WALL, z) if facing == "S" else (WALL, y, z))
    normal = _triangle_normal(front[0], front[1], front[2])
    expected_component = 1 if facing == "S" else 0
    if normal[expected_component] < 0:
        hull.reverse()
        front.reverse()
        back.reverse()

    mesh = Mesh()
    n = len(hull)
    for i in range(1, n - 1):
        mesh.face(
            [front[0], front[i], front[i + 1]],
            art_key,
            [_uv(hull[j], whole) for j in (0, i, i + 1)],
        )
        mesh.face([back[i + 1], back[i], back[0]], back_key)
    for i in range(n):
        j = (i + 1) % n
        seam = (
            abs(hull[i][0] - local_low) < 1e-7
            and abs(hull[j][0] - local_low) < 1e-7
            and section > 0
        ) or (
            abs(hull[i][0] - local_high) < 1e-7
            and abs(hull[j][0] - local_high) < 1e-7
            and section + 1 < len(ordered)
        )
        if seam:
            continue
        mesh.face([front[i], back[i], back[j], front[j]], edge_key)

    points = [p for f, _, _ in mesh.faces for p in f]
    axis = 1 if facing == "S" else 0
    if abs(min(p[axis] for p in points) - WALL) > 1e-8:
        raise ValueError(f"Poster does not contact its wall: {name}")
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}")
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    mesh = _mesh(name, values, props, image, images, source_art)
    description = (
        f"One source-shaped thin paper section of a four-cell It's a Wonderful Life poster; "
        f"{props['Facing']} facing, grid {props['SpriteGridPos']}, exact source pixels on the front"
    )
    return mesh, description
