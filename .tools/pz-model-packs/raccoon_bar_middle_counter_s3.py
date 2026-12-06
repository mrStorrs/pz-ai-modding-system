"""Two-cell source-shaped bar with raised counter-attached seats."""

import math
from pathlib import Path
from PIL import Image

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from model_geometry import Mesh

NAMES = {"shisan_bar_46", "shisan_bar_47"}
ORDER = ["shisan_bar_46", "shisan_bar_47"]
PREFIX = "bar_middle_counter_s3_"
K = 78.383666
TOP = 87 / K
UNDER = 81 / K
SHOULDER = 60 / K
STEP = 20.5 / K


def sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    length = math.sqrt(sum(q * q for q in a))
    return tuple(q / length for q in a)


def tri(m, ps, key, uv=None, normals=None):
    if sum(q * q for q in cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))) < 1e-17:
        return
    m.face(ps, key, uv or [(0, 1), (1, 1), (1, 0)], normals)


def cap(m, row, key, reverse=False):
    center = tuple(sum(p[i] for p in row) / len(row) for i in range(3))
    for i, a in enumerate(row):
        ps = [center, a, row[(i + 1) % len(row)]]
        tri(m, ps[::-1] if reverse else ps, key)


def loft(m, rows, key, bottom=None, top=None):
    cap(m, rows[0], bottom or key, True)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            tri(m, [a[i], a[j], b[j]], key)
            tri(m, [a[i], b[j], b[i]], key)
    cap(m, rows[-1], top or key)


def rr(cx, cy, rx, ry, r, z):
    out = []
    for x, y, start in [
        (rx - r, ry - r, 0),
        (-rx + r, ry - r, 90),
        (-rx + r, -ry + r, 180),
        (rx - r, -ry + r, 270),
    ]:
        for j in range(7):
            a = math.radians(start + j * 15)
            out.append((cx + x + r * math.cos(a), cy + y + r * math.sin(a), z))
    return out


def box(m, x0, x1, y0, y1, z0, z1, key):
    b = Mesh()
    b.box(x0, x1, y0, y1, z0, z1, key)
    for ps, k, uv in b.faces:
        tri(m, ps[:3], k)
        tri(m, [ps[0], ps[2], ps[3]], k)


