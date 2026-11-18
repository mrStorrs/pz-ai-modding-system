"""Cell-owned sections of the four-cell REA co-op wall poster."""

from PIL import Image

from model_geometry import Mesh


PREFIX = "cathaya_poster19"
OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = tuple(f"cathaya_furniture_02_{i}" for i in range(80, 88))
GRID = {
    **{f"cathaya_furniture_02_{i}": (0, 83 - i) for i in range(80, 84)},
    **{f"cathaya_furniture_02_{i}": (i - 84, 0) for i in range(84, 88)},
}
K = 78.383666
GAP = 0.003


def _hull(points):
    points = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo, hi = [], []
    for p in points:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(points):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _quad(image):
    points = []
    for y in range(image.height):
        for x in range(image.width):
            if image.getpixel((x, y))[3] >= 64:
                points.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    hull = _hull(points)
    best = None
    for a in range(len(hull) - 3):
        for b in range(a + 1, len(hull) - 2):
            for c in range(b + 1, len(hull) - 1):
                for d in range(c + 1, len(hull)):
                    q = (hull[a], hull[b], hull[c], hull[d])
                    area = abs(
                        sum(
                            q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1]
                            for i in range(4)
                        )
                    )
                    if best is None or area > best[0]:
                        best = (area, q)
    if best is None:
        raise ValueError("whole poster source has no four-corner outline")
    return list(best[1])


def _clip(poly, axis, limit, keep_greater):
    result = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        va, vb = a[axis], b[axis]
        ina = va >= limit - 1e-9 if keep_greater else va <= limit + 1e-9
        inb = vb >= limit - 1e-9 if keep_greater else vb <= limit + 1e-9
        if ina:
            result.append(a)
        if ina != inb:
            t = (limit - va) / (vb - va)
            result.append(tuple(a[i] + t * (b[i] - a[i]) for i in range(3)))
    return result


def _on_boundary(a, b, boundary):
    for p, q in zip(boundary, boundary[1:] + boundary[:1]):
        direction = tuple(q[i] - p[i] for i in range(3))
        length2 = sum(v * v for v in direction)
        if length2 <= 1e-12:
            continue

        def lies(r):
            offset = tuple(r[i] - p[i] for i in range(3))
            cross = (
                direction[1] * offset[2] - direction[2] * offset[1],
                direction[2] * offset[0] - direction[0] * offset[2],
                direction[0] * offset[1] - direction[1] * offset[0],
            )
            dot = sum(offset[i] * direction[i] for i in range(3))
            return sum(v * v for v in cross) <= 1e-10 and -1e-6 <= dot <= length2 + 1e-6

        if lies(a) and lies(b):
            return True
    return False


