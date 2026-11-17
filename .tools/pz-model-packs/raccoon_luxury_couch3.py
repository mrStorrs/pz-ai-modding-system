"""Two-cell cognac chaise with an upholstered headboard, low side rail and three cushions."""

import math
from collections import deque
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh
from begonia_furniture import material
from grid_layout import canonical_grid

NAMES = {f"shisan_livingroom_{i}" for i in range(40, 48)}
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
PREFIX = "luxury_couch3_"

KNOBS = {
    "seat_z": 0.45999999999999996,
    "arm_z": 0.832,
    "rail_z": 0.605,
    "pillow_x": -0.1152,
    "pillow_y": -0.0582,
    "pillow_z": 0.66,
    "pillow_w": 0.32999999999999996,
    "yellow_z": 0.56,
    "yellow_angle": 1.15,
    "small_z": 0.59,
    "x_scale": 0.951,
    "y_scale": 1.0399999999999998,
    "yellow_x": 0.48862500000000003,
    "yellow_y": -0.175,
    "yellow_w": 0.22499999999999998,
    "yellow_h": 0.23,
    "pillow_h": 0.245,
    "yellow_yaw": -0.14999999999999997,
}


def world(p, view):
    x, y, z = p
    return {
        "S": (x - 0.0625, y, z),
        "E": (y - 0.015625, 1 - x - 0.078125, z),
        "N": (1 - x + 0.0078125, -y - 0.0390625, z),
        "W": (-y - 0.046875, x - 0.078125, z),
    }[view]


def projection(p, view):
    x, y, z = world(p, view)
    return 224 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def unit(p):
    d = math.sqrt(sum(x * x for x in p))
    return tuple(x / d for x in p) if d else (0, 0, 1)


def rounded(m, bounds, r, key, sub=6, wrinkle=0):
    template = Mesh()
    template.box(*bounds, key)
    center = [sum(bounds[2 * i : 2 * i + 2]) / 2 for i in range(3)]
    half = [(bounds[2 * i + 1] - bounds[2 * i]) / 2 for i in range(3)]
    radius = min(r, min(half) * 0.95)

    def point(p):
        q = [p[i] - center[i] for i in range(3)]
        core = [max(-half[i] + radius, min(half[i] - radius, q[i])) for i in range(3)]
        v = unit([q[i] - core[i] for i in range(3)])
        out = [center[i] + core[i] + radius * v[i] for i in range(3)]
        if wrinkle:
            edge = abs(q[0]) / half[0]
            height = (q[2] / half[2] + 1) / 2
            out[1] += (
                wrinkle
                * math.sin(q[0] * 55 + height * 4)
                * math.sin(math.pi * height)
                * edge**4
            )
            out[2] += (
                wrinkle * 0.4 * math.sin(q[1] * 41 + q[0] * 7) * max(0, q[2] / half[2])
            )
        return tuple(out)

    for face, k, uv in template.faces:
        a, b, c, d = face
        rows = []
        for j in range(sub + 1):
            v = j / sub
            row = []
            for i in range(sub + 1):
                u = i / sub
                row.append(
                    point(
                        [
                            (1 - v) * ((1 - u) * a[k] + u * b[k])
                            + v * ((1 - u) * d[k] + u * c[k])
                            for k in range(3)
                        ]
                    )
                )
            rows.append(row)
        for j in range(sub):
            for i in range(sub):
                a, b, c, d = (
                    rows[j][i],
                    rows[j][i + 1],
                    rows[j + 1][i + 1],
                    rows[j + 1][i],
                )
                m.face((a, b, c), key)
                m.face((a, c, d), key)