def cylinder(m, cx, cy, profile, key, count=24):
    rows = []
    for r, z in profile:
        rows.append(
            [(cx, cy, z)]
            if r == 0
            else [
                (
                    cx + r * math.cos(i * math.tau / count),
                    cy + r * math.sin(i * math.tau / count),
                    z,
                )
                for i in range(count)
            ]
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(count):
            j = (i + 1) % count
            if len(a) == 1:
                tri(m, [a[0], b[j], b[i]], key)
            elif len(b) == 1:
                tri(m, [a[i], a[j], b[0]], key)
            else:
                tri(m, [a[i], a[j], b[j]], key)
                tri(m, [a[i], b[j], b[i]], key)


def project(p):
    return (64 * (p[0] - p[1]) + 64, 224 + 32 * (p[0] + p[1]) - K * p[2])


def source_whole(art):
    out = Image.new("RGBA", (224, 288))
    for gx, name in enumerate(ORDER):
        v, im = art[name]
        out.alpha_composite(im, (v[4] + 64 * gx, v[5] + 32 * gx))
    return out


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


def materials(images, art):
    if PREFIX + "wood" in images:
        return
    for key, rgb in [
        ("metal", (157, 154, 135)),
        ("silver", (191, 194, 189)),
        ("wood", (199, 160, 115)),
        ("purple", (47, 24, 60)),
        ("back", (65, 25, 83)),
        ("red", (154, 41, 39)),
        ("black", (29, 33, 34)),
        ("dark", (46, 47, 40)),
        ("glass", (203, 211, 213)),
        ("rim", (208, 214, 209)),
        ("glint", (217, 224, 222)),
        ("green", (14, 44, 13)),
        ("coaster", (222, 219, 216)),
        ("step", (180, 183, 174)),
        ("seat", (155, 41, 39)),
    ]:
        images[PREFIX + key] = Image.new("RGBA", (8, 8), rgb + (255,))
    images[PREFIX + "glass"].putalpha(72)
    images[PREFIX + "glint"].putalpha(190)
    source = source_whole(art)
    bottle = source.crop((73, 104, 87, 135))
    images[PREFIX + "bottle"] = fill(
        bottle,
        lambda x, y, p: p[3] > 180
        and (p[1] > p[0] * 1.05 or max(p[:3]) > 180 and max(p[:3]) - min(p[:3]) < 65),
    )


def mat_polygons(images, art):
    cache = images[PREFIX + "black"].info
    if "outlines" in cache:
        return cache["outlines"]
    source = source_whole(art)
    pixels = set()
    for y in range(108, 180):
        for x in range(20, 183):
            r, g, b, a = source.getpixel((x, y))
            d = (x + 0.5 - 64) / 64
            t = (y + 0.5 - 137) / 32
            Y = (t - d) / 2
            if a > 200 and max(r, g, b) < 75 and -0.34 < Y < -0.14:
                pixels.add((x, y))
    shapes = []
    while pixels:
        todo = [pixels.pop()]
        part = set(todo)
        while todo:
            x, y = todo.pop()
            for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if p in pixels:
                    pixels.remove(p)
                    part.add(p)
                    todo.append(p)
        if len(part) < 100:
            continue
        points = sorted(part)

        def side(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

        lower = []
        upper = []
        for seq, out in ((points, lower), (list(reversed(points)), upper)):
            for p in seq:
                while len(out) > 1 and side(out[-2], out[-1], p) <= 0:
                    out.pop()
                out.append(p)
        hull = []
        for x, y in lower[:-1] + upper[:-1]:
            d = (x + 0.5 - 64) / 64
            t = (y + 0.5 - 137) / 32
            hull.append(((t + d) / 2, (t - d) / 2))
        cx = sum(x for x, y in hull) / len(hull)
        cy = sum(y for x, y in hull) / len(hull)
        shapes.append([(cx + (x - cx) * 1.025, cy + (y - cy) * 1.025) for x, y in hull])
    if len(shapes) != 2:
        raise ValueError("Original source must reveal exactly two separate mats")
    cache["outlines"] = sorted(shapes, key=lambda p: min(x for x, y in p))
    return cache["outlines"]


def beam(m, cx):
    def row(y, rx, z0, z1):
        return [(cx - rx, y, z0), (cx - rx, y, z1), (cx + rx, y, z1), (cx + rx, y, z0)]

    # The observed front mouth is a finite recess in a cantilever beam.
    rows = [
        row(-0.355, 0.11, 0.13, 0.255),
        row(0.38, 0.11, 0.13, 0.255),
        row(0.38, 0.077, 0.155, 0.225),
        row(0.285, 0.077, 0.155, 0.225),
    ]
    loft(m, rows, PREFIX + "metal", PREFIX + "metal", PREFIX + "dark")
    for dx in (-0.065, 0.065):
        box(
            m,
            cx + dx - 0.012,
            cx + dx + 0.012,
            -0.32,
            0.27,
            0.253,
            0.273,
            PREFIX + "metal",
        )
    path = [
        (0.375, 0.70),
        (0.375, 0.56),
        (0.370, 0.48),
        (0.348, 0.414),
        (0.306, 0.355),
        (0.253, 0.302),
        (0.19, 0.255),
        (0.135, 0.245),
    ]
    rows = []
    for j, (y, z) in enumerate(path):
        before = path[max(0, j - 1)]
        after = path[min(len(path) - 1, j + 1)]
        dy, dz = after[0] - before[0], after[1] - before[1]
        length = math.hypot(dy, dz)
        ny, nz = dz / length, -dy / length
        row = []
        for q in range(16):
            a = math.tau * q / 16
            row.append(
                (
                    cx + 0.052 * math.cos(a),
                    y + 0.038 * math.sin(a) * ny,
                    z + 0.038 * math.sin(a) * nz,
                )
            )
        rows.append(row)
    loft(m, rows, PREFIX + "metal")


def whole(images, art):
    m = Mesh()
    metal = PREFIX + "silver"
    wood = PREFIX + "wood"
    plum = PREFIX + "purple"
    loft(
        m,
        [
            rr(0.484375, -0.125, 1, 0.234375, 0.008, UNDER),
            rr(0.484375, -0.125, 1.008, 0.242375, 0.012, TOP - 0.008),
            rr(0.484375, -0.125, 1, 0.234375, 0.008, TOP),
        ],
        metal,
        metal,
        wood,
    )
    # Constant X end sections reveal the source's front taper and rear shoulder.
    section = [
        (-0.5, 0),
        (-0.425625, 0),
        (-0.055625, UNDER + 0.002),
        (-0.357375, UNDER + 0.002),
        (-0.5, SHOULDER),
    ]
    a = [(-0.5, y, z) for y, z in section]
    b = [(1.484375, y, z) for y, z in section]
    # Section in YZ is counterclockwise viewed from positive X.
    cap(m, a, plum, True)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        key = plum if i == 1 else PREFIX + "back"
        tri(m, [a[i], a[j], b[j]], key)
        tri(m, [a[i], b[j], b[i]], key)
    cap(m, b, PREFIX + "back")
    box(m, -0.5, 1.484375, -0.296875, -0.15625, STEP - 0.024, STEP, PREFIX + "step")
    for cx in (0.0546875, 1.0546875):
        beam(m, cx)
        loft(
            m,
            [
                rr(cx, 0.3828125, 0.170, 0.170, 0.050, 53 / K),
                rr(cx, 0.3828125, 0.188, 0.188, 0.060, 55.5 / K),
                rr(cx, 0.3828125, 0.185, 0.185, 0.060, 58 / K),
            ],
            PREFIX + "red",
            PREFIX + "red",
            PREFIX + "seat",
        )
    for poly in mat_polygons(images, art):
        loft(
            m,
            [[(x, y, TOP) for x, y in poly], [(x, y, TOP + 0.004) for x, y in poly]],
            PREFIX + "black",
        )
    cylinder(
        m,
        0.0625,
        -0.1875,
        [
            (0, TOP),
            (0.035, TOP),
            (0.042, TOP + 0.008),
            (0.042, TOP + 0.196),
            (0.023, TOP + 0.229),
            (0.014, TOP + 0.253),
            (0.014, TOP + 0.313),
            (0.019, TOP + 0.319),
            (0.018, TOP + 0.327),
            (0, TOP + 0.327),
        ],
        PREFIX + "green",
    )
    cylinder(
        m,
        -0.1953125,
        -0.0546875,
        [
            (0, TOP),
            (0.033, TOP),
            (0.043, TOP + 0.012),
            (0.046, TOP + 0.106),
            (0.040, TOP + 0.110),
            (0.037, TOP + 0.100),
            (0.031, TOP + 0.012),
            (0, TOP + 0.012),
        ],
        PREFIX + "glass",
    )
    # A thin solid toroidal rim leaves the actual vessel mouth open.
    cx, cy = -0.1953125, -0.0546875
    cylinder(
        m,
        cx,
        cy,
        [
            (0.040, TOP + 0.103),
            (0.047, TOP + 0.106),
            (0.047, TOP + 0.111),
            (0.040, TOP + 0.113),
            (0.038, TOP + 0.108),
            (0.040, TOP + 0.103),
        ],
        PREFIX + "rim",
    )
    for cx, cy, r in [(-0.203125, -0.125, 0.052), (0.0, 0.0, 0.056)]:
        cylinder(
            m,
            cx,
            cy,
            [(0, TOP), (r, TOP), (r, TOP + 0.004), (0, TOP + 0.004)],
            PREFIX + "coaster",
        )
    for i, (ps, key, uv) in enumerate(m.faces):
        n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        m.face_normals[i] = [n] * 3
        if (
            key == PREFIX + "glass"
            and abs(n[2]) < 0.3
            and 0.08 < n[0] * 0.612372 + n[1] * 0.612372 < 0.45
        ):
            m.faces[i] = (ps, PREFIX + "glint", uv)
    saved = {
        i: key for i, (ps, key, uv) in enumerate(m.faces) if key == PREFIX + "seat"
    }
    for i in saved:
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, PREFIX + "red", uv)
    m.smooth(
        {
            PREFIX + "green",
            PREFIX + "glass",
            PREFIX + "rim",
            PREFIX + "red",
            PREFIX + "seat",
            PREFIX + "metal",
        }
    )
    for i, key in saved.items():
        ps, alias, uv = m.faces[i]
        m.faces[i] = (ps, key, uv)
    return m


def finishes(m, images, art):
    targets = {
        PREFIX + v
        for v in ("wood", "purple", "back", "step", "seat", "red", "metal", "coaster")
    }
    if PREFIX + "paintwood" not in images:
        source = source_whole(art)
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
                if key == PREFIX + "wood":
                    return (r > 145 and g > 110 and b > 70) or min(p[:3]) > 175
                if key in (PREFIX + "seat", PREFIX + "red"):
                    return r > g * 1.25 or min(p[:3]) > 140
                if key in (PREFIX + "step", PREFIX + "metal"):
                    return max(p[:3]) - min(p[:3]) < 65 and max(p[:3]) > 65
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
        elif key == PREFIX + "green":
            target = PREFIX + "bottle"
            crop = (73, 104, 87, 135)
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


def section_mesh(m, gx):
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        vertices = list(zip(ps, uv, m.face_normals[fi]))
        result = []
        last = vertices[-1]
        dl = (last[0][0] - 0.5) * (1 if gx == 0 else -1)
        for cur in vertices:
            dc = (cur[0][0] - 0.5) * (1 if gx == 0 else -1)
            if (dl <= 0) != (dc <= 0):
                t = dl / (dl - dc)
                result.append(
                    (
                        tuple(
                            last[0][j] + t * (cur[0][j] - last[0][j]) for j in range(3)
                        ),
                        tuple(
                            last[1][j] + t * (cur[1][j] - last[1][j]) for j in range(2)
                        ),
                        unit(
                            tuple(
                                last[2][j] + t * (cur[2][j] - last[2][j])
                                for j in range(3)
                            )
                        ),
                    )
                )
            if dc <= 0:
                result.append(cur)
            last, dl = cur, dc
        for j in range(1, len(result) - 1):
            vs = [result[0], result[j], result[j + 1]]
            tri(
                out,
                [(p[0] - gx, p[1], p[2]) for p, u, n in vs],
                key,
                [u for p, u, n in vs],
                [n for p, u, n in vs],
            )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original assembly sections are required")
    materials(images, source_art)
    m = whole(images, source_art)
    finishes(m, images, source_art)
    return (
        section_mesh(m, int(props["SpriteGridPos"].split(",")[0])),
        "Source two-cell bar, purple tapered counter, metal foot shelf and raised red cantilever seats, black mats, bottle, open clear vessel and pale printed tabletop marks",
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