def _paper(images, name, image):
    key = PREFIX + "_reverse_" + name
    if key in images:
        return key, images[key].getpixel((0, 0))[:3]
    x0, y0, x1, y1 = image.getchannel("A").getbbox()
    border = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] >= 64
        and (x < x0 + 2 or y < y0 + 2 or x >= x1 - 2 or y >= y1 - 2)
    ]
    color = tuple(sorted(c[i] for c in border)[len(border) // 2] for i in range(3))
    images.setdefault(key, Image.new("RGBA", (4, 4), color + (255,)))
    return key, color


def _assembly(source_art, facing):
    relevant = [
        n for n in NAMES if ("E" if int(n.rsplit("_", 1)[1]) <= 83 else "S") == facing
    ]
    offsets = {}
    for name in relevant:
        gx, gy = GRID[name]
        offsets[name] = (64 * (gx - gy), 32 * (gx + gy))
    minx = min(x for x, _ in offsets.values())
    miny = min(y for _, y in offsets.values())
    maxx = max(x + 128 for x, _ in offsets.values())
    maxy = max(y + 256 for _, y in offsets.values())
    whole = Image.new("RGBA", (maxx - minx, maxy - miny))
    for name in sorted(relevant, key=lambda n: sum(GRID[n])):
        values, art = source_art[name]
        canvas = Image.new("RGBA", (values[6], values[7]))
        canvas.alpha_composite(art, (values[4], values[5]))
        dx, dy = offsets[name]
        whole.alpha_composite(canvas, (dx - minx, dy - miny))
    quad = _quad(whole)
    return quad, minx, miny, whole


def _source_interval(name, source_art, cells):
    ordered = sorted(cells, key=lambda n: 64 * (cells[n][0] - cells[n][1]))
    bounds = []
    for n in ordered:
        values, art = source_art[n]
        gx, gy = cells[n]
        box = art.getchannel("A").getbbox()
        if box is None:
            raise ValueError("Missing source section silhouette")
        offset = values[4] + 64 * (gx - gy)
        bounds.append((offset + box[0], offset + box[2]))
    seams = [(left[1] + right[0]) / 2 for left, right in zip(bounds, bounds[1:])]
    if seams != sorted(set(seams)):
        raise ValueError("Source seams are not ordered")
    index = ordered.index(name)
    return (
        None if index == 0 else seams[index - 1],
        None if index == len(ordered) - 1 else seams[index],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or any(n not in source_art for n in NAMES):
        raise ValueError("exact eight-section source art is required")
    facing = "E" if int(name.rsplit("_", 1)[1]) <= 83 else "S"
    expected_facing = props.get("Facing")
    if expected_facing != facing:
        raise ValueError(f"grid/facing mismatch for {name}: {expected_facing}")
    gx, gy = GRID[name]
    if tuple(map(int, props["SpriteGridPos"].split(","))) != (gx, gy):
        raise ValueError(f"source grid mismatch for {name}")

    owner_texture = PREFIX + "_front_" + facing
    if owner_texture in images:
        whole = images[owner_texture]
        quad = list(whole.info["poster19_quad"])
        minx, miny = whole.info["poster19_offsets"]
    else:
        quad, minx, miny, whole = _assembly(source_art, facing)
        whole.info["poster19_quad"] = tuple(quad)
        whole.info["poster19_offsets"] = (minx, miny)
        images[owner_texture] = whole
    global_front_plane = -0.5 + GAP

    def global_world(p, rear=False):
        U, V = p[0] + minx, p[1] + miny
        if facing == "S":
            y = -0.5 if rear else global_front_plane
            x = U / 64.0 - 1.0 + y
        else:
            x = -0.5 if rear else global_front_plane
            y = x + 1.0 - U / 64.0
        z = (224.0 + 32.0 * (x + y) - V) / K
        return x, y, z

    boundary = [global_world(p) for p in quad]
    front_plane_normal = (1, 0, 0) if facing == "E" else (0, 1, 0)
    a, b, c = boundary[:3]
    cross = (
        (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
        (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
        (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]),
    )
    if sum(cross[i] * front_plane_normal[i] for i in range(3)) < 0:
        quad.reverse()
        boundary.reverse()

    axis, center = (1, gy) if facing == "E" else (0, gx)
    cells = {
        n: GRID[n] for n in NAMES if (int(n.rsplit("_", 1)[1]) <= 83) == (facing == "E")
    }
    lo, hi = _source_interval(name, source_art, cells)
    section = list(boundary)
    if lo is not None:
        cut = (
            lo / 64 - 1 + global_front_plane
            if facing == "S"
            else global_front_plane + 1 - lo / 64
        )
        section = _clip(section, axis, cut, facing == "S")
    if hi is not None:
        cut = (
            hi / 64 - 1 + global_front_plane
            if facing == "S"
            else global_front_plane + 1 - hi / 64
        )
        section = _clip(section, axis, cut, facing == "E")
    if len(section) < 3:
        raise ValueError(f"poster does not intersect its owned cell: {name}")
    values, art = source_art[name]
    _, _, width, height, ox, oy, _, _ = values
    owner_texture = PREFIX + "_front_" + facing
    back_texture, back_color = _paper(images, facing, whole)
    edge_texture = PREFIX + "_edge_" + facing
    images.setdefault(
        edge_texture,
        Image.new("RGBA", (4, 4), tuple(max(0, q - 28) for q in back_color) + (255,)),
    )

    def to_local(p, rear=False):
        return p[0] - gx, p[1] - gy, p[2]

    def uv_for(p):
        x, y, z = p
        u = 64 + 64 * (x - y) - minx
        v = 224 + 32 * (x + y) - K * z - miny
        uv = ((u - 0.5) / (whole.width - 1), (v - 0.5) / (whole.height - 1))
        if any(q < -1e-7 or q > 1 + 1e-7 for q in uv):
            raise ValueError(
                f"cell geometry samples outside its source trim for {name}: {uv}"
            )
        return tuple(max(0.0, min(1.0, q)) for q in uv)

    front = [to_local(p) for p in section]
    rear_global = []
    for p in section:
        x, y, z = p
        if facing == "E":
            rear_global.append((x - GAP, y, z))
        else:
            rear_global.append((x, y - GAP, z))
    rear = [to_local(p) for p in rear_global]
    uv = [uv_for(p) for p in section]
    # Section polygons are convex: clip-added edges are straight tile seams.
    mesh = Mesh()
    for i in range(1, len(front) - 1):
        tri = (0, i, i + 1)
        mesh.face([front[j] for j in tri], owner_texture, [uv[j] for j in tri])
        mesh.face(
            [rear[j] for j in reversed(tri)],
            back_texture,
            [uv[j] for j in reversed(tri)],
        )
    for i, (pa, pb) in enumerate(zip(section, section[1:] + section[:1])):
        if not _on_boundary(pa, pb, boundary):
            continue
        j = (i + 1) % len(front)
        mesh.face(
            [front[i], rear[i], rear[j], front[j]],
            edge_texture,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return mesh, (
        f"Exclusive source-owned section of a four-corner {facing} paper sheet, grid {gx},{gy}, "
        "actual observed source seams, sampled opaque reverse and exact -0.5 wall support"
    )