def pillow(m, cx, cy, cz, rx, ry, rz, key, lean=0, roll=0, seed=0):
    grid = 8
    rows = {}
    cr, sr = math.cos(roll), math.sin(roll)

    def transform(x, y, z):
        x, z = cr * x + sr * z, -sr * x + cr * z
        return (cx + x, cy + y - lean * z, cz + z)

    for sign in (-1, 1):
        rows[sign] = []
        for j in range(grid + 1):
            v = -1 + 2 * j / grid
            row = []
            for i in range(grid + 1):
                u = -1 + 2 * i / grid
                edge = (1 - abs(u) ** 2.4) * (1 - abs(v) ** 2.4)
                depth = ry * (0.14 + 0.86 * max(0, edge) ** 0.55)
                depth += (
                    ry
                    * 0.06
                    * math.sin(u * 19 + seed)
                    * math.exp(-(((abs(v) - 0.75) / 0.20) ** 2))
                    * (1 - abs(u))
                )
                depth += (
                    ry
                    * 0.04
                    * math.sin(v * 24 + seed)
                    * math.exp(-(((abs(u) - 0.85) / 0.16) ** 2))
                    * (1 - abs(v))
                )
                xx = rx * u * (1 - 0.05 * (1 - v * v))
                zz = rz * v * (1 - 0.07 * (1 - u * u))
                xx += rx * 0.018 * math.sin(v * 7 + seed) * abs(u) ** 4
                zz += rz * 0.018 * math.sin(u * 8 + seed) * abs(v) ** 4
                row.append(transform(xx, sign * depth, zz))
            rows[sign].append(row)
        for j in range(grid):
            for i in range(grid):
                a, b, c, d = (
                    rows[sign][j][i],
                    rows[sign][j][i + 1],
                    rows[sign][j + 1][i + 1],
                    rows[sign][j + 1][i],
                )
                ps = (a, b, c, d) if sign < 0 else (d, c, b, a)
                m.face((ps[0], ps[1], ps[2]), key)
                m.face((ps[0], ps[2], ps[3]), key)
    # Counterclockwise boundary in the x/z parameter plane.
    loop = (
        [(i, 0) for i in range(grid)]
        + [(grid, j) for j in range(grid)]
        + [(i, grid) for i in range(grid, 0, -1)]
        + [(0, j) for j in range(grid, 0, -1)]
    )
    for a, b in zip(loop, loop[1:] + loop[:1]):
        ax, ay = a
        bx, by = b
        m.face(
            (rows[-1][ay][ax], rows[1][ay][ax], rows[1][by][bx], rows[-1][by][bx]), key
        )


