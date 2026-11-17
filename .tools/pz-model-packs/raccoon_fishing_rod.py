"""Thin two-cell fishing pole with spinning reel, guide rings and rigged float."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_4_{i}" for i in range(104, 112)}


def material(images, key, rgb):
    k = "fishing_rod_" + key
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def tube(m, a, b, r0, r1, k, n=7):
    w = [b[j] - a[j] for j in range(3)]
    l = math.sqrt(sum(q * q for q in w))
    w = [q / l for q in w]
    ref = (1, 0, 0) if abs(w[0]) < 0.8 else (0, 1, 0)
    u = [
        w[1] * ref[2] - w[2] * ref[1],
        w[2] * ref[0] - w[0] * ref[2],
        w[0] * ref[1] - w[1] * ref[0],
    ]
    l = math.sqrt(sum(q * q for q in u))
    u = [q / l for q in u]
    v = [
        w[1] * u[2] - w[2] * u[1],
        w[2] * u[0] - w[0] * u[2],
        w[0] * u[1] - w[1] * u[0],
    ]
    aa = [
        tuple(
            a[j]
            + r0
            * (u[j] * math.cos(i * math.tau / n) + v[j] * math.sin(i * math.tau / n))
            for j in range(3)
        )
        for i in range(n)
    ]
    bb = [
        tuple(
            b[j]
            + r1
            * (u[j] * math.cos(i * math.tau / n) + v[j] * math.sin(i * math.tau / n))
            for j in range(3)
        )
        for i in range(n)
    ]
    m.face(aa[::-1], k)
    m.face(bb, k)
    for i in range(n):
        q = (i + 1) % n
        m.face([aa[i], aa[q], bb[q], bb[i]], k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def whole(images, bright=False):
    t = {
        k: material(
            images,
            k + "_bright" if bright and k in ("rod", "tip") else k,
            (154, 159, 156) if bright and k in ("rod", "tip") else c,
        )
        for k, c in {
            "rod": (107, 105, 83),
            "tip": (134, 140, 137),
            "grip": (19, 22, 20),
            "silver": (179, 181, 166),
            "blue": (40, 35, 78),
            "black": (31, 35, 32),
            "line": (183, 187, 170),
            "red": (176, 30, 47),
            "cyan": (55, 181, 183),
        }.items()
    }
    m = Mesh()
    butt = (0.25, -0.25, 0.25)
    tip = (0.25, 1.05, 0.95)

    def at(s):
        return tuple(butt[j] + s * (tip[j] - butt[j]) for j in range(3))

    tube(m, at(0), at(0.13), 0.021, 0.018, t["grip"], 9)
    tube(m, at(0.13), at(0.165), 0.019, 0.018, t["silver"], 8)
    tube(m, at(0.165), at(0.23), 0.018, 0.014, t["grip"], 8)
    for i in range(7):
        s = 0.23 + 0.77 * i / 7
        e = 0.23 + 0.77 * (i + 1) / 7
        tube(
            m,
            at(s),
            at(e),
            0.012 * (1 - s) + 0.0019,
            0.012 * (1 - e) + 0.0019,
            t["rod" if i < 4 else "tip"],
        )
        if i < 6:
            tube(
                m,
                at(e - 0.002),
                at(e + 0.002),
                0.012 * (1 - e) + 0.003,
                0.012 * (1 - e) + 0.003,
                t["silver"],
                7,
            )
    # Guide rings are finite loops, with the line physically passing through them.
    guidecenters = []
    axis = (0, 0.854, 0.520)
    u = (1, 0, 0)
    v = (0, 0.520, -0.854)
    for s, r in [
        (0.25, 0.014),
        (0.39, 0.013),
        (0.54, 0.011),
        (0.69, 0.009),
        (0.83, 0.008),
        (0.97, 0.006),
    ]:
        p = at(s)
        c = (p[0] + 0.023, p[1] + 0.008, p[2] - 0.014)
        guidecenters.append(c)
        m.segment(p, (c[0] - 0.007, c[1], c[2]), 0.003, t["black"], 5)
        pts = [
            tuple(
                c[j]
                + r
                * (
                    u[j] * math.cos(i * math.tau / 8)
                    + v[j] * math.sin(i * math.tau / 8)
                )
                for j in range(3)
            )
            for i in range(8)
        ]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            m.segment(a, b, 0.0018, t["black"], 4)
    # Reel seat, blue cast body, white spool flange, bail and winding crank.
    p = at(0.17)
    m.segment(p, (0.28, 0.025, 0.27), 0.009, t["black"], 6)
    m.ellipsoid(0.28, 0.025, 0.235, 0.034, 0.032, 0.039, t["blue"], 9, 4)
    tube(m, (0.28, 0.026, 0.235), (0.332, 0.026, 0.235), 0.025, 0.025, t["silver"], 10)
    tube(m, (0.332, 0.026, 0.235), (0.343, 0.026, 0.235), 0.037, 0.037, t["silver"], 12)
    tube(m, (0.343, 0.026, 0.235), (0.348, 0.026, 0.235), 0.015, 0.015, t["black"], 10)
    tube(m, (0.235, 0.026, 0.235), (0.245, 0.026, 0.235), 0.033, 0.033, t["silver"], 12)
    tube(m, (0.230, 0.026, 0.235), (0.235, 0.026, 0.235), 0.013, 0.013, t["black"], 10)
    tube(m, (0.245, 0.026, 0.235), (0.28, 0.026, 0.235), 0.018, 0.018, t["silver"], 8)
    pts = [
        (
            0.335,
            0.026 + 0.045 * math.cos(i * math.pi / 8),
            0.235 + 0.045 * math.sin(i * math.pi / 8),
        )
        for i in range(9)
    ]
    for a, b in zip(pts, pts[1:]):
        m.segment(a, b, 0.003, t["silver"], 5)
    m.segment((0.25, 0.01, 0.235), (0.215, -0.015, 0.205), 0.004, t["silver"], 5)
    m.segment((0.215, -0.015, 0.205), (0.215, -0.042, 0.205), 0.006, t["black"], 6)
    # Light fishing line and small red/cyan float visible near the handle.
    line = [(0.345, 0.026, 0.25)] + guidecenters + [at(1)]
    for a, b in zip(line, line[1:]):
        m.segment(a, b, 0.0012, t["line"], 4)
    float_a = (0.285, 0.105, 0.328)
    float_b = (0.285, 0.165, 0.357)
    tube(m, float_a, float_b, 0.009, 0.006, t["cyan"], 7)
    m.segment((0.285, 0.075, 0.313), float_a, 0.004, t["red"], 6)
    m.segment(float_b, (0.285, 0.185, 0.368), 0.002, t["black"], 5)
    rig = [(0.335, 0.026, 0.25)] + guidecenters + [at(1)]
    for a, b in zip(rig, rig[1:]):
        m.segment(a, b, 0.0008, t["line"], 4)
    m.segment(guidecenters[0], float_b, 0.0008, t["line"], 4)
    return m


def source_canvas(art, facing):
    c = Image.new("RGBA", (384, 320))
    indices = {
        "S": ((105, 0, 0), (104, 0, 1)),
        "E": ((106, 0, 0), (107, 1, 0)),
        "N": ((109, 0, 0), (108, 0, 1)),
        "W": ((110, 0, 0), (111, 1, 0)),
    }[facing]
    for i, gx, gy in indices:
        v, im = art[f"shisan_furniture_4_{i}"]
        c.alpha_composite(im, (128 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy)))
    return c.crop((0, 0, 384, {"S": 225, "E": 190, "N": 185, "W": 240}[facing]))


def fit_source(mesh, canvas):
    target = canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = target
    x0 -= 128
    x1 -= 128

    def bounds(m):
        p = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(x for x, y in p),
            min(y for x, y in p),
            max(x for x, y in p),
            max(y for x, y in p),
        )

    a, b, c, d = bounds(mesh)
    xy = (x1 - x0) / (c - a)
    floor = min(z for ps, k, u in mesh.faces for x, y, z in ps)
    original = Mesh()
    original.faces = [
        ([(x * xy, y * xy, z - floor) for x, y, z in ps], k, u)
        for ps, k, u in mesh.faces
    ]
    lo, hi = 0.2, 2.5
    for _ in range(40):
        f = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * f + floor) for x, y, z in ps], k, u)
            for ps, k, u in original.faces
        ]
        a, b, c, d = bounds(trial)
        if d - b < y1 - y0:
            lo = f
        else:
            hi = f
    sx = (x0 + x1 - a - c) / 128
    sy = (y0 + y1 - b - d) / 64
    return trial.transformed(dx=(sx + sy) / 2, dy=(sy - sx) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    m = whole(images, facing in ("N", "W"))
    if facing == "S":
        cells = ((0, 0), (0, 1))
    elif facing == "E":
        m = m.transformed(270)
        cells = ((0, 0), (1, 0))
    elif facing == "N":
        m = m.transformed(180, dy=1)
        cells = ((0, 0), (0, 1))
    else:
        m = m.transformed(90, dx=1)
        cells = ((0, 0), (1, 0))
    if source_art is None:
        raise ValueError("Fishing rod needs all original source views")
    axis = 1 if facing in ("S", "N") else 0
    points = [p for ps, k, u in m.faces for p in ps]
    center = (min(p[axis] for p in points) + max(p[axis] for p in points)) / 2
    m = fit_source(m, source_canvas(source_art, facing))
    points = [p for ps, k, u in m.faces for p in ps]
    delta = center - (min(p[axis] for p in points) + max(p[axis] for p in points)) / 2
    # Resolve projection depth along the view ray while retaining the original two world cells.
    m = m.transformed(dx=delta, dy=delta, dz=64 * delta / 78.383666)
    p = dict(props)
    p["_GridCells"] = cells
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Thin rising fishing rod with black grip, spinning reel, guide rings, light line and red/cyan float",
    )
