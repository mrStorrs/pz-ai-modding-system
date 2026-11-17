"""Weathered purple metal bird sculpture, supported by two legs on a circular plinth."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_bar_70", "shisan_bar_71"}
P = "decoration_crane_"
K = 78.383666
OFFSETS = {"S": (0, 0), "E": (0, 0)}


def screen(p, f):
    x, y, z = p
    if f == "E":
        x, y = y, -x
    dx, dy = OFFSETS[f]
    x += dx
    y += dy
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def sourcepoint(px, py, x=0, f="S"):
    y = x - (px - 64) / 64 if f == "S" else (px - 64) / 64 - x
    return x, y, (224 + 32 * ((x + y) if f == "S" else (y - x)) - py) / K


def unit(v):
    l = math.sqrt(sum(q * q for q in v))
    return tuple(q / l for q in v)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def curve(points, steps=3):
    result = []
    for i in range(len(points) - 1):
        a = points[max(0, i - 1)]
        b = points[i]
        c = points[i + 1]
        d = points[min(len(points) - 1, i + 2)]
        for j in range(steps):
            t = j / steps
            result.append(
                tuple(
                    0.5
                    * (
                        (2 * b[k])
                        + (-a[k] + c[k]) * t
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t
                    )
                    for k in range(len(a))
                )
            )
    return result + [points[-1]]


def sweep(m, points, key, sides=10):
    rings = []
    for i, p in enumerate(points):
        a = points[max(0, i - 1)]
        b = points[min(len(points) - 1, i + 1)]
        axis = unit(tuple(b[j] - a[j] for j in range(3)))
        u = unit(cross(axis, (1, 0, 0)))
        v = cross(axis, u)
        rings.append(
            [
                tuple(
                    p[k]
                    + p[3]
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    m.face(rings[0][::-1], key)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rings[-1], key)


def body(m, key, f):
    # Longitudinal section stations retain the tapered tail and full rounded breast.
    profiles = [
        (0.145, 1.03, 0.035, 0.04),
        (0.09, 1.025, 0.085, 0.10),
        (-0.02, 0.985, 0.12, 0.165),
        (-0.15, 0.965, 0.135, 0.135),
        (-0.29, 0.95, 0.11, 0.095),
        (-0.41, 0.87, 0.055, 0.035),
        (-0.48, 0.82, 0.01, 0.006),
    ]
    if f == "E":
        profiles = [
            (y, z + 0.04 + 0.07 * max(0, min(1, (-y - 0.15) / 0.33)), rx, rz)
            for y, z, rx, rz in profiles
        ]
    sides = 16
    rings = []
    for y, z, rx, rz in profiles:
        rings.append(
            [
                (
                    rx * math.cos(i * math.tau / sides),
                    y,
                    z + rz * math.sin(i * math.tau / sides),
                )
                for i in range(sides)
            ]
        )
    m.face(rings[0][::-1], key)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rings[-1], key)


def partmask(mesh, f):
    mask = Image.new("1", (128, 256))
    d = ImageDraw.Draw(mask)
    for ps, k, u in mesh.faces:
        d.polygon([screen(p, f) for p in ps], fill=1)
    return mask


def finish(images, key, art, mesh, f, kind, exclude=None):
    ps = [p for face, k, u in mesh.faces for p in face]
    q = [screen(p, f) for p in ps]
    x0 = math.floor(min(x for x, y in q))
    y0 = math.floor(min(y for x, y in q))
    w = math.ceil(max(x for x, y in q)) - x0
    h = math.ceil(max(y for x, y in q)) - y0
    rect = x0, y0, max(1, w), max(1, h)
    if key in images:
        return rect
    v, im = art["shisan_bar_" + ("70" if f == "S" else "71")]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    mask = partmask(mesh, f)
    tex = can.crop((x0, y0, x0 + w, y0 + h))
    seeds = []
    missing = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = tex.getpixel((x, y))
            valid = (
                a > (60 if kind == "bird" else 230)
                and mask.getpixel((x + x0, y + y0))
                and (exclude is None or not exclude.getpixel((x + x0, y + y0)))
            )
            if kind == "bird":
                valid = valid and r >= g * 0.94 and b >= g * 0.94 and max(r, g, b) > 24
            else:
                valid = (
                    valid and abs(r - g) < 10 and abs(b - g) < 12 and min(r, g, b) > 25
                )
            if valid:
                seeds.append((x, y, (r, g, b, 255)))
            else:
                missing.append((x, y))
    if not seeds:
        raise ValueError("No actual finish pixels for " + key)
    for x, y in missing:
        tex.putpixel(
            (x, y), min(seeds, key=lambda p: (x - p[0]) ** 2 + (y - p[1]) ** 2)[2]
        )
    tex.putalpha(255)
    images[key] = tex
    return rect


def apply(m, part, key, rect, f):
    x, y, w, h = rect
    for ps, k, u in part.faces:
        m.face(
            ps,
            key,
            [((screen(p, f)[0] - x) / w, (screen(p, f)[1] - y) / h) for p in ps],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original bird sculptures required")
    f = props["Facing"]
    bird = Mesh()
    base = Mesh()
    key = P + "base"
    bkey = P + "bird"
    body(bird, bkey, f)
    torso_count = len(bird.faces)
    path = [
        (61, 145, 0.037),
        (54, 142, 0.028),
        (49, 138, 0.025),
        (48.5, 132, 0.023),
        (51, 125, 0.022),
        (57, 117, 0.023),
        (63, 110, 0.025),
        (64, 105, 0.030),
        (62, 102, 0.035),
        (59, 101, 0.034),
        (56, 102, 0.029),
    ]
    if f == "E":
        path = [
            (63, 142, 0.037),
            (69, 140, 0.028),
            (73, 136, 0.025),
            (73, 131, 0.023),
            (70, 125, 0.022),
            (63, 120, 0.023),
            (57, 115, 0.025),
            (55, 110, 0.027),
            (56, 105, 0.030),
            (59, 102, 0.035),
            (63, 101, 0.034),
            (66, 103, 0.029),
        ]
    if f == "E":
        path = [(px + 9, py, r) for px, py, r in path]
    sweep(
        bird,
        curve([sourcepoint(px, py, f=f) + (r,) for px, py, r in path], 3),
        bkey,
        12,
    )
    head = sourcepoint(59, 101, f=f) if f == "S" else sourcepoint(72, 102, f=f)
    bird.ellipsoid(*head, 0.037, 0.066, 0.030, bkey, 12, 6)
    beak = [
        (56, 103, 0.025),
        (52, 106, 0.025),
        (49, 109, 0.019),
        (47.5, 112, 0.012),
        (47.5, 115, 0.002),
    ]
    if f == "E":
        beak = [
            (75, 102, 0.022),
            (78, 103, 0.021),
            (80, 105, 0.015),
            (81, 108, 0.008),
            (81, 112, 0.002),
        ]
    sweep(
        bird,
        curve([sourcepoint(px, py, f=f) + (r,) for px, py, r in beak], 3),
        bkey,
        10,
    )
    legs = [
        ((-0.055, -0.13, 0.88), (-0.055, -0.09, 0.66), (-0.045, -0.045, 0.065)),
        ((0.045, -0.06, 0.88), (0.047, -0.065, 0.65), (0.045, -0.005, 0.065)),
    ]
    for li, (hip, knee, ankle) in enumerate(legs):
        if f == "S":
            hip = tuple(v + (0.04 if j == 0 else 0) for j, v in enumerate(hip))
            knee = tuple(v + (0.04 if j == 0 else 0) for j, v in enumerate(knee))
            ankle = tuple(v + (0.04 if j == 0 else 0) for j, v in enumerate(ankle))
        pts = [
            hip + (0.014,),
            knee + (0.012,),
            ((knee[0] + ankle[0]) / 2, (knee[1] + ankle[1]) / 2, 0.43, 0.010),
            (ankle[0], ankle[1], 0.055, 0.012),
        ]
        if f == "E":
            x = 0.018 if li == 0 else -0.044
            ankle = (x, -0.049 if li == 0 else 0.044, 0.065)
            path = (
                [(57, 149, 0.014), (55, 162, 0.012), (57, 189, 0.010), (61, 211, 0.011)]
                if li == 0
                else [
                    (61, 150, 0.014),
                    (59, 163, 0.012),
                    (60, 190, 0.010),
                    (62, 214, 0.011),
                ]
            )
            pts = [sourcepoint(px, py, x, f) + (r,) for px, py, r in path] + [
                (ankle[0], ankle[1], 0.055, 0.012)
            ]
        sweep(bird, curve(pts, 3), bkey, 8)
        bird.ellipsoid(
            ankle[0], ankle[1] + 0.055, 0.049, 0.035, 0.073, 0.019, bkey, 12, 4
        )
    rings = [
        [
            (r * math.cos(i * math.tau / 40), r * math.sin(i * math.tau / 40), z)
            for i in range(40)
        ]
        for r, z in [(0.195, 0), (0.205, 0.007), (0.205, 0.019), (0.193, 0.033)]
    ]
    base.face(rings[0][::-1], key)
    for a, b in zip(rings, rings[1:]):
        for i in range(40):
            j = (i + 1) % 40
            base.face([a[i], a[j], b[j], b[i]], key)
    base.face(rings[-1], key)
    m = Mesh()
    bird.smooth({bkey})
    wingrect = {}
    for sf in ("S", "E"):
        torso = Mesh()
        body(torso, bkey, sf)
        wingrect[sf] = finish(images, P + "wing_" + sf, source_art, torso, sf, "bird")
    k = P + "bird_" + f
    rect = finish(images, k, source_art, bird, f, "bird")
    for i, (ps, unused, u) in enumerate(bird.faces):
        sf = ("S" if sum(p[0] for p in ps) >= 0 else "E") if i < torso_count else f
        mapped = ps
        if i < torso_count:
            mapped = [
                (
                    x,
                    y,
                    z
                    + (0.04 + 0.07 * max(0, min(1, (-y - 0.15) / 0.33)))
                    * ((1 if sf == "E" else 0) - (1 if f == "E" else 0)),
                )
                for x, y, z in ps
            ]
        key = P + "wing_" + sf if i < torso_count else k
        rx, ry, rw, rh = wingrect[sf] if i < torso_count else rect
        uv = [
            ((screen(p, sf)[0] - rx) / rw, (screen(p, sf)[1] - ry) / rh) for p in mapped
        ]
        m.face(ps, key, uv, bird.face_normals.get(i) if len(ps) <= 4 else None)
    k = P + "base_" + f
    rect = finish(images, k, source_art, base, f, "base", partmask(bird, f))
    apply(m, base, k, rect, f)
    if f == "E":
        m = m.transformed(270, dx=OFFSETS[f][0], dy=OFFSETS[f][1])
    return (
        m,
        "Weathered purple metal long-necked bird sculpture, two feet and legs grounded on finite round plinth",
    )