def whole(images, smooth=True):
    m = Mesh()
    brown = PREFIX + "leather"
    yellow = PREFIX + "yellow"
    metal = material(images, PREFIX + "pale_frame", (169, 173, 171))
    rounded(m, (-0.42, 1.37, -0.50, 0.46, 0.215, 0.265), 0.018, metal, 4)
    for x in (-0.24, 1.14):
        for y in (-0.38, 0.34):
            foot = Mesh()
            foot.frustum(x, y, 0, 0.012, 0.018, 0.23, metal, 8)
            foot.faces = [
                ([(px - 0.012 * pz / 0.23, py, pz) for px, py, pz in ps], key, uv)
                for ps, key, uv in foot.faces
            ]
            m.add(foot)
    rounded(
        m,
        (-0.40, 1.35, -0.47, 0.44, 0.265, KNOBS["seat_z"]),
        0.040,
        PREFIX + "seat",
        10,
        0.003,
    )
    rounded(
        m,
        (-0.43, -0.23, -0.49, 0.43, 0.265, KNOBS["arm_z"]),
        0.045,
        PREFIX + "arm",
        8,
        0.002,
    )
    rounded(
        m,
        (-0.38, 1.37, -0.51, -0.30, 0.27, KNOBS["rail_z"]),
        0.043,
        PREFIX + "back",
        10,
        0.002,
    )
    m.faces = [
        ([(x, y, z * 0.92) for x, y, z in ps], key, uv) for ps, key, uv in m.faces
    ]

    def head_cushion(cx, cy, cz, rx, ry, rz, lean, roll, seed):
        cushion = Mesh()
        pillow(cushion, 0, 0, 0, rx, ry, rz, brown, lean, roll, seed)
        low = min(p[2] + cz for ps, key, uv in cushion.faces for p in ps)
        cz += max(0, KNOBS["seat_z"] * 0.92 - 0.012 - low)
        m.add(cushion.transformed(-90, dx=cx, dy=cy, dz=cz))

    head_cushion(
        KNOBS["pillow_x"],
        KNOBS["pillow_y"],
        KNOBS["pillow_z"],
        KNOBS["pillow_w"],
        0.120,
        KNOBS["pillow_h"],
        0.30,
        0.03,
        1,
    )
    head_cushion(0.18, -0.14, KNOBS["small_z"], 0.235, 0.110, 0.180, 0.20, -0.08, 2)
    cushion = Mesh()
    pillow(
        cushion,
        0,
        0,
        0,
        KNOBS["yellow_w"],
        0.055,
        KNOBS["yellow_h"],
        yellow,
        0.0,
        0.12,
        3,
    )
    angle = KNOBS["yellow_angle"]
    co, si = math.cos(angle), math.sin(angle)
    yaw = KNOBS["yellow_yaw"]
    ca, sa = math.cos(yaw), math.sin(yaw)
    cushion.faces = [
        (
            [
                (
                    x * ca - (y * co - z * si) * sa + KNOBS["yellow_x"],
                    x * sa + (y * co - z * si) * ca + KNOBS["yellow_y"],
                    y * si + z * co + KNOBS["yellow_z"],
                )
                for x, y, z in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in cushion.faces
    ]
    low = min(p[2] for ps, key, uv in cushion.faces for p in ps)
    lift = KNOBS["seat_z"] * 0.92 - 0.012 - low
    m.add(cushion.transformed(dz=lift))
    m.faces = [
        (
            [
                (
                    0.47 + (x - 0.47) * KNOBS["x_scale"],
                    -0.02 + (y + 0.02) * KNOBS["y_scale"],
                    z,
                )
                for x, y, z in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in m.faces
    ]
    return (
        m.smooth({brown, yellow, PREFIX + "seat", PREFIX + "back", PREFIX + "arm"})
        if smooth
        else m
    )


def illumination(mesh, view):
    width, height = 640, 450
    depth = [-1e9] * (width * height)
    shades = [0.0] * (width * height)
    categories = [""] * (width * height)
    camera = (0.6123724357, 0.6123724357, 0.5)
    light = (0.3, 0.4, 0.8660254)
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        if fi not in mesh.face_normals:
            continue
        points = [world(p, view) for p in ps]
        normals = mesh.face_normals[fi]
        angle = math.radians(ANGLES[view])
        co, si = math.cos(angle), math.sin(angle)
        normals = [(co * x - si * y, si * x + co * y, z) for x, y, z in normals]
        a = [points[1][i] - points[0][i] for i in range(3)]
        b = [points[2][i] - points[0][i] for i in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if sum(a * b for a, b in zip(normal, camera)) <= 0:
            continue
        pp = [
            projection(p, view)
            + (
                sum(a * b for a, b in zip(w, camera)),
                0.65 + 0.35 * max(0, sum(a * b for a, b in zip(n, light))),
            )
            for p, w, n in zip(ps, points, normals)
        ]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            ax, ay, az, al = a
            bx, by, bz, bl = b
            cx, cy, cz, cl = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(height, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(width, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    idx = y * width + x
                    if z <= depth[idx]:
                        continue
                    depth[idx] = z
                    shades[idx] = aa * al + bb * bl + cc * cl
                    categories[idx] = key[len(PREFIX) :]
    return shades, categories


def finishes(images, source_art, name, values, image):
    if any(key.startswith(PREFIX + "field_") for key in images):
        return
    canvases = {v: Image.new("RGBA", (640, 450)) for v in "SENW"}
    entries = source_art or {name: (values, image)}
    for n, (v, im) in entries.items():
        if n not in NAMES:
            continue
        i = int(n.rsplit("_", 1)[1])
        face = "S" if i < 42 else "E" if i < 44 else "N" if i < 46 else "W"
        index = (
            i - 40
            if face == "S"
            else 43 - i if face == "E" else i - 44 if face == "N" else 47 - i
        )
        gx, gy = (index, 0) if face in "SN" else (0, index)
        canvases[face].alpha_composite(
            im, (160 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5])
        )
    template = whole(images)
    for face, src in canvases.items():
        shades, categories = illumination(template, face)
        for kind in ("leather", "seat", "back", "arm", "yellow"):

            def valid(c):
                r, g, b, a = c
                if a < 200:
                    return False
                if kind in ("leather", "seat", "back", "arm"):
                    return (
                        r > 45
                        and r > g * 1.2
                        and g > b * (1.10 if kind == "leather" else 1.25)
                    )
                return r > g * 0.95 and r < g * 1.16 and b < g * 0.85 and g > 95

            points = [
                (x, y)
                for y in range(100, 360)
                for x in range(40, 440)
                if valid(src.getpixel((x, y)))
            ]
            if kind == "yellow":
                target = (0.54, -0.10, 0.590)
                px, py = projection(target, face)
                points = [
                    (x, y) for x, y in points if abs(x - px) < 27 and abs(y - py) < 33
                ]
            if kind != "yellow":
                visible = Image.new("L", (640, 450))
                visible.putdata([255 if c == kind else 0 for c in categories])
                visible = visible.filter(
                    ImageFilter.MinFilter(7 if kind == "seat" else 3)
                )
                points = [(x, y) for x, y in points if visible.getpixel((x, y))]
            if not points:
                continue
            if kind == "yellow":
                # Color thresholds find the cloth perimeter; hull interiors retain dark source folds too.
                pts = sorted(set(points))

                def cross(o, a, b):
                    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

                lower = []
                upper = []
                for point in pts:
                    while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
                        lower.pop()
                    lower.append(point)
                for point in reversed(pts):
                    while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
                        upper.pop()
                    upper.append(point)
                hull = lower[:-1] + upper[:-1]
                mask = Image.new("L", src.size)
                ImageDraw.Draw(mask).polygon(hull, fill=255)
                points = [
                    (x, y)
                    for y in range(min(y for x, y in pts), max(y for x, y in pts) + 1)
                    for x in range(min(x for x, y in pts), max(x for x, y in pts) + 1)
                    if mask.getpixel((x, y))
                    and (
                        lambda c: c[3] > 200
                        and c[0] < c[1] * 1.25
                        and c[0] > c[1] * 0.80
                        and c[2] < c[1] * 0.95
                        and c[1] > 45
                    )(src.getpixel((x, y)))
                ]
            x0 = min(x for x, y in points) - 2
            y0 = min(y for x, y in points) - 2
            x1 = max(x for x, y in points) + 3
            y1 = max(y for x, y in points) + 3
            w, h = x1 - x0, y1 - y0
            colors = {}
            q = deque()
            for x, y in points:
                shade = shades[y * 640 + x] or 0.85
                color = src.getpixel((x, y))
                colors[x - x0, y - y0] = tuple(
                    min(255, round(c / shade)) for c in color[:3]
                ) + (255,)
                q.append((x - x0, y - y0))
            while q:
                x, y = q.popleft()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p = x + dx, y + dy
                    if 0 <= p[0] < w and 0 <= p[1] < h and p not in colors:
                        colors[p] = colors[x, y]
                        q.append(p)
            tex = Image.new("RGBA", (w, h))
            tex.putdata([colors[x, y] for y in range(h) for x in range(w)])
            tex.info["rect"] = (x0, y0, w, h)
            observed = Image.new("L", (w, h))
            op = observed.load()
            for x, y in points:
                op[x - x0, y - y0] = 255
            tex.info["observed"] = observed
            images[PREFIX + "field_" + face + "_" + kind] = tex


def texture(mesh, images, view):
    for i, (ps, key, uv) in enumerate(mesh.faces):
        if key not in {
            PREFIX + k for k in ("leather", "seat", "back", "arm", "yellow")
        }:
            continue
        kind = key[len(PREFIX) :]
        a = [ps[1][k] - ps[0][k] for k in range(3)]
        b = [ps[2][k] - ps[0][k] for k in range(3)]
        normal = unit(
            (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
        )
        # The facing field preserves known source paint; rear-facing surfaces use the observed opposite view.
        cameras = {
            "S": (0.612, 0.612, 0.5),
            "E": (-0.612, 0.612, 0.5),
            "N": (-0.612, -0.612, 0.5),
            "W": (0.612, -0.612, 0.5),
        }
        scores = {v: sum(a * b for a, b in zip(normal, c)) for v, c in cameras.items()}
        selected = (
            view
            if scores[view] > -1e-8
            else {"S": "N", "E": "W", "N": "S", "W": "E"}[view]
        )
        if kind == "seat":
            selected = view
        if kind == "arm":
            selected = "E"

        field = PREFIX + "field_" + selected + "_" + kind
        if field not in images:
            field = next(
                k
                for k in images
                if k.startswith(PREFIX + "field_") and k.endswith("_" + kind)
            )
            selected = field[len(PREFIX + "field_")]
        x0, y0, w, h = images[field].info["rect"]
        coords = []
        center = tuple(sum(p[k] for p in ps) / len(ps) for k in range(3))
        px, py = projection(center, selected)
        ix, iy = round(px - x0), round(py - y0)
        observed = images[field].info["observed"]
        if (
            kind == "leather"
            and selected != view
            and not (0 <= ix < w and 0 <= iy < h and observed.getpixel((ix, iy)))
        ):
            clean = PREFIX + "inferred_cognac"
            if clean not in images:
                source = images.get(PREFIX + "field_E_arm", images[field])
                cw, ch = min(16, source.width), min(16, source.height)
                images[clean] = source.crop(
                    (
                        (source.width - cw) // 2,
                        (source.height - ch) // 2,
                        (source.width + cw) // 2,
                        (source.height + ch) // 2,
                    )
                )
            mesh.faces[i] = (
                ps,
                clean,
                [
                    (max(0, min(1, (p[1] + 0.5))), max(0, min(1, (1 - p[2]) / 0.8)))
                    for p in ps
                ],
            )
            continue
        for p in ps:
            if kind == "arm":
                p = (0.47 + (-0.43 - 0.47) * KNOBS["x_scale"], p[1], p[2])
            x, y = projection(p, selected)
            coords.append(
                (max(0, min(1, (x - x0) / (w - 1))), max(0, min(1, (y - y0) / (h - 1))))
            )
        mesh.faces[i] = (ps, field, coords)
    return mesh


def clipped(mesh, props):
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = props["_GridCells"]
    (cx, cy), canonical = canonical_grid(props)
    nx = cx - min(x for x, y in canonical)
    ny = cy - min(y for x, y in canonical)
    mesh = mesh.transformed(dx=-nx, dy=-ny).transformed(ANGLES[props["Facing"]])
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(fi)
        verts = [
            (p, u, normals[j] if normals else None)
            for j, (p, u) in enumerate(zip(ps, uv))
        ]
        for x, y in sorted(cells):
            dx, dy = x - gx, y - gy
            if not (dx or dy):
                continue
            limit = (dx * dx + dy * dy) / 2
            if (x, y) < (gx, gy) and all(
                abs(dx * p[0] + dy * p[1] - limit) < 1e-10 for p, u, n in verts
            ):
                verts = []
                break
            result = []
            if not verts:
                break
            prev = verts[-1]
            before = dx * prev[0][0] + dy * prev[0][1] - limit
            for v in verts:
                current = dx * v[0][0] + dy * v[0][1] - limit
                if (before <= 0) != (current <= 0):
                    t = before / (before - current)
                    p = tuple(prev[0][i] + t * (v[0][i] - prev[0][i]) for i in range(3))
                    u = tuple(prev[1][i] + t * (v[1][i] - prev[1][i]) for i in range(2))
                    n = (
                        tuple(prev[2][i] + t * (v[2][i] - prev[2][i]) for i in range(3))
                        if normals
                        else None
                    )
                    result.append((p, u, n))
                if current <= 0:
                    result.append(v)
                prev, before = v, current
            verts = result
        cleaned = []
        for p, u, n in verts:
            p = tuple(round(v, 7) for v in p)
            if not cleaned or math.dist(p, cleaned[-1][0]) > 1e-7:
                cleaned.append((p, u, n))
        if len(cleaned) > 1 and math.dist(cleaned[0][0], cleaned[-1][0]) < 1e-7:
            cleaned.pop()
        if len(cleaned) < 3:
            continue
        a, b, c = [v[0] for v in cleaned[:3]]
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        cross = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(v * v for v in cross) < 1e-24:
            continue
        out.face(
            [v[0] for v in cleaned],
            key,
            [v[1] for v in cleaned],
            [unit(v[2]) for v in cleaned] if normals else None,
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    finishes(images, source_art, name, values, image)
    m = texture(whole(images), images, props["Facing"])
    pr = dict(props)
    pr["_GridCells"] = ((0, 0), (1, 0)) if props["Facing"] in "SN" else ((0, 0), (0, 1))
    result = clipped(m, pr)
    dx, dy = {
        "S": (-0.0625, 0),
        "E": (-0.015625, -0.078125),
        "N": (0.0078125, -0.0390625),
        "W": (-0.046875, -0.078125),
    }[props["Facing"]]
    result = result.transformed(dx=dx, dy=dy)
    return (
        result,
        "Two-cell cognac leather chaise: continuous closed pad, headboard, low rear rail, two brown cushions, reclined yellow-green pillow and pale frame/feet",
    )
