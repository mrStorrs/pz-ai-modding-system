"""Original two-cell freestanding cleaning sign with metal frame and printed insert."""

import math
from PIL import Image, ImageDraw
from collections import deque
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

P = "police_billboard_"
NAMES = {f"shisan_rpd4_{n}" for n in range(120, 124)}
K = 78.383666
_CACHE = {}
_HWRECT = {}


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def point(p, tag):
    x, y, z = p
    return (x, y, z) if tag == "S" else (-y - 0.03125, x - 0.03125, z)


def face(m, ps, key, uv=None):
    m.face(ps, key, uv or [(0.5, 0.5)] * len(ps))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def tube(m, path, r, key, sides=10):
    rows = []
    for j, p in enumerate(path):
        before = path[max(0, j - 1)]
        after = path[min(len(path) - 1, j + 1)]
        dx = after[0] - before[0]
        dz = after[2] - before[2]
        ll = math.hypot(dx, dz)
        nx, nz = -dz / ll, dx / ll
        rows.append(
            [
                (
                    p[0] + nx * r * math.cos(i * math.tau / sides),
                    p[1] + r * math.sin(i * math.tau / sides),
                    p[2] + nz * r * math.cos(i * math.tau / sides),
                )
                for i in range(sides)
            ]
        )
    face(m, rows[0][::-1], key)
    face(m, rows[-1], key)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            k = (i + 1) % sides
            face(
                m,
                [a[i], a[k], b[k], b[i]],
                key,
                [
                    (i / sides, j / (len(rows) - 1)),
                    ((i + 1) / sides, j / (len(rows) - 1)),
                    ((i + 1) / sides, (j + 1) / (len(rows) - 1)),
                    (i / sides, (j + 1) / (len(rows) - 1)),
                ],
            )


def outward(m):
    edges = {}
    adj = [set() for _ in m.faces]
    for i, (ps, k, u) in enumerate(m.faces):
        for a, b in zip(ps, ps[1:] + ps[:1]):
            edges.setdefault(tuple(sorted((a, b))), []).append(i)
    for ids in edges.values():
        for i in ids:
            adj[i].update(j for j in ids if j != i)
    seen = set()
    for start in range(len(m.faces)):
        if start in seen:
            continue
        todo = [start]
        seen.add(start)
        ids = []
        while todo:
            i = todo.pop()
            ids.append(i)
            for j in adj[i]:
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        vol = 0
        for i in ids:
            ps, k, u = m.faces[i]
            for j in range(1, len(ps) - 1):
                vol += sum(ps[0][a] * cross(ps[j], ps[j + 1])[a] for a in range(3)) / 6
        if vol < 0:
            for i in ids:
                ps, k, u = m.faces[i]
                m.faces[i] = (ps[::-1], k, u[::-1])


def source_canvas(art, tag):
    out = Image.new("RGBA", (280, 310))
    for n, gx, gy in (
        [(120, 0, 0), (121, 1, 0)] if tag == "S" else [(123, 0, 0), (122, 0, 1)]
    ):
        v, im = art[f"shisan_rpd4_{n}"]
        out.alpha_composite(im, (80 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5]))
    return out


def finishes(images, art, m):
    sources = {t: source_canvas(art, t) for t in ["S", "E"]}
    for tag in ["S", "E"]:
        src = sources[tag]
        tex = Image.new("RGBA", (180, 80))
        y = 0.020 if tag == "S" else -0.020
        for v in range(80):
            z = 1.597 - (1.597 - 0.873) * v / 79
            for u in range(180):
                x = -0.4125 + 1.825 * u / 179
                px, py = project(point((x, y, z), tag))
                px += 80
                rgb = src.getpixel(
                    (max(0, min(279, round(px))), max(0, min(309, round(py))))
                )[:3]
                tex.putpixel(
                    (u, v), tuple(min(255, round(c / 0.79)) for c in rgb) + (255,)
                )
        images[P + tag + "_print"] = tex
    # Own exposed upright samples retain the observed mottled gray/brown metal.
    src = sources["S"]
    metal = Image.new("RGBA", (12, 80))
    for v in range(80):
        for u in range(12):
            px = 114 + round(u * 3 / 11)
            py = 145 + round(v * 57 / 79)
            r, g, b, a = src.getpixel((px, py))
            metal.putpixel(
                (u, v),
                (
                    min(255, round(r / 0.78)),
                    min(255, round(g / 0.78)),
                    min(255, round(b / 0.78)),
                    255,
                ),
            )
    images[P + "metal"] = metal
    samples = []
    for py in range(200, 215):
        for px in range(99, 112):
            r, g, b, a = src.getpixel((px, py))
            if a > 20 and min(r, g, b) > 70:
                samples.append((r, g, b))
    rgb = tuple(
        round(sum(p[i] for p in samples) / len(samples) / 0.83) for i in range(3)
    )
    images[P + "foot"] = Image.new("RGBA", (4, 4), rgb + (255,))
    for tag in ["S", "E"]:
        src = sources[tag]
        mask = Image.new("L", src.size)
        draw = ImageDraw.Draw(mask)
        for ps, k, uv in m.faces:
            if k not in {P + "metal", P + "foot"}:
                continue
            draw.polygon(
                [
                    (project(point(p, tag))[0] + 80, project(point(p, tag))[1])
                    for p in ps
                ],
                fill=255,
            )
        tex = Image.new("RGBA", src.size)
        seen = set()
        todo = deque()
        for yy in range(src.height):
            for xx in range(src.width):
                rgb = src.getpixel((xx, yy))
                if mask.getpixel((xx, yy)) and rgb[3] > 8 and min(rgb[:3]) > 30:
                    tex.putpixel(
                        (xx, yy),
                        tuple(min(255, round(q / 0.83)) for q in rgb[:3]) + (255,),
                    )
                    seen.add((xx, yy))
                    todo.append((xx, yy))
        if not todo:
            raise ValueError("No original exposed hardware finish seeds")
        while todo:
            xx, yy = todo.popleft()
            for x, y in [(xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)]:
                if 0 <= x < src.width and 0 <= y < src.height and (x, y) not in seen:
                    tex.putpixel((x, y), tex.getpixel((xx, yy)))
                    seen.add((x, y))
                    todo.append((x, y))
        box = mask.getbbox()
        box = (
            max(0, box[0] - 1),
            max(0, box[1] - 1),
            min(src.width, box[2] + 1),
            min(src.height, box[3] + 1),
        )
        _HWRECT[tag] = box
        images[P + tag + "_hardware"] = tex.crop(box)
    del images[P + "metal"]
    del images[P + "foot"]
    return sources


