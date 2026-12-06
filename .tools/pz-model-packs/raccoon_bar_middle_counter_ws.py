"""Source-shaped unseated bar end with original tabletop graphics."""

import math
from pathlib import Path
from PIL import Image

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from model_geometry import Mesh

NAMES = {"shisan_bar_14"}
ORDER = ["shisan_bar_14"]
PREFIX = "bar_middle_counter_ws_"
TOP = 87 / 78.383666
UNDER = 81 / 78.383666
SHOULDER = 60 / 78.383666
STEP = 22 / 78.383666


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sub(a, b):
    return tuple(a[j] - b[j] for j in range(3))


def rotate(x, y, turn):
    a = math.radians(turn)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


def outline(x0, x1, y0, y1, front=0.15625, cut=0.15625, bevel=0.0078125):
    points = []
    corners = [
        (x1 - bevel, y0 + bevel, bevel, 270, False),
        (x1 - front, y1 - front, front, 0, False),
        (x0 + bevel, y1 - bevel, bevel, 90, False),
        (x0 + cut, y0 + cut, cut, 180, True),
    ]
    for cx, cy, r, start, chamfer in corners:
        for j in range(7):
            t = j / 6
            if chamfer:
                points.append((x0 + cut * t, y0 + cut * (1 - t)))
            else:
                a = math.radians(start + 90 * t)
                points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return points


def tri(m, points, key, uv=None):
    if len(points) < 3:
        return
    if uv is None:
        uv = [(0, 1), (1, 1), (1, 0)]
    if (
        sum(v * v for v in cross(sub(points[1], points[0]), sub(points[2], points[0])))
        > 1e-18
    ):
        m.face(points, key, uv)


def cap(m, poly, z, key, reverse=False):
    center = (
        sum(p[0] for p in poly) / len(poly),
        sum(p[1] for p in poly) / len(poly),
        z,
    )
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        ps = [center, (a[0], a[1], z), (b[0], b[1], z)]
        tri(m, ps[::-1] if reverse else ps, key)


