"""Joined, source-projected Ro-Miku pub corner counter shell."""

from pathlib import Path
import sys

from PIL import Image

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {
    "robin_cooking01_16",
    "robin_cooking01_18",
    "robin_cooking01_20",
    "robin_cooking01_22",
}
PREFIX = "estate_pub_corner_counter_"
K = 78.383666
TOP = 47 / 96 * 2.4494896

# Bounds come from the four serialized native source models. Each pair of
# rectangles forms the observed L footprint; their union is authored once.
SHAPES = {
    "robin_cooking01_16": (
        ((-0.5142, -0.1232, -0.1273, 0.4709), (-0.1216, 0.4690, -0.5157, 0.4725)),
        ((-0.5010, -0.1232, -0.1315, 0.4667), (-0.1038, 0.4598, -0.4941, 0.4545)),
        ((-0.4970, -0.0714, -0.1114, 0.4872), (-0.1374, 0.4570, -0.5132, 0.4870)),
    ),
    "robin_cooking01_18": (
        ((-0.4749, 0.1239, -0.5182, -0.1174), (-0.4928, 0.4892, -0.1365, 0.4767)),
        ((-0.4667, 0.1315, -0.4782, -0.1004), (-0.4740, 0.4694, -0.1409, 0.4959)),
        ((-0.4872, 0.1114, -0.4970, -0.0714), (-0.4871, 0.4917, -0.1390, 0.4832)),
    ),
    "robin_cooking01_20": (
        ((-0.4655, 0.1251, -0.4496, 0.5040), (0.1222, 0.4908, -0.4517, 0.1465)),
        ((-0.4559, 0.1077, -0.4503, 0.4983), (0.1232, 0.5010, -0.4362, 0.1620)),
        ((-0.4722, 0.1222, -0.4870, 0.5132), (0.0714, 0.4970, -0.4551, 0.1435)),
    ),
    "robin_cooking01_22": (
        ((-0.5157, 0.4907, -0.4470, 0.1436), (-0.1168, 0.4886, 0.1410, 0.5498)),
        ((-0.4693, 0.4805, -0.4576, 0.1724), (-0.1617, 0.4365, 0.1004, 0.4782)),
        ((-0.5094, 0.4694, -0.4860, 0.1362), (-0.1289, 0.4697, 0.0870, 0.5126)),
    ),
}


def union_boundary(rects):
    rects = [list(r) for r in rects]
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            y_overlap = min(a[3], b[3]) - max(a[2], b[2])
            x_overlap = min(a[1], b[1]) - max(a[0], b[0])
            if y_overlap > 0.05 and 0 < b[0] - a[1] < 0.02:
                a[1] = b[0]
            elif y_overlap > 0.05 and 0 < a[0] - b[1] < 0.02:
                b[1] = a[0]
            elif x_overlap > 0.05 and 0 < b[2] - a[3] < 0.02:
                a[3] = b[2]
            elif x_overlap > 0.05 and 0 < a[2] - b[3] < 0.02:
                b[3] = a[2]
    rects = [tuple(r) for r in rects]
    xs = sorted({q for r in rects for q in (r[0], r[1])})
    ys = sorted({q for r in rects for q in (r[2], r[3])})
    occupied = set()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            mx, my = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(a < mx < b and c < my < d for a, b, c, d in rects):
                occupied.add((i, j))
    edges = []
    for i, j in occupied:
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
        if (i, j - 1) not in occupied:
            edges.append(((x0, y0), (x1, y0)))
        if (i + 1, j) not in occupied:
            edges.append(((x1, y0), (x1, y1)))
        if (i, j + 1) not in occupied:
            edges.append(((x1, y1), (x0, y1)))
        if (i - 1, j) not in occupied:
            edges.append(((x0, y1), (x0, y0)))
    loops = []
    while edges:
        start, end = edges.pop()
        loop = [start, end]
        while end != start:
            idx = next((n for n, (a, b) in enumerate(edges) if a == end), None)
            if idx is None:
                raise ValueError("open L-profile boundary")
            _, end = edges.pop(idx)
            loop.append(end)
        loop.pop()
        loops.append(loop)
    if len(loops) != 1:
        raise ValueError(f"expected one connected L profile, got {len(loops)}")
    loop = loops[0]
    changed = True
    while changed and len(loop) > 3:
        changed = False
        for i, point in enumerate(loop):
            a, b = loop[i - 1], loop[(i + 1) % len(loop)]
            if (
                abs(
                    (point[0] - a[0]) * (b[1] - point[1])
                    - (point[1] - a[1]) * (b[0] - point[0])
                )
                < 1e-10
            ):
                loop.pop(i)
                changed = True
                break
    i = min(range(len(loop)), key=lambda k: (loop[k][1], loop[k][0]))
    return loop[i:] + loop[:i]


