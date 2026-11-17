"""White rococo grand piano with raised lid, cabriole supports and original score."""

from pathlib import Path
from collections import deque
import sys, math
from PIL import Image, ImageDraw, ImageFilter

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh
from mesh_clip import clean_polygon

NAMES = {
    "shisan_otherfurniture_" + str(i)
    for i in tuple(range(72, 78)) + tuple(range(80, 86))
}
S_CELLS = ((0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2))
E_CELLS = ((0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1))

LID_OUTLINES = {
    "S": [
        (-0.29453, 1.83331),
        (-0.32107, 1.54437),
        (-0.05571, 1.37132),
        (-0.08225, 1.08237),
        (-0.08225, 0.64487),
        (-0.02918, 0.19151),
        (-0.00264, -0.20705),
        (0.42192, -0.27143),
        (0.74035, -0.24160),
        (1.43026, 1.73972),
        (0.95263, 1.78871),
        (-0.05571, 1.93382),
    ],
    "E": [
        (1.32966, 1.82133),
        (-0.39937, 1.82133),
        (-0.40988, -0.10714),
        (-0.39411, -0.48005),
        (-0.07353, -0.52090),
        (0.23128, -0.47008),
        (0.39945, 0.41679),
        (0.64646, 1.12661),
        (0.81989, 1.36835),
        (0.95653, 1.31354),
        (1.31915, 1.33036),
    ],
}
LID_POSES = {"S": (28.5, 1.21055), "E": (30.851213, 1.225255)}


def lid_source_mask(size, bounds, facing):
    angle, hz = LID_POSES[facing]
    angle = math.radians(angle)
    co, si = math.cos(angle), math.sin(angle)
    polygon = []
    for x, y in LID_OUTLINES[facing]:
        z = hz + (x + 0.4) * si
        x = -0.4 + (x + 0.4) * co
        if facing == "E":
            x, y = y, 1 - x
        polygon.append(
            (
                414 + 64 * (x - y) - bounds[0],
                254 + 32 * (x + y) - 78.383666 * z - bounds[1],
            )
        )
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    return mask.filter(ImageFilter.MinFilter(5))


