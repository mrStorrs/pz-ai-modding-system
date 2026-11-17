"""Freestanding flat humanoid steel target with original rings and a real open metal stand."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_4_120", "shisan_furniture_4_121"}


def mat(images, name, rgb):
    key = "humanoid_target_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    i = len(m.faces)
    m.box(*args)
    for j in range(i, len(m.faces)):
        p, k, u = m.faces[j]
        m.faces[j] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def triangles(ring):
    ids = list(range(len(ring)))
    out = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(ring[a], ring[b], ring[c]) <= 1e-10:
                continue
            if any(
                all(
                    cross(ring[u], ring[v], ring[q]) >= -1e-10
                    for u, v in ((a, b), (b, c), (c, a))
                )
                for q in ids
                if q not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Invalid humanoid target outline")
    return out + [tuple(ids)]


def textures(images, art):
    if "humanoid_target_marks" in images:
        return
    v, im = art["shisan_furniture_4_120"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    p = c.crop((54, 174, 56, 182))
    if min(p.getchannel("A").getdata()) < 240:
        raise ValueError("Target stand source crop crosses silhouette")
    p = p.convert("RGB").point(lambda q: min(255, round(q * 1.20 + 9))).convert("RGBA")
    images["humanoid_target_source_metal"] = p.resize(
        (16, 64), Image.Resampling.BICUBIC
    )
    marks = Image.new("RGBA", (128, 256))
    for y in range(68, 177):
        for x in range(32, 100):
            r, g, b, a = c.getpixel((x, y))
            lum = (r + g + b) / 3
            if max(r, g, b) - min(r, g, b) > 38:
                continue
            aa = a if lum > 16 else 0
            if aa:
                marks.putpixel((x, y), (r, g, b, aa))
    images["humanoid_target_marks"] = marks.crop((32, 68, 100, 177))


def marks(m, points):
    uv = [
        ((64 * (x - y) + 64 - 32) / 68, (224 + 32 * (x + y) - 78.383666 * z - 68) / 109)
        for x, y, z in points
    ]
    m.face(points, "humanoid_target_marks", uv)


def plate(m, ring, key, y0=-0.010, y1=0.010):
    for tri in triangles(ring):
        # Counterclockwise X/Z vertices face -Y; reverse the front artwork.
        m.face(
            [(ring[i][0], y0, ring[i][1]) for i in tri], key, [(0, 1), (1, 1), (0.5, 0)]
        )
        m.face(
            [(ring[i][0], y1, ring[i][1]) for i in reversed(tri)],
            key,
            [(0, 1), (1, 1), (0.5, 0)],
        )
        marks(m, [(ring[i][0], y1 + 0.001, ring[i][1]) for i in reversed(tri)])
    for i, (x, z) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face(
            [(x, y1, z), (a, y1, b), (a, y0, b), (x, y0, z)],
            key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )


def fit_reference(mesh, values, image):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = (bounds[i] + values[4 + i % 2] for i in range(4))

    def projected(m):
        points = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points),
            max(p[1] for p in points),
        )

    a, b, c, d = projected(mesh)
    xy = (x1 - x0) / (c - a)
    mesh.faces = [
        ([(x * xy, y * xy, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    original = mesh
    lo, hi = 0.4, 1.4
    for _ in range(40):
        factor = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * factor) for x, y, z in ps], k, u)
            for ps, k, u in original.faces
        ]
        a, b, c, d = projected(trial)
        if d - b < y1 - y0:
            lo = factor
        else:
            hi = factor
    a, b, c, d = projected(trial)
    screen_x = ((x0 + x1 - a - c) / 2) / 64
    screen_y = ((y0 + y1 - b - d) / 2) / 32
    return trial.transformed(dx=(screen_x + screen_y) / 2, dy=(screen_y - screen_x) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError(
            "Humanoid target needs original printed marks and stand finish"
        )
    textures(images, source_art)
    m = Mesh()
    black = mat(images, "black", (8, 10, 9))
    silver = mat(images, "silver", (157, 163, 159))
    back = mat(images, "mount", (72, 79, 71))
    metal = "humanoid_target_source_metal"
    # Neck is part of the concave torso cutout; the round head remains a finite plate.
    ring = [
        (-0.32, 0.79),
        (0.32, 0.79),
        (0.345, 0.85),
        (0.345, 1.36),
        (0.26, 1.47),
        (0.14, 1.56),
        (0.065, 1.56),
        (0.065, 1.68),
        (-0.065, 1.68),
        (-0.065, 1.56),
        (-0.14, 1.56),
        (-0.26, 1.47),
        (-0.345, 1.36),
        (-0.345, 0.85),
    ]
    plate(m, ring, black)
    head = [
        (
            0.115 * math.cos(i * math.tau / 20),
            1.80 + 0.140 * math.sin(i * math.tau / 20),
        )
        for i in range(20)
    ]
    plate(m, head, black, -0.011, 0.011)
    # Two rectangular uprights and T-feet leave the lower stand fully open.
    for x in (-0.23, 0.23):
        box(m, x - 0.018, x + 0.018, -0.050, -0.015, 0.025, 0.94, metal)
        box(m, x - 0.020, x + 0.020, -0.28, 0.28, 0, 0.025, silver)
        box(m, x - 0.032, x + 0.032, -0.065, -0.010, 0.845, 0.900, back)
    box(m, -0.23, 0.23, -0.050, -0.015, 0.405, 0.432, silver)
    box(m, -0.23, 0.23, -0.050, -0.015, 0.040, 0.067, silver)
    m.segment((-0.22, -0.034, 0.075), (0.22, -0.034, 0.290), 0.012, silver, 4)
    return (
        fit_reference(
            m.transformed({"S": 0, "E": 270}[props["Facing"]]), values, image
        ),
        "Flat black humanoid steel target with round head, original white concentric rings/crosshairs/impact marks and an open twin-upright T-foot metal stand",
    )