def cross2(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def in_tri(p, a, b, c):
    d1 = cross2(a, b, p)
    d2 = cross2(b, c, p)
    d3 = cross2(c, a, p)
    return not (min(d1, d2, d3) < -1e-9 and max(d1, d2, d3) > 1e-9)


def triangulate(poly):
    ids = list(range(len(poly)))
    if (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        < 0
    ):
        ids.reverse()
    result = []
    while len(ids) > 3:
        for k, b in enumerate(ids):
            a, c = ids[k - 1], ids[(k + 1) % len(ids)]
            if cross2(poly[a], poly[b], poly[c]) <= 1e-10:
                continue
            if any(
                in_tri(poly[q], poly[a], poly[b], poly[c])
                for q in ids
                if q not in (a, b, c)
            ):
                continue
            result.append((a, b, c))
            ids.pop(k)
            break
        else:
            raise ValueError("L-profile ear clipping failed")
    result.append(tuple(ids))
    return result


def opaque_source(source):
    from collections import deque

    out = source.copy().convert("RGBA")
    pix = out.load()
    owner = {}
    queue = deque()
    for y in range(out.height):
        for x in range(out.width):
            if pix[x, y][3] > 200:
                owner[x, y] = (x, y)
                queue.append((x, y))
    if not queue:
        raise ValueError("source sprite has no opaque pixels")
    # Transparent exterior pixels borrow the nearest opaque border sample;
    # these colors never become holes in a neutral or textured object shell.
    while queue:
        x, y = queue.popleft()
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < out.width and 0 <= q[1] < out.height and q not in owner:
                owner[q] = owner[x, y]
                queue.append(q)
    for y in range(out.height):
        for x in range(out.width):
            if pix[x, y][3] < 250:
                nx, ny = owner[x, y]
                pix[x, y] = pix[nx, ny][:3] + (255,)
    return out


def _proj(p, values):
    x, y, z = p
    return 64 * (x - y) + 64 - values[4], 224 + 32 * (x + y) - K * z - values[5]


def _uv(p, values, image):
    x, y = _proj(p, values)
    return (
        min(1, max(0, x / max(1, image.width - 1))),
        min(1, max(0, y / max(1, image.height - 1))),
    )


def _faces_source_camera(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    return n[0] * 0.659 + n[1] * 0.659 + n[2] * 0.538 > 0


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all four original source facings are required")
    cap_outline = union_boundary(SHAPES[name][0])
    art = opaque_source(image)
    images[PREFIX + name] = art
    dark_samples = [
        p[:3] for p in art.getdata() if max(p[:3]) < 90 and max(p[:3]) - min(p[:3]) < 18
    ]
    if not dark_samples:
        raise ValueError(f"no sampled dark carcass finish for {name}")
    dark = tuple(
        sorted(p[i] for p in dark_samples)[len(dark_samples) // 2] for i in range(3)
    )
    images[PREFIX + name + "_dark"] = Image.new("RGBA", (4, 4), dark + (255,))
    images[PREFIX + name + "_toe"] = Image.new("RGBA", (4, 4), (22, 23, 24, 255))
    images[PREFIX + name + "_top"] = Image.new("RGBA", (4, 4), (157, 159, 160, 255))

    m = Mesh()
    for a, b in zip(cap_outline, cap_outline[1:] + cap_outline[:1]):
        ps = [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], TOP), (a[0], a[1], TOP)]
        visible = _faces_source_camera(ps)
        material = PREFIX + name if visible else PREFIX + name + "_dark"
        m.face(ps, material, [_uv(p, values, art) for p in ps])
    for a, b, c in triangulate(cap_outline):
        ps = [(cap_outline[i][0], cap_outline[i][1], 0) for i in (c, b, a)]
        m.face(ps, PREFIX + name + "_toe")
    for a, b, c in triangulate(cap_outline):
        ps = [(cap_outline[i][0], cap_outline[i][1], TOP) for i in (a, b, c)]
        m.face(ps, PREFIX + name + "_top", [(0, 0), (1, 0), (0, 1)])

    # On the south source, two louvered leaves meet at the inner corner.
    if name == "robin_cooking01_20":
        images[PREFIX + name + "_door"] = art
        images[PREFIX + name + "_frame"] = Image.new(
            "RGBA", (4, 4), (58, 155, 150, 255)
        )
        images[PREFIX + name + "_slat"] = Image.new("RGBA", (4, 4), (58, 58, 57, 255))
        xj, yj = 0.1251, 0.1465
        zlo, zhi = 0.355, 0.925
        xend, yend = 0.458, 0.470

        def add_leaf(coords):
            q = Mesh()
            q.box(*coords, PREFIX + name + "_door")
            for ps, _, _ in q.faces:
                material = (
                    PREFIX + name
                    if _faces_source_camera(ps)
                    else PREFIX + name + "_dark"
                )
                m.face(ps, material, [_uv(p, values, art) for p in ps])

        add_leaf((xj - 0.003, xj + 0.010, yj, yend, zlo, zhi))
        add_leaf((xj, xend, yj - 0.010, yj + 0.003, zlo, zhi))
        frame, slat = PREFIX + name + "_frame", PREFIX + name + "_slat"
        rail = 0.012
        for y in (yj + 0.010, yend - rail - 0.010):
            m.box(xj + 0.0094, xj + 0.0134, y, y + rail, zlo, zhi, frame)
        for z in (zlo, zhi - rail):
            m.box(
                xj + 0.0084, xj + 0.0124, yj + 0.022, yend - 0.022, z, z + rail, frame
            )
        for x in (xj + 0.010, xend - rail - 0.010):
            m.box(x, x + rail, yj + 0.0004, yj + 0.0044, zlo, zhi, frame)
        for z in (zlo, zhi - rail):
            m.box(
                xj + 0.022, xend - 0.022, yj - 0.0006, yj + 0.0034, z, z + rail, frame
            )
        for z in [zlo + 0.070 + i * 0.037 for i in range(13)]:
            if z + 0.008 < zhi - rail:
                m.box(
                    xj + 0.0094,
                    xj + 0.0134,
                    yj + 0.052,
                    yend - 0.052,
                    z,
                    z + 0.008,
                    slat,
                )
                m.box(
                    xj + 0.052,
                    xend - 0.052,
                    yj + 0.0004,
                    yj + 0.0044,
                    z,
                    z + 0.008,
                    slat,
                )
    return (
        m,
        "One closed L-footprint counter shell with source-projected opaque outer finish, a continuous worktop at Surface/96*2.4494896, and two fitted inner leaves on the south facing.",
    )
