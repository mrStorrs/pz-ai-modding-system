"""Weathered wheeled steel dumpster with finite ribbed lid and bent pale pull bar."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient

NAMES = {"shisan_furniture_4_92", "shisan_furniture_4_93"}
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def solid(images, key, rgb):
    key = "street_bin3_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def box(m, b, key):
    start = len(m.faces)
    m.box(*b, key)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, UV.copy())


def finishes(images, art):
    keys = {n: "street_bin3_" + n for n in ("front", "side", "green", "lid")}
    if keys["front"] not in images:
        canvases = {}
        for i in (92, 93):
            v, im = art[f"shisan_furniture_4_{i}"]
            c = Image.new("RGBA", (128, 256))
            c.paste(im, (v[4], v[5]))
            canvases[i] = c
        c = canvases[92]
        images[keys["front"]] = c.transform(
            (128, 80),
            Image.Transform.QUAD,
            (19, 172, 21, 198, 86, 228, 87, 203),
            Image.Resampling.BICUBIC,
        )
        images[keys["side"]] = canvases[93].transform(
            (80, 80),
            Image.Transform.QUAD,
            (13, 180, 14, 212, 37, 226, 37, 198),
            Image.Resampling.BICUBIC,
        )
        images[keys["green"]] = c.crop((104, 188, 117, 214)).resize((32, 64))
        images[keys["lid"]] = c.crop((59, 147, 72, 150)).resize((32, 16))
        for key in keys.values():
            if images[key].getextrema()[3][0] < 240:
                raise ValueError("Dumpster finish crosses alpha: " + key)
            images[key].putalpha(255)
    return keys


def body(m, k):
    lo = [
        (-0.51, -0.29, 0.18),
        (0.51, -0.29, 0.18),
        (0.51, 0.22, 0.18),
        (-0.51, 0.22, 0.18),
    ]
    hi = [
        (-0.565, -0.35, 0.72),
        (0.565, -0.35, 0.72),
        (0.565, 0.27, 0.72),
        (-0.565, 0.27, 0.72),
    ]
    m.face(lo[::-1], k["green"], UV)
    m.face(hi, k["green"], UV)
    for i in range(4):
        j = (i + 1) % 4
        key = k["front"] if i == 2 else k["side"] if i == 3 else k["green"]
        ps = [lo[i], lo[j], hi[j], hi[i]]
        uv = UV.copy()
        if i in (2, 3):
            uv = [(1, 1), (0, 1), (0, 0), (1, 0)]
        m.face(ps, key, uv)


def lidheight(y):
    return 0.79 + (0.30 - y) * 0.115


def lidstrip(m, x0, x1, y0, y1, zrise, key):
    p = [
        (x0, y0, lidheight(y0) + zrise),
        (x1, y0, lidheight(y0) + zrise),
        (x1, y1, lidheight(y1) + zrise),
        (x0, y1, lidheight(y1) + zrise),
    ]
    q = [(x, y, z - 0.025) for x, y, z in p]
    m.face(p, key, UV)
    m.face(q[::-1], key, UV[::-1])
    for i in range(4):
        j = (i + 1) % 4
        m.face([q[i], q[j], p[j], p[i]], key, UV)


def caster(m, x, y, dark, steel):
    box(m, (x - 0.048, x + 0.048, y - 0.038, y + 0.038, 0.142, 0.18), steel)
    m.frustum(x, y, 0.12, 0.025, 0.025, 0.028, steel, 8)
    for xx in (x - 0.031, x + 0.031):
        box(m, (xx - 0.007, xx + 0.007, y - 0.025, y + 0.025, 0.047, 0.13), steel)
    wheel = Mesh()
    wheel.frustum(0, 0, -0.023, 0.054, 0.054, 0.046, dark, 12)
    for ps, k, uv in wheel.faces:
        m.face([(x + c, y + b, 0.054 + a) for a, b, c in ps[::-1]], k, uv[::-1])
    hub = Mesh()
    hub.frustum(0, 0, -0.026, 0.019, 0.019, 0.052, steel, 8)
    for ps, k, uv in hub.faces:
        m.face([(x + c, y + b, 0.054 + a) for a, b, c in ps[::-1]], k, uv[::-1])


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
        raise ValueError("StreetBin3 requires complete source_art")
    k = finishes(images, source_art)
    rust = solid(images, "rust", (86, 53, 26))
    dark = solid(images, "rubber", (33, 31, 24))
    steel = solid(images, "caster_metal", (86, 76, 54))
    pale = solid(images, "pale_bar", (181, 173, 139))
    lidridge = solid(images, "lid_ridge", (74, 77, 77))
    m = Mesh()
    body(m, k)
    white = solid(images, "faded_stencil", (194, 200, 175))
    # Two convex paint patches retain the narrow white side stencil visible in S art.
    for ya, yb, za, zb in ((0.075, 0.116, 0.278, 0.335), (0.086, 0.106, 0.335, 0.371)):
        m.face(
            [
                (0.511 + 0.055 * (z - 0.18) / 0.54, y, z)
                for y, z in ((ya, za), (yb, za), (yb, zb), (ya, zb))
            ],
            white,
            UV,
        )
    for x in (-0.46, 0.46):
        for y in (-0.25, 0.19):
            caster(m, x, y, dark, steel)
    box(m, (-0.57, 0.57, -0.36, 0.28, 0.715, 0.765), k["green"])
    lidstrip(m, -0.62, 0.62, -0.40, 0.30, 0, k["lid"])
    for i in range(13):
        x = -0.59 + i * 0.098
        a = (x, -0.39, lidheight(-0.39) + 0.009)
        b = (x, 0.29, lidheight(0.29) + 0.009)
        m.segment(a, b, 0.012, lidridge, 6)
    for x in (-0.60, 0.60):
        box(m, (x - 0.015, x + 0.015, -0.42, -0.365, 0.747, 0.802), rust)
    # The original pale curved member reads as a raised pull/retaining bar with braided wear.
    path = [
        (-0.57, 0.26, 0.80),
        (-0.58, 0.23, 0.845),
        (-0.555, 0.18, 0.91),
        (-0.51, 0.16, 0.925),
        (0.49, 0.16, 0.925),
        (0.54, 0.18, 0.912),
        (0.57, 0.23, 0.87),
        (0.565, 0.27, 0.81),
    ]
    for a, b in zip(path, path[1:]):
        m.segment(a, b, 0.013, pale, 8)
    # A continuous winding follows the curved member, rather than disconnected rings.
    lengths = [math.dist(a, b) for a, b in zip(path, path[1:])]
    total = sum(lengths)
    steps = 120
    for phase in (0,):
        points = []
        for index in range(steps + 1):
            distance = total * index / steps
            offset = distance
            for i, length in enumerate(lengths):
                if offset <= length or i == len(lengths) - 1:
                    break
                offset -= length
            a, b = path[i], path[i + 1]
            factor = offset / length
            tangent = tuple((b[j] - a[j]) / length for j in range(3))
            normal = (-tangent[1], tangent[0], 0)
            norm = math.sqrt(sum(v * v for v in normal))
            normal = tuple(v / norm for v in normal)
            binormal = (
                tangent[1] * normal[2] - tangent[2] * normal[1],
                tangent[2] * normal[0] - tangent[0] * normal[2],
                tangent[0] * normal[1] - tangent[1] * normal[0],
            )
            angle = distance * math.tau / 0.06 + phase
            points.append(
                tuple(
                    a[j]
                    + (b[j] - a[j]) * factor
                    + 0.012
                    * (math.cos(angle) * normal[j] + math.sin(angle) * binormal[j])
                    for j in range(3)
                )
            )
        for a, b in zip(points, points[1:]):
            m.segment(a, b, 0.0032, pale, 5)
    return (
        fit_reference(orient(m, props), values, image),
        "Weathered green wheeled dumpster with closed ribbed gray lid, original logo/stickers and raised pale retaining bar",
    )