def loft(m, sections, key, bottom, top, body=False):
    cap(m, sections[0][1], sections[0][0], bottom, True)
    for row, ((za, a), (zb, b)) in enumerate(zip(sections, sections[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            p = [(*a[i], za), (*a[j], za), (*b[j], zb), (*b[i], zb)]
            material = PREFIX + "bevel" if body and row == 1 and i >= 21 else key
            tri(m, p[:3], material)
            tri(m, [p[0], p[2], p[3]], material)
    cap(m, sections[-1][1], sections[-1][0], top)


def materials(images):
    if PREFIX + "wood" in images:
        return
    for key, rgb in [
        ("metal", (190, 192, 187)),
        ("wood", (199, 163, 122)),
        ("purple", (73, 36, 90)),
        ("bevel", (59, 25, 81)),
        ("post", (48, 28, 46)),
        ("step", (181, 185, 177)),
        ("purple_front", (65, 40, 51)),
        ("purple_back", (74, 33, 92)),
    ]:
        images[PREFIX + key] = Image.new("RGBA", (8, 8), rgb + (255,))


def whole():
    m = Mesh()
    metal = PREFIX + "metal"
    plum = PREFIX + "purple"
    poly = outline(-0.5, 0.125, -0.421875, 0.203125, 0.203125)
    inset = lambda d: outline(
        -0.5 + d, 0.125 - d, -0.421875 + d, 0.203125 - d, 0.203125, 0.15625, 0.0078125
    )
    loft(
        m,
        [(UNDER, inset(0.008)), (86.2 / 78.383666, poly), (TOP, inset(0.0078125))],
        metal,
        metal,
        PREFIX + "wood",
    )
    low = outline(-0.4921875, -0.3125, -0.40625, -0.234375, 0.060, 0, 0)
    mid = outline(-0.4921875, -0.064, -0.40625, 0.014, 0.101, 0, 0)
    high = outline(-0.4609375, 0.025, -0.375, 0.115625, 0.100, 0.1171875, 0)
    loft(
        m, [(0.16, low), (SHOULDER, mid), (UNDER + 0.002, high)], plum, plum, plum, True
    )

    def postpoly(half):
        return [
            (-0.46875 - half, -0.390625 - half),
            (-0.46875 + half, -0.390625 - half),
            (-0.46875 + half, -0.390625 + half),
            (-0.46875 - half, -0.390625 + half),
        ]

    loft(
        m,
        [(0, postpoly(0.0234375)), (0.205, postpoly(0.025))],
        PREFIX + "post",
        PREFIX + "post",
        PREFIX + "post",
    )
    step = outline(-0.484375, -0.140625, -0.40625, -0.046875, 0.15625, 0.171875, 0.006)
    loft(m, [(STEP - 0.032, step), (STEP, step)], metal, metal, PREFIX + "step")
    m = m.transformed(90, dx=0.078125)
    for i, (ps, key, uv) in enumerate(m.faces):
        n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        length = math.sqrt(sum(q * q for q in n))
        m.face_normals[i] = [tuple(q / length for q in n)] * 3
    m.smooth({metal, plum})
    for i, (ps, key, uv) in enumerate(m.faces):
        normal = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        if any(sum(a * b for a, b in zip(normal, n)) <= 0 for n in m.face_normals[i]):
            length = math.sqrt(sum(q * q for q in normal))
            m.face_normals[i] = [tuple(q / length for q in normal)] * 3
    return m


def unit(a):
    length = math.sqrt(sum(q * q for q in a))
    return tuple(q / length for q in a)


def project(p):
    return (64 * (p[0] - p[1]) + 64, 224 + 32 * (p[0] + p[1]) - 78.383666 * p[2])


def fill(source, predicate):
    from collections import deque

    out = Image.new("RGBA", source.size)
    known = set()
    todo = deque()
    for y in range(source.height):
        for x in range(source.width):
            p = source.getpixel((x, y))
            if predicate(x, y, p):
                known.add((x, y))
                todo.append((x, y))
                out.putpixel((x, y), p[:3] + (255,))
    if not todo:
        raise ValueError("No physical source finish samples")
    while todo:
        x, y = todo.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= xx < source.width
                and 0 <= yy < source.height
                and (xx, yy) not in known
            ):
                known.add((xx, yy))
                todo.append((xx, yy))
                out.putpixel((xx, yy), out.getpixel((x, y)))
    return out


def finishes(m, images, values, image):
    targets = {
        PREFIX + v for v in ("wood", "purple_front", "purple_back", "step", "post")
    }
    if PREFIX + "paintwood" not in images:
        source = Image.new("RGBA", (128, 256))
        source.alpha_composite(image, (values[4], values[5]))
        w, h = source.size
        depth = [-1e9] * (w * h)
        winner = [None] * (w * h)
        shade = [0.9] * (w * h)
        camera = (0.612372, 0.612372, 0.5)
        for fi, (ps, key, uv) in enumerate(m.faces):
            normal = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
            if sum(a * b for a, b in zip(normal, camera)) <= 0:
                continue
            vertices = []
            for p, n in zip(ps, m.face_normals[fi]):
                x, y = project(p)
                vertices.append(
                    (
                        x,
                        y,
                        sum(a * b for a, b in zip(p, camera)),
                        0.65
                        + 0.35 * max(0, 0.3 * n[0] + 0.4 * n[1] + 0.8660254 * n[2]),
                    )
                )
            a, b, c = vertices
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            for y in range(
                max(0, math.floor(min(p[1] for p in vertices))),
                min(h, math.ceil(max(p[1] for p in vertices)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(p[0] for p in vertices))),
                    min(w, math.ceil(max(p[0] for p in vertices)) + 1),
                ):
                    u = (
                        (b[1] - c[1]) * (x + 0.5 - c[0])
                        + (c[0] - b[0]) * (y + 0.5 - c[1])
                    ) / den
                    v = (
                        (c[1] - a[1]) * (x + 0.5 - c[0])
                        + (a[0] - c[0]) * (y + 0.5 - c[1])
                    ) / den
                    t = 1 - u - v
                    if min(u, v, t) < -1e-8:
                        continue
                    z = u * a[2] + v * b[2] + t * c[2]
                    j = y * w + x
                    if z > depth[j]:
                        depth[j] = z
                        winner[j] = key
                        shade[j] = u * a[3] + v * b[3] + t * c[3]
        for key in targets:

            def valid(x, y, p):
                if winner[y * w + x] != key or p[3] < 200:
                    return False
                r, g, b = p[:3]
                if key == PREFIX + "purple_front":
                    return r > g * 1.12 and r > b * 1.03
                if key in (PREFIX + "purple_back", PREFIX + "bevel", PREFIX + "post"):
                    return r > g * 1.15 and (
                        b > g * 0.75 or max(p[:3]) < 150 and g > b * 1.4
                    )
                if key == PREFIX + "step":
                    return max(p[:3]) - min(p[:3]) < 50 and max(p[:3]) > 65
                return True

            if not any(
                valid(x, y, source.getpixel((x, y))) for y in range(h) for x in range(w)
            ):
                images[PREFIX + "paint" + key[len(PREFIX) :]] = images[key]
                continue
            recovered = fill(source, valid)
            from collections import deque

            lights = [shade[j] if winner[j] == key else None for j in range(w * h)]
            queue = deque(j for j, n in enumerate(lights) if n is not None)
            while queue:
                j = queue.popleft()
                x, y = j % w, j // w
                for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    q = yy * w + xx
                    if 0 <= xx < w and 0 <= yy < h and lights[q] is None:
                        lights[q] = lights[j]
                        queue.append(q)
            for y in range(h):
                for x in range(w):
                    recovered.putpixel(
                        (x, y),
                        tuple(
                            min(255, round(c / lights[y * w + x]))
                            for c in recovered.getpixel((x, y))[:3]
                        )
                        + (255,),
                    )
            if key == PREFIX + "purple_front":
                from PIL import ImageFilter

                recovered = recovered.filter(ImageFilter.GaussianBlur(2.0))
            points = [
                project(p)
                for ps, k, uv in m.faces
                if k == key
                and sum(
                    a * b
                    for a, b in zip(
                        unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))), camera
                    )
                )
                > 0
                for p in ps
            ]
            bounds = (
                max(0, math.floor(min(x for x, y in points)) - 2),
                max(0, math.floor(min(y for x, y in points)) - 2),
                min(w, math.ceil(max(x for x, y in points)) + 3),
                min(h, math.ceil(max(y for x, y in points)) + 3),
            )
            cropped = recovered.crop(bounds)
            cropped.info["source_crop"] = bounds
            images[PREFIX + "paint" + key[len(PREFIX) :]] = cropped
    for fi, (ps, key, uv) in enumerate(m.faces):
        n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        visible = sum(a * b for a, b in zip(n, (0.612372, 0.612372, 0.5))) > 0
        target = None
        crop = None
        if (
            key in targets
            and visible
            and images[PREFIX + "paint" + key[len(PREFIX) :]].size != (8, 8)
        ):
            target = PREFIX + "paint" + key[len(PREFIX) :]
        if target:
            w, h = images[target].size
            coords = []
            if crop is None:
                crop = images[target].info.get("source_crop")
            for p in ps:
                x, y = project(p)
                if crop:
                    x -= crop[0]
                    y -= crop[1]
                coords.append(
                    (
                        max(0, min(1, (x - 0.5) / (w - 1))),
                        max(0, min(1, (y - 0.5) / (h - 1))),
                    )
                )
            m.faces[fi] = (ps, target, coords)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images)
    m = whole()
    for i, (ps, key, uv) in enumerate(m.faces):
        if key == PREFIX + "purple":
            n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
            m.faces[i] = (
                ps,
                PREFIX + ("purple_front" if n[1] > n[0] else "purple_back"),
                uv,
            )
    finishes(m, images, values, image)
    return (
        m,
        "Rounded silver-rim tan bar end with original tabletop graphics, tapered purple/brown pedestal, rear floor post and elevated patterned foot shelf",
    )


if __name__ == "__main__":
    from review_family import review

    root = Path(__file__).resolve().parent
    workspace = Path.cwd()
    review(
        Path(__file__).resolve(),
        ORDER,
        root / "review-final",
        workspace / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
        workspace / "mods" / "cjsRaccoonCity3DModels",
    )