def triangulate(poly):
    ids = list(range(len(poly)))
    out = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    if (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in ids
        )
        < 0
    ):
        ids.reverse()
    while len(ids) > 3:
        remove = next(
            (
                j
                for j, i in enumerate(ids)
                if abs(cross(poly[ids[j - 1]], poly[i], poly[ids[(j + 1) % len(ids)]]))
                < 1e-11
            ),
            None,
        )
        if remove is None:
            break
        ids.pop(remove)
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a = ids[j - 1]
            c = ids[(j + 1) % len(ids)]
            if cross(poly[a], poly[b], poly[c]) <= 1e-10:
                continue
            if any(
                all(
                    cross(poly[u], poly[v], poly[k]) >= -1e-10
                    for u, v in ((a, b), (b, c), (c, a))
                )
                for k in ids
                if k not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Piano contour cannot be triangulated")
    out.append(tuple(ids))
    return out


def round_profile(points, subdivisions=5):
    result = []
    for i in range(len(points) - 1):
        p1, p2 = points[i], points[i + 1]
        p0 = points[i - 1] if i else tuple(2 * a - b for a, b in zip(p1, p2))
        p3 = (
            points[i + 2]
            if i + 2 < len(points)
            else tuple(2 * b - a for a, b in zip(p1, p2))
        )
        for step in range(subdivisions):
            t = step / subdivisions
            result.append(
                tuple(
                    0.5
                    * (
                        2 * b
                        + (-a + c) * t
                        + (2 * a - 5 * b + 4 * c - d) * t * t
                        + (-a + 3 * b - 3 * c + d) * t * t * t
                    )
                    for a, b, c, d in zip(p0, p1, p2, p3)
                )
            )
    return result + [points[-1]]


def source_canvas(art, first, cells):
    canvas = Image.new("RGBA", (900, 700))
    for index, (gx, gy) in enumerate(cells, first):
        values, pixels = art["shisan_otherfurniture_" + str(index)]
        canvas.alpha_composite(
            pixels, (350 + 64 * (gx - gy) + values[4], 30 + 32 * (gx + gy) + values[5])
        )
    return canvas


def materials(images, art, pre):
    if pre + "photoS" in images:
        return
    if not art or not NAMES.issubset(art):
        raise ValueError("White piano requires all12 original sprites")
    for facing, first, cells in (("S", 72, S_CELLS), ("E", 80, E_CELLS)):
        canvas = source_canvas(art, first, cells)
        bounds = canvas.getbbox()
        raw = canvas.crop(bounds)
        photo = Image.new("RGBA", raw.size)
        photo.putdata(
            [
                c[:3] + (255,) if c[3] >= 200 else (224, 225, 216, 255)
                for c in raw.getdata()
            ]
        )
        photo.info["source_bounds"] = bounds
        photo.info["source_alpha"] = raw.getchannel("A")
        photo.info["source_rgba"] = raw
        images[pre + "photo" + facing] = photo
        fixture = Image.new("L", canvas.size)
        staymask = Image.new("L", canvas.size)
        d = ImageDraw.Draw(fixture)
        if facing == "S":
            d.polygon(
                [(278, 204), (304, 204), (342, 223), (337, 271), (276, 246)], fill=255
            )
            d.line([(378, 184), (393, 264)], fill=255, width=7)
            ImageDraw.Draw(staymask).line([(378, 184), (393, 264)], fill=255, width=7)
            d.line([(275, 204), (378, 184)], fill=255, width=6)
        else:
            d.polygon(
                [(480, 226), (531, 215), (542, 256), (491, 281), (476, 259)], fill=255
            )
        flags = list(fixture.crop(bounds).getdata())
        lid_pixels = list(lid_source_mask(raw.size, bounds, facing).getdata())
        for mode in ["lid", "harp"]:
            width, height = raw.size
            near = [None] * (width * height)
            queue = deque()
            data = list(raw.getdata())
            replace = []
            for i, (r, g, b, a) in enumerate(data):
                ok = (
                    a > 200
                    and not flags[i]
                    and (
                        (min(r, g, b) > 110 and max(r, g, b) - min(r, g, b) < 50)
                        if mode == "lid"
                        else (min(r, g, b) > 110 and max(r, g, b) - min(r, g, b) < 50)
                    )
                )
                if mode == "lid":
                    ok = ok and lid_pixels[i] > 0
                replace.append(not ok)
                if ok:
                    near[i] = (r, g, b, 255)
                    queue.append(i)
            while queue:
                i = queue.popleft()
                x, y = i % width, i // width
                for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= xx < width and 0 <= yy < height:
                        j = yy * width + xx
                        if near[j] is None:
                            near[j] = near[i]
                            queue.append(j)
            tex = Image.new("RGBA", raw.size)
            if mode == "harp":
                tex.putdata(
                    [
                        (
                            near[i]
                            if data[i][3] < 200 or flags[i]
                            else data[i][:3] + (255,)
                        )
                        for i in range(len(data))
                    ]
                )
            else:
                tex.putdata([near[i] for i in range(len(data))])
            if mode == "harp" and facing == "S":
                for i, flag in enumerate(staymask.crop(bounds).getdata()):
                    if not flag:
                        continue
                    x, y = i % width, i // width
                    chosen = None
                    for distance in range(1, 10):
                        for xx in (x - distance, x + distance):
                            j = y * width + xx
                            if 0 <= xx < width and not flags[j] and data[j][3] >= 200:
                                chosen = data[j][:3] + (255,)
                                break
                        if chosen:
                            break
                    if chosen:
                        tex.putpixel((x, y), chosen)
            tex.info["source_bounds"] = bounds
            images[pre + mode + facing] = tex
    source = images[pre + "harpS"]
    target = images[pre + "harpE"]
    sb = source.info["source_bounds"]
    eb = target.info["source_bounds"]
    visible = Image.new("L", target.size)
    d = ImageDraw.Draw(visible)
    d.polygon(
        [
            (x - eb[0], y - eb[1])
            for x, y in [(506, 184), (548, 208), (558, 227), (480, 272), (441, 266)]
        ],
        fill=255,
    )
    for yy in range(target.height):
        for xx in range(target.width):
            if visible.getpixel((xx, yy)):
                continue
            a = (xx + eb[0] - 414) / 64
            b = (yy + eb[1] - 254 + 78.383666 * 1.12) / 32
            x = (a - b + 2) / 2
            y = (a + b) / 2
            sx = round(414 + 64 * (x - y) - sb[0])
            sy = round(254 + 32 * (x + y) - 78.383666 * 1.12 - sb[1])
            target.putpixel(
                (xx, yy),
                source.getpixel(
                    (
                        max(0, min(source.width - 1, sx)),
                        max(0, min(source.height - 1, sy)),
                    )
                ),
            )
    colors = {
        "paint": (196, 195, 180),
        "edge": (224, 225, 216),
        "gold": (183, 132, 36),
        "goldlight": (221, 178, 75),
        "bronze": (95, 62, 19),
        "dark": (29, 28, 23),
        "white": (204, 207, 196),
        "keyblack": (19, 21, 20),
        "wood": (94, 49, 23),
        "strings": (142, 101, 45),
        "paperedge": (194, 197, 176),
    }
    for k, col in colors.items():
        images[pre + k] = Image.new("RGBA", (8, 8), col + (255,))
    tex = Image.new("RGBA", (8, 64))
    for row in range(64):
        t = max(0, min(1, (row - 25) / 23))
        color = tuple(
            round(a * (1 - t) + b * t) for a, b in zip((204, 207, 196), (114, 116, 105))
        ) + (255,)
        for x in range(8):
            tex.putpixel((x, row), color)
    images[pre + "white"] = tex


def partition_normals(mesh, props):
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = sorted(props["_GridCells"])
    out = Mesh()
    for index, (ps, ma, uv) in enumerate(mesh.faces):
        smooth = mesh.face_normals.get(index)
        data = [
            (p, tuple(t) + (tuple(n) if smooth else ()))
            for p, t, n in zip(ps, uv, smooth or [None] * len(ps))
        ]
        for x, y in cells:
            dx, dy = x - gx, y - gy
            if not (dx or dy):
                continue
            limit = (dx * dx + dy * dy) / 2
            if (x, y) < (gx, gy) and all(
                abs(dx * p[0] + dy * p[1] - limit) < 1e-12 for p, t in data
            ):
                data = []
                break
            result = []
            if not data:
                break
            previous = data[-1]
            before = dx * previous[0][0] + dy * previous[0][1] - limit
            for vertex in data:
                current = dx * vertex[0][0] + dy * vertex[0][1] - limit
                if (before <= 0) != (current <= 0):
                    t = before / (before - current)
                    result.append(
                        (
                            tuple(
                                previous[0][i] + t * (vertex[0][i] - previous[0][i])
                                for i in range(3)
                            ),
                            tuple(
                                previous[1][i] + t * (vertex[1][i] - previous[1][i])
                                for i in range(len(vertex[1]))
                            ),
                        )
                    )
                if current <= 0:
                    result.append(vertex)
                previous, before = vertex, current
            data = result
        data = clean_polygon(data)
        if len(data) < 3:
            continue
        normals = None
        if smooth:
            normals = []
            for p, t in data:
                n = t[2:]
                length = math.sqrt(sum(q * q for q in n))
                normals.append(tuple(q / length for q in n))
        out.face([p for p, t in data], ma, [t[:2] for p, t in data], normals)
    return out


def clip_plane(mesh, nx, ny, limit):
    out = Mesh()
    for index, (ps, key, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        data = [
            (p, tuple(t) + (tuple(n) if normals else ()))
            for p, t, n in zip(ps, uv, normals or [None] * len(ps))
        ]
        result = []
        previous = data[-1]
        before = nx * previous[0][0] + ny * previous[0][1] - limit
        for vertex in data:
            current = nx * vertex[0][0] + ny * vertex[0][1] - limit
            if (before <= 0) != (current <= 0):
                t = before / (before - current)
                result.append(
                    (
                        tuple(
                            previous[0][i] + t * (vertex[0][i] - previous[0][i])
                            for i in range(3)
                        ),
                        tuple(
                            previous[1][i] + t * (vertex[1][i] - previous[1][i])
                            for i in range(len(vertex[1]))
                        ),
                    )
                )
            if current <= 0:
                result.append(vertex)
            previous, before = vertex, current
        result = clean_polygon(result)
        if len(result) >= 3:
            nn = None
            if normals:
                nn = []
                for p, t in result:
                    nn.append(tuple(t[2:]))
            out.face([p for p, t in result], key, [t[:2] for p, t in result], nn)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "piano_white_"
    materials(images, source_art, pre)
    facing = props["Facing"]
    bounds = images[pre + "photo" + facing].info["source_bounds"]
    m = Mesh()

    def uvart(p, view=None):
        view = view or facing
        bound = images[pre + "photo" + view].info["source_bounds"]
        x, y, z = p
        if view == "E":
            x, y = y, 1 - x
        return (
            max(0, min(1, (414 + 64 * (x - y) - bound[0]) / (bound[2] - bound[0]))),
            max(
                0,
                min(
                    1,
                    (254 + 32 * (x + y) - 78.383666 * z - bound[1])
                    / (bound[3] - bound[1]),
                ),
            ),
        )

    def source_visible(ps):
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        camera = (
            (-0.612372, 0.612372, 0.5) if facing == "E" else (0.612372, 0.612372, 0.5)
        )
        return sum(a * b for a, b in zip(normal, camera)) > 0

    def face(ps, key, uv=None):
        if key == "photo" + facing and not source_visible(ps):
            key = "paint"
            uv = None
        if uv is None and key.startswith("lid"):
            angle = math.radians(28.5 if facing == "S" else 30.851213)
            c, s = math.cos(angle), math.sin(angle)
            height = 1.21055 if facing == "S" else 1.225255
            target = key[-1]
            other = math.radians(28.5 if target == "S" else 30.851213)
            co, si = math.cos(other), math.sin(other)
            hz = 1.21055 if target == "S" else 1.225255
            uv = []
            for x, y, z in ps:
                u = c * (x + 0.4) + s * (z - height)
                depth = -s * (x + 0.4) + c * (z - height)
                uv.append(
                    uvart(
                        (-0.4 + u * co - depth * si, y, hz + u * si + depth * co),
                        target,
                    )
                )
        elif uv is None and key.startswith(("photo", "harp")):
            uv = [uvart(p, key[-1]) for p in ps]
        m.face(ps, pre + key, uv)

    def box(a, b, c, d, e, f, key):
        q = Mesh()
        q.box(a, b, c, d, e, f, pre + key)
        for ps, k, uv in q.faces:
            face(ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])

    def seg(a, b, r, key, sides=6):
        q = Mesh()
        q.segment(a, b, r, pre + key, sides)
        for ps, k, uv in q.faces:
            face(ps, key, uv)

    def pipe_loop(points, radius, key):
        q = Mesh()
        rings = []
        for i, p in enumerate(points):
            a, b = points[i - 1], points[(i + 1) % len(points)]
            t = [b[j] - a[j] for j in range(3)]
            length = math.sqrt(sum(v * v for v in t))
            t = [v / length for v in t]
            ref = (0, 0, 1)
            u = tuple(
                ref[(j + 1) % 3] * t[(j + 2) % 3] - ref[(j + 2) % 3] * t[(j + 1) % 3]
                for j in range(3)
            )
            length = math.sqrt(sum(x * x for x in u))
            u = tuple(x / length for x in u)
            v = tuple(
                t[(j + 1) % 3] * u[(j + 2) % 3] - t[(j + 2) % 3] * u[(j + 1) % 3]
                for j in range(3)
            )
            rings.append(
                [
                    tuple(
                        p[j]
                        + radius
                        * (
                            u[j] * math.cos(k * math.tau / 6)
                            + v[j] * math.sin(k * math.tau / 6)
                        )
                        for j in range(3)
                    )
                    for k in range(6)
                ]
            )
        for i, a in enumerate(rings):
            b = rings[(i + 1) % len(rings)]
            for j in range(6):
                k = (j + 1) % 6
                q.face(
                    [a[j], a[k], b[k], b[j]],
                    pre + key,
                    [(0, 0), (1, 0), (1, 1), (0, 1)],
                )
        q.smooth({pre + key})
        m.add(q)

    def solid(poly, z0, z1, key, top=None, transform=None, bottom=None):
        point = transform or (lambda x, y, z: (x, y, z))
        tris = triangulate(poly)
        origin = point(0, 0, 0)
        basis = [
            tuple(
                point(*(1 if k == j else 0 for k in range(3)))[i] - origin[i]
                for i in range(3)
            )
            for j in range(3)
        ]
        flip = (
            sum(
                basis[0][i]
                * (
                    basis[1][(i + 1) % 3] * basis[2][(i + 2) % 3]
                    - basis[1][(i + 2) % 3] * basis[2][(i + 1) % 3]
                )
                for i in range(3)
            )
            < 0
        )

        def cap(ps, key):
            face(ps[::-1] if flip else ps, key)

        for tri in tris:
            cap([point(*poly[i], z1) for i in tri], top or key)
            cap([point(*poly[i], z0) for i in tri[::-1]], bottom or key)
        area = sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        ring = poly if area > 0 else poly[::-1]
        for i, (x, y) in enumerate(ring):
            a, b = ring[(i + 1) % len(ring)]
            cap(
                [point(x, y, z0), point(a, b, z0), point(a, b, z1), point(x, y, z1)],
                key,
            )

    photo = "photo" + facing

    def facecase(points, key):
        if not key.startswith("photo") or key == photo:
            face(points, key)
            return
        profile = (
            [
                (-0.25, 0.45),
                (-0.16, 0.65),
                (0.40, 0.73),
                (1.12, 0.82),
                (1.34, 0.98),
                (1.52, 1.24),
                (1.76, 1.38),
                (2.02, 1.38),
            ]
            if key == "photoS"
            else [(-0.52, -0.07), (-0.48, -0.39), (-0.10, -0.41), (2.02, -0.41)]
        )
        tex = []
        for x, y, z in points:
            yy = max(profile[0][0], min(profile[-1][0], y))
            xx = profile[-1][1]
            for (a, u), (b, v) in zip(profile, profile[1:]):
                if a <= yy <= b:
                    xx = u + (v - u) * (yy - a) / (b - a)
                    break
            tex.append(uvart((xx, yy, z), key[-1]))
        face(points, key, tex)

    outline = [
        (-0.41, 2.02),
        (1.38, 2.02),
        (1.38, 1.76),
        (1.24, 1.52),
        (0.92, 1.34),
        (0.68, 1.12),
        (0.40, 0.42),
    ] + round_profile(
        [(0.23, -0.47), (-0.07, -0.52), (-0.39, -0.48), (-0.41, -0.10)], 4
    )
    if (
        sum(
            outline[i][0] * outline[(i + 1) % len(outline)][1]
            - outline[(i + 1) % len(outline)][0] * outline[i][1]
            for i in range(len(outline))
        )
        < 0
    ):
        outline.reverse()
    if facing == "S":
        outline = [
            (-0.41, 2.02),
            (1.38, 2.02),
            (1.38, 1.76),
            (1.24, 1.52),
            (0.98, 1.34),
            (0.82, 1.12),
            (0.73, 0.40),
        ] + round_profile(
            [
                (0.65, -0.16),
                (0.45, -0.25),
                (0.10, -0.20),
                (-0.11, -0.125),
                (-0.13, 0.10),
            ],
            4,
        )
        if (
            sum(
                outline[i][0] * outline[(i + 1) % len(outline)][1]
                - outline[(i + 1) % len(outline)][0] * outline[i][1]
                for i in range(len(outline))
            )
            < 0
        ):
            outline.reverse()
    dense = []
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        steps = max(1, math.ceil(math.dist(a, b) / 0.12))
        for j in range(steps):
            dense.append(tuple(a[k] + (b[k] - a[k]) * j / steps for k in range(2)))
    outline = dense
    alpha = images[pre + "photo" + facing].info["source_alpha"]

    def skirtbottom(x, y):
        if facing == "E":
            x, y = y, 1 - x
        px = round(414 + 64 * (x - y) - bounds[0])
        base = 254 + 32 * (x + y) - bounds[1]
        if not 0 <= px < alpha.width:
            return 0.85
        seen = False
        for j in range(81):
            z = 1.02 - j * 0.005
            py = round(base - 78.383666 * z)
            opaque = 0 <= py < alpha.height and alpha.getpixel((px, py)) >= 200
            if opaque:
                seen = True
            elif seen:
                return max(0.67, min(0.88, z + 0.012))
        return 0.67 if seen else 0.85

    def inset(width):
        result = []
        for i, p in enumerate(outline):
            a = outline[i - 1]
            b = outline[(i + 1) % len(outline)]
            u = (p[0] - a[0], p[1] - a[1])
            v = (b[0] - p[0], b[1] - p[1])
            lu, lv = math.hypot(*u), math.hypot(*v)
            nu = (-u[1] / lu, u[0] / lu)
            nv = (-v[1] / lv, v[0] / lv)
            factor = width / (1 + sum(a * b for a, b in zip(nu, nv)))
            result.append(tuple(p[j] + factor * (nu[j] + nv[j]) for j in range(2)))
        return result

    inner = inset(0.025)
    skirtinner = inset(0.014)
    solid(outline, 0.80, 0.885, "paint")
    solid(inner, 1.10, 1.12, "wood", "harp" + facing)
    lowerbead = []
    for i, (x, y) in enumerate(outline):
        j = (i + 1) % len(outline)
        a, b = outline[j]
        xi, yi = inner[i]
        ai, bi = inner[j]
        hi = 1.18
        length = math.hypot(a - x, b - y)
        nx, ny = (b - y) / length, (x - a) / length
        svisible = nx + ny > 0.15
        evisible = -nx + ny > 0.15
        finish = (
            photo
            if svisible and evisible
            else "photoS" if svisible else "photoE" if evisible else "paint"
        )
        facecase([(x, y, 0.885), (a, b, 0.885), (a, b, hi), (x, y, hi)], finish)
        zi = skirtbottom(x, y)
        zj = skirtbottom(a, b)
        xo, yo = skirtinner[i]
        ao, bo = skirtinner[j]
        facecase([(x, y, zi), (a, b, zj), (a, b, 0.885), (x, y, 0.885)], finish)
        face([(xo, yo, 0.885), (ao, bo, 0.885), (ao, bo, zj), (xo, yo, zi)], "paint")
        face([(x, y, 0.885), (a, b, 0.885), (ao, bo, 0.885), (xo, yo, 0.885)], "gold")
        face([(x, y, zi), (xo, yo, zi), (ao, bo, zj), (a, b, zj)], "gold")
        face([(xi, yi, hi), (ai, bi, hi), (ai, bi, 0.885), (xi, yi, 0.885)], "paint")
        face([(x, y, 0.885), (xi, yi, 0.885), (ai, bi, 0.885), (a, b, 0.885)], "paint")
        face([(x, y, hi), (a, b, hi), (ai, bi, hi), (xi, yi, hi)], photo)
        lowerbead.append((x, y, zi))
    pipe_loop([(x, y, 1.185) for x, y in outline], 0.010, "gold")
    pipe_loop(lowerbead, 0.010, "gold")
    case = m
    m = Mesh()
    lid = LID_OUTLINES[facing]
    degrees, hz = LID_POSES[facing]
    angle = math.radians(degrees)
    co, si = math.cos(angle), math.sin(angle)

    def lidpoint(x, y, z):
        return (-0.4 + (x + 0.4) * co - z * si, y, hz + (x + 0.4) * si + z * co)

    solid(lid, 0, 0.024, "lid" + facing, top="lidE", bottom="lidS", transform=lidpoint)
    for i, (x, y) in enumerate(lid):
        a, b = lid[(i + 1) % len(lid)]
        seg(lidpoint(x, y, 0.009), lidpoint(a, b, 0.009), 0.009, "gold", 6)
    for x in (-0.30, 0.05, 0.40, 0.75, 1.10):
        q = Mesh()
        q.box(
            x,
            x + 0.045,
            1.725 if facing == "S" else 1.315,
            1.755 if facing == "S" else 1.345,
            0.024,
            0.036,
            pre + "bronze",
        )
        for ps, k, uv in q.faces:
            face([lidpoint(*p) for p in ps], "bronze", uv)
    if facing == "E":
        for y in (-0.3, 0.2, 0.7, 1.2, 1.65):
            seg((-0.4, y, 1.18), lidpoint(-0.4, y, 0), 0.012, "gold", 6)
    else:
        for y in (1.65, 1.78):
            seg((-0.36, y, 1.18), lidpoint(-0.31, y, 0), 0.012, "gold", 6)
    lidmesh = m
    m = case
    if facing == "S":
        m.add(lidmesh)
    stay = lidpoint(1.43, 1.74, 0) if facing == "S" else lidpoint(1.20, 1.82, 0)
    base = (1.395, 1.725, 1.16) if facing == "S" else (1.30, 1.76, 1.17)
    seg(stay, base, 0.010, "bronze", 7)
    box(
        base[0] - 0.04,
        base[0] + 0.04,
        base[1] - 0.04,
        base[1] + 0.04,
        1.14,
        1.18,
        "gold",
    )
    # An individually built keyboard preserves all 88 pitches, including both end keys.
    front = 2.43 if facing == "S" else 2.395
    start = -0.20 if facing == "S" else -0.25
    width = (1.4 if facing == "S" else 1.5) / 52
    box(-0.42, 1.39, 1.97, front, 0.765, 0.815, "paint")
    box(start, start + width * 52, 2.05, front - 0.005, 0.813, 0.815, "dark")
    w = 0
    for midi in range(21, 109):
        if midi % 12 in (0, 2, 4, 5, 7, 9, 11):
            x = start + w * width
            box(
                x + 0.0006,
                x + width - 0.0006,
                2.05,
                front - 0.005,
                0.815,
                0.846,
                "white",
            )
            w += 1
        else:
            x = start + w * width
            box(
                x - width * 0.28,
                x + width * 0.28,
                2.05,
                2.315 if facing == "S" else 2.29,
                0.846,
                0.858,
                "keyblack",
            )
    box(-0.40, 1.38, 2.025, 2.065, 0.84, 1.055, "paint")
    box(-0.42, 1.39, front - 0.02, front, 0.78, 0.84, "edge")
    seg((-0.42, front, 0.79), (1.39, front, 0.79), 0.009, "gold", 6)
    cheek = [
        (1.98, 0.815),
        (front, 0.815),
        (front, 0.875),
        (front - 0.06, 0.90),
        (2.20, 0.97),
        (2.10, 1.075),
        (2.025, 1.13),
        (1.98, 1.13),
    ]
    for x in (-0.42, 1.29):
        solid(
            cheek,
            0,
            0.10,
            "paint",
            photo,
            transform=lambda y, z, d: (x + d, y, z),
            bottom=photo,
        )
        for a, b in zip(cheek[2:7], cheek[3:8]):
            seg((x + 0.05, a[0], a[1]), (x + 0.05, b[0], b[1]), 0.009, "gold", 6)
    box(0.05, 1.0, 1.98, 2.07, 1.04, 1.13, "paint")
    # The side platforms carry original gold tracery as a finish on finite white panels.
    for x0, x1 in ((-0.36, 0.05), (1.0, 1.32)):
        box(x0, x1, 1.83, 2.10, 1.08, 1.13, "paint")
        solid(
            [(x0, 1.83), (x1, 1.83), (x1, 2.10), (x0, 2.10)], 1.13, 1.145, "gold", photo
        )
    body = m
    m = Mesh()

    # A real open score sits on an open filigree desk rather than filling its holes with a photograph.
    def deskpoint(x, t, depth=0):
        return (x, 2.25 - 0.15 * t + depth, 1.17 + 0.31 * t)

    raw = images[pre + photo].info["source_rgba"]
    for x0, x1 in ((-0.04, 0.18), (0.78, 1.04)):
        nx, nt = 16, 32
        filled = set()
        for i in range(nx):
            for j in range(nt):
                p = deskpoint(x0 + (x1 - x0) * (i + 0.5) / nx, (j + 0.5) * 1.12 / nt)
                u, v = uvart(p)
                r, g, b, a = raw.getpixel(
                    (
                        min(raw.width - 1, int(u * raw.width)),
                        min(raw.height - 1, int(v * raw.height)),
                    )
                )
                if a > 180 and r > 70 and g > 40 and r > g * 1.015 and g > b * 1.04:
                    filled.add((i, j))
        remaining = filled.copy()
        components = []
        while remaining:
            group = [remaining.pop()]
            for i, j in group:
                for q in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                    if q in remaining:
                        remaining.remove(q)
                        group.append(q)
            components.append(group)
        filled = set(max(components, key=len))
        j = min(j for i, j in filled)
        i = min((i for i, jj in filled if jj == j), key=lambda i: abs(i - nx / 2))
        x = x0 + (x1 - x0) * (i + 0.5) / nx
        seg(
            deskpoint(x, 0, -0.008),
            deskpoint(x, (j + 0.5) * 1.12 / nt, -0.007),
            0.008,
            "gold",
            6,
        )
        images[pre + photo].info.setdefault("fretwork_masks", {})[(x0, x1)] = (
            nx,
            nt,
            frozenset(filled),
        )
        pending = filled.copy()
        while pending:
            i, j = min(pending, key=lambda p: (p[1], p[0]))
            w = 1
            while (i + w, j) in pending:
                w += 1
            h = 1
            while all((k, j + h) in pending for k in range(i, i + w)):
                h += 1
            pending.difference_update(
                (k, l) for k in range(i, i + w) for l in range(j, j + h)
            )
            a = x0 + (x1 - x0) * i / nx
            b = x0 + (x1 - x0) * (i + w) / nx
            t0 = j * 1.12 / nt
            t1 = (j + h) * 1.12 / nt
            ps = [
                deskpoint(a, t1),
                deskpoint(b, t1),
                deskpoint(b, t0),
                deskpoint(a, t0),
            ]
            face(ps, photo)
            face([(x, y - 0.014, z) for x, y, z in ps[::-1]], "gold")
        walls = {}
        for i, j in filled:
            for k, neighbour in enumerate(
                ((i, j + 1), (i + 1, j), (i, j - 1), (i - 1, j))
            ):
                if neighbour in filled:
                    continue
                line = (
                    (j + 1 if k == 0 else j) if k % 2 == 0 else (i + 1 if k == 1 else i)
                )
                walls.setdefault((k, line), set()).add(i if k % 2 == 0 else j)
        for (k, line), units in sorted(walls.items()):
            while units:
                lo = min(units)
                hi = lo + 1
                while hi in units:
                    hi += 1
                units.difference_update(range(lo, hi))
                if k % 2 == 0:
                    a = deskpoint(x0 + (x1 - x0) * lo / nx, line * 1.12 / nt)
                    b = deskpoint(x0 + (x1 - x0) * hi / nx, line * 1.12 / nt)
                else:
                    a = deskpoint(x0 + (x1 - x0) * line / nx, lo * 1.12 / nt)
                    b = deskpoint(x0 + (x1 - x0) * line / nx, hi * 1.12 / nt)
                if k in (1, 2):
                    a, b = b, a
                face(
                    [(a[0], a[1] - 0.014, a[2]), (b[0], b[1] - 0.014, b[2]), b, a],
                    "gold",
                )
    seg(deskpoint(-0.04, 0, 0.002), deskpoint(1.04, 0, 0.002), 0.012, "gold", 6)
    for x in (0.05, 0.90):
        seg((x, 2.07, 1.12), deskpoint(x, 0), 0.018, "gold", 6)
    for left, right in ((0.18, 0.48), (0.48, 0.78)):
        for j in range(3):
            a = left + (right - left) * j / 3
            b = left + (right - left) * (j + 1) / 3

            def page(x, t):
                p = deskpoint(x, t, 0.012 + 0.018 * abs(x - 0.48) / 0.30)
                return p

            ps = [page(a, 0), page(b, 0), page(b, 1), page(a, 1)][::-1]
            face(ps, photo)
            face([(x, y - 0.008, z) for x, y, z in ps[::-1]], "paperedge")
            for k in range(4):
                if k == 1 and not (right >= 0.78 and j == 2):
                    continue
                if k == 3 and not (left <= 0.18 and j == 0):
                    continue
                q = ps[(k + 1) % 4]
                p = ps[k]
                face(
                    [(p[0], p[1] - 0.008, p[2]), (q[0], q[1] - 0.008, q[2]), q, p],
                    "paperedge",
                    [(0, 1), (1, 1), (1, 0), (0, 0)],
                )
    desk = m
    m = body
    # Cabriole supports bend between the gilded knees and flared grounded feet.
    main = m
    supports = []
    feet = (
        ((266, 306), (360, 354), (436, 253))
        if facing == "S"
        else ((469, 353), (560, 307), (329, 283))
    )
    owners = (74, 77, 76) if facing == "S" else (85, 84, 81)
    for leg, (px, py) in enumerate(feet):
        m = Mesh()
        zfoot = 0.045
        xx = (px - 414) / 64
        yy = (py - 254 + 78.383666 * zfoot) / 32
        x, y = (xx + yy) / 2, (yy - xx) / 2
        if facing == "E":
            x, y = 1 - y, x
        sign = 0 if leg == 0 else -1
        height = 0.80 if leg < 2 else 0.89
        stations = [
            (0.045, 0, 0, 0.075, 0.085),
            (0.10, 0, 0, 0.075, 0.075),
            (0.19, sign * 0.06, -0.015, 0.052, 0.055),
            (0.34, sign * 0.11, -0.04, 0.045, 0.050),
            (0.51, sign * 0.075, -0.09, 0.055, 0.063),
            (0.67, sign * 0.005, -0.10, 0.09, 0.08),
            (height, 0, -0.10, 0.10, 0.09),
        ]
        if leg < 2:
            target = (-0.40, 2.10) if leg == 0 else (1.36, 2.10)
            stations = [
                (
                    z,
                    dx + (target[0] - x) * z / 0.80,
                    dy + (target[1] - y + 0.10) * z / 0.80,
                    rx,
                    ry,
                )
                for z, dx, dy, rx, ry in stations
            ]
        else:
            height = 0.72
            target = (0.60, 0.20) if facing == "S" else (-0.40, 0.20)
            stations = [
                (
                    z,
                    dx + (target[0] - x) * z / 0.89,
                    dy + (target[1] - y + 0.10) * z / 0.89,
                    rx,
                    ry,
                )
                for z, dx, dy, rx, ry in stations
            ]
            stations = [
                (z * 0.72 / 0.89, dx, dy, rx, ry) for z, dx, dy, rx, ry in stations
            ]
        rings = []
        for z, dx, dy, rx, ry in stations:
            rings.append(
                [
                    (
                        x + dx + rx * math.cos(j * math.tau / 8),
                        y + dy + ry * math.sin(j * math.tau / 8),
                        z,
                    )
                    for j in range(8)
                ]
            )
        face(rings[0][::-1], "paint")
        face(rings[-1], "paint")
        for a, b in zip(rings, rings[1:]):
            for j in range(8):
                k = (j + 1) % 8
                face([a[j], a[k], b[k], b[j]], photo)
        q = Mesh()
        q.ellipsoid(x, y, 0.045, 0.078, 0.088, 0.045, pre + "paint", 10, 4)
        for ps, ma, uv in q.faces:
            face(ps, photo)
        if facing == "S" and leg == 2:
            supports.append((76, m))
            m = Mesh()
        # Sculpted leaves give the gold knee mounts volume while retaining their original surface detail.
        kx, ky = target
        knee = 0.67 if leg < 2 else 0.71
        for dx, dy, dz, rx, ry, rz in [
            (0, 0, knee, 0.135, 0.12, 0.12),
            (-0.09, 0, knee - 0.08, 0.05, 0.09, 0.10),
            (0.09, 0, knee - 0.08, 0.05, 0.09, 0.10),
            (0, -0.08, knee + 0.035, 0.09, 0.045, 0.075),
        ]:
            q = Mesh()
            q.ellipsoid(kx + dx, ky + dy, dz, rx, ry, rz, pre + "gold", 8, 4)
            for ps, ma, uv in q.faces:
                face(ps, photo if source_visible(ps) else "gold")
        supports.append((75 if facing == "S" and leg == 2 else owners[leg], m))
    m = main
    # A scalloped front stretcher and central carved pedal plate join the two front legs.
    shape = []
    for j in range(25):
        x = -0.30 + 1.5 * j / 24
        shape.append(
            (
                x,
                0.235
                + 0.09 * math.sin(j / 24 * math.pi)
                + 0.025 * math.sin(j / 24 * math.tau * 3),
            )
        )
    shape += [(x, z - 0.10) for x, z in shape[::-1]]
    solid(shape, 0, 0.065, "paint", photo, transform=lambda x, z, d: (x, 2.07 + d, z))
    pedal = [
        (0.23, 0.18),
        (0.28, 0.24),
        (0.36, 0.25),
        (0.40, 0.31),
        (0.48, 0.27),
        (0.57, 0.31),
        (0.62, 0.25),
        (0.71, 0.24),
        (0.75, 0.18),
        (0.68, 0.13),
        (0.58, 0.12),
        (0.55, 0.07),
        (0.44, 0.10),
        (0.36, 0.07),
        (0.33, 0.12),
    ]
    solid(
        pedal,
        0,
        0.085,
        "paint",
        photo,
        transform=lambda x, z, d: (x + 0.12, 2.16 + d, z),
    )
    for x in (0.44, 0.58, 0.72):
        seg((x, 2.04, 0.77), (x, 2.18, 0.22), 0.004, "bronze", 6)
        seg((x, 2.20, 0.14), (x, 2.28, 0.069), 0.008, "gold", 6)
        q = Mesh()
        q.ellipsoid(x, 2.29, 0.069, 0.025, 0.062, 0.012, pre + "gold", 10, 4)
        m.add(q)
    anchors = []
    for px, py in feet:
        a = (px - 414) / 64
        b = (py - 254 + 78.383666 * 0.045) / 32
        x, y = (a + b) / 2, (b - a) / 2
        if facing == "E":
            x, y = 1 - y, x
        anchors.append((x, y))
    for end in anchors[:2]:
        startpoint = anchors[2]
        dx, dy = end[0] - startpoint[0], end[1] - startpoint[1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length * 0.035, dx / length * 0.035
        outline2 = []
        for j in range(19):
            t = j / 18
            outline2.append(
                (
                    t,
                    0.40
                    + 0.07 * math.sin(t * math.pi)
                    + 0.035 * math.sin(t * math.tau * 2),
                )
            )
        outline2 += [(t, z - 0.11) for t, z in outline2[::-1]]
        solid(
            outline2,
            0,
            1,
            "paint",
            photo,
            transform=lambda t, z, d: (
                startpoint[0] + dx * t + nx * (2 * d - 1),
                startpoint[1] + dy * t + ny * (2 * d - 1),
                z,
            ),
            bottom=photo,
        )
    m.smooth({pre + "photoS", pre + "photoE"})
    if facing == "E":
        m = m.transformed(270, dy=1)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (0, 1), (0, 2), (1, 2)) if facing == "S" else E_CELLS
    result = (
        Mesh()
        if facing == "S" and (gx, gy) in ((1, 0), (1, 1))
        else partition_normals(m.transformed(dx=-gx, dy=-gy), p)
    )
    desk.smooth({pre + photo})
    if facing == "E":
        if name.endswith("_82"):
            result.add(desk.transformed(270, dy=1).transformed(dx=-gx, dy=-gy))
    elif name.endswith("_74"):
        result.add(clip_plane(desk, 1, -1, -1.96875).transformed(dx=-gx, dy=-gy))
    elif name.endswith("_73"):
        result.add(clip_plane(desk, -1, 1, 1.96875).transformed(dx=-gx, dy=-gy))
    for owner, component in supports:
        if name != "shisan_otherfurniture_" + str(owner):
            continue
        component.smooth({pre + photo, pre + "paint", pre + "gold"})
        if facing == "E":
            component = component.transformed(270, dy=1)
        result.add(component.transformed(dx=-gx, dy=-gy))
    if facing == "E":
        lidmesh = lidmesh.transformed(270, dy=1)
        part = None
        if name.endswith("_81"):
            part = clip_plane(lidmesh, 1, -1, -0.96875)
        if name.endswith("_80"):
            part = clip_plane(clip_plane(lidmesh, -1, 1, 0.96875), 1, -1, 0.03125)
        if name.endswith("_82"):
            part = clip_plane(lidmesh, -1, 1, -0.03125)
        if part:
            result.add(part.transformed(dx=-gx, dy=-gy))
    for index, normals in result.face_normals.items():
        ps = result.faces[index][0]
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        f = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(x * x for x in f))
        f = tuple(x / length for x in f)
        result.face_normals[index] = [
            (
                tuple(q / math.sqrt(sum(v * v for v in n)) for q in n)
                if sum(n[j] * f[j] for j in range(3)) > 0.05
                else f
            )
            for n in normals
        ]
    return (
        result,
        "White and gold rococo grand piano with shaped raised lid,88 keys,open original score,filigree desk,cabriole legs and scalloped pedal stretcher",
    )