def whole(images, art):
    m = Mesh()
    key = P + "metal"
    left = -0.4375
    right = 1.4375
    top = 1.62
    rr = 0.11
    path = [(left, 0, 0.025), (left, 0, top - rr)]
    for j in range(1, 7):
        a = math.pi - j * math.pi / 12
        path.append((left + rr + rr * math.cos(a), 0, top - rr + rr * math.sin(a)))
    path.append((right - rr, 0, top))
    for j in range(1, 7):
        a = math.pi / 2 - j * math.pi / 12
        path.append((right - rr + rr * math.cos(a), 0, top - rr + rr * math.sin(a)))
    path.append((right, 0, 0.025))
    tube(m, path, 0.025, key)
    for z in [0.38, 0.86]:
        m.segment((left, 0, z), (right, 0, z), 0.019, key, 10)
    for x in [left, right]:
        # Flat soles give actual finite floor contact; bevels retain the pale rounded foot profile.
        xs = [x - 0.035, x - 0.024, x + 0.024, x + 0.035]
        zs = [0.010, 0.045, 0.045, 0.010]
        profile = [(xs[0], 0), (xs[-1], 0)] + list(zip(xs[::-1], zs[::-1]))
        a = [(xx, -0.34, zz) for xx, zz in profile]
        b = [(xx, 0.34, zz) for xx, zz in profile]
        face(m, a[::-1], P + "foot")
        face(m, b, P + "foot")
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], P + "foot")
    # Convex top-rounded metal insert; original graphics are flat printed artwork.
    outline = [(-0.4125, 0.873), (1.4125, 0.873), (1.4125, 1.51)]
    for j in range(1, 7):
        a = j * math.pi / 12
        outline.append((1.3275 + 0.085 * math.cos(a), 1.51 + 0.085 * math.sin(a)))
    outline.append((-0.3275, 1.595))
    for j in range(1, 7):
        a = math.pi / 2 + j * math.pi / 12
        outline.append((-0.3275 + 0.085 * math.cos(a), 1.51 + 0.085 * math.sin(a)))
    front = [(x, 0.020, z) for x, z in outline]
    back = [(x, -0.020, z) for x, z in outline]
    uv = [((x + 0.4125) / 1.825, (1.597 - z) / 0.724) for x, z in outline]
    face(m, front[::-1], P + "S_print", uv[::-1])
    face(m, back, P + "E_print", uv)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        face(m, [front[i], front[j], back[j], back[i]], key)
    outward(m)
    m.smooth({key})
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if P + "S_print" not in images:
        if source_art is None or not NAMES <= set(source_art):
            raise ValueError("All four original billboard source sections required")
        _CACHE["whole"] = whole(images, source_art)
        finishes(images, source_art, _CACHE["whole"])
    tag = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    m = _CACHE["whole"]
    world = Mesh()
    for ps, k, u in m.faces:
        if k in {P + "metal", P + "foot"}:
            a = [ps[1][j] - ps[0][j] for j in range(3)]
            b = [ps[2][j] - ps[0][j] for j in range(3)]
            nn = cross(a, b)
            paint = tag if abs(nn[1]) < 1e-8 else ("S" if nn[1] > 0 else "E")
            rect = _HWRECT[paint]
            u = [
                (
                    (project(point(p, paint))[0] + 80 - rect[0])
                    / (rect[2] - rect[0] - 1),
                    (project(point(p, paint))[1] - rect[1]) / (rect[3] - rect[1] - 1),
                )
                for p in ps
            ]
            k = P + paint + "_hardware"
        world.face([point(p, tag) for p in ps], k, u)
    # Measured vertical original source-column cuts: S99.5px, E33.5px.
    limit = 0.5546875 if tag == "S" else -0.4765625
    low = name in {"shisan_rpd4_120", "shisan_rpd4_122"}
    out = Mesh()
    for ps, k, u in world.faces:
        vv = clip_polygon(
            list(zip(ps, u)),
            1 if low else -1,
            -1 if low else 1,
            limit if low else -limit,
        )
        vv = clean_polygon(vv)
        if len(vv) >= 3:
            out.face(
                [(p[0] - gx, p[1] - gy, p[2]) for p, uv in vv], k, [uv for p, uv in vv]
            )
    return (
        out,
        "Source-printed finite cleaning sign, rounded metal frame, open lower bay, crossbar and two grounded transverse feet; original-column exclusive partition.",
    )
