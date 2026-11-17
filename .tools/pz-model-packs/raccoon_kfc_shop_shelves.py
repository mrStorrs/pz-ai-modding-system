"""Tall KFC shop rack: dark T-frame, open steel shelf and distinct wooden storage volumes."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from grid_layout import canonical_grid

NAMES = {f"shisan_kfc_{i}" for i in range(12, 16)}
ANGLES = {"S": 0, "E": 270}
PREFIX = "kfc_shop_shelves_"
CFG = {
    "x0": -0.35718749999999994,
    "x1": 1.36625,
    "front": -0.09937499999999999,
    "back": -0.426875,
    "height": 2.216,
    "middle": 1.1925,
    "upper": 1.7559999999999998,
    "box_top": 2.0134999999999996,
    "counter": 0.726,
    "post": 0.025,
    "rail": 0.037250000000000005,
    "overhang": 0.01125,
    "upper_bottom": 1.67875,
    "middle_left": 0.010000000000000002,
    "middle_right": 0.05,
    "middle_front": 0.009375,
    "middle_back": -0.0075,
    "lower_inset": 0.02125,
    "upper_inset": 0.0603125,
}


def unit(p):
    d = math.sqrt(sum(x * x for x in p))
    return tuple(x / d for x in p) if d else (0, 0, 1)


def world(p, view):
    x, y, z = p
    return (
        (x - 0.015625, y - 0.015625, z)
        if view == "S"
        else (y - 0.0234375, 1 - x - 0.0078125, z)
    )


def projection(p, view):
    x, y, z = world(p, view)
    return 224 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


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


def planes():
    c = CFG
    li, ui = c["lower_inset"], c["upper_inset"]
    x0, x1 = c["x0"] + li, c["x1"] - li
    yb, yf = c["back"] + li, c["front"] - li
    ux0, ux1 = c["x0"] + ui, c["x1"] - ui
    uyb, uyf = c["back"] + ui, c["front"] - ui
    u = c["upper"]
    h = c["box_top"]
    z = c["counter"]
    return {
        "lower_front": ("front", (x0, x1, yf, 0.055, z - 0.035)),
        "lower_R": ("end", (x1, yb, yf, 0.055, z - 0.035)),
        "lower_L": ("end", (x0, yb, yf, 0.055, z - 0.035)),
        "lower_top": ("top", (c["x0"], c["x1"], c["back"], c["front"] + 0.020, z)),
        "upper_front": ("front", (ux0, ux1, uyf, u - 0.006, h)),
        "upper_R": ("end", (ux1, uyb, uyf, u - 0.006, h)),
        "upper_L": ("end", (ux0, uyb, uyf, u - 0.006, h)),
        "upper_top": (
            "top",
            (ux0 - 0.012, ux1 + 0.012, uyb - 0.013, uyf + 0.013, h + 0.025),
        ),
        "middle_top": (
            "top",
            (
                c["x0"] + c["middle_left"],
                c["x1"] - c["middle_right"],
                c["back"] + c["middle_back"],
                c["front"] + c["middle_front"],
                c["middle"],
            ),
        ),
    }


def point_on(plane, u, v):
    kind, b = plane
    if kind == "front":
        x0, x1, y, z0, z1 = b
        return (x0 + (x1 - x0) * u, y, z1 - (z1 - z0) * v)
    if kind == "end":
        x, y0, y1, z0, z1 = b
        return (x, y0 + (y1 - y0) * u, z1 - (z1 - z0) * v)
    x0, x1, y0, y1, z = b
    return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z)


def finish(images, name, values, image, source_art):
    if any(k.startswith(PREFIX + "paint_") for k in images):
        return
    canvases = {v: Image.new("RGBA", (448, 360)) for v in "SE"}
    entries = source_art or {name: (values, image)}
    available = set()
    for n, (v, im) in entries.items():
        if n not in NAMES:
            continue
        i = int(n.rsplit("_", 1)[1])
        face = "S" if i < 14 else "E"
        gx, gy = (i - 12, 0) if face == "S" else (0, 15 - i)
        canvases[face].alpha_composite(
            im, (160 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5])
        )
        available.add(face)
    for key, plane in planes().items():
        views = "S" if key.endswith("_R") else "E" if key.endswith("_L") else "SE"
        for view in views:
            actual = view if view in available else next(iter(available))
            src = canvases[actual]
            kind, b = plane
            w = max(8, round((b[1] - b[0] if kind != "end" else b[2] - b[1]) * 64))
            h = max(
                8, round((b[4] - b[3]) * 78 if kind != "top" else (b[3] - b[2]) * 64)
            )
            tex = Image.new("RGBA", (w, h))
            colors = {}
            queue = deque()
            normal = (
                (0, 1, 0)
                if kind == "front"
                else (
                    ((1, 0, 0) if key.endswith("_R") else (-1, 0, 0))
                    if kind == "end"
                    else (0, 0, 1)
                )
            )
            if actual == "E":
                normal = (normal[1], -normal[0], normal[2])
            shade = 0.65 + 0.35 * max(
                0, sum(a * b for a, b in zip(normal, (0.3, 0.4, 0.8660254)))
            )
            for y in range(h):
                for x in range(w):
                    p = point_on(plane, (x + 0.5) / w, (y + 0.5) / h)
                    px, py = projection(p, actual)
                    px = max(0, min(447, round(px)))
                    py = max(0, min(359, round(py)))
                    r, g, b, a = src.getpixel((px, py))
                    valid = a > 200 and (
                        (r > 70 and b > r * 0.92 and abs(r - g) < 25)
                        if key == "middle_top"
                        else (r > 12 and r > g * 1.08 and g > b * 1.05)
                    )
                    if valid:
                        colors[x, y] = tuple(
                            min(255, round(c / shade)) for c in (r, g, b)
                        ) + (255,)
                        queue.append((x, y))
            if not queue:
                color = (
                    (118, 82, 46, 255) if key != "middle_top" else (112, 122, 141, 255)
                )
                tex.paste(color, (0, 0, w, h))
            else:
                while queue:
                    x, y = queue.popleft()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        p = x + dx, y + dy
                        if 0 <= p[0] < w and 0 <= p[1] < h and p not in colors:
                            colors[p] = colors[x, y]
                            queue.append(p)
                tex.putdata([colors[x, y] for y in range(h) for x in range(w)])
            images[PREFIX + "paint_" + key + "_" + view] = tex


def coords(p, plane):
    x, y, z = p
    kind, b = plane
    if kind == "front":
        x0, x1, yy, z0, z1 = b
        u, v = (x - x0) / (x1 - x0), (z1 - z) / (z1 - z0)
    elif kind == "end":
        xx, y0, y1, z0, z1 = b
        u, v = (y - y0) / (y1 - y0), (z1 - z) / (z1 - z0)
    else:
        x0, x1, y0, y1, zz = b
        u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0)
    return max(0, min(1, u)), max(0, min(1, v))


def whole(images, view="S"):
    m = Mesh()
    c = CFG
    x0, x1, yf, yb = c["x0"], c["x1"], c["front"], c["back"]
    ps = planes()
    frame = material(images, PREFIX + "dark_steel", (57, 56, 50))
    edge = material(images, PREFIX + "steel_top_edge", (116, 125, 143))
    under = material(images, PREFIX + "shelf_edge", (68, 70, 71))
    t = c["post"]
    rt = c["rail"]
    oh = c["overhang"]
    li, ui = c["lower_inset"], c["upper_inset"]

    def addbox(bounds, kind):
        temp = Mesh()
        temp.box(*bounds, frame)
        for points, k, uv in temp.faces:
            a = [points[1][i] - points[0][i] for i in range(3)]
            b = [points[2][i] - points[0][i] for i in range(3)]
            n = unit(
                (
                    a[1] * b[2] - a[2] * b[1],
                    a[2] * b[0] - a[0] * b[2],
                    a[0] * b[1] - a[1] * b[0],
                )
            )
            normal = [n] * len(points)
            if kind in ("frame", "dark_plate"):
                key = edge if kind == "frame" and n[2] > 0.5 else frame
                coords_ = [(0, 0), (1, 0), (1, 1), (0, 1)]
            elif kind == "plate":
                if n[2] > 0.5:
                    key = PREFIX + "paint_middle_top_" + view
                    coords_ = [coords(p, ps["middle_top"]) for p in points]
                else:
                    key = under
                    coords_ = [(0, 0), (1, 0), (1, 1), (0, 1)]
            else:
                family = "upper" if kind.startswith("upper") else "lower"
                role = (
                    "top"
                    if n[2] > 0.5
                    else "R" if n[0] > 0.5 else "L" if n[0] < -0.5 else "front"
                )
                plane = ps[family + "_" + role]
                source = "S" if role == "R" else "E" if role == "L" else view
                key = PREFIX + "paint_" + family + "_" + role + "_" + source
                coords_ = [coords(p, plane) for p in points]
            m.face(points, key, coords_, normal)

    for x in (x0, x1):
        for y in (yb, yf):
            addbox(
                (x - t / 2, x + t / 2, y - t / 2, y + t / 2, 0, c["height"] - 0.025),
                "frame",
            )
        addbox(
            (
                x - rt / 2,
                x + rt / 2,
                yb - max(oh, t / 2),
                yf + max(oh, t / 2),
                c["height"] - 0.025,
                c["height"],
            ),
            "frame",
        )
    # The original top is a T-frame with one central longitudinal spine, not a wire cage.
    ym = (yb + yf) / 2
    addbox(
        (
            x0 + rt / 2,
            x1 - rt / 2,
            ym - rt / 2,
            ym + rt / 2,
            c["height"] - 0.025,
            c["height"],
        ),
        "frame",
    )
    for x in (x0, x1):
        addbox((x - t * 0.45, x + t * 0.45, yb, yf, 0.003, 0.055), "dark_plate")
    for y in (yb + 0.050, yf - 0.075):
        addbox(
            (x0 + 0.010, x1 - 0.010, y - t / 2, y + t / 2, 0.025, 0.060), "dark_plate"
        )
    addbox(
        (x0 + 0.005, x1 - 0.005, yb + 0.005, yf - 0.005, c["upper_bottom"], c["upper"]),
        "dark_plate",
    )
    addbox(
        (
            x0 + c["middle_left"],
            x1 - c["middle_right"],
            yb + c["middle_back"],
            yf + c["middle_front"],
            c["middle"] - 0.035,
            c["middle"],
        ),
        "plate",
    )
    for a, b in ((x0 - t * 0.45, x0 + 0.075), (x1 - 0.075, x1 + t * 0.45)):
        addbox((a, b, yb, yf, c["middle"] - 0.045, c["middle"] - 0.025), "dark_plate")
    for a, b in ((x0 + li, 0.496), (0.504, x1 - li)):
        addbox((a, b, yb + li, yf - li, 0.055, c["counter"] - 0.035), "lower")
    addbox((x0, x1, yb, yf + 0.020, c["counter"] - 0.035, c["counter"]), "lower_cap")
    for a, b in ((x0 + ui, 0.492), (0.508, x1 - ui)):
        addbox((a, b, yb + ui, yf - ui, c["upper"] - 0.006, c["box_top"]), "upper")
        lid0 = a - 0.012 if a < 0.5 else a - 0.004
        lid1 = b + 0.004 if b < 0.5 else b + 0.012
        addbox(
            (
                lid0,
                lid1,
                yb + ui - 0.013,
                yf - ui + 0.013,
                c["box_top"],
                c["box_top"] + 0.025,
            ),
            "upper_cap",
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    finish(images, name, values, image, source_art)
    local = dict(props)
    local["_GridCells"] = (
        ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    )
    result = clipped(whole(images, props["Facing"]), local)
    if props["Facing"] == "E":
        result = result.transformed(dx=-0.0234375, dy=-0.0078125)
    else:
        result = result.transformed(dx=-0.015625, dy=-0.015625)
    return (
        result,
        "Tall open dark T-frame shop rack, two wooden upper storage boxes, empty opaque gray metal shelf, vertical-grain lower cabinet and projecting wood top",
    )
