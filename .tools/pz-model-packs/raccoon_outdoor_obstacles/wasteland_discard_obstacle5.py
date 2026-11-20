"""Two-cell sandbag, plank, sheet, tire and wire road barricade."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_wasteland_{i}" for i in range(4, 8)}
GROUPS = {
    "S": ("shisan_wasteland_4", "shisan_wasteland_5"),
    "E": ("shisan_wasteland_6", "shisan_wasteland_7"),
}
GRID = {
    "shisan_wasteland_4": (0, 0),
    "shisan_wasteland_5": (1, 0),
    "shisan_wasteland_6": (0, 1),
    "shisan_wasteland_7": (0, 0),
}
P = "wasteland_discard_obstacle5_"
K = 78.383666
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def _sample(images, key, art, rect, size=None):
    name = P + key
    if name not in images:
        image = art.crop(rect).convert("RGBA")
        if image.getchannel("A").getextrema()[0] < 128:
            raise ValueError(f"Transparent source crop for {key}")
        if size:
            image = image.resize(size, Image.Resampling.BICUBIC)
        image.putalpha(255)
        images[name] = image
    return name


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, material)
    for i in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        mesh.faces[i] = (points, key, UV)


def _sack(mesh, x, y, z, rx, ry, rz, material, seed):
    sides = 12
    rows = []
    for h, scale in (
        (-0.92, 0.05),
        (-0.72, 0.68),
        (-0.30, 1),
        (0.25, 1),
        (0.70, 0.64),
        (0.92, 0.05),
    ):
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            wobble = 1 + 0.045 * math.sin(3 * a + seed) + 0.02 * math.cos(5 * a - seed)
            ca, sa = math.cos(a), math.sin(a)
            square_x = math.copysign(abs(ca) ** 0.74, ca)
            square_y = math.copysign(abs(sa) ** 0.74, sa)
            row.append(
                (
                    x + rx * scale * square_x * wobble,
                    y + ry * scale * square_y * wobble,
                    z + rz * h + 0.008 * math.sin(2 * a + seed),
                )
            )
        rows.append(row)
    bottom = (x, y, z - 0.92 * rz)
    top = (x, y, z + 0.92 * rz)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom, rows[0][j], rows[0][i]], material)
        mesh.face([top, rows[-1][i], rows[-1][j]], material)
    for level, (a, b) in enumerate(zip(rows, rows[1:])):
        v0, v1 = level / (len(rows) - 1), (level + 1) / (len(rows) - 1)
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face(
                [a[i], a[j], b[j], b[i]],
                material,
                [
                    (i / sides, v0),
                    ((i + 1) / sides, v0),
                    ((i + 1) / sides, v1),
                    (i / sides, v1),
                ],
            )


def _board(mesh, x0, x1, z0, z1, y, lean, thickness, material):
    front = [
        (x0, y + lean * z0, z0),
        (x1, y + lean * z0, z0),
        (x1, y + lean * z1, z1),
        (x0, y + lean * z1, z1),
    ]
    _panel(mesh, [(p[0], p[2]) for p in front], y, thickness, material)


def triangulate(poly):
    """Ear-clip a simple 2D outline, retaining its original winding."""
    area = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    orient = 1 if area > 0 else -1
    left = list(range(len(poly)))
    out = []

    def cross2(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        q = (cross2(a, b, p), cross2(b, c, p), cross2(c, a, p))
        return all(v * orient >= -1e-10 for v in q)

    while len(left) > 3:
        found = False
        for k, i in enumerate(left):
            a, b, c = left[k - 1], i, left[(k + 1) % len(left)]
            if cross2(poly[a], poly[b], poly[c]) * orient <= 1e-10:
                continue
            if any(
                inside(poly[q], poly[a], poly[b], poly[c])
                for q in left
                if q not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            left.pop(k)
            found = True
            break
        if not found:
            raise ValueError("could not triangulate source outline")
    out.append(tuple(left))
    return out


def _panel(mesh, outline, y, thickness, material):
    front = [(x, y, z) for x, z in outline]
    back = [(x, yy + thickness, z) for x, yy, z in front]
    for triangle in triangulate(outline):
        mesh.face([front[i] for i in triangle], material, UV[:3])
        mesh.face([back[i] for i in reversed(triangle)], material, UV[:3])
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([front[i], back[i], back[j], front[j]], material, UV)


def _tube_path(mesh, path, radius, material, sides=8):
    rings = []
    for i, (x, y, z) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        length = math.hypot(dx, dz)
        nx, nz = -dz / length, dx / length
        rings.append(
            [
                (
                    x + radius * nx * math.sin(j * math.tau / sides),
                    y + radius * math.cos(j * math.tau / sides),
                    z + radius * nz * math.sin(j * math.tau / sides),
                )
                for j in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face([a[j], a[k], b[k], b[j]], material, UV)


def _ring_y(mesh, x, y, z, radius, tube, material, segments=24, sides=6):
    rows = []
    for i in range(segments):
        a = i * math.tau / segments
        rows.append(
            [
                (
                    x + (radius + tube * math.cos(j * math.tau / sides)) * math.cos(a),
                    y + tube * math.sin(j * math.tau / sides),
                    z + (radius + tube * math.cos(j * math.tau / sides)) * math.sin(a),
                )
                for j in range(sides)
            ]
        )
    for i in range(segments):
        ni = (i + 1) % segments
        for j in range(sides):
            nj = (j + 1) % sides
            mesh.face(
                [rows[ni][j], rows[ni][nj], rows[i][nj], rows[i][j]], material, UV
            )


def _wheel(mesh, x, y, z, rubber, hub):
    # The worn rubber and separate steel ring keep the center physically open.
    wheel = Mesh()
    wheel.torus(0, 0, 0, 0.19, 0.052, rubber, sides=24, rings=6)
    wheel.torus(0, 0, 0.033, 0.127, 0.021, hub, sides=24, rings=6)
    for points, material, uv in wheel.faces:
        mesh.face([(u + x, -w + y, v + z) for u, v, w in points], material, uv)
    mesh.box(x - 0.016, x + 0.016, y - 0.036, y + 0.028, 0, 0.015, rubber)


def _make_whole(images, source_art):
    a4, a5, a6, a7 = (source_art[f"shisan_wasteland_{i}"][1] for i in range(4, 8))
    t = {
        "bag": _sample(images, "burlap", a4, (35, 88, 55, 99), (48, 32)),
        "bag2": _sample(images, "burlap_alt", a5, (38, 151, 54, 162), (48, 32)),
        "wood": _sample(images, "wood", a4, (72, 31, 82, 53), (24, 64)),
        "sheet": _sample(images, "blood_sheet", a5, (60, 77, 78, 103), (48, 64)),
        "rubber": _sample(images, "rubber", a4, (17, 72, 29, 91), (32, 32)),
        "hub": _sample(images, "rust", a6, (14, 145, 26, 158), (24, 24)),
        "wire": _sample(images, "wire", a7, (39, 26, 52, 40), (24, 24)),
    }
    m = Mesh()
    # Sandbag footings form two overlapping courses; each sack is a closed supported volume.
    bags = [
        (-0.22, 0.08, 0.18, 0.27, 0.20, 0.18),
        (0.22, 0.12, 0.18, 0.27, 0.20, 0.18),
        (0.66, 0.09, 0.18, 0.27, 0.20, 0.18),
        (1.10, 0.10, 0.18, 0.28, 0.20, 0.18),
        (1.54, 0.10, 0.18, 0.27, 0.20, 0.18),
        (0.00, 0.06, 0.48, 0.27, 0.19, 0.17),
        (0.47, 0.07, 0.48, 0.27, 0.19, 0.17),
        (0.94, 0.07, 0.48, 0.27, 0.19, 0.17),
        (1.42, 0.07, 0.48, 0.27, 0.19, 0.17),
    ]
    for i, (x, y, z, rx, ry, rz) in enumerate(bags):
        _sack(m, x, y, z, rx, ry, rz, t["bag" if i % 2 == 0 else "bag2"], i * 0.73)
    # Upright broken boards and their cross brace are embedded into the upper sandbag course.
    for i, (x, top) in enumerate(
        ((-0.02, 1.48), (0.23, 1.84), (0.49, 1.66), (0.74, 1.92), (0.99, 1.57))
    ):
        _board(
            m, x, x + 0.19, 0.36, top, -0.16 + (i % 2) * 0.015, -0.07, 0.045, t["wood"]
        )
    _panel(
        m,
        [(-0.10, 0.65), (1.00, 0.95), (1.00, 1.05), (-0.10, 0.75)],
        -0.19,
        0.055,
        t["wood"],
    )
    # A blood-marked torn sheet is a thin closed panel fixed behind the boards.
    _panel(
        m,
        [
            (0.82, 0.49),
            (1.36, 0.49),
            (1.32, 1.55),
            (1.21, 1.76),
            (0.92, 1.68),
            (0.83, 1.52),
        ],
        -0.05,
        0.025,
        t["sheet"],
    )
    # Tire at the visible left end; bottom touches the floor and its axle is carried by a board.
    _wheel(m, -0.37, 0.20, 0.242, t["rubber"], t["hub"])
    _board(m, -0.39, -0.31, 0.35, 0.63, 0.15, 0, 0.05, t["wood"])
    # Two bent wire loops rise from attached board tops, with ends embedded in the boards.
    for x in (0.12, 0.55):
        path = [
            (x - 0.05, -0.132, 1.42),
            (x - 0.05, -0.132, 1.91),
            (x - 0.02, -0.132, 1.99),
            (x + 0.03, -0.132, 2.00),
            (x + 0.065, -0.132, 1.95),
            (x + 0.065, -0.132, 1.43),
        ]
        _tube_path(m, path, 0.009, t["wire"], 8)
    m.smooth({t["bag"], t["bag2"]})
    return m


def _projection(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _composite(facing, source_art):
    image = Image.new("RGBA", (512, 384), (0, 0, 0, 0))
    mask = Image.new("L", image.size)
    for name in GROUPS[facing]:
        values, tile = source_art[name]
        gx, gy = GRID[name]
        x, y = 128 + 64 * (gx - gy) + values[4], 64 + 32 * (gx + gy) + values[5]
        image.alpha_composite(tile, (x, y))
        mask.paste(tile.getchannel("A"), (x, y), tile.getchannel("A"))
    return mask.getbbox()


def _fit(mesh, bounds, base):
    left, top, right, bottom = bounds
    target = (
        left + 0.5 - base[0],
        top + 0.5 - base[1],
        right - 0.5 - base[0],
        bottom - 0.5 - base[1],
    )
    coords = [_projection(p) for ps, _, _ in mesh.faces for p in ps]
    a, _b, c, _d = (
        min(p[0] for p in coords),
        min(p[1] for p in coords),
        max(p[0] for p in coords),
        max(p[1] for p in coords),
    )
    sx = (target[2] - target[0]) / (c - a)
    original = mesh.faces
    xy = [
        ([(x * sx, y * sx, z) for x, y, z in ps], key, uv) for ps, key, uv in original
    ]
    lo, hi = 0.3, 2.2
    for _ in range(48):
        sz = (lo + hi) / 2
        trial = [([(x, y, z * sz) for x, y, z in ps], key, uv) for ps, key, uv in xy]
        q = [_projection(p) for ps, _, _ in trial for p in ps]
        if max(p[1] for p in q) - min(p[1] for p in q) < target[3] - target[1]:
            lo = sz
        else:
            hi = sz
    q = [_projection(p) for ps, _, _ in trial for p in ps]
    u0, v0, u1, v1 = (
        min(p[0] for p in q),
        min(p[1] for p in q),
        max(p[0] for p in q),
        max(p[1] for p in q),
    )
    du, dv = (
        (target[0] + target[2] - u0 - u1) / 2,
        (target[1] + target[3] - v0 - v1) / 2,
    )
    dx, dy = (du / 64 + dv / 32) / 2, (dv / 32 - du / 64) / 2
    out = Mesh()
    for ps, key, uv in trial:
        out.face([(x + dx, y + dy, z) for x, y, z in ps], key, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original Obstacle5 sprites are required")
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    whole = _make_whole(images, source_art)
    if facing == "E":
        whole = whole.transformed(270)
    fitted = _fit(whole, _composite(facing, source_art), (128, 64))
    cells = [(0, 0), (1, 0)] if facing == "S" else [(0, 0), (0, 1)]
    section = partition(
        fitted.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells)
    )
    if section.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}")
    return (
        section,
        "Two-cell improvised road barrier with closed sandbags, individually supported broken planks and brace, stained sheet, grounded open-center tire and attached bent-wire loops",
    )
